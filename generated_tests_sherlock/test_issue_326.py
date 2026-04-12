# Suggested file path: tests/test_trip_site_config.py

"""
Regression test for GitHub Issue #326 / PR #328:
Trip False Positive - Trip site should use status_code error detection,
not message-based error detection.
"""

import json
import os
import pytest


def load_data_json():
    """Load the data.json file from the project root."""
    # Try to find data.json relative to this test file
    test_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Try various locations
    candidates = [
        os.path.join(test_dir, '..', 'data.json'),
        os.path.join(test_dir, 'data.json'),
        'data.json',
    ]
    
    for candidate in candidates:
        path = os.path.normpath(candidate)
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError("Could not find data.json")


def test_trip_uses_status_code_error_type():
    """
    Regression test for Issue #326:
    Trip site was incorrectly configured to use 'message' errorType,
    which caused false positives. The fix changes it to use 'status_code'
    errorType since the site returns a clean 410 HTTP status for missing users.
    
    FAILS on buggy code (errorType == 'message')
    PASSES on fixed code (errorType == 'status_code')
    """
    data = load_data_json()
    
    assert "Trip" in data, "Trip site should be present in data.json"
    
    trip_config = data["Trip"]
    
    assert trip_config.get("errorType") == "status_code", (
        "Trip should use 'status_code' errorType (not 'message') "
        "because the site returns a clean 410 HTTP status for non-existent users. "
        "Using 'message' errorType causes false positives."
    )


def test_trip_does_not_use_message_error_type():
    """
    Regression test for Issue #326:
    Trip site should NOT use 'message' errorType as it caused false positives.
    
    FAILS on buggy code (errorType == 'message')
    PASSES on fixed code (errorType != 'message')
    """
    data = load_data_json()
    
    assert "Trip" in data, "Trip site should be present in data.json"
    
    trip_config = data["Trip"]
    
    assert trip_config.get("errorType") != "message", (
        "Trip should NOT use 'message' errorType as it causes false positives. "
        "It should use 'status_code' instead."
    )


def test_trip_does_not_have_error_msg():
    """
    Regression test for Issue #326:
    The buggy config had 'errorMsg': 'Page not found' which was unreliable.
    The fixed config removes errorMsg entirely and uses status_code detection.
    
    FAILS on buggy code (errorMsg key present)
    PASSES on fixed code (errorMsg key absent)
    """
    data = load_data_json()
    
    assert "Trip" in data, "Trip site should be present in data.json"
    
    trip_config = data["Trip"]
    
    assert "errorMsg" not in trip_config, (
        "Trip config should NOT have an 'errorMsg' field. "
        "The fix removes 'errorMsg': 'Page not found' and switches to status_code detection."
    )


def test_trip_config_has_required_fields():
    """
    Ensure the Trip configuration has all required fields after the fix.
    
    PASSES on both buggy and fixed code (structural sanity check).
    """
    data = load_data_json()
    
    assert "Trip" in data, "Trip site should be present in data.json"
    
    trip_config = data["Trip"]
    
    # These fields should always be present
    assert "errorType" in trip_config, "Trip config must have 'errorType'"
    assert "url" in trip_config, "Trip config must have 'url'"
    assert "urlMain" in trip_config, "Trip config must have 'urlMain'"
    assert "rank" in trip_config, "Trip config must have 'rank'"


def test_sherlock_version_updated():
    """
    Regression test for PR #328:
    The version should be updated to 0.8.7 in the fix.
    
    FAILS on buggy code (version == '0.8.6')
    PASSES on fixed code (version == '0.8.7')
    """
    # Try to import sherlock module
    import importlib.util
    import sys
    
    test_dir = os.path.dirname(os.path.abspath(__file__))
    
    candidates = [
        os.path.join(test_dir, '..', 'sherlock.py'),
        os.path.join(test_dir, 'sherlock.py'),
        'sherlock.py',
    ]
    
    sherlock_path = None
    for candidate in candidates:
        path = os.path.normpath(candidate)
        if os.path.exists(path):
            sherlock_path = path
            break
    
    if sherlock_path is None:
        pytest.skip("sherlock.py not found, skipping version test")
    
    # Read the file and check version string directly to avoid import side effects
    with open(sherlock_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    assert '__version__ = "0.8.7"' in content, (
        "sherlock.py version should be '0.8.7' after the fix for Issue #326. "
        "Found old version '0.8.6' which indicates the fix has not been applied."
    )
