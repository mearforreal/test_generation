# Suggested file path: tests/test_g2g_regex_check.py

"""
Regression test for GitHub Issue #1509: G2G giving false positive
Tests that the G2G site entry in data.json has a regexCheck field that
correctly rejects usernames like 'jason-mayes' (which contains a hyphen
and is longer than 12 characters).
"""

import json
import re
import os
import unittest


class TestG2GRegexCheck(unittest.TestCase):
    """Tests for G2G false positive fix (Issue #1509)"""

    def setUp(self):
        """Load the data.json file."""
        # Try to find data.json relative to the test file location
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        possible_paths = [
            os.path.join(base_dir, "sherlock", "resources", "data.json"),
            os.path.join(base_dir, "resources", "data.json"),
            os.path.join(base_dir, "data.json"),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sherlock", "resources", "data.json"),
        ]
        
        self.data_json_path = None
        for path in possible_paths:
            if os.path.exists(path):
                self.data_json_path = path
                break
        
        self.assertIsNotNone(
            self.data_json_path,
            "Could not find data.json file in expected locations"
        )
        
        with open(self.data_json_path, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def test_g2g_entry_exists(self):
        """Test that G2G entry exists in data.json"""
        self.assertIn("G2G", self.data, "G2G entry should exist in data.json")

    def test_g2g_has_regex_check(self):
        """Test that G2G entry has a regexCheck field (fix for Issue #1509)"""
        g2g_data = self.data.get("G2G", {})
        self.assertIn(
            "regexCheck",
            g2g_data,
            "G2G entry should have a 'regexCheck' field to prevent false positives"
        )

    def test_g2g_regex_rejects_hyphenated_username(self):
        """
        Test that the G2G regexCheck rejects 'jason-mayes' (the false positive from issue #1509).
        The username 'jason-mayes' contains a hyphen which should not be allowed.
        """
        g2g_data = self.data.get("G2G", {})
        regex_check = g2g_data.get("regexCheck")
        
        self.assertIsNotNone(
            regex_check,
            "G2G regexCheck must exist to prevent false positives"
        )
        
        # 'jason-mayes' should NOT match the regex (it caused the false positive)
        match = re.search(regex_check, "jason-mayes")
        self.assertIsNone(
            match,
            f"G2G regexCheck '{regex_check}' should NOT match 'jason-mayes' "
            f"(this was the false positive reported in Issue #1509)"
        )

    def test_g2g_regex_rejects_username_with_hyphen(self):
        """Test that G2G regexCheck rejects any username containing a hyphen."""
        g2g_data = self.data.get("G2G", {})
        regex_check = g2g_data.get("regexCheck")
        
        self.assertIsNotNone(
            regex_check,
            "G2G regexCheck must exist to prevent false positives"
        )
        
        hyphenated_usernames = ["jason-mayes", "test-user", "a-b", "foo-bar-baz"]
        for username in hyphenated_usernames:
            match = re.search(regex_check, username)
            self.assertIsNone(
                match,
                f"G2G regexCheck '{regex_check}' should NOT match '{username}' "
                f"(usernames with hyphens are not valid G2G usernames)"
            )

    def test_g2g_regex_accepts_valid_usernames(self):
        """Test that G2G regexCheck accepts valid usernames."""
        g2g_data = self.data.get("G2G", {})
        regex_check = g2g_data.get("regexCheck")
        
        self.assertIsNotNone(
            regex_check,
            "G2G regexCheck must exist"
        )
        
        # Valid usernames should match
        valid_usernames = ["user", "abc", "User123", "test"]
        for username in valid_usernames:
            match = re.search(regex_check, username)
            self.assertIsNotNone(
                match,
                f"G2G regexCheck '{regex_check}' should match valid username '{username}'"
            )

    def test_g2g_regex_rejects_long_username(self):
        """Test that G2G regexCheck rejects usernames that are too long (>12 chars)."""
        g2g_data = self.data.get("G2G", {})
        regex_check = g2g_data.get("regexCheck")
        
        self.assertIsNotNone(
            regex_check,
            "G2G regexCheck must exist"
        )
        
        # 'jason-mayes' is 11 characters with a hyphen - but hyphen makes it invalid
        # Also test a username longer than 12 chars
        long_username = "averylongusername123"  # > 12 chars
        match = re.search(regex_check, long_username)
        self.assertIsNone(
            match,
            f"G2G regexCheck '{regex_check}' should NOT match overly long username '{long_username}'"
        )

    def test_g2g_regex_is_correct_pattern(self):
        """Test that the G2G regexCheck is the expected pattern from the fix."""
        g2g_data = self.data.get("G2G", {})
        regex_check = g2g_data.get("regexCheck")
        
        self.assertIsNotNone(
            regex_check,
            "G2G regexCheck must exist"
        )
        
        # The fix specifies: ^[A-Za-z][A-Za-z0-9_]{2,11}$
        expected_regex = "^[A-Za-z][A-Za-z0-9_]{2,11}$"
        self.assertEqual(
            regex_check,
            expected_regex,
            f"G2G regexCheck should be '{expected_regex}' but got '{regex_check}'"
        )


if __name__ == "__main__":
    unittest.main()
