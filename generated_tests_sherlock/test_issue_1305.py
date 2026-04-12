# Suggested file path: tests/test_designspiration_removed.py

"""
Regression test for GitHub Issue #1305:
Sherlock stops after Countable search due to Designspiration being unresponsive.

The fix (PR #1307) removes Designspiration from sherlock/resources/data.json
and adds it to removed_sites.json.

This test verifies:
1. Designspiration is NOT present in the active data.json site list
2. Designspiration IS present in the removed_sites.json list
"""

import json
import os
import unittest


class TestDesignspirationRemoved(unittest.TestCase):
    """Tests to verify Designspiration has been properly moved to removed sites."""

    def _get_data_json_path(self):
        """Find the path to sherlock/resources/data.json"""
        # Try relative paths from common test runner locations
        candidates = [
            os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
            os.path.join(os.path.dirname(__file__), 'sherlock', 'resources', 'data.json'),
            os.path.join('sherlock', 'resources', 'data.json'),
            'data.json',
        ]
        for path in candidates:
            if os.path.isfile(path):
                return os.path.abspath(path)
        raise FileNotFoundError(
            "Could not find sherlock/resources/data.json. "
            "Please run tests from the project root directory."
        )

    def _get_removed_sites_json_path(self):
        """Find the path to removed_sites.json"""
        candidates = [
            os.path.join(os.path.dirname(__file__), '..', 'removed_sites.json'),
            os.path.join(os.path.dirname(__file__), 'removed_sites.json'),
            'removed_sites.json',
        ]
        for path in candidates:
            if os.path.isfile(path):
                return os.path.abspath(path)
        raise FileNotFoundError(
            "Could not find removed_sites.json. "
            "Please run tests from the project root directory."
        )

    def test_designspiration_not_in_active_data_json(self):
        """
        Regression test for Issue #1305:
        Designspiration should NOT be present in the active data.json.
        
        The buggy version contains Designspiration in data.json which causes
        Sherlock to hang/stop because the site is unresponsive.
        The fix removes it from data.json.
        
        FAILS on buggy code (Designspiration present in data.json).
        PASSES on fixed code (Designspiration absent from data.json).
        """
        data_json_path = self._get_data_json_path()
        
        with open(data_json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.assertNotIn(
            'Designspiration',
            data,
            msg=(
                "Designspiration should NOT be in sherlock/resources/data.json. "
                "It was removed in PR #1307 (fix for issue #1305) because the site "
                "is down/unresponsive and causes Sherlock to hang during searches."
            )
        )

    def test_designspiration_in_removed_sites_json(self):
        """
        Regression test for Issue #1305:
        Designspiration SHOULD be present in removed_sites.json after the fix.
        
        FAILS on buggy code (Designspiration not yet in removed_sites.json).
        PASSES on fixed code (Designspiration added to removed_sites.json).
        """
        removed_sites_path = self._get_removed_sites_json_path()
        
        with open(removed_sites_path, 'r', encoding='utf-8') as f:
            removed_data = json.load(f)
        
        self.assertIn(
            'Designspiration',
            removed_data,
            msg=(
                "Designspiration SHOULD be in removed_sites.json. "
                "It was added there in PR #1307 (fix for issue #1305) to document "
                "that the site is down/unresponsive as of 2022-04-17."
            )
        )

    def test_designspiration_removed_entry_has_correct_url(self):
        """
        Verify the Designspiration entry in removed_sites.json has the correct URL.
        
        FAILS on buggy code (entry not present in removed_sites.json).
        PASSES on fixed code (entry present with correct URL).
        """
        removed_sites_path = self._get_removed_sites_json_path()
        
        with open(removed_sites_path, 'r', encoding='utf-8') as f:
            removed_data = json.load(f)
        
        self.assertIn(
            'Designspiration',
            removed_data,
            msg="Designspiration entry is missing from removed_sites.json"
        )
        
        entry = removed_data['Designspiration']
        self.assertEqual(
            entry.get('urlMain'),
            'https://www.designspiration.net/',
            msg="Designspiration urlMain should be 'https://www.designspiration.net/'"
        )
        self.assertEqual(
            entry.get('url'),
            'https://www.designspiration.net/{}/',
            msg="Designspiration url template should be 'https://www.designspiration.net/{}/'"
        )
        self.assertEqual(
            entry.get('errorType'),
            'status_code',
            msg="Designspiration errorType should be 'status_code'"
        )

    def test_data_json_is_valid_json(self):
        """
        Ensure data.json is valid JSON (no syntax errors after the fix).
        
        PASSES on both buggy and fixed code (sanity check).
        """
        data_json_path = self._get_data_json_path()
        
        with open(data_json_path, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError as e:
                self.fail(f"sherlock/resources/data.json is not valid JSON: {e}")
        
        self.assertIsInstance(data, dict)
        self.assertGreater(len(data), 0, "data.json should not be empty")

    def test_removed_sites_json_is_valid_json(self):
        """
        Ensure removed_sites.json is valid JSON (no syntax errors after the fix).
        
        PASSES on both buggy and fixed code (sanity check).
        """
        removed_sites_path = self._get_removed_sites_json_path()
        
        with open(removed_sites_path, 'r', encoding='utf-8') as f:
            try:
                removed_data = json.load(f)
            except json.JSONDecodeError as e:
                self.fail(f"removed_sites.json is not valid JSON: {e}")
        
        self.assertIsInstance(removed_data, dict)
        self.assertGreater(len(removed_data), 0, "removed_sites.json should not be empty")


if __name__ == '__main__':
    unittest.main()
