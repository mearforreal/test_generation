# tests/test_xbox_gamertag_site.py

"""
Regression test for GitHub Issue #609 / PR #620:
Verify that Xbox Gamertag site (xboxgamertag.com) is present in data.json
"""

import json
import os
import unittest


class TestXboxGamertagSitePresent(unittest.TestCase):
    """Tests that the Xbox Gamertag site entry exists in data.json"""

    def setUp(self):
        """Load data.json from the sherlock resources directory."""
        # Try multiple possible paths relative to the test file location
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_json_path = os.path.join(base_dir, "sherlock", "resources", "data.json")

        if not os.path.exists(data_json_path):
            # Try alternative path
            data_json_path = os.path.join(base_dir, "data.json")

        if not os.path.exists(data_json_path):
            self.fail(f"Could not find data.json at expected paths")

        with open(data_json_path, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def test_xbox_gamertag_site_exists(self):
        """
        Regression test for #609/#620:
        Xbox Gamertag site must be present in data.json.
        Fails on buggy code (missing entry), passes on fixed code.
        """
        self.assertIn(
            "Xbox Gamertag",
            self.data,
            "Xbox Gamertag site is missing from data.json. "
            "This was added in PR #620 to fix issue #609."
        )

    def test_xbox_gamertag_has_required_fields(self):
        """
        Regression test for #609/#620:
        Xbox Gamertag entry must have all required fields.
        """
        if "Xbox Gamertag" not in self.data:
            self.fail(
                "Xbox Gamertag site is missing from data.json. "
                "This was added in PR #620 to fix issue #609."
            )

        entry = self.data["Xbox Gamertag"]

        self.assertIn(
            "url",
            entry,
            "Xbox Gamertag entry is missing 'url' field"
        )
        self.assertIn(
            "urlMain",
            entry,
            "Xbox Gamertag entry is missing 'urlMain' field"
        )
        self.assertIn(
            "errorType",
            entry,
            "Xbox Gamertag entry is missing 'errorType' field"
        )
        self.assertIn(
            "username_claimed",
            entry,
            "Xbox Gamertag entry is missing 'username_claimed' field"
        )
        self.assertIn(
            "username_unclaimed",
            entry,
            "Xbox Gamertag entry is missing 'username_unclaimed' field"
        )

    def test_xbox_gamertag_url_contains_xboxgamertag_com(self):
        """
        Regression test for #609/#620:
        Xbox Gamertag entry URL must reference xboxgamertag.com.
        """
        if "Xbox Gamertag" not in self.data:
            self.fail(
                "Xbox Gamertag site is missing from data.json. "
                "This was added in PR #620 to fix issue #609."
            )

        entry = self.data["Xbox Gamertag"]
        url_main = entry.get("urlMain", "")
        url = entry.get("url", "")

        self.assertTrue(
            "xboxgamertag.com" in url_main or "xboxgamertag.com" in url,
            f"Xbox Gamertag entry URL should reference xboxgamertag.com, "
            f"got urlMain='{url_main}', url='{url}'"
        )

    def test_xbox_gamertag_url_contains_placeholder(self):
        """
        Regression test for #609/#620:
        Xbox Gamertag entry URL must contain '{}' placeholder for username.
        """
        if "Xbox Gamertag" not in self.data:
            self.fail(
                "Xbox Gamertag site is missing from data.json. "
                "This was added in PR #620 to fix issue #609."
            )

        entry = self.data["Xbox Gamertag"]
        url = entry.get("url", "")

        self.assertIn(
            "{}",
            url,
            f"Xbox Gamertag URL '{url}' must contain '{{}}' username placeholder"
        )


if __name__ == "__main__":
    unittest.main()
