# Suggested file path: tests/test_multiple_usernames.py

"""
Regression tests for GitHub Issue #1284 - Check multiple similar usernames
Tests that CheckForParameter and MultipleUsernames functions exist and work correctly,
and that the {?} parameter expansion feature is implemented.
"""

import sys
import os
import unittest

# Add sherlock directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'sherlock'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class TestCheckForParameter(unittest.TestCase):
    """Tests for the CheckForParameter function added in PR #1298"""

    def test_check_for_parameter_function_exists(self):
        """Test that CheckForParameter function exists in sherlock module"""
        try:
            from sherlock.sherlock import CheckForParameter
        except ImportError:
            try:
                # Try alternative import path
                sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'sherlock'))
                from sherlock import CheckForParameter
            except ImportError as e:
                self.fail(f"CheckForParameter function does not exist: {e}")

    def test_check_for_parameter_returns_true_when_placeholder_present(self):
        """Test that CheckForParameter returns True when {?} is in username"""
        try:
            from sherlock.sherlock import CheckForParameter
        except ImportError:
            from sherlock import CheckForParameter

        self.assertTrue(CheckForParameter("user{?}name"),
                        "CheckForParameter should return True when {?} is present")

    def test_check_for_parameter_returns_false_when_placeholder_absent(self):
        """Test that CheckForParameter returns False when {?} is not in username"""
        try:
            from sherlock.sherlock import CheckForParameter
        except ImportError:
            from sherlock import CheckForParameter

        self.assertFalse(CheckForParameter("username"),
                         "CheckForParameter should return False when {?} is not present")

    def test_check_for_parameter_returns_false_for_empty_string(self):
        """Test that CheckForParameter returns False for empty string"""
        try:
            from sherlock.sherlock import CheckForParameter
        except ImportError:
            from sherlock import CheckForParameter

        self.assertFalse(CheckForParameter(""),
                         "CheckForParameter should return False for empty string")

    def test_check_for_parameter_returns_true_for_only_placeholder(self):
        """Test that CheckForParameter returns True when username is just {?}"""
        try:
            from sherlock.sherlock import CheckForParameter
        except ImportError:
            from sherlock import CheckForParameter

        self.assertTrue(CheckForParameter("{?}"),
                        "CheckForParameter should return True for just {?}")


class TestMultipleUsernames(unittest.TestCase):
    """Tests for the MultipleUsernames function added in PR #1298"""

    def test_multiple_usernames_function_exists(self):
        """Test that MultipleUsernames function exists in sherlock module"""
        try:
            from sherlock.sherlock import MultipleUsernames
        except ImportError:
            try:
                from sherlock import MultipleUsernames
            except ImportError as e:
                self.fail(f"MultipleUsernames function does not exist: {e}")

    def test_multiple_usernames_returns_list(self):
        """Test that MultipleUsernames returns a list"""
        try:
            from sherlock.sherlock import MultipleUsernames
        except ImportError:
            from sherlock import MultipleUsernames

        result = MultipleUsernames("user{?}name")
        self.assertIsInstance(result, list,
                              "MultipleUsernames should return a list")

    def test_multiple_usernames_replaces_with_underscore(self):
        """Test that MultipleUsernames generates username with underscore"""
        try:
            from sherlock.sherlock import MultipleUsernames
        except ImportError:
            from sherlock import MultipleUsernames

        result = MultipleUsernames("user{?}name")
        self.assertIn("user_name", result,
                      "MultipleUsernames should include username with underscore")

    def test_multiple_usernames_replaces_with_dash(self):
        """Test that MultipleUsernames generates username with dash"""
        try:
            from sherlock.sherlock import MultipleUsernames
        except ImportError:
            from sherlock import MultipleUsernames

        result = MultipleUsernames("user{?}name")
        self.assertIn("user-name", result,
                      "MultipleUsernames should include username with dash")

    def test_multiple_usernames_replaces_with_dot(self):
        """Test that MultipleUsernames generates username with dot"""
        try:
            from sherlock.sherlock import MultipleUsernames
        except ImportError:
            from sherlock import MultipleUsernames

        result = MultipleUsernames("user{?}name")
        self.assertIn("user.name", result,
                      "MultipleUsernames should include username with dot")

    def test_multiple_usernames_returns_three_variants(self):
        """Test that MultipleUsernames returns at least 3 username variants"""
        try:
            from sherlock.sherlock import MultipleUsernames
        except ImportError:
            from sherlock import MultipleUsernames

        result = MultipleUsernames("user{?}name")
        self.assertGreaterEqual(len(result), 3,
                                "MultipleUsernames should return at least 3 variants")

    def test_multiple_usernames_all_variants_have_placeholder_replaced(self):
        """Test that all variants returned by MultipleUsernames have {?} replaced"""
        try:
            from sherlock.sherlock import MultipleUsernames
        except ImportError:
            from sherlock import MultipleUsernames

        result = MultipleUsernames("user{?}name")
        for username in result:
            self.assertNotIn("{?}", username,
                             f"Username '{username}' still contains {{?}} placeholder")

    def test_checksymbols_contains_required_symbols(self):
        """Test that the checksymbols list contains the required symbols"""
        try:
            from sherlock.sherlock import checksymbols
        except ImportError:
            try:
                from sherlock import checksymbols
            except ImportError as e:
                self.fail(f"checksymbols variable does not exist: {e}")

        self.assertIn("_", checksymbols, "checksymbols should contain underscore '_'")
        self.assertIn("-", checksymbols, "checksymbols should contain dash '-'")
        self.assertIn(".", checksymbols, "checksymbols should contain dot '.'")


