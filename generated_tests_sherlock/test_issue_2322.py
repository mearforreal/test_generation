# Suggested file path: tests/test_velog_site_support.py

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file in the project."""
    # Try common locations
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock_project', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock_project', 'resources', 'data.json'),
        os.path.join('sherlock_project', 'resources', 'data.json'),
        os.path.join('sherlock', 'resources', 'data.json'),
    ]
    for path in possible_paths:
        if os.path.exists(path):
            return os.path.abspath(path)
    raise FileNotFoundError("Could not find data.json in expected locations")


@pytest.fixture
def data_json():
    """Load the data.json file."""
    path = get_data_json_path()
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestVelogSupport:
    """Tests to verify Velog site support is present in data.json."""

    def test_velog_entry_exists(self, data_json):
        """Test that Velog entry exists in data.json (fails on buggy code, passes on fixed code)."""
        assert "Velog" in data_json, (
            "Velog site entry is missing from data.json. "
            "This is the bug reported in issue #2322."
        )

    def test_velog_has_correct_url(self, data_json):
        """Test that Velog entry has the correct URL pattern."""
        assert "Velog" in data_json, "Velog entry missing from data.json"
        velog = data_json["Velog"]
        assert "url" in velog, "Velog entry missing 'url' field"
        assert velog["url"] == "https://velog.io/@{}/posts", (
            f"Velog URL pattern is incorrect. Expected 'https://velog.io/@{{}}/posts', "
            f"got '{velog.get('url')}'"
        )

    def test_velog_has_correct_error_type(self, data_json):
        """Test that Velog entry uses status_code error detection."""
        assert "Velog" in data_json, "Velog entry missing from data.json"
        velog = data_json["Velog"]
        assert "errorType" in velog, "Velog entry missing 'errorType' field"
        assert velog["errorType"] == "status_code", (
            f"Velog errorType should be 'status_code', got '{velog.get('errorType')}'"
        )

    def test_velog_has_correct_url_main(self, data_json):
        """Test that Velog entry has the correct main URL."""
        assert "Velog" in data_json, "Velog entry missing from data.json"
        velog = data_json["Velog"]
        assert "urlMain" in velog, "Velog entry missing 'urlMain' field"
        assert velog["urlMain"] == "https://velog.io/", (
            f"Velog urlMain is incorrect. Expected 'https://velog.io/', "
            f"got '{velog.get('urlMain')}'"
        )

    def test_velog_has_username_claimed(self, data_json):
        """Test that Velog entry has a claimed username for testing."""
        assert "Velog" in data_json, "Velog entry missing from data.json"
        velog = data_json["Velog"]
        assert "username_claimed" in velog, "Velog entry missing 'username_claimed' field"
        assert velog["username_claimed"], "Velog 'username_claimed' should not be empty"

    def test_velog_username_claimed_is_qlgks1(self, data_json):
        """Test that Velog entry uses 'qlgks1' as the claimed username (from PR #2323)."""
        assert "Velog" in data_json, "Velog entry missing from data.json"
        velog = data_json["Velog"]
        assert velog.get("username_claimed") == "qlgks1", (
            f"Velog username_claimed should be 'qlgks1', "
            f"got '{velog.get('username_claimed')}'"
        )

    def test_velog_url_contains_username_placeholder(self, data_json):
        """Test that Velog URL contains the username placeholder '{}'."""
        assert "Velog" in data_json, "Velog entry missing from data.json"
        velog = data_json["Velog"]
        url = velog.get("url", "")
        assert "{}" in url, (
            f"Velog URL must contain '{{}}' placeholder for username, got '{url}'"
        )

    def test_velog_url_uses_at_symbol(self, data_json):
        """Test that Velog URL uses the @ symbol before username as per the site's format."""
        assert "Velog" in data_json, "Velog entry missing from data.json"
        velog = data_json["Velog"]
        url = velog.get("url", "")
        assert "@{}" in url, (
            f"Velog URL must use '@{{}}' format for username (e.g., velog.io/@username/posts), "
            f"got '{url}'"
        )

    def test_velog_complete_entry_structure(self, data_json):
        """Test that Velog entry has all required fields with correct values."""
        assert "Velog" in data_json, "Velog entry missing from data.json"
        velog = data_json["Velog"]

        required_fields = {
            "errorType": "status_code",
            "url": "https://velog.io/@{}/posts",
            "urlMain": "https://velog.io/",
            "username_claimed": "qlgks1",
        }

        for field, expected_value in required_fields.items():
            assert field in velog, f"Velog entry missing required field '{field}'"
            assert velog[field] == expected_value, (
                f"Velog field '{field}' has wrong value. "
                f"Expected '{expected_value}', got '{velog[field]}'"
            )
