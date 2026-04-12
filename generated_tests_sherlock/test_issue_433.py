# Suggested file path: tests/test_removed_sites_issue_433.py

"""
Regression tests for GitHub Issue #433:
- cash.me always reports as found (false positives)
- Related sites: CashMe, Instagram, Photobucket, 4pda, PokerStrategy
  should be removed from data.json and added to removed_sites.json
"""

import json
import os
import pytest

# Determine paths relative to this test file
TEST_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(TEST_DIR)

DATA_JSON_PATH = os.path.join(PROJECT_ROOT, "sherlock", "resources", "data.json")
REMOVED_SITES_JSON_PATH = os.path.join(PROJECT_ROOT, "removed_sites.json")
REMOVED_SITES_MD_PATH = os.path.join(PROJECT_ROOT, "removed_sites.md")


def load_data_json():
    with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_removed_sites_json():
    with open(REMOVED_SITES_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_removed_sites_md():
    with open(REMOVED_SITES_MD_PATH, "r", encoding="utf-8") as f:
        return f.read()


class TestCashMeRemovedFromDataJson:
    """CashMe caused false positives (Issue #433) and must be removed from data.json"""

    def test_cashme_not_in_data_json(self):
        """CashMe must NOT be present in sherlock/resources/data.json after fix."""
        data = load_data_json()
        assert "CashMe" not in data, (
            "CashMe is still present in data.json. "
            "It was reported to always produce false positives (Issue #433) "
            "and should have been removed."
        )

    def test_cashme_url_not_in_data_json(self):
        """No entry in data.json should reference cash.me URL after fix."""
        data = load_data_json()
        for site_name, site_data in data.items():
            url = site_data.get("url", "")
            assert "cash.me" not in url, (
                f"Site '{site_name}' in data.json still references cash.me URL: {url}. "
                "This causes false positives per Issue #433."
            )


class TestCashMeAddedToRemovedSitesJson:
    """CashMe should be documented in removed_sites.json after fix."""

    def test_cashme_in_removed_sites_json(self):
        """CashMe must be present in removed_sites.json after fix."""
        removed = load_removed_sites_json()
        assert "CashMe" in removed, (
            "CashMe is NOT present in removed_sites.json. "
            "After fixing Issue #433, CashMe should be documented here."
        )

    def test_cashme_removed_sites_json_has_correct_url(self):
        """CashMe entry in removed_sites.json should reference cash.me."""
        removed = load_removed_sites_json()
        if "CashMe" in removed:
            url = removed["CashMe"].get("url", "")
            assert "cash.me" in url, (
                f"CashMe entry in removed_sites.json has unexpected URL: {url}"
            )


class TestCashMeAddedToRemovedSitesMd:
    """CashMe should be documented in removed_sites.md after fix."""

    def test_cashme_documented_in_removed_sites_md(self):
        """removed_sites.md must contain documentation about CashMe removal."""
        content = load_removed_sites_md()
        assert "CashMe" in content or "cash.me" in content.lower(), (
            "removed_sites.md does not document CashMe removal. "
            "After fixing Issue #433, this file should explain why CashMe was removed."
        )


class TestInstagramRemovedFromDataJson:
    """Instagram caused false positives and must be removed from data.json"""

    def test_instagram_not_in_data_json(self):
        """Instagram must NOT be present in sherlock/resources/data.json after fix."""
        data = load_data_json()
        assert "Instagram" not in data, (
            "Instagram is still present in data.json. "
            "It was reported to produce false positives and should have been removed."
        )


class TestPhotobucketRemovedFromDataJson:
    """Photobucket caused false positives and must be removed from data.json"""

    def test_photobucket_not_in_data_json(self):
        """Photobucket must NOT be present in sherlock/resources/data.json after fix."""
        data = load_data_json()
        assert "Photobucket" not in data, (
            "Photobucket is still present in data.json. "
            "It was reported to produce false positives and should have been removed."
        )


class Test4pdaRemovedFromDataJson:
    """4pda caused false positives and must be removed from data.json"""

    def test_4pda_not_in_data_json(self):
        """4pda must NOT be present in sherlock/resources/data.json after fix."""
        data = load_data_json()
        assert "4pda" not in data, (
            "4pda is still present in data.json. "
            "It was reported to produce false positives and should have been removed."
        )


class TestPokerStrategyRemovedFromDataJson:
    """PokerStrategy caused false positives and must be removed from data.json"""

    def test_pokerstrategy_not_in_data_json(self):
        """PokerStrategy must NOT be present in sherlock/resources/data.json after fix."""
        data = load_data_json()
        assert "PokerStrategy" not in data, (
            "PokerStrategy is still present in data.json. "
            "It was reported to produce false positives and should have been removed."
        )


class TestRemovedSitesJsonContainsAllRemovedSites:
    """All sites removed due to false positives must be in removed_sites.json"""

    def test_all_false_positive_sites_in_removed_json(self):
        """
        All sites removed due to Issue #433 and related issues must be
        present in removed_sites.json.
        """
        removed = load_removed_sites_json()
        expected_removed = ["CashMe", "Instagram", "Photobucket", "4pda", "PokerStrategy"]
        missing = [site for site in expected_removed if site not in removed]
        assert not missing, (
            f"The following sites are missing from removed_sites.json: {missing}. "
            "These sites were removed due to false positive issues."
        )


class TestDataJsonIsValidAfterRemovals:
    """Ensure data.json is still valid JSON after the removals."""

    def test_data_json_is_valid(self):
        """sherlock/resources/data.json must be valid JSON."""
        try:
            data = load_data_json()
            assert isinstance(data, dict), "data.json should be a JSON object/dict"
        except json.JSONDecodeError as e:
            pytest.fail(f"data.json is not valid JSON: {e}")

    def test_removed_sites_json_is_valid(self):
        """removed_sites.json must be valid JSON."""
        try:
            removed = load_removed_sites_json()
            assert isinstance(removed, dict), "removed_sites.json should be a JSON object/dict"
        except json.JSONDecodeError as e:
            pytest.fail(f"removed_sites.json is not valid JSON: {e}")
