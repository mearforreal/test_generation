# Suggested file path: tests/test_default_timeout.py

"""
Regression test for GitHub Issue #1360 / PR #1483:
Verifies that the sherlock() function has a default timeout of 60 seconds
instead of None (infinite).
"""

import inspect
import sys
import os

# Add the sherlock directory to path so we can import the module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'sherlock'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest


def test_sherlock_default_timeout_is_60_seconds():
    """
    Regression test for Issue #1360.
    
    The sherlock() function should have a default timeout of 60 seconds,
    not None (infinite). This test fails on the buggy code (timeout=None)
    and passes on the fixed code (timeout=60).
    """
    try:
        from sherlock.sherlock import sherlock
    except ImportError:
        from sherlock import sherlock

    sig = inspect.signature(sherlock)
    params = sig.parameters
    
    assert 'timeout' in params, "sherlock() function should have a 'timeout' parameter"
    
    timeout_param = params['timeout']
    default_value = timeout_param.default
    
    assert default_value != inspect.Parameter.empty, \
        "timeout parameter should have a default value"
    
    assert default_value == 60, \
        f"Default timeout should be 60 seconds, but got: {default_value}. " \
        f"Issue #1360: Default timeout should not be None (infinite) to prevent " \
        f"users from getting stuck waiting indefinitely."


def test_sherlock_default_timeout_is_not_none():
    """
    Additional regression test ensuring timeout default is not None.
    
    Having timeout=None means infinite wait, which was the bug in issue #1360.
    """
    try:
        from sherlock.sherlock import sherlock
    except ImportError:
        from sherlock import sherlock

    sig = inspect.signature(sherlock)
    params = sig.parameters
    
    assert 'timeout' in params, "sherlock() function should have a 'timeout' parameter"
    
    timeout_param = params['timeout']
    default_value = timeout_param.default
    
    assert default_value is not None, \
        "Default timeout should NOT be None (infinite). " \
        "Issue #1360: Users were getting stuck because there was no default timeout. " \
        "The fix sets a default timeout of 60 seconds."


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
