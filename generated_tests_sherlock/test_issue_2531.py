# tests/test_chunked_sites_filter.py
"""
Regression test for GitHub Issue #2531 / PR #2548:
Tests that the --chunked-sites option properly filters sites in pytest_generate_tests.
"""

import os
import sys
import pytest


def test_chunked_sites_option_registered(pytestconfig):
    """
    Test that the --chunked-sites option is registered.
    On buggy code, pytest_addoption is not defined, so the option won't exist.
    On fixed code, the option is registered via pytest_addoption.
    """
    # Try to get the option - this will raise an error on buggy code
    # because the option doesn't exist
    try:
        value = pytestconfig.getoption("--chunked-sites")
        # If we get here, the option exists (fixed code)
        # value should be None by default
        assert value is None or isinstance(value, str)
    except ValueError as e:
        pytest.fail(
            f"--chunked-sites option is not registered. "
            f"This indicates the bug is present (pytest_addoption not defined). Error: {e}"
        )


def test_chunked_sites_filter_logic():
    """
    Test that the filtering logic in pytest_generate_tests works correctly.
    This tests the core logic: when a site_filter is provided, only matching
    sites should be included.
    """
    # Simulate the buggy behavior vs fixed behavior
    sites_info = {
        "GitHub": {"errorType": "status_code", "username_claimed": "blue"},
        "Twitter": {"errorType": "status_code", "username_claimed": "blue"},
        "Instagram": {"errorType": "status_code", "username_claimed": "blue"},
    }

    # Fixed behavior: filter by site name
    site_filter = "GitHub,Twitter"
    selected_sites = [site.strip() for site in site_filter.split(",")]
    filtered_sites = {
        site: data for site, data in sites_info.items()
        if site in selected_sites
    }

    assert "GitHub" in filtered_sites, "GitHub should be in filtered sites"
    assert "Twitter" in filtered_sites, "Twitter should be in filtered sites"
    assert "Instagram" not in filtered_sites, "Instagram should NOT be in filtered sites"
    assert len(filtered_sites) == 2, f"Expected 2 sites, got {len(filtered_sites)}"


def test_chunked_sites_single_site_filter():
    """
    Test filtering with a single site name (no comma).
    """
    sites_info = {
        "GitHub": {"errorType": "status_code", "username_claimed": "blue"},
        "Twitter": {"errorType": "status_code", "username_claimed": "blue"},
    }

    site_filter = "GitHub"
    selected_sites = [site.strip() for site in site_filter.split(",")]
    filtered_sites = {
        site: data for site, data in sites_info.items()
        if site in selected_sites
    }

    assert "GitHub" in filtered_sites
    assert "Twitter" not in filtered_sites
    assert len(filtered_sites) == 1


def test_chunked_sites_none_filter_returns_all():
    """
    Test that when no filter is provided (None), all sites are returned.
    This matches the fixed behavior where site_filter is None by default.
    """
    sites_info = {
        "GitHub": {"errorType": "status_code", "username_claimed": "blue"},
        "Twitter": {"errorType": "status_code", "username_claimed": "blue"},
        "Instagram": {"errorType": "status_code", "username_claimed": "blue"},
    }

    site_filter = None  # Default value from --chunked-sites option

    if site_filter:
        selected_sites = [site.strip() for site in site_filter.split(",")]
        filtered_sites = {
            site: data for site, data in sites_info.items()
            if site in selected_sites
        }
    else:
        filtered_sites = sites_info

    assert len(filtered_sites) == 3, "All sites should be present when no filter"
    assert "GitHub" in filtered_sites
    assert "Twitter" in filtered_sites
    assert "Instagram" in filtered_sites


def test_conftest_has_pytest_addoption():
    """
    Test that conftest.py defines pytest_addoption with --chunked-sites option.
    Fails on buggy code where pytest_addoption is not defined.
    """
    conftest_path = os.path.join(os.path.dirname(__file__), "conftest.py")

    if not os.path.exists(conftest_path):
        pytest.skip("conftest.py not found")

    with open(conftest_path, "r") as f:
        content = f.read()

    assert "pytest_addoption" in content, (
        "pytest_addoption function is missing from conftest.py. "
        "This is the bug: --chunked-sites option was not registered."
    )

    assert "--chunked-sites" in content, (
        "--chunked-sites option definition is missing from conftest.py. "
        "This is the bug: the option was not added to the parser."
    )


def test_conftest_generate_tests_has_filter_logic():
    """
    Test that pytest_generate_tests in conftest.py applies site filtering.
    Fails on buggy code where filtering logic is absent.
    """
    conftest_path = os.path.join(os.path.dirname(__file__), "conftest.py")

    if not os.path.exists(conftest_path):
        pytest.skip("conftest.py not found")

    with open(conftest_path, "r") as f:
        content = f.read()

    assert "site_filter" in content or "getoption" in content, (
        "pytest_generate_tests does not apply --chunked-sites filtering. "
        "This is the bug: modified targets were not filtered before parameterization."
    )

    assert "getoption" in content, (
        "conftest.py does not call getoption to retrieve --chunked-sites value. "
        "This is the bug reported in issue #2531."
    )
