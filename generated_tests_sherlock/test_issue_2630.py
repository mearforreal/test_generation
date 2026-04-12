# Suggested file path: tests/test_vjudge_site.py

import json
import os
import pytest


def load_data_json():
    """Load the data.json file from the sherlock project resources."""
    # Try multiple possible paths
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock_project', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock_project', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock', 'resources', 'data.json'),
        'sherlock_project/resources/data.json',
        'sherlock/resources/data.json',
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError("Could not find data.json in any expected location")


class TestVjudgeSiteSupport:
    """Tests for Vjudge site support (Issue #2630, PR #2631)."""

    def test_vjudge_exists_in_data_json(self):
        """Test that Vjudge entry exists in data.json (fails on buggy code, passes on fixed code)."""
        data = load_data_json()
        assert "Vjudge" in data, (
            "Vjudge site is not present in data.json. "
            "This is the bug from issue #2630 - Vjudge support was not added."
        )

    def test_vjudge_has_correct_url(self):
        """Test that Vjudge entry has the correct profile URL."""
        data = load_data_json()
        assert "Vjudge" in data, "Vjudge site is not present in data.json"
        
        vjudge = data["Vjudge"]
        assert "url" in vjudge, "Vjudge entry is missing 'url' field"
        assert "vjudge.net" in vjudge["url"].lower(), (
            f"Vjudge URL does not contain 'vjudge.net': {vjudge['url']}"
        )
        assert "{}" in vjudge["url"], (
            f"Vjudge URL does not contain placeholder '{{}}': {vjudge['url']}"
        )

    def test_vjudge_has_correct_url_main(self):
        """Test that Vjudge entry has the correct main URL."""
        data = load_data_json()
        assert "Vjudge" in data, "Vjudge site is not present in data.json"
        
        vjudge = data["Vjudge"]
        assert "urlMain" in vjudge, "Vjudge entry is missing 'urlMain' field"
        assert "vjudge.net" in vjudge["urlMain"].lower(), (
            f"Vjudge urlMain does not contain 'vjudge.net': {vjudge['urlMain']}"
        )

    def test_vjudge_has_error_type(self):
        """Test that Vjudge entry has a valid errorType."""
        data = load_data_json()
        assert "Vjudge" in data, "Vjudge site is not present in data.json"
        
        vjudge = data["Vjudge"]
        assert "errorType" in vjudge, "Vjudge entry is missing 'errorType' field"
        assert vjudge["errorType"] == "status_code", (
            f"Vjudge errorType should be 'status_code', got: {vjudge['errorType']}"
        )

    def test_vjudge_has_username_claimed(self):
        """Test that Vjudge entry has a username_claimed field."""
        data = load_data_json()
        assert "Vjudge" in data, "Vjudge site is not present in data.json"
        
        vjudge = data["Vjudge"]
        assert "username_claimed" in vjudge, "Vjudge entry is missing 'username_claimed' field"
        assert vjudge["username_claimed"], "Vjudge 'username_claimed' should not be empty"

    def test_vjudge_username_claimed_is_tokitsukaze(self):
        """Test that Vjudge username_claimed is 'tokitsukaze' as specified in the fix."""
        data = load_data_json()
        assert "Vjudge" in data, "Vjudge site is not present in data.json"
        
        vjudge = data["Vjudge"]
        assert vjudge.get("username_claimed") == "tokitsukaze", (
            f"Vjudge username_claimed should be 'tokitsukaze', got: {vjudge.get('username_claimed')}"
        )

    def test_vjudge_url_contains_user_path(self):
        """Test that Vjudge URL contains the /user/ path segment."""
        data = load_data_json()
        assert "Vjudge" in data, "Vjudge site is not present in data.json"
        
        vjudge = data["Vjudge"]
        url = vjudge.get("url", "")
        assert "/user/" in url, (
            f"Vjudge URL should contain '/user/' path segment, got: {url}"
        )

    def test_vjudge_url_format(self):
        """Test that Vjudge URL can be formatted with a username."""
        data = load_data_json()
        assert "Vjudge" in data, "Vjudge site is not present in data.json"
        
        vjudge = data["Vjudge"]
        url = vjudge.get("url", "")
        
        # Should be able to format the URL with a username
        formatted_url = url.replace("{}", "tokitsukaze")
        assert "tokitsukaze" in formatted_url, (
            f"Formatted Vjudge URL should contain the username, got: {formatted_url}"
        )
        assert "vjudge.net" in formatted_url.lower(), (
            f"Formatted Vjudge URL should contain 'vjudge.net', got: {formatted_url}"
        )

    def test_data_json_is_valid_json(self):
        """Test that data.json is valid JSON (sanity check)."""
        data = load_data_json()
        assert isinstance(data, dict), "data.json should contain a JSON object"
        assert len(data) > 0, "data.json should not be empty"

    def test_vjudge_entry_has_required_fields(self):
        """Test that Vjudge entry has all required fields for the sherlock tool."""
        data = load_data_json()
        assert "Vjudge" in data, "Vjudge site is not present in data.json"
        
        vjudge = data["Vjudge"]
        required_fields = ["errorType", "url", "urlMain", "username_claimed"]
        
        for field in required_fields:
            assert field in vjudge, (
                f"Vjudge entry is missing required field '{field}'. "
                f"Present fields: {list(vjudge.keys())}"
            )
