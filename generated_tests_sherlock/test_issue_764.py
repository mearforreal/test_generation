# Suggested file path: tests/test_removed_sites_regression.py

"""
Regression tests for GitHub Issue #764 and PR #800.
Tests that sites causing false positives (Instagram, Photobucket, 4pda, CashMe, PokerStrategy)
are removed from data.json and documented in removed_sites.json.
"""

import json
import os
import pytest


def load_data_json():
    """Load the main data.json file."""
    data_json_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "sherlock", "resources", "data.json"
    )
    with open(data_json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_removed_sites_json():
    """Load the removed_sites.json file."""
    removed_sites_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "removed_sites.json"
    )
    with open(removed_sites_path, "r", encoding="utf-8") as f:
        return json.load(f)


class TestInstagramRemovedFromDataJson:
    """Tests that Instagram is removed from data.json due to false positives (Issue #764)."""

    def test_instagram_not_in_data_json(self):
        """Instagram should NOT be in data.json - it was causing false positives."""
        data = load_data_json()
        assert "Instagram" not in data, (
            "Instagram should have been removed from data.json due to false positives "
            "(Issue #764). Found Instagram still present in data.json."
        )


class TestPhotobucketRemovedFromDataJson:
    """Tests that Photobucket is removed from data.json due to false positives (Issue #785)."""

    def test_photobucket_not_in_data_json(self):
        """Photobucket should NOT be in data.json - it was causing false positives."""
        data = load_data_json()
        assert "Photobucket" not in data, (
            "Photobucket should have been removed from data.json due to false positives "
            "(Issue #785). Found Photobucket still present in data.json."
        )


class TestFourPdaRemovedFromDataJson:
    """Tests that 4pda is removed from data.json due to false positives (Issue #784)."""

    def test_4pda_not_in_data_json(self):
        """4pda should NOT be in data.json - it was causing false positives."""
        data = load_data_json()
        assert "4pda" not in data, (
            "4pda should have been removed from data.json due to false positives "
            "(Issue #784). Found 4pda still present in data.json."
        )


class TestCashMeRemovedFromDataJson:
    """Tests that CashMe is removed from data.json due to false positives (Issue #777)."""

    def test_cashme_not_in_data_json(self):
        """CashMe should NOT be in data.json - it was causing false positives."""
        data = load_data_json()
        assert "CashMe" not in data, (
            "CashMe should have been removed from data.json due to false positives "
            "(Issue #777). Found CashMe still present in data.json."
        )


class TestPokerStrategyRemovedFromDataJson:
    """Tests that PokerStrategy is removed from data.json due to false positives (Issue #776)."""

    def test_pokerstrategy_not_in_data_json(self):
        """PokerStrategy should NOT be in data.json - it was causing false positives."""
        data = load_data_json()
        assert "PokerStrategy" not in data, (
            "PokerStrategy should have been removed from data.json due to false positives "
            "(Issue #776). Found PokerStrategy still present in data.json."
        )


class TestRemovedSitesJsonContainsNewEntries:
    """Tests that removed_sites.json contains the newly removed sites."""

    def test_instagram_in_removed_sites_json(self):
        """Instagram should be documented in removed_sites.json."""
        removed = load_removed_sites_json()
        assert "Instagram" in removed, (
            "Instagram should be present in removed_sites.json to document its removal "
            "due to false positives (Issue #764)."
        )

    def test_photobucket_in_removed_sites_json(self):
        """Photobucket should be documented in removed_sites.json."""
        removed = load_removed_sites_json()
        assert "Photobucket" in removed, (
            "Photobucket should be present in removed_sites.json to document its removal "
            "due to false positives (Issue #785)."
        )

    def test_4pda_in_removed_sites_json(self):
        """4pda should be documented in removed_sites.json."""
        removed = load_removed_sites_json()
        assert "4pda" in removed, (
            "4pda should be present in removed_sites.json to document its removal "
            "due to false positives (Issue #784)."
        )

    def test_cashme_in_removed_sites_json(self):
        """CashMe should be documented in removed_sites.json."""
        removed = load_removed_sites_json()
        assert "CashMe" in removed, (
            "CashMe should be present in removed_sites.json to document its removal "
            "due to false positives (Issue #777)."
        )

    def test_pokerstrategy_in_removed_sites_json(self):
        """PokerStrategy should be documented in removed_sites.json."""
        removed = load_removed_sites_json()
        assert "PokerStrategy" in removed, (
            "PokerStrategy should be present in removed_sites.json to document its removal "
            "due to false positives (Issue #776)."
        )


class TestInstagramRemovedSitesJsonDetails:
    """Tests that Instagram entry in removed_sites.json has correct details."""

    def test_instagram_removed_sites_has_correct_url(self):
        """Instagram entry in removed_sites.json should have the Instagram URL."""
        removed = load_removed_sites_json()
        assert "Instagram" in removed, "Instagram should be in removed_sites.json"
        instagram = removed["Instagram"]
        assert "url" in instagram, "Instagram entry should have a 'url' field"
        assert "instagram.com" in instagram["url"], (
            "Instagram URL should contain 'instagram.com'"
        )

    def test_instagram_removed_sites_has_error_type(self):
        """Instagram entry in removed_sites.json should have errorType."""
        removed = load_removed_sites_json()
        assert "Instagram" in removed, "Instagram should be in removed_sites.json"
        instagram = removed["Instagram"]
        assert "errorType" in instagram, "Instagram entry should have an 'errorType' field"
        assert instagram["errorType"] == "status_code", (
            "Instagram errorType should be 'status_code'"
        )
