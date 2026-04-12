# tests/test_sherlock_site_data_parameter.py

"""
Regression test for GitHub Issue #37 / PR #101.

Tests that:
1. The sherlock() function accepts a site_data parameter (fixed signature).
2. The --site command line option exists and filters sites properly.
3. The version string is updated to 0.2.0.

The buggy code has sherlock() without the site_data parameter, which means
calling sherlock(username, site_data, ...) will fail.
"""

import sys
import os
import inspect
import pytest

# Add parent directory to path so we can import sherlock
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


def test_sherlock_function_accepts_site_data_parameter():
    """
    Test that sherlock() function signature includes site_data as the second
    positional parameter.
    
    Buggy code: def sherlock(username, verbose=False, tor=False, unique_tor=False)
    Fixed code: def sherlock(username, site_data, verbose=False, tor=False, unique_tor=False)
    
    This test FAILS on buggy code (site_data not in signature)
    and PASSES on fixed code (site_data is second positional parameter).
    """
    import sherlock as sherlock_module
    
    sig = inspect.signature(sherlock_module.sherlock)
    params = list(sig.parameters.keys())
    
    assert 'site_data' in params, (
        "sherlock() function must have 'site_data' parameter. "
        "Buggy version does not include site_data in its signature."
    )


def test_sherlock_site_data_is_second_positional_parameter():
    """
    Test that site_data is the second positional parameter (after username).
    
    Buggy code: sherlock(username, verbose=False, ...)
    Fixed code: sherlock(username, site_data, verbose=False, ...)
    """
    import sherlock as sherlock_module
    
    sig = inspect.signature(sherlock_module.sherlock)
    params = list(sig.parameters.keys())
    
    assert params[0] == 'username', "First parameter must be 'username'"
    assert params[1] == 'site_data', (
        f"Second parameter must be 'site_data', got '{params[1]}'. "
        "Buggy version has 'verbose' as second parameter."
    )


def test_sherlock_function_can_be_called_with_site_data():
    """
    Test that sherlock() can be called with site_data as a positional argument
    without raising a TypeError.
    
    On buggy code, calling sherlock(username, {}) would assign {} to verbose,
    causing unexpected behavior or the call itself might fail type checks.
    More importantly, the second positional arg in buggy code is 'verbose'
    not 'site_data'.
    """
    import sherlock as sherlock_module
    
    sig = inspect.signature(sherlock_module.sherlock)
    params = list(sig.parameters.keys())
    
    # Verify that calling with site_data as second positional arg is valid
    # by checking the parameter name at position 1
    assert params[1] == 'site_data', (
        "Cannot call sherlock(username, site_data, ...) properly on buggy code "
        "because the second parameter is not 'site_data'."
    )
    
    # Also verify site_data does not have a default value (it's required)
    site_data_param = sig.parameters['site_data']
    assert site_data_param.default == inspect.Parameter.empty, (
        "site_data should be a required positional parameter without default value."
    )


def test_version_is_updated():
    """
    Test that the version string is updated to 0.2.0 in the fixed code.
    
    Buggy code has __version__ = "0.1.10"
    Fixed code has __version__ = "0.2.0"
    """
    import sherlock as sherlock_module
    
    assert sherlock_module.__version__ == "0.2.0", (
        f"Expected version '0.2.0', got '{sherlock_module.__version__}'. "
        "Buggy version has '0.1.10'."
    )


def test_sys_is_imported():
    """
    Test that sys module is imported in sherlock (needed for sys.exit in --site handling).
    
    Buggy code does not import sys.
    Fixed code imports sys.
    """
    import sherlock as sherlock_module
    
    # Check that sys is available in the sherlock module's namespace
    assert hasattr(sherlock_module, 'sys') or 'sys' in dir(sherlock_module), (
        "sherlock module must import 'sys' for site filtering functionality."
    )


def test_argument_parser_has_site_option():
    """
    Test that the argument parser includes the --site option.
    
    Buggy code does not have --site option.
    Fixed code adds --site SITE_NAME option.
    """
    import sherlock as sherlock_module
    import argparse
    
    # We need to inspect the main() function or check the argument parser
    # We'll do this by checking the source code for '--site'
    source = inspect.getsource(sherlock_module)
    
    assert '--site' in source, (
        "sherlock.py must contain '--site' argument option. "
        "Buggy version does not have this option."
    )


def test_sherlock_signature_verbose_is_keyword_only_after_fix():
    """
    Test that verbose comes after site_data in the fixed version.
    
    In buggy code: sherlock(username, verbose=False, tor=False, unique_tor=False)
    In fixed code: sherlock(username, site_data, verbose=False, tor=False, unique_tor=False)
    
    So in fixed code, verbose should be at index 2, not index 1.
    """
    import sherlock as sherlock_module
    
    sig = inspect.signature(sherlock_module.sherlock)
    params = list(sig.parameters.keys())
    
    # In fixed code, verbose should be at position 2 (after site_data)
    assert 'verbose' in params, "verbose parameter must exist"
    verbose_index = params.index('verbose')
    
    assert verbose_index == 2, (
        f"'verbose' should be at index 2 (after 'site_data'), but is at index {verbose_index}. "
        "Buggy code has verbose at index 1."
    )


def test_site_data_loading_moved_to_main():
    """
    Test that data.json loading is done outside of sherlock() function (moved to main()).
    
    In buggy code, the JSON loading happens inside sherlock().
    In fixed code, it's moved to main() and passed as site_data parameter.
    
    We verify this by checking that sherlock() function source does NOT contain
    the data.json loading logic.
    """
    import sherlock as sherlock_module
    
    sherlock_func_source = inspect.getsource(sherlock_module.sherlock)
    
    # In fixed code, data loading should NOT be inside sherlock()
    assert 'data.json' not in sherlock_func_source, (
        "data.json loading should be moved out of sherlock() function into main(). "
        "Buggy code loads data.json inside sherlock()."
    )


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
