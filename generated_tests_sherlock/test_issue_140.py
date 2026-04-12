# tests/test_issue_140_false_positives.py
"""Regression Tests for GitHub Issue #140 - False Positives

This module contains regression tests to ensure that EyeEm, CreativeMarket,
and EVE Online do not produce false positives (i.e., reporting non-existent
usernames as found).

The bug was that these sites used incorrect error detection methods:
- EyeEm: used "status_code" instead of "response_url"
- CreativeMarket: used "status_code" instead of "response_url"
- EVE Online: used "message" instead of "response_url"

The fix changed these to use "response_url" detection with appropriate errorUrl
values.
"""
import unittest
import json
import os


class TestDataJsonConfiguration(unittest.TestCase):
    """Tests that verify the data.json configuration is correct for the
    sites affected by the false positive bug (Issue #140)."""

    def setUp(self):
        """Load the data.json file."""
        # Try to find data.json relative to the project root
        possible_paths = [
            'data.json',
            os.path.join(os.path.dirname(__file__), '..', 'data.json'),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data.json'),
        ]
        
        self.data = None
        for path in possible_paths:
            if os.path.exists(path):
                with open(path, 'r') as f:
                    self.data = json.load(f)
                break
        
        self.assertIsNotNone(self.data, "Could not find data.json")

    def test_eyeem_uses_response_url_detection(self):
        """Test that EyeEm uses response_url error detection method.
        
        Bug: EyeEm was using 'status_code' which caused false positives.
        Fix: Changed to 'response_url' with errorUrl set.
        """
        self.assertIn('EyeEm', self.data, "EyeEm entry should exist in data.json")
        eyeem = self.data['EyeEm']
        
        self.assertEqual(
            eyeem.get('errorType'),
            'response_url',
            "EyeEm errorType should be 'response_url' (was 'status_code' in buggy version)"
        )

    def test_eyeem_has_error_url(self):
        """Test that EyeEm has an errorUrl configured.
        
        Bug: EyeEm was missing errorUrl when using status_code detection.
        Fix: Added errorUrl = 'https://www.eyeem.com/'
        """
        self.assertIn('EyeEm', self.data, "EyeEm entry should exist in data.json")
        eyeem = self.data['EyeEm']
        
        self.assertIn(
            'errorUrl',
            eyeem,
            "EyeEm should have 'errorUrl' field for response_url detection"
        )
        self.assertEqual(
            eyeem.get('errorUrl'),
            'https://www.eyeem.com/',
            "EyeEm errorUrl should be 'https://www.eyeem.com/'"
        )

    def test_creative_market_uses_response_url_detection(self):
        """Test that CreativeMarket uses response_url error detection method.
        
        Bug: CreativeMarket was using 'status_code' which caused false positives.
        Fix: Changed to 'response_url' with errorUrl set.
        """
        self.assertIn('CreativeMarket', self.data, "CreativeMarket entry should exist in data.json")
        creative_market = self.data['CreativeMarket']
        
        self.assertEqual(
            creative_market.get('errorType'),
            'response_url',
            "CreativeMarket errorType should be 'response_url' (was 'status_code' in buggy version)"
        )

    def test_creative_market_has_error_url(self):
        """Test that CreativeMarket has an errorUrl configured.
        
        Bug: CreativeMarket was missing errorUrl when using status_code detection.
        Fix: Added errorUrl = 'https://www.creativemarket.com/'
        """
        self.assertIn('CreativeMarket', self.data, "CreativeMarket entry should exist in data.json")
        creative_market = self.data['CreativeMarket']
        
        self.assertIn(
            'errorUrl',
            creative_market,
            "CreativeMarket should have 'errorUrl' field for response_url detection"
        )
        self.assertEqual(
            creative_market.get('errorUrl'),
            'https://www.creativemarket.com/',
            "CreativeMarket errorUrl should be 'https://www.creativemarket.com/'"
        )

    def test_eve_online_uses_response_url_detection(self):
        """Test that EVE Online uses response_url error detection method.
        
        Bug: EVE Online was using 'message' detection with error message
             'No results found with your search...' which caused false positives.
        Fix: Changed to 'response_url' with errorUrl set.
        """
        self.assertIn('EVE Online', self.data, "EVE Online entry should exist in data.json")
        eve_online = self.data['EVE Online']
        
        self.assertEqual(
            eve_online.get('errorType'),
            'response_url',
            "EVE Online errorType should be 'response_url' (was 'message' in buggy version)"
        )

    def test_eve_online_has_error_url(self):
        """Test that EVE Online has an errorUrl configured.
        
        Bug: EVE Online was using errorMsg instead of errorUrl.
        Fix: Added errorUrl = 'https://eveonline.com'
        """
        self.assertIn('EVE Online', self.data, "EVE Online entry should exist in data.json")
        eve_online = self.data['EVE Online']
        
        self.assertIn(
            'errorUrl',
            eve_online,
            "EVE Online should have 'errorUrl' field for response_url detection"
        )
        self.assertEqual(
            eve_online.get('errorUrl'),
            'https://eveonline.com',
            "EVE Online errorUrl should be 'https://eveonline.com'"
        )

    def test_eve_online_does_not_use_message_detection(self):
        """Test that EVE Online does not use the old 'message' error type.
        
        Bug: EVE Online was using errorMsg = 'No results found with your search...'
             with errorType = 'message', causing false positives.
        Fix: Removed message-based detection in favor of response_url.
        """
        self.assertIn('EVE Online', self.data, "EVE Online entry should exist in data.json")
        eve_online = self.data['EVE Online']
        
        self.assertNotEqual(
            eve_online.get('errorType'),
            'message',
            "EVE Online should NOT use 'message' error type (caused false positives)"
        )
        
        # The old buggy errorMsg should not be present or not be used
        if 'errorMsg' in eve_online:
            # If errorMsg exists, errorType should not be 'message'
            self.assertNotEqual(
                eve_online.get('errorType'),
                'message',
                "EVE Online should not use errorMsg-based detection"
            )

    def test_eve_online_url_format(self):
        """Test that EVE Online uses the updated URL format.
        
        Bug: EVE Online was using 'https://evewho.com/search/{}' URL.
        Fix: Changed to 'https://evewho.com/pilot/{}/'
        """
        self.assertIn('EVE Online', self.data, "EVE Online entry should exist in data.json")
        eve_online = self.data['EVE Online']
        
        self.assertEqual(
            eve_online.get('url'),
            'https://evewho.com/pilot/{}/',
            "EVE Online URL should use '/pilot/{}/' format (was '/search/{}' in buggy version)"
        )

    def test_eyeem_does_not_use_status_code_detection(self):
        """Test that EyeEm no longer uses status_code detection.
        
        Bug: EyeEm was using 'status_code' errorType causing false positives.
        """
        self.assertIn('EyeEm', self.data, "EyeEm entry should exist in data.json")
        eyeem = self.data['EyeEm']
        
        self.assertNotEqual(
            eyeem.get('errorType'),
            'status_code',
            "EyeEm should NOT use 'status_code' error type (caused false positives)"
        )

    def test_creative_market_does_not_use_status_code_detection(self):
        """Test that CreativeMarket no longer uses status_code detection.
        
        Bug: CreativeMarket was using 'status_code' errorType causing false positives.
        """
        self.assertIn('CreativeMarket', self.data, "CreativeMarket entry should exist in data.json")
        creative_market = self.data['CreativeMarket']
        
        self.assertNotEqual(
            creative_market.get('errorType'),
            'status_code',
            "CreativeMarket should NOT use 'status_code' error type (caused false positives)"
        )


