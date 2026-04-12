# tests/test_data_json_validity.py

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file relative to the project root."""
    # Try multiple possible locations
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock_project', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'resources', 'data.json'),
        'sherlock_project/resources/data.json',
        'sherlock/resources/data.json',
    ]
    for path in possible_paths:
        if os.path.exists(path):
            return os.path.abspath(path)
    raise FileNotFoundError("Could not find data.json in expected locations")


def test_data_json_is_valid_json():
    """
    Regression test for issue #2532:
    A trailing comma was left in data.json after removing the TorrentGalaxy entry
    (specifically in the CashApp entry's 'username_claimed' field), which broke
    JSON parsing. This test ensures data.json is valid JSON (no trailing commas).
    """
    data_json_path = get_data_json_path()
    
    with open(data_json_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # This will raise json.JSONDecodeError if there's a trailing comma or other
    # JSON syntax error (trailing commas are not valid JSON)
    try:
        data = json.loads(content)
    except json.JSONDecodeError as e:
        pytest.fail(
            f"data.json contains invalid JSON (possibly a trailing comma): {e}\n"
            f"This is the bug from issue #2532 where a trailing comma was left "
            f"after removing the last field in a JSON object."
        )


def test_data_json_cashapp_entry_no_trailing_comma():
    """
    Regression test for issue #2532:
    The CashApp entry had a trailing comma on 'username_claimed' field:
      "username_claimed": "hotdiggitydog",  <-- trailing comma (bug)
    vs
      "username_claimed": "hotdiggitydog"   <-- no trailing comma (fixed)
    
    This test verifies the CashApp entry exists and is valid after JSON parsing.
    """
    data_json_path = get_data_json_path()
    
    with open(data_json_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Parse the JSON - will fail with JSONDecodeError if trailing comma exists
    data = json.loads(content)
    
    # Verify CashApp entry exists and has expected structure
    assert "Cash App" in data or "CashApp" in data or any(
        'cash.app' in str(v.get('url', '')) for v in data.values() if isinstance(v, dict)
    ), "CashApp entry should exist in data.json"


def test_data_json_no_torrentgalaxy():
    """
    Regression test for issue #2532 / PR #2493:
    TorrentGalaxy should be removed from data.json as the site went offline.
    """
    data_json_path = get_data_json_path()
    
    with open(data_json_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Must be valid JSON first
    data = json.loads(content)
    
    # TorrentGalaxy should have been removed
    assert "TorrentGalaxy" not in data, (
        "TorrentGalaxy should be removed from data.json as the site went offline. "
        "See PR #2493 / issue #2494."
    )


def test_data_json_pychess_entry_exists():
    """
    Regression test for PR #2493:
    Pychess support should be added to data.json.
    """
    data_json_path = get_data_json_path()
    
    with open(data_json_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Must be valid JSON first
    data = json.loads(content)
    
    # Pychess should be present
    assert "Pychess" in data, (
        "Pychess entry should exist in data.json. "
        "See PR #2493 / issue #2492."
    )
    
    pychess = data["Pychess"]
    assert pychess.get("errorType") == "message"
    assert "pychess.org" in pychess.get("url", "")


def test_data_json_all_entries_have_required_fields():
    """
    Ensures all entries in data.json have the required fields,
    validating the overall integrity of the file post-fix.
    """
    data_json_path = get_data_json_path()
    
    with open(data_json_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Will raise JSONDecodeError if invalid (e.g., trailing comma from bug #2532)
    data = json.loads(content)
    
    assert isinstance(data, dict), "data.json root should be a JSON object"
    assert len(data) > 0, "data.json should contain site entries"
    
    for site_name, site_data in data.items():
        if site_name == "$schema":
            continue
        assert isinstance(site_data, dict), f"Entry '{site_name}' should be a dict"
        assert "errorType" in site_data, f"Entry '{site_name}' missing 'errorType'"
        assert "url" in site_data, f"Entry '{site_name}' missing 'url'"
