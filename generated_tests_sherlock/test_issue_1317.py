# Suggested file path: tests/test_regression_issue_1317_fancentro_false_positive.py

"""
Regression tests for GitHub Issue #1317 - fancentro.com false positive
and related false positive sites removed in PR #1326.

These tests verify that problematic sites (FanCentro, CapFriendly, Gab, Venmo,
Snapchat, Chess, Codeforces, Smashcast, Countable, Spotify, Steam, Raidforums)
are NOT present in the main data.json file (they should be in removed_sites.json instead).
"""

import json
import os
import pytest


def get_data_json_path():
    """Get the path to the main data.json file."""
    # Try common locations relative to the test file or project root
    test_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(test_dir)
    
    candidates = [
        os.path.join(project_root, "sherlock", "resources", "data.json"),
        os.path.join(project_root, "resources", "data.json"),
        os.path.join(test_dir, "..", "sherlock", "resources", "data.json"),
        os.path.join(test_dir, "..", "resources", "data.json"),
    ]
    
    for path in candidates:
        if os.path.exists(path):
            return os.path.normpath(path)
    
    raise FileNotFoundError(
        f"Could not find data.json. Tried: {candidates}"
    )


def get_removed_sites_json_path():
    """Get the path to the removed_sites.json file."""
    test_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(test_dir)
    
    candidates = [
        os.path.join(project_root, "removed_sites.json"),
        os.path.join(test_dir, "..", "removed_sites.json"),
    ]
    
    for path in candidates:
        if os.path.exists(path):
            return os.path.normpath(path)
    
    raise FileNotFoundError(
        f"Could not find removed_sites.json. Tried: {candidates}"
    )


@pytest.fixture
def data_json():
    """Load the main data.json file."""
    path = get_data_json_path()
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def removed_sites_json():
    """Load the removed_sites.json file."""
    path = get_removed_sites_json_path()
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# Sites that were causing false positives and should be REMOVED from data.json
FALSE_POSITIVE_SITES = [
    "FanCentro",
    "CapFriendly",
    "Gab",
    "Venmo",
    "Snapchat",
    "Chess",
    "Codeforces",
    "Smashcast",
    "Countable",
    "Spotify",
    "Steam",
    "Raidforums",
]


