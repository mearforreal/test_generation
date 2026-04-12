# Suggested file path: tests/test_opennet_regex_fix.py

"""
Regression test for GitHub Issue #825:
opennet reports false positive for usernames containing "-"

The bug was that opennet's regexCheck was "^[^_]*$" which only excluded
underscores, but should have been "^[^-]*$" to exclude hyphens (dashes).
This caused usernames like "SoulU4o-eUI7n" to pass the regex check when
they should have been skipped (not checked) because opennet doesn't support
usernames with hyphens.
"""

import json
import re
import os
import pytest


def load_data_json():
    """Load the main data.json file from sherlock resources."""
    # Try different possible paths
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data.json'),
        'sherlock/resources/data.json',
        'data.json',
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError("Could not find data.json")


class TestOpennetRegexFix:
    """Tests for the opennet false positive fix for usernames containing '-'"""
    
    def test_opennet_exists_in_data(self):
        """Ensure opennet entry exists in data.json"""
        data = load_data_json()
        assert 'opennet' in data, "opennet should exist in data.json"
    
    def test_opennet_has_regex_check(self):
        """Ensure opennet has a regexCheck field"""
        data = load_data_json()
        opennet = data['opennet']
        assert 'regexCheck' in opennet, "opennet should have a regexCheck field"
    
    def test_opennet_regex_excludes_hyphen(self):
        """
        Test that opennet's regexCheck excludes usernames with hyphens.
        
        Bug: regexCheck was "^[^_]*$" (excluding underscores)
        Fix: regexCheck should be "^[^-]*$" (excluding hyphens/dashes)
        
        This test FAILS on buggy code (where regex is "^[^_]*$")
        and PASSES on fixed code (where regex is "^[^-]*$").
        """
        data = load_data_json()
        opennet = data['opennet']
        regex = opennet['regexCheck']
        
        # The fixed regex should NOT match usernames containing hyphens
        # Username from the bug report
        username_with_hyphen = "SoulU4o-eUI7n"
        
        match = re.match(regex, username_with_hyphen)
        
        # On fixed code: regex is "^[^-]*$", so username with hyphen should NOT match
        # On buggy code: regex is "^[^_]*$", so username with hyphen WOULD match (false positive)
        assert match is None, (
            f"opennet regexCheck '{regex}' should NOT match username with hyphen '{username_with_hyphen}'. "
            f"Usernames containing '-' should be skipped to avoid false positives. "
            f"The bug was that regexCheck was '^[^_]*$' (excluded underscores) instead of "
            f"'^[^-]*$' (excludes hyphens)."
        )
    
    def test_opennet_regex_is_correct_pattern(self):
        """
        Test that opennet's regexCheck is specifically "^[^-]*$" (the fixed pattern).
        
        This test FAILS on buggy code (where regex is "^[^_]*$")
        and PASSES on fixed code (where regex is "^[^-]*$").
        """
        data = load_data_json()
        opennet = data['opennet']
        regex = opennet['regexCheck']
        
        assert regex == "^[^-]*$", (
            f"opennet regexCheck should be '^[^-]*$' to exclude hyphens, "
            f"but got '{regex}'. "
            f"The buggy value was '^[^_]*$' which only excluded underscores."
        )
    
    def test_opennet_regex_allows_normal_usernames(self):
        """
        Test that opennet's fixed regexCheck still allows normal usernames without hyphens.
        """
        data = load_data_json()
        opennet = data['opennet']
        regex = opennet['regexCheck']
        
        # Normal usernames without hyphens should still pass
        normal_usernames = [
            "anonismus",  # the claimed username in data.json
            "blue",
            "user123",
            "test_user",  # underscore should be allowed
            "SimpleUser",
        ]
        
        for username in normal_usernames:
            match = re.match(regex, username)
            assert match is not None, (
                f"opennet regexCheck '{regex}' should match normal username '{username}'"
            )
    
    def test_opennet_regex_excludes_various_hyphen_usernames(self):
        """
        Test that opennet's regexCheck excludes various usernames containing hyphens.
        """
        data = load_data_json()
        opennet = data['opennet']
        regex = opennet['regexCheck']
        
        hyphen_usernames = [
            "SoulU4o-eUI7n",    # from the bug report
            "user-name",
            "test-123",
            "a-b-c",
            "-leading",
            "trailing-",
        ]
        
        for username in hyphen_usernames:
            match = re.match(regex, username)
            assert match is None, (
                f"opennet regexCheck '{regex}' should NOT match username with hyphen '{username}'"
            )
    
    def test_opennet_buggy_regex_would_fail(self):
        """
        Demonstrate that the buggy regex "^[^_]*$" incorrectly matches usernames with hyphens.
        This test documents what the bug was.
        """
        buggy_regex = "^[^_]*$"
        fixed_regex = "^[^-]*$"
        
        username_with_hyphen = "SoulU4o-eUI7n"
        
        # The buggy regex WOULD match (causing false positive)
        buggy_match = re.match(buggy_regex, username_with_hyphen)
        assert buggy_match is not None, (
            "Confirming the buggy regex '^[^_]*$' incorrectly matches hyphen usernames"
        )
        
        # The fixed regex should NOT match
        fixed_match = re.match(fixed_regex, username_with_hyphen)
        assert fixed_match is None, (
            "The fixed regex '^[^-]*$' correctly rejects hyphen usernames"
        )
    
    def test_opennet_regex_does_not_exclude_underscore(self):
        """
        Test that the fixed regex does NOT exclude underscores (only hyphens).
        The buggy version excluded underscores instead of hyphens.
        """
        data = load_data_json()
        opennet = data['opennet']
        regex = opennet['regexCheck']
        
        # Underscores should be allowed in the fixed version
        username_with_underscore = "user_name_test"
        match = re.match(regex, username_with_underscore)
        
        assert match is not None, (
            f"opennet regexCheck '{regex}' should allow underscores in usernames. "
            f"Only hyphens should be excluded."
        )


