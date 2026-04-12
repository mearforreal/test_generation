# Suggested file path: tests/test_data_json_regression_issue479.py

"""
Regression tests for GitHub Issue #479 and PR #500.

These tests verify:
1. "nnRU" site is present in data.json
2. "nnRU" entry has valid configuration (no duplicate "https://" in urlMain)
3. "easyen" site is present in data.json (reinstated)
4. "ingvarr.net.ru" site is present in data.json (new addition)
5. "phpRU" has the correct claimed username ("apple", not "blue")
6. "easyen" is NOT in data_bad_site.json (it was moved back to data.json)
"""

import json
import os
import unittest


def load_json_file(filename):
    """Load and parse a JSON file from the project root."""
    # Try to find the file relative to this test file or current directory
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    filepath = os.path.join(base_dir, filename)
    if not os.path.exists(filepath):
        # Try current directory
        filepath = filename
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


class TestNnRUSiteAddition(unittest.TestCase):
    """Tests for the addition of nnRU site (Issue #479)."""

    def setUp(self):
        self.data = load_json_file("data.json")

    def test_nnru_site_exists_in_data_json(self):
        """nnRU site must be present in data.json after the fix."""
        self.assertIn(
            "nnRU",
            self.data,
            "nnRU site should be present in data.json (added in PR #500)"
        )

    def test_nnru_url_template_is_correct(self):
        """nnRU url must contain {} placeholder for username."""
        self.assertIn("nnRU", self.data)
        url = self.data["nnRU"]["url"]
        self.assertIn(
            "{}",
            url,
            "nnRU url must contain '{}' placeholder for username substitution"
        )
        self.assertEqual(
            url,
            "https://{}.www.nn.ru/",
            "nnRU url should be 'https://{}.www.nn.ru/'"
        )

    def test_nnru_url_main_does_not_have_double_https(self):
        """
        The buggy version had urlMain as 'https://https://www.nn.ru/' 
        which is invalid. The fix should provide a valid URL.
        This test checks that urlMain does not contain 'https://https://'.
        """
        self.assertIn("nnRU", self.data)
        url_main = self.data["nnRU"]["urlMain"]
        self.assertNotIn(
            "https://https://",
            url_main,
            "nnRU urlMain should not contain duplicate 'https://https://' - "
            "this was the bug reported in issue #479"
        )

    def test_nnru_error_type_is_status_code(self):
        """nnRU errorType should be 'status_code'."""
        self.assertIn("nnRU", self.data)
        self.assertEqual(
            self.data["nnRU"]["errorType"],
            "status_code",
            "nnRU errorType should be 'status_code'"
        )

    def test_nnru_has_username_claimed(self):
        """nnRU must have a username_claimed field."""
        self.assertIn("nnRU", self.data)
        self.assertIn(
            "username_claimed",
            self.data["nnRU"],
            "nnRU must have 'username_claimed' field"
        )
        self.assertEqual(
            self.data["nnRU"]["username_claimed"],
            "blue",
            "nnRU username_claimed should be 'blue'"
        )

    def test_nnru_has_username_unclaimed(self):
        """nnRU must have a username_unclaimed field."""
        self.assertIn("nnRU", self.data)
        self.assertIn(
            "username_unclaimed",
            self.data["nnRU"],
            "nnRU must have 'username_unclaimed' field"
        )


class TestEasyenReinstatement(unittest.TestCase):
    """Tests for the reinstatement of 'easyen' site (PR #500)."""

    def setUp(self):
        self.data = load_json_file("data.json")

    def test_easyen_exists_in_data_json(self):
        """easyen site must be present in data.json after being reinstated."""
        self.assertIn(
            "easyen",
            self.data,
            "easyen site should be present in data.json (reinstated in PR #500)"
        )

    def test_easyen_has_correct_url(self):
        """easyen url must contain {} placeholder."""
        self.assertIn("easyen", self.data)
        url = self.data["easyen"]["url"]
        self.assertIn("{}", url, "easyen url must contain '{}' placeholder")

    def test_easyen_username_claimed_is_wd(self):
        """
        In the fixed version, easyen's username_claimed is 'wd'.
        In the buggy version in data_bad_site.json it was 'blue'.
        After reinstatement in data.json it should be 'wd'.
        """
        self.assertIn("easyen", self.data)
        self.assertEqual(
            self.data["easyen"]["username_claimed"],
            "wd",
            "easyen username_claimed should be 'wd' in the reinstated version"
        )


