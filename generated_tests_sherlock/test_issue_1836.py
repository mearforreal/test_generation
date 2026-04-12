# Suggested file path: tests/test_telegram_regex.py

"""
Regression test for GitHub Issue #1836:
Telegram false positive - usernames ending with underscore should be rejected.

The bug was in the regexCheck for Telegram:
  Buggy:  ^[a-zA-Z0-9_]{5,32}$       (allows trailing underscore)
  Fixed:  ^[a-zA-Z0-9_]{5,32}[^_]$   (rejects trailing underscore)
"""

import json
import os
import re
import pytest


def get_telegram_regex():
    """Load the Telegram regexCheck from data.json."""
    # Try to find data.json relative to this test file
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_json_path = os.path.join(base_dir, "sherlock", "resources", "data.json")
    
    if not os.path.exists(data_json_path):
        # Try alternative paths
        alt_paths = [
            os.path.join(base_dir, "resources", "data.json"),
            os.path.join(base_dir, "data.json"),
        ]
        for path in alt_paths:
            if os.path.exists(path):
                data_json_path = path
                break
        else:
            pytest.fail(f"Could not find data.json. Tried: {data_json_path}")
    
    with open(data_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    assert "Telegram" in data, "Telegram entry not found in data.json"
    assert "regexCheck" in data["Telegram"], "regexCheck not found for Telegram"
    
    return data["Telegram"]["regexCheck"]


class TestTelegramRegexCheck:
    """Tests for the Telegram username regexCheck."""

    def test_username_ending_with_underscore_is_rejected(self):
        """
        Regression test for Issue #1836:
        Usernames ending with underscore (e.g., 'EDG_7_') should NOT match
        the Telegram regexCheck. The buggy regex ^[a-zA-Z0-9_]{5,32}$ allows
        trailing underscores, causing false positives.
        """
        regex = get_telegram_regex()
        pattern = re.compile(regex)
        
        # This is the exact username from the bug report
        assert not pattern.match("EDG_7_"), (
            "Username 'EDG_7_' should be rejected (ends with underscore), "
            "but the regex matched it. This is the false positive from Issue #1836."
        )

    def test_username_ending_with_single_underscore_rejected(self):
        """Usernames ending with _ should be rejected."""
        regex = get_telegram_regex()
        pattern = re.compile(regex)
        
        assert not pattern.match("hello_"), (
            "Username 'hello_' ends with underscore and should be rejected."
        )

    def test_username_ending_with_multiple_underscores_rejected(self):
        """Usernames ending with multiple underscores should be rejected."""
        regex = get_telegram_regex()
        pattern = re.compile(regex)
        
        assert not pattern.match("hello__"), (
            "Username 'hello__' ends with underscores and should be rejected."
        )

    def test_valid_username_with_underscore_in_middle_accepted(self):
        """Valid usernames with underscores NOT at the end should still be accepted."""
        regex = get_telegram_regex()
        pattern = re.compile(regex)
        
        assert pattern.match("hello_world"), (
            "Username 'hello_world' has underscore in middle and should be accepted."
        )

    def test_valid_username_no_underscore_accepted(self):
        """Valid usernames without underscores should be accepted."""
        regex = get_telegram_regex()
        pattern = re.compile(regex)
        
        assert pattern.match("roopeshvs"), (
            "Username 'roopeshvs' (the claimed username) should be accepted."
        )

    def test_username_too_short_rejected(self):
        """Usernames shorter than 5 characters should be rejected."""
        regex = get_telegram_regex()
        pattern = re.compile(regex)
        
        assert not pattern.match("abc"), (
            "Username 'abc' is too short (< 5 chars) and should be rejected."
        )

    def test_username_exactly_5_chars_accepted(self):
        """Usernames with exactly 5 characters (no trailing underscore) should be accepted."""
        regex = get_telegram_regex()
        pattern = re.compile(regex)
        
        assert pattern.match("abcde"), (
            "Username 'abcde' has exactly 5 chars and should be accepted."
        )

    def test_username_with_underscore_prefix_and_valid_end_accepted(self):
        """Username starting with underscore but ending with alphanumeric should be accepted."""
        regex = get_telegram_regex()
        pattern = re.compile(regex)
        
        assert pattern.match("_hello"), (
            "Username '_hello' starts with underscore but ends alphanumerically, should be accepted."
        )

    def test_edg_7_underscore_variant_rejected(self):
        """Additional variants of Issue #1836 pattern should be rejected."""
        regex = get_telegram_regex()
        pattern = re.compile(regex)
        
        # All of these end with underscore and should be rejected
        usernames_with_trailing_underscore = [
            "EDG_7_",
            "user_name_",
            "test123_",
            "abcde_",
            "a1b2c_",
        ]
        
        for username in usernames_with_trailing_underscore:
            assert not pattern.match(username), (
                f"Username '{username}' ends with underscore and should be rejected "
                f"(false positive scenario from Issue #1836)."
            )

    def test_fixed_regex_pattern_directly(self):
        """
        Directly verify that the fixed regex pattern rejects trailing underscores.
        This test explicitly checks the fix: ^[a-zA-Z0-9_]{5,32}[^_]$
        vs the buggy pattern: ^[a-zA-Z0-9_]{5,32}$
        """
        buggy_regex = r"^[a-zA-Z0-9_]{5,32}$"
        fixed_regex = r"^[a-zA-Z0-9_]{5,32}[^_]$"
        
        username = "EDG_7_"
        
        # Confirm the buggy regex WOULD match (demonstrating the false positive)
        assert re.match(buggy_regex, username), (
            "The buggy regex should match 'EDG_7_' (this confirms it was a false positive)."
        )
        
        # Confirm the fixed regex does NOT match
        assert not re.match(fixed_regex, username), (
            "The fixed regex should NOT match 'EDG_7_'."
        )
        
        # Now check the actual regex in data.json matches the fixed pattern behavior
        actual_regex = get_telegram_regex()
        assert not re.match(actual_regex, username), (
            f"The actual regex '{actual_regex}' in data.json should reject 'EDG_7_', "
            f"but it matched. The fix has not been applied."
        )
