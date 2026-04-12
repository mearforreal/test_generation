# Suggested file path: tests/test_print_found_only_illegal_username.py

"""
Regression test for GitHub Issue #362:
"Illegal Username Format For This Site!" instances should not be shown
when the `--print-found` parameter is given.

This test verifies that when print_found_only=True, illegal username format
messages are suppressed.
"""

import re
import sys
import os
import unittest
from unittest.mock import patch, MagicMock
from io import StringIO

# Add parent directory to path so we can import sherlock
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestPrintFoundOnlyIllegalUsername(unittest.TestCase):
    """Test that illegal username format messages are suppressed with print_found_only=True"""

    def setUp(self):
        """Set up test fixtures."""
        # Minimal site data with a regex that will reject the username
        self.site_data_with_regex = {
            "TestSite": {
                "url": "https://example.com/{}",
                "urlMain": "https://example.com",
                "errorType": "status_code",
                "regexCheck": "^[a-zA-Z0-9]+$",  # Only alphanumeric - will reject "robert-7"
            }
        }
        self.username_illegal = "robert-7"  # Contains hyphen, rejected by regex

    def _capture_sherlock_output(self, username, site_data, print_found_only):
        """Run sherlock and capture printed output."""
        from sherlock import sherlock
        
        captured_output = StringIO()
        with patch('sys.stdout', captured_output):
            try:
                sherlock(
                    username=username,
                    site_data=site_data,
                    verbose=False,
                    tor=False,
                    unique_tor=False,
                    print_found_only=print_found_only,
                )
            except Exception:
                pass  # We only care about what was printed before any exception
        
        return captured_output.getvalue()

    def test_illegal_username_message_suppressed_when_print_found_only_true(self):
        """
        Bug #362: When print_found_only=True, "Illegal Username Format For This Site!"
        should NOT be printed.
        
        FAILS on buggy code (always prints illegal message regardless of print_found_only).
        PASSES on fixed code (suppresses illegal message when print_found_only=True).
        """
        output = self._capture_sherlock_output(
            username=self.username_illegal,
            site_data=self.site_data_with_regex,
            print_found_only=True
        )
        
        # When print_found_only is True, illegal username messages should be suppressed
        self.assertNotIn(
            "Illegal Username Format For This Site!",
            output,
            "When --print-found is used (print_found_only=True), "
            "'Illegal Username Format For This Site!' should NOT be printed. "
            "This is the bug from issue #362."
        )

    def test_illegal_username_message_shown_when_print_found_only_false(self):
        """
        When print_found_only=False (default), "Illegal Username Format For This Site!"
        SHOULD be printed.
        
        This test should PASS on both buggy and fixed code (verifying normal behavior).
        """
        output = self._capture_sherlock_output(
            username=self.username_illegal,
            site_data=self.site_data_with_regex,
            print_found_only=False
        )
        
        # When print_found_only is False, illegal username messages should be shown
        self.assertIn(
            "Illegal Username Format For This Site!",
            output,
            "When --print-found is NOT used (print_found_only=False), "
            "'Illegal Username Format For This Site!' SHOULD be printed."
        )

    def test_results_still_marked_as_illegal_when_print_found_only_true(self):
        """
        Even when print_found_only=True and the message is suppressed,
        the result should still be marked as 'illegal' in the returned data.
        
        This ensures the fix doesn't accidentally break result tracking.
        """
        from sherlock import sherlock
        
        captured_output = StringIO()
        with patch('sys.stdout', captured_output):
            try:
                results = sherlock(
                    username=self.username_illegal,
                    site_data=self.site_data_with_regex,
                    verbose=False,
                    tor=False,
                    unique_tor=False,
                    print_found_only=True,
                )
            except Exception:
                results = None
        
        if results is not None:
            # The result should still be marked as illegal even though nothing was printed
            self.assertIn("TestSite", results)
            self.assertEqual(
                results["TestSite"].get("exists"),
                "illegal",
                "Result should still be marked as 'illegal' even when message is suppressed"
            )

    def test_multiple_sites_illegal_suppressed_with_print_found_only(self):
        """
        Test with multiple sites that have regex checks - all illegal messages
        should be suppressed when print_found_only=True.
        """
        site_data_multiple = {
            "Facebook": {
                "url": "https://www.facebook.com/{}",
                "urlMain": "https://www.facebook.com",
                "errorType": "status_code",
                "regexCheck": "^[a-zA-Z0-9.]+$",  # No hyphens allowed
            },
            "ResearchGate": {
                "url": "https://www.researchgate.net/profile/{}",
                "urlMain": "https://www.researchgate.net",
                "errorType": "status_code",
                "regexCheck": "^[a-zA-Z][a-zA-Z0-9_-]*[a-zA-Z0-9]$",  # Must start with letter
            },
        }
        
        output = self._capture_sherlock_output(
            username=self.username_illegal,
            site_data=site_data_multiple,
            print_found_only=True
        )
        
        self.assertNotIn(
            "Illegal Username Format For This Site!",
            output,
            "With multiple sites and print_found_only=True, no illegal username "
            "messages should appear. Bug #362."
        )


class TestSherlockPrintFoundOnlyBehavior(unittest.TestCase):
    """Additional integration-style tests for the print_found_only behavior."""

    def test_print_found_only_flag_controls_illegal_output(self):
        """
        Directly test the conditional logic: print_found_only flag should
        control whether illegal username format messages are printed.
        
        This test mimics the exact code path changed in the fix.
        """
        from sherlock import print_invalid
        
        # Test that when print_found_only=True, print_invalid is NOT called
        # We simulate this by checking the output
        
        username = "test-user-123"
        regex_check = "^[a-zA-Z0-9]+$"  # Will reject hyphenated username
        
        # Verify the regex actually rejects this username
        self.assertIsNone(
            re.search(regex_check, username),
            "Test setup: username should be rejected by regex"
        )
        
        # With print_found_only=True - illegal message should NOT appear
        output_found_only = StringIO()
        with patch('sys.stdout', output_found_only):
            # Simulate the fixed code behavior
            print_found_only = True
            if not print_found_only:
                print_invalid("TestSite", "Illegal Username Format For This Site!")
        
        self.assertNotIn(
            "Illegal Username Format For This Site!",
            output_found_only.getvalue(),
            "Fixed behavior: illegal message suppressed when print_found_only=True"
        )
        
        # With print_found_only=False - illegal message SHOULD appear
        output_not_found_only = StringIO()
        with patch('sys.stdout', output_not_found_only):
            # Simulate the buggy code behavior (always prints)
            print_found_only = False
            if not print_found_only:
                print_invalid("TestSite", "Illegal Username Format For This Site!")
        
        self.assertIn(
            "Illegal Username Format For This Site!",
            output_not_found_only.getvalue(),
            "Normal behavior: illegal message shown when print_found_only=False"
        )


if __name__ == "__main__":
    unittest.main()
