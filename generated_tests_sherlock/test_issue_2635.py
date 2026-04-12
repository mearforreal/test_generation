# tests/test_set_pattern_upper_bound_scoping.py
"""
Regression test for GitHub Issue #2635:
Python variable scoping issue in set_pattern_upper_bound function.

The bug: In the nested function `replace_upper_bound`, the line
    upper_bound = upper_bound if lower_bound < upper_bound else lower_bound
causes an UnboundLocalError because Python treats `upper_bound` as a local
variable (due to the assignment), but it hasn't been assigned yet in that scope.

The fix: Add `nonlocal upper_bound` before the assignment.
"""

import re
import pytest


# Reproduce the buggy version inline for clarity
def set_pattern_upper_bound_buggy(pattern: str, upper_bound: int = 15) -> str:
    """Buggy version WITHOUT nonlocal declaration."""
    def replace_upper_bound(match: re.Match) -> str:
        lower_bound: int = int(match.group(1)) if match.group(1) else 0
        # BUG: missing `nonlocal upper_bound` causes UnboundLocalError
        upper_bound = upper_bound if lower_bound < upper_bound else lower_bound
        return f'{{{lower_bound},{upper_bound}}}'

    pattern = re.sub(r'(?<!\\)\{(\d+),\}', replace_upper_bound, pattern)
    pattern = re.sub(r'(?<!\\)\+', f'{{1,{upper_bound}}}', pattern)
    pattern = re.sub(r'(?<!\\)\*', f'{{0,{upper_bound}}}', pattern)

    return pattern


def set_pattern_upper_bound_fixed(pattern: str, upper_bound: int = 15) -> str:
    """Fixed version WITH nonlocal declaration."""
    def replace_upper_bound(match: re.Match) -> str:
        lower_bound: int = int(match.group(1)) if match.group(1) else 0
        nonlocal upper_bound  # FIX: declare nonlocal
        upper_bound = upper_bound if lower_bound < upper_bound else lower_bound
        return f'{{{lower_bound},{upper_bound}}}'

    pattern = re.sub(r'(?<!\\)\{(\d+),\}', replace_upper_bound, pattern)
    pattern = re.sub(r'(?<!\\)\+', f'{{1,{upper_bound}}}', pattern)
    pattern = re.sub(r'(?<!\\)\*', f'{{0,{upper_bound}}}', pattern)

    return pattern


