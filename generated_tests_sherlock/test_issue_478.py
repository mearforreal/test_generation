# Suggested file path: tests/test_data_json_sites.py

"""
Regression tests for GitHub Issue #478 and PR #486:
- Add "opensource" site to data.json
- Add "windy" site to data.json
- Add "uid" site to data.json
- Fix "interpals" error message in data.json
"""

import json
import os
import unittest


class TestDataJsonSites(unittest.TestCase):
    """Tests to verify data.json contains correct site entries."""

    def setUp(self):
        """Load data.json from the project root."""
        # Try to find data.json relative to this test file
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        data_json_path = os.path.join(project_root, 'data.json')
        if not os.path.exists(data_json_path):
            # Try current working directory
            data_json_path = 'data.json'
        
        with open(data_json_path, 'r', encoding='utf-8') as f:
            self.data = json.load(f)

    def test_opensource_site_exists(self):
        """Test that 'opensource' site entry exists in data.json (Issue #478)."""
        self.assertIn(
            'opensource',
            self.data,
            "The 'opensource' site should be present in data.json but is missing."
        )

    def test_opensource_site_url(self):
        """Test that 'opensource' site has the correct URL format."""
        self.assertIn('opensource', self.data)
        site = self.data['opensource']
        self.assertEqual(
            site.get('url'),
            'https://opensource.com/users/{}',
            "The 'opensource' site URL should be 'https://opensource.com/users/{}'."
        )

    def test_opensource_site_url_main(self):
        """Test that 'opensource' site has the correct main URL."""
        self.assertIn('opensource', self.data)
        site = self.data['opensource']
        self.assertEqual(
            site.get('urlMain'),
            'https://opensource.com/',
            "The 'opensource' site urlMain should be 'https://opensource.com/'."
        )

    def test_opensource_site_error_type(self):
        """Test that 'opensource' site has status_code error type."""
        self.assertIn('opensource', self.data)
        site = self.data['opensource']
        self.assertEqual(
            site.get('errorType'),
            'status_code',
            "The 'opensource' site errorType should be 'status_code'."
        )

    def test_opensource_site_username_claimed(self):
        """Test that 'opensource' site has 'red' as the claimed username."""
        self.assertIn('opensource', self.data)
        site = self.data['opensource']
        self.assertEqual(
            site.get('username_claimed'),
            'red',
            "The 'opensource' site username_claimed should be 'red'."
        )

    def test_opensource_site_username_unclaimed(self):
        """Test that 'opensource' site has correct unclaimed username."""
        self.assertIn('opensource', self.data)
        site = self.data['opensource']
        self.assertEqual(
            site.get('username_unclaimed'),
            'noonewouldeverusethis7',
            "The 'opensource' site username_unclaimed should be 'noonewouldeverusethis7'."
        )

    def test_windy_site_exists(self):
        """Test that 'windy' site entry exists in data.json (PR #486)."""
        self.assertIn(
            'windy',
            self.data,
            "The 'windy' site should be present in data.json but is missing."
        )

    def test_windy_site_url(self):
        """Test that 'windy' site has the correct URL format."""
        self.assertIn('windy', self.data)
        site = self.data['windy']
        self.assertEqual(
            site.get('url'),
            'https://community.windy.com/user/{}',
            "The 'windy' site URL should be 'https://community.windy.com/user/{}'."
        )

    def test_windy_site_url_main(self):
        """Test that 'windy' site has the correct main URL."""
        self.assertIn('windy', self.data)
        site = self.data['windy']
        self.assertEqual(
            site.get('urlMain'),
            'https://windy.com/',
            "The 'windy' site urlMain should be 'https://windy.com/'."
        )

    def test_uid_site_exists(self):
        """Test that 'uid' site entry exists in data.json (PR #486)."""
        self.assertIn(
            'uid',
            self.data,
            "The 'uid' site should be present in data.json but is missing."
        )

    def test_uid_site_url(self):
        """Test that 'uid' site has the correct URL format."""
        self.assertIn('uid', self.data)
        site = self.data['uid']
        self.assertEqual(
            site.get('url'),
            'http://uid.me/{}',
            "The 'uid' site URL should be 'http://uid.me/{}'."
        )

    def test_uid_site_url_main(self):
        """Test that 'uid' site has the correct main URL."""
        self.assertIn('uid', self.data)
        site = self.data['uid']
        self.assertEqual(
            site.get('urlMain'),
            'https://uid.me/',
            "The 'uid' site urlMain should be 'https://uid.me/'."
        )

    def test_interpals_error_message_fixed(self):
        """Test that 'interpals' has the corrected error message (PR #486 fix)."""
        self.assertIn('interpals', self.data)
        site = self.data['interpals']
        error_msg = site.get('errorMsg', '')
        self.assertEqual(
            error_msg,
            'The requested user does not exist or is inactive',
            f"The 'interpals' errorMsg should be 'The requested user does not exist or is inactive', "
            f"but got: '{error_msg}'. The old buggy message was 'User not found.'"
        )

    def test_interpals_old_error_message_not_present(self):
        """Test that 'interpals' does NOT have the old incorrect error message."""
        self.assertIn('interpals', self.data)
        site = self.data['interpals']
        error_msg = site.get('errorMsg', '')
        self.assertNotEqual(
            error_msg,
            'User not found.',
            "The 'interpals' errorMsg should NOT be 'User not found.' - this is the buggy value."
        )

    def test_total_site_count_increased(self):
        """Test that data.json has at least 272 sites (3 new sites added)."""
        # Before fix: 269 sites, after fix: 273 sites (4 new: opensource, windy, uid, plus allmylinks moved)
        # We check for at least 272 to account for the 3 explicitly added new sites
        site_count = len(self.data)
        self.assertGreaterEqual(
            site_count,
            272,
            f"data.json should have at least 272 sites after adding opensource, windy, and uid. "
            f"Current count: {site_count}"
        )

    def test_opensource_site_rank(self):
        """Test that 'opensource' site has a valid rank value."""
        self.assertIn('opensource', self.data)
        site = self.data['opensource']
        self.assertIn('rank', site, "The 'opensource' site should have a 'rank' field.")
        self.assertIsInstance(site['rank'], int, "The 'opensource' site rank should be an integer.")
        self.assertGreater(site['rank'], 0, "The 'opensource' site rank should be positive.")


class TestVersionUpdate(unittest.TestCase):
    """Test that the version has been updated."""

    def test_version_updated(self):
        """Test that sherlock.py version is 0.10.1 (not 0.10.0)."""
        sherlock_path = 'sherlock.py'
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        full_path = os.path.join(project_root, 'sherlock.py')
        
        if os.path.exists(full_path):
            sherlock_path = full_path
        
        if not os.path.exists(sherlock_path):
            self.skipTest("sherlock.py not found, skipping version test.")
        
        with open(sherlock_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        self.assertIn(
            '__version__ = "0.10.1"',
            content,
            "sherlock.py version should be 0.10.1 after the fix."
        )
        self.assertNotIn(
            '__version__ = "0.10.0"',
            content,
            "sherlock.py should NOT have version 0.10.0 after the fix."
        )


if __name__ == '__main__':
    unittest.main()
