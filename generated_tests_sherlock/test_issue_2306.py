# Suggested file path: tests/test_topcoder_support.py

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
        f"Could not find data.json. Tried: {possible_paths}"
    )


class TestTopcoderSupport:
    """Tests to verify Topcoder support was added (issue #2306)."""

    def test_topcoder_exists_in_data_json(self):
        """Test that Topcoder entry exists in data.json (fails on buggy code, passes on fixed code)."""
        data = load_data_json()
        assert "Topcoder" in data, (
            "Topcoder should be present in data.json but was not found. "
            "This is the bug from issue #2306."
        )

    def test_topcoder_has_correct_url(self):
        """Test that Topcoder has the correct profile URL format."""
        data = load_data_json()
        assert "Topcoder" in data, "Topcoder entry is missing from data.json"
        topcoder = data["Topcoder"]
        assert topcoder.get("url") == "https://profiles.topcoder.com/{}", (
            f"Topcoder URL should be 'https://profiles.topcoder.com/{{}}' "
            f"but got '{topcoder.get('url')}'"
        )

    def test_topcoder_has_correct_url_main(self):
        """Test that Topcoder has the correct main URL."""
        data = load_data_json()
        assert "Topcoder" in data, "Topcoder entry is missing from data.json"
        topcoder = data["Topcoder"]
        assert topcoder.get("urlMain") == "https://www.topcoder.com/", (
            f"Topcoder urlMain should be 'https://www.topcoder.com/' "
            f"but got '{topcoder.get('urlMain')}'"
        )

    def test_topcoder_has_correct_error_type(self):
        """Test that Topcoder uses message-based error detection."""
        data = load_data_json()
        assert "Topcoder" in data, "Topcoder entry is missing from data.json"
        topcoder = data["Topcoder"]
        assert topcoder.get("errorType") == "message", (
            f"Topcoder errorType should be 'message' "
            f"but got '{topcoder.get('errorType')}'"
        )

    def test_topcoder_has_correct_error_message(self):
        """Test that Topcoder has the correct error message for not-found profiles."""
        data = load_data_json()
        assert "Topcoder" in data, "Topcoder entry is missing from data.json"
        topcoder = data["Topcoder"]
        assert topcoder.get("errorMsg") == "We were unable to locate that profile", (
            f"Topcoder errorMsg should be 'We were unable to locate that profile' "
            f"but got '{topcoder.get('errorMsg')}'"
        )

    def test_topcoder_has_claimed_username(self):
        """Test that Topcoder has a valid claimed username for testing."""
        data = load_data_json()
        assert "Topcoder" in data, "Topcoder entry is missing from data.json"
        topcoder = data["Topcoder"]
        assert topcoder.get("username_claimed") == "tourist", (
            f"Topcoder username_claimed should be 'tourist' "
            f"but got '{topcoder.get('username_claimed')}'"
        )

    def test_topcoder_has_all_required_fields(self):
        """Test that Topcoder entry has all required fields."""
        data = load_data_json()
        assert "Topcoder" in data, "Topcoder entry is missing from data.json"
        topcoder = data["Topcoder"]
        
        required_fields = ["url", "urlMain", "errorType", "username_claimed"]
        for field in required_fields:
            assert field in topcoder, (
                f"Topcoder entry is missing required field '{field}'"
            )

    def test_topcoder_url_contains_placeholder(self):
        """Test that Topcoder URL contains the {} placeholder for username substitution."""
        data = load_data_json()
        assert "Topcoder" in data, "Topcoder entry is missing from data.json"
        topcoder = data["Topcoder"]
        url = topcoder.get("url", "")
        assert "{}" in url, (
            f"Topcoder URL '{url}' should contain '{{}}' placeholder for username"
        )
