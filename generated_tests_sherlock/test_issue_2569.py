# Suggested file path: tests/test_blitz_tactics_config.py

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
            return path
    raise FileNotFoundError("Could not find data.json in expected locations")


@pytest.fixture
def data_json():
    """Load the data.json file."""
    path = get_data_json_path()
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def test_blitz_tactics_exists(data_json):
    """Test that Blitz Tactics entry exists in data.json."""
    assert "Blitz Tactics" in data_json, "Blitz Tactics entry should exist in data.json"


def test_blitz_tactics_error_type_is_message_not_status_code(data_json):
    """
    Regression test for GitHub Issue #2569 / PR #2568.
    
    Bug: Blitz Tactics was using errorType 'status_code' which caused false positives
    because the site returns a 200 status code even for non-existent users.
    
    Fix: Changed errorType to 'message' and added errorMsg 'That page doesn't exist'
    to properly detect non-existent users.
    
    This test FAILS on buggy code (errorType = 'status_code') and 
    PASSES on fixed code (errorType = 'message').
    """
    blitz_tactics = data_json.get("Blitz Tactics", {})
    
    error_type = blitz_tactics.get("errorType")
    assert error_type == "message", (
        f"Blitz Tactics errorType should be 'message' but got '{error_type}'. "
        "The site returns 200 for non-existent users, so status_code detection causes false positives."
    )


def test_blitz_tactics_has_error_message(data_json):
    """
    Regression test for GitHub Issue #2569 / PR #2568.
    
    Bug: Blitz Tactics was missing errorMsg field entirely (only had errorType: status_code).
    
    Fix: Added errorMsg 'That page doesn't exist' to detect non-existent users.
    
    This test FAILS on buggy code (no errorMsg) and 
    PASSES on fixed code (errorMsg = "That page doesn't exist").
    """
    blitz_tactics = data_json.get("Blitz Tactics", {})
    
    assert "errorMsg" in blitz_tactics, (
        "Blitz Tactics should have an 'errorMsg' field. "
        "Without it, the message-based error detection cannot work."
    )


def test_blitz_tactics_error_message_content(data_json):
    """
    Regression test for GitHub Issue #2569 / PR #2568.
    
    Bug: Blitz Tactics lacked the specific error message to detect non-existent users.
    
    Fix: errorMsg should be "That page doesn't exist" to match what the site returns
    for non-existent user profiles.
    
    This test FAILS on buggy code and PASSES on fixed code.
    """
    blitz_tactics = data_json.get("Blitz Tactics", {})
    
    error_msg = blitz_tactics.get("errorMsg", "")
    assert error_msg == "That page doesn't exist", (
        f"Blitz Tactics errorMsg should be \"That page doesn't exist\" but got '{error_msg}'. "
        "This message is required to properly detect non-existent user profiles."
    )


def test_blitz_tactics_no_longer_uses_status_code_detection(data_json):
    """
    Regression test for GitHub Issue #2569 / PR #2568.
    
    Bug: Blitz Tactics was using 'status_code' error detection, which is incorrect
    because the site returns HTTP 200 even for non-existent usernames, leading to
    false positives (reporting a username as found when it doesn't exist).
    
    Fix: Changed to 'message' type detection with specific error message.
    
    This test FAILS on buggy code (errorType = 'status_code') and 
    PASSES on fixed code (errorType != 'status_code').
    """
    blitz_tactics = data_json.get("Blitz Tactics", {})
    
    error_type = blitz_tactics.get("errorType")
    assert error_type != "status_code", (
        "Blitz Tactics should NOT use 'status_code' error detection. "
        "The site returns HTTP 200 for non-existent users, causing false positives. "
        "Use 'message' type detection instead."
    )


def test_blitz_tactics_complete_configuration(data_json):
    """
    Comprehensive regression test for GitHub Issue #2569 / PR #2568.
    
    Verifies the complete correct configuration for Blitz Tactics:
    - errorType should be 'message'
    - errorMsg should be "That page doesn't exist"
    - url should still be present
    - urlMain should still be present
    - username_claimed should still be present
    
    This test FAILS on buggy code and PASSES on fixed code.
    """
    blitz_tactics = data_json.get("Blitz Tactics", {})
    
    # Verify the fix is in place
    assert blitz_tactics.get("errorType") == "message", (
        "errorType must be 'message' for proper false-positive prevention"
    )
    assert blitz_tactics.get("errorMsg") == "That page doesn't exist", (
        "errorMsg must be \"That page doesn't exist\""
    )
    
    # Verify other required fields are still present
    assert "url" in blitz_tactics, "url field should be present"
    assert "urlMain" in blitz_tactics, "urlMain field should be present"
    assert "username_claimed" in blitz_tactics, "username_claimed field should be present"
    
    # Verify the URL format
    assert "{}" in blitz_tactics.get("url", ""), "url should contain {} placeholder"
