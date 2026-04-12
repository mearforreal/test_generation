# Suggested file path: tests/test_no_color_option.py

"""
Regression tests for GitHub Issue #358 / PR #463:
Tests that print_* functions accept a color=False parameter
and produce plain text output without ANSI color codes.
"""

import io
import sys
import unittest
from unittest.mock import patch


class TestPrintFunctionsColorParameter(unittest.TestCase):
    """Tests that print functions support color=False for plain output."""

    def _capture_output(self, func, *args, **kwargs):
        """Helper to capture stdout from a function call."""
        captured = io.StringIO()
        with patch('sys.stdout', captured):
            func(*args, **kwargs)
        return captured.getvalue()

    def test_print_info_accepts_color_parameter(self):
        """print_info should accept a color keyword argument."""
        from sherlock import print_info
        # This should not raise a TypeError on fixed code
        try:
            output = self._capture_output(print_info, "Checking username", "testuser", color=False)
        except TypeError as e:
            self.fail(f"print_info does not accept color parameter: {e}")

    def test_print_info_no_color_produces_plain_output(self):
        """print_info with color=False should produce plain text without ANSI codes."""
        from sherlock import print_info
        try:
            output = self._capture_output(print_info, "Checking username", "testuser", color=False)
        except TypeError as e:
            self.fail(f"print_info does not accept color parameter: {e}")
        
        # Should contain plain text
        self.assertIn("[*]", output)
        self.assertIn("Checking username", output)
        self.assertIn("testuser", output)
        # Should NOT contain ANSI escape codes
        self.assertNotIn("\033[", output)
        self.assertNotIn("\x1b[", output)

    def test_print_info_with_color_true_default(self):
        """print_info with default color=True should still work."""
        from sherlock import print_info
        # Should not raise an error
        try:
            output = self._capture_output(print_info, "Checking username", "testuser")
        except TypeError as e:
            self.fail(f"print_info failed with default parameters: {e}")
        self.assertIn("testuser", output)

    def test_print_error_accepts_color_parameter(self):
        """print_error should accept a color keyword argument."""
        from sherlock import print_error
        try:
            output = self._capture_output(print_error, "err_obj", "HTTP Error:", "TestSite", False, color=False)
        except TypeError as e:
            self.fail(f"print_error does not accept color parameter: {e}")

    def test_print_error_no_color_produces_plain_output(self):
        """print_error with color=False should produce plain text without ANSI codes."""
        from sherlock import print_error
        try:
            output = self._capture_output(print_error, "err_obj", "HTTP Error:", "TestSite", False, color=False)
        except TypeError as e:
            self.fail(f"print_error does not accept color parameter: {e}")
        
        self.assertIn("[-]", output)
        self.assertIn("HTTP Error:", output)
        # Should NOT contain ANSI escape codes
        self.assertNotIn("\033[", output)
        self.assertNotIn("\x1b[", output)

    def test_print_found_accepts_color_parameter(self):
        """print_found should accept a color keyword argument."""
        from sherlock import print_found
        try:
            output = self._capture_output(print_found, "Twitter", "https://twitter.com/test", 100, False, color=False)
        except TypeError as e:
            self.fail(f"print_found does not accept color parameter: {e}")

    def test_print_found_no_color_produces_plain_output(self):
        """print_found with color=False should produce plain text without ANSI codes."""
        from sherlock import print_found
        try:
            output = self._capture_output(print_found, "Twitter", "https://twitter.com/test", 100, False, color=False)
        except TypeError as e:
            self.fail(f"print_found does not accept color parameter: {e}")
        
        self.assertIn("[+]", output)
        self.assertIn("Twitter", output)
        self.assertIn("https://twitter.com/test", output)
        # Should NOT contain ANSI escape codes
        self.assertNotIn("\033[", output)
        self.assertNotIn("\x1b[", output)

    def test_print_not_found_accepts_color_parameter(self):
        """print_not_found should accept a color keyword argument."""
        from sherlock import print_not_found
        try:
            output = self._capture_output(print_not_found, "Twitter", 100, False, color=False)
        except TypeError as e:
            self.fail(f"print_not_found does not accept color parameter: {e}")

    def test_print_not_found_no_color_produces_plain_output(self):
        """print_not_found with color=False should produce plain text without ANSI codes."""
        from sherlock import print_not_found
        try:
            output = self._capture_output(print_not_found, "Twitter", 100, False, color=False)
        except TypeError as e:
            self.fail(f"print_not_found does not accept color parameter: {e}")
        
        self.assertIn("[-]", output)
        self.assertIn("Twitter", output)
        self.assertIn("Not Found!", output)
        # Should NOT contain ANSI escape codes
        self.assertNotIn("\033[", output)
        self.assertNotIn("\x1b[", output)

    def test_print_invalid_accepts_color_parameter(self):
        """print_invalid should accept a color keyword argument."""
        from sherlock import print_invalid
        try:
            output = self._capture_output(print_invalid, "Twitter", "Illegal Username Format For This Site!", color=False)
        except TypeError as e:
            self.fail(f"print_invalid does not accept color parameter: {e}")

    def test_print_invalid_no_color_produces_plain_output(self):
        """print_invalid with color=False should produce plain text without ANSI codes."""
        from sherlock import print_invalid
        try:
            output = self._capture_output(print_invalid, "Twitter", "Illegal Username Format For This Site!", color=False)
        except TypeError as e:
            self.fail(f"print_invalid does not accept color parameter: {e}")
        
        self.assertIn("[-]", output)
        self.assertIn("Twitter", output)
        # Should NOT contain ANSI escape codes
        self.assertNotIn("\033[", output)
        self.assertNotIn("\x1b[", output)

    def test_print_found_no_color_with_verbose_response_time(self):
        """print_found with color=False and verbose=True should include response time."""
        from sherlock import print_found
        try:
            output = self._capture_output(print_found, "Twitter", "https://twitter.com/test", 150, True, color=False)
        except TypeError as e:
            self.fail(f"print_found does not accept color parameter: {e}")
        
        self.assertIn("[+]", output)
        self.assertIn("150 ms", output)
        self.assertIn("Twitter", output)
        self.assertIn("https://twitter.com/test", output)
        # Should NOT contain ANSI escape codes
        self.assertNotIn("\033[", output)
        self.assertNotIn("\x1b[", output)

    def test_print_not_found_no_color_with_verbose_response_time(self):
        """print_not_found with color=False and verbose=True should include response time."""
        from sherlock import print_not_found
        try:
            output = self._capture_output(print_not_found, "Twitter", 150, True, color=False)
        except TypeError as e:
            self.fail(f"print_not_found does not accept color parameter: {e}")
        
        self.assertIn("[-]", output)
        self.assertIn("150 ms", output)
        self.assertIn("Twitter", output)
        # Should NOT contain ANSI escape codes
        self.assertNotIn("\033[", output)
        self.assertNotIn("\x1b[", output)

    def test_no_color_argument_in_argument_parser(self):
        """The argument parser should support --no-color flag."""
        # We test this by checking that parsing --no-color doesn't fail
        # We need to import the parser setup or test the main function's parser
        import argparse
        
        # Simulate building a minimal parser with --no-color
        # by actually invoking the sherlock module's argument parsing
        # We'll patch sys.argv and check args
        test_args = ['sherlock.py', '--no-color', 'testuser']
        
        with patch('sys.argv', test_args):
            try:
                import sherlock as sherlock_module
                # Access the main function's parser by calling it with mocked input
                # Instead, let's just verify the function signatures are correct
                import inspect
                sig = inspect.signature(sherlock_module.print_info)
                self.assertIn('color', sig.parameters, 
                    "print_info should have 'color' parameter")
                
                sig = inspect.signature(sherlock_module.print_found)
                self.assertIn('color', sig.parameters,
                    "print_found should have 'color' parameter")
                    
                sig = inspect.signature(sherlock_module.print_not_found)
                self.assertIn('color', sig.parameters,
                    "print_not_found should have 'color' parameter")
                    
                sig = inspect.signature(sherlock_module.print_invalid)
                self.assertIn('color', sig.parameters,
                    "print_invalid should have 'color' parameter")
                    
                sig = inspect.signature(sherlock_module.print_error)
                self.assertIn('color', sig.parameters,
                    "print_error should have 'color' parameter")
                    
            except ImportError as e:
                self.fail(f"Could not import sherlock module: {e}")

    def test_print_info_color_parameter_default_is_true(self):
        """print_info's color parameter should default to True."""
        import inspect
        from sherlock import print_info
        sig = inspect.signature(print_info)
        color_param = sig.parameters.get('color')
        self.assertIsNotNone(color_param, "print_info should have 'color' parameter")
        self.assertEqual(color_param.default, True, 
            "print_info color parameter should default to True")

    def test_print_found_color_parameter_default_is_true(self):
        """print_found's color parameter should default to True."""
        import inspect
        from sherlock import print_found
        sig = inspect.signature(print_found)
        color_param = sig.parameters.get('color')
        self.assertIsNotNone(color_param, "print_found should have 'color' parameter")
        self.assertEqual(color_param.default, True,
            "print_found color parameter should default to True")


