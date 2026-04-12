# Suggested file path: tests/test_8tracks_config.py

"""
Regression test for GitHub Issue #2363:
False positive for 8tracks.com

The bug was that 8tracks.com was configured with errorType "message" and
errorMsg '"available":true', but the site returns a 403 status code with
a Cloudflare challenge page (not the expected JSON response with "available":true).
This caused false positives because the error message was never found in the
Cloudflare HTML response, making Sherlock think the username was claimed.

The fix changes errorType from "message" to "status_code", which correctly
handles the 403 response as a "not found/unavailable" indicator.
"""

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file in the project."""
    # Try common locations
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock_project', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock_project', 'resources', 'data.json'),
    ]
    
    for path in possible_paths:
        normalized = os.path.normpath(path)
        if os.path.exists(normalized):
            return normalized
    
    # Try to find it by walking up directories
    current = os.path.dirname(os.path.abspath(__file__))
    for _ in range(5):
        candidate = os.path.join(current, 'sherlock_project', 'resources', 'data.json')
        if os.path.exists(candidate):
            return candidate
        candidate = os.path.join(current, 'data', 'data.json')
        if os.path.exists(candidate):
            return candidate
        current = os.path.dirname(current)
    
    return None


@pytest.fixture
def data_json():
    """Load the data.json file."""
    path = get_data_json_path()
    assert path is not None, "Could not find data.json file"
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestEightTracksConfiguration:
    """Tests for the 8tracks.com configuration in data.json"""

    def test_8tracks_exists_in_data_json(self, data_json):
        """Verify that 8tracks entry exists in data.json"""
        assert "8tracks" in data_json, "8tracks entry should exist in data.json"

    def test_8tracks_error_type_is_status_code(self, data_json):
        """
        Regression test for Issue #2363: 8tracks errorType must be 'status_code'
        
        The buggy code had errorType='message' which caused false positives because:
        - The site returns a 403 status code with a Cloudflare challenge page
        - The expected errorMsg '"available":true' was never found in the CF HTML
        - This made Sherlock incorrectly report the username as claimed/found
        
        The fix changes errorType to 'status_code' so the 403 response
        is correctly treated as "username not found".
        """
        eight_tracks = data_json["8tracks"]
        assert eight_tracks.get("errorType") == "status_code", (
            "8tracks errorType should be 'status_code' (not 'message') to correctly "
            "handle the 403 Cloudflare response. Using 'message' caused false positives "
            "because the errorMsg '\"available\":true' was never found in the Cloudflare "
            "challenge page HTML. See GitHub Issue #2363."
        )

    def test_8tracks_does_not_have_errorMsg(self, data_json):
        """
        Regression test for Issue #2363: 8tracks should not have errorMsg
        
        The buggy code had errorMsg='"available":true' which is specific to
        the JSON API response, but the site now returns Cloudflare challenge
        pages (403) instead. The errorMsg should be removed when using status_code.
        """
        eight_tracks = data_json["8tracks"]
        assert "errorMsg" not in eight_tracks, (
            "8tracks should not have 'errorMsg' field when using errorType='status_code'. "
            "The 'errorMsg: \"available\":true' was the root cause of false positives in "
            "Issue #2363, as it was never matched in Cloudflare HTML responses."
        )

    def test_8tracks_error_type_is_not_message(self, data_json):
        """
        Explicit check that 8tracks errorType is NOT 'message' (the buggy value)
        """
        eight_tracks = data_json["8tracks"]
        assert eight_tracks.get("errorType") != "message", (
            "8tracks errorType must NOT be 'message'. "
            "This was the buggy configuration that caused false positives (Issue #2363). "
            "It should be 'status_code' instead."
        )

    def test_8tracks_has_required_fields(self, data_json):
        """Verify 8tracks has all required fields after the fix"""
        eight_tracks = data_json["8tracks"]
        
        assert "errorType" in eight_tracks, "8tracks must have 'errorType' field"
        assert "url" in eight_tracks, "8tracks must have 'url' field"
        assert "urlMain" in eight_tracks, "8tracks must have 'urlMain' field"
        assert "username_claimed" in eight_tracks, "8tracks must have 'username_claimed' field"

    def test_8tracks_url_is_correct(self, data_json):
        """Verify 8tracks URL configuration is correct"""
        eight_tracks = data_json["8tracks"]
        assert eight_tracks.get("url") == "https://8tracks.com/{}", (
            "8tracks URL should be 'https://8tracks.com/{}'"
        )

    def test_8tracks_has_headers(self, data_json):
        """Verify 8tracks has headers configuration (should be preserved from original)"""
        eight_tracks = data_json["8tracks"]
        assert "headers" in eight_tracks, (
            "8tracks should have 'headers' configuration with Accept-Language"
        )
        assert "Accept-Language" in eight_tracks.get("headers", {}), (
            "8tracks headers should include 'Accept-Language'"
        )
