# Suggested file path: tests/test_facebook_fix.py

"""
Regression test for GitHub Issue #725 / PR #737:
Facebook False Positive Fix - Username shows as not found although it exists.

The bug was that Facebook's entry used "errorType": "status_code" which caused
false negatives because Facebook returns 200 status even for private/restricted
profiles. The fix changes it to use "errorType": "message" with a specific error
message and a different probe URL (videos endpoint).
"""

import json
import os
import unittest


def load_data_json():
    """Load the data.json file from the sherlock resources directory."""
    # Try multiple possible paths
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock', 'resources', 'data.json'),
        'sherlock/resources/data.json',
        'data.json',
    ]
    
    for path in possible_paths:
        normalized = os.path.normpath(path)
        if os.path.exists(normalized):
            with open(normalized, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(
        "Could not find data.json. Tried: {}".format(possible_paths)
    )


class TestFacebookFalsePositiveFix(unittest.TestCase):
    """Tests to verify the Facebook false positive fix is applied correctly."""

    def setUp(self):
        """Load the data.json configuration."""
        self.data = load_data_json()
        self.facebook_config = self.data.get('Facebook', {})

    def test_facebook_entry_exists(self):
        """Ensure Facebook entry exists in data.json."""
        self.assertIn('Facebook', self.data, 
                      "Facebook entry must exist in data.json")

    def test_facebook_error_type_is_message_not_status_code(self):
        """
        BUG: Facebook used 'errorType': 'status_code' which caused false negatives
        because Facebook returns HTTP 200 even for profiles that exist but have
        privacy restrictions.
        
        FIX: Changed to 'errorType': 'message' so that a specific error message
        can be checked instead of relying on HTTP status codes.
        
        FAILS on buggy code (errorType == 'status_code')
        PASSES on fixed code (errorType == 'message')
        """
        error_type = self.facebook_config.get('errorType')
        self.assertEqual(
            error_type, 
            'message',
            "Facebook errorType should be 'message' (not 'status_code') to avoid "
            "false negatives caused by Facebook returning HTTP 200 for existing "
            "profiles with privacy restrictions. Got: '{}'".format(error_type)
        )

    def test_facebook_has_error_message(self):
        """
        BUG: Facebook used 'status_code' error detection which had no error message.
        
        FIX: Added 'errorMsg': 'This page isn't available' which is shown only
        when a profile genuinely does not exist.
        
        FAILS on buggy code (no errorMsg field)
        PASSES on fixed code (errorMsg is present)
        """
        self.assertIn(
            'errorMsg',
            self.facebook_config,
            "Facebook config must have an 'errorMsg' field for message-based "
            "error detection to work correctly."
        )

    def test_facebook_error_message_correct_value(self):
        """
        Verify the error message is set to the correct value that Facebook
        shows when a profile does not exist.
        
        FAILS on buggy code (no errorMsg field)
        PASSES on fixed code (errorMsg == "This page isn't available")
        """
        error_msg = self.facebook_config.get('errorMsg', '')
        self.assertEqual(
            error_msg,
            "This page isn't available",
            "Facebook errorMsg should be 'This page isn\\'t available' - the message "
            "Facebook shows for non-existent profiles. Got: '{}'".format(error_msg)
        )

    def test_facebook_has_url_probe(self):
        """
        BUG: Facebook used the standard profile URL which returns HTTP 200 for
        existing profiles with privacy settings, making them appear non-existent.
        
        FIX: Added 'urlProbe' pointing to the videos endpoint
        (https://www.facebook.com/{}/videos/) which correctly distinguishes between
        existing profiles (shows login required) and non-existent profiles 
        (shows "This page isn't available").
        
        FAILS on buggy code (no urlProbe field)
        PASSES on fixed code (urlProbe is present)
        """
        self.assertIn(
            'urlProbe',
            self.facebook_config,
            "Facebook config must have a 'urlProbe' field pointing to the videos "
            "endpoint to correctly detect profile existence."
        )

    def test_facebook_url_probe_is_videos_endpoint(self):
        """
        Verify the probe URL is correctly set to the videos endpoint.
        
        FAILS on buggy code (no urlProbe field)
        PASSES on fixed code (urlProbe uses /videos/ path)
        """
        url_probe = self.facebook_config.get('urlProbe', '')
        self.assertIn(
            '/videos/',
            url_probe,
            "Facebook urlProbe should point to the videos endpoint "
            "(https://www.facebook.com/{{}}/videos/) to correctly detect profile "
            "existence. Got: '{}'".format(url_probe)
        )

    def test_facebook_url_probe_format(self):
        """
        Verify the exact format of the probe URL.
        
        FAILS on buggy code (no urlProbe field)
        PASSES on fixed code (urlProbe == 'https://www.facebook.com/{}/videos/')
        """
        url_probe = self.facebook_config.get('urlProbe', '')
        self.assertEqual(
            url_probe,
            'https://www.facebook.com/{}/videos/',
            "Facebook urlProbe should be 'https://www.facebook.com/{{}}/videos/'. "
            "Got: '{}'".format(url_probe)
        )

    def test_facebook_not_using_status_code_detection(self):
        """
        Comprehensive check that Facebook is NOT using status_code detection
        (which caused the false positive bug).
        
        FAILS on buggy code (errorType == 'status_code')
        PASSES on fixed code (errorType != 'status_code')
        """
        error_type = self.facebook_config.get('errorType')
        self.assertNotEqual(
            error_type,
            'status_code',
            "Facebook must NOT use 'status_code' error detection. This caused "
            "false negatives because Facebook returns HTTP 200 for existing profiles "
            "with privacy settings, making Sherlock incorrectly report them as "
            "not found (Issue #725)."
        )

    def test_facebook_configuration_complete_for_message_based_detection(self):
        """
        Integration test: verify that all required fields for message-based
        detection are present and correctly configured.
        
        FAILS on buggy code (missing errorMsg and urlProbe, wrong errorType)
        PASSES on fixed code (all fields correctly set)
        """
        errors = []
        
        # Check errorType
        if self.facebook_config.get('errorType') != 'message':
            errors.append(
                "errorType should be 'message', got: '{}'".format(
                    self.facebook_config.get('errorType')
                )
            )
        
        # Check errorMsg exists
        if 'errorMsg' not in self.facebook_config:
            errors.append("errorMsg field is missing")
        
        # Check urlProbe exists  
        if 'urlProbe' not in self.facebook_config:
            errors.append("urlProbe field is missing")
        
        # Check urlProbe uses videos endpoint
        url_probe = self.facebook_config.get('urlProbe', '')
        if '/videos/' not in url_probe:
            errors.append(
                "urlProbe should use /videos/ endpoint, got: '{}'".format(url_probe)
            )
        
        self.assertEqual(
            errors, [],
            "Facebook configuration is incomplete for proper username detection. "
            "Errors: {}".format('; '.join(errors))
        )


if __name__ == '__main__':
    unittest.main()
