# Suggested file path: tests/test_regression_2091_new_sites.py

"""
Regression tests for GitHub Issue #2091 and PR #2092.
Tests verify that:
1. New sites (Spells8, 1337x, Instagram, CSSBattle, Codeberg, CyberDefenders,
   HackenProof, PentesterLab, TorrentGalaxy, Untappd) are present in data.json
2. Previously removed sites (1337x, Instagram) are no longer in removed_sites.json
"""

import json
import os
import pytest

# Locate the repository root relative to this test file
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_JSON_PATH = os.path.join(REPO_ROOT, "sherlock", "resources", "data.json")
REMOVED_SITES_JSON_PATH = os.path.join(REPO_ROOT, "removed_sites.json")


def load_data_json():
    with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_removed_sites_json():
    with open(REMOVED_SITES_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


class TestNewSitesAddedToDataJson:
    """Tests that new sites from PR #2092 are present in data.json"""

    def test_spells8_in_data_json(self):
        """Spells8 should be added to data.json (Issue #2091)"""
        data = load_data_json()
        assert "Spells8" in data, (
            "Spells8 site is missing from data.json. "
            "It should have been added as part of PR #2092 / Issue #2091."
        )

    def test_spells8_has_correct_url(self):
        """Spells8 entry should have the correct forum URL"""
        data = load_data_json()
        assert "Spells8" in data
        entry = data["Spells8"]
        assert "url" in entry, "Spells8 entry missing 'url' field"
        assert "forum.spells8.com" in entry["url"] or "spells8.com" in entry["url"], (
            f"Spells8 URL '{entry['url']}' does not contain expected domain"
        )

    def test_1337x_in_data_json(self):
        """1337x should be restored to data.json"""
        data = load_data_json()
        assert "1337x" in data, (
            "1337x site is missing from data.json. "
            "It should have been restored as part of PR #2092."
        )

    def test_1337x_has_correct_url(self):
        """1337x entry should have the correct URL"""
        data = load_data_json()
        assert "1337x" in data
        entry = data["1337x"]
        assert "url" in entry, "1337x entry missing 'url' field"
        assert "1337x.to" in entry["url"], (
            f"1337x URL '{entry['url']}' does not contain expected domain"
        )

    def test_instagram_in_data_json(self):
        """Instagram should be restored to data.json"""
        data = load_data_json()
        assert "Instagram" in data, (
            "Instagram site is missing from data.json. "
            "It should have been restored as part of PR #2092."
        )

    def test_instagram_has_correct_url(self):
        """Instagram entry should have the correct URL"""
        data = load_data_json()
        assert "Instagram" in data
        entry = data["Instagram"]
        assert "url" in entry, "Instagram entry missing 'url' field"
        assert "instagram.com" in entry["url"], (
            f"Instagram URL '{entry['url']}' does not contain expected domain"
        )

    def test_cssbattle_in_data_json(self):
        """CSSBattle should be added to data.json"""
        data = load_data_json()
        assert "CSSBattle" in data, (
            "CSSBattle site is missing from data.json. "
            "It should have been added as part of PR #2092."
        )

    def test_codeberg_in_data_json(self):
        """Codeberg should be added to data.json"""
        data = load_data_json()
        assert "Codeberg" in data, (
            "Codeberg site is missing from data.json. "
            "It should have been added as part of PR #2092."
        )

    def test_cyberdefenders_in_data_json(self):
        """CyberDefenders should be added to data.json"""
        data = load_data_json()
        assert "CyberDefenders" in data, (
            "CyberDefenders site is missing from data.json. "
            "It should have been added as part of PR #2092."
        )

    def test_hackenproof_in_data_json(self):
        """HackenProof (Hackers) should be added to data.json"""
        data = load_data_json()
        assert "HackenProof (Hackers)" in data, (
            "HackenProof (Hackers) site is missing from data.json. "
            "It should have been added as part of PR #2092."
        )

    def test_pentesterlab_in_data_json(self):
        """PentesterLab should be added to data.json"""
        data = load_data_json()
        assert "PentesterLab" in data, (
            "PentesterLab site is missing from data.json. "
            "It should have been added as part of PR #2092."
        )

    def test_torrentgalaxy_in_data_json(self):
        """TorrentGalaxy should be added to data.json"""
        data = load_data_json()
        assert "TorrentGalaxy" in data, (
            "TorrentGalaxy site is missing from data.json. "
            "It should have been added as part of PR #2092."
        )

    def test_untappd_in_data_json(self):
        """Untappd should be added to data.json"""
        data = load_data_json()
        assert "Untappd" in data, (
            "Untappd site is missing from data.json. "
            "It should have been added as part of PR #2092."
        )


class TestRemovedSitesNoLongerInRemovedSitesJson:
    """Tests that restored sites are removed from removed_sites.json"""

    def test_1337x_not_in_removed_sites_json(self):
        """1337x should NOT be in removed_sites.json after being restored"""
        removed = load_removed_sites_json()
        assert "1337x" not in removed, (
            "1337x is still present in removed_sites.json. "
            "It should have been removed when restored to data.json in PR #2092."
        )

    def test_instagram_not_in_removed_sites_json(self):
        """Instagram should NOT be in removed_sites.json after being restored"""
        removed = load_removed_sites_json()
        assert "Instagram" not in removed, (
            "Instagram is still present in removed_sites.json. "
            "It should have been removed when restored to data.json in PR #2092."
        )


class TestSiteCount:
    """Tests that the total site count reflects the additions"""

    def test_data_json_has_at_least_405_sites(self):
        """data.json should have at least 405 sites after the additions in PR #2092"""
        data = load_data_json()
        site_count = len(data)
        assert site_count >= 405, (
            f"data.json only has {site_count} sites, expected at least 405. "
            "New sites from PR #2092 may not have been added."
        )


class TestSpells8EntryDetails:
    """Detailed tests for the Spells8 entry"""

    def test_spells8_has_error_type(self):
        """Spells8 entry should have an errorType field"""
        data = load_data_json()
        assert "Spells8" in data
        entry = data["Spells8"]
        assert "errorType" in entry, "Spells8 entry missing 'errorType' field"

    def test_spells8_has_url_main(self):
        """Spells8 entry should have a urlMain field"""
        data = load_data_json()
        assert "Spells8" in data
        entry = data["Spells8"]
        assert "urlMain" in entry, "Spells8 entry missing 'urlMain' field"
        assert "spells8.com" in entry["urlMain"], (
            f"Spells8 urlMain '{entry['urlMain']}' does not reference spells8.com"
        )

    def test_spells8_has_username_claimed(self):
        """Spells8 entry should have a username_claimed field"""
        data = load_data_json()
        assert "Spells8" in data
        entry = data["Spells8"]
        assert "username_claimed" in entry, "Spells8 entry missing 'username_claimed' field"
        assert entry["username_claimed"], "Spells8 'username_claimed' should not be empty"


class TestRestoredSitesDetails:
    """Tests for details of restored sites"""

    def test_1337x_has_error_msg(self):
        """1337x should have errorMsg defined (as list or string)"""
        data = load_data_json()
        assert "1337x" in data
        entry = data["1337x"]
        assert "errorMsg" in entry, "1337x entry missing 'errorMsg' field"

    def test_1337x_error_type_is_message(self):
        """1337x should use message-based error detection"""
        data = load_data_json()
        assert "1337x" in data
        entry = data["1337x"]
        assert entry.get("errorType") == "message", (
            f"1337x errorType should be 'message', got '{entry.get('errorType')}'"
        )

    def test_instagram_has_url_probe(self):
        """Instagram entry should have urlProbe field"""
        data = load_data_json()
        assert "Instagram" in data
        entry = data["Instagram"]
        assert "urlProbe" in entry, "Instagram entry missing 'urlProbe' field"
