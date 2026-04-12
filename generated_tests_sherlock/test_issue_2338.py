# Suggested file path: tests/test_archive_org_downtime_detection.py

"""
Regression test for GitHub Issue #2338:
False positive for archive.org when it returns 503 with downtime message.

The fix adds "Internet Archive services are temporarily offline" to the errorMsg
list for archive.org in data.json, so that when archive.org is down and returns
this message, Sherlock correctly identifies it as "not found" rather than a
false positive "found".
"""

import json
import os
import pytest


DATA_JSON_PATHS = [
    os.path.join(os.path.dirname(__file__), '..', 'sherlock_project', 'resources', 'data.json'),
    os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'sherlock_project', 'resources', 'data.json'),
    os.path.join(os.path.dirname(__file__), 'sherlock_project', 'resources', 'data.json'),
    os.path.join(os.path.dirname(__file__), '..', 'resources', 'data.json'),
]


def get_data_json_path():
    for path in DATA_JSON_PATHS:
        normalized = os.path.normpath(path)
        if os.path.exists(normalized):
            return normalized
    # Try to find it by walking up from the test file
    base = os.path.dirname(os.path.abspath(__file__))
    for _ in range(5):
        candidate = os.path.join(base, 'sherlock_project', 'resources', 'data.json')
        if os.path.exists(candidate):
            return candidate
        candidate = os.path.join(base, 'resources', 'data.json')
        if os.path.exists(candidate):
            return candidate
        base = os.path.dirname(base)
    return None


def load_data_json():
    path = get_data_json_path()
    assert path is not None, (
        "Could not find data.json. Searched paths: {}".format(DATA_JSON_PATHS)
    )
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestArchiveOrgDowntimeDetection:
    """Tests for the archive.org false positive fix (Issue #2338)."""

    def test_archive_org_entry_exists_in_data_json(self):
        """Verify that archive.org entry exists in data.json."""
        data = load_data_json()
        assert "Archive.org" in data, (
            "Archive.org entry not found in data.json"
        )

    def test_archive_org_error_type_is_message(self):
        """Verify that Archive.org uses 'message' errorType."""
        data = load_data_json()
        archive = data.get("Archive.org", {})
        assert archive.get("errorType") == "message", (
            "Archive.org errorType should be 'message', got: {}".format(
                archive.get("errorType")
            )
        )

    def test_archive_org_error_msg_is_list(self):
        """Verify that Archive.org errorMsg is a list (supports multiple error messages)."""
        data = load_data_json()
        archive = data.get("Archive.org", {})
        error_msg = archive.get("errorMsg")
        assert isinstance(error_msg, list), (
            "Archive.org errorMsg should be a list to support multiple error "
            "message checks, but got: {}".format(type(error_msg))
        )

    def test_archive_org_has_downtime_error_message(self):
        """
        Regression test for Issue #2338:
        Archive.org errorMsg must contain the downtime message 
        'Internet Archive services are temporarily offline' so that
        when archive.org is down and returns a 503 with this message,
        Sherlock correctly identifies it as not found (avoiding false positives).
        
        This test FAILS on buggy code (missing the downtime error message)
        and PASSES on fixed code (downtime error message present).
        """
        data = load_data_json()
        archive = data.get("Archive.org", {})
        error_msg = archive.get("errorMsg", [])

        # Normalize to list for checking
        if isinstance(error_msg, str):
            error_msg_list = [error_msg]
        else:
            error_msg_list = list(error_msg)

        downtime_message = "Internet Archive services are temporarily offline"
        
        # Check if any error message contains the downtime string
        found_downtime_msg = any(
            downtime_message in msg for msg in error_msg_list
        )
        
        assert found_downtime_msg, (
            "Archive.org errorMsg does not contain the downtime detection string "
            "'{}'. This causes false positives when archive.org is down and "
            "returns a 503 with this message. "
            "Current errorMsg list: {}".format(downtime_message, error_msg_list)
        )

    def test_archive_org_still_has_existing_error_messages(self):
        """
        Verify that existing error messages for Archive.org are preserved
        after the fix.
        """
        data = load_data_json()
        archive = data.get("Archive.org", {})
        error_msg = archive.get("errorMsg", [])

        if isinstance(error_msg, str):
            error_msg_list = [error_msg]
        else:
            error_msg_list = list(error_msg)

        # These messages should still be present from before the fix
        expected_existing_messages = [
            "could not fetch an account with user item identifier",
        ]

        for expected in expected_existing_messages:
            found = any(expected in msg for msg in error_msg_list)
            assert found, (
                "Archive.org errorMsg is missing existing error message '{}'. "
                "The fix should ADD the downtime message, not replace existing ones. "
                "Current errorMsg list: {}".format(expected, error_msg_list)
            )

    def test_archive_org_downtime_message_exact_string_from_fix(self):
        """
        Verify the exact string added in PR #2339 is present.
        The fix adds: "Internet Archive services are temporarily offline"
        
        This is the core regression test that will FAIL on buggy code and 
        PASS on fixed code.
        """
        data = load_data_json()
        archive = data.get("Archive.org", {})
        error_msg = archive.get("errorMsg", [])

        if isinstance(error_msg, str):
            error_msg_list = [error_msg]
        else:
            error_msg_list = list(error_msg)

        # The exact string added in the fix (PR #2339)
        fix_string = "Internet Archive services are temporarily offline"

        assert any(fix_string in msg for msg in error_msg_list), (
            "BUG #2338 DETECTED: Archive.org is missing the downtime error "
            "message check. When archive.org is down, it returns '{}' in the "
            "response body with a 503 status code. Without this check in "
            "errorMsg, Sherlock reports a false positive 'found' result for "
            "any username on archive.org during downtime. "
            "Fix: Add '{}' to Archive.org's errorMsg list in data.json. "
            "Current errorMsg: {}".format(fix_string, fix_string, error_msg_list)
        )

    def test_archive_org_url_format(self):
        """Verify archive.org URL format is correct."""
        data = load_data_json()
        archive = data.get("Archive.org", {})
        url = archive.get("url", "")
        assert "archive.org/details/@{}" in url, (
            "Archive.org URL format unexpected: {}".format(url)
        )
