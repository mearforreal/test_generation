# Suggested file path: tests/test_virustotal_fix.py

import json
import unittest
import os


class TestVirusTotalConfiguration(unittest.TestCase):
    """
    Regression tests for GitHub Issue #99:
    VirusTotal false positives due to incorrect URL and error detection configuration.
    
    The bug: VirusTotal used status_code error detection with the HTML page URL,
    which caused false positives (redirects returned 200 instead of 404).
    
    The fix: Use the API URL with message-based error detection looking for "not found".
    """

    def setUp(self):
        """Load the data.json file."""
        # Try to find data.json relative to this test file or the project root
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        possible_paths = [
            os.path.join(project_root, 'data.json'),
            os.path.join(test_dir, 'data.json'),
            'data.json',
        ]
        
        self.data = None
        for path in possible_paths:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                break
        
        if self.data is None:
            self.fail("Could not find data.json file")

    def test_virustotal_entry_exists(self):
        """VirusTotal entry should exist in data.json."""
        self.assertIn('VirusTotal', self.data, 
                      "VirusTotal entry not found in data.json")

    def test_virustotal_url_is_api_endpoint(self):
        """
        REGRESSION TEST for Issue #99:
        VirusTotal URL should use the API endpoint, not the HTML page.
        
        Buggy URL: https://www.virustotal.com/#/user/{}
        Fixed URL: https://www.virustotal.com/ui/users/{}/trusted_users
        
        The old HTML URL caused false positives because redirects returned 200.
        The API URL returns proper JSON with error information.
        """
        vt_config = self.data.get('VirusTotal', {})
        url = vt_config.get('url', '')
        
        # Should NOT be the old HTML page URL
        self.assertNotEqual(
            url, 
            'https://www.virustotal.com/#/user/{}',
            "VirusTotal URL is still the buggy HTML page URL that causes false positives. "
            "It should be the API endpoint URL."
        )
        
        # Should be the new API endpoint URL
        self.assertEqual(
            url,
            'https://www.virustotal.com/ui/users/{}/trusted_users',
            "VirusTotal URL should be the API endpoint "
            "'https://www.virustotal.com/ui/users/{}/trusted_users'"
        )

    def test_virustotal_error_type_is_message(self):
        """
        REGRESSION TEST for Issue #99:
        VirusTotal errorType should be 'message', not 'status_code'.
        
        The 'status_code' errorType caused false positives because the old URL
        redirected and returned a 200 status code even for non-existent users.
        Using 'message' errorType allows checking the JSON response content.
        """
        vt_config = self.data.get('VirusTotal', {})
        error_type = vt_config.get('errorType', '')
        
        # Should NOT use status_code (the buggy configuration)
        self.assertNotEqual(
            error_type,
            'status_code',
            "VirusTotal errorType is still 'status_code' which causes false positives. "
            "It should be 'message' to properly detect non-existent users via JSON response."
        )
        
        # Should use message-based error detection
        self.assertEqual(
            error_type,
            'message',
            "VirusTotal errorType should be 'message' to parse the JSON API response"
        )

    def test_virustotal_error_msg_is_not_found(self):
        """
        REGRESSION TEST for Issue #99:
        VirusTotal should have an errorMsg set to detect non-existent users.
        
        The API returns JSON like:
        {"error": {"code": "NotFoundError", "message": "User \"username\" not found"}}
        
        So 'not found' should be the error message to look for.
        """
        vt_config = self.data.get('VirusTotal', {})
        
        # errorMsg should exist
        self.assertIn(
            'errorMsg',
            vt_config,
            "VirusTotal config is missing 'errorMsg' field. "
            "It should be set to 'not found' to detect non-existent users."
        )
        
        error_msg = vt_config.get('errorMsg', '')
        
        # errorMsg should be 'not found' to match the API JSON response
        self.assertEqual(
            error_msg,
            'not found',
            "VirusTotal errorMsg should be 'not found' to match the API's JSON error response "
            "for non-existent users"
        )

    def test_virustotal_url_contains_placeholder(self):
        """
        VirusTotal URL should contain the {} username placeholder.
        """
        vt_config = self.data.get('VirusTotal', {})
        url = vt_config.get('url', '')
        
        self.assertIn(
            '{}',
            url,
            "VirusTotal URL should contain '{}' placeholder for username substitution"
        )

    def test_virustotal_complete_fixed_configuration(self):
        """
        REGRESSION TEST for Issue #99:
        Comprehensive test verifying the complete fixed VirusTotal configuration.
        
        Buggy config:
          url: "https://www.virustotal.com/#/user/{}"
          errorType: "status_code"
          (no errorMsg)
        
        Fixed config:
          url: "https://www.virustotal.com/ui/users/{}/trusted_users"
          errorType: "message"
          errorMsg: "not found"
        """
        vt_config = self.data.get('VirusTotal', {})
        
        self.assertEqual(
            vt_config.get('url'),
            'https://www.virustotal.com/ui/users/{}/trusted_users',
            "VirusTotal URL is incorrect"
        )
        self.assertEqual(
            vt_config.get('errorType'),
            'message',
            "VirusTotal errorType is incorrect"
        )
        self.assertEqual(
            vt_config.get('errorMsg'),
            'not found',
            "VirusTotal errorMsg is incorrect"
        )
        self.assertEqual(
            vt_config.get('urlMain'),
            'https://www.virustotal.com/',
            "VirusTotal urlMain is incorrect"
        )


if __name__ == '__main__':
    unittest.main()
