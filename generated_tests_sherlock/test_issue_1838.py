# Suggested file path: sherlock/tests/test_issue_1838_irl_removed.py

"""Regression Tests for Issue #1838 and PR #1843

These tests verify that:
1. IRL.com has been removed from data.json (it shut down)
2. AllMyLinks has been removed from data.json (causes false positives)
3. Enjin has been removed from data.json
4. GunsAndAmmo has been removed from data.json
5. authorSTREAM has been removed from data.json
6. jeuxvideo has been removed from data.json
7. The test suite uses 'minds' instead of 'AllMyLinks' for message detection tests
8. The removed sites appear in removed_sites.json
"""

import json
import os
import unittest


def load_json_file(relative_path):
    """Load a JSON file relative to the project root."""
    # Try to find the project root by looking for data.json
    current = os.path.dirname(os.path.abspath(__file__))
    
    # Walk up to find the project root
    for _ in range(5):
        candidate = os.path.join(current, relative_path)
        if os.path.exists(candidate):
            with open(candidate, "r", encoding="utf-8") as f:
                return json.load(f)
        current = os.path.dirname(current)
    
    raise FileNotFoundError(f"Could not find {relative_path}")


def find_file(relative_path):
    """Find a file relative to the project root."""
    current = os.path.dirname(os.path.abspath(__file__))
    
    for _ in range(5):
        candidate = os.path.join(current, relative_path)
        if os.path.exists(candidate):
            return candidate
        current = os.path.dirname(current)
    
    raise FileNotFoundError(f"Could not find {relative_path}")


class TestIRLRemovedFromDataJson(unittest.TestCase):
    """Tests that verify IRL and other shut-down/broken sites are removed from data.json"""

    @classmethod
    def setUpClass(cls):
        cls.data = load_json_file("sherlock/resources/data.json")

    def test_irl_not_in_data_json(self):
        """IRL.com has shut down and must not be in data.json (issue #1838)."""
        self.assertNotIn(
            "IRL",
            self.data,
            "IRL.com has shut down and should have been removed from data.json "
            "(see issue #1838). Its presence causes false positives."
        )

    def test_allmylinks_not_in_data_json(self):
        """AllMyLinks causes false positives due to Cloudflare and must not be in data.json."""
        self.assertNotIn(
            "AllMyLinks",
            self.data,
            "AllMyLinks should have been removed from data.json as it causes "
            "false positives due to Cloudflare verification (see PR #1843)."
        )

    def test_enjin_not_in_data_json(self):
        """Enjin causes false positives due to redirects and must not be in data.json."""
        self.assertNotIn(
            "Enjin",
            self.data,
            "Enjin should have been removed from data.json as it redirects on "
            "every request, causing false positives (see PR #1843, issue #1777)."
        )

    def test_gunsandammo_not_in_data_json(self):
        """GunsAndAmmo causes false positives and must not be in data.json."""
        self.assertNotIn(
            "GunsAndAmmo",
            self.data,
            "GunsAndAmmo should have been removed from data.json as it returns "
            "false positives (see PR #1843)."
        )

    def test_authorstream_not_in_data_json(self):
        """authorSTREAM domain is no longer in use and must not be in data.json."""
        self.assertNotIn(
            "authorSTREAM",
            self.data,
            "authorSTREAM should have been removed from data.json as the domain "
            "is no longer in use (see PR #1843, issue #1835)."
        )

    def test_jeuxvideo_not_in_data_json(self):
        """jeuxvideo.com returns 520 errors and must not be in data.json."""
        self.assertNotIn(
            "jeuxvideo",
            self.data,
            "jeuxvideo should have been removed from data.json as the server "
            "responds with 520 status codes (see PR #1843, issue #904)."
        )


