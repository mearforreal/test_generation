# Suggested file path: tests/test_mixcloud_fix.py

"""
Regression test for GitHub Issue #258:
Mixcloud always returns statusCode 200 and does not contain errorMsg.

The bug: MixCloud was configured with errorType "message" looking for "Page Not Found"
in the HTML response. However, Mixcloud changed their site to render 404 text via
JavaScript, so the HTML never contains "Page Not Found", causing false positives.

The fix: Switch to using the Mixcloud API endpoint (https://api.mixcloud.com/{}/),
which properly returns 404 for non-existent users, and use errorType "status_code".
"""

import json
import os
import unittest


class TestMixcloudConfiguration(unittest.TestCase):
    """Test that the MixCloud entry in data.json is correctly configured."""

    def setUp(self):
        """Load the data.json file."""
        # Try to find data.json relative to this test file or in common locations
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        # Try multiple possible locations
        possible_paths = [
            os.path.join(project_root, 'data.json'),
            os.path.join(test_dir, '..', 'data.json'),
            os.path.join(test_dir, 'data.json'),
            'data.json',
        ]
        
        self.data_json_path = None
        for path in possible_paths:
            if os.path.exists(path):
                self.data_json_path = os.path.abspath(path)
                break
        
        if self.data_json_path is None:
            self.fail("Could not find data.json file")
        
        with open(self.data_json_path, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
        
        self.assertIn('MixCloud', self.data, "MixCloud entry not found in data.json")
        self.mixcloud = self.data['MixCloud']

    def test_mixcloud_does_not_use_message_error_type(self):
        """
        Regression test for Issue #258:
        MixCloud should NOT use errorType 'message' since the site renders
        404 content via JavaScript and the error message is never in the HTML.
        
        FAILS on buggy code (errorType == "message")
        PASSES on fixed code (errorType == "status_code")
        """
        error_type = self.mixcloud.get('errorType')
        self.assertNotEqual(
            error_type,
            'message',
            "MixCloud errorType should not be 'message' - the site uses JavaScript "
            "to render 404 content, so HTML-based message detection always fails "
            "and produces false positives. Use 'status_code' instead."
        )

    def test_mixcloud_uses_status_code_error_type(self):
        """
        MixCloud should use errorType 'status_code' to properly detect
        non-existent users via the API endpoint.
        
        FAILS on buggy code (errorType == "message")
        PASSES on fixed code (errorType == "status_code")
        """
        error_type = self.mixcloud.get('errorType')
        self.assertEqual(
            error_type,
            'status_code',
            f"MixCloud errorType should be 'status_code' but got '{error_type}'. "
            "The Mixcloud website returns HTTP 200 for non-existent users with "
            "JavaScript-rendered 404 content. Use the API endpoint which properly "
            "returns HTTP 404 for non-existent users."
        )

    def test_mixcloud_does_not_have_page_not_found_error_msg(self):
        """
        Regression test for Issue #258:
        MixCloud should NOT have 'Page Not Found' as errorMsg since this text
        is rendered via JavaScript and never present in the raw HTML response.
        
        FAILS on buggy code (errorMsg == "Page Not Found")
        PASSES on fixed code (no errorMsg field)
        """
        error_msg = self.mixcloud.get('errorMsg')
        self.assertNotEqual(
            error_msg,
            'Page Not Found',
            "MixCloud errorMsg should not be 'Page Not Found' - this text is "
            "rendered by JavaScript and is never present in the raw HTML response, "
            "causing false positives for non-existent usernames."
        )

    def test_mixcloud_uses_api_probe_url(self):
        """
        MixCloud should use the API endpoint as urlProbe to properly detect
        non-existent users, since the API returns proper HTTP status codes.
        
        FAILS on buggy code (no urlProbe field)
        PASSES on fixed code (urlProbe == "https://api.mixcloud.com/{}/")
        """
        url_probe = self.mixcloud.get('urlProbe')
        self.assertIsNotNone(
            url_probe,
            "MixCloud should have a 'urlProbe' field pointing to the API endpoint. "
            "The main website returns HTTP 200 for all requests (including non-existent "
            "users), so the API must be used for proper detection."
        )
        self.assertIn(
            'api.mixcloud.com',
            url_probe,
            f"MixCloud urlProbe '{url_probe}' should point to the Mixcloud API "
            "(api.mixcloud.com) which returns proper HTTP 404 for non-existent users."
        )

    def test_mixcloud_url_has_trailing_slash(self):
        """
        MixCloud URL should have a trailing slash as per the fix.
        
        FAILS on buggy code (url == "https://www.mixcloud.com/{}")
        PASSES on fixed code (url == "https://www.mixcloud.com/{}/")
        """
        url = self.mixcloud.get('url', '')
        self.assertTrue(
            url.endswith('/'),
            f"MixCloud url '{url}' should end with a trailing slash '/' "
            "as updated in the fix."
        )

    def test_mixcloud_no_error_msg_field_after_fix(self):
        """
        After the fix, MixCloud entry should not have an 'errorMsg' field
        since it now uses status_code detection via the API.
        
        FAILS on buggy code (has errorMsg field)
        PASSES on fixed code (no errorMsg field)
        """
        # The buggy version has errorMsg: "Page Not Found"
        # The fixed version removes errorMsg entirely
        if 'errorMsg' in self.mixcloud:
            self.fail(
                f"MixCloud should not have 'errorMsg' field after the fix. "
                f"Found errorMsg: '{self.mixcloud['errorMsg']}'. "
                "The errorMsg approach doesn't work because Mixcloud renders "
                "its 404 message via JavaScript, not in the HTML."
            )


class TestMixcloudFalsePositiveScenario(unittest.TestCase):
    """
    Test the complete scenario described in Issue #258:
    Sherlock should correctly identify non-existent Mixcloud users.
    """

    def setUp(self):
        """Load the data.json file."""
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        possible_paths = [
            os.path.join(project_root, 'data.json'),
            os.path.join(test_dir, '..', 'data.json'),
            os.path.join(test_dir, 'data.json'),
            'data.json',
        ]
        
        self.data_json_path = None
        for path in possible_paths:
            if os.path.exists(path):
                self.data_json_path = os.path.abspath(path)
                break
        
        if self.data_json_path is None:
            self.fail("Could not find data.json file")
        
        with open(self.data_json_path, 'r', encoding='utf-8') as f:
            self.data = json.load(f)

    def test_mixcloud_configuration_prevents_false_positives(self):
        """
        Full regression test for Issue #258:
        The MixCloud configuration must use status_code detection via the API
        to prevent false positives when users don't exist.
        
        The buggy configuration used errorType='message' with errorMsg='Page Not Found',
        but since Mixcloud renders 404 via JavaScript, this message was never found
        in HTML, causing all lookups to appear as "found" (false positives).
        
        FAILS on buggy code
        PASSES on fixed code
        """
        self.assertIn('MixCloud', self.data)
        mixcloud = self.data['MixCloud']
        
        # The fix requires:
        # 1. errorType must be 'status_code' (not 'message')
        # 2. urlProbe must point to the API
        # 3. No errorMsg that would never be found in HTML
        
        error_type = mixcloud.get('errorType')
        url_probe = mixcloud.get('urlProbe', '')
        error_msg = mixcloud.get('errorMsg', '')
        
        issues = []
        
        if error_type != 'status_code':
            issues.append(
                f"errorType is '{error_type}' but should be 'status_code'"
            )
        
        if 'api.mixcloud.com' not in url_probe:
            issues.append(
                f"urlProbe is '{url_probe}' but should contain 'api.mixcloud.com'"
            )
        
        if error_msg == 'Page Not Found':
            issues.append(
                "errorMsg is 'Page Not Found' which is rendered via JavaScript "
                "and never present in HTML - this causes false positives"
            )
        
        if issues:
            self.fail(
                "MixCloud configuration will produce false positives (Issue #258):\n"
                + "\n".join(f"  - {issue}" for issue in issues)
            )


if __name__ == '__main__':
    unittest.main()
