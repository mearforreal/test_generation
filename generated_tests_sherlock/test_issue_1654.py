# Suggested file path: tests/test_codeforces_support.py

import json
import os
import unittest


class TestCodeforcesSupportInDataJson(unittest.TestCase):
    """
    Regression test for GitHub Issue #1654:
    Codeforces support was removed due to false positives.
    The fix (PR #1661) adds Codeforces back with a proper API probe URL
    to avoid false positives.
    """

    def setUp(self):
        # Locate data.json relative to this test file
        test_dir = os.path.dirname(os.path.abspath(__file__))
        # Try common locations for data.json
        candidates = [
            os.path.join(test_dir, '..', 'sherlock', 'resources', 'data.json'),
            os.path.join(test_dir, '..', 'data.json'),
            os.path.join(test_dir, 'resources', 'data.json'),
            os.path.join(test_dir, '..', 'sherlock', 'data.json'),
        ]
        self.data_json_path = None
        for candidate in candidates:
            if os.path.exists(candidate):
                self.data_json_path = os.path.normpath(candidate)
                break

        if self.data_json_path is None:
            self.fail(
                "Could not locate data.json. Searched in: {}".format(candidates)
            )

        with open(self.data_json_path, 'r', encoding='utf-8') as f:
            self.data = json.load(f)

    def test_codeforces_entry_exists(self):
        """
        Regression test: Codeforces must be present in data.json.
        This test FAILS on the buggy code (where Codeforces is absent)
        and PASSES on the fixed code (where Codeforces is added back).
        """
        self.assertIn(
            'Codeforces',
            self.data,
            "Codeforces is missing from data.json. It was re-added in PR #1661 "
            "to fix Issue #1654."
        )

    def test_codeforces_has_required_fields(self):
        """
        Codeforces entry must have the required fields for sherlock to work.
        """
        if 'Codeforces' not in self.data:
            self.skipTest("Codeforces not in data.json (covered by test_codeforces_entry_exists)")

        entry = self.data['Codeforces']

        self.assertIn('errorType', entry,
                      "Codeforces entry must have 'errorType'")
        self.assertIn('url', entry,
                      "Codeforces entry must have 'url'")
        self.assertIn('urlMain', entry,
                      "Codeforces entry must have 'urlMain'")
        self.assertIn('username_claimed', entry,
                      "Codeforces entry must have 'username_claimed'")
        self.assertIn('username_unclaimed', entry,
                      "Codeforces entry must have 'username_unclaimed'")

    def test_codeforces_error_type_is_status_code(self):
        """
        Codeforces must use 'status_code' errorType so that the API-based
        probe can distinguish existing vs. non-existing users without false positives.
        """
        if 'Codeforces' not in self.data:
            self.skipTest("Codeforces not in data.json (covered by test_codeforces_entry_exists)")

        entry = self.data['Codeforces']
        self.assertEqual(
            entry.get('errorType'),
            'status_code',
            "Codeforces errorType must be 'status_code' to avoid false positives."
        )

    def test_codeforces_url_probe_uses_api(self):
        """
        Codeforces entry should use the API endpoint as urlProbe
        (https://codeforces.com/api/user.info?handles={}) to avoid false positives.
        The fix specifically introduces a urlProbe pointing to the Codeforces API.
        """
        if 'Codeforces' not in self.data:
            self.skipTest("Codeforces not in data.json (covered by test_codeforces_entry_exists)")

        entry = self.data['Codeforces']

        self.assertIn('urlProbe', entry,
                      "Codeforces entry must have a 'urlProbe' field pointing to the API.")

        self.assertIn(
            'codeforces.com/api/user.info',
            entry['urlProbe'],
            "Codeforces urlProbe must use the Codeforces API endpoint "
            "(codeforces.com/api/user.info) to correctly detect user existence."
        )

    def test_codeforces_url_contains_placeholder(self):
        """
        Codeforces url field must contain the '{}' placeholder for username substitution.
        """
        if 'Codeforces' not in self.data:
            self.skipTest("Codeforces not in data.json (covered by test_codeforces_entry_exists)")

        entry = self.data['Codeforces']
        self.assertIn(
            '{}',
            entry.get('url', ''),
            "Codeforces 'url' must contain '{}' as the username placeholder."
        )

    def test_codeforces_url_probe_contains_placeholder(self):
        """
        Codeforces urlProbe field must contain the '{}' placeholder for username substitution.
        """
        if 'Codeforces' not in self.data:
            self.skipTest("Codeforces not in data.json (covered by test_codeforces_entry_exists)")

        entry = self.data['Codeforces']
        if 'urlProbe' not in entry:
            self.skipTest("Codeforces urlProbe not present (covered by test_codeforces_url_probe_uses_api)")

        self.assertIn(
            '{}',
            entry['urlProbe'],
            "Codeforces 'urlProbe' must contain '{}' as the username placeholder."
        )

    def test_codeforces_username_claimed_is_tourist(self):
        """
        The claimed username for Codeforces should be 'tourist' (a well-known CF user).
        """
        if 'Codeforces' not in self.data:
            self.skipTest("Codeforces not in data.json (covered by test_codeforces_entry_exists)")

        entry = self.data['Codeforces']
        self.assertEqual(
            entry.get('username_claimed'),
            'tourist',
            "Codeforces 'username_claimed' should be 'tourist'."
        )

    def test_codeforces_url_main_is_codeforces(self):
        """
        Codeforces urlMain must point to https://codeforces.com/.
        """
        if 'Codeforces' not in self.data:
            self.skipTest("Codeforces not in data.json (covered by test_codeforces_entry_exists)")

        entry = self.data['Codeforces']
        self.assertIn(
            'codeforces.com',
            entry.get('urlMain', ''),
            "Codeforces 'urlMain' must point to codeforces.com."
        )


if __name__ == '__main__':
    unittest.main()