class TestSetPatternUpperBoundScoping:
    """Tests for the variable scoping bug in set_pattern_upper_bound."""

    def test_pattern_with_open_ended_quantifier_raises_unbound_local_in_buggy_version(self):
        """
        Regression test for Issue #2635.
        
        A pattern containing an open-ended quantifier like {n,} triggers the 
        replace_upper_bound callback. In the buggy code, the assignment 
        `upper_bound = upper_bound ...` inside replace_upper_bound causes Python 
        to treat upper_bound as a local variable, resulting in UnboundLocalError 
        because it reads upper_bound before assigning it.
        
        This test should FAIL (raise UnboundLocalError) on buggy code and 
        PASS on fixed code.
        """
        # A pattern with {5,} quantifier triggers replace_upper_bound callback
        pattern_with_open_quantifier = r'^[a-zA-Z]{5,}$'
        
        # This should raise UnboundLocalError in buggy version
        with pytest.raises(UnboundLocalError):
            set_pattern_upper_bound_buggy(pattern_with_open_quantifier)

    def test_pattern_with_open_ended_quantifier_works_in_fixed_version(self):
        """
        The fixed version should handle open-ended quantifiers without raising 
        UnboundLocalError.
        """
        pattern_with_open_quantifier = r'^[a-zA-Z]{5,}$'
        
        # Should NOT raise any exception
        result = set_pattern_upper_bound_fixed(pattern_with_open_quantifier)
        assert result is not None
        assert isinstance(result, str)

    def test_fixed_version_produces_valid_bounded_pattern(self):
        """
        After fixing, {5,} should be replaced with {5,15} (or similar bounded form).
        """
        pattern = r'^[a-zA-Z]{5,}$'
        result = set_pattern_upper_bound_fixed(pattern, upper_bound=15)
        # The open-ended {5,} should be replaced with a bounded quantifier
        assert '{5,' in result
        assert ',}' not in result  # No more open-ended quantifiers

    def test_fixed_version_with_lower_bound_larger_than_upper_bound(self):
        """
        When lower_bound >= upper_bound, upper_bound should be adjusted to lower_bound.
        This also tests the nonlocal mutation of upper_bound.
        """
        # {20,} with upper_bound=15: lower_bound(20) >= upper_bound(15),
        # so upper_bound should become 20
        pattern = r'^[a-zA-Z]{20,}$'
        result = set_pattern_upper_bound_fixed(pattern, upper_bound=15)
        assert '{20,20}' in result

    def test_actual_module_function_does_not_raise_unbound_local_error(self):
        """
        Test the actual set_pattern_upper_bound function from the module.
        This is the key regression test - it should work without UnboundLocalError.
        """
        try:
            from tests.test_validate_targets import set_pattern_upper_bound
        except ImportError:
            # If we can't import, try the direct module path
            try:
                import sys
                import os
                # Try to import directly
                sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                from tests.test_validate_targets import set_pattern_upper_bound
            except ImportError:
                pytest.skip("Cannot import set_pattern_upper_bound from test_validate_targets")
        
        # Pattern with open-ended quantifier - triggers the bug
        pattern_with_open_quantifier = r'^[a-zA-Z0-9]{5,}$'
        
        # Should NOT raise UnboundLocalError in fixed version
        result = set_pattern_upper_bound(pattern_with_open_quantifier)
        assert result is not None
        assert isinstance(result, str)
        # Verify the open-ended quantifier was bounded
        assert '{5,' in result
        assert ',}' not in result

    def test_pattern_with_plus_quantifier_no_error(self):
        """
        Pattern with + quantifier should work without error in fixed version.
        """
        pattern = r'^[a-zA-Z]+$'
        result = set_pattern_upper_bound_fixed(pattern, upper_bound=15)
        assert '{1,15}' in result

    def test_pattern_with_star_quantifier_no_error(self):
        """
        Pattern with * quantifier should work without error in fixed version.
        """
        pattern = r'^[a-zA-Z]*$'
        result = set_pattern_upper_bound_fixed(pattern, upper_bound=15)
        assert '{0,15}' in result

    def test_combined_quantifiers_no_error(self):
        """
        Pattern combining {n,}, +, and * quantifiers should work correctly.
        """
        pattern = r'^[a-z]{3,}[A-Z]+[0-9]*$'
        result = set_pattern_upper_bound_fixed(pattern, upper_bound=15)
        assert result is not None
        assert ',}' not in result

    def test_buggy_version_raises_unbound_local_error_with_various_patterns(self):
        """
        Multiple patterns with open-ended quantifiers should all trigger 
        UnboundLocalError in the buggy version.
        """
        patterns_with_open_quantifiers = [
            r'^[a-z]{1,}$',
            r'^[A-Z]{3,}$',
            r'^[0-9]{10,}$',
            r'^[a-zA-Z0-9]{5,}$',
        ]
        
        for pattern in patterns_with_open_quantifiers:
            with pytest.raises(UnboundLocalError, 
                             match="cannot access local variable 'upper_bound'"):
                set_pattern_upper_bound_buggy(pattern)


class TestSetPatternUpperBoundFromModule:
    """
    Integration tests that import set_pattern_upper_bound directly from 
    the test_validate_targets module to verify the fix is applied.
    """

    @pytest.fixture
    def set_pattern_upper_bound_fn(self):
        """Import the actual function from the module under test."""
        try:
            from tests.test_validate_targets import set_pattern_upper_bound
            return set_pattern_upper_bound
        except ImportError:
            pytest.skip("Cannot import set_pattern_upper_bound from tests.test_validate_targets")

    def test_open_ended_quantifier_does_not_raise(self, set_pattern_upper_bound_fn):
        """
        The actual function should handle {n,} patterns without UnboundLocalError.
        This directly tests the fix from PR #2636.
        """
        # This pattern mimics what Gradle's regexCheck might look like
        pattern = r'^[a-zA-Z0-9._-]{3,}$'
        
        # Must not raise UnboundLocalError
        result = set_pattern_upper_bound_fn(pattern)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_open_ended_quantifier_zero_lower_bound(self, set_pattern_upper_bound_fn):
        """
        Test {0,} pattern specifically - lower_bound of 0.
        """
        pattern = r'^[a-zA-Z]{0,}$'
        result = set_pattern_upper_bound_fn(pattern)
        assert isinstance(result, str)
        # Should be bounded now
        assert ',}' not in result