class SherlockFalsePositiveCoverageTests(unittest.TestCase):
    """Integration-style tests that verify EyeEm, CreativeMarket, and EVE Online
    are included in the response_url coverage tests."""

    def setUp(self):
        """Load the data.json file."""
        possible_paths = [
            'data.json',
            os.path.join(os.path.dirname(__file__), '..', 'data.json'),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data.json'),
        ]
        
        self.data = None
        for path in possible_paths:
            if os.path.exists(path):
                with open(path, 'r') as f:
                    self.data = json.load(f)
                break
        
        self.assertIsNotNone(self.data, "Could not find data.json")

    def _get_response_url_sites(self):
        """Get all sites that use response_url detection."""
        return {
            name: config 
            for name, config in self.data.items() 
            if config.get('errorType') == 'response_url'
        }

    def test_eyeem_in_response_url_sites(self):
        """Test that EyeEm is among sites using response_url detection.
        
        This verifies the fix for Issue #140 where EyeEm caused false positives.
        """
        response_url_sites = self._get_response_url_sites()
        self.assertIn(
            'EyeEm',
            response_url_sites,
            "EyeEm should be using response_url detection to prevent false positives"
        )

    def test_creative_market_in_response_url_sites(self):
        """Test that CreativeMarket is among sites using response_url detection.
        
        This verifies the fix for Issue #140 where CreativeMarket caused false positives.
        """
        response_url_sites = self._get_response_url_sites()
        self.assertIn(
            'CreativeMarket',
            response_url_sites,
            "CreativeMarket should be using response_url detection to prevent false positives"
        )

    def test_eve_online_in_response_url_sites(self):
        """Test that EVE Online is among sites using response_url detection.
        
        This verifies the fix for Issue #140 where EVE Online caused false positives.
        """
        response_url_sites = self._get_response_url_sites()
        self.assertIn(
            'EVE Online',
            response_url_sites,
            "EVE Online should be using response_url detection to prevent false positives"
        )

    def test_all_response_url_sites_have_error_url(self):
        """Test that all sites using response_url detection have an errorUrl field.
        
        This is a sanity check to ensure that EyeEm, CreativeMarket, and EVE Online
        (and any other response_url sites) have the required errorUrl field.
        """
        response_url_sites = self._get_response_url_sites()
        
        for site_name, config in response_url_sites.items():
            self.assertIn(
                'errorUrl',
                config,
                f"Site '{site_name}' uses response_url detection but is missing 'errorUrl' field"
            )


if __name__ == '__main__':
    unittest.main()
