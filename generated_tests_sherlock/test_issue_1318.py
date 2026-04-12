# Suggested file path: tests/test_gab_false_positive_regression.py

"""
Regression test for GitHub Issue #1318: gab.com false positive
Tests that sites known to cause false positives (Gab, Venmo, CapFriendly, etc.)
are NOT present in the active data.json, but ARE present in removed_sites.json.
"""

import json
import os
import pytest

# Determine the root directory of the project
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_JSON_PATH = os.path.join(PROJECT_ROOT, "sherlock", "resources", "data.json")
REMOVED_SITES_JSON_PATH = os.path.join(PROJECT_ROOT, "removed_sites.json")


def load_data_json():
    with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_removed_sites_json():
    with open(REMOVED_SITES_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


# Sites that were removed due to false positives in PR #1326
FALSE_POSITIVE_SITES = [
    "Gab",
    "Venmo",
    "CapFriendly",
    "FanCentro",
    "Snapchat",
    "Chess",
    "Codeforces",
    "Smashcast",
    "Countable",
    "Spotify",
    "Steam",
    "Raidforums",
]


class TestGabFalsePositiveRegression:
    """
    Regression tests for Issue #1318 - gab.com false positive.
    The fix removes sites that cause false positives from data.json
    and adds them to removed_sites.json.
    """

    def test_gab_not_in_active_sites(self):
        """
        Gab should NOT be in data.json because it causes false positives
        due to CloudFlare (Issue #1318).
        """
        data = load_data_json()
        assert "Gab" not in data, (
            "Gab is present in data.json but should have been removed "
            "due to false positives caused by CloudFlare (Issue #1318)"
        )

    def test_gab_in_removed_sites(self):
        """
        Gab should be in removed_sites.json documenting why it was removed.
        """
        removed = load_removed_sites_json()
        assert "Gab" in removed, (
            "Gab should be documented in removed_sites.json after being "
            "removed from data.json due to false positives (Issue #1318)"
        )

    def test_venmo_not_in_active_sites(self):
        """Venmo should NOT be in data.json due to false positives."""
        data = load_data_json()
        assert "Venmo" not in data, (
            "Venmo is present in data.json but should have been removed "
            "due to false positives (PR #1326)"
        )

    def test_venmo_in_removed_sites(self):
        """Venmo should be in removed_sites.json."""
        removed = load_removed_sites_json()
        assert "Venmo" in removed, (
            "Venmo should be documented in removed_sites.json"
        )

    def test_capfriendly_not_in_active_sites(self):
        """CapFriendly should NOT be in data.json due to false positives."""
        data = load_data_json()
        assert "CapFriendly" not in data, (
            "CapFriendly is present in data.json but should have been removed "
            "due to false positives (PR #1326)"
        )

    def test_capfriendly_in_removed_sites(self):
        """CapFriendly should be in removed_sites.json."""
        removed = load_removed_sites_json()
        assert "CapFriendly" in removed, (
            "CapFriendly should be documented in removed_sites.json"
        )

    def test_fancentro_not_in_active_sites(self):
        """FanCentro should NOT be in data.json due to false positives."""
        data = load_data_json()
        assert "FanCentro" not in data, (
            "FanCentro is present in data.json but should have been removed "
            "due to false positives (PR #1326)"
        )

    def test_fancentro_in_removed_sites(self):
        """FanCentro should be in removed_sites.json."""
        removed = load_removed_sites_json()
        assert "FanCentro" in removed, (
            "FanCentro should be documented in removed_sites.json"
        )

    def test_snapchat_not_in_active_sites(self):
        """Snapchat should NOT be in data.json due to false positives."""
        data = load_data_json()
        assert "Snapchat" not in data, (
            "Snapchat is present in data.json but should have been removed "
            "due to false positives (PR #1326)"
        )

    def test_snapchat_in_removed_sites(self):
        """Snapchat should be in removed_sites.json."""
        removed = load_removed_sites_json()
        assert "Snapchat" in removed, (
            "Snapchat should be documented in removed_sites.json"
        )

    def test_chess_not_in_active_sites(self):
        """Chess should NOT be in data.json due to false positives."""
        data = load_data_json()
        assert "Chess" not in data, (
            "Chess is present in data.json but should have been removed "
            "due to false positives (PR #1326)"
        )

    def test_chess_in_removed_sites(self):
        """Chess should be in removed_sites.json."""
        removed = load_removed_sites_json()
        assert "Chess" in removed, (
            "Chess should be documented in removed_sites.json"
        )

    def test_codeforces_not_in_active_sites(self):
        """Codeforces should NOT be in data.json due to false positives."""
        data = load_data_json()
        assert "Codeforces" not in data, (
            "Codeforces is present in data.json but should have been removed "
            "due to false positives (PR #1326)"
        )

    def test_codeforces_in_removed_sites(self):
        """Codeforces should be in removed_sites.json."""
        removed = load_removed_sites_json()
        assert "Codeforces" in removed, (
            "Codeforces should be documented in removed_sites.json"
        )

    def test_smashcast_not_in_active_sites(self):
        """Smashcast should NOT be in data.json due to false positives."""
        data = load_data_json()
        assert "Smashcast" not in data, (
            "Smashcast is present in data.json but should have been removed "
            "due to false positives (PR #1326)"
        )

    def test_smashcast_in_removed_sites(self):
        """Smashcast should be in removed_sites.json."""
        removed = load_removed_sites_json()
        assert "Smashcast" in removed, (
            "Smashcast should be documented in removed_sites.json"
        )

    def test_countable_not_in_active_sites(self):
        """Countable should NOT be in data.json due to false positives."""
        data = load_data_json()
        assert "Countable" not in data, (
            "Countable is present in data.json but should have been removed "
            "due to false positives (PR #1326)"
        )

    def test_countable_in_removed_sites(self):
        """Countable should be in removed_sites.json."""
        removed = load_removed_sites_json()
        assert "Countable" in removed, (
            "Countable should be documented in removed_sites.json"
        )

    def test_spotify_not_in_active_sites(self):
        """Spotify should NOT be in data.json due to false positives."""
        data = load_data_json()
        assert "Spotify" not in data, (
            "Spotify is present in data.json but should have been removed "
            "due to false positives (PR #1326)"
        )

    def test_spotify_in_removed_sites(self):
        """Spotify should be in removed_sites.json."""
        removed = load_removed_sites_json()
        assert "Spotify" in removed, (
            "Spotify should be documented in removed_sites.json"
        )

    def test_steam_not_in_active_sites(self):
        """Steam should NOT be in data.json due to false positives."""
        data = load_data_json()
        assert "Steam" not in data, (
            "Steam is present in data.json but should have been removed "
            "due to false positives (PR #1326)"
        )

    def test_steam_in_removed_sites(self):
        """Steam should be in removed_sites.json."""
        removed = load_removed_sites_json()
        assert "Steam" in removed, (
            "Steam should be documented in removed_sites.json"
        )

    def test_raidforums_not_in_active_sites(self):
        """Raidforums should NOT be in data.json due to false positives."""
        data = load_data_json()
        assert "Raidforums" not in data, (
            "Raidforums is present in data.json but should have been removed "
            "due to false positives (PR #1326)"
        )

    def test_raidforums_in_removed_sites(self):
        """Raidforums should be in removed_sites.json."""
        removed = load_removed_sites_json()
        assert "Raidforums" in removed, (
            "Raidforums should be documented in removed_sites.json"
        )

    def test_all_false_positive_sites_removed_from_data_json(self):
        """
        All sites known to cause false positives (from PR #1326) should be
        absent from data.json. This is a comprehensive check for Issue #1318
        and related issues.
        """
        data = load_data_json()
        sites_still_present = [site for site in FALSE_POSITIVE_SITES if site in data]
        assert not sites_still_present, (
            f"The following sites known to cause false positives are still "
            f"present in data.json and should be removed: {sites_still_present}. "
            f"See Issue #1318 and PR #1326."
        )

    def test_all_false_positive_sites_documented_in_removed_sites(self):
        """
        All sites removed for false positives should be documented in
        removed_sites.json.
        """
        removed = load_removed_sites_json()
        sites_not_documented = [site for site in FALSE_POSITIVE_SITES if site not in removed]
        assert not sites_not_documented, (
            f"The following removed sites are not documented in removed_sites.json: "
            f"{sites_not_documented}. See PR #1326."
        )

    def test_gab_removed_sites_entry_has_correct_error_msg(self):
        """
        The Gab entry in removed_sites.json should document the correct
        error message that was being used.
        """
        removed = load_removed_sites_json()
        assert "Gab" in removed, "Gab must be in removed_sites.json"
        gab_entry = removed["Gab"]
        assert gab_entry.get("errorMsg") == "The page you are looking for isn't here.", (
            "Gab entry in removed_sites.json has unexpected errorMsg"
        )
        assert gab_entry.get("url") == "https://gab.com/{}", (
            "Gab entry in removed_sites.json has unexpected url"
        )

    def test_data_json_is_valid_json(self):
        """data.json must be valid JSON after the fix."""
        try:
            data = load_data_json()
            assert isinstance(data, dict), "data.json should be a dict"
        except json.JSONDecodeError as e:
            pytest.fail(f"data.json is not valid JSON: {e}")

    def test_removed_sites_json_is_valid_json(self):
        """removed_sites.json must be valid JSON after the fix."""
        try:
            removed = load_removed_sites_json()
            assert isinstance(removed, dict), "removed_sites.json should be a dict"
        except json.JSONDecodeError as e:
            pytest.fail(f"removed_sites.json is not valid JSON: {e}")
