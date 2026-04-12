# Suggested file path: tests/test_sites_requests_import.py

"""
Regression test for GitHub Issue #1292:
"error showing while executing the code for searching accounts"

Bug: `requests` module was not imported in sherlock/sites.py, causing
NameError: name 'requests' is not defined when trying to load data from a URL.

Fix: PR #1293 added `import requests` to sherlock/sites.py
"""

import pytest
import sys
import importlib


def test_requests_is_importable_from_sites_module():
    """
    Test that the sites module can be imported without errors.
    This catches the case where 'requests' import is missing.
    """
    # Force reimport to ensure we're testing the actual module state
    if 'sherlock.sites' in sys.modules:
        del sys.modules['sherlock.sites']
    
    try:
        import sherlock.sites
    except ImportError as e:
        pytest.fail(f"Failed to import sherlock.sites: {e}")


def test_requests_module_available_in_sites():
    """
    Test that the 'requests' module is available within the sherlock.sites module.
    This directly tests that 'import requests' exists in sites.py.
    """
    if 'sherlock.sites' in sys.modules:
        del sys.modules['sherlock.sites']
    
    import sherlock.sites as sites_module
    
    assert hasattr(sites_module, 'requests'), (
        "The 'requests' module is not imported in sherlock/sites.py. "
        "This causes NameError when trying to fetch data from a URL. "
        "See GitHub Issue #1292."
    )


def test_sites_information_can_load_from_url():
    """
    Test that SitesInformation can attempt to load from a URL without
    raising NameError due to missing 'requests' import.
    
    The bug caused: NameError: name 'requests' is not defined
    when a URL was passed as data_file_path.
    """
    if 'sherlock.sites' in sys.modules:
        del sys.modules['sherlock.sites']
    
    from sherlock.sites import SitesInformation
    
    # We test that the error is NOT a NameError about 'requests'
    # It may raise other errors (network, file not found, etc.) which is acceptable
    try:
        sites = SitesInformation("https://raw.githubusercontent.com/sherlock-project/sherlock/master/sherlock/resources/data.json")
    except NameError as e:
        if 'requests' in str(e):
            pytest.fail(
                f"NameError: 'requests' is not defined in sherlock/sites.py. "
                f"The import statement is missing. Error: {e}"
            )
        else:
            # Some other NameError, re-raise
            raise
    except Exception:
        # Any other exception (network error, file not found, etc.) is acceptable
        # We only care that it's not a NameError about 'requests'
        pass


def test_requests_used_in_sites_does_not_raise_name_error():
    """
    Test that using requests within sites.py does not raise NameError.
    Simulates the scenario from Issue #1292.
    """
    if 'sherlock.sites' in sys.modules:
        del sys.modules['sherlock.sites']
    
    import sherlock.sites as sites_module
    
    # Verify requests is accessible as an attribute of the module
    # (i.e., it was imported at module level)
    try:
        req = getattr(sites_module, 'requests')
        assert req is not None, "requests module should not be None"
    except AttributeError:
        pytest.fail(
            "sherlock/sites.py does not have 'requests' imported. "
            "This causes 'NameError: name requests is not defined' "
            "when attempting to access data from a URL. "
            "Fix: add 'import requests' to sherlock/sites.py"
        )
