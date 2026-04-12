# Suggested file path: tests/test_untappd_site_support.py

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file in the project."""
    # Try common locations
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'data.json'),
    ]
    for path in possible_paths:
        if os.path.exists(path):
            return os.path.abspath(path)
    # Try searching from the repo root
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for root, dirs, files in os.walk(repo_root):
        # Skip hidden directories and common non-relevant dirs
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ('node_modules', '__pycache__', '.git')]
        for f in files:
            if f == 'data.json':
                full_path = os.path.join(root, f)
                return full_path
    return None


@pytest.fixture
def data_json():
    path = get_data_json_path()
    assert path is not None, "Could not find data.json in the project"
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def test_untappd_site_exists_in_data_json(data_json):
    """
    Regression test for GitHub Issue #1780 / PR #1782.
    Verifies that 'Untappd' site entry exists in data.json.
    This test FAILS on buggy code (missing entry) and PASSES on fixed code.
    """
    assert "Untappd" in data_json, (
        "Untappd is missing from data.json. "
        "It should have been added as part of PR #1782 (Issue #1780)."
    )


def test_untappd_has_correct_url(data_json):
    """
    Regression test for GitHub Issue #1780 / PR #1782.
    Verifies that the Untappd entry has the correct URL format.
    """
    assert "Untappd" in data_json, "Untappd entry is missing from data.json"
    untappd = data_json["Untappd"]
    assert "url" in untappd, "Untappd entry is missing 'url' field"
    assert untappd["url"] == "https://untappd.com/user/{}", (
        f"Expected Untappd url to be 'https://untappd.com/user/{{}}', got '{untappd['url']}'"
    )


def test_untappd_has_correct_url_main(data_json):
    """
    Regression test for GitHub Issue #1780 / PR #1782.
    Verifies that the Untappd entry has the correct urlMain.
    """
    assert "Untappd" in data_json, "Untappd entry is missing from data.json"
    untappd = data_json["Untappd"]
    assert "urlMain" in untappd, "Untappd entry is missing 'urlMain' field"
    assert untappd["urlMain"] == "https://untappd.com/", (
        f"Expected Untappd urlMain to be 'https://untappd.com/', got '{untappd['urlMain']}'"
    )


def test_untappd_has_correct_error_type(data_json):
    """
    Regression test for GitHub Issue #1780 / PR #1782.
    Verifies that the Untappd entry uses 'status_code' as errorType.
    """
    assert "Untappd" in data_json, "Untappd entry is missing from data.json"
    untappd = data_json["Untappd"]
    assert "errorType" in untappd, "Untappd entry is missing 'errorType' field"
    assert untappd["errorType"] == "status_code", (
        f"Expected Untappd errorType to be 'status_code', got '{untappd['errorType']}'"
    )


def test_untappd_has_username_claimed(data_json):
    """
    Regression test for GitHub Issue #1780 / PR #1782.
    Verifies that the Untappd entry has a 'username_claimed' field.
    """
    assert "Untappd" in data_json, "Untappd entry is missing from data.json"
    untappd = data_json["Untappd"]
    assert "username_claimed" in untappd, "Untappd entry is missing 'username_claimed' field"
    assert untappd["username_claimed"], "Untappd 'username_claimed' should not be empty"


def test_untappd_entry_is_complete(data_json):
    """
    Regression test for GitHub Issue #1780 / PR #1782.
    Verifies the complete Untappd entry matches the expected structure from the fix.
    """
    assert "Untappd" in data_json, "Untappd entry is missing from data.json"
    untappd = data_json["Untappd"]

    expected = {
        "errorType": "status_code",
        "url": "https://untappd.com/user/{}",
        "urlMain": "https://untappd.com/",
        "username_claimed": "blue"
    }

    for key, value in expected.items():
        assert key in untappd, f"Untappd entry is missing field '{key}'"
        assert untappd[key] == value, (
            f"Untappd field '{key}': expected '{value}', got '{untappd[key]}'"
        )
