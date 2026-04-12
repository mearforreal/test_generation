# Suggested file path: tests/test_instagram_and_restored_sites.py

"""
Regression tests for GitHub Issue #1797 and PR #2092.
Tests verify that Instagram and other sites (1337x, CSSBattle, Codeberg, etc.)
are present in data.json and that Instagram/1337x are NOT in removed_sites.json.
"""

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file."""
    # Try common locations relative to the test file
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(base_dir, "sherlock", "resources", "data.json"),
        os.path.join(base_dir, "sherlock", "data.json"),
        os.path.join(base_dir, "data.json"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    raise FileNotFoundError("Could not find data.json")


def get_removed_sites_json_path():
    """Find the removed_sites.json file."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(base_dir, "removed_sites.json"),
        os.path.join(base_dir, "sherlock", "removed_sites.json"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    raise FileNotFoundError("Could not find removed_sites.json")


def get_sites_md_path():
    """Find the sites.md file."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(base_dir, "sites.md"),
        os.path.join(base_dir, "sherlock", "sites.md"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    raise FileNotFoundError("Could not find sites.md")


@pytest.fixture(scope="module")
def data_json():
    with open(get_data_json_path(), "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def removed_sites_json():
    with open(get_removed_sites_json_path(), "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def sites_md_content():
    with open(get_sites_md_path(), "r", encoding="utf-8") as f:
        return f.read()


class TestInstagramRestored:
    """Tests verifying Instagram was restored to data.json (Issue #1797)."""

    def test_instagram_present_in_data_json(self, data_json):
        """Instagram should be in data.json after fix."""
        assert "Instagram" in data_json, (
            "Instagram should be present in data.json but was not found. "
            "This indicates the site was not restored (Issue #1797)."
        )

    def test_instagram_has_correct_url(self, data_json):
        """Instagram entry should have the correct URL."""
        assert "Instagram" in data_json, "Instagram not in data.json"
        instagram = data_json["Instagram"]
        assert "url" in instagram, "Instagram entry missing 'url' field"
        assert "instagram.com" in instagram["url"], (
            f"Instagram URL should contain 'instagram.com', got: {instagram.get('url')}"
        )

    def test_instagram_has_url_probe(self, data_json):
        """Instagram entry should have urlProbe pointing to picuki."""
        assert "Instagram" in data_json, "Instagram not in data.json"
        instagram = data_json["Instagram"]
        assert "urlProbe" in instagram, "Instagram entry missing 'urlProbe' field"
        assert "picuki.com" in instagram["urlProbe"], (
            f"Instagram urlProbe should contain 'picuki.com', got: {instagram.get('urlProbe')}"
        )

    def test_instagram_has_error_type(self, data_json):
        """Instagram entry should have errorType set."""
        assert "Instagram" in data_json, "Instagram not in data.json"
        instagram = data_json["Instagram"]
        assert "errorType" in instagram, "Instagram entry missing 'errorType' field"

    def test_instagram_has_username_claimed(self, data_json):
        """Instagram entry should have username_claimed set."""
        assert "Instagram" in data_json, "Instagram not in data.json"
        instagram = data_json["Instagram"]
        assert "username_claimed" in instagram, "Instagram entry missing 'username_claimed' field"

    def test_instagram_not_in_removed_sites(self, removed_sites_json):
        """Instagram should NOT be in removed_sites.json after being restored."""
        assert "Instagram" not in removed_sites_json, (
            "Instagram should have been removed from removed_sites.json after being restored, "
            "but it still appears there. This indicates the fix was not applied."
        )

    def test_instagram_in_sites_md(self, sites_md_content):
        """Instagram should appear in sites.md after being restored."""
        assert "Instagram" in sites_md_content, (
            "Instagram should be listed in sites.md but was not found."
        )


class Test1337xRestored:
    """Tests verifying 1337x was restored to data.json (PR #2092)."""

    def test_1337x_present_in_data_json(self, data_json):
        """1337x should be in data.json after fix."""
        assert "1337x" in data_json, (
            "1337x should be present in data.json but was not found. "
            "This indicates the site was not restored."
        )

    def test_1337x_has_correct_url(self, data_json):
        """1337x entry should have the correct URL."""
        assert "1337x" in data_json, "1337x not in data.json"
        site = data_json["1337x"]
        assert "url" in site, "1337x entry missing 'url' field"
        assert "1337x" in site["url"], (
            f"1337x URL should contain '1337x', got: {site.get('url')}"
        )

    def test_1337x_not_in_removed_sites(self, removed_sites_json):
        """1337x should NOT be in removed_sites.json after being restored."""
        assert "1337x" not in removed_sites_json, (
            "1337x should have been removed from removed_sites.json after being restored, "
            "but it still appears there."
        )

    def test_1337x_in_sites_md(self, sites_md_content):
        """1337x should appear in sites.md after being restored."""
        assert "1337x" in sites_md_content, (
            "1337x should be listed in sites.md but was not found."
        )


class TestNewSitesAdded:
    """Tests verifying new sites were added in PR #2092."""

    def test_cssbattle_in_data_json(self, data_json):
        """CSSBattle should be in data.json."""
        assert "CSSBattle" in data_json, (
            "CSSBattle should be present in data.json but was not found."
        )

    def test_codeberg_in_data_json(self, data_json):
        """Codeberg should be in data.json."""
        assert "Codeberg" in data_json, (
            "Codeberg should be present in data.json but was not found."
        )

    def test_cyberdefenders_in_data_json(self, data_json):
        """CyberDefenders should be in data.json."""
        assert "CyberDefenders" in data_json, (
            "CyberDefenders should be present in data.json but was not found."
        )

    def test_hackenproof_in_data_json(self, data_json):
        """HackenProof (Hackers) should be in data.json."""
        assert "HackenProof (Hackers)" in data_json, (
            "HackenProof (Hackers) should be present in data.json but was not found."
        )

    def test_pentesterlab_in_data_json(self, data_json):
        """PentesterLab should be in data.json."""
        assert "PentesterLab" in data_json, (
            "PentesterLab should be present in data.json but was not found."
        )

    def test_spells8_in_data_json(self, data_json):
        """Spells8 should be in data.json."""
        assert "Spells8" in data_json, (
            "Spells8 should be present in data.json but was not found."
        )

    def test_torrentgalaxy_in_data_json(self, data_json):
        """TorrentGalaxy should be in data.json."""
        assert "TorrentGalaxy" in data_json, (
            "TorrentGalaxy should be present in data.json but was not found."
        )

    def test_untappd_in_data_json(self, data_json):
        """Untappd should be in data.json."""
        assert "Untappd" in data_json, (
            "Untappd should be present in data.json but was not found."
        )


class TestSitesMdSiteCount:
    """Tests verifying sites.md reflects the correct count."""

    def test_sites_md_mentions_405_sites(self, sites_md_content):
        """sites.md should list 405 sites after the fix (not 389)."""
        assert "405 Sites In Total" in sites_md_content, (
            "sites.md should mention '405 Sites In Total' after fix, "
            "but this text was not found. The site count was likely not updated "
            "or new sites were not added."
        )

    def test_sites_md_does_not_say_389(self, sites_md_content):
        """sites.md should not still say 389 sites (the pre-fix count)."""
        assert "389 Sites In Total" not in sites_md_content, (
            "sites.md still says '389 Sites In Total', which is the pre-fix value. "
            "The site count should have been updated to 405."
        )
