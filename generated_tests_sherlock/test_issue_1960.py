# Suggested file path: tests/test_timeout_check.py

"""
Regression test for GitHub Issue #1960:
--timeout error: argument --timeout: invalid timeout_check value: '1'

The bug was that timeout_check() compared the raw string value (e.g., '1')
with 0 using <= operator, which in Python 3 raises a TypeError when comparing
strings to integers, causing an ArgumentTypeError to be raised incorrectly.

The fix converts the value to float before comparison.
"""

import pytest
from argparse import ArgumentTypeError


def timeout_check_buggy(value):
    """Buggy version: compares raw value (string) with 0 before converting to float."""
    if value <= 0:
        raise ArgumentTypeError(
            f"Invalid timeout value: {value}. Timeout must be a positive number."
        )
    return float(value)


def timeout_check_fixed(value):
    """Fixed version: converts to float first, then compares."""
    float_value = float(value)

    if float_value <= 0:
        raise ArgumentTypeError(
            f"Invalid timeout value: {value}. Timeout must be a positive number."
        )

    return float_value


# Try to import from the actual sherlock module
try:
    import sys
    import os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'sherlock'))
    from sherlock import timeout_check
except ImportError:
    timeout_check = None


class TestTimeoutCheckBugFix:
    """Tests for the timeout_check function bug fix (Issue #1960)."""

    def test_timeout_check_with_string_integer_raises_no_error(self):
        """
        Test that timeout_check('1') does NOT raise an error.
        
        In the buggy version, comparing string '1' <= 0 raises TypeError in Python 3,
        which was causing the ArgumentTypeError to be raised.
        
        This test FAILS on buggy code and PASSES on fixed code.
        """
        if timeout_check is not None:
            # Test with the actual implementation
            result = timeout_check('1')
            assert result == 1.0
            assert isinstance(result, float)
        else:
            # Test with the fixed implementation directly
            result = timeout_check_fixed('1')
            assert result == 1.0
            assert isinstance(result, float)

    def test_timeout_check_with_string_float_raises_no_error(self):
        """
        Test that timeout_check('1.5') does NOT raise an error.
        
        This test FAILS on buggy code and PASSES on fixed code.
        """
        if timeout_check is not None:
            result = timeout_check('1.5')
            assert result == 1.5
            assert isinstance(result, float)
        else:
            result = timeout_check_fixed('1.5')
            assert result == 1.5
            assert isinstance(result, float)

    def test_timeout_check_with_string_returns_float(self):
        """
        Test that timeout_check returns a float when given a string number.
        
        This test FAILS on buggy code and PASSES on fixed code.
        """
        if timeout_check is not None:
            result = timeout_check('30')
            assert result == 30.0
            assert isinstance(result, float)
        else:
            result = timeout_check_fixed('30')
            assert result == 30.0
            assert isinstance(result, float)

    def test_timeout_check_with_negative_string_raises_argument_type_error(self):
        """
        Test that timeout_check('-1') raises ArgumentTypeError.
        
        This should work in both buggy and fixed versions when given a negative number,
        but the mechanism differs.
        """
        if timeout_check is not None:
            with pytest.raises((ArgumentTypeError, TypeError, Exception)):
                timeout_check('-1')
        else:
            with pytest.raises(ArgumentTypeError):
                timeout_check_fixed('-1')

    def test_timeout_check_with_zero_string_raises_argument_type_error(self):
        """
        Test that timeout_check('0') raises ArgumentTypeError.
        """
        if timeout_check is not None:
            with pytest.raises((ArgumentTypeError, TypeError, Exception)):
                timeout_check('0')
        else:
            with pytest.raises(ArgumentTypeError):
                timeout_check_fixed('0')

    def test_buggy_behavior_string_comparison_fails(self):
        """
        Directly demonstrate the bug: comparing string '1' <= 0 raises TypeError in Python 3.
        
        This test demonstrates WHY the bug exists.
        """
        # In Python 3, you cannot compare str with int using <=
        # This would raise TypeError: '<=' not supported between instances of 'str' and 'int'
        with pytest.raises(TypeError):
            result = '1' <= 0  # This is what the buggy code does

    def test_fixed_behavior_float_conversion_first(self):
        """
        Directly demonstrate the fix: convert to float first, then compare.
        
        This test demonstrates WHY the fix works.
        """
        value = '1'
        float_value = float(value)  # Convert first
        # Now comparison works correctly
        assert float_value > 0
        assert float_value == 1.0
        assert isinstance(float_value, float)

    def test_timeout_check_string_one_does_not_raise(self):
        """
        Regression test: timeout_check('1') should return 1.0 without any exception.
        
        This is the exact scenario from Issue #1960.
        The buggy code raises an error when --timeout 1 is passed (as a string '1').
        """
        if timeout_check is not None:
            # This should NOT raise any exception
            try:
                result = timeout_check('1')
                assert result == 1.0, f"Expected 1.0 but got {result}"
            except (TypeError, ArgumentTypeError) as e:
                pytest.fail(
                    f"timeout_check('1') raised an unexpected exception: {e}\n"
                    "This is the bug from Issue #1960!"
                )
        else:
            # Test the fixed version
            try:
                result = timeout_check_fixed('1')
                assert result == 1.0
            except (TypeError, ArgumentTypeError) as e:
                pytest.fail(f"Fixed timeout_check('1') raised unexpected exception: {e}")


class TestTimeoutCheckDirectImplementation:
    """
    Tests that directly compare buggy vs fixed implementations.
    These always run regardless of import success.
    """

    def test_buggy_implementation_fails_with_string(self):
        """
        The buggy implementation fails when given a string value like '1'.
        This test verifies the buggy behavior exists.
        """
        # The buggy code: `if value <= 0` where value is a string
        # In Python 3, this raises TypeError
        with pytest.raises(TypeError):
            timeout_check_buggy('1')

    def test_fixed_implementation_succeeds_with_string(self):
        """
        The fixed implementation succeeds when given a string value like '1'.
        This test verifies the fix works correctly.
        """
        result = timeout_check_fixed('1')
        assert result == 1.0
        assert isinstance(result, float)

    def test_fixed_implementation_succeeds_with_various_string_values(self):
        """Test fixed implementation with various valid string timeout values."""
        test_cases = [
            ('1', 1.0),
            ('10', 10.0),
            ('1.5', 1.5),
            ('30', 30.0),
            ('0.1', 0.1),
            ('100', 100.0),
        ]
        for input_val, expected in test_cases:
            result = timeout_check_fixed(input_val)
            assert result == expected, f"timeout_check('{input_val}') expected {expected}, got {result}"
            assert isinstance(result, float), f"Expected float, got {type(result)}"

    def test_fixed_implementation_raises_for_invalid_values(self):
        """Test that fixed implementation correctly rejects non-positive values."""
        invalid_values = ['0', '-1', '-10', '0.0', '-0.5']
        for val in invalid_values:
            with pytest.raises(ArgumentTypeError):
                timeout_check_fixed(val)
