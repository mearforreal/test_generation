# Suggested file path: tests/test_leasehackr_site_addition.py

import json
import os
import unittest


class TestLeasehackrSiteAddition(unittest.TestCase):
    """Regression tests for GitHub Issue #438 - Add search 'leasehackr'"""

    def setUp(self):
        """Load the data.json file."""
        # Try to find data.json relative to this test file or project root
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        data_json_paths = [
            os.path.join(project_root, 'data.json'),
            os.path.join(test_dir, 'data.json'),
            'data.json',
        ]
        
        self.data = None
        for path in data_json_paths:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                break
        
        if self.data is None:
            self.fail("Could not find data.json file")

    def test_leasehackr_site_exists(self):
        """Test that 'leasehackr' site entry exists in data.json (Issue #438)."""
        self.assertIn(
            'leasehackr',
            self.data,
            "Site 'leasehackr' should be present in data.json but was not found"
        )

    def test_leasehackr_url(self):
        """Test that 'leasehackr' has the correct URL template."""
        self.assertIn('leasehackr', self.data)
        site = self.data['leasehackr']
        self.assertEqual(
            site.get('url'),
            'https://forum.leasehackr.com/u/{}/summary/',
            "leasehackr URL should be 'https://forum.leasehackr.com/u/{}/summary/'"
        )

    def test_leasehackr_url_main(self):
        """Test that 'leasehackr' has the correct main URL."""
        self.assertIn('leasehackr', self.data)
        site = self.data['leasehackr']
        self.assertEqual(
            site.get('urlMain'),
            'https://forum.leasehackr.com/',
            "leasehackr urlMain should be 'https://forum.leasehackr.com/'"
        )

    def test_leasehackr_error_type(self):
        """Test that 'leasehackr' has the correct error type."""
        self.assertIn('leasehackr', self.data)
        site = self.data['leasehackr']
        self.assertEqual(
            site.get('errorType'),
            'status_code',
            "leasehackr errorType should be 'status_code'"
        )

    def test_leasehackr_username_claimed(self):
        """Test that 'leasehackr' has the correct claimed username."""
        self.assertIn('leasehackr', self.data)
        site = self.data['leasehackr']
        self.assertEqual(
            site.get('username_claimed'),
            'adam',
            "leasehackr username_claimed should be 'adam'"
        )

    def test_leasehackr_username_unclaimed(self):
        """Test that 'leasehackr' has the correct unclaimed username."""
        self.assertIn('leasehackr', self.data)
        site = self.data['leasehackr']
        self.assertEqual(
            site.get('username_unclaimed'),
            'noonewouldeverusethis7',
            "leasehackr username_unclaimed should be 'noonewouldeverusethis7'"
        )

    def test_leasehackr_rank(self):
        """Test that 'leasehackr' has the correct rank."""
        self.assertIn('leasehackr', self.data)
        site = self.data['leasehackr']
        self.assertEqual(
            site.get('rank'),
            41594,
            "leasehackr rank should be 41594"
        )

    def test_all_new_sites_added(self):
        """Test that all 7 new sites from PR #444 are present in data.json."""
        new_sites = [
            'leasehackr',
            'babyRU',
            'babyblogRU',
            'TrashboxRU',
            'HackTheBox',
            'akniga',
            'GunsAndAmmo',
        ]
        for site_name in new_sites:
            self.assertIn(
                site_name,
                self.data,
                f"Site '{site_name}' should be present in data.json but was not found"
            )

    def test_data_json_is_valid_json(self):
        """Test that data.json is valid JSON (not truncated or malformed)."""
        # If we got here, data.json was loaded successfully
        self.assertIsInstance(self.data, dict)
        self.assertGreater(len(self.data), 0)

    def test_leasehackr_url_contains_placeholder(self):
        """Test that leasehackr URL contains the {} username placeholder."""
        self.assertIn('leasehackr', self.data)
        site = self.data['leasehackr']
        url = site.get('url', '')
        self.assertIn(
            '{}',
            url,
            "leasehackr URL should contain '{}' placeholder for username"
        )


if __name__ == '__main__':
    unittest.main()