class TestFanCentroFalsePositiveRemoved:
    """
    Tests verifying that sites causing false positives have been removed
    from data.json (Issue #1317 and related issues fixed in PR #1326).
    """

    def test_fancentro_not_in_data_json(self, data_json):
        """
        FanCentro was causing false positives (Issue #1317).
        It should NOT be present in the main data.json after the fix.
        """
        assert "FanCentro" not in data_json, (
            "FanCentro is still in data.json but it was causing false positives "
            "(Issue #1317). It should have been moved to removed_sites.json."
        )

    def test_capfriendly_not_in_data_json(self, data_json):
        """
        CapFriendly was causing false positives (Issue #1314).
        It should NOT be present in the main data.json after the fix.
        """
        assert "CapFriendly" not in data_json, (
            "CapFriendly is still in data.json but it was causing false positives. "
            "It should have been moved to removed_sites.json."
        )

    def test_gab_not_in_data_json(self, data_json):
        """
        Gab was causing false positives due to CloudFlare.
        It should NOT be present in the main data.json after the fix.
        """
        assert "Gab" not in data_json, (
            "Gab is still in data.json but it was causing false positives. "
            "It should have been moved to removed_sites.json."
        )

    def test_venmo_not_in_data_json(self, data_json):
        """
        Venmo was causing false positives (Issue #1315).
        It should NOT be present in the main data.json after the fix.
        """
        assert "Venmo" not in data_json, (
            "Venmo is still in data.json but it was causing false positives. "
            "It should have been moved to removed_sites.json."
        )

    def test_snapchat_not_in_data_json(self, data_json):
        """
        Snapchat was causing false positives (Issue #1318).
        It should NOT be present in the main data.json after the fix.
        """
        assert "Snapchat" not in data_json, (
            "Snapchat is still in data.json but it was causing false positives. "
            "It should have been moved to removed_sites.json."
        )

    def test_chess_not_in_data_json(self, data_json):
        """
        Chess was causing false positives.
        It should NOT be present in the main data.json after the fix.
        """
        assert "Chess" not in data_json, (
            "Chess is still in data.json but it was causing false positives. "
            "It should have been moved to removed_sites.json."
        )

    def test_codeforces_not_in_data_json(self, data_json):
        """
        Codeforces was causing false positives.
        It should NOT be present in the main data.json after the fix.
        """
        assert "Codeforces" not in data_json, (
            "Codeforces is still in data.json but it was causing false positives. "
            "It should have been moved to removed_sites.json."
        )

    def test_smashcast_not_in_data_json(self, data_json):
        """
        Smashcast was down and causing false positives.
        It should NOT be present in the main data.json after the fix.
        """
        assert "Smashcast" not in data_json, (
            "Smashcast is still in data.json but it was causing false positives. "
            "It should have been moved to removed_sites.json."
        )

    def test_countable_not_in_data_json(self, data_json):
        """
        Countable was causing false positives.
        It should NOT be present in the main data.json after the fix.
        """
        assert "Countable" not in data_json, (
            "Countable is still in data.json but it was causing false positives. "
            "It should have been moved to removed_sites.json."
        )

    def test_spotify_not_in_data_json(self, data_json):
        """
        Spotify was causing false positives.
        It should NOT be present in the main data.json after the fix.
        """
        assert "Spotify" not in data_json, (
            "Spotify is still in data.json but it was causing false positives. "
            "It should have been moved to removed_sites.json."
        )

    def test_steam_not_in_data_json(self, data_json):
        """
        Steam was causing false positives (Issue #1319).
        It should NOT be present in the main data.json after the fix.
        """
        assert "Steam" not in data_json, (
            "Steam is still in data.json but it was causing false positives. "
            "It should have been moved to removed_sites.json."
        )

    def test_raidforums_not_in_data_json(self, data_json):
        """
        Raidforums is now run by the FBI and was causing false positives.
        It should NOT be present in the main data.json after the fix.
        """
        assert "Raidforums" not in data_json, (
            "Raidforums is still in data.json but it was causing false positives. "
            "It should have been moved to removed_sites.json."
        )

    def test_all_false_positive_sites_not_in_data_json(self, data_json):
        """
        Comprehensive test: none of the false-positive sites from PR #1326
        should be present in data.json.
        """
        found_sites = [site for site in FALSE_POSITIVE_SITES if site in data_json]
        assert not found_sites, (
            f"The following sites are still in data.json but were causing "
            f"false positives and should have been removed: {found_sites}. "
            f"See PR #1326 which fixes issues #1314, #1315, #1317, #1318, #1319."
        )

    def test_fancentro_in_removed_sites_json(self, removed_sites_json):
        """
        FanCentro should be documented in removed_sites.json after the fix.
        """
        assert "FanCentro" in removed_sites_json, (
            "FanCentro should be in removed_sites.json to document why it was "
            "removed from data.json (false positives - Issue #1317)."
        )

    def test_fancentro_removed_site_has_correct_url(self, removed_sites_json):
        """
        FanCentro in removed_sites.json should have the correct fancentro.com URL.
        """
        assert "FanCentro" in removed_sites_json, (
            "FanCentro not found in removed_sites.json"
        )
        fancentro = removed_sites_json["FanCentro"]
        assert "url" in fancentro, "FanCentro entry should have a 'url' field"
        assert "fancentro.com" in fancentro["url"], (
            f"FanCentro URL should contain 'fancentro.com', got: {fancentro['url']}"
        )

    def test_fancentro_removed_site_error_type(self, removed_sites_json):
        """
        FanCentro in removed_sites.json should use 'message' error type
        with 'var environment' as the error message.
        """
        assert "FanCentro" in removed_sites_json, (
            "FanCentro not found in removed_sites.json"
        )
        fancentro = removed_sites_json["FanCentro"]
        assert fancentro.get("errorType") == "message", (
            f"FanCentro errorType should be 'message', got: {fancentro.get('errorType')}"
        )
        assert fancentro.get("errorMsg") == "var environment", (
            f"FanCentro errorMsg should be 'var environment', got: {fancentro.get('errorMsg')}"
        )

    def test_multiple_false_positive_sites_in_removed_sites_json(self, removed_sites_json):
        """
        All false-positive sites from PR #1326 should be documented
        in removed_sites.json.
        """
        missing_from_removed = [
            site for site in FALSE_POSITIVE_SITES
            if site not in removed_sites_json
        ]
        assert not missing_from_removed, (
            f"The following sites should be documented in removed_sites.json "
            f"but are missing: {missing_from_removed}. "
            f"They were removed from data.json in PR #1326 due to false positives."
        )
