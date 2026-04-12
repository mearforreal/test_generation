# Suggested file path: tests/test_data_json_issue418.py

import json
import os
import unittest


class TestDataJsonIssue418(unittest.TestCase):
    """Regression tests for GitHub Issue #418 - Add search sites including GipsysTeam, etc."""

    def setUp(self):
        # Load data.json from the project root
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_json_path = os.path.join(project_root, "data.json")
        with open(data_json_path, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def test_gipsysteam_exists(self):
        """GipsysTeam site should be present in data.json (Issue #418)."""
        self.assertIn(
            "GipsysTeam",
            self.data,
            "GipsysTeam entry is missing from data.json (Issue #418 not fixed)",
        )

    def test_gipsysteam_url(self):
        """GipsysTeam should have the correct profile URL."""
        self.assertIn("GipsysTeam", self.data)
        entry = self.data["GipsysTeam"]
        self.assertEqual(
            entry.get("url"),
            "https://site.gipsyteam.ru/profile/{}",
            "GipsysTeam URL is incorrect",
        )

    def test_gipsysteam_url_main(self):
        """GipsysTeam should have the correct main URL."""
        self.assertIn("GipsysTeam", self.data)
        entry = self.data["GipsysTeam"]
        self.assertEqual(
            entry.get("urlMain"),
            "https://site.gipsyteam.ru/",
            "GipsysTeam urlMain is incorrect",
        )

    def test_gipsysteam_error_type(self):
        """GipsysTeam should use status_code error detection."""
        self.assertIn("GipsysTeam", self.data)
        entry = self.data["GipsysTeam"]
        self.assertEqual(
            entry.get("errorType"),
            "status_code",
            "GipsysTeam errorType should be 'status_code'",
        )

    def test_gipsysteam_username_claimed(self):
        """GipsysTeam username_claimed should be set to a valid username."""
        self.assertIn("GipsysTeam", self.data)
        entry = self.data["GipsysTeam"]
        self.assertIn(
            "username_claimed",
            entry,
            "GipsysTeam is missing 'username_claimed'",
        )
        self.assertTrue(
            len(entry.get("username_claimed", "")) > 0,
            "GipsysTeam username_claimed should not be empty",
        )

    def test_gipsysteam_username_unclaimed(self):
        """GipsysTeam username_unclaimed should be set."""
        self.assertIn("GipsysTeam", self.data)
        entry = self.data["GipsysTeam"]
        self.assertIn(
            "username_unclaimed",
            entry,
            "GipsysTeam is missing 'username_unclaimed'",
        )

    def test_redsun_tf_exists(self):
        """Redsun.tf site should be present in data.json (PR #421)."""
        self.assertIn(
            "Redsun.tf",
            self.data,
            "Redsun.tf entry is missing from data.json (PR #421 not applied)",
        )

    def test_redsun_tf_url(self):
        """Redsun.tf should have the correct URL."""
        self.assertIn("Redsun.tf", self.data)
        entry = self.data["Redsun.tf"]
        self.assertEqual(
            entry.get("url"),
            "https://forum.redsun.tf/members/?username={}",
            "Redsun.tf URL is incorrect",
        )

    def test_kiwifarms_exists(self):
        """KiwiFarms site should be present in data.json (PR #421)."""
        self.assertIn(
            "KiwiFarms",
            self.data,
            "KiwiFarms entry is missing from data.json (PR #421 not applied)",
        )

    def test_kiwifarms_url(self):
        """KiwiFarms should have the correct URL."""
        self.assertIn("KiwiFarms", self.data)
        entry = self.data["KiwiFarms"]
        self.assertEqual(
            entry.get("url"),
            "https://kiwifarms.net/members/?username={}",
            "KiwiFarms URL is incorrect",
        )

    def test_drive2_exists(self):
        """drive2 site should be present in data.json (PR #421)."""
        self.assertIn(
            "drive2",
            self.data,
            "drive2 entry is missing from data.json (PR #421 not applied)",
        )

    def test_drive2_url(self):
        """drive2 should have the correct URL."""
        self.assertIn("drive2", self.data)
        entry = self.data["drive2"]
        self.assertEqual(
            entry.get("url"),
            "https://www.drive2.ru/users/{}",
            "drive2 URL is incorrect",
        )

    def test_audiojungle_exists(self):
        """Audiojungle site should be present in data.json (PR #421)."""
        self.assertIn(
            "Audiojungle",
            self.data,
            "Audiojungle entry is missing from data.json (PR #421 not applied)",
        )

    def test_audiojungle_url(self):
        """Audiojungle should have the correct URL."""
        self.assertIn("Audiojungle", self.data)
        entry = self.data["Audiojungle"]
        self.assertEqual(
            entry.get("url"),
            "https://audiojungle.net/user/{}",
            "Audiojungle URL is incorrect",
        )

    def test_total_new_sites_added(self):
        """All 5 new sites from PR #421 should exist in data.json."""
        new_sites = ["Redsun.tf", "KiwiFarms", "drive2", "GipsysTeam", "Audiojungle"]
        missing = [site for site in new_sites if site not in self.data]
        self.assertEqual(
            missing,
            [],
            f"The following new sites from PR #421 are missing: {missing}",
        )

    def test_data_json_is_valid_json(self):
        """data.json must be valid JSON (sanity check)."""
        self.assertIsInstance(self.data, dict, "data.json should be a valid JSON object")

    def test_all_entries_have_required_fields(self):
        """Every entry in data.json should have required fields."""
        required_fields = ["errorType", "url", "urlMain", "username_claimed", "username_unclaimed"]
        for site_name, site_data in self.data.items():
            for field in required_fields:
                self.assertIn(
                    field,
                    site_data,
                    f"Site '{site_name}' is missing required field '{field}'",
                )


if __name__ == "__main__":
    unittest.main()