class TestQueryNotifyPrintFinish(unittest.TestCase):
    """Tests for the finish method added to QueryNotifyPrint in PR #1298"""

    def test_query_notify_print_has_finish_with_message_param(self):
        """Test that QueryNotifyPrint.finish accepts a message parameter"""
        try:
            from sherlock.notify import QueryNotifyPrint
        except ImportError:
            try:
                from notify import QueryNotifyPrint
            except ImportError as e:
                self.fail(f"Could not import QueryNotifyPrint: {e}")

        # Check that finish method exists and accepts a message parameter
        import inspect
        try:
            notify = QueryNotifyPrint()
        except Exception:
            # If constructor requires args, try with None
            notify = QueryNotifyPrint(result=None)

        self.assertTrue(hasattr(notify, 'finish'),
                        "QueryNotifyPrint should have a finish method")

        sig = inspect.signature(notify.finish)
        params = list(sig.parameters.keys())
        # Should have 'message' parameter (besides 'self')
        self.assertIn('message', params,
                      "QueryNotifyPrint.finish should accept a 'message' parameter")

    def test_query_notify_print_finish_has_non_none_default(self):
        """Test that QueryNotifyPrint.finish has a non-None default message"""
        try:
            from sherlock.notify import QueryNotifyPrint
        except ImportError:
            try:
                from notify import QueryNotifyPrint
            except ImportError as e:
                self.fail(f"Could not import QueryNotifyPrint: {e}")

        import inspect
        try:
            notify = QueryNotifyPrint()
        except Exception:
            notify = QueryNotifyPrint(result=None)

        sig = inspect.signature(notify.finish)
        params = sig.parameters

        if 'message' in params:
            default = params['message'].default
            # In the fixed version, the default should be a meaningful string
            # not None (the buggy base class has None, but QueryNotifyPrint should override)
            # The fix adds a finish method with message="The processing has been finished."
            self.assertIsNotNone(default,
                                 "QueryNotifyPrint.finish 'message' default should not be None")
            self.assertIsInstance(default, str,
                                  "QueryNotifyPrint.finish 'message' default should be a string")


class TestIntegrationMultipleUsernames(unittest.TestCase):
    """Integration tests for the multiple username checking feature"""

    def test_check_for_parameter_and_multiple_usernames_integration(self):
        """Test that CheckForParameter and MultipleUsernames work together correctly"""
        try:
            from sherlock.sherlock import CheckForParameter, MultipleUsernames
        except ImportError:
            from sherlock import CheckForParameter, MultipleUsernames

        username = "john{?}doe"

        # Should detect the parameter
        self.assertTrue(CheckForParameter(username))

        # Should generate multiple usernames
        variants = MultipleUsernames(username)

        # All expected variants should be present
        expected = ["john_doe", "john-doe", "john.doe"]
        for expected_username in expected:
            self.assertIn(expected_username, variants,
                          f"Expected '{expected_username}' in MultipleUsernames output")

    def test_regular_username_without_placeholder(self):
        """Test that regular usernames without {?} are handled correctly"""
        try:
            from sherlock.sherlock import CheckForParameter
        except ImportError:
            from sherlock import CheckForParameter

        regular_usernames = ["johndoe", "john_doe", "john-doe", "john.doe"]
        for username in regular_usernames:
            self.assertFalse(CheckForParameter(username),
                             f"CheckForParameter should return False for '{username}'")


if __name__ == '__main__':
    unittest.main()
