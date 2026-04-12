# Suggested file path: tests/test_ebay_removed_from_data_json.py

"""
Regression test for GitHub Issue #946 / PR #947.

The bug: Ebay was present in sherlock/resources/data.json, which caused
Sherlock to hang / not return results because eBay takes too long to respond.

The fix: Remove Ebay from sherlock/resources/data.json and add it to
removed_sites.json instead.

This test:
- FAILS on the buggy code (Ebay present in data.json)
- PASSES on the fixed code (Ebay absent from data.json)
"""

import json
import os
import unittest


class TestEbayRemovedFromDataJson(unittest.TestCase):
    """Verify that Ebay has been removed from the main data.json site list."""

    def _load_data_json(self):
        """Load sherlock/resources/data.json relative to the repo root."""
        # Walk up from this test file to find the repo root that contains
        # sherlock/resources/data.json
        current_dir = os.path.dirname(os.path.abspath(__file__))
        # Try a few candidate paths to be robust regardless of where the
        # test file lives within the project.
        candidates = [
            os.path.join(current_dir, "..", "sherlock", "resources", "data.json"),
            os.path.join(current_dir, "sherlock", "resources", "data.json"),
            os.path.join(current_dir, "..", "..", "sherlock", "resources", "data.json"),
        ]
        for path in candidates:
            normalized = os.path.normpath(path)
            if os.path.isfile(normalized):
                with open(normalized, "r", encoding="utf-8") as f:
                    return json.load(f)
        raise FileNotFoundError(
            "Could not locate sherlock/resources/data.json. "
            f"Tried: {[os.path.normpath(c) for c in candidates]}"
        )

    def _load_removed_sites_json(self):
        """Load removed_sites.json from the repo root."""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        candidates = [
            os.path.join(current_dir, "..", "removed_sites.json"),
            os.path.join(current_dir, "removed_sites.json"),
            os.path.join(current_dir, "..", "..", "removed_sites.json"),
        ]
        for path in candidates:
            normalized = os.path.normpath(path)
            if os.path.isfile(normalized):
                with open(normalized, "r", encoding="utf-8") as f:
                    return json.load(f)
        raise FileNotFoundError(
            "Could not locate removed_sites.json. "
            f"Tried: {[os.path.normpath(c) for c in candidates]}"
        )

    def test_ebay_not_in_data_json(self):
        """
        Ebay must NOT appear in sherlock/resources/data.json.

        Before the fix it was present there, causing Sherlock to hang on every
        search because eBay takes an excessively long time to respond.
        """
        data = self._load_data_json()
        self.assertNotIn(
            "Ebay",
            data,
            "Ebay should have been removed from sherlock/resources/data.json "
            "(see PR #947 / Issue #946). Its presence causes Sherlock to hang.",
        )

    def test_ebay_in_removed_sites_json(self):
        """
        After the fix, Ebay must appear in removed_sites.json to document why
        it was dropped from active use.
        """
        removed = self._load_removed_sites_json()
        self.assertIn(
            "Ebay",
            removed,
            "Ebay should be present in removed_sites.json after being removed "
            "from sherlock/resources/data.json (see PR #947).",
        )

    def test_ebay_removed_entry_has_correct_url(self):
        """
        The Ebay entry in removed_sites.json must point to the correct eBay
        user profile URL template.
        """
        removed = self._load_removed_sites_json()
        self.assertIn("Ebay", removed)
        ebay_entry = removed["Ebay"]
        self.assertEqual(
            ebay_entry.get("url"),
            "https://www.ebay.com/usr/{}",
            "Ebay entry in removed_sites.json has unexpected URL.",
        )

    def test_ebay_removed_entry_error_type_is_message(self):
        """
        The Ebay entry in removed_sites.json must use errorType 'message'.
        """
        removed = self._load_removed_sites_json()
        self.assertIn("Ebay", removed)
        ebay_entry = removed["Ebay"]
        self.assertEqual(
            ebay_entry.get("errorType"),
            "message",
            "Ebay entry in removed_sites.json should have errorType 'message'.",
        )

    def test_data_json_is_valid_json(self):
        """
        sherlock/resources/data.json must be parseable as valid JSON.
        This catches the case where a trailing comma or syntax error was
        introduced while editing the file.
        """
        # _load_data_json() already parses JSON; if it raises, the test fails.
        data = self._load_data_json()
        self.assertIsInstance(data, dict)
        self.assertGreater(len(data), 0, "data.json should not be empty.")

    def test_removed_sites_json_is_valid_json(self):
        """
        removed_sites.json must be parseable as valid JSON.
        """
        removed = self._load_removed_sites_json()
        self.assertIsInstance(removed, dict)
        self.assertGreater(len(removed), 0, "removed_sites.json should not be empty.")


if __name__ == "__main__":
    unittest.main()
