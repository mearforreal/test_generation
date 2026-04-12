# Suggested file path: tests/test_onlyfans_removed.py

"""
Regression test for GitHub Issue #1744: OnlyFans False Negative
Tests that OnlyFans has been removed from data.json (active sites) and
added to removed_sites.json to prevent false negatives.
"""

import json
import os
import pytest


def get_project_root():
    """Get the project root directory."""
    # Walk up from this test file to find the project root
    current = os.path.dirname(os.path.abspath(__file__))
    # Go up one level if tests are in a subdirectory
    parent = os.path.dirname(current)
    return parent


def load_data_json():
    """Load the main data.json file."""
    project_root = get_project_root()
    data_json_path = os.path.join(project_root, "sherlock", "resources", "data.json")
    if not os.path.exists(data_json_path):
        # Try alternate path
        data_json_path = os.path.join(project_root, "data.json")
    with open(data_json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_removed_sites_json():
    """Load the removed_sites.json file."""
    project_root = get_project_root()
    removed_json_path = os.path.join(project_root, "removed_sites.json")
    with open(removed_json_path, "r", encoding="utf-8") as f:
        return json.load(f)


class TestOnlyFansRemoved:
    """Tests verifying OnlyFans was removed from active sites due to false negatives."""

    def test_onlyfans_not_in_data_json(self):
        """
        Test that OnlyFans is NOT present in sherlock/resources/data.json.
        
        Bug: OnlyFans was in data.json causing false negatives because:
        - The API endpoint (https://onlyfans.com/api2/v2/users/{}) requires auth tokens
        - Direct URL (https://onlyfans.com/{}) always returns 200 regardless of username
        
        Fix: OnlyFans was removed from data.json
        This test FAILS on buggy code (OnlyFans present) and PASSES on fixed code (OnlyFans absent).
        """
        data = load_data_json()
        assert "OnlyFans" not in data, (
            "OnlyFans should NOT be in data.json because it causes false negatives. "
            "The site returns HTTP 200 for non-existent users and the API requires "
            "authentication tokens. See issue #1744 and PR #1775."
        )

    def test_onlyfans_in_removed_sites_json(self):
        """
        Test that OnlyFans IS present in removed_sites.json.
        
        Fix: OnlyFans was moved to removed_sites.json with documentation
        explaining why it was removed (false negatives due to API requiring tokens).
        
        This test FAILS on buggy code (OnlyFans not in removed_sites) and 
        PASSES on fixed code (OnlyFans in removed_sites).
        """
        removed_sites = load_removed_sites_json()
        assert "OnlyFans" in removed_sites, (
            "OnlyFans should be in removed_sites.json because it cannot reliably "
            "detect username existence (always returns HTTP 200, API requires auth). "
            "See issue #1744 and PR #1775."
        )

    def test_onlyfans_removed_entry_has_correct_url(self):
        """
        Test that the OnlyFans entry in removed_sites.json has the correct URL.
        """
        removed_sites = load_removed_sites_json()
        if "OnlyFans" not in removed_sites:
            pytest.skip("OnlyFans not in removed_sites.json - covered by other test")
        
        onlyfans_entry = removed_sites["OnlyFans"]
        assert onlyfans_entry.get("url") == "https://onlyfans.com/{}", (
            "OnlyFans entry in removed_sites.json should have correct URL"
        )

    def test_onlyfans_removed_entry_has_correct_urlmain(self):
        """
        Test that the OnlyFans entry in removed_sites.json has the correct urlMain.
        """
        removed_sites = load_removed_sites_json()
        if "OnlyFans" not in removed_sites:
            pytest.skip("OnlyFans not in removed_sites.json - covered by other test")
        
        onlyfans_entry = removed_sites["OnlyFans"]
        assert onlyfans_entry.get("urlMain") == "https://onlyfans.com/", (
            "OnlyFans entry in removed_sites.json should have correct urlMain"
        )

    def test_onlyfans_removed_entry_is_nsfw(self):
        """
        Test that the OnlyFans entry in removed_sites.json is marked as NSFW.
        """
        removed_sites = load_removed_sites_json()
        if "OnlyFans" not in removed_sites:
            pytest.skip("OnlyFans not in removed_sites.json - covered by other test")
        
        onlyfans_entry = removed_sites["OnlyFans"]
        assert onlyfans_entry.get("isNSFW") is True, (
            "OnlyFans entry in removed_sites.json should be marked as isNSFW: true"
        )

    def test_onlyfans_removed_entry_has_error_type(self):
        """
        Test that the OnlyFans entry in removed_sites.json has errorType set.
        """
        removed_sites = load_removed_sites_json()
        if "OnlyFans" not in removed_sites:
            pytest.skip("OnlyFans not in removed_sites.json - covered by other test")
        
        onlyfans_entry = removed_sites["OnlyFans"]
        assert "errorType" in onlyfans_entry, (
            "OnlyFans entry in removed_sites.json should have errorType field"
        )
        assert onlyfans_entry["errorType"] == "status_code", (
            "OnlyFans entry in removed_sites.json should have errorType: status_code"
        )

    def test_data_json_is_valid_json(self):
        """
        Sanity check: data.json should be valid JSON and loadable.
        """
        try:
            data = load_data_json()
            assert isinstance(data, dict), "data.json should contain a JSON object"
            assert len(data) > 0, "data.json should not be empty"
        except (json.JSONDecodeError, FileNotFoundError) as e:
            pytest.fail(f"data.json could not be loaded: {e}")

    def test_removed_sites_json_is_valid_json(self):
        """
        Sanity check: removed_sites.json should be valid JSON and loadable.
        """
        try:
            removed_sites = load_removed_sites_json()
            assert isinstance(removed_sites, dict), "removed_sites.json should contain a JSON object"
            assert len(removed_sites) > 0, "removed_sites.json should not be empty"
        except (json.JSONDecodeError, FileNotFoundError) as e:
            pytest.fail(f"removed_sites.json could not be loaded: {e}")


class TestOnlyFansDataIntegrity:
    """Additional integrity tests related to the OnlyFans fix."""

    def test_onlyfans_username_claimed_in_removed_sites(self):
        """
        Test that the OnlyFans entry in removed_sites.json has a username_claimed field.
        This is used for documentation purposes.
        """
        removed_sites = load_removed_sites_json()
        if "OnlyFans" not in removed_sites:
            pytest.skip("OnlyFans not in removed_sites.json - covered by other test")
        
        onlyfans_entry = removed_sites["OnlyFans"]
        assert "username_claimed" in onlyfans_entry, (
            "OnlyFans entry in removed_sites.json should have username_claimed field"
        )

    def test_no_onlyfans_api_probe_in_data_json(self):
        """
        Test that the broken OnlyFans API probe URL is not active in data.json.
        
        The API endpoint https://onlyfans.com/api2/v2/users/{} requires authentication
        tokens and returns 400 errors, making it unusable for username detection.
        """
        data = load_data_json()
        # OnlyFans should not be in data.json at all
        assert "OnlyFans" not in data, (
            "OnlyFans with broken API probe should not be in data.json. "
            "The API requires auth tokens and causes false negatives."
        )
        
        # Also check that no site is using the broken OnlyFans API endpoint as probe
        for site_name, site_data in data.items():
            url_probe = site_data.get("urlProbe", "")
            assert "onlyfans.com/api2/v2/users" not in url_probe, (
                f"Site '{site_name}' should not use the broken OnlyFans API probe URL "
                f"which requires authentication tokens."
            )
