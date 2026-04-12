# Suggested file path: tests/test_sessionize_support.py

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file in the project."""
    # Try common locations
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'resources', 'data.json'),
        'sherlock/resources/data.json',
        'data.json',
    ]
    for path in possible_paths:
        if os.path.exists(path):
            return path
    raise FileNotFoundError("Could not find data.json")


@pytest.fixture
def data():
    path = get_data_json_path()
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def test_sessionize_site_exists(data):
    """
    Regression test for GitHub Issue #1508 / PR #1507.
    Verifies that 'sessionize' (case-insensitive key search) exists in data.json.
    Fails on buggy code (missing entry), passes on fixed code (entry added).
    """
    # Check for the key with the exact case used in the fix
    keys_lower = {k.lower(): k for k in data.keys()}
    assert 'sessionize' in keys_lower, (
        "Site 'sessionize' is missing from data.json. "
        "See GitHub Issue #1508 / PR #1507."
    )


def test_sessionize_has_required_fields(data):
    """
    Verifies that the 'sessionize' entry has all required fields.
    """
    keys_lower = {k.lower(): k for k in data.keys()}
    assert 'sessionize' in keys_lower, (
        "Site 'sessionize' is missing from data.json."
    )
    
    actual_key = keys_lower['sessionize']
    entry = data[actual_key]
    
    assert 'errorType' in entry, "sessionize entry missing 'errorType'"
    assert 'url' in entry, "sessionize entry missing 'url'"
    assert 'urlMain' in entry, "sessionize entry missing 'urlMain'"
    assert 'username_claimed' in entry, "sessionize entry missing 'username_claimed'"
    assert 'username_unclaimed' in entry, "sessionize entry missing 'username_unclaimed'"


def test_sessionize_url_format(data):
    """
    Verifies the sessionize URL uses the correct format with {}.
    """
    keys_lower = {k.lower(): k for k in data.keys()}
    assert 'sessionize' in keys_lower, (
        "Site 'sessionize' is missing from data.json."
    )
    
    actual_key = keys_lower['sessionize']
    entry = data[actual_key]
    
    assert 'url' in entry
    assert 'sessionize.com' in entry['url'], (
        f"sessionize URL should contain 'sessionize.com', got: {entry['url']}"
    )
    assert '{}' in entry['url'], (
        f"sessionize URL should contain '{{}}' placeholder, got: {entry['url']}"
    )


def test_sessionize_error_type_is_status_code(data):
    """
    Verifies the sessionize entry uses 'status_code' errorType as specified in the fix.
    """
    keys_lower = {k.lower(): k for k in data.keys()}
    assert 'sessionize' in keys_lower, (
        "Site 'sessionize' is missing from data.json."
    )
    
    actual_key = keys_lower['sessionize']
    entry = data[actual_key]
    
    assert entry.get('errorType') == 'status_code', (
        f"sessionize errorType should be 'status_code', got: {entry.get('errorType')}"
    )


def test_sessionize_username_claimed(data):
    """
    Verifies the sessionize entry has 'jason-mayes' as username_claimed.
    """
    keys_lower = {k.lower(): k for k in data.keys()}
    assert 'sessionize' in keys_lower, (
        "Site 'sessionize' is missing from data.json."
    )
    
    actual_key = keys_lower['sessionize']
    entry = data[actual_key]
    
    assert entry.get('username_claimed') == 'jason-mayes', (
        f"sessionize username_claimed should be 'jason-mayes', got: {entry.get('username_claimed')}"
    )


def test_sessionize_url_main(data):
    """
    Verifies the sessionize entry has correct urlMain.
    """
    keys_lower = {k.lower(): k for k in data.keys()}
    assert 'sessionize' in keys_lower, (
        "Site 'sessionize' is missing from data.json."
    )
    
    actual_key = keys_lower['sessionize']
    entry = data[actual_key]
    
    assert entry.get('urlMain') == 'https://sessionize.com/', (
        f"sessionize urlMain should be 'https://sessionize.com/', got: {entry.get('urlMain')}"
    )
