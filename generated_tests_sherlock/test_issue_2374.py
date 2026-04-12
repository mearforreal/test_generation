# Suggested file path: tests/test_strava_false_positive.py

"""
Regression test for GitHub Issue #2374 / PR #2383:
Strava false positives caused by using errorType "message" with a page title
instead of "status_code". Non-existent usernames were incorrectly reported as found.
"""

import json
import os
import pytest


DATA_JSON_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "sherlock_project",
    "resources",
    "data.json",
)


def load_data_json():
    with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


class TestStravaConfiguration:
    """Tests that verify the Strava site configuration is correct after the fix."""

    def test_strava_uses_status_code_error_type(self):
        """
        Strava should use errorType 'status_code' to detect non-existent profiles.
        Before the fix, it used errorType 'message', causing false positives.
        """
        data = load_data_json()
        assert "Strava" in data, "Strava entry must exist in data.json"
        strava = data["Strava"]

        assert strava.get("errorType") == "status_code", (
            f"Strava errorType should be 'status_code' to avoid false positives, "
            f"but got '{strava.get('errorType')}'"
        )

    def test_strava_does_not_use_message_error_type(self):
        """
        Strava must NOT use errorType 'message', which was the buggy behavior
        that caused false positives for non-existent usernames.
        """
        data = load_data_json()
        assert "Strava" in data, "Strava entry must exist in data.json"
        strava = data["Strava"]

        assert strava.get("errorType") != "message", (
            "Strava errorType must not be 'message' (this causes false positives). "
            "It should be 'status_code'."
        )

    def test_strava_does_not_have_error_msg(self):
        """
        Strava should not have an errorMsg field after the fix.
        The buggy version used errorMsg with the page title, causing false positives
        because non-existent profiles returned the same page title as valid ones.
        """
        data = load_data_json()
        assert "Strava" in data, "Strava entry must exist in data.json"
        strava = data["Strava"]

        assert "errorMsg" not in strava, (
            "Strava should not have 'errorMsg' field after the fix. "
            "The buggy version used errorMsg with the page title which caused false positives."
        )

    def test_strava_does_not_use_page_title_as_error_message(self):
        """
        The buggy version used 'Strava | Running, Cycling &amp; Hiking App - Train, Track &amp; Share'
        as errorMsg. This caused false positives because non-existent profiles
        returned the same page title. Verify this specific message is not present.
        """
        data = load_data_json()
        assert "Strava" in data, "Strava entry must exist in data.json"
        strava = data["Strava"]

        buggy_error_msg = "Strava | Running, Cycling &amp; Hiking App - Train, Track &amp; Share"

        error_msg = strava.get("errorMsg", None)
        if isinstance(error_msg, list):
            assert buggy_error_msg not in error_msg, (
                f"Strava errorMsg must not contain the page title '{buggy_error_msg}' "
                "as this causes false positives for non-existent usernames."
            )
        else:
            assert error_msg != buggy_error_msg, (
                f"Strava errorMsg must not be '{buggy_error_msg}' "
                "as this causes false positives for non-existent usernames."
            )

    def test_strava_has_required_fields(self):
        """
        Strava entry must have all required fields after the fix.
        """
        data = load_data_json()
        assert "Strava" in data, "Strava entry must exist in data.json"
        strava = data["Strava"]

        required_fields = ["errorType", "url", "urlMain"]
        for field in required_fields:
            assert field in strava, f"Strava entry must have '{field}' field"

    def test_strava_url_format(self):
        """
        Verify Strava URL format is correct.
        """
        data = load_data_json()
        assert "Strava" in data, "Strava entry must exist in data.json"
        strava = data["Strava"]

        assert strava.get("url") == "https://www.strava.com/athletes/{}", (
            "Strava URL format should be 'https://www.strava.com/athletes/{}'"
        )

    def test_strava_complete_fix_configuration(self):
        """
        Integration test: verify the complete Strava configuration matches
        the expected fixed state from PR #2383.
        """
        data = load_data_json()
        assert "Strava" in data, "Strava entry must exist in data.json"
        strava = data["Strava"]

        # After the fix, Strava should have:
        # - errorType: "status_code" (not "message")
        # - No errorMsg field
        # - regexCheck present
        # - url present
        # - urlMain present

        assert strava.get("errorType") == "status_code", (
            "Strava must use status_code errorType to avoid false positives"
        )
        assert "errorMsg" not in strava, (
            "Strava must not have errorMsg field after fix"
        )
        assert "regexCheck" in strava, (
            "Strava must retain regexCheck field"
        )
        assert strava.get("url") == "https://www.strava.com/athletes/{}", (
            "Strava must retain correct URL"
        )
        assert strava.get("urlMain") == "https://www.strava.com/", (
            "Strava must retain correct urlMain"
        )
