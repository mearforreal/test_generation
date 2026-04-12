# Suggested file path: tests/test_regression_issue_1319_venmo_false_positive.py

"""
Regression tests for GitHub Issue #1319 - venmo.com false positive
and related false positive sites removed in PR #1326.

These tests verify that problematic sites (Venmo, Gab, CapFriendly, FanCentro,
Snapchat, Chess, Codeforces, Smashcast, Countable, Spotify, Steam, Raidforums)
are NOT present in the main data.json file, as they were causing false positives.
"""

import json
import os
import pytest


def get_data_json_path():
    """Find the path to sherlock/resources/data.json"""
    # Try common relative paths from the test file location
    candidates = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock', 'resources', 'data.json'),
        os.path.join(os.getcwd(), 'sherlock', 'resources', 'data.json'),
        'sherlock/resources/data.json',
    ]
    for path in candidates:
        normalized = os.path.normpath(path)
        if os.path.isfile(normalized):
            return normalized
    raise FileNotFoundError("Could not find sherlock/resources/data.json")


@pytest.fixture(scope="module")
def data_json():
    """Load the main data.json file."""
    path = get_data_json_path()
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestVenmoFalsePositiveRemoved:
    """Test that Venmo has been removed from data.json due to false positives."""

    def test_venmo_not_in_data_json(self, data_json):
        """
        Venmo was causing false positives (issue #1319).
        It should NOT be present in data.json after the fix.
        """
        assert "Venmo" not in data_json, (
            "Venmo is present in data.json but it causes false positives. "
            "See GitHub issue #1319 and PR #1326."
        )


class TestGabFalsePositiveRemoved:
    """Test that Gab has been removed from data.json due to false positives."""

    def test_gab_not_in_data_json(self, data_json):
        """
        Gab was causing false positives due to CloudFlare.
        It should NOT be present in data.json after the fix.
        """
        assert "Gab" not in data_json, (
            "Gab is present in data.json but it causes false positives (CloudFlare issues). "
            "See PR #1326."
        )


class TestCapFriendlyFalsePositiveRemoved:
    """Test that CapFriendly has been removed from data.json due to false positives."""

    def test_capfriendly_not_in_data_json(self, data_json):
        """
        CapFriendly was causing false positives (always reports username exists).
        It should NOT be present in data.json after the fix.
        """
        assert "CapFriendly" not in data_json, (
            "CapFriendly is present in data.json but it causes false positives. "
            "See PR #1326."
        )


class TestFanCentroFalsePositiveRemoved:
    """Test that FanCentro has been removed from data.json due to false positives."""

    def test_fancentro_not_in_data_json(self, data_json):
        """
        FanCentro was causing false positives.
        It should NOT be present in data.json after the fix.
        """
        assert "FanCentro" not in data_json, (
            "FanCentro is present in data.json but it causes false positives. "
            "See PR #1326."
        )


class TestSnapchatFalsePositiveRemoved:
    """Test that Snapchat has been removed from data.json due to false positives."""

    def test_snapchat_not_in_data_json(self, data_json):
        """
        Snapchat was causing false positives.
        It should NOT be present in data.json after the fix.
        """
        assert "Snapchat" not in data_json, (
            "Snapchat is present in data.json but it causes false positives. "
            "See PR #1326."
        )


class TestChessFalsePositiveRemoved:
    """Test that Chess has been removed from data.json due to false positives."""

    def test_chess_not_in_data_json(self, data_json):
        """
        Chess.com was causing false positives.
        It should NOT be present in data.json after the fix.
        """
        assert "Chess" not in data_json, (
            "Chess is present in data.json but it causes false positives. "
            "See PR #1326."
        )


class TestCodeforcresFalsePositiveRemoved:
    """Test that Codeforces has been removed from data.json due to false positives."""

    def test_codeforces_not_in_data_json(self, data_json):
        """
        Codeforces was causing false positives.
        It should NOT be present in data.json after the fix.
        """
        assert "Codeforces" not in data_json, (
            "Codeforces is present in data.json but it causes false positives. "
            "See PR #1326."
        )


class TestSmashcastFalsePositiveRemoved:
    """Test that Smashcast has been removed from data.json due to false positives."""

    def test_smashcast_not_in_data_json(self, data_json):
        """
        Smashcast was down and causing false positives.
        It should NOT be present in data.json after the fix.
        """
        assert "Smashcast" not in data_json, (
            "Smashcast is present in data.json but it causes false positives (site is down). "
            "See PR #1326."
        )


class TestCountableFalsePositiveRemoved:
    """Test that Countable has been removed from data.json due to false positives."""

    def test_countable_not_in_data_json(self, data_json):
        """
        Countable was causing false positives.
        It should NOT be present in data.json after the fix.
        """
        assert "Countable" not in data_json, (
            "Countable is present in data.json but it causes false positives. "
            "See PR #1326."
        )


class TestSpotifyFalsePositiveRemoved:
    """Test that Spotify has been removed from data.json due to false positives."""

    def test_spotify_not_in_data_json(self, data_json):
        """
        Spotify was causing false positives.
        It should NOT be present in data.json after the fix.
        """
        assert "Spotify" not in data_json, (
            "Spotify is present in data.json but it causes false positives. "
            "See PR #1326."
        )


class TestSteamFalsePositiveRemoved:
    """Test that Steam has been removed from data.json due to false positives."""

    def test_steam_not_in_data_json(self, data_json):
        """
        Steam was causing false positives.
        It should NOT be present in data.json after the fix.
        """
        assert "Steam" not in data_json, (
            "Steam is present in data.json but it causes false positives. "
            "See PR #1326."
        )


class TestRaidforumsFalsePositiveRemoved:
    """Test that Raidforums has been removed from data.json due to false positives."""

    def test_raidforums_not_in_data_json(self, data_json):
        """
        Raidforums was causing false positives (site is now run by FBI).
        It should NOT be present in data.json after the fix.
        """
        assert "Raidforums" not in data_json, (
            "Raidforums is present in data.json but it causes false positives. "
            "See PR #1326."
        )


class TestAllFalsePositiveSitesRemovedTogether:
    """Combined test verifying all false-positive sites from PR #1326 are removed."""

    FALSE_POSITIVE_SITES = [
        "Venmo",
        "Gab",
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

    def test_all_false_positive_sites_removed(self, data_json):
        """
        All sites identified as causing false positives in PR #1326 should
        be removed from data.json.
        
        This test catches issue #1319 (Venmo false positive) and related issues
        #1314, #1315, #1317, #1318.
        """
        sites_still_present = [
            site for site in self.FALSE_POSITIVE_SITES
            if site in data_json
        ]
        
        assert len(sites_still_present) == 0, (
            f"The following sites are still in data.json but should have been "
            f"removed due to false positives (see PR #1326, issue #1319): "
            f"{sites_still_present}"
        )
