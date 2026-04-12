# Suggested file path: tests/test_issue_1968_username_argument_help.py

"""
Regression test for GitHub Issue #1968:
'Trouble with the "{%}" argument'

The bug: The help text for USERNAMES argument incorrectly documented
{%} as the special string for checking similar usernames.
The fix: Changed {%} to {?} in both sherlock.py and README.md.

This test verifies that:
1. The argument parser help text uses {?} not {%}
2. The README.md uses {?} not {%}
"""

import os
import sys
import unittest
from argparse import ArgumentParser, RawDescriptionHelpFormatter
from io import StringIO


class TestUsernameArgumentHelpText(unittest.TestCase):
    """Tests that the USERNAMES argument help text uses {?} instead of {%}"""

    def _get_sherlock_parser(self):
        """Import and build the argument parser from sherlock module."""
        # Add sherlock directory to path if needed
        sherlock_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'sherlock')
        if sherlock_dir not in sys.path:
            sys.path.insert(0, sherlock_dir)
        
        # We need to read the source file to check the help string
        # since importing sherlock.py would trigger main() execution
        return self._read_sherlock_source()

    def _read_sherlock_source(self):
        """Read the sherlock.py source file content."""
        # Try different possible locations
        possible_paths = [
            os.path.join(os.path.dirname(os.path.dirname(__file__)), 'sherlock', 'sherlock.py'),
            os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'sherlock.py'),
            os.path.join(os.path.dirname(__file__), 'sherlock.py'),
            'sherlock/sherlock.py',
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    return f.read()
        
        raise FileNotFoundError("Could not find sherlock.py")

    def test_username_argument_help_uses_question_mark_not_percent(self):
        """
        Test that the USERNAMES argument help text uses {?} instead of {%}.
        
        Bug: help text said 'using {%}' 
        Fix: help text should say 'using {?}'
        """
        source = self._read_sherlock_source()
        
        # The fixed version should contain {?} in the help text
        self.assertIn(
            '{?}',
            source,
            "sherlock.py should contain '{?}' as the special username pattern"
        )

    def test_username_argument_help_does_not_use_percent_syntax(self):
        """
        Test that the USERNAMES argument help text does NOT use {%} or {%%}.
        
        Bug: help text said 'using {%%}' (which renders as {%})
        Fix: help text should say 'using {?}'
        """
        source = self._read_sherlock_source()
        
        # The buggy version contained {%%} in the help string (which renders as {%})
        # The fixed version should NOT contain this
        self.assertNotIn(
            '{%%}',
            source,
            "sherlock.py should NOT contain '{%%}' - this was the bug. Should use '{?}' instead."
        )

    def test_readme_uses_question_mark_not_percent(self):
        """
        Test that README.md uses {?} instead of {%} for the username pattern.
        
        Bug: README.md said 'using {%}'
        Fix: README.md should say 'using {?}'
        """
        # Try to find README.md
        possible_paths = [
            os.path.join(os.path.dirname(os.path.dirname(__file__)), 'README.md'),
            os.path.join(os.path.dirname(__file__), '..', 'README.md'),
            'README.md',
        ]
        
        readme_content = None
        for path in possible_paths:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    readme_content = f.read()
                break
        
        if readme_content is None:
            self.skipTest("README.md not found")
        
        # The fixed version should contain {?} in the README
        self.assertIn(
            '{?}',
            readme_content,
            "README.md should contain '{?}' as the special username pattern"
        )
        
        # The buggy version contained {%} in the README
        # Check the specific documentation line
        self.assertNotIn(
            'using {%}',
            readme_content,
            "README.md should NOT contain 'using {%}' - this was the bug. Should use '{?}' instead."
        )

    def test_argument_parser_help_output_contains_question_mark(self):
        """
        Test that when the argument parser is constructed, the help for
        USERNAMES uses {?} and not {%}.
        
        This tests the actual argument parser behavior.
        """
        # Build a minimal parser that mirrors what sherlock.py does
        # We check the source to determine which string is used
        source = self._read_sherlock_source()
        
        # Extract the help string for USERNAMES from the source
        # The buggy version has: help="...{%%}..."
        # The fixed version has: help="...{?}..."
        
        import re
        
        # Look for the USERNAMES help string pattern in the source
        # Match the help argument in the add_argument call for USERNAMES
        pattern = r'help="One or more usernames to check with social networks\.[^"]*"'
        matches = re.findall(pattern, source)
        
        self.assertTrue(
            len(matches) > 0,
            "Could not find the USERNAMES help string in sherlock.py"
        )
        
        help_string = matches[0]
        
        # The help string should contain {?} not {%%} or {%}
        self.assertIn(
            '{?}',
            help_string,
            f"USERNAMES help string should contain '{{?}}' but got: {help_string}"
        )
        
        self.assertNotIn(
            '{%%}',
            help_string,
            f"USERNAMES help string should NOT contain '{{%%}}' (the bug). Got: {help_string}"
        )


class TestUsernamePatternFunctionality(unittest.TestCase):
    """Tests that the {?} pattern is correctly recognized in sherlock code."""

    def _read_sherlock_source(self):
        """Read the sherlock.py source file content."""
        possible_paths = [
            os.path.join(os.path.dirname(os.path.dirname(__file__)), 'sherlock', 'sherlock.py'),
            os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'sherlock.py'),
            os.path.join(os.path.dirname(__file__), 'sherlock.py'),
            'sherlock/sherlock.py',
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    return f.read()
        
        raise FileNotFoundError("Could not find sherlock.py")

    def test_question_mark_pattern_mentioned_in_code(self):
        """
        Verify the {?} pattern (not {%}) is what's documented in the code.
        """
        source = self._read_sherlock_source()
        
        # Count occurrences
        count_correct = source.count('{?}')
        count_buggy_double_percent = source.count('{%%}')
        
        # After fix: {?} should appear, {%%} should not
        self.assertGreater(
            count_correct,
            0,
            f"Expected '{{?}}' to appear in sherlock.py but found {count_correct} occurrences"
        )
        
        self.assertEqual(
            count_buggy_double_percent,
            0,
            f"Found {count_buggy_double_percent} occurrences of '{{%%}}' in sherlock.py - "
            f"this is the bug from issue #1968. Should use '{{?}}' instead."
        )


if __name__ == '__main__':
    unittest.main()
