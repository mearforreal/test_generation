# Suggested file path: tests/test_plurk_support.py

import json
import os
import pytest


def load_data_json():
    """Load the data.json file from the sherlock project resources."""
    # Try multiple possible paths
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock_project', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock_project', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data', 'data.json'),
        'sherlock_project/resources/data.json',
        'data/data.json',
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(f"Could not find data.json in any of: {possible_paths}")


class TestPlurk Support:
    """Tests to verify Plurk support is added to data.json (Issue #2512)."""

    def test_plurk_exists_in_data_json(self):
        """Test that Plurk entry exists in data.json - fails on buggy code, passes on fixed code."""
        data = load_data_json()
        assert "Plurk" in data, (
            "Plurk is not present in data.json. "
            "Support for Plurk was requested in issue #2512 and should have been added."
        )

    def test_plurk_has_correct_url(self):
        """Test that Plurk entry has the correct URL format."""
        data = load_data_json()
        assert "Plurk" in data, "Plurk entry is missing from data.json"
        
        plurk = data["Plurk"]
        assert "url" in plurk, "Plurk entry is missing 'url' field"
        assert plurk["url"] == "https://www.plurk.com/{}", (
            f"Plurk URL is incorrect. Expected 'https://www.plurk.com/{{}}', got '{plurk['url']}'"
        )

    def test_plurk_has_correct_url_main(self):
        """Test that Plurk entry has the correct main URL."""
        data = load_data_json()
        assert "Plurk" in data, "Plurk entry is missing from data.json"
        
        plurk = data["Plurk"]
        assert "urlMain" in plurk, "Plurk entry is missing 'urlMain' field"
        assert plurk["urlMain"] == "https://www.plurk.com/", (
            f"Plurk urlMain is incorrect. Expected 'https://www.plurk.com/', got '{plurk['urlMain']}'"
        )

    def test_plurk_has_correct_error_type(self):
        """Test that Plurk entry uses 'message' error type."""
        data = load_data_json()
        assert "Plurk" in data, "Plurk entry is missing from data.json"
        
        plurk = data["Plurk"]
        assert "errorType" in plurk, "Plurk entry is missing 'errorType' field"
        assert plurk["errorType"] == "message", (
            f"Plurk errorType is incorrect. Expected 'message', got '{plurk['errorType']}'"
        )

    def test_plurk_has_correct_error_message(self):
        """Test that Plurk entry has the correct error message for not-found users."""
        data = load_data_json()
        assert "Plurk" in data, "Plurk entry is missing from data.json"
        
        plurk = data["Plurk"]
        assert "errorMsg" in plurk, "Plurk entry is missing 'errorMsg' field"
        assert plurk["errorMsg"] == "User Not Found!", (
            f"Plurk errorMsg is incorrect. Expected 'User Not Found!', got '{plurk['errorMsg']}'"
        )

    def test_plurk_has_claimed_username(self):
        """Test that Plurk entry has a username_claimed field."""
        data = load_data_json()
        assert "Plurk" in data, "Plurk entry is missing from data.json"
        
        plurk = data["Plurk"]
        assert "username_claimed" in plurk, "Plurk entry is missing 'username_claimed' field"
        assert plurk["username_claimed"] == "plurkoffice", (
            f"Plurk username_claimed is incorrect. Expected 'plurkoffice', got '{plurk['username_claimed']}'"
        )

    def test_plurk_entry_has_all_required_fields(self):
        """Test that Plurk entry contains all required fields for a complete site definition."""
        data = load_data_json()
        assert "Plurk" in data, "Plurk entry is missing from data.json"
        
        plurk = data["Plurk"]
        required_fields = ["url", "urlMain", "errorType", "username_claimed"]
        
        for field in required_fields:
            assert field in plurk, f"Plurk entry is missing required field: '{field}'"