class TestRemovedSitesJsonContainsRemovedEntries(unittest.TestCase):
    """Tests that verify removed sites appear in removed_sites.json"""

    @classmethod
    def setUpClass(cls):
        cls.removed_data = load_json_file("removed_sites.json")

    def test_irl_in_removed_sites_json(self):
        """IRL.com should be documented in removed_sites.json after removal."""
        self.assertIn(
            "IRL",
            self.removed_sites_keys(),
            "IRL should be present in removed_sites.json after being removed "
            "from data.json (see PR #1843)."
        )

    def test_allmylinks_in_removed_sites_json(self):
        """AllMyLinks should be documented in removed_sites.json after removal."""
        self.assertIn(
            "AllMyLinks",
            self.removed_sites_keys(),
            "AllMyLinks should be present in removed_sites.json after being "
            "removed from data.json (see PR #1843)."
        )

    def test_gunsandammo_in_removed_sites_json(self):
        """GunsAndAmmo should be documented in removed_sites.json after removal."""
        self.assertIn(
            "GunsAndAmmo",
            self.removed_sites_keys(),
            "GunsAndAmmo should be present in removed_sites.json after being "
            "removed from data.json (see PR #1843)."
        )

    def test_enjin_in_removed_sites_json(self):
        """Enjin should be documented in removed_sites.json after removal."""
        self.assertIn(
            "Enjin",
            self.removed_sites_keys(),
            "Enjin should be present in removed_sites.json after being "
            "removed from data.json (see PR #1843)."
        )

    def test_authorstream_in_removed_sites_json(self):
        """authorSTREAM should be documented in removed_sites.json after removal."""
        self.assertIn(
            "authorSTREAM",
            self.removed_sites_keys(),
            "authorSTREAM should be present in removed_sites.json after being "
            "removed from data.json (see PR #1843)."
        )

    def test_jeuxvideo_in_removed_sites_json(self):
        """jeuxvideo should be documented in removed_sites.json after removal."""
        self.assertIn(
            "jeuxvideo",
            self.removed_sites_keys(),
            "jeuxvideo should be present in removed_sites.json after being "
            "removed from data.json (see PR #1843)."
        )

    def removed_sites_keys(self):
        """Return keys of removed_sites.json."""
        return list(self.removed_data.keys())


class TestMindsUsedInsteadOfAllMyLinksInTests(unittest.TestCase):
    """Tests that the unit test suite uses 'minds' instead of 'AllMyLinks'."""

    @classmethod
    def setUpClass(cls):
        cls.test_file_path = find_file("sherlock/tests/all.py")
        with open(cls.test_file_path, "r", encoding="utf-8") as f:
            cls.test_file_content = f.read()

    def test_allmylinks_not_referenced_in_all_py(self):
        """AllMyLinks must not be referenced in sherlock/tests/all.py after removal."""
        self.assertNotIn(
            '"AllMyLinks"',
            self.test_file_content,
            "AllMyLinks was removed from data.json but is still referenced in "
            "sherlock/tests/all.py. The test file should use 'minds' instead "
            "(see PR #1843)."
        )

    def test_allmylinks_string_not_in_all_py(self):
        """AllMyLinks string must not appear in sherlock/tests/all.py."""
        self.assertNotIn(
            "AllMyLinks",
            self.test_file_content,
            "AllMyLinks was removed from data.json but is still referenced in "
            "sherlock/tests/all.py. This will cause test failures since the site "
            "no longer exists in data.json (see PR #1843)."
        )

    def test_minds_used_for_message_detection_test(self):
        """'minds' should be used as the site for message detection tests."""
        self.assertIn(
            '"minds"',
            self.test_file_content,
            "The test file should use 'minds' as the site for message detection "
            "tests (replacing AllMyLinks which was removed). See PR #1843."
        )


class TestMindsExistsInDataJson(unittest.TestCase):
    """Tests that 'minds' site exists in data.json with message errorType."""

    @classmethod
    def setUpClass(cls):
        cls.data = load_json_file("sherlock/resources/data.json")

    def test_minds_exists_in_data_json(self):
        """'minds' must exist in data.json to be used in message detection tests."""
        self.assertIn(
            "minds",
            self.data,
            "'minds' should be present in data.json so it can be used in the "
            "message detection regression tests (replacing AllMyLinks)."
        )

    def test_minds_uses_message_error_type(self):
        """'minds' must use 'message' errorType for message detection tests."""
        if "minds" not in self.data:
            self.skipTest("'minds' not in data.json")
        
        self.assertEqual(
            "message",
            self.data["minds"]["errorType"],
            "'minds' should have errorType 'message' to be used in message "
            "detection tests (replacing AllMyLinks). See PR #1843."
        )


class TestIRLUrlInRemovedSites(unittest.TestCase):
    """Tests that IRL has the correct URL documented in removed_sites.json"""

    @classmethod
    def setUpClass(cls):
        cls.removed_data = load_json_file("removed_sites.json")

    def test_irl_url_is_correct(self):
        """IRL entry in removed_sites.json should have correct URL."""
        if "IRL" not in self.removed_data:
            self.skipTest("IRL not in removed_sites.json")
        
        irl_data = self.removed_data["IRL"]
        self.assertIn(
            "irl.com",
            irl_data.get("url", ""),
            "IRL entry in removed_sites.json should reference irl.com URL."
        )

    def test_irl_error_type_in_removed_sites(self):
        """IRL entry in removed_sites.json should have errorType."""
        if "IRL" not in self.removed_data:
            self.skipTest("IRL not in removed_sites.json")
        
        irl_data = self.removed_data["IRL"]
        self.assertIn(
            "errorType",
            irl_data,
            "IRL entry in removed_sites.json should have an errorType field."
        )


if __name__ == "__main__":
    unittest.main()
