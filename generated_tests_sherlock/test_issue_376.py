# Suggested file path: tests/test_gpsies_site.py

import json
import os
import unittest


class TestGPSiesSiteEntry(unittest.TestCase):
    """Regression tests for GitHub Issue #376 - Add GPSies Search Source"""

    def setUp(self):
        """Load the data.json file."""
        # Try to find data.json relative to this test file or the project root
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        possible_paths = [
            os.path.join(project_root, 'data.json'),
            os.path.join(test_dir, 'data.json'),
            os.path.join(project_root, 'sherlock', 'data.json'),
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

    def test_gpsies_entry_exists(self):
        """Test that GPSies entry exists in data.json (fails on buggy code, passes on fixed code)."""
        self.assertIn(
            'GPSies',
            self.data,
            "GPSies site entry is missing from data.json. This is the bug reported in issue #376."
        )

    def test_gpsies_url_format(self):
        """Test that GPSies has the correct URL format."""
        self.assertIn('GPSies', self.data, "GPSies entry not found in data.json")
        gpsies = self.data['GPSies']
        self.assertEqual(
            gpsies['url'],
            'https://www.gpsies.com/mapUser.do?username={}',
            "GPSies URL format is incorrect"
        )

    def test_gpsies_url_main(self):
        """Test that GPSies has the correct main URL."""
        self.assertIn('GPSies', self.data, "GPSies entry not found in data.json")
        gpsies = self.data['GPSies']
        self.assertEqual(
            gpsies['urlMain'],
            'https://www.gpsies.com/',
            "GPSies urlMain is incorrect"
        )

    def test_gpsies_error_type(self):
        """Test that GPSies uses message-based error detection."""
        self.assertIn('GPSies', self.data, "GPSies entry not found in data.json")
        gpsies = self.data['GPSies']
        self.assertEqual(
            gpsies['errorType'],
            'message',
            "GPSies errorType should be 'message'"
        )

    def test_gpsies_error_msg(self):
        """Test that GPSies has the correct error message."""
        self.assertIn('GPSies', self.data, "GPSies entry not found in data.json")
        gpsies = self.data['GPSies']
        self.assertEqual(
            gpsies['errorMsg'],
            '<title>GPSies',
            "GPSies errorMsg is incorrect"
        )

    def test_gpsies_username_claimed(self):
        """Test that GPSies has a claimed username set."""
        self.assertIn('GPSies', self.data, "GPSies entry not found in data.json")
        gpsies = self.data['GPSies']
        self.assertIn('username_claimed', gpsies, "GPSies missing username_claimed field")
        self.assertEqual(
            gpsies['username_claimed'],
            'blue',
            "GPSies username_claimed should be 'blue'"
        )

    def test_gpsies_username_unclaimed(self):
        """Test that GPSies has an unclaimed username set."""
        self.assertIn('GPSies', self.data, "GPSies entry not found in data.json")
        gpsies = self.data['GPSies']
        self.assertIn('username_unclaimed', gpsies, "GPSies missing username_unclaimed field")
        self.assertEqual(
            gpsies['username_unclaimed'],
            'noonewouldeverusethis',
            "GPSies username_unclaimed should be 'noonewouldeverusethis'"
        )

    def test_gpsies_rank(self):
        """Test that GPSies has a rank value set."""
        self.assertIn('GPSies', self.data, "GPSies entry not found in data.json")
        gpsies = self.data['GPSies']
        self.assertIn('rank', gpsies, "GPSies missing rank field")
        self.assertEqual(
            gpsies['rank'],
            75486,
            "GPSies rank should be 75486"
        )

    def test_gpsies_url_contains_placeholder(self):
        """Test that GPSies URL contains the {} placeholder for username substitution."""
        self.assertIn('GPSies', self.data, "GPSies entry not found in data.json")
        gpsies = self.data['GPSies']
        self.assertIn(
            '{}',
            gpsies['url'],
            "GPSies URL must contain '{}' placeholder for username"
        )

    def test_gpsies_required_fields_present(self):
        """Test that all required fields are present in the GPSies entry."""
        self.assertIn('GPSies', self.data, "GPSies entry not found in data.json")
        gpsies = self.data['GPSies']
        required_fields = ['errorType', 'errorMsg', 'rank', 'url', 'urlMain', 
                          'username_claimed', 'username_unclaimed']
        for field in required_fields:
            self.assertIn(
                field,
                gpsies,
                f"GPSies entry is missing required field: '{field}'"
            )


if __name__ == '__main__':
    unittest.main()
