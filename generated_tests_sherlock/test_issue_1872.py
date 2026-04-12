# Suggested file path: tests/test_codeberg_entry.py

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file relative to this test file."""
    # Try common locations
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(base_dir, "sherlock", "resources", "data.json"),
        os.path.join(base_dir, "data", "data.json"),
        os.path.join(base_dir, "sherlock", "data.json"),
        os.path.join(base_dir, "resources", "data.json"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    raise FileNotFoundError(
        f"Could not find data.json. Searched in: {candidates}"
    )


@pytest.fixture
def data():
    path = get_data_json_path()
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


class TestCodebergEntry:
    """Regression tests for GitHub Issue #1872 - Add Codeberg support."""

    def test_codeberg_entry_exists(self, data):
        """Test that Codeberg entry exists in data.json (fails on buggy code, passes on fixed)."""
        assert "Codeberg" in data, (
            "Codeberg entry is missing from data.json. "
            "This was added in PR #1919 to fix issue #1872."
        )

    def test_codeberg_has_correct_url(self, data):
        """Test that Codeberg has the correct profile URL."""
        assert "Codeberg" in data, "Codeberg entry is missing from data.json."
        codeberg = data["Codeberg"]
        assert codeberg.get("url") == "https://codeberg.org/{}", (
            f"Codeberg URL is incorrect. Expected 'https://codeberg.org/{{}}', "
            f"got '{codeberg.get('url')}'"
        )

    def test_codeberg_has_correct_url_main(self, data):
        """Test that Codeberg has the correct main URL."""
        assert "Codeberg" in data, "Codeberg entry is missing from data.json."
        codeberg = data["Codeberg"]
        assert codeberg.get("urlMain") == "https://codeberg.org/", (
            f"Codeberg urlMain is incorrect. Expected 'https://codeberg.org/', "
            f"got '{codeberg.get('urlMain')}'"
        )

    def test_codeberg_has_correct_error_type(self, data):
        """Test that Codeberg uses status_code error type."""
        assert "Codeberg" in data, "Codeberg entry is missing from data.json."
        codeberg = data["Codeberg"]
        assert codeberg.get("errorType") == "status_code", (
            f"Codeberg errorType is incorrect. Expected 'status_code', "
            f"got '{codeberg.get('errorType')}'"
        )

    def test_codeberg_has_username_claimed(self, data):
        """Test that Codeberg has a username_claimed field."""
        assert "Codeberg" in data, "Codeberg entry is missing from data.json."
        codeberg = data["Codeberg"]
        assert "username_claimed" in codeberg, (
            "Codeberg entry is missing 'username_claimed' field."
        )
        assert codeberg["username_claimed"], (
            "Codeberg 'username_claimed' field should not be empty."
        )

    def test_codeberg_has_required_fields(self, data):
        """Test that Codeberg entry has all required fields."""
        assert "Codeberg" in data, "Codeberg entry is missing from data.json."
        codeberg = data["Codeberg"]
        required_fields = ["errorType", "url", "urlMain", "username_claimed"]
        for field in required_fields:
            assert field in codeberg, (
                f"Codeberg entry is missing required field: '{field}'"
            )
