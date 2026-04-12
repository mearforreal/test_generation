# Suggested file path: tests/test_blitz_tactics_site.py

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
        normalized = os.path.normpath(path)
        if os.path.exists(normalized):
            with open(normalized, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(
        "Could not find data.json. Tried: " + str(possible_paths)
    )


class TestBlitzTacticsSiteSupport:
    """Regression tests for GitHub Issue #2474 - Support for Blitz Tactics"""

    def test_blitz_tactics_site_exists_in_data(self):
        """
        Test that 'Blitz Tactics' entry exists in data.json.
        
        Fails on buggy code (missing entry), passes on fixed code (entry added).
        """
        data = load_data_json()
        assert "Blitz Tactics" in data, (
            "Blitz Tactics site is not present in data.json. "
            "This is the bug from issue #2474 - support for blitztactics.com was not added."
        )

    def test_blitz_tactics_url_format(self):
        """
        Test that 'Blitz Tactics' has the correct URL format for user profiles.
        """
        data = load_data_json()
        assert "Blitz Tactics" in data, "Blitz Tactics not found in data.json"
        
        site = data["Blitz Tactics"]
        assert "url" in site, "Blitz Tactics entry missing 'url' field"
        assert site["url"] == "https://blitztactics.com/{}", (
            f"Expected URL 'https://blitztactics.com/{{}}' but got '{site['url']}'"
        )

    def test_blitz_tactics_url_main(self):
        """
        Test that 'Blitz Tactics' has the correct main URL.
        """
        data = load_data_json()
        assert "Blitz Tactics" in data, "Blitz Tactics not found in data.json"
        
        site = data["Blitz Tactics"]
        assert "urlMain" in site, "Blitz Tactics entry missing 'urlMain' field"
        assert site["urlMain"] == "https://blitztactics.com/", (
            f"Expected urlMain 'https://blitztactics.com/' but got '{site['urlMain']}'"
        )

    def test_blitz_tactics_error_type(self):
        """
        Test that 'Blitz Tactics' has the correct error type (status_code).
        """
        data = load_data_json()
        assert "Blitz Tactics" in data, "Blitz Tactics not found in data.json"
        
        site = data["Blitz Tactics"]
        assert "errorType" in site, "Blitz Tactics entry missing 'errorType' field"
        assert site["errorType"] == "status_code", (
            f"Expected errorType 'status_code' but got '{site['errorType']}'"
        )

    def test_blitz_tactics_username_claimed(self):
        """
        Test that 'Blitz Tactics' has a valid username_claimed field.
        """
        data = load_data_json()
        assert "Blitz Tactics" in data, "Blitz Tactics not found in data.json"
        
        site = data["Blitz Tactics"]
        assert "username_claimed" in site, "Blitz Tactics entry missing 'username_claimed' field"
        assert site["username_claimed"] == "Lance5500", (
            f"Expected username_claimed 'Lance5500' but got '{site['username_claimed']}'"
        )

    def test_blitz_tactics_entry_has_required_fields(self):
        """
        Test that 'Blitz Tactics' entry has all required fields.
        """
        data = load_data_json()
        assert "Blitz Tactics" in data, "Blitz Tactics not found in data.json"
        
        site = data["Blitz Tactics"]
        required_fields = ["errorType", "url", "urlMain", "username_claimed"]
        
        for field in required_fields:
            assert field in site, (
                f"Blitz Tactics entry missing required field '{field}'"
            )

    def test_data_json_is_valid_json(self):
        """
        Test that data.json is valid JSON and can be loaded successfully.
        """
        data = load_data_json()
        assert isinstance(data, dict), "data.json should contain a JSON object/dict"
        assert len(data) > 0, "data.json should not be empty"

    def test_blitz_tactics_url_contains_placeholder(self):
        """
        Test that the Blitz Tactics URL contains the '{}' username placeholder.
        """
        data = load_data_json()
        assert "Blitz Tactics" in data, "Blitz Tactics not found in data.json"
        
        site = data["Blitz Tactics"]
        url = site.get("url", "")
        assert "{}" in url, (
            f"Blitz Tactics URL '{url}' does not contain '{{}}' username placeholder"
        )
