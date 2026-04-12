# Suggested file path: tests/test_twitter_data_json.py

import json
import os
import unittest


class TestTwitterDataJson(unittest.TestCase):
    """Regression test for GitHub Issue #913:
    Twitter always returns 'not found!' even though the username exists.
    
    The bug was caused by an empty User-Agent header being set in the Twitter
    entry of data.json, which caused Twitter to return a 404 response.
    The fix removes the empty headers configuration.
    """

    def setUp(self):
        """Load the data.json file."""
        # Try multiple possible paths to find data.json
        possible_paths = [
            os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
            os.path.join(os.path.dirname(__file__), '..', 'data.json'),
            os.path.join(os.path.dirname(__file__), 'resources', 'data.json'),
            os.path.join('sherlock', 'resources', 'data.json'),
            os.path.join('data.json'),
        ]
        
        self.data = None
        for path in possible_paths:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                break
        
        if self.data is None:
            self.fail("Could not find data.json in any expected location")

    def test_twitter_entry_exists(self):
        """Verify that the Twitter entry exists in data.json."""
        self.assertIn('Twitter', self.data, 
                      "Twitter entry should exist in data.json")

    def test_twitter_has_no_empty_user_agent_header(self):
        """
        Regression test for Issue #913: Twitter entry should NOT have
        an empty User-Agent header that causes false negatives.
        
        The buggy version had:
            "headers": {
                "User-Agent": ""
            }
        
        An empty User-Agent causes Twitter to return 404 for valid usernames.
        The fix removes the headers configuration entirely.
        """
        twitter_entry = self.data.get('Twitter', {})
        
        # The buggy code had a 'headers' key with an empty User-Agent
        if 'headers' in twitter_entry:
            headers = twitter_entry['headers']
            # If headers exist, User-Agent should not be empty string
            self.assertNotEqual(
                headers.get('User-Agent', 'not_set'),
                '',
                "Twitter entry should not have an empty User-Agent header. "
                "An empty User-Agent causes Twitter to return 404 for valid usernames, "
                "resulting in false negatives (Issue #913)."
            )

    def test_twitter_no_headers_with_empty_user_agent(self):
        """
        Regression test for Issue #913: Verify the specific buggy configuration
        is not present. The bug was an empty User-Agent header in Twitter's entry.
        
        FAILS on buggy code (has headers with empty User-Agent).
        PASSES on fixed code (headers section removed).
        """
        twitter_entry = self.data.get('Twitter', {})
        
        # Check that we don't have the exact buggy configuration:
        # headers: { "User-Agent": "" }
        has_empty_user_agent_header = (
            'headers' in twitter_entry and
            isinstance(twitter_entry.get('headers'), dict) and
            twitter_entry['headers'].get('User-Agent') == ''
        )
        
        self.assertFalse(
            has_empty_user_agent_header,
            "Twitter entry must not have an empty User-Agent header ('User-Agent': ''). "
            "This configuration causes Twitter to return 404 for valid usernames, "
            "resulting in false negatives. See GitHub Issue #913 and PR #919."
        )

    def test_twitter_url_is_mobile(self):
        """Verify Twitter URL uses mobile.twitter.com as expected."""
        twitter_entry = self.data.get('Twitter', {})
        url = twitter_entry.get('url', '')
        self.assertIn('mobile.twitter.com', url,
                      "Twitter URL should use mobile.twitter.com")

    def test_twitter_error_type_is_status_code(self):
        """Verify Twitter uses status_code error detection."""
        twitter_entry = self.data.get('Twitter', {})
        self.assertEqual(
            twitter_entry.get('errorType'), 
            'status_code',
            "Twitter entry should use 'status_code' errorType"
        )


if __name__ == '__main__':
    unittest.main()
