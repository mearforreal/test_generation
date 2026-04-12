# Suggested file path: tests/test_twitter_url_fix.py

"""
Regression test for GitHub Issue #610 / PR #684:
Twitter URL should use mobile.twitter.com instead of www.twitter.com
to avoid false positives (desktop site returns 200 regardless of user existence).
"""

import json
import os
import unittest


class TestTwitterURLFix(unittest.TestCase):
    """Tests that the Twitter entry in data.json uses mobile.twitter.com URLs."""

    def setUp(self):
        """Load the data.json file."""
        # Try to find data.json relative to this test file
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        possible_paths = [
            os.path.join(project_root, "sherlock", "resources", "data.json"),
            os.path.join(project_root, "data.json"),
            os.path.join(test_dir, "..", "sherlock", "resources", "data.json"),
            os.path.join(test_dir, "..", "data.json"),
        ]
        
        self.data_json_path = None
        for path in possible_paths:
            if os.path.exists(path):
                self.data_json_path = path
                break
        
        if self.data_json_path is None:
            self.skipTest("data.json not found in expected locations")
        
        with open(self.data_json_path, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def test_twitter_entry_exists(self):
        """Ensure the Twitter entry exists in data.json."""
        self.assertIn("Twitter", self.data, 
                      "Twitter entry should exist in data.json")

    def test_twitter_url_uses_mobile_subdomain(self):
        """
        Twitter URL should use mobile.twitter.com, not www.twitter.com.
        
        The buggy version used https://www.twitter.com/{} which returns 200
        for any username (even non-existent ones), causing false positives.
        The fix changes it to https://mobile.twitter.com/{} which correctly
        returns 404 for non-existent users.
        """
        twitter_entry = self.data.get("Twitter", {})
        url = twitter_entry.get("url", "")
        
        self.assertNotIn(
            "www.twitter.com",
            url,
            "Twitter URL should NOT use www.twitter.com as it causes false positives "
            "(returns 200 for all usernames). Should use mobile.twitter.com instead."
        )
        self.assertIn(
            "mobile.twitter.com",
            url,
            "Twitter URL should use mobile.twitter.com to correctly detect "
            "non-existent users (www.twitter.com always returns 200)."
        )

    def test_twitter_url_main_uses_mobile_subdomain(self):
        """
        Twitter urlMain should use mobile.twitter.com, not www.twitter.com.
        
        The buggy version used https://www.twitter.com/ as urlMain.
        The fix changes it to https://mobile.twitter.com/.
        """
        twitter_entry = self.data.get("Twitter", {})
        url_main = twitter_entry.get("urlMain", "")
        
        self.assertNotIn(
            "www.twitter.com",
            url_main,
            "Twitter urlMain should NOT use www.twitter.com. "
            "Should use mobile.twitter.com instead."
        )
        self.assertIn(
            "mobile.twitter.com",
            url_main,
            "Twitter urlMain should use mobile.twitter.com."
        )

    def test_twitter_url_format(self):
        """
        Verify the exact expected Twitter URL format after the fix.
        """
        twitter_entry = self.data.get("Twitter", {})
        url = twitter_entry.get("url", "")
        url_main = twitter_entry.get("urlMain", "")
        
        self.assertEqual(
            url,
            "https://mobile.twitter.com/{}",
            f"Twitter url should be 'https://mobile.twitter.com/{{}}' but got '{url}'"
        )
        self.assertEqual(
            url_main,
            "https://mobile.twitter.com/",
            f"Twitter urlMain should be 'https://mobile.twitter.com/' but got '{url_main}'"
        )

    def test_twitter_url_does_not_use_desktop_site(self):
        """
        The desktop Twitter site (www.twitter.com) always returns HTTP 200
        regardless of whether a user exists, making status_code error type
        detection unreliable. This test ensures we are not using the desktop URL.
        """
        twitter_entry = self.data.get("Twitter", {})
        url = twitter_entry.get("url", "")
        
        # The buggy URL pattern
        buggy_url_pattern = "https://www.twitter.com/{}"
        
        self.assertNotEqual(
            url,
            buggy_url_pattern,
            "Twitter URL must not be the desktop site URL 'https://www.twitter.com/{}' "
            "which returns HTTP 200 for all usernames causing false positives."
        )


class TestDataJsonIntegrity(unittest.TestCase):
    """Additional integrity tests for data.json related to the fix."""

    def setUp(self):
        """Load the data.json file."""
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        possible_paths = [
            os.path.join(project_root, "sherlock", "resources", "data.json"),
            os.path.join(project_root, "data.json"),
            os.path.join(test_dir, "..", "sherlock", "resources", "data.json"),
            os.path.join(test_dir, "..", "data.json"),
        ]
        
        self.data_json_path = None
        for path in possible_paths:
            if os.path.exists(path):
                self.data_json_path = path
                break
        
        if self.data_json_path is None:
            self.skipTest("data.json not found in expected locations")
        
        with open(self.data_json_path, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def test_no_www_twitter_urls_in_data(self):
        """
        Ensure no site entry uses www.twitter.com URLs.
        After the fix, www.twitter.com should not appear in any URL fields.
        """
        for site_name, site_data in self.data.items():
            if "Twitter" in site_name or "twitter" in site_name.lower():
                url = site_data.get("url", "")
                url_main = site_data.get("urlMain", "")
                
                self.assertNotIn(
                    "www.twitter.com",
                    url,
                    f"Site '{site_name}' URL should not use www.twitter.com: {url}"
                )
                self.assertNotIn(
                    "www.twitter.com",
                    url_main,
                    f"Site '{site_name}' urlMain should not use www.twitter.com: {url_main}"
                )


if __name__ == "__main__":
    unittest.main()
