# Suggested file path: tests/test_removed_sites_issue_777.py

import json
import os
import pytest

# Path to the main data.json file used by sherlock
DATA_JSON_PATH = os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json')
REMOVED_SITES_JSON_PATH = os.path.join(os.path.dirname(__file__), '..', 'removed_sites.json')


def load_data_json():
    with open(DATA_JSON_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_removed_sites_json():
    with open(REMOVED_SITES_JSON_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestCashMeRemovedFromDataJson:
    """
    Regression tests for GitHub Issue #777:
    cash.me causes false positives (e.g. in Russia).
    The fix removes CashMe (and other false-positive sites) from data.json
    and documents them in removed_sites.json.
    """

    def test_cashme_not_in_data_json(self):
        """CashMe should NOT be present in data.json after the fix (issue #777)."""
        data = load_data_json()
        assert "CashMe" not in data, (
            "CashMe is still present in data.json but it was reported as a "
            "false positive (issue #777) and should have been removed."
        )

    def test_instagram_not_in_data_json(self):
        """Instagram should NOT be present in data.json after the fix (issue #764)."""
        data = load_data_json()
        assert "Instagram" not in data, (
            "Instagram is still present in data.json but it was reported as a "
            "false positive (issue #764) and should have been removed."
        )

    def test_photobucket_not_in_data_json(self):
        """Photobucket should NOT be present in data.json after the fix (issue #785)."""
        data = load_data_json()
        assert "Photobucket" not in data, (
            "Photobucket is still present in data.json but it was reported as a "
            "false positive (issue #785) and should have been removed."
        )

    def test_4pda_not_in_data_json(self):
        """4pda should NOT be present in data.json after the fix (issue #784)."""
        data = load_data_json()
        assert "4pda" not in data, (
            "4pda is still present in data.json but it was reported as a "
            "false positive (issue #784) and should have been removed."
        )

    def test_pokerstrategy_not_in_data_json(self):
        """PokerStrategy should NOT be present in data.json after the fix (issue #776)."""
        data = load_data_json()
        assert "PokerStrategy" not in data, (
            "PokerStrategy is still present in data.json but it was reported as a "
            "false positive (issue #776) and should have been removed."
        )


class TestRemovedSitesDocumented:
    """
    The removed false-positive sites should be documented in removed_sites.json.
    """

    def test_cashme_in_removed_sites_json(self):
        """CashMe should be documented in removed_sites.json after the fix."""
        removed = load_removed_sites_json()
        assert "CashMe" in removed, (
            "CashMe should be listed in removed_sites.json to document why it "
            "was removed (false positive, issue #777)."
        )

    def test_instagram_in_removed_sites_json(self):
        """Instagram should be documented in removed_sites.json after the fix."""
        removed = load_removed_sites_json()
        assert "Instagram" in removed, (
            "Instagram should be listed in removed_sites.json to document why it "
            "was removed (false positive, issue #764)."
        )

    def test_photobucket_in_removed_sites_json(self):
        """Photobucket should be documented in removed_sites.json after the fix."""
        removed = load_removed_sites_json()
        assert "Photobucket" in removed, (
            "Photobucket should be listed in removed_sites.json to document why it "
            "was removed (false positive, issue #785)."
        )

    def test_4pda_in_removed_sites_json(self):
        """4pda should be documented in removed_sites.json after the fix."""
        removed = load_removed_sites_json()
        assert "4pda" in removed, (
            "4pda should be listed in removed_sites.json to document why it "
            "was removed (false positive, issue #784)."
        )

    def test_pokerstrategy_in_removed_sites_json(self):
        """PokerStrategy should be documented in removed_sites.json after the fix."""
        removed = load_removed_sites_json()
        assert "PokerStrategy" in removed, (
            "PokerStrategy should be listed in removed_sites.json to document why it "
            "was removed (false positive, issue #776)."
        )

    def test_cashme_removed_site_has_correct_url(self):
        """CashMe entry in removed_sites.json should have the correct cash.me URL."""
        removed = load_removed_sites_json()
        assert "CashMe" in removed, "CashMe must be in removed_sites.json"
        cashme = removed["CashMe"]
        assert "cash.me" in cashme.get("url", ""), (
            "CashMe entry in removed_sites.json should reference cash.me URL."
        )

    def test_cashme_removed_site_error_type(self):
        """CashMe entry in removed_sites.json should have errorType set."""
        removed = load_removed_sites_json()
        assert "CashMe" in removed, "CashMe must be in removed_sites.json"
        cashme = removed["CashMe"]
        assert "errorType" in cashme, (
            "CashMe entry in removed_sites.json should have an errorType field."
        )


class TestRemovedSitesMdDocumentation:
    """
    The removed_sites.md file should document the CashMe false positive.
    """

    REMOVED_SITES_MD_PATH = os.path.join(
        os.path.dirname(__file__), '..', 'removed_sites.md'
    )

    def test_cashme_documented_in_removed_sites_md(self):
        """removed_sites.md should mention CashMe after the fix."""
        with open(self.REMOVED_SITES_MD_PATH, 'r', encoding='utf-8') as f:
            content = f.read()
        assert "CashMe" in content, (
            "removed_sites.md should document CashMe as a removed site "
            "(false positive, issue #777)."
        )

    def test_cashme_issue_777_referenced_in_md(self):
        """removed_sites.md should reference issue #777 for CashMe."""
        with open(self.REMOVED_SITES_MD_PATH, 'r', encoding='utf-8') as f:
            content = f.read()
        assert "#777" in content, (
            "removed_sites.md should reference issue #777 for the CashMe false positive."
        )

    def test_instagram_documented_in_removed_sites_md(self):
        """removed_sites.md should mention Instagram after the fix."""
        with open(self.REMOVED_SITES_MD_PATH, 'r', encoding='utf-8') as f:
            content = f.read()
        assert "Instagram" in content, (
            "removed_sites.md should document Instagram as a removed site."
        )