class TestRemovedSitesNoLongerContainFalsePositiveSites:
    """
    Tests to verify that sites that were causing false positives have been
    moved from removed_sites.json back to data.json (fixed and re-added).
    """
    
    def load_removed_sites_json(self):
        """Load removed_sites.json"""
        possible_paths = [
            os.path.join(os.path.dirname(__file__), '..', 'removed_sites.json'),
            'removed_sites.json',
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        
        return None
    
    def test_codepen_not_in_removed_sites(self):
        """
        Codepen was moved back to data.json with a fix.
        It should no longer appear in removed_sites.json.
        """
        removed = self.load_removed_sites_json()
        if removed is None:
            pytest.skip("removed_sites.json not found")
        
        assert 'Codepen' not in removed, (
            "Codepen should not be in removed_sites.json after the fix. "
            "It was re-added to data.json with proper configuration."
        )
    
    def test_coloururlovers_not_in_removed_sites(self):
        """
        ColourLovers was moved back to data.json with a fix.
        It should no longer appear in removed_sites.json.
        """
        removed = self.load_removed_sites_json()
        if removed is None:
            pytest.skip("removed_sites.json not found")
        
        assert 'ColourLovers' not in removed, (
            "ColourLovers should not be in removed_sites.json after the fix. "
            "It was re-added to data.json with proper configuration."
        )
    
    def test_imgur_not_in_removed_sites(self):
        """
        Imgur was moved back to data.json with a fix (using urlProbe).
        It should no longer appear in removed_sites.json.
        """
        removed = self.load_removed_sites_json()
        if removed is None:
            pytest.skip("removed_sites.json not found")
        
        assert 'Imgur' not in removed, (
            "Imgur should not be in removed_sites.json after the fix. "
            "It was re-added to data.json with proper configuration using urlProbe."
        )
    
    def test_codepen_in_data_json(self):
        """Codepen should be in data.json after the fix."""
        data = load_data_json()
        assert 'Codepen' in data, (
            "Codepen should be in data.json after being fixed and re-added."
        )
    
    def test_coloururlovers_in_data_json(self):
        """ColourLovers should be in data.json after the fix."""
        data = load_data_json()
        assert 'ColourLovers' in data, (
            "ColourLovers should be in data.json after being fixed and re-added."
        )
    
    def test_imgur_in_data_json(self):
        """Imgur should be in data.json after the fix."""
        data = load_data_json()
        assert 'Imgur' in data, (
            "Imgur should be in data.json after being fixed and re-added."
        )
