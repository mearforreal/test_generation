# Suggested file path: tests/test_kaskus_fix.py

"""
Regression test for GitHub Issue #2637
False positive for Kaskus - the fix relies on /api/users endpoint
instead of the profile page which returns 200 for all cases.
"""

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file in the project."""
    # Try common locations
    candidates = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock_project', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock_project', 'resources', 'data.json'),
        os.path.join('sherlock_project', 'resources', 'data.json'),
        os.path.join('sherlock', 'resources', 'data.json'),
    ]
    for path in candidates:
        if os.path.exists(path):
            return os.path.abspath(path)
    raise FileNotFoundError("Could not find data.json")


@pytest.fixture
def kaskus_config():
    """Load the Kaskus configuration from data.json."""
    data_path = get_data_json_path()
    with open(data_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data.get('kaskus', {})


def test_kaskus_has_url_probe(kaskus_config):
    """
    Test that Kaskus configuration includes a urlProbe pointing to the API endpoint.
    
    Bug: The original config relied on the profile URL which returns 200 for all
    cases (including non-existent users), causing false positives.
    Fix: Use the /api/users endpoint which properly indicates if a user exists.
    """
    assert 'urlProbe' in kaskus_config, (
        "Kaskus config is missing 'urlProbe'. "
        "The fix requires using the /api/users endpoint to avoid false positives. "
        "See issue #2637."
    )


def test_kaskus_url_probe_uses_api_endpoint(kaskus_config):
    """
    Test that the Kaskus urlProbe points to the /api/users endpoint.
    
    Bug: The profile URL at kaskus.co.id/@{} returns HTTP 200 even for
    non-existent users, causing false positives.
    Fix: The urlProbe should use /api/users?username={} which properly
    returns an error for non-existent users.
    """
    url_probe = kaskus_config.get('urlProbe', '')
    assert '/api/users' in url_probe, (
        f"Kaskus urlProbe '{url_probe}' does not use the /api/users endpoint. "
        "The fix requires using https://www.kaskus.co.id/api/users?username={} "
        "to avoid false positives. See issue #2637."
    )


def test_kaskus_url_probe_contains_username_placeholder(kaskus_config):
    """
    Test that the Kaskus urlProbe contains the username placeholder.
    """
    url_probe = kaskus_config.get('urlProbe', '')
    assert '{}' in url_probe, (
        f"Kaskus urlProbe '{url_probe}' does not contain the username placeholder '{{}}'. "
        "The probe URL must include '{{}}' to substitute the username being checked."
    )


def test_kaskus_url_probe_correct_format(kaskus_config):
    """
    Test that the Kaskus urlProbe has the exact correct format.
    """
    url_probe = kaskus_config.get('urlProbe', '')
    expected_probe = 'https://www.kaskus.co.id/api/users?username={}'
    assert url_probe == expected_probe, (
        f"Kaskus urlProbe is '{url_probe}' but expected '{expected_probe}'. "
        "See fix in PR #2638 for issue #2637."
    )


def test_kaskus_has_request_method(kaskus_config):
    """
    Test that Kaskus configuration includes a request_method field.
    
    The fix adds GET as the request method for the API probe endpoint.
    """
    assert 'request_method' in kaskus_config, (
        "Kaskus config is missing 'request_method'. "
        "The fix requires specifying 'GET' as the request method for the API endpoint. "
        "See PR #2638."
    )


def test_kaskus_request_method_is_get(kaskus_config):
    """
    Test that Kaskus uses GET as the request method.
    """
    request_method = kaskus_config.get('request_method', '')
    assert request_method == 'GET', (
        f"Kaskus request_method is '{request_method}' but expected 'GET'. "
        "See PR #2638 for issue #2637."
    )


def test_kaskus_url_main_correct(kaskus_config):
    """
    Test that the Kaskus urlMain is correctly set (without trailing slash).
    The fix also updates urlMain from 'https://www.kaskus.co.id/' to 
    'https://www.kaskus.co.id'.
    """
    url_main = kaskus_config.get('urlMain', '')
    assert url_main == 'https://www.kaskus.co.id', (
        f"Kaskus urlMain is '{url_main}' but expected 'https://www.kaskus.co.id'. "
        "See PR #2638 for issue #2637."
    )


def test_kaskus_profile_url_still_present(kaskus_config):
    """
    Test that the Kaskus profile URL (for display) is still present.
    The fix keeps the original profile URL as 'url' while using the API as urlProbe.
    """
    url = kaskus_config.get('url', '')
    assert 'kaskus.co.id/@{}' in url, (
        f"Kaskus url '{url}' should still point to the user profile page "
        "https://www.kaskus.co.id/@{{}}"
    )


def test_kaskus_error_type_is_status_code(kaskus_config):
    """
    Test that the Kaskus errorType remains 'status_code'.
    This works correctly with the API endpoint.
    """
    error_type = kaskus_config.get('errorType', '')
    assert error_type == 'status_code', (
        f"Kaskus errorType is '{error_type}' but expected 'status_code'. "
        "The API endpoint returns appropriate status codes for existing/non-existing users."
    )


def test_kaskus_not_using_profile_page_as_probe(kaskus_config):
    """
    Test that Kaskus is NOT using the profile page as the probe URL.
    
    Bug: The original implementation would use the profile URL (/@{}) for probing,
    which always returns HTTP 200 causing false positives.
    Fix: Use /api/users endpoint instead.
    """
    url_probe = kaskus_config.get('urlProbe', '')
    # The profile URL pattern should not be the probe URL
    # (it's fine as the display URL, but not for probing)
    profile_pattern = '/@'
    
    if url_probe:
        # If urlProbe is set, it should NOT be the profile page
        assert profile_pattern not in url_probe, (
            f"Kaskus urlProbe '{url_probe}' appears to use the profile page URL pattern '/@'. "
            "The profile page returns HTTP 200 for all users (including non-existent ones), "
            "causing false positives. Use the /api/users endpoint instead. See issue #2637."
        )
    else:
        # If no urlProbe, that means the main url is used, which is the profile page
        # This is the buggy case
        pytest.fail(
            "Kaskus has no urlProbe configured, meaning the profile URL is used for detection. "
            "The profile URL (/@{}) returns HTTP 200 for all usernames, causing false positives. "
            "Add urlProbe pointing to /api/users endpoint. See issue #2637."
        )
