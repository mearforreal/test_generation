# Suggested file path: tests/test_tumblr_support.py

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
        os.path.join(os.path.dirname(__file__), 'sherlock', 'resources', 'data.json'),
        'sherlock_project/resources/data.json',
        'sherlock/resources/data.json',
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(f"Could not find data.json in any of: {possible_paths}")


class TestTumblrSupport:
    """Regression tests for GitHub Issue #2505 - Tumblr support."""

    def test_tumblr_entry_exists_in_data_json(self):
        """Test that Tumblr entry exists in data.json (fails on buggy code, passes on fixed code)."""
        data = load_data_json()
        
        # Check for tumblr entry (case-insensitive search)
        tumblr_keys = [key for key in data.keys() if key.lower() == 'tumblr']
        assert len(tumblr_keys) > 0, (
            "Tumblr entry is missing from data.json. "
            "Issue #2505 requested support for Tumblr (https://www.tumblr.com/)."
        )

    def test_tumblr_has_correct_url(self):
        """Test that Tumblr entry has the correct URL pattern."""
        data = load_data_json()
        
        tumblr_keys = [key for key in data.keys() if key.lower() == 'tumblr']
        assert len(tumblr_keys) > 0, "Tumblr entry is missing from data.json."
        
        tumblr_entry = data[tumblr_keys[0]]
        assert 'url' in tumblr_entry, "Tumblr entry is missing 'url' field."
        assert 'tumblr.com' in tumblr_entry['url'], (
            f"Tumblr URL does not contain 'tumblr.com': {tumblr_entry['url']}"
        )
        assert '{}' in tumblr_entry['url'], (
            f"Tumblr URL does not contain username placeholder '{{}}': {tumblr_entry['url']}"
        )

    def test_tumblr_has_correct_error_type(self):
        """Test that Tumblr entry uses status_code error detection."""
        data = load_data_json()
        
        tumblr_keys = [key for key in data.keys() if key.lower() == 'tumblr']
        assert len(tumblr_keys) > 0, "Tumblr entry is missing from data.json."
        
        tumblr_entry = data[tumblr_keys[0]]
        assert 'errorType' in tumblr_entry, "Tumblr entry is missing 'errorType' field."
        assert tumblr_entry['errorType'] == 'status_code', (
            f"Tumblr errorType should be 'status_code' but got: {tumblr_entry['errorType']}"
        )

    def test_tumblr_has_url_main(self):
        """Test that Tumblr entry has the correct main URL."""
        data = load_data_json()
        
        tumblr_keys = [key for key in data.keys() if key.lower() == 'tumblr']
        assert len(tumblr_keys) > 0, "Tumblr entry is missing from data.json."
        
        tumblr_entry = data[tumblr_keys[0]]
        assert 'urlMain' in tumblr_entry, "Tumblr entry is missing 'urlMain' field."
        assert 'tumblr.com' in tumblr_entry['urlMain'], (
            f"Tumblr urlMain does not contain 'tumblr.com': {tumblr_entry['urlMain']}"
        )

    def test_tumblr_has_username_claimed(self):
        """Test that Tumblr entry has a username_claimed field for testing."""
        data = load_data_json()
        
        tumblr_keys = [key for key in data.keys() if key.lower() == 'tumblr']
        assert len(tumblr_keys) > 0, "Tumblr entry is missing from data.json."
        
        tumblr_entry = data[tumblr_keys[0]]
        assert 'username_claimed' in tumblr_entry, (
            "Tumblr entry is missing 'username_claimed' field."
        )
        assert tumblr_entry['username_claimed'], (
            "Tumblr 'username_claimed' field should not be empty."
        )

    def test_tumblr_url_format_with_subdomain(self):
        """Test that Tumblr URL uses subdomain format (username.tumblr.com)."""
        data = load_data_json()
        
        tumblr_keys = [key for key in data.keys() if key.lower() == 'tumblr']
        assert len(tumblr_keys) > 0, "Tumblr entry is missing from data.json."
        
        tumblr_entry = data[tumblr_keys[0]]
        url = tumblr_entry.get('url', '')
        
        # The URL should use the subdomain format: https://{}.tumblr.com/
        assert url.startswith('https://{}') or '{}.tumblr.com' in url, (
            f"Tumblr URL should use subdomain format ({{username}}.tumblr.com): {url}"
        )

    def test_data_json_is_valid_json(self):
        """Test that data.json is valid JSON after the Tumblr entry is added."""
        # This will fail if the JSON is malformed (e.g., missing closing braces)
        try:
            data = load_data_json()
            assert isinstance(data, dict), "data.json should be a dictionary."
        except json.JSONDecodeError as e:
            pytest.fail(f"data.json is not valid JSON: {e}")

    def test_tumblr_entry_complete_structure(self):
        """Test that Tumblr entry has all required fields for sherlock to work."""
        data = load_data_json()
        
        tumblr_keys = [key for key in data.keys() if key.lower() == 'tumblr']
        assert len(tumblr_keys) > 0, "Tumblr entry is missing from data.json."
        
        tumblr_entry = data[tumblr_keys[0]]
        required_fields = ['errorType', 'url', 'urlMain', 'username_claimed']
        
        for field in required_fields:
            assert field in tumblr_entry, (
                f"Tumblr entry is missing required field '{field}'. "
                f"Current fields: {list(tumblr_entry.keys())}"
            )
