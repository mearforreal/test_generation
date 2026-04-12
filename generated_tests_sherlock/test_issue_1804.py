# Suggested file path: tests/test_cssbattle_support.py

"""
Regression test for GitHub Issue #1804 / PR #1934
Tests that CSSBattle.dev is properly supported in the data.json configuration.
"""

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
        os.path.join('sherlock', 'resources', 'data.json'),
        os.path.join('data.json'),
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(
        f"Could not find data.json. Tried paths: {possible_paths}"
    )


class TestCSSBattleSupport:
    """Tests for CSSBattle.dev support (Issue #1804)"""

    def setup_method(self):
        """Load data.json before each test."""
        self.data = load_data_json()

    def test_cssbattle_entry_exists(self):
        """Test that CSSBattle entry exists in data.json (fails on buggy code, passes on fixed)."""
        assert "CSSBattle" in self.data, (
            "CSSBattle entry is missing from data.json. "
            "This entry should have been added in PR #1934 to fix Issue #1804."
        )

    def test_cssbattle_has_correct_url(self):
        """Test that CSSBattle has the correct profile URL template."""
        assert "CSSBattle" in self.data, "CSSBattle entry is missing from data.json."
        entry = self.data["CSSBattle"]
        assert "url" in entry, "CSSBattle entry is missing 'url' field."
        assert entry["url"] == "https://cssbattle.dev/{}", (
            f"CSSBattle URL is incorrect. Expected 'https://cssbattle.dev/{{}}', got '{entry['url']}'"
        )

    def test_cssbattle_has_correct_url_main(self):
        """Test that CSSBattle has the correct main URL."""
        assert "CSSBattle" in self.data, "CSSBattle entry is missing from data.json."
        entry = self.data["CSSBattle"]
        assert "urlMain" in entry, "CSSBattle entry is missing 'urlMain' field."
        assert entry["urlMain"] == "https://cssbattle.dev", (
            f"CSSBattle urlMain is incorrect. Expected 'https://cssbattle.dev', got '{entry['urlMain']}'"
        )

    def test_cssbattle_has_error_type(self):
        """Test that CSSBattle has an errorType field."""
        assert "CSSBattle" in self.data, "CSSBattle entry is missing from data.json."
        entry = self.data["CSSBattle"]
        assert "errorType" in entry, "CSSBattle entry is missing 'errorType' field."

    def test_cssbattle_has_correct_error_type(self):
        """Test that CSSBattle has the correct errorType value."""
        assert "CSSBattle" in self.data, "CSSBattle entry is missing from data.json."
        entry = self.data["CSSBattle"]
        assert entry.get("errorType") == "status_code", (
            f"CSSBattle errorType is incorrect. Expected 'status_code', got '{entry.get('errorType')}'"
        )

    def test_cssbattle_has_error_msg(self):
        """Test that CSSBattle has an errorMsg field."""
        assert "CSSBattle" in self.data, "CSSBattle entry is missing from data.json."
        entry = self.data["CSSBattle"]
        assert "errorMsg" in entry, "CSSBattle entry is missing 'errorMsg' field."
        assert entry["errorMsg"] == "This page could not be found.", (
            f"CSSBattle errorMsg is incorrect. Expected 'This page could not be found.', got '{entry.get('errorMsg')}'"
        )

    def test_cssbattle_has_username_claimed(self):
        """Test that CSSBattle has a username_claimed field."""
        assert "CSSBattle" in self.data, "CSSBattle entry is missing from data.json."
        entry = self.data["CSSBattle"]
        assert "username_claimed" in entry, "CSSBattle entry is missing 'username_claimed' field."
        assert entry["username_claimed"] == "blue", (
            f"CSSBattle username_claimed is incorrect. Expected 'blue', got '{entry.get('username_claimed')}'"
        )

    def test_cssbattle_url_contains_placeholder(self):
        """Test that the CSSBattle URL contains the {} placeholder for username."""
        assert "CSSBattle" in self.data, "CSSBattle entry is missing from data.json."
        entry = self.data["CSSBattle"]
        url = entry.get("url", "")
        assert "{}" in url, (
            f"CSSBattle URL does not contain '{{}}' placeholder: '{url}'"
        )

    def test_cssbattle_url_format_with_username(self):
        """Test that the CSSBattle URL formats correctly with a username."""
        assert "CSSBattle" in self.data, "CSSBattle entry is missing from data.json."
        entry = self.data["CSSBattle"]
        url_template = entry.get("url", "")
        formatted_url = url_template.format("testuser")
        assert formatted_url == "https://cssbattle.dev/testuser", (
            f"CSSBattle URL format is incorrect. Expected 'https://cssbattle.dev/testuser', got '{formatted_url}'"
        )

    def test_data_json_is_valid_json(self):
        """Test that data.json can be parsed as valid JSON."""
        # If we got here, data.json is valid JSON (loaded in setup_method)
        assert self.data is not None, "data.json could not be loaded."
        assert isinstance(self.data, dict), "data.json should be a dictionary."

    def test_cssbattle_entry_is_complete(self):
        """Test that CSSBattle entry has all required fields."""
        assert "CSSBattle" in self.data, "CSSBattle entry is missing from data.json."
        entry = self.data["CSSBattle"]
        required_fields = ["url", "urlMain", "errorType", "username_claimed"]
        for field in required_fields:
            assert field in entry, (
                f"CSSBattle entry is missing required field: '{field}'"
            )
