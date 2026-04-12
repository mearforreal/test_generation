# Suggested file path: tests/test_sports_tracker.py

import json
import os
import unittest


class TestSportsTrackerEntry(unittest.TestCase):
    """Regression test for GitHub Issue #385 - Add Sports Tracker to data.json"""

    def setUp(self):
        # Load data.json from the project root
        data_json_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "data.json"
        )
        with open(data_json_path, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def test_sports_tracker_exists(self):
        """Fail on buggy code: SportsTracker entry should exist in data.json"""
        self.assertIn(
            "SportsTracker",
            self.data,
            "SportsTracker entry is missing from data.json (Issue #385 not fixed)"
        )

    def test_sports_tracker_url(self):
        """Fail on buggy code: SportsTracker should have correct profile URL"""
        self.assertIn("SportsTracker", self.data)
        entry = self.data["SportsTracker"]
        self.assertEqual(
            entry.get("url"),
            "https://www.sports-tracker.com/view_profile/{}",
            "SportsTracker profile URL is incorrect"
        )

    def test_sports_tracker_url_main(self):
        """Fail on buggy code: SportsTracker should have correct main URL"""
        self.assertIn("SportsTracker", self.data)
        entry = self.data["SportsTracker"]
        self.assertEqual(
            entry.get("urlMain"),
            "https://www.sports-tracker.com/",
            "SportsTracker main URL is incorrect"
        )

    def test_sports_tracker_url_probe(self):
        """Fail on buggy code: SportsTracker should have correct probe URL"""
        self.assertIn("SportsTracker", self.data)
        entry = self.data["SportsTracker"]
        self.assertEqual(
            entry.get("urlProbe"),
            "https://www.sports-tracker.com/apiserver/v1/user/name/{}",
            "SportsTracker probe URL is incorrect"
        )

    def test_sports_tracker_error_type(self):
        """Fail on buggy code: SportsTracker should use 'message' error type"""
        self.assertIn("SportsTracker", self.data)
        entry = self.data["SportsTracker"]
        self.assertEqual(
            entry.get("errorType"),
            "message",
            "SportsTracker errorType should be 'message'"
        )

    def test_sports_tracker_error_msg(self):
        """Fail on buggy code: SportsTracker should have correct error message"""
        self.assertIn("SportsTracker", self.data)
        entry = self.data["SportsTracker"]
        self.assertEqual(
            entry.get("errorMsg"),
            '"code":"404"',
            "SportsTracker errorMsg is incorrect"
        )

    def test_sports_tracker_username_claimed(self):
        """Fail on buggy code: SportsTracker should have a claimed username"""
        self.assertIn("SportsTracker", self.data)
        entry = self.data["SportsTracker"]
        self.assertEqual(
            entry.get("username_claimed"),
            "blue",
            "SportsTracker username_claimed is incorrect"
        )

    def test_sports_tracker_username_unclaimed(self):
        """Fail on buggy code: SportsTracker should have an unclaimed username"""
        self.assertIn("SportsTracker", self.data)
        entry = self.data["SportsTracker"]
        self.assertEqual(
            entry.get("username_unclaimed"),
            "noonewouldeveruse",
            "SportsTracker username_unclaimed is incorrect"
        )

    def test_sports_tracker_rank(self):
        """Fail on buggy code: SportsTracker should have a rank of 102150"""
        self.assertIn("SportsTracker", self.data)
        entry = self.data["SportsTracker"]
        self.assertEqual(
            entry.get("rank"),
            102150,
            "SportsTracker rank is incorrect"
        )

    def test_sports_tracker_has_required_fields(self):
        """Fail on buggy code: SportsTracker entry must have all required fields"""
        self.assertIn("SportsTracker", self.data)
        entry = self.data["SportsTracker"]
        required_fields = [
            "errorType", "errorMsg", "rank", "urlProbe",
            "url", "urlMain", "username_claimed", "username_unclaimed"
        ]
        for field in required_fields:
            self.assertIn(
                field,
                entry,
                f"SportsTracker entry is missing required field: '{field}'"
            )


if __name__ == "__main__":
    unittest.main()