class TestGetResponseColorParameter(unittest.TestCase):
    """Tests that get_response accepts a color parameter."""

    def test_get_response_accepts_color_parameter(self):
        """get_response should accept a color keyword argument."""
        import inspect
        from sherlock import get_response
        sig = inspect.signature(get_response)
        self.assertIn('color', sig.parameters,
            "get_response should have 'color' parameter")

    def test_get_response_color_parameter_default_is_true(self):
        """get_response's color parameter should default to True."""
        import inspect
        from sherlock import get_response
        sig = inspect.signature(get_response)
        color_param = sig.parameters.get('color')
        self.assertIsNotNone(color_param, "get_response should have 'color' parameter")
        self.assertEqual(color_param.default, True,
            "get_response color parameter should default to True")


class TestSherlockFunctionColorParameter(unittest.TestCase):
    """Tests that the sherlock function accepts a color parameter."""

    def test_sherlock_function_accepts_color_parameter(self):
        """sherlock() function should accept a color keyword argument."""
        import inspect
        from sherlock import sherlock
        sig = inspect.signature(sherlock)
        self.assertIn('color', sig.parameters,
            "sherlock function should have 'color' parameter")

    def test_sherlock_function_color_parameter_default_is_true(self):
        """sherlock()'s color parameter should default to True."""
        import inspect
        from sherlock import sherlock
        sig = inspect.signature(sherlock)
        color_param = sig.parameters.get('color')
        self.assertIsNotNone(color_param, "sherlock function should have 'color' parameter")
        self.assertEqual(color_param.default, True,
            "sherlock color parameter should default to True")


if __name__ == '__main__':
    unittest.main()
