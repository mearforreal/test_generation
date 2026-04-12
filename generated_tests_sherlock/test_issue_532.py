# Suggested file path: tests/test_pcgamer_site.py

import json
import os
import pytest


def load_data_json():
    """Load the data.json file from the project root."""
    # Try to find data.json relative to this test file or the project root
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Try various paths
    possible_paths = [
        os.path.join(current_dir, '..', 'data.json'),
        os.path.join(current_dir, 'data.json'),
        os.path.join(os.getcwd(), 'data.json'),
    ]
    
    for path in possible_paths:
        normalized = os.path.normpath(path)
        if os.path.exists(normalized):
            with open(normalized, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError("Could not find data.json in expected locations")


class TestPCGamerSiteEntry:
    """Regression tests for GitHub Issue #532 - Add search 'pcgamer'"""

    def test_pcgamer_entry_exists_in_data_json(self):
        """
        Test that the PCGamer entry exists in data.json.
        
        Bug: PCGamer forum entry was missing from data.json.
        Fix: Added 'PCGamer' key with proper configuration.
        
        This test FAILS on buggy code (no PCGamer entry) and
        PASSES on fixed code (PCGamer entry present).
        """
        data = load_data_json()
        assert "PCGamer" in data, (
            "PCGamer entry is missing from data.json. "
            "Expected 'PCGamer' key to be present after fix for issue #532."
        )

    def test_pcgamer_has_correct_url(self):
        """
        Test that the PCGamer entry has the correct URL template.
        """
        data = load_data_json()
        assert "PCGamer" in data, "PCGamer entry is missing from data.json"
        
        pcgamer = data["PCGamer"]
        assert "url" in pcgamer, "PCGamer entry is missing 'url' field"
        assert pcgamer["url"] == "https://forums.pcgamer.com/members/?username={}", (
            f"PCGamer URL is incorrect. Got: {pcgamer.get('url')}"
        )

    def test_pcgamer_has_correct_url_main(self):
        """
        Test that the PCGamer entry has the correct main URL.
        """
        data = load_data_json()
        assert "PCGamer" in data, "PCGamer entry is missing from data.json"
        
        pcgamer = data["PCGamer"]
        assert "urlMain" in pcgamer, "PCGamer entry is missing 'urlMain' field"
        assert pcgamer["urlMain"] == "https://pcgamer.com", (
            f"PCGamer urlMain is incorrect. Got: {pcgamer.get('urlMain')}"
        )

    def test_pcgamer_has_correct_error_type(self):
        """
        Test that the PCGamer entry uses 'message' error type detection.
        """
        data = load_data_json()
        assert "PCGamer" in data, "PCGamer entry is missing from data.json"
        
        pcgamer = data["PCGamer"]
        assert "errorType" in pcgamer, "PCGamer entry is missing 'errorType' field"
        assert pcgamer["errorType"] == "message", (
            f"PCGamer errorType should be 'message'. Got: {pcgamer.get('errorType')}"
        )

    def test_pcgamer_has_correct_error_message(self):
        """
        Test that the PCGamer entry has the correct error message for unregistered users.
        """
        data = load_data_json()
        assert "PCGamer" in data, "PCGamer entry is missing from data.json"
        
        pcgamer = data["PCGamer"]
        assert "errorMsg" in pcgamer, "PCGamer entry is missing 'errorMsg' field"
        expected_msg = "The specified member cannot be found. Please enter a member's entire name."
        assert pcgamer["errorMsg"] == expected_msg, (
            f"PCGamer errorMsg is incorrect. Got: {pcgamer.get('errorMsg')}"
        )

    def test_pcgamer_has_username_claimed(self):
        """
        Test that the PCGamer entry has a claimed username for testing.
        """
        data = load_data_json()
        assert "PCGamer" in data, "PCGamer entry is missing from data.json"
        
        pcgamer = data["PCGamer"]
        assert "username_claimed" in pcgamer, "PCGamer entry is missing 'username_claimed' field"
        assert pcgamer["username_claimed"] == "admin", (
            f"PCGamer username_claimed should be 'admin'. Got: {pcgamer.get('username_claimed')}"
        )

    def test_pcgamer_has_username_unclaimed(self):
        """
        Test that the PCGamer entry has an unclaimed username for testing.
        """
        data = load_data_json()
        assert "PCGamer" in data, "PCGamer entry is missing from data.json"
        
        pcgamer = data["PCGamer"]
        assert "username_unclaimed" in pcgamer, "PCGamer entry is missing 'username_unclaimed' field"
        assert pcgamer["username_unclaimed"] == "noonewouldeverusethis7", (
            f"PCGamer username_unclaimed is incorrect. Got: {pcgamer.get('username_unclaimed')}"
        )

    def test_pcgamer_has_rank(self):
        """
        Test that the PCGamer entry has a rank field.
        """
        data = load_data_json()
        assert "PCGamer" in data, "PCGamer entry is missing from data.json"
        
        pcgamer = data["PCGamer"]
        assert "rank" in pcgamer, "PCGamer entry is missing 'rank' field"
        assert isinstance(pcgamer["rank"], (int, float)), (
            f"PCGamer rank should be a number. Got: {type(pcgamer.get('rank'))}"
        )

    def test_pcgamer_url_contains_placeholder(self):
        """
        Test that the PCGamer URL contains the {} placeholder for username substitution.
        """
        data = load_data_json()
        assert "PCGamer" in data, "PCGamer entry is missing from data.json"
        
        pcgamer = data["PCGamer"]
        url = pcgamer.get("url", "")
        assert "{}" in url, (
            f"PCGamer URL should contain '{{}}' placeholder for username. Got: {url}"
        )

    def test_data_json_is_valid_json(self):
        """
        Test that data.json is valid JSON and can be parsed without errors.
        """
        current_dir = os.path.dirname(os.path.abspath(__file__))
        
        possible_paths = [
            os.path.join(current_dir, '..', 'data.json'),
            os.path.join(current_dir, 'data.json'),
            os.path.join(os.getcwd(), 'data.json'),
        ]
        
        data_json_path = None
        for path in possible_paths:
            normalized = os.path.normpath(path)
            if os.path.exists(normalized):
                data_json_path = normalized
                break
        
        assert data_json_path is not None, "Could not find data.json"
        
        with open(data_json_path, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
                assert isinstance(data, dict), "data.json should contain a JSON object"
            except json.JSONDecodeError as e:
                pytest.fail(f"data.json is not valid JSON: {e}")
