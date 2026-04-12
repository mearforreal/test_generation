# Suggested file path: tests/test_strava_support.py

import json
import os
import pytest


def load_data_json():
    """Load the data.json file from the sherlock resources directory."""
    # Try multiple possible paths
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock', 'resources', 'data.json'),
        'sherlock/resources/data.json',
        'data.json',
    ]
    
    for path in possible_paths:
        normalized = os.path.normpath(path)
        if os.path.exists(normalized):
            with open(normalized, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(
        f"Could not find data.json in any of the expected locations: {possible_paths}"
    )


class TestStravaSupport:
    """Tests to verify Strava support is properly added to data.json (Issue #413)."""

    def test_strava_exists_in_data_json(self):
        """Test that Strava entry exists in data.json - fails on buggy code, passes on fixed."""
        data = load_data_json()
        assert "Strava" in data, (
            "Strava is not present in data.json. "
            "This is the bug reported in issue #413 - Strava support was not added."
        )

    def test_strava_has_correct_url(self):
        """Test that Strava has the correct URL format."""
        data = load_data_json()
        assert "Strava" in data, "Strava entry missing from data.json"
        
        strava = data["Strava"]
        assert "url" in strava, "Strava entry missing 'url' field"
        assert strava["url"] == "https://www.strava.com/athletes/{}", (
            f"Strava URL is incorrect: {strava.get('url')}"
        )

    def test_strava_has_correct_url_main(self):
        """Test that Strava has the correct main URL."""
        data = load_data_json()
        assert "Strava" in data, "Strava entry missing from data.json"
        
        strava = data["Strava"]
        assert "urlMain" in strava, "Strava entry missing 'urlMain' field"
        assert strava["urlMain"] == "https://www.strava.com/", (
            f"Strava urlMain is incorrect: {strava.get('urlMain')}"
        )

    def test_strava_uses_message_error_type(self):
        """Test that Strava uses 'message' errorType to handle redirect-based detection."""
        data = load_data_json()
        assert "Strava" in data, "Strava entry missing from data.json"
        
        strava = data["Strava"]
        assert "errorType" in strava, "Strava entry missing 'errorType' field"
        assert strava["errorType"] == "message", (
            f"Strava errorType should be 'message' to handle redirect behavior, "
            f"but got: {strava.get('errorType')}. "
            "Per issue #413, status_code detection won't work because redirects "
            "always result in 200 status codes."
        )

    def test_strava_has_error_message(self):
        """Test that Strava has an error message for detecting non-existent users."""
        data = load_data_json()
        assert "Strava" in data, "Strava entry missing from data.json"
        
        strava = data["Strava"]
        assert "errorMsg" in strava, (
            "Strava entry missing 'errorMsg' field. "
            "Since errorType is 'message', an errorMsg is required."
        )
        assert strava["errorMsg"] == "Strava | Run and Cycling Tracking on the Social Network for Athletes", (
            f"Strava errorMsg is incorrect: {strava.get('errorMsg')}"
        )

    def test_strava_has_username_claimed(self):
        """Test that Strava has a claimed username for testing."""
        data = load_data_json()
        assert "Strava" in data, "Strava entry missing from data.json"
        
        strava = data["Strava"]
        assert "username_claimed" in strava, "Strava entry missing 'username_claimed' field"
        assert strava["username_claimed"] == "blue", (
            f"Strava username_claimed should be 'blue', got: {strava.get('username_claimed')}"
        )

    def test_strava_has_username_unclaimed(self):
        """Test that Strava has an unclaimed username for testing."""
        data = load_data_json()
        assert "Strava" in data, "Strava entry missing from data.json"
        
        strava = data["Strava"]
        assert "username_unclaimed" in strava, "Strava entry missing 'username_unclaimed' field"
        assert strava["username_unclaimed"] == "noonewouldeverusethis7", (
            f"Strava username_unclaimed should be 'noonewouldeverusethis7', "
            f"got: {strava.get('username_unclaimed')}"
        )

    def test_strava_entry_has_all_required_fields(self):
        """Test that Strava entry has all required fields for proper functionality."""
        data = load_data_json()
        assert "Strava" in data, "Strava entry missing from data.json"
        
        strava = data["Strava"]
        required_fields = ["errorMsg", "errorType", "url", "urlMain", 
                          "username_claimed", "username_unclaimed"]
        
        missing_fields = [field for field in required_fields if field not in strava]
        assert not missing_fields, (
            f"Strava entry is missing required fields: {missing_fields}"
        )

    def test_sites_count_includes_strava(self):
        """Test that the total site count reflects Strava being added."""
        data = load_data_json()
        # The fixed version should have at least 304 sites (303 + Strava)
        site_count = len(data)
        assert site_count >= 304, (
            f"Expected at least 304 sites after adding Strava, but found {site_count}. "
            "Strava may not have been added to data.json."
        )
