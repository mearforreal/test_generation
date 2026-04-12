# Suggested file path: tests/test_gurushots_false_positive.py

"""
Regression test for GitHub Issue #1447 - False positive on GuruShots.com

The bug: GuruShots was configured with errorType "status_code", but the site
returns HTTP 200 even for non-existent user pages (with "This page doesn't exist"
in the HTML body). This caused false positives.

The fix: Change errorType to "message" and set errorMsg to "This page doesn't exist"
so Sherlock checks the response body instead of the status code.
"""

import json
import os
import unittest


def get_data_json_path():
    """Find the data.json file relative to this test file."""
    # Try common locations
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(base_dir, "sherlock", "resources", "data.json"),
        os.path.join(base_dir, "data", "data.json"),
        os.path.join(base_dir, "resources", "data.json"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    # Fallback: search from repo root
    for root, dirs, files in os.walk(base_dir):
        for fname in files:
            if fname == "data.json":
                return os.path.join(root, fname)
    raise FileNotFoundError("Could not find data.json")


class TestGuruShotsFalsePositiveFix(unittest.TestCase):
    """Tests that verify the GuruShots entry is correctly configured to avoid false positives."""

    @classmethod
    def setUpClass(cls):
        data_path = get_data_json_path()
        with open(data_path, "r", encoding="utf-8") as f:
            cls.data = json.load(f)

    def test_gurushots_exists_in_data(self):
        """GuruShots entry should exist in data.json."""
        self.assertIn("GuruShots", self.data, "GuruShots entry not found in data.json")

    def test_gurushots_error_type_is_message_not_status_code(self):
        """
        GuruShots must use errorType 'message' instead of 'status_code'.

        The site returns HTTP 200 for non-existent pages, so relying on
        status_code detection causes false positives (Issue #1447).

        FAILS on buggy code (errorType == 'status_code')
        PASSES on fixed code (errorType == 'message')
        """
        gurushots = self.data["GuruShots"]
        error_type = gurushots.get("errorType")
        self.assertEqual(
            error_type,
            "message",
            f"GuruShots errorType should be 'message' to avoid false positives "
            f"(site returns HTTP 200 for non-existent pages), but got: '{error_type}'"
        )

    def test_gurushots_has_error_message_field(self):
        """
        GuruShots must have an errorMsg field when using errorType 'message'.

        FAILS on buggy code (no errorMsg field)
        PASSES on fixed code (errorMsg is present)
        """
        gurushots = self.data["GuruShots"]
        self.assertIn(
            "errorMsg",
            gurushots,
            "GuruShots entry must have an 'errorMsg' field when using errorType 'message'"
        )

    def test_gurushots_error_message_content(self):
        """
        GuruShots errorMsg must contain the text that appears on non-existent user pages.

        FAILS on buggy code (no errorMsg field or wrong content)
        PASSES on fixed code (errorMsg == "This page doesn't exist")
        """
        gurushots = self.data["GuruShots"]
        error_msg = gurushots.get("errorMsg", "")
        self.assertEqual(
            error_msg,
            "This page doesn't exist",
            f"GuruShots errorMsg should be \"This page doesn't exist\" "
            f"to correctly detect non-existent user pages, but got: '{error_msg}'"
        )

    def test_gurushots_not_using_status_code_detection(self):
        """
        Explicitly verify GuruShots does NOT use status_code errorType.

        This is the core regression: status_code detection on GuruShots
        produces false positives because the server returns 200 for missing users.

        FAILS on buggy code (errorType == 'status_code')
        PASSES on fixed code (errorType != 'status_code')
        """
        gurushots = self.data["GuruShots"]
        error_type = gurushots.get("errorType")
        self.assertNotEqual(
            error_type,
            "status_code",
            "GuruShots must NOT use 'status_code' errorType - the site returns "
            "HTTP 200 for non-existent user pages, causing false positives (Issue #1447)"
        )

    def test_gurushots_url_format(self):
        """GuruShots URL format should remain unchanged."""
        gurushots = self.data["GuruShots"]
        self.assertEqual(
            gurushots.get("url"),
            "https://gurushots.com/{}/photos",
            "GuruShots URL format has changed unexpectedly"
        )

    def test_gurushots_url_main(self):
        """GuruShots urlMain should remain unchanged."""
        gurushots = self.data["GuruShots"]
        self.assertEqual(
            gurushots.get("urlMain"),
            "https://gurushots.com/",
            "GuruShots urlMain has changed unexpectedly"
        )


if __name__ == "__main__":
    unittest.main()
