# Suggested file path: tests/test_regression_762_false_positives.py

import json
import os
import pytest


def load_data_json():
    """Load the main data.json file used by sherlock."""
    # Try multiple possible paths
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock', 'resources', 'data.json'),
        'sherlock/resources/data.json',
        'data.json',
    ]
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    raise FileNotFoundError("Could not find data.json")


def load_removed_sites_json():
    """Load the removed_sites.json file."""
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'removed_sites.json'),
        'removed_sites.json',
    ]
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    raise FileNotFoundError("Could not find removed_sites.json")


class TestLinkedinFalsePositiveFix:
    """
    Regression tests for GitHub Issue #762 - LinkedIn false positive.
    
    The fix removes LinkedIn, Taringa, and tracr.co from data.json
    (active sites) and moves them to removed_sites.json with updated
    error messages to prevent false positives.
    """

    def test_linkedin_not_in_active_data_json(self):
        """
        LinkedIn should NOT be in data.json (active sites) after the fix.
        
        Bug: LinkedIn was in data.json causing false positives because
        users are redirected to login page instead of getting a proper
        not-found response.
        
        Fixed: LinkedIn removed from data.json entirely.
        """
        data = load_data_json()
        assert "Linkedin" not in data, (
            "Linkedin should not be in data.json (active sites) - "
            "it causes false positives due to login redirect"
        )

    def test_taringa_not_in_active_data_json(self):
        """
        Taringa should NOT be in data.json (active sites) after the fix.
        
        Bug: Taringa was in data.json causing false positives.
        Fixed: Taringa removed from data.json.
        """
        data = load_data_json()
        assert "Taringa" not in data, (
            "Taringa should not be in data.json (active sites) - "
            "it causes false positives"
        )

    def test_tracr_co_not_in_active_data_json(self):
        """
        tracr.co should NOT be in data.json (active sites) after the fix.
        
        Bug: tracr.co was in data.json causing false positives (site appears shut down).
        Fixed: tracr.co removed from data.json.
        """
        data = load_data_json()
        assert "tracr.co" not in data, (
            "tracr.co should not be in data.json (active sites) - "
            "it causes false positives (site appears to be shut down)"
        )

    def test_linkedin_in_removed_sites_with_correct_key(self):
        """
        LinkedIn should be in removed_sites.json with key 'Linkedin' (not 'linkedin.com').
        
        Bug: The key was 'linkedin.com' in removed_sites.json.
        Fixed: Key changed to 'Linkedin'.
        """
        removed = load_removed_sites_json()
        assert "Linkedin" in removed, (
            "Linkedin should be present in removed_sites.json with key 'Linkedin'"
        )

    def test_linkedin_old_key_not_in_removed_sites(self):
        """
        The old key 'linkedin.com' should NOT be in removed_sites.json after fix.
        
        Bug: LinkedIn was stored with key 'linkedin.com' in removed_sites.json.
        Fixed: Key renamed to 'Linkedin'.
        """
        removed = load_removed_sites_json()
        assert "linkedin.com" not in removed, (
            "Old key 'linkedin.com' should not be in removed_sites.json - "
            "it was renamed to 'Linkedin'"
        )

    def test_linkedin_removed_sites_error_message_updated(self):
        """
        LinkedIn in removed_sites.json should use 'could not be found' error message.
        
        Bug: The errorMsg was 'This profile is not available'.
        Fixed: The errorMsg is 'could not be found'.
        """
        removed = load_removed_sites_json()
        assert "Linkedin" in removed, "Linkedin must be in removed_sites.json"
        
        linkedin_entry = removed["Linkedin"]
        assert linkedin_entry.get("errorMsg") == "could not be found", (
            f"LinkedIn errorMsg should be 'could not be found', "
            f"got: {linkedin_entry.get('errorMsg')!r}. "
            f"The old message 'This profile is not available' caused false positives."
        )

    def test_linkedin_removed_sites_old_error_message_not_present(self):
        """
        LinkedIn in removed_sites.json should NOT use the old error message.
        
        Bug: errorMsg was 'This profile is not available' which didn't correctly
        detect non-existent profiles.
        Fixed: Changed to 'could not be found'.
        """
        removed = load_removed_sites_json()
        if "Linkedin" in removed:
            linkedin_entry = removed["Linkedin"]
            assert linkedin_entry.get("errorMsg") != "This profile is not available", (
                "LinkedIn errorMsg 'This profile is not available' is the buggy value "
                "that caused false positives - should be 'could not be found'"
            )

    def test_taringa_in_removed_sites(self):
        """
        Taringa should be in removed_sites.json after being removed from data.json.
        
        Fixed: Taringa added to removed_sites.json.
        """
        removed = load_removed_sites_json()
        assert "Taringa" in removed, (
            "Taringa should be in removed_sites.json since it causes false positives"
        )

    def test_tracr_co_in_removed_sites(self):
        """
        tracr.co should be in removed_sites.json after being removed from data.json.
        
        Fixed: tracr.co added to removed_sites.json.
        """
        removed = load_removed_sites_json()
        assert "tracr.co" in removed, (
            "tracr.co should be in removed_sites.json since the site appears to be shut down"
        )

    def test_linkedin_url_correct_in_removed_sites(self):
        """
        LinkedIn entry in removed_sites.json should have correct URL.
        """
        removed = load_removed_sites_json()
        assert "Linkedin" in removed, "Linkedin must be in removed_sites.json"
        
        linkedin_entry = removed["Linkedin"]
        assert "url" in linkedin_entry, "Linkedin entry should have 'url' field"
        assert "linkedin.com" in linkedin_entry["url"], (
            f"Linkedin URL should contain 'linkedin.com', got: {linkedin_entry['url']!r}"
        )

    def test_data_json_is_valid_json(self):
        """
        data.json should be valid JSON and loadable without errors.
        """
        data = load_data_json()
        assert isinstance(data, dict), "data.json should contain a JSON object/dict"
        assert len(data) > 0, "data.json should not be empty"

    def test_removed_sites_json_is_valid_json(self):
        """
        removed_sites.json should be valid JSON and loadable without errors.
        """
        removed = load_removed_sites_json()
        assert isinstance(removed, dict), "removed_sites.json should contain a JSON object/dict"
        assert len(removed) > 0, "removed_sites.json should not be empty"

    def test_no_false_positive_sites_in_active_list(self):
        """
        None of the sites known to cause false positives (from issue #762, #761, #763)
        should be in the active data.json.
        
        Sites removed due to false positives: Linkedin, Taringa, tracr.co
        """
        data = load_data_json()
        false_positive_sites = ["Linkedin", "Taringa", "tracr.co"]
        
        found_sites = [site for site in false_positive_sites if site in data]
        
        assert len(found_sites) == 0, (
            f"The following sites known to cause false positives were found in "
            f"data.json (active sites): {found_sites}. "
            f"They should be moved to removed_sites.json."
        )
