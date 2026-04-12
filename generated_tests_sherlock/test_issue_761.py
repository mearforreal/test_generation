# Suggested file path: tests/test_regression_issue_761.py

"""
Regression tests for GitHub Issue #761 - tracr.co (and related sites) reporting false positives.
These tests verify that:
1. tracr.co is NOT present in data.json (active sites) - it should be removed/in removed_sites
2. Linkedin is NOT present in data.json (active sites) - it was causing false positives
3. Taringa is NOT present in data.json (active sites) - it was causing false positives
4. tracr.co IS present in removed_sites.json
5. Taringa IS present in removed_sites.json
6. Linkedin IS present in removed_sites.json (with correct key name)
"""

import json
import os
import pytest


def load_json_file(filename):
    """Load a JSON file from the project root or sherlock/resources directory."""
    # Try different possible paths
    possible_paths = [
        filename,
        os.path.join("sherlock", "resources", filename),
        os.path.join("..", filename),
        os.path.join("..", "sherlock", "resources", filename),
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    
    raise FileNotFoundError(f"Could not find {filename} in any expected location")


def find_project_root():
    """Find the project root directory."""
    current = os.path.dirname(os.path.abspath(__file__))
    # Walk up to find the project root (where data.json or sherlock/ exists)
    for _ in range(5):
        if os.path.exists(os.path.join(current, "sherlock", "resources", "data.json")):
            return current
        if os.path.exists(os.path.join(current, "data.json")):
            return current
        current = os.path.dirname(current)
    return os.getcwd()


def get_data_json():
    """Load the main data.json file."""
    root = find_project_root()
    paths = [
        os.path.join(root, "sherlock", "resources", "data.json"),
        os.path.join(root, "data.json"),
    ]
    for path in paths:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    raise FileNotFoundError("Could not find data.json")


def get_removed_sites_json():
    """Load the removed_sites.json file."""
    root = find_project_root()
    paths = [
        os.path.join(root, "removed_sites.json"),
        os.path.join(root, "sherlock", "removed_sites.json"),
    ]
    for path in paths:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    raise FileNotFoundError("Could not find removed_sites.json")


class TestTracerCoRemovedFromActiveSites:
    """
    Test that tracr.co has been removed from data.json (active sites).
    Bug: tracr.co was in data.json causing false positives (site is dead/returns 502).
    Fix: tracr.co was moved to removed_sites.json.
    """

    def test_tracr_co_not_in_active_data_json(self):
        """
        tracr.co should NOT be in data.json (active sites).
        This test FAILS on buggy code (where tracr.co is in data.json)
        and PASSES on fixed code (where tracr.co has been removed from data.json).
        """
        data = get_data_json()
        assert "tracr.co" not in data, (
            "tracr.co should not be in data.json (active sites). "
            "It returns false positives because the site is dead (502 errors). "
            "It should be in removed_sites.json instead."
        )


class TestLinkedinRemovedFromActiveSites:
    """
    Test that Linkedin has been removed from data.json (active sites).
    Bug: Linkedin was in data.json causing false positives (redirects to login).
    Fix: Linkedin was moved to removed_sites.json.
    """

    def test_linkedin_not_in_active_data_json(self):
        """
        Linkedin should NOT be in data.json (active sites).
        This test FAILS on buggy code (where Linkedin is in data.json)
        and PASSES on fixed code (where Linkedin has been removed from data.json).
        """
        data = get_data_json()
        assert "Linkedin" not in data, (
            "Linkedin should not be in data.json (active sites). "
            "It returns false positives because users are prompted to login. "
            "It should be in removed_sites.json instead."
        )


class TestTaringaRemovedFromActiveSites:
    """
    Test that Taringa has been removed from data.json (active sites).
    Bug: Taringa was in data.json causing false positives.
    Fix: Taringa was moved to removed_sites.json.
    """

    def test_taringa_not_in_active_data_json(self):
        """
        Taringa should NOT be in data.json (active sites).
        This test FAILS on buggy code (where Taringa is in data.json)
        and PASSES on fixed code (where Taringa has been removed from data.json).
        """
        data = get_data_json()
        assert "Taringa" not in data, (
            "Taringa should not be in data.json (active sites). "
            "It returns false positives. "
            "It should be in removed_sites.json instead."
        )


class TestRemovedSitesContainsFalsePositives:
    """
    Test that removed_sites.json contains the sites that were causing false positives.
    """

    def test_tracr_co_in_removed_sites(self):
        """
        tracr.co should be in removed_sites.json.
        This test FAILS on buggy code (where tracr.co is not in removed_sites.json)
        and PASSES on fixed code (where tracr.co has been added to removed_sites.json).
        """
        removed = get_removed_sites_json()
        assert "tracr.co" in removed, (
            "tracr.co should be in removed_sites.json. "
            "The site is dead (502 errors) and reports as found for every search."
        )

    def test_taringa_in_removed_sites(self):
        """
        Taringa should be in removed_sites.json.
        This test FAILS on buggy code (where Taringa is not in removed_sites.json)
        and PASSES on fixed code (where Taringa has been added to removed_sites.json).
        """
        removed = get_removed_sites_json()
        assert "Taringa" in removed, (
            "Taringa should be in removed_sites.json. "
            "The site returns false positives."
        )

    def test_linkedin_in_removed_sites(self):
        """
        Linkedin should be in removed_sites.json.
        This test FAILS on buggy code (where Linkedin may have incorrect key)
        and PASSES on fixed code.
        """
        removed = get_removed_sites_json()
        # Check for either "Linkedin" or "linkedin.com" key
        linkedin_present = "Linkedin" in removed or "linkedin.com" in removed
        assert linkedin_present, (
            "Linkedin should be in removed_sites.json. "
            "The site returns false positives because it prompts for login."
        )


class TestTracerCoProperties:
    """
    Test that tracr.co entry in removed_sites.json has correct properties.
    """

    def test_tracr_co_has_correct_error_type(self):
        """
        tracr.co in removed_sites.json should have errorType 'message'.
        """
        removed = get_removed_sites_json()
        if "tracr.co" not in removed:
            pytest.fail("tracr.co not in removed_sites.json")
        
        entry = removed["tracr.co"]
        assert entry.get("errorType") == "message", (
            f"tracr.co errorType should be 'message', got: {entry.get('errorType')}"
        )

    def test_tracr_co_has_correct_url(self):
        """
        tracr.co in removed_sites.json should have the correct URL.
        """
        removed = get_removed_sites_json()
        if "tracr.co" not in removed:
            pytest.fail("tracr.co not in removed_sites.json")
        
        entry = removed["tracr.co"]
        assert "tracr.co" in entry.get("url", ""), (
            f"tracr.co URL should contain 'tracr.co', got: {entry.get('url')}"
        )

    def test_tracr_co_error_message(self):
        """
        tracr.co in removed_sites.json should have 'No search results' as error message.
        """
        removed = get_removed_sites_json()
        if "tracr.co" not in removed:
            pytest.fail("tracr.co not in removed_sites.json")
        
        entry = removed["tracr.co"]
        assert entry.get("errorMsg") == "No search results", (
            f"tracr.co errorMsg should be 'No search results', got: {entry.get('errorMsg')}"
        )


class TestSiteCountConsistency:
    """
    Test that the site count in data.json is consistent with the fix.
    """

    def test_active_sites_does_not_include_false_positive_sites(self):
        """
        The active sites (data.json) should not include any of the false positive sites
        identified in the bug report and fix.
        
        This test FAILS on buggy code and PASSES on fixed code.
        """
        data = get_data_json()
        false_positive_sites = ["tracr.co", "Linkedin", "Taringa"]
        
        found_false_positives = [site for site in false_positive_sites if site in data]
        
        assert len(found_false_positives) == 0, (
            f"The following false-positive sites were found in data.json but should be removed: "
            f"{found_false_positives}. These sites report as found for every search."
        )
