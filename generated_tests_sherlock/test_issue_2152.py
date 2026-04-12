# Suggested file path: tests/test_cyberdefenders_false_positive.py

"""
Regression test for GitHub Issue #2152:
CyberDefenders false positive - wrong errorMsg causing false positives.

The bug was that the errorMsg for CyberDefenders was set to the old page title:
  "<title>Online Cyber Security Blue Team Training - CyberDefenders</title>"

The fix updates it to the current page title:
  "<title>Blue Team Training for SOC analysts and DFIR - CyberDefenders</title>"

This test verifies that the data.json contains the correct (fixed) errorMsg
for CyberDefenders, ensuring the false positive is resolved.
"""

import json
import os
import pytest


def load_data_json():
    """Load the sherlock data.json file."""
    # Try multiple possible paths relative to the test file location
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock', 'resources', 'data.json'),
        os.path.join('sherlock', 'resources', 'data.json'),
        os.path.join('resources', 'data.json'),
    ]
    
    for path in possible_paths:
        normalized = os.path.normpath(path)
        if os.path.exists(normalized):
            with open(normalized, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(
        f"Could not find data.json. Tried paths: {possible_paths}"
    )


class TestCyberDefendersFalsePositive:
    """Tests for the CyberDefenders false positive fix (Issue #2152)."""

    def setup_method(self):
        """Load data.json before each test."""
        self.data = load_data_json()

    def test_cyberdefenders_exists_in_data(self):
        """Ensure CyberDefenders entry exists in data.json."""
        assert "CyberDefenders" in self.data, (
            "CyberDefenders entry not found in data.json"
        )

    def test_cyberdefenders_error_msg_is_updated_title(self):
        """
        Regression test for Issue #2152:
        CyberDefenders errorMsg must use the updated page title to avoid false positives.
        
        Buggy value:  "<title>Online Cyber Security Blue Team Training - CyberDefenders</title>"
        Fixed value:  "<title>Blue Team Training for SOC analysts and DFIR - CyberDefenders</title>"
        """
        cyberdefenders = self.data["CyberDefenders"]
        error_msg = cyberdefenders.get("errorMsg", "")
        
        fixed_error_msg = "<title>Blue Team Training for SOC analysts and DFIR - CyberDefenders</title>"
        buggy_error_msg = "<title>Online Cyber Security Blue Team Training - CyberDefenders</title>"
        
        assert error_msg == fixed_error_msg, (
            f"CyberDefenders errorMsg is incorrect. "
            f"Expected (fixed): '{fixed_error_msg}', "
            f"Got: '{error_msg}'. "
            f"This indicates the false positive bug (Issue #2152) is not fixed."
        )

    def test_cyberdefenders_error_msg_is_not_old_buggy_title(self):
        """
        Regression test for Issue #2152:
        CyberDefenders errorMsg must NOT be the old (buggy) page title.
        
        The old title caused false positives because it no longer matches
        the actual 404/not-found page returned by CyberDefenders.
        """
        cyberdefenders = self.data["CyberDefenders"]
        error_msg = cyberdefenders.get("errorMsg", "")
        
        buggy_error_msg = "<title>Online Cyber Security Blue Team Training - CyberDefenders</title>"
        
        assert error_msg != buggy_error_msg, (
            f"CyberDefenders errorMsg still contains the buggy old title: '{buggy_error_msg}'. "
            f"This causes false positives (Issue #2152). "
            f"The errorMsg should be updated to the current page title."
        )

    def test_cyberdefenders_error_type_is_message(self):
        """Ensure CyberDefenders still uses message-based error detection."""
        cyberdefenders = self.data["CyberDefenders"]
        assert cyberdefenders.get("errorType") == "message", (
            "CyberDefenders errorType should be 'message'"
        )

    def test_cyberdefenders_error_msg_contains_cyberdefenders_brand(self):
        """Ensure the errorMsg still references CyberDefenders brand."""
        cyberdefenders = self.data["CyberDefenders"]
        error_msg = cyberdefenders.get("errorMsg", "")
        
        assert "CyberDefenders" in error_msg, (
            f"CyberDefenders errorMsg '{error_msg}' does not contain 'CyberDefenders' brand name"
        )

    def test_cyberdefenders_error_msg_contains_blue_team_training(self):
        """
        Regression test for Issue #2152:
        The fixed errorMsg should reference 'Blue Team Training for SOC analysts and DFIR'.
        """
        cyberdefenders = self.data["CyberDefenders"]
        error_msg = cyberdefenders.get("errorMsg", "")
        
        assert "Blue Team Training for SOC analysts and DFIR" in error_msg, (
            f"CyberDefenders errorMsg '{error_msg}' does not contain the updated title text "
            f"'Blue Team Training for SOC analysts and DFIR'. "
            f"The fix for Issue #2152 requires this updated title."
        )
