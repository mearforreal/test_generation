# Suggested file path: tests/test_wakatime_support.py

import json
import os
import pytest


def load_data_json():
    """Load the data.json file from the sherlock project resources."""
    # Try multiple possible paths
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock_project', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'data.json'),
        'sherlock_project/resources/data.json',
        'data/data.json',
        'data.json',
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(f"Could not find data.json in any of: {possible_paths}")


class TestWakatimeSupport:
    """Regression tests for GitHub Issue #2319 - Wakatime support."""

    def test_wakatime_entry_exists_in_data_json(self):
        """Test that Wakatime entry exists in data.json (fails on buggy code, passes on fixed code)."""
        data = load_data_json()
        assert "Wakatime" in data, (
            "Wakatime entry is missing from data.json. "
            "This is a regression for GitHub Issue #2319."
        )

    def test_wakatime_has_correct_url_pattern(self):
        """Test that Wakatime uses the correct URL pattern with @ prefix."""
        data = load_data_json()
        assert "Wakatime" in data, "Wakatime entry missing from data.json"
        
        wakatime = data["Wakatime"]
        assert "url" in wakatime, "Wakatime entry missing 'url' field"
        assert wakatime["url"] == "https://wakatime.com/@{username}", (
            f"Wakatime URL pattern is incorrect. Expected 'https://wakatime.com/@{{username}}', "
            f"got '{wakatime['url']}'"
        )

    def test_wakatime_has_status_code_error_type(self):
        """Test that Wakatime uses status_code error detection."""
        data = load_data_json()
        assert "Wakatime" in data, "Wakatime entry missing from data.json"
        
        wakatime = data["Wakatime"]
        assert "errorType" in wakatime, "Wakatime entry missing 'errorType' field"
        assert wakatime["errorType"] == "status_code", (
            f"Wakatime errorType should be 'status_code', got '{wakatime['errorType']}'"
        )

    def test_wakatime_has_url_main(self):
        """Test that Wakatime has urlMain field."""
        data = load_data_json()
        assert "Wakatime" in data, "Wakatime entry missing from data.json"
        
        wakatime = data["Wakatime"]
        assert "urlMain" in wakatime, "Wakatime entry missing 'urlMain' field"
        assert wakatime["urlMain"] == "https://wakatime.com/", (
            f"Wakatime urlMain should be 'https://wakatime.com/', got '{wakatime['urlMain']}'"
        )

    def test_wakatime_has_username_claimed(self):
        """Test that Wakatime has username_claimed field."""
        data = load_data_json()
        assert "Wakatime" in data, "Wakatime entry missing from data.json"
        
        wakatime = data["Wakatime"]
        assert "username_claimed" in wakatime, "Wakatime entry missing 'username_claimed' field"
        assert wakatime["username_claimed"], "Wakatime 'username_claimed' should not be empty"

    def test_wakatime_has_valid_regex_check(self):
        """Test that Wakatime has a valid regexCheck field."""
        import re
        
        data = load_data_json()
        assert "Wakatime" in data, "Wakatime entry missing from data.json"
        
        wakatime = data["Wakatime"]
        assert "regexCheck" in wakatime, "Wakatime entry missing 'regexCheck' field"
        
        # Verify the regex is valid and works for expected usernames
        regex = wakatime["regexCheck"]
        
        # Valid usernames should match
        valid_usernames = ["Vikranth3140", "user123", "test-user", "user.name", "user_name"]
        for username in valid_usernames:
            assert re.match(regex, username), (
                f"Wakatime regex '{regex}' should match valid username '{username}'"
            )

    def test_wakatime_regex_allows_at_prefix_or_alphanumeric(self):
        """Test that Wakatime regex allows expected characters including @, letters, numbers, etc."""
        import re
        
        data = load_data_json()
        assert "Wakatime" in data, "Wakatime entry missing from data.json"
        
        wakatime = data["Wakatime"]
        assert "regexCheck" in wakatime, "Wakatime entry missing 'regexCheck' field"
        
        regex = wakatime["regexCheck"]
        # The regex should allow letters, numbers, underscores, hyphens, periods
        # as described in the PR
        assert re.match(regex, "ValidUsername123"), (
            f"Regex '{regex}' should match alphanumeric usernames"
        )

    def test_data_json_is_valid_json_with_wakatime(self):
        """Test that data.json with Wakatime entry is valid and parseable."""
        data = load_data_json()
        
        # Ensure data is a dict and contains Wakatime
        assert isinstance(data, dict), "data.json should parse to a dictionary"
        assert "Wakatime" in data, (
            "Wakatime key not found in data.json - this is the regression from Issue #2319"
        )

    def test_wakatime_entry_has_all_required_fields(self):
        """Test that Wakatime entry has all required fields for sherlock to work."""
        data = load_data_json()
        assert "Wakatime" in data, "Wakatime entry missing from data.json"
        
        wakatime = data["Wakatime"]
        required_fields = ["errorType", "url", "urlMain", "username_claimed"]
        
        for field in required_fields:
            assert field in wakatime, (
                f"Wakatime entry missing required field '{field}'. "
                f"Current fields: {list(wakatime.keys())}"
            )

    def test_wakatime_url_contains_username_placeholder(self):
        """Test that Wakatime URL contains the username placeholder."""
        data = load_data_json()
        assert "Wakatime" in data, "Wakatime entry missing from data.json"
        
        wakatime = data["Wakatime"]
        assert "url" in wakatime, "Wakatime entry missing 'url' field"
        
        url = wakatime["url"]
        assert "{username}" in url or "{}" in url, (
            f"Wakatime URL '{url}' should contain a username placeholder ({{username}} or {{}})"
        )
