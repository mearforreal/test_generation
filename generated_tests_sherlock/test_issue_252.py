# Suggested file path: tests/test_csv_illegal_username.py

"""
Regression test for GitHub Issue #252:
KeyError 'url_user' when writing CSV results for sites with illegal username format.

This test verifies that when a username has an illegal format for a site,
the results dictionary still contains all required keys (url_user, http_status,
response_text, response_time_ms) so that CSV writing does not raise a KeyError.
"""

import pytest
import sys
import os

# Add parent directory to path so we can import sherlock
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_illegal_username_result_contains_url_user_key():
    """
    Test that when a username has an illegal format for a site,
    the result dictionary contains 'url_user' key.
    
    Buggy behavior: KeyError 'url_user' raised when trying to write CSV
    Fixed behavior: 'url_user' key is set to empty string for illegal usernames
    """
    from sherlock import sherlock

    # Create a minimal site_data with a regex that will NOT match the username
    # This simulates a site that has username format restrictions
    site_data = {
        "TestSite": {
            "errorType": "status_code",
            "url": "https://example.com/{}",
            "urlMain": "https://example.com",
            "username_claimed": "blue",
            "username_unclaimed": "noonewouldeverusethis7Jkjkjkjkjk",
            "regexCheck": r"^[a-z]+$",  # Only lowercase letters allowed
        }
    }

    # Use a username with illegal format (contains numbers/uppercase for the site)
    # The regex ^[a-z]+$ will not match "riyov123" or "Riyov"
    username = "RIYOV123"  # Uppercase and numbers - won't match ^[a-z]+$

    results = sherlock(
        username,
        site_data,
        verbose=False,
        tor=False,
        unique_tor=False,
        proxy=None,
    )

    assert "TestSite" in results, "TestSite should be in results"
    
    site_result = results["TestSite"]
    
    # Verify exists is set to "illegal"
    assert site_result.get("exists") == "illegal", \
        f"Expected exists='illegal', got {site_result.get('exists')}"
    
    # These keys MUST exist to prevent KeyError when writing CSV
    # Buggy code: these keys are missing when username is illegal
    # Fixed code: these keys are set to empty string
    assert "url_user" in site_result, \
        "KeyError bug: 'url_user' key missing from results when username is illegal format"
    
    assert "http_status" in site_result, \
        "KeyError bug: 'http_status' key missing from results when username is illegal format"
    
    assert "response_text" in site_result, \
        "KeyError bug: 'response_text' key missing from results when username is illegal format"
    
    assert "response_time_ms" in site_result, \
        "KeyError bug: 'response_time_ms' key missing from results when username is illegal format"


def test_illegal_username_result_keys_have_empty_string_values():
    """
    Test that the keys added for illegal usernames are set to empty strings.
    """
    from sherlock import sherlock

    site_data = {
        "TestSiteAlpha": {
            "errorType": "status_code",
            "url": "https://example.com/{}",
            "urlMain": "https://example.com",
            "username_claimed": "blue",
            "username_unclaimed": "noonewouldeverusethis7Jkjkjkjkjk",
            "regexCheck": r"^[a-z]+$",  # Only lowercase letters
        }
    }

    username = "ILLEGAL_USERNAME_123"

    results = sherlock(
        username,
        site_data,
        verbose=False,
        tor=False,
        unique_tor=False,
        proxy=None,
    )

    site_result = results["TestSiteAlpha"]

    assert site_result.get("exists") == "illegal"
    
    # Values should be empty strings (not None or missing)
    assert site_result["url_user"] == "", \
        f"url_user should be empty string, got: {site_result.get('url_user')!r}"
    assert site_result["http_status"] == "", \
        f"http_status should be empty string, got: {site_result.get('http_status')!r}"
    assert site_result["response_text"] == "", \
        f"response_text should be empty string, got: {site_result.get('response_text')!r}"
    assert site_result["response_time_ms"] == "", \
        f"response_time_ms should be empty string, got: {site_result.get('response_time_ms')!r}"


def test_csv_writing_does_not_raise_keyerror_for_illegal_username():
    """
    Simulates the exact scenario from Issue #252:
    Writing CSV results when username is illegal for a site should not raise KeyError.
    """
    import csv
    import io
    from sherlock import sherlock

    site_data = {
        "OnlyAlpha": {
            "errorType": "status_code",
            "url": "https://example.com/{}",
            "urlMain": "https://example.com",
            "username_claimed": "blue",
            "username_unclaimed": "noonewouldeverusethis7Jkjkjkjkjk",
            "regexCheck": r"^[a-zA-Z]+$",  # No numbers allowed
        }
    }

    username = "riyov123"  # Contains numbers - illegal for this site

    results = sherlock(
        username,
        site_data,
        verbose=False,
        tor=False,
        unique_tor=False,
        proxy=None,
    )

    # Simulate the CSV writing that was failing in the bug report
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["username", "name", "url_user", "exists", "http_status",
                     "response_time_ms"])

    try:
        for site in results:
            writer.writerow([
                username,
                site,
                results[site]["url_user"],       # This raised KeyError in buggy code
                results[site]["exists"],
                results[site]["http_status"],     # This also would raise KeyError
                results[site]["response_time_ms"] # This also would raise KeyError
            ])
    except KeyError as e:
        pytest.fail(
            f"KeyError {e} raised when writing CSV for illegal username. "
            f"This is the bug from Issue #252. "
            f"Results keys present: {list(results.get(site, {}).keys())}"
        )
