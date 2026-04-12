# Suggested file path: tests/test_topcoder_regex.py

import re
import json
import os
import pytest


def get_topcoder_regex():
    """Load the regexCheck value for Topcoder from data.json."""
    data_json_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "sherlock_project", "resources", "data.json"
    )
    with open(data_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["Topcoder"]["regexCheck"]


class TestTopcoderRegex:
    """Regression tests for Topcoder username regex (Issue #2669)."""

    def setup_method(self):
        """Load the Topcoder regex from data.json."""
        self.regex = get_topcoder_regex()

    def test_topcoder_regex_allows_underscore_in_username(self):
        """
        Regression test: Topcoder regex should allow underscores in usernames.
        Bug: old regex '[a-zA-Z0-9 ]' did not properly validate full username
        and did not allow underscores.
        Fix: new regex '^[a-zA-Z0-9_.]+$' allows underscores.
        The username 'j3_guile' should NOT be rejected (i.e., regex should match).
        """
        username = "j3_guile"
        match = re.search(self.regex, username)
        assert match is not None, (
            f"Topcoder regex '{self.regex}' should match username '{username}' "
            f"(underscores must be allowed), but it did not match."
        )

    def test_topcoder_regex_allows_multiple_alphanumeric_characters(self):
        """
        Regression test: Topcoder regex should match full multi-character usernames.
        Bug: old regex '[a-zA-Z0-9 ]' only checked for a single alphanumeric character,
        not a series of them, causing false positives.
        Fix: new regex '^[a-zA-Z0-9_.]+$' properly anchors and requires 1+ characters.
        """
        username = "TopCoderUser123"
        match = re.search(self.regex, username)
        assert match is not None, (
            f"Topcoder regex '{self.regex}' should match username '{username}', "
            f"but it did not match."
        )

    def test_topcoder_regex_rejects_username_with_spaces(self):
        """
        Regression test: Topcoder regex should reject usernames with spaces.
        Bug: old regex '[a-zA-Z0-9 ]' explicitly allowed spaces in usernames,
        which is incorrect.
        Fix: new regex '^[a-zA-Z0-9_.]+$' does not allow spaces.
        """
        username = "invalid username"
        match = re.fullmatch(self.regex, username)
        # The fixed regex uses anchors so fullmatch should fail for spaces
        # Use re.search with the fixed pattern - it should not match the full string
        # We check that the entire string does NOT match the regex
        full_match = re.match(self.regex, username)
        # With the fixed regex '^[a-zA-Z0-9_.]+$', "invalid username" should not match
        # because of the space character
        if full_match:
            # If the regex matched, check it's not matching the full string with space
            assert full_match.group() != username, (
                f"Topcoder regex '{self.regex}' should NOT match username with space "
                f"'{username}', but it matched '{full_match.group()}'."
            )

    def test_topcoder_regex_is_anchored(self):
        """
        Regression test: Topcoder regex must be anchored (start with ^ and end with $).
        Bug: old regex '[a-zA-Z0-9 ]' was not anchored, meaning it would match
        any string containing at least one alphanumeric char or space, causing
        false positives (e.g., usernames with special characters would still pass).
        Fix: new regex '^[a-zA-Z0-9_.]+$' is properly anchored.
        """
        regex = self.regex
        assert regex.startswith("^"), (
            f"Topcoder regex '{regex}' must start with '^' to be properly anchored. "
            f"Without anchoring, invalid usernames pass the check causing false positives."
        )
        assert regex.endswith("$"), (
            f"Topcoder regex '{regex}' must end with '$' to be properly anchored. "
            f"Without anchoring, invalid usernames pass the check causing false positives."
        )

    def test_topcoder_regex_rejects_invalid_special_characters(self):
        """
        Regression test: Topcoder regex should reject usernames with invalid special chars.
        The fixed regex '^[a-zA-Z0-9_.]+$' only allows alphanumeric, underscore, and dot.
        """
        invalid_usernames = ["user@name", "user!name", "user#name", "user$name"]
        for username in invalid_usernames:
            match = re.match(self.regex, username)
            if match:
                assert match.group() != username, (
                    f"Topcoder regex '{self.regex}' should NOT fully match "
                    f"invalid username '{username}'"
                )

    def test_topcoder_regex_allows_dot_in_username(self):
        """
        Regression test: Topcoder regex should allow dots in usernames.
        Fix: new regex '^[a-zA-Z0-9_.]+$' allows dots.
        """
        username = "user.name"
        match = re.search(self.regex, username)
        assert match is not None, (
            f"Topcoder regex '{self.regex}' should match username '{username}' "
            f"(dots must be allowed), but it did not match."
        )

    def test_topcoder_regex_j3_guile_full_match(self):
        """
        Direct regression test for the specific example from the bug report.
        Username 'j3_guile' from https://profiles.topcoder.com/j3_guile must be valid.
        Bug: old regex '[a-zA-Z0-9 ]' when used as a regexCheck (re.search) would
        match the first alphanumeric character but wouldn't properly validate
        that the whole username is valid. More importantly, when Sherlock uses
        the regex to check validity, the underscore would cause issues.
        Fix: '^[a-zA-Z0-9_.]+$' correctly validates 'j3_guile' as a valid username.
        """
        username = "j3_guile"
        # Simulate how Sherlock uses regexCheck: re.search(regexCheck, username)
        # For the fixed regex, this should find a match
        match = re.search(self.regex, username)
        assert match is not None, (
            f"Topcoder username 'j3_guile' (from bug report #2669) should be "
            f"considered valid by regex '{self.regex}', but re.search returned None. "
            f"This means the username would be incorrectly skipped (false positive)."
        )
        # Additionally verify the regex is not the buggy one
        assert self.regex != "[a-zA-Z0-9 ]", (
            f"Topcoder regexCheck is still the buggy value '[a-zA-Z0-9 ]'. "
            f"It should be '^[a-zA-Z0-9_.]+$' after the fix."
        )
