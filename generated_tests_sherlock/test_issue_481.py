# Suggested file path: tests/test_data_json_sites.py

"""
Regression tests for GitHub Issue #481 and PR #486:
- Verify "uid" site is present in data.json with correct configuration
- Verify "windy" site is present in data.json
- Verify "opensource" site is present in data.json
- Verify "interpals" has the correct error message
- Verify "allmylinks" is present in data.json (moved to correct alphabetical position)
"""

import json
import os
import unittest


class TestDataJsonSites(unittest.TestCase):
    """Tests for data.json site configurations added/fixed in PR #486."""

    @classmethod
    def setUpClass(cls):
        """Load data.json once for all tests."""
        # Find data.json relative to this test file or from the repo root
        test_dir = os.path.dirname(os.path.abspath(__file__))
        repo_root = os.path.dirname(test_dir)
        
        data_json_path = os.path.join(repo_root, 'data.json')
        if not os.path.exists(data_json_path):
            # Try current working directory
            data_json_path = 'data.json'
        
        with open(data_json_path, 'r', encoding='utf-8') as f:
            cls.data = json.load(f)

    def test_uid_site_exists(self):
        """Test that 'uid' site is present in data.json (Issue #481)."""
        self.assertIn('uid', self.data,
                      "Site 'uid' should be present in data.json")

    def test_uid_site_url(self):
        """Test that 'uid' site has correct URL with http (not https)."""
        self.assertIn('uid', self.data)
        uid_entry = self.data['uid']
        self.assertEqual(uid_entry['url'], 'http://uid.me/{}',
                         "uid URL should be 'http://uid.me/{}' (http, not https)")

    def test_uid_site_url_main(self):
        """Test that 'uid' site has correct urlMain."""
        self.assertIn('uid', self.data)
        uid_entry = self.data['uid']
        self.assertEqual(uid_entry['urlMain'], 'https://uid.me/',
                         "uid urlMain should be 'https://uid.me/'")

    def test_uid_site_error_type(self):
        """Test that 'uid' site uses status_code error type."""
        self.assertIn('uid', self.data)
        uid_entry = self.data['uid']
        self.assertEqual(uid_entry['errorType'], 'status_code',
                         "uid errorType should be 'status_code'")

    def test_uid_site_username_claimed(self):
        """Test that 'uid' site has correct username_claimed."""
        self.assertIn('uid', self.data)
        uid_entry = self.data['uid']
        self.assertEqual(uid_entry['username_claimed'], 'blue',
                         "uid username_claimed should be 'blue'")

    def test_uid_site_username_unclaimed(self):
        """Test that 'uid' site has correct username_unclaimed."""
        self.assertIn('uid', self.data)
        uid_entry = self.data['uid']
        self.assertEqual(uid_entry['username_unclaimed'], 'noonewouldeverusethis7',
                         "uid username_unclaimed should be 'noonewouldeverusethis7'")

    def test_uid_url_uses_http_not_https(self):
        """Test that 'uid' URL explicitly uses http:// (not https://)."""
        self.assertIn('uid', self.data)
        uid_entry = self.data['uid']
        url = uid_entry['url']
        self.assertTrue(url.startswith('http://'),
                        f"uid URL should start with 'http://', got: {url}")
        self.assertFalse(url.startswith('https://'),
                         f"uid URL should NOT start with 'https://', got: {url}")

    def test_windy_site_exists(self):
        """Test that 'windy' site is present in data.json (PR #486)."""
        self.assertIn('windy', self.data,
                      "Site 'windy' should be present in data.json")

    def test_windy_site_url(self):
        """Test that 'windy' site has correct URL."""
        self.assertIn('windy', self.data)
        windy_entry = self.data['windy']
        self.assertEqual(windy_entry['url'], 'https://community.windy.com/user/{}',
                         "windy URL should be 'https://community.windy.com/user/{}'")

    def test_windy_site_url_main(self):
        """Test that 'windy' site has correct urlMain."""
        self.assertIn('windy', self.data)
        windy_entry = self.data['windy']
        self.assertEqual(windy_entry['urlMain'], 'https://windy.com/',
                         "windy urlMain should be 'https://windy.com/'")

    def test_opensource_site_exists(self):
        """Test that 'opensource' site is present in data.json (PR #486)."""
        self.assertIn('opensource', self.data,
                      "Site 'opensource' should be present in data.json")

    def test_opensource_site_url(self):
        """Test that 'opensource' site has correct URL."""
        self.assertIn('opensource', self.data)
        opensource_entry = self.data['opensource']
        self.assertEqual(opensource_entry['url'], 'https://opensource.com/users/{}',
                         "opensource URL should be 'https://opensource.com/users/{}'")

    def test_interpals_error_message_fixed(self):
        """Test that 'interpals' has the corrected error message (PR #486 fix)."""
        self.assertIn('interpals', self.data)
        interpals_entry = self.data['interpals']
        # Fixed error message
        self.assertEqual(interpals_entry['errorMsg'],
                         'The requested user does not exist or is inactive',
                         "interpals errorMsg should be 'The requested user does not exist or is inactive'")
        # Should NOT have the old incorrect error message
        self.assertNotEqual(interpals_entry['errorMsg'], 'User not found.',
                            "interpals errorMsg should not be the old 'User not found.'")

    def test_allmylinks_site_exists(self):
        """Test that 'allmylinks' site is present in data.json."""
        self.assertIn('allmylinks', self.data,
                      "Site 'allmylinks' should be present in data.json")

    def test_total_site_count_increased(self):
        """Test that total site count reflects additions (should be >= 273)."""
        site_count = len(self.data)
        self.assertGreaterEqual(site_count, 273,
                                f"Expected at least 273 sites after PR #486, got {site_count}")

    def test_uid_rank_is_set(self):
        """Test that 'uid' has a rank set."""
        self.assertIn('uid', self.data)
        uid_entry = self.data['uid']
        self.assertIn('rank', uid_entry,
                      "uid entry should have a 'rank' field")
        self.assertIsInstance(uid_entry['rank'], int,
                              "uid rank should be an integer")

    def test_windy_error_type(self):
        """Test that 'windy' site uses status_code error type."""
        self.assertIn('windy', self.data)
        windy_entry = self.data['windy']
        self.assertEqual(windy_entry['errorType'], 'status_code',
                         "windy errorType should be 'status_code'")

    def test_opensource_error_type(self):
        """Test that 'opensource' site uses status_code error type."""
        self.assertIn('opensource', self.data)
        opensource_entry = self.data['opensource']
        self.assertEqual(opensource_entry['errorType'], 'status_code',
                         "opensource errorType should be 'status_code'")


class TestSherlockVersion(unittest.TestCase):
    """Test that sherlock.py version was updated."""

    def test_version_updated(self):
        """Test that sherlock.py version is 0.10.1 (updated in PR #486)."""
        test_dir = os.path.dirname(os.path.abspath(__file__))
        repo_root = os.path.dirname(test_dir)
        
        sherlock_path = os.path.join(repo_root, 'sherlock.py')
        if not os.path.exists(sherlock_path):
            sherlock_path = 'sherlock.py'
        
        with open(sherlock_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        self.assertIn('__version__ = "0.10.1"', content,
                      "sherlock.py should have version 0.10.1 after PR #486")
        self.assertNotIn('__version__ = "0.10.0"', content,
                         "sherlock.py should NOT have old version 0.10.0 after PR #486")


if __name__ == '__main__':
    unittest.main()
