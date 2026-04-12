# Suggested file path: tests/test_regression_issue_647_redsun_removed.py

"""
Regression test for GitHub Issue #647 / PR #651:
Ensures that 'Redsun.tf' has been removed from data.json because it produces
false positives due to random digits being appended to usernames.
"""

import json
import os
import unittest


class TestRedsunTfRemoved(unittest.TestCase):
    """
    Regression test: 'Redsun.tf' must NOT be present in sherlock/resources/data.json.

    Bug: Redsun.tf was included in data.json but produced false positives because
    the site appends random digits to usernames, making it impossible for Sherlock
    to reliably check if a username exists.

    Fix (PR #651): Removed 'Redsun.tf' entry from data.json and documented the
    reason in removed_sites.md.
    """

    def _get_data_json_path(self):
        """Locate the data.json file relative to this test file."""
        # Try common relative paths from the repo root
        candidates = [
            os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
            os.path.join(os.path.dirname(__file__), 'sherlock', 'resources', 'data.json'),
            os.path.join(os.getcwd(), 'sherlock', 'resources', 'data.json'),
        ]
        for path in candidates:
            normalized = os.path.normpath(path)
            if os.path.isfile(normalized):
                return normalized
        raise FileNotFoundError(
            "Could not locate sherlock/resources/data.json. "
            "Please run this test from the repository root."
        )

    def _load_data_json(self):
        path = self._get_data_json_path()
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def test_redsun_tf_not_in_data_json(self):
        """
        'Redsun.tf' must not appear as a key in data.json.

        Before fix (buggy): data.json contains 'Redsun.tf' entry pointing to
        https://forum.redsun.tf/members/?username={} ¡ª this causes false positives.

        After fix: 'Redsun.tf' is removed from data.json.
        """
        data = self._load_data_json()
        self.assertNotIn(
            'Redsun.tf',
            data,
            msg=(
                "Found 'Redsun.tf' in data.json. This site produces false positives "
                "because it appends random digits to usernames. It should be removed "
                "per PR #651 (fix for issue #647)."
            )
        )

    def test_redsun_tf_url_not_present_in_any_entry(self):
        """
        The URL 'forum.redsun.tf' must not appear in any entry's 'url' field in data.json.
        """
        data = self._load_data_json()
        offending_sites = [
            site_name
            for site_name, site_data in data.items()
            if isinstance(site_data, dict) and 'forum.redsun.tf' in site_data.get('url', '')
        ]
        self.assertEqual(
            offending_sites,
            [],
            msg=(
                f"Found sites with 'forum.redsun.tf' URL in data.json: {offending_sites}. "
                "This URL should have been removed per PR #651 (fix for issue #647)."
            )
        )

    def test_removed_sites_md_documents_redsun_tf(self):
        """
        removed_sites.md must contain documentation about Redsun.tf removal.

        After the fix, the reason for removal should be documented in removed_sites.md.
        """
        candidates = [
            os.path.join(os.path.dirname(__file__), '..', 'removed_sites.md'),
            os.path.join(os.getcwd(), 'removed_sites.md'),
        ]
        removed_sites_path = None
        for path in candidates:
            normalized = os.path.normpath(path)
            if os.path.isfile(normalized):
                removed_sites_path = normalized
                break

        if removed_sites_path is None:
            self.skipTest("removed_sites.md not found; skipping documentation check.")

        with open(removed_sites_path, 'r', encoding='utf-8') as f:
            content = f.read()

        self.assertIn(
            'Redsun.tf',
            content,
            msg=(
                "'Redsun.tf' is not documented in removed_sites.md. "
                "Per PR #651, its removal reason should be documented there."
            )
        )


if __name__ == '__main__':
    unittest.main()
