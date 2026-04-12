# Suggested file path: tests/test_khan_academy_removed.py

"""
Regression test for GitHub Issue #344 - KhanAcademy false positive.

The bug was that Khan Academy was included in data.json as a supported site,
but it produced false positives (non-existent usernames were detected as existing).
The fix removed Khan Academy from data.json and added it to data_bad_site.json
(the list of sites known to produce false positives).
"""

import json
import os
import unittest


class TestKhanAcademyRemoved(unittest.TestCase):
    """Tests that Khan Academy was removed from the main data.json due to false positives."""

    def setUp(self):
        """Load the data files for testing."""
        # Find the root directory of the project
        self.test_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_root = os.path.dirname(self.test_dir)
        
        # Also try current directory in case tests are run from project root
        if not os.path.exists(os.path.join(self.project_root, 'data.json')):
            self.project_root = os.getcwd()

        self.data_json_path = os.path.join(self.project_root, 'data.json')
        self.data_bad_site_json_path = os.path.join(self.project_root, 'data_bad_site.json')

        with open(self.data_json_path, 'r', encoding='utf-8') as f:
            self.data = json.load(f)

        with open(self.data_bad_site_json_path, 'r', encoding='utf-8') as f:
            self.data_bad_site = json.load(f)

    def test_khan_academy_not_in_main_data(self):
        """
        Khan Academy should NOT be in data.json because it produces false positives.
        
        Bug: Khan Academy was present in data.json, causing Sherlock to always
        report a user as found on Khan Academy regardless of whether the username
        actually exists.
        
        Fix: Khan Academy was removed from data.json.
        
        This test FAILS on buggy code (Khan Academy in data.json) and
        PASSES on fixed code (Khan Academy not in data.json).
        """
        self.assertNotIn(
            'Khan Academy',
            self.data,
            "Khan Academy should NOT be in data.json because it produces false positives "
            "(non-existent usernames are always detected as existing). "
            "See GitHub Issue #344."
        )

    def test_khan_academy_in_bad_site_data(self):
        """
        Khan Academy SHOULD be in data_bad_site.json to document that it's a known
        false-positive site.
        
        Bug: Khan Academy was not in data_bad_site.json.
        
        Fix: Khan Academy was added to data_bad_site.json.
        
        This test FAILS on buggy code (Khan Academy not in data_bad_site.json) and
        PASSES on fixed code (Khan Academy in data_bad_site.json).
        """
        self.assertIn(
            'Khan Academy',
            self.data_bad_site,
            "Khan Academy SHOULD be in data_bad_site.json to document it as a known "
            "false-positive site. See GitHub Issue #344 and PR #345."
        )

    def test_khan_academy_bad_site_has_correct_url(self):
        """
        Verify that the Khan Academy entry in data_bad_site.json has the correct URL.
        """
        if 'Khan Academy' not in self.data_bad_site:
            self.skipTest("Khan Academy not in data_bad_site.json - covered by other test")
        
        khan_entry = self.data_bad_site['Khan Academy']
        self.assertEqual(
            khan_entry.get('url'),
            'https://www.khanacademy.org/profile/{}',
            "Khan Academy entry in data_bad_site.json should have the correct profile URL."
        )

    def test_khan_academy_bad_site_error_type(self):
        """
        Verify that the Khan Academy entry in data_bad_site.json has status_code error type,
        which is the error type that caused false positives (200 is returned for non-existent users).
        """
        if 'Khan Academy' not in self.data_bad_site:
            self.skipTest("Khan Academy not in data_bad_site.json - covered by other test")
        
        khan_entry = self.data_bad_site['Khan Academy']
        self.assertEqual(
            khan_entry.get('errorType'),
            'status_code',
            "Khan Academy entry should have errorType 'status_code', which is what "
            "causes false positives since the site returns 200 for non-existent users."
        )

    def test_version_updated(self):
        """
        Verify that the version was bumped from 0.9.0 to 0.9.1 as part of the fix.
        
        This test FAILS on buggy code (version 0.9.0) and
        PASSES on fixed code (version 0.9.1).
        """
        sherlock_py_path = os.path.join(self.project_root, 'sherlock.py')
        
        if not os.path.exists(sherlock_py_path):
            self.skipTest("sherlock.py not found")
        
        with open(sherlock_py_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        self.assertIn(
            '__version__ = "0.9.1"',
            content,
            "Version should be updated to 0.9.1 as part of the Khan Academy fix (PR #345)."
        )
        self.assertNotIn(
            '__version__ = "0.9.0"',
            content,
            "Old version 0.9.0 should not be present; should be updated to 0.9.1."
        )

    def test_total_sites_count_decreased(self):
        """
        After removing Khan Academy, the total number of supported sites should be 176
        (down from 177).
        
        This test FAILS on buggy code (177 sites including Khan Academy) and
        PASSES on fixed code (176 sites without Khan Academy).
        """
        site_count = len(self.data)
        self.assertEqual(
            site_count,
            176,
            f"Expected 176 sites in data.json after removing Khan Academy, but found {site_count}. "
            "Khan Academy was removed due to false positive detections (Issue #344)."
        )


if __name__ == '__main__':
    unittest.main()
