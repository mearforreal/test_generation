# Suggested file path: tests/test_lesswrong_false_positive.py

"""
Regression test for GitHub Issue #2634:
False positive for LessWrong - non-existent users were incorrectly detected as found.

The bug: LessWrong was configured with errorType "status_code" and URL format
"https://www.lesswrong.com/users/@{}", which caused false positives because
LessWrong returns 200/308 even for non-existent users.

The fix: Changed to errorType "response_url" with errorUrl "https://www.lesswrong.com/"
and corrected URL format to "https://www.lesswrong.com/users/{}" (without @).
"""

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file in the project."""
    # Try common locations relative to the test file
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    candidates = [
        os.path.join(base_dir, "sherlock_project", "resources", "data.json"),
        os.path.join(base_dir, "sherlock", "resources", "data.json"),
        os.path.join(base_dir, "resources", "data.json"),
        os.path.join(base_dir, "data.json"),
    ]
    
    for path in candidates:
        if os.path.exists(path):
            return path
    
    raise FileNotFoundError(
        f"Could not find data.json. Searched: {candidates}"
    )


@pytest.fixture(scope="module")
def data_json():
    """Load and return the parsed data.json."""
    path = get_data_json_path()
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


class TestLessWrongConfiguration:
    """Tests to verify LessWrong is correctly configured to avoid false positives."""

    def test_lesswrong_exists_in_data(self, data_json):
        """LessWrong entry must exist in data.json."""
        assert "LessWrong" in data_json, "LessWrong entry not found in data.json"

    def test_lesswrong_error_type_is_response_url(self, data_json):
        """
        LessWrong must use errorType 'response_url', not 'status_code'.
        
        The bug: errorType was 'status_code', causing false positives because
        LessWrong returns HTTP 200/308 even for non-existent users.
        
        The fix: errorType must be 'response_url' so Sherlock checks the final
        URL after redirects to determine if the user exists.
        """
        lesswrong = data_json["LessWrong"]
        error_type = lesswrong.get("errorType")
        
        assert error_type != "status_code", (
            "LessWrong errorType is 'status_code' which causes false positives. "
            "LessWrong returns HTTP 200/308 for non-existent users, so 'status_code' "
            "detection cannot distinguish between existing and non-existing profiles."
        )
        
        assert error_type == "response_url", (
            f"LessWrong errorType should be 'response_url' but got '{error_type}'. "
            "The fix requires using response_url detection to catch redirects to the "
            "homepage for non-existent users."
        )

    def test_lesswrong_has_error_url(self, data_json):
        """
        LessWrong must have an errorUrl configured when using response_url errorType.
        
        The fix adds errorUrl pointing to the LessWrong homepage, which is where
        non-existent user requests get redirected.
        """
        lesswrong = data_json["LessWrong"]
        
        assert "errorUrl" in lesswrong, (
            "LessWrong is missing 'errorUrl' field. When errorType is 'response_url', "
            "an errorUrl must be specified to indicate what URL a non-existent user "
            "gets redirected to."
        )
        
        error_url = lesswrong["errorUrl"]
        assert error_url == "https://www.lesswrong.com/", (
            f"LessWrong errorUrl should be 'https://www.lesswrong.com/' but got '{error_url}'. "
            "Non-existent users get redirected to the LessWrong homepage."
        )

    def test_lesswrong_url_format_without_at_symbol(self, data_json):
        """
        LessWrong URL must NOT contain '@' before the username placeholder.
        
        The bug used: "https://www.lesswrong.com/users/@{}"
        The fix uses:  "https://www.lesswrong.com/users/{}"
        
        The '@' prefix was part of the buggy configuration.
        """
        lesswrong = data_json["LessWrong"]
        url = lesswrong.get("url", "")
        
        assert "@{}" not in url, (
            f"LessWrong URL '{url}' contains '@{{}}' which is incorrect. "
            "The URL should use '{{}}' without the '@' prefix for the username placeholder. "
            "Buggy URL was: 'https://www.lesswrong.com/users/@{{}}'"
        )
        
        assert "{}" in url, (
            f"LessWrong URL '{url}' must contain '{{}}' as the username placeholder."
        )

    def test_lesswrong_url_correct_format(self, data_json):
        """
        LessWrong URL must be the correct format without '@' prefix.
        """
        lesswrong = data_json["LessWrong"]
        url = lesswrong.get("url", "")
        
        expected_url = "https://www.lesswrong.com/users/{}"
        assert url == expected_url, (
            f"LessWrong URL should be '{expected_url}' but got '{url}'. "
            "The buggy version had 'https://www.lesswrong.com/users/@{{}}' with an '@' prefix."
        )

    def test_lesswrong_username_claimed_is_valid(self, data_json):
        """
        LessWrong username_claimed should be a known valid user.
        
        The fix changes username_claimed from 'blue' (which may not exist on LessWrong)
        to 'habryka' (a known real user).
        """
        lesswrong = data_json["LessWrong"]
        username_claimed = lesswrong.get("username_claimed", "")
        
        # The fix explicitly sets this to 'habryka'
        assert username_claimed == "habryka", (
            f"LessWrong username_claimed should be 'habryka' but got '{username_claimed}'. "
            "The fixed version uses 'habryka' as a known existing LessWrong user, "
            "whereas the buggy version used 'blue' which may not exist on LessWrong."
        )

    def test_lesswrong_no_status_code_false_positive_configuration(self, data_json):
        """
        Comprehensive check: LessWrong must not have the buggy configuration
        that caused false positives (status_code detection + @{} URL format).
        """
        lesswrong = data_json["LessWrong"]
        
        error_type = lesswrong.get("errorType")
        url = lesswrong.get("url", "")
        
        # The exact buggy configuration that caused Issue #2634
        buggy_error_type = "status_code"
        buggy_url_pattern = "@{}"
        
        has_buggy_error_type = (error_type == buggy_error_type)
        has_buggy_url = (buggy_url_pattern in url)
        
        assert not (has_buggy_error_type or has_buggy_url), (
            f"LessWrong has the buggy configuration that causes false positives (Issue #2634). "
            f"errorType='{error_type}' (buggy: 'status_code'), "
            f"url='{url}' (buggy if contains '@{{}}'). "
            "LessWrong returns HTTP 200/308 for non-existent users, making status_code "
            "detection unreliable. The fix uses response_url detection instead."
        )
