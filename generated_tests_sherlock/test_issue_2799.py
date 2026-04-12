# Suggested file path: tests/test_chess_regex.py

"""
Regression test for GitHub Issue #2799:
Chess.com regexCheck incorrectly rejects usernames with uppercase letters.

Bug: regexCheck was "^[a-z1-9]{3,25}$" which rejects uppercase letters.
Fix: regexCheck changed to "^[a-zA-Z0-9_]{3,25}$" to allow uppercase, digits, and underscores.

This test FAILS on buggy code (old regex) and PASSES on fixed code (new regex).
"""

import json
import os
import re
import pytest


def get_chess_regex():
    """Load the Chess.com regexCheck from data.json."""
    # Try to find data.json relative to this test file or project root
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
                data = json.load(f)
            return data['Chess']['regexCheck']
    
    raise FileNotFoundError(
        "Could not find data.json. Tried: " + ", ".join(possible_paths)
    )


class TestChessRegexFix:
    """Tests that the Chess.com regexCheck correctly handles uppercase usernames."""

    def setup_method(self):
        """Load the Chess.com regex from data.json."""
        self.regex = get_chess_regex()

    def test_chess_regex_accepts_mixed_case_username(self):
        """
        Regression test for #2799: Chess.com regex should accept mixed-case usernames.
        
        The buggy regex '^[a-z1-9]{3,25}$' rejects 'SuperStar9389'.
        The fixed regex '^[a-zA-Z0-9_]{3,25}$' accepts it.
        """
        username = "SuperStar9389"
        match = re.match(self.regex, username)
        assert match is not None, (
            f"Chess.com regexCheck '{self.regex}' incorrectly rejected "
            f"mixed-case username '{username}'. "
            "The regex should accept uppercase letters (fix: use [a-zA-Z0-9_] instead of [a-z1-9])."
        )

    def test_chess_regex_accepts_uppercase_only_username(self):
        """Chess.com regex should accept all-uppercase usernames."""
        username = "SUPERSTAR"
        match = re.match(self.regex, username)
        assert match is not None, (
            f"Chess.com regexCheck '{self.regex}' incorrectly rejected "
            f"all-uppercase username '{username}'."
        )

    def test_chess_regex_accepts_capitalized_username(self):
        """Chess.com regex should accept capitalized usernames."""
        username = "SuperStar"
        match = re.match(self.regex, username)
        assert match is not None, (
            f"Chess.com regexCheck '{self.regex}' incorrectly rejected "
            f"capitalized username '{username}'."
        )

    def test_chess_regex_accepts_lowercase_username(self):
        """Chess.com regex should still accept all-lowercase usernames."""
        username = "superstar9389"
        match = re.match(self.regex, username)
        assert match is not None, (
            f"Chess.com regexCheck '{self.regex}' incorrectly rejected "
            f"lowercase username '{username}'."
        )

    def test_chess_regex_accepts_underscore_in_username(self):
        """Chess.com regex should accept underscores in usernames."""
        username = "super_star"
        match = re.match(self.regex, username)
        assert match is not None, (
            f"Chess.com regexCheck '{self.regex}' incorrectly rejected "
            f"username with underscore '{username}'."
        )

    def test_chess_regex_accepts_digits_in_username(self):
        """Chess.com regex should accept digits in usernames."""
        username = "user123"
        match = re.match(self.regex, username)
        assert match is not None, (
            f"Chess.com regexCheck '{self.regex}' incorrectly rejected "
            f"username with digits '{username}'."
        )

    def test_chess_regex_rejects_too_short_username(self):
        """Chess.com regex should reject usernames shorter than 3 characters."""
        username = "ab"
        match = re.match(self.regex, username)
        assert match is None, (
            f"Chess.com regexCheck '{self.regex}' incorrectly accepted "
            f"too-short username '{username}' (min length is 3)."
        )

    def test_chess_regex_rejects_too_long_username(self):
        """Chess.com regex should reject usernames longer than 25 characters."""
        username = "a" * 26
        match = re.match(self.regex, username)
        assert match is None, (
            f"Chess.com regexCheck '{self.regex}' incorrectly accepted "
            f"too-long username '{username}' (max length is 25)."
        )

    def test_chess_regex_is_fixed_version(self):
        """
        Directly verify the regex pattern is the fixed version.
        
        Buggy pattern: '^[a-z1-9]{3,25}$'
        Fixed pattern: '^[a-zA-Z0-9_]{3,25}$'
        """
        assert self.regex == "^[a-zA-Z0-9_]{3,25}$", (
            f"Chess.com regexCheck is '{self.regex}' but expected '^[a-zA-Z0-9_]{{3,25}}$'. "
            "The regex needs to include uppercase letters (A-Z), all digits (0-9), and underscores."
        )

    def test_chess_regex_not_buggy_version(self):
        """Verify the regex is NOT the buggy version that excluded uppercase."""
        assert self.regex != "^[a-z1-9]{3,25}$", (
            "Chess.com regexCheck is still the buggy version '^[a-z1-9]{3,25}$' "
            "which rejects uppercase letters and the digit '0'. "
            "Fix: change to '^[a-zA-Z0-9_]{3,25}$'."
        )

    def test_chess_regex_accepts_zero_digit(self):
        """
        The buggy regex '[a-z1-9]' also excluded '0'. The fix includes '0' via [0-9].
        """
        username = "user0name"
        match = re.match(self.regex, username)
        assert match is not None, (
            f"Chess.com regexCheck '{self.regex}' incorrectly rejected "
            f"username containing '0': '{username}'. "
            "The buggy regex [a-z1-9] excluded digit '0'."
        )


def test_chess_regex_rejects_uppercase_on_buggy_code():
    """
    Standalone test: demonstrates the bug by directly testing both regexes.
    
    This test verifies that:
    1. The OLD (buggy) regex rejects 'SuperStar9389'
    2. The NEW (fixed) regex accepts 'SuperStar9389'
    
    When run against buggy code (old regex in data.json), the assertion
    that the actual regex accepts the username will FAIL.
    When run against fixed code (new regex in data.json), it will PASS.
    """
    buggy_regex = "^[a-z1-9]{3,25}$"
    fixed_regex = "^[a-zA-Z0-9_]{3,25}$"
    username = "SuperStar9389"

    # Verify that the buggy regex indeed rejects the username (confirming our test logic)
    assert re.match(buggy_regex, username) is None, (
        "Test setup error: buggy regex should reject mixed-case username"
    )
    
    # Verify that the fixed regex accepts the username
    assert re.match(fixed_regex, username) is not None, (
        "Test setup error: fixed regex should accept mixed-case username"
    )

    # Now load the actual regex from data.json and verify it's the fixed version
    actual_regex = get_chess_regex()
    assert re.match(actual_regex, username) is not None, (
        f"REGRESSION #2799: Chess.com regexCheck '{actual_regex}' rejects "
        f"mixed-case username '{username}'. "
        "Expected the fixed regex '^[a-zA-Z0-9_]{3,25}$' that accepts uppercase letters."
    )
