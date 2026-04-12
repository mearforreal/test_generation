# Suggested file path: tests/test_twitter_regex_check.py

"""
Regression test for GitHub Issue #1034: False positive twitter
Tests that Twitter username validation is properly configured in data.json
and that overly long usernames are rejected via regexCheck.
"""

import json
import os
import re
import pytest


def load_data_json():
    """Load the sherlock data.json file."""
    # Try multiple possible paths
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data.json'),
        os.path.join('sherlock', 'resources', 'data.json'),
        os.path.join('data.json'),
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError("Could not find data.json in expected locations")


class TestTwitterRegexCheck:
    """Tests for Twitter false positive fix (Issue #1034)."""

    def test_twitter_not_in_data_json(self):
        """
        Twitter should NOT be in data.json after the fix.
        In the buggy version, Twitter was in data.json without a regexCheck,
        causing false positives for long usernames.
        After the fix, Twitter is removed from data.json (moved to removed_sites.json).
        """
        data = load_data_json()
        assert "Twitter" not in data, (
            "Twitter should not be in data.json after the fix. "
            "It was causing false positives for long usernames like "
            "'adjfhjuefhujrqehfhdbdfjvndfjgre' (Issue #1034)."
        )

    def test_twitter_username_too_long_rejected(self):
        """
        Twitter usernames longer than 15 characters should be rejected.
        The username 'adjfhjuefhujrqehfhdbdfjvndfjgre' that caused the false positive
        has 30 characters, which exceeds Twitter's 15 character limit.
        """
        # The regex that should be applied to Twitter usernames
        twitter_regex = r'^[a-zA-Z0-9_]{0,15}$'
        
        # Username from the bug report that caused false positive
        false_positive_username = 'adjfhjuefhujrqehfhdbdfjvndfjgre'
        
        # This username should NOT match the valid Twitter username pattern
        assert not re.match(twitter_regex, false_positive_username), (
            f"Username '{false_positive_username}' should be rejected by Twitter's "
            f"regex check (max 15 chars), but it matched."
        )

    def test_twitter_valid_usernames_accepted(self):
        """
        Valid Twitter usernames (1-15 alphanumeric/underscore chars) should be accepted.
        """
        twitter_regex = r'^[a-zA-Z0-9_]{0,15}$'
        
        valid_usernames = ['blue', 'jack', 'test_user', 'User123', 'a' * 15]
        
        for username in valid_usernames:
            assert re.match(twitter_regex, username), (
                f"Valid Twitter username '{username}' should match the regex check."
            )

    def test_twitter_invalid_long_usernames_rejected(self):
        """
        Twitter usernames longer than 15 characters should be rejected by regexCheck.
        These are the kind of usernames that caused false positives.
        """
        twitter_regex = r'^[a-zA-Z0-9_]{0,15}$'
        
        invalid_usernames = [
            'adjfhjuefhujrqehfhdbdfjvndfjgre',  # from bug report
            'a' * 16,  # exactly one too long
            'noonewouldeverusethis7',  # typical test unclaimed username (22 chars)
            'verylongusernamethatexceeds15chars',
        ]
        
        for username in invalid_usernames:
            assert not re.match(twitter_regex, username), (
                f"Invalid Twitter username '{username}' (too long) should be rejected "
                f"by the regex check, but it matched."
            )

    def test_removed_sites_json_contains_twitter_with_regex(self):
        """
        After the fix, removed_sites.json should contain Twitter with regexCheck.
        This ensures the fix properly moved Twitter to removed_sites.json with validation.
        """
        possible_paths = [
            os.path.join(os.path.dirname(__file__), '..', 'removed_sites.json'),
            os.path.join('removed_sites.json'),
        ]
        
        removed_sites_path = None
        for path in possible_paths:
            if os.path.exists(path):
                removed_sites_path = path
                break
        
        if removed_sites_path is None:
            pytest.skip("removed_sites.json not found, skipping this check")
        
        with open(removed_sites_path, 'r', encoding='utf-8') as f:
            removed_sites = json.load(f)
        
        assert "Twitter" in removed_sites, (
            "Twitter should be present in removed_sites.json after the fix."
        )
        
        twitter_config = removed_sites["Twitter"]
        assert "regexCheck" in twitter_config, (
            "Twitter entry in removed_sites.json should have a regexCheck field "
            "to prevent false positives for long usernames."
        )
        
        regex_check = twitter_config["regexCheck"]
        assert regex_check == r'^[a-zA-Z0-9_]{0,15}$', (
            f"Twitter regexCheck should be '^[a-zA-Z0-9_]{{0,15}}$' but got '{regex_check}'"
        )


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