class TestEasyenNotInBadSiteJson(unittest.TestCase):
    """Test that easyen was removed from data_bad_site.json."""

    def setUp(self):
        try:
            self.bad_data = load_json_file("data_bad_site.json")
            self.file_exists = True
        except FileNotFoundError:
            self.bad_data = {}
            self.file_exists = False

    def test_easyen_not_in_data_bad_site_json(self):
        """
        easyen should NOT be in data_bad_site.json after the fix.
        It was removed from there and reinstated in data.json.
        """
        if not self.file_exists:
            self.skipTest("data_bad_site.json not found")
        self.assertNotIn(
            "easyen",
            self.bad_data,
            "easyen should NOT be in data_bad_site.json - it was reinstated in data.json"
        )


class TestIngvarrNetRuAddition(unittest.TestCase):
    """Tests for the addition of 'ingvarr.net.ru' site (Issue #480, PR #500)."""

    def setUp(self):
        self.data = load_json_file("data.json")

    def test_ingvarr_net_ru_exists_in_data_json(self):
        """ingvarr.net.ru site must be present in data.json after the fix."""
        self.assertIn(
            "ingvarr.net.ru",
            self.data,
            "ingvarr.net.ru site should be present in data.json (added in PR #500)"
        )

    def test_ingvarr_net_ru_has_required_fields(self):
        """ingvarr.net.ru must have all required fields."""
        self.assertIn("ingvarr.net.ru", self.data)
        site = self.data["ingvarr.net.ru"]
        for field in ["url", "urlMain", "errorType", "username_claimed", "username_unclaimed"]:
            self.assertIn(
                field,
                site,
                f"ingvarr.net.ru must have '{field}' field"
            )

    def test_ingvarr_net_ru_url_contains_placeholder(self):
        """ingvarr.net.ru url must contain {} placeholder."""
        self.assertIn("ingvarr.net.ru", self.data)
        url = self.data["ingvarr.net.ru"]["url"]
        self.assertIn("{}", url, "ingvarr.net.ru url must contain '{}' placeholder")


class TestPhpRUClaimedUsernameFixed(unittest.TestCase):
    """Tests for the fix of phpRU claimed username (PR #500)."""

    def setUp(self):
        self.data = load_json_file("data.json")

    def test_phpru_username_claimed_is_apple(self):
        """
        phpRU username_claimed should be 'apple' after the fix.
        In the buggy version it was 'blue', which was incorrect.
        """
        self.assertIn(
            "phpRU",
            self.data,
            "phpRU site should be present in data.json"
        )
        self.assertEqual(
            self.data["phpRU"]["username_claimed"],
            "apple",
            "phpRU username_claimed should be 'apple' (fixed in PR #500, was 'blue')"
        )


class TestDataJsonStructuralIntegrity(unittest.TestCase):
    """Tests for the overall structural integrity of data.json."""

    def setUp(self):
        self.data = load_json_file("data.json")

    def test_all_sites_have_url_placeholder(self):
        """Every site entry with a 'url' field should have '{}' placeholder."""
        for site_name, site_data in self.data.items():
            if "url" in site_data:
                self.assertIn(
                    "{}",
                    site_data["url"],
                    f"Site '{site_name}' url must contain '{{}}' placeholder for username"
                )

    def test_no_site_has_double_https_in_url_main(self):
        """No site should have 'https://https://' in urlMain."""
        for site_name, site_data in self.data.items():
            if "urlMain" in site_data:
                self.assertNotIn(
                    "https://https://",
                    site_data["urlMain"],
                    f"Site '{site_name}' urlMain contains invalid double 'https://https://' - "
                    f"this was the bug in nnRU reported in issue #479"
                )

    def test_nnru_rank_is_valid(self):
        """nnRU rank should be a non-negative integer."""
        self.assertIn("nnRU", self.data)
        rank = self.data["nnRU"]["rank"]
        self.assertIsInstance(rank, int, "nnRU rank should be an integer")
        self.assertGreaterEqual(rank, 0, "nnRU rank should be non-negative")


if __name__ == "__main__":
    unittest.main()
