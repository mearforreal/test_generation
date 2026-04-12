# Suggested file path: tests/test_hackthebox_site.py

import json
import os
import unittest


class TestHackTheBoxSitePresence(unittest.TestCase):
    """Regression tests for GitHub Issue #437 - Add search 'HackTheBox'"""

    def setUp(self):
        """Load the data.json file."""
        # Try to find data.json relative to the test file or project root
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        data_json_path = os.path.join(project_root, 'data.json')
        if not os.path.exists(data_json_path):
            # Try current directory
            data_json_path = os.path.join(os.getcwd(), 'data.json')
        
        with open(data_json_path, 'r', encoding='utf-8') as f:
            self.data = json.load(f)

    def test_hackthebox_site_exists(self):
        """Test that HackTheBox entry exists in data.json (Issue #437)."""
        self.assertIn(
            'HackTheBox',
            self.data,
            "HackTheBox site entry is missing from data.json"
        )

    def test_hackthebox_url(self):
        """Test that HackTheBox has the correct profile URL."""
        self.assertIn('HackTheBox', self.data)
        hackthebox = self.data['HackTheBox']
        self.assertEqual(
            hackthebox.get('url'),
            'https://forum.hackthebox.eu/profile/{}',
            "HackTheBox URL is incorrect"
        )

    def test_hackthebox_url_main(self):
        """Test that HackTheBox has the correct main URL."""
        self.assertIn('HackTheBox', self.data)
        hackthebox = self.data['HackTheBox']
        self.assertEqual(
            hackthebox.get('urlMain'),
            'https://forum.hackthebox.eu/',
            "HackTheBox urlMain is incorrect"
        )

    def test_hackthebox_error_type(self):
        """Test that HackTheBox uses status_code error type."""
        self.assertIn('HackTheBox', self.data)
        hackthebox = self.data['HackTheBox']
        self.assertEqual(
            hackthebox.get('errorType'),
            'status_code',
            "HackTheBox errorType should be 'status_code'"
        )

    def test_hackthebox_username_claimed(self):
        """Test that HackTheBox has a claimed username for testing."""
        self.assertIn('HackTheBox', self.data)
        hackthebox = self.data['HackTheBox']
        self.assertEqual(
            hackthebox.get('username_claimed'),
            'angar',
            "HackTheBox username_claimed should be 'angar'"
        )

    def test_hackthebox_username_unclaimed(self):
        """Test that HackTheBox has an unclaimed username for testing."""
        self.assertIn('HackTheBox', self.data)
        hackthebox = self.data['HackTheBox']
        self.assertEqual(
            hackthebox.get('username_unclaimed'),
            'noonewouldeverusethis',
            "HackTheBox username_unclaimed should be 'noonewouldeverusethis'"
        )

    def test_hackthebox_rank(self):
        """Test that HackTheBox has the correct rank."""
        self.assertIn('HackTheBox', self.data)
        hackthebox = self.data['HackTheBox']
        self.assertEqual(
            hackthebox.get('rank'),
            39236,
            "HackTheBox rank should be 39236"
        )

    def test_new_sites_also_added(self):
        """Test that other sites added in the same PR are present."""
        new_sites = ['babyRU', 'babyblogRU', 'TrashboxRU', 'leasehackr', 'akniga', 'GunsAndAmmo']
        for site in new_sites:
            self.assertIn(
                site,
                self.data,
                f"Site '{site}' should have been added in the same PR as HackTheBox"
            )

    def test_data_json_is_valid_json(self):
        """Test that data.json is valid JSON (not truncated/corrupted)."""
        # If we got here, JSON was parsed successfully
        self.assertIsInstance(self.data, dict)
        self.assertGreater(len(self.data), 0)

    def test_hackthebox_has_required_fields(self):
        """Test that HackTheBox entry has all required fields."""
        self.assertIn('HackTheBox', self.data)
        hackthebox = self.data['HackTheBox']
        required_fields = ['errorType', 'url', 'urlMain', 'username_claimed', 'username_unclaimed']
        for field in required_fields:
            self.assertIn(
                field,
                hackthebox,
                f"HackTheBox entry is missing required field: '{field}'"
            )


if __name__ == '__main__':
    unittest.main()
