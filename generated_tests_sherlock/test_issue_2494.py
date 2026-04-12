# Suggested file path: tests/test_torrentgalaxy_removed.py

"""
Regression test for GitHub Issue #2494:
TorrentGalaxy should be removed from the active sites list (data.json)
and added to the removed-sites documentation.

- FAILS on buggy code (TorrentGalaxy still present in data.json)
- PASSES on fixed code (TorrentGalaxy removed from data.json)
"""

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file relative to this test file."""
    # Try common locations
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(base_dir, "sherlock_project", "resources", "data.json"),
        os.path.join(base_dir, "sherlock", "resources", "data.json"),
        os.path.join(base_dir, "data.json"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    raise FileNotFoundError(
        f"Could not find data.json. Searched: {candidates}"
    )


def get_removed_sites_path():
    """Find the removed-sites.md file relative to this test file."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(base_dir, "docs", "removed-sites.md"),
        os.path.join(base_dir, "removed-sites.md"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    raise FileNotFoundError(
        f"Could not find removed-sites.md. Searched: {candidates}"
    )


@pytest.fixture
def data():
    """Load and return the parsed data.json content."""
    path = get_data_json_path()
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


class TestTorrentGalaxyRemoved:
    """Tests verifying TorrentGalaxy has been removed from active sites."""

    def test_torrentgalaxy_not_in_active_sites(self, data):
        """
        TorrentGalaxy must NOT be present in data.json (active sites).
        
        Bug: TorrentGalaxy was still in data.json causing false positives
        because the site went offline in March 2025.
        Fix: TorrentGalaxy entry was removed from data.json.
        """
        assert "TorrentGalaxy" not in data, (
            "TorrentGalaxy should have been removed from data.json "
            "(active sites list) because the site went offline in March 2025. "
            "See GitHub Issue #2494."
        )

    def test_torrentgalaxy_url_not_referenced(self, data):
        """
        The torrentgalaxy.to URL should not appear in any active site entry.
        
        Bug: TorrentGalaxy entry pointed to https://torrentgalaxy.to/profile/{}
        which was returning false positives for an offline site.
        """
        torrentgalaxy_urls = []
        for site_name, site_data in data.items():
            url = site_data.get("url", "")
            url_main = site_data.get("urlMain", "")
            if "torrentgalaxy.to" in url or "torrentgalaxy.to" in url_main:
                torrentgalaxy_urls.append(site_name)
        
        assert len(torrentgalaxy_urls) == 0, (
            f"Found torrentgalaxy.to URLs in active sites: {torrentgalaxy_urls}. "
            "TorrentGalaxy should be fully removed from data.json."
        )

    def test_torrentgalaxy_documented_in_removed_sites(self):
        """
        TorrentGalaxy should be documented in removed-sites.md.
        
        After removing a site, it should be documented explaining why
        it was removed (site went offline in March 2025).
        """
        path = get_removed_sites_path()
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        
        assert "TorrentGalaxy" in content, (
            "TorrentGalaxy should be documented in docs/removed-sites.md "
            "explaining that the site went offline in March 2025. "
            "See GitHub Issue #2494 and PR #2493."
        )

    def test_pychess_added_to_active_sites(self, data):
        """
        Pychess should be present in data.json (active sites).
        
        The fix (PR #2493) also added Pychess support.
        This verifies the fix was applied correctly.
        """
        assert "Pychess" in data, (
            "Pychess should have been added to data.json as part of PR #2493 fix."
        )

    def test_pychess_has_required_fields(self, data):
        """
        Pychess entry should have required fields with correct values.
        """
        if "Pychess" not in data:
            pytest.skip("Pychess not in data.json (fix not applied)")
        
        pychess = data["Pychess"]
        
        assert "errorType" in pychess, "Pychess must have 'errorType'"
        assert pychess["errorType"] == "message", (
            f"Pychess errorType should be 'message', got '{pychess.get('errorType')}'"
        )
        assert "url" in pychess, "Pychess must have 'url'"
        assert "pychess.org" in pychess["url"], (
            f"Pychess URL should point to pychess.org, got '{pychess.get('url')}'"
        )
        assert "username_claimed" in pychess, "Pychess must have 'username_claimed'"

    def test_data_json_is_valid_json(self):
        """
        data.json must be valid JSON (no trailing commas or syntax errors).
        
        The buggy version had a trailing comma in the CashApp entry which
        could cause JSON parse failures in strict parsers.
        """
        path = get_data_json_path()
        try:
            with open(path, "r", encoding="utf-8") as f:
                json.load(f)
        except json.JSONDecodeError as e:
            pytest.fail(
                f"data.json contains invalid JSON: {e}. "
                "Check for trailing commas or other syntax errors."
            )

    def test_casapp_entry_no_trailing_comma(self, data):
        """
        The CashApp entry should be parseable (no trailing comma issue).
        Buggy version had trailing comma: "username_claimed": "hotdiggitydog",
        Fixed version: "username_claimed": "hotdiggitydog"
        
        Since Python's json module handles trailing commas by failing to parse,
        the mere fact that data loaded successfully in the fixture proves this.
        We just verify the CashApp entry is intact.
        """
        # If we got here, data.json loaded successfully which means no trailing comma
        assert "Cash App" in data or any(
            "cash" in k.lower() for k in data.keys()
        ), "CashApp/Cash App entry should exist in data.json"
