# Suggested file path: tests/test_pokerstrategy.py

import json
import os
import unittest


class TestPokerStrategyEntry(unittest.TestCase):
    """Regression test for GitHub Issue #509 - Add search 'pokerstrategy'"""

    def setUp(self):
        # Load data.json from the project root
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_json_path = os.path.join(project_root, "data.json")
        with open(data_json_path, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def test_pokerstrategy_entry_exists(self):
        """Test that PokerStrategy entry exists in data.json (fails on buggy code, passes on fixed code)"""
        self.assertIn(
            "PokerStrategy",
            self.data,
            "PokerStrategy entry is missing from data.json. Issue #509 has not been fixed."
        )

    def test_pokerstrategy_error_type(self):
        """Test that PokerStrategy has the correct errorType field"""
        self.assertIn("PokerStrategy", self.data)
        entry = self.data["PokerStrategy"]
        self.assertEqual(
            entry.get("errorType"),
            "status_code",
            "PokerStrategy errorType should be 'status_code'"
        )

    def test_pokerstrategy_url(self):
        """Test that PokerStrategy has the correct URL template"""
        self.assertIn("PokerStrategy", self.data)
        entry = self.data["PokerStrategy"]
        self.assertEqual(
            entry.get("url"),
            "http://www.pokerstrategy.net/user/{}/profile/",
            "PokerStrategy URL is incorrect"
        )

    def test_pokerstrategy_url_main(self):
        """Test that PokerStrategy has the correct urlMain field"""
        self.assertIn("PokerStrategy", self.data)
        entry = self.data["PokerStrategy"]
        self.assertEqual(
            entry.get("urlMain"),
            "http://www.pokerstrategy.net",
            "PokerStrategy urlMain is incorrect"
        )

    def test_pokerstrategy_username_claimed(self):
        """Test that PokerStrategy has the correct username_claimed field"""
        self.assertIn("PokerStrategy", self.data)
        entry = self.data["PokerStrategy"]
        self.assertEqual(
            entry.get("username_claimed"),
            "blue",
            "PokerStrategy username_claimed should be 'blue'"
        )

    def test_pokerstrategy_username_unclaimed(self):
        """Test that PokerStrategy has the correct username_unclaimed field"""
        self.assertIn("PokerStrategy", self.data)
        entry = self.data["PokerStrategy"]
        self.assertEqual(
            entry.get("username_unclaimed"),
            "noonewouldeverusethis7",
            "PokerStrategy username_unclaimed should be 'noonewouldeverusethis7'"
        )

    def test_pokerstrategy_rank(self):
        """Test that PokerStrategy has the correct rank field"""
        self.assertIn("PokerStrategy", self.data)
        entry = self.data["PokerStrategy"]
        self.assertEqual(
            entry.get("rank"),
            11226535,
            "PokerStrategy rank should be 11226535"
        )

    def test_pokerstrategy_has_required_fields(self):
        """Test that PokerStrategy entry has all required fields"""
        self.assertIn("PokerStrategy", self.data)
        entry = self.data["PokerStrategy"]
        required_fields = ["errorType", "rank", "url", "urlMain", "username_claimed", "username_unclaimed"]
        for field in required_fields:
            self.assertIn(
                field,
                entry,
                f"PokerStrategy entry is missing required field: '{field}'"
            )


if __name__ == "__main__":
    unittest.main()
