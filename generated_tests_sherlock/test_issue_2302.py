# Suggested file path: tests/test_bluesky_support.py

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
        os.path.join(os.path.dirname(__file__), 'resources', 'data.json'),
        'sherlock_project/resources/data.json',
        'sherlock/resources/data.json',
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


class TestBlueskySupport:
    """Tests to verify Bluesky support has been added to data.json (Issue #2302)."""

    def test_bluesky_entry_exists(self, data_json):
        """Test that Bluesky is present in data.json (fails on buggy code missing Bluesky entry)."""
        assert "Bluesky" in data_json, (
            "Bluesky entry is missing from data.json. "
            "This entry should have been added as part of PR #2394 to fix issue #2302."
        )

    def test_bluesky_has_correct_error_type(self, data_json):
        """Test that Bluesky uses status_code errorType."""
        assert "Bluesky" in data_json, "Bluesky entry is missing from data.json"
        bluesky = data_json["Bluesky"]
        assert "errorType" in bluesky, "Bluesky entry is missing 'errorType' field"
        assert bluesky["errorType"] == "status_code", (
            f"Bluesky errorType should be 'status_code', got '{bluesky.get('errorType')}'"
        )

    def test_bluesky_has_correct_url(self, data_json):
        """Test that Bluesky has the correct profile URL."""
        assert "Bluesky" in data_json, "Bluesky entry is missing from data.json"
        bluesky = data_json["Bluesky"]
        assert "url" in bluesky, "Bluesky entry is missing 'url' field"
        assert bluesky["url"] == "https://bsky.app/profile/{}.bsky.social", (
            f"Bluesky URL is incorrect: {bluesky.get('url')}"
        )

    def test_bluesky_has_correct_url_probe(self, data_json):
        """Test that Bluesky has the correct API probe URL."""
        assert "Bluesky" in data_json, "Bluesky entry is missing from data.json"
        bluesky = data_json["Bluesky"]
        assert "urlProbe" in bluesky, "Bluesky entry is missing 'urlProbe' field"
        assert bluesky["urlProbe"] == "https://public.api.bsky.app/xrpc/app.bsky.actor.getProfile?actor={}.bsky.social", (
            f"Bluesky urlProbe is incorrect: {bluesky.get('urlProbe')}"
        )

    def test_bluesky_has_correct_url_main(self, data_json):
        """Test that Bluesky has the correct main URL."""
        assert "Bluesky" in data_json, "Bluesky entry is missing from data.json"
        bluesky = data_json["Bluesky"]
        assert "urlMain" in bluesky, "Bluesky entry is missing 'urlMain' field"
        assert bluesky["urlMain"] == "https://bsky.app/", (
            f"Bluesky urlMain is incorrect: {bluesky.get('urlMain')}"
        )

    def test_bluesky_has_username_claimed(self, data_json):
        """Test that Bluesky has a username_claimed field."""
        assert "Bluesky" in data_json, "Bluesky entry is missing from data.json"
        bluesky = data_json["Bluesky"]
        assert "username_claimed" in bluesky, "Bluesky entry is missing 'username_claimed' field"
        assert bluesky["username_claimed"] == "mcuban", (
            f"Bluesky username_claimed should be 'mcuban', got '{bluesky.get('username_claimed')}'"
        )

    def test_bluesky_entry_is_complete(self, data_json):
        """Test that Bluesky entry has all required fields."""
        assert "Bluesky" in data_json, "Bluesky entry is missing from data.json"
        bluesky = data_json["Bluesky"]
        required_fields = ["errorType", "url", "urlProbe", "urlMain", "username_claimed"]
        missing_fields = [field for field in required_fields if field not in bluesky]
        assert not missing_fields, (
            f"Bluesky entry is missing required fields: {missing_fields}"
        )

    def test_data_json_is_valid_json(self):
        """Test that data.json is valid JSON (sanity check)."""
        path = get_data_json_path()
        with open(path, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError as e:
                pytest.fail(f"data.json is not valid JSON: {e}")
        assert isinstance(data, dict), "data.json should be a JSON object/dict"
