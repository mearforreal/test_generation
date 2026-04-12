# Suggested file path: tests/test_audiojungle_and_new_sites.py

import json
import os
import unittest


class TestNewSitesAddedInPR421(unittest.TestCase):
    """Regression tests for GitHub Issue #419 - Add search 'Audiojungle' and related sites."""

    @classmethod
    def setUpClass(cls):
        # Load data.json from the project root
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_json_path = os.path.join(project_root, "data.json")
        with open(data_json_path, "r", encoding="utf-8") as f:
            cls.data = json.load(f)

    def test_audiojungle_present(self):
        """Audiojungle site entry should exist in data.json (Issue #419)."""
        self.assertIn(
            "Audiojungle",
            self.data,
            "Audiojungle is missing from data.json. This is the bug reported in Issue #419.",
        )

    def test_audiojungle_url(self):
        """Audiojungle entry should have the correct profile URL."""
        self.assertIn("Audiojungle", self.data)
        self.assertEqual(
            self.data["Audiojungle"]["url"],
            "https://audiojungle.net/user/{}",
        )

    def test_audiojungle_url_main(self):
        """Audiojungle entry should have the correct main URL."""
        self.assertIn("Audiojungle", self.data)
        self.assertEqual(
            self.data["Audiojungle"]["urlMain"],
            "https://audiojungle.net/",
        )

    def test_audiojungle_error_type(self):
        """Audiojungle entry should use status_code error type."""
        self.assertIn("Audiojungle", self.data)
        self.assertEqual(
            self.data["Audiojungle"]["errorType"],
            "status_code",
        )

    def test_audiojungle_username_claimed(self):
        """Audiojungle entry should have 'blue' as the claimed username."""
        self.assertIn("Audiojungle", self.data)
        self.assertEqual(
            self.data["Audiojungle"]["username_claimed"],
            "blue",
        )

    def test_audiojungle_username_unclaimed(self):
        """Audiojungle entry should have correct unclaimed username."""
        self.assertIn("Audiojungle", self.data)
        self.assertEqual(
            self.data["Audiojungle"]["username_unclaimed"],
            "noonewouldeverusethis7",
        )

    def test_audiojungle_rank(self):
        """Audiojungle entry should have rank 4533."""
        self.assertIn("Audiojungle", self.data)
        self.assertEqual(
            self.data["Audiojungle"]["rank"],
            4533,
        )

    def test_redsun_tf_present(self):
        """Redsun.tf site entry should exist in data.json (PR #421)."""
        self.assertIn(
            "Redsun.tf",
            self.data,
            "Redsun.tf is missing from data.json.",
        )

    def test_redsun_tf_url(self):
        """Redsun.tf entry should have the correct profile URL."""
        self.assertIn("Redsun.tf", self.data)
        self.assertEqual(
            self.data["Redsun.tf"]["url"],
            "https://forum.redsun.tf/members/?username={}",
        )

    def test_kiwifarms_present(self):
        """KiwiFarms site entry should exist in data.json (PR #421)."""
        self.assertIn(
            "KiwiFarms",
            self.data,
            "KiwiFarms is missing from data.json.",
        )

    def test_kiwifarms_url(self):
        """KiwiFarms entry should have the correct profile URL."""
        self.assertIn("KiwiFarms", self.data)
        self.assertEqual(
            self.data["KiwiFarms"]["url"],
            "https://kiwifarms.net/members/?username={}",
        )

    def test_drive2_present(self):
        """drive2 site entry should exist in data.json (PR #421)."""
        self.assertIn(
            "drive2",
            self.data,
            "drive2 is missing from data.json.",
        )

    def test_drive2_url(self):
        """drive2 entry should have the correct profile URL."""
        self.assertIn("drive2", self.data)
        self.assertEqual(
            self.data["drive2"]["url"],
            "https://www.drive2.ru/users/{}",
        )

    def test_gipsysteam_present(self):
        """GipsysTeam site entry should exist in data.json (PR #421)."""
        self.assertIn(
            "GipsysTeam",
            self.data,
            "GipsysTeam is missing from data.json.",
        )

    def test_gipsysteam_url(self):
        """GipsysTeam entry should have the correct profile URL."""
        self.assertIn("GipsysTeam", self.data)
        self.assertEqual(
            self.data["GipsysTeam"]["url"],
            "https://site.gipsyteam.ru/profile/{}",
        )

    def test_data_json_is_valid_json(self):
        """data.json must be valid JSON and parseable."""
        self.assertIsInstance(self.data, dict)
        self.assertGreater(len(self.data), 0)

    def test_all_new_sites_have_required_fields(self):
        """All newly added sites must have required fields: url, urlMain, errorType, username_claimed, username_unclaimed."""
        new_sites = ["Audiojungle", "Redsun.tf", "KiwiFarms", "drive2", "GipsysTeam"]
        required_fields = ["url", "urlMain", "errorType", "username_claimed", "username_unclaimed"]
        for site in new_sites:
            with self.subTest(site=site):
                self.assertIn(site, self.data, f"{site} is missing from data.json")
                for field in required_fields:
                    self.assertIn(
                        field,
                        self.data[site],
                        f"{site} is missing required field '{field}'",
                    )


if __name__ == "__main__":
    unittest.main()
