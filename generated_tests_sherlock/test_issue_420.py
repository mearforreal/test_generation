# Suggested file path: tests/test_drive2_and_new_sites.py

import json
import os
import unittest


class TestDrive2AndNewSitesPresent(unittest.TestCase):
    """Regression tests for GitHub Issue #420 - Add search 'drive2' and other new sites."""

    def setUp(self):
        """Load the data.json file."""
        # Try to find data.json relative to this test file or in the project root
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        # Try multiple possible locations
        possible_paths = [
            os.path.join(project_root, "data.json"),
            os.path.join(test_dir, "data.json"),
            os.path.join(os.getcwd(), "data.json"),
        ]
        
        self.data_json_path = None
        for path in possible_paths:
            if os.path.exists(path):
                self.data_json_path = path
                break
        
        if self.data_json_path is None:
            self.fail("Could not find data.json in expected locations")
        
        with open(self.data_json_path, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def test_drive2_site_present(self):
        """Test that 'drive2' site entry is present in data.json (Issue #420)."""
        self.assertIn(
            "drive2",
            self.data,
            "The 'drive2' site should be present in data.json but is missing. "
            "This is the site reported in Issue #420."
        )

    def test_drive2_url_correct(self):
        """Test that 'drive2' has the correct URL format."""
        self.assertIn("drive2", self.data)
        entry = self.data["drive2"]
        self.assertEqual(
            entry.get("url"),
            "https://www.drive2.ru/users/{}",
            "drive2 URL should be 'https://www.drive2.ru/users/{}'"
        )

    def test_drive2_urlMain_correct(self):
        """Test that 'drive2' has the correct main URL."""
        self.assertIn("drive2", self.data)
        entry = self.data["drive2"]
        self.assertEqual(
            entry.get("urlMain"),
            "https://www.drive2.ru/",
            "drive2 urlMain should be 'https://www.drive2.ru/'"
        )

    def test_drive2_errorType_correct(self):
        """Test that 'drive2' has the correct error type."""
        self.assertIn("drive2", self.data)
        entry = self.data["drive2"]
        self.assertEqual(
            entry.get("errorType"),
            "status_code",
            "drive2 errorType should be 'status_code'"
        )

    def test_drive2_username_claimed_correct(self):
        """Test that 'drive2' has the correct claimed username."""
        self.assertIn("drive2", self.data)
        entry = self.data["drive2"]
        self.assertEqual(
            entry.get("username_claimed"),
            "blue",
            "drive2 username_claimed should be 'blue'"
        )

    def test_drive2_username_unclaimed_correct(self):
        """Test that 'drive2' has the correct unclaimed username."""
        self.assertIn("drive2", self.data)
        entry = self.data["drive2"]
        self.assertEqual(
            entry.get("username_unclaimed"),
            "noonewouldeverusethis7",
            "drive2 username_unclaimed should be 'noonewouldeverusethis7'"
        )

    def test_redsun_tf_site_present(self):
        """Test that 'Redsun.tf' site entry is present in data.json."""
        self.assertIn(
            "Redsun.tf",
            self.data,
            "The 'Redsun.tf' site should be present in data.json but is missing."
        )

    def test_redsun_tf_url_correct(self):
        """Test that 'Redsun.tf' has the correct URL format."""
        self.assertIn("Redsun.tf", self.data)
        entry = self.data["Redsun.tf"]
        self.assertEqual(
            entry.get("url"),
            "https://forum.redsun.tf/members/?username={}",
            "Redsun.tf URL should be 'https://forum.redsun.tf/members/?username={}'"
        )

    def test_kiwifarms_site_present(self):
        """Test that 'KiwiFarms' site entry is present in data.json."""
        self.assertIn(
            "KiwiFarms",
            self.data,
            "The 'KiwiFarms' site should be present in data.json but is missing."
        )

    def test_kiwifarms_url_correct(self):
        """Test that 'KiwiFarms' has the correct URL format."""
        self.assertIn("KiwiFarms", self.data)
        entry = self.data["KiwiFarms"]
        self.assertEqual(
            entry.get("url"),
            "https://kiwifarms.net/members/?username={}",
            "KiwiFarms URL should be 'https://kiwifarms.net/members/?username={}'"
        )

    def test_gipsysteam_site_present(self):
        """Test that 'GipsysTeam' site entry is present in data.json."""
        self.assertIn(
            "GipsysTeam",
            self.data,
            "The 'GipsysTeam' site should be present in data.json but is missing."
        )

    def test_gipsysteam_url_correct(self):
        """Test that 'GipsysTeam' has the correct URL format."""
        self.assertIn("GipsysTeam", self.data)
        entry = self.data["GipsysTeam"]
        self.assertEqual(
            entry.get("url"),
            "https://site.gipsyteam.ru/profile/{}",
            "GipsysTeam URL should be 'https://site.gipsyteam.ru/profile/{}'"
        )

    def test_audiojungle_site_present(self):
        """Test that 'Audiojungle' site entry is present in data.json."""
        self.assertIn(
            "Audiojungle",
            self.data,
            "The 'Audiojungle' site should be present in data.json but is missing."
        )

    def test_audiojungle_url_correct(self):
        """Test that 'Audiojungle' has the correct URL format."""
        self.assertIn("Audiojungle", self.data)
        entry = self.data["Audiojungle"]
        self.assertEqual(
            entry.get("url"),
            "https://audiojungle.net/user/{}",
            "Audiojungle URL should be 'https://audiojungle.net/user/{}'"
        )

    def test_data_json_is_valid_json(self):
        """Test that data.json is valid JSON and can be parsed without errors."""
        with open(self.data_json_path, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                self.assertIsInstance(data, dict, "data.json should contain a JSON object")
            except json.JSONDecodeError as e:
                self.fail(f"data.json is not valid JSON: {e}")

    def test_new_sites_count_increased(self):
        """Test that the number of sites has increased to include the 5 new sites added in PR #421."""
        # The 5 new sites added are: Redsun.tf, KiwiFarms, drive2, GipsysTeam, Audiojungle
        new_sites = ["Redsun.tf", "KiwiFarms", "drive2", "GipsysTeam", "Audiojungle"]
        missing_sites = [site for site in new_sites if site not in self.data]
        self.assertEqual(
            len(missing_sites),
            0,
            f"The following new sites from PR #421 are missing from data.json: {missing_sites}"
        )


if __name__ == "__main__":
    unittest.main()
