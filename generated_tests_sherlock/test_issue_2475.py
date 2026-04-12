# Suggested file path: tests/test_playstrategy_support.py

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
        os.path.join('sherlock_project', 'resources', 'data.json'),
        os.path.join('sherlock', 'resources', 'data.json'),
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(
        f"Could not find data.json in any of the expected locations: {possible_paths}"
    )


class TestPlaystrategySupport:
    """Regression tests for GitHub Issue #2475: Support for Playstrategy."""

    def test_playstrategy_exists_in_data_json(self):
        """Test that Playstrategy entry exists in data.json (fails on buggy code, passes on fixed code)."""
        data = load_data_json()
        assert "Playstrategy" in data, (
            "Playstrategy is not found in data.json. "
            "This is the bug reported in Issue #2475 - support for playstrategy.org was not added."
        )

    def test_playstrategy_has_correct_url(self):
        """Test that Playstrategy has the correct profile URL format."""
        data = load_data_json()
        assert "Playstrategy" in data, "Playstrategy entry missing from data.json"
        
        playstrategy = data["Playstrategy"]
        assert "url" in playstrategy, "Playstrategy entry missing 'url' field"
        assert playstrategy["url"] == "https://playstrategy.org/@/{}", (
            f"Expected url 'https://playstrategy.org/@/{{}}', got '{playstrategy.get('url')}'"
        )

    def test_playstrategy_has_correct_url_main(self):
        """Test that Playstrategy has the correct main URL."""
        data = load_data_json()
        assert "Playstrategy" in data, "Playstrategy entry missing from data.json"
        
        playstrategy = data["Playstrategy"]
        assert "urlMain" in playstrategy, "Playstrategy entry missing 'urlMain' field"
        assert playstrategy["urlMain"] == "https://playstrategy.org", (
            f"Expected urlMain 'https://playstrategy.org', got '{playstrategy.get('urlMain')}'"
        )

    def test_playstrategy_has_correct_error_type(self):
        """Test that Playstrategy uses status_code error detection."""
        data = load_data_json()
        assert "Playstrategy" in data, "Playstrategy entry missing from data.json"
        
        playstrategy = data["Playstrategy"]
        assert "errorType" in playstrategy, "Playstrategy entry missing 'errorType' field"
        assert playstrategy["errorType"] == "status_code", (
            f"Expected errorType 'status_code', got '{playstrategy.get('errorType')}'"
        )

    def test_playstrategy_has_claimed_username(self):
        """Test that Playstrategy has a claimed username for testing."""
        data = load_data_json()
        assert "Playstrategy" in data, "Playstrategy entry missing from data.json"
        
        playstrategy = data["Playstrategy"]
        assert "username_claimed" in playstrategy, "Playstrategy entry missing 'username_claimed' field"
        assert playstrategy["username_claimed"] == "oruro", (
            f"Expected username_claimed 'oruro', got '{playstrategy.get('username_claimed')}'"
        )

    def test_playstrategy_entry_has_all_required_fields(self):
        """Test that Playstrategy entry contains all required fields."""
        data = load_data_json()
        assert "Playstrategy" in data, "Playstrategy entry missing from data.json"
        
        playstrategy = data["Playstrategy"]
        required_fields = ["errorType", "url", "urlMain", "username_claimed"]
        
        for field in required_fields:
            assert field in playstrategy, (
                f"Playstrategy entry is missing required field: '{field}'"
            )

    def test_playstrategy_url_contains_placeholder(self):
        """Test that Playstrategy URL contains the username placeholder."""
        data = load_data_json()
        assert "Playstrategy" in data, "Playstrategy entry missing from data.json"
        
        playstrategy = data["Playstrategy"]
        assert "url" in playstrategy, "Playstrategy entry missing 'url' field"
        assert "{}" in playstrategy["url"], (
            f"Playstrategy URL '{playstrategy.get('url')}' does not contain '{{}}' placeholder"
        )
