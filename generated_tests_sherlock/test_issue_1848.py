# Suggested file path: tests/test_data_json_steam_bugcrowd.py

"""
Regression tests for GitHub Issue #1848 and PR #2104:
- Steam Community (User) should be present in data.json (not in removed_sites.json)
- BugCrowd should be present in data.json
- "Steam" entry should NOT be in removed_sites.json (it was incorrectly placed there)
- "Steam Community (User)" entry should be in data.json with correct configuration
"""

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file relative to the project root."""
    # Try common locations
    candidates = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock', 'resources', 'data.json'),
        'sherlock/resources/data.json',
        'data.json',
    ]
    for path in candidates:
        normalized = os.path.normpath(path)
        if os.path.isfile(normalized):
            return normalized
    raise FileNotFoundError("Could not find data.json")


def get_removed_sites_json_path():
    """Find the removed_sites.json file relative to the project root."""
    candidates = [
        os.path.join(os.path.dirname(__file__), '..', 'removed_sites.json'),
        os.path.join(os.path.dirname(__file__), 'removed_sites.json'),
        'removed_sites.json',
    ]
    for path in candidates:
        normalized = os.path.normpath(path)
        if os.path.isfile(normalized):
            return normalized
    raise FileNotFoundError("Could not find removed_sites.json")


@pytest.fixture(scope="module")
def data_json():
    path = get_data_json_path()
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


@pytest.fixture(scope="module")
def removed_sites_json():
    path = get_removed_sites_json_path()
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestSteamCommunityUserInDataJson:
    """Tests that Steam Community (User) is properly in data.json after the fix."""

    def test_steam_community_user_exists_in_data_json(self, data_json):
        """
        Regression test for Issue #1848:
        'Steam Community (User)' should be present in data.json so that
        Sherlock can find Steam usernames. Before the fix, Steam was only
        in removed_sites.json and caused false negatives.
        """
        assert "Steam Community (User)" in data_json, (
            "Steam Community (User) should be in data.json but was not found. "
            "This causes Steam usernames to not be found (Issue #1848)."
        )

    def test_steam_community_user_has_correct_url(self, data_json):
        """
        Steam Community (User) entry should have the correct URL format.
        """
        assert "Steam Community (User)" in data_json, \
            "Steam Community (User) not in data.json"
        entry = data_json["Steam Community (User)"]
        assert "url" in entry, "Steam Community (User) entry missing 'url' field"
        assert "steamcommunity.com/id/" in entry["url"], (
            f"Expected steamcommunity.com/id/ in URL, got: {entry['url']}"
        )

    def test_steam_community_user_has_correct_error_type(self, data_json):
        """
        Steam Community (User) should use 'message' error type.
        """
        assert "Steam Community (User)" in data_json, \
            "Steam Community (User) not in data.json"
        entry = data_json["Steam Community (User)"]
        assert entry.get("errorType") == "message", (
            f"Expected errorType 'message', got: {entry.get('errorType')}"
        )

    def test_steam_community_user_has_error_message(self, data_json):
        """
        Steam Community (User) should have the error message for not found profiles.
        """
        assert "Steam Community (User)" in data_json, \
            "Steam Community (User) not in data.json"
        entry = data_json["Steam Community (User)"]
        assert "errorMsg" in entry, "Steam Community (User) missing 'errorMsg' field"
        assert "The specified profile could not be found" in entry["errorMsg"], (
            f"Expected 'The specified profile could not be found' in errorMsg, "
            f"got: {entry.get('errorMsg')}"
        )

    def test_steam_community_user_has_username_claimed(self, data_json):
        """
        Steam Community (User) should have a username_claimed field.
        """
        assert "Steam Community (User)" in data_json, \
            "Steam Community (User) not in data.json"
        entry = data_json["Steam Community (User)"]
        assert "username_claimed" in entry, \
            "Steam Community (User) missing 'username_claimed' field"


class TestSteamNotInRemovedSites:
    """Tests that Steam is NOT incorrectly listed in removed_sites.json."""

    def test_steam_not_in_removed_sites(self, removed_sites_json):
        """
        Regression test for Issue #1848:
        'Steam' should NOT be in removed_sites.json after the fix.
        The buggy version had 'Steam' in removed_sites.json which caused
        Steam usernames to appear as not found.
        """
        assert "Steam" not in removed_sites_json, (
            "'Steam' should not be in removed_sites.json after the fix. "
            "Having it there causes Steam username lookups to fail (Issue #1848)."
        )


class TestBugCrowdInDataJson:
    """Tests that BugCrowd is properly in data.json after the fix."""

    def test_bugcrowd_exists_in_data_json(self, data_json):
        """
        BugCrowd should be present in data.json as part of PR #2104.
        """
        assert "BugCrowd" in data_json, (
            "BugCrowd should be in data.json but was not found. "
            "It was added as part of PR #2104 (Add BugCrowd, SteamID)."
        )

    def test_bugcrowd_has_correct_url(self, data_json):
        """
        BugCrowd entry should have the correct URL format pointing to bugcrowd.com.
        """
        assert "BugCrowd" in data_json, "BugCrowd not in data.json"
        entry = data_json["BugCrowd"]
        assert "url" in entry, "BugCrowd entry missing 'url' field"
        assert "bugcrowd.com" in entry["url"], (
            f"Expected bugcrowd.com in URL, got: {entry['url']}"
        )

    def test_bugcrowd_has_correct_error_type(self, data_json):
        """
        BugCrowd should use 'status_code' error type.
        """
        assert "BugCrowd" in data_json, "BugCrowd not in data.json"
        entry = data_json["BugCrowd"]
        assert entry.get("errorType") == "status_code", (
            f"Expected errorType 'status_code', got: {entry.get('errorType')}"
        )

    def test_bugcrowd_has_username_claimed(self, data_json):
        """
        BugCrowd should have a username_claimed field.
        """
        assert "BugCrowd" in data_json, "BugCrowd not in data.json"
        entry = data_json["BugCrowd"]
        assert "username_claimed" in entry, \
            "BugCrowd missing 'username_claimed' field"
        assert entry["username_claimed"] == "ppfeister", (
            f"Expected username_claimed 'ppfeister', got: {entry.get('username_claimed')}"
        )


class TestSteamGroupRenamedInDataJson:
    """Tests that SteamGroup was properly renamed to Steam Community (Group)."""

    def test_steam_community_group_exists(self, data_json):
        """
        'Steam Community (Group)' should exist in data.json after the rename.
        """
        assert "Steam Community (Group)" in data_json, (
            "'Steam Community (Group)' should be in data.json. "
            "It was renamed from 'SteamGroup' in PR #2104."
        )

    def test_old_steam_group_name_not_present(self, data_json):
        """
        The old 'SteamGroup' key should not exist after the rename.
        """
        assert "SteamGroup" not in data_json, (
            "'SteamGroup' should not be in data.json after being renamed "
            "to 'Steam Community (Group)' in PR #2104."
        )
