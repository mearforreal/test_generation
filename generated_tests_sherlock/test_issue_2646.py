# Suggested file path: tests/test_imood_site_support.py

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
    
    raise FileNotFoundError("Could not find data.json in any expected location")


class TestImoodSiteSupport:
    """Regression tests for GitHub Issue #2646 - imood.com support"""

    def test_imood_site_exists_in_data_json(self):
        """
        Test that imood is present in data.json.
        Fails on buggy code (missing imood entry) and passes on fixed code.
        """
        data = load_data_json()
        assert "imood" in data, (
            "imood site entry is missing from data.json. "
            "See GitHub Issue #2646 - imood.com support should be added."
        )

    def test_imood_has_correct_error_type(self):
        """
        Test that imood uses status_code error type detection.
        imood returns 404 for nonexistent users and 200 for existing users.
        """
        data = load_data_json()
        assert "imood" in data, "imood entry missing from data.json"
        
        imood_entry = data["imood"]
        assert "errorType" in imood_entry, "imood entry missing errorType field"
        assert imood_entry["errorType"] == "status_code", (
            f"imood errorType should be 'status_code' but got '{imood_entry.get('errorType')}'. "
            "imood returns 404 for nonexistent users and 200 for existing users."
        )

    def test_imood_has_correct_url(self):
        """
        Test that imood has the correct profile URL pattern.
        """
        data = load_data_json()
        assert "imood" in data, "imood entry missing from data.json"
        
        imood_entry = data["imood"]
        assert "url" in imood_entry, "imood entry missing url field"
        assert imood_entry["url"] == "https://www.imood.com/users/{}", (
            f"imood url should be 'https://www.imood.com/users/{{}}' but got '{imood_entry.get('url')}'"
        )

    def test_imood_has_correct_main_url(self):
        """
        Test that imood has the correct main URL.
        """
        data = load_data_json()
        assert "imood" in data, "imood entry missing from data.json"
        
        imood_entry = data["imood"]
        assert "urlMain" in imood_entry, "imood entry missing urlMain field"
        assert imood_entry["urlMain"] == "https://www.imood.com/", (
            f"imood urlMain should be 'https://www.imood.com/' but got '{imood_entry.get('urlMain')}'"
        )

    def test_imood_has_username_claimed(self):
        """
        Test that imood has a username_claimed field for testing.
        """
        data = load_data_json()
        assert "imood" in data, "imood entry missing from data.json"
        
        imood_entry = data["imood"]
        assert "username_claimed" in imood_entry, "imood entry missing username_claimed field"
        assert imood_entry["username_claimed"], "imood username_claimed should not be empty"

    def test_imood_entry_has_required_fields(self):
        """
        Test that imood entry has all required fields for sherlock to function.
        """
        data = load_data_json()
        assert "imood" in data, "imood entry missing from data.json"
        
        imood_entry = data["imood"]
        required_fields = ["errorType", "url", "urlMain", "username_claimed"]
        
        for field in required_fields:
            assert field in imood_entry, (
                f"imood entry missing required field '{field}'. "
                f"Current fields: {list(imood_entry.keys())}"
            )

    def test_imood_url_contains_placeholder(self):
        """
        Test that imood URL contains the {} placeholder for username substitution.
        """
        data = load_data_json()
        assert "imood" in data, "imood entry missing from data.json"
        
        imood_entry = data["imood"]
        assert "url" in imood_entry, "imood entry missing url field"
        assert "{}" in imood_entry["url"], (
            f"imood url '{imood_entry.get('url')}' should contain '{{}}' placeholder for username"
        )
