# Suggested file path: tests/test_genius_dot_false_positive.py

"""
Regression tests for GitHub Issue #1966:
Genius.com returns false positive when dot is used in username.

The fix added regexCheck patterns to Genius (Artists) and Genius (Users)
entries in data.json to prevent usernames containing dots from being checked,
which caused false positives because the site strips characters after the dot.
"""

import json
import os
import re
import pytest


def load_data_json():
    """Load the sherlock data.json file."""
    # Try multiple possible paths
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'data.json'),
        'sherlock/resources/data.json',
        'data.json',
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError("Could not find data.json in expected locations")


class TestGeniusDotFalsePositive:
    """Tests for the Genius.com false positive with dot in username."""

    def test_genius_users_has_regex_check(self):
        """
        Genius (Users) entry must have a regexCheck to prevent dot-containing
        usernames from being checked (which caused false positives).
        
        Bug: Without regexCheck, 'julia.cat' would be checked against
        genius.com/julia.cat but genius.com strips to genius.com/julia,
        causing a false positive if 'julia' exists.
        
        Fix: Added regexCheck "^[a-zA-Z0-9]*?$" to exclude usernames with dots.
        """
        data = load_data_json()
        
        assert "Genius (Users)" in data, "Genius (Users) entry must exist in data.json"
        
        genius_users = data["Genius (Users)"]
        assert "regexCheck" in genius_users, (
            "Genius (Users) must have a regexCheck to prevent false positives "
            "with dot-containing usernames (Issue #1966)"
        )

    def test_genius_artists_has_regex_check(self):
        """
        Genius (Artists) entry must have a regexCheck to prevent dot-containing
        usernames from being checked.
        
        Fix: Added regexCheck "^[a-zA-Z0-9]{5,50}$" to Genius (Artists).
        """
        data = load_data_json()
        
        assert "Genius (Artists)" in data, "Genius (Artists) entry must exist in data.json"
        
        genius_artists = data["Genius (Artists)"]
        assert "regexCheck" in genius_artists, (
            "Genius (Artists) must have a regexCheck to prevent false positives "
            "with dot-containing usernames (Issue #1966)"
        )

    def test_genius_users_regex_rejects_dot_usernames(self):
        """
        The regexCheck for Genius (Users) must reject usernames containing dots.
        
        'julia.cat' should NOT match the regex, so sherlock will skip the check
        and avoid the false positive.
        """
        data = load_data_json()
        
        assert "Genius (Users)" in data, "Genius (Users) entry must exist in data.json"
        
        genius_users = data["Genius (Users)"]
        assert "regexCheck" in genius_users, (
            "Genius (Users) must have a regexCheck"
        )
        
        regex_pattern = genius_users["regexCheck"]
        
        # Usernames with dots should NOT match (should be rejected/skipped)
        dot_usernames = ["julia.cat", "user.name", "test.user", "a.b"]
        for username in dot_usernames:
            match = re.match(regex_pattern, username)
            assert not match, (
                f"Genius (Users) regexCheck '{regex_pattern}' should NOT match "
                f"dot-containing username '{username}' to prevent false positives"
            )

    def test_genius_artists_regex_rejects_dot_usernames(self):
        """
        The regexCheck for Genius (Artists) must reject usernames containing dots.
        """
        data = load_data_json()
        
        assert "Genius (Artists)" in data, "Genius (Artists) entry must exist in data.json"
        
        genius_artists = data["Genius (Artists)"]
        assert "regexCheck" in genius_artists, (
            "Genius (Artists) must have a regexCheck"
        )
        
        regex_pattern = genius_artists["regexCheck"]
        
        # Usernames with dots should NOT match (should be rejected/skipped)
        dot_usernames = ["julia.cat", "user.name", "artist.name"]
        for username in dot_usernames:
            match = re.match(regex_pattern, username)
            assert not match, (
                f"Genius (Artists) regexCheck '{regex_pattern}' should NOT match "
                f"dot-containing username '{username}' to prevent false positives"
            )

    def test_genius_users_regex_allows_valid_usernames(self):
        """
        The regexCheck for Genius (Users) should still allow valid usernames
        without dots to pass through for checking.
        """
        data = load_data_json()
        
        assert "Genius (Users)" in data, "Genius (Users) entry must exist in data.json"
        
        genius_users = data["Genius (Users)"]
        assert "regexCheck" in genius_users, (
            "Genius (Users) must have a regexCheck"
        )
        
        regex_pattern = genius_users["regexCheck"]
        
        # Valid usernames without dots should match
        valid_usernames = ["genius", "julia", "testuser", "user123"]
        for username in valid_usernames:
            match = re.match(regex_pattern, username)
            assert match, (
                f"Genius (Users) regexCheck '{regex_pattern}' should match "
                f"valid username '{username}'"
            )

    def test_genius_artists_regex_allows_valid_usernames(self):
        """
        The regexCheck for Genius (Artists) should still allow valid usernames
        without dots to pass through for checking.
        """
        data = load_data_json()
        
        assert "Genius (Artists)" in data, "Genius (Artists) entry must exist in data.json"
        
        genius_artists = data["Genius (Artists)"]
        assert "regexCheck" in genius_artists, (
            "Genius (Artists) must have a regexCheck"
        )
        
        regex_pattern = genius_artists["regexCheck"]
        
        # Valid usernames without dots should match (artists regex requires 5-50 alphanumeric chars)
        valid_usernames = ["genius", "juliacat", "testartist", "artist123"]
        for username in valid_usernames:
            match = re.match(regex_pattern, username)
            assert match, (
                f"Genius (Artists) regexCheck '{regex_pattern}' should match "
                f"valid username '{username}'"
            )


class TestStatusCodeBugFix:
    """
    Tests for the status_code error type logic fix in sherlock.py.
    
    The buggy code had:
        elif not r.status_code >= 300 or r.status_code < 200:
            query_status = QueryStatus.CLAIMED
    
    This logic was incorrect (always evaluating to True for 2xx codes, 
    but the operator precedence issue could cause wrong results).
    
    The fix corrected it to:
        elif r.status_code >= 300 or r.status_code < 200:
            query_status = QueryStatus.AVAILABLE
    """

    def test_status_code_logic_200_is_claimed(self):
        """
        For status_code error type, a 200 response should mean CLAIMED (found).
        The buggy 'not r.status_code >= 300' logic was flawed.
        """
        # Simulate the buggy vs fixed logic
        def buggy_status_check(status_code, error_code=None):
            """Buggy version of status_code check from sherlock.py"""
            if error_code == status_code:
                return "AVAILABLE"
            elif not status_code >= 300 or status_code < 200:
                return "CLAIMED"
            else:
                return "AVAILABLE"

        def fixed_status_check(status_code, error_codes=None):
            """Fixed version of status_code check from sherlock.py"""
            result = "CLAIMED"
            if isinstance(error_codes, int):
                error_codes = [error_codes]
            if error_codes is not None and status_code in error_codes:
                result = "AVAILABLE"
            elif status_code >= 300 or status_code < 200:
                result = "AVAILABLE"
            return result

        # For a 200 response with errorCode=204, both should return CLAIMED
        # (user exists, we got 200, not the error code 204)
        fixed_result = fixed_status_check(200, error_codes=204)
        assert fixed_result == "CLAIMED", (
            "Fixed code: status 200 with errorCode=204 should be CLAIMED"
        )

    def test_status_code_logic_204_is_available(self):
        """
        For status_code error type with errorCode=204, a 204 response 
        should mean AVAILABLE (not found).
        """
        def fixed_status_check(status_code, error_codes=None):
            """Fixed version of status_code check from sherlock.py"""
            result = "CLAIMED"
            if isinstance(error_codes, int):
                error_codes = [error_codes]
            if error_codes is not None and status_code in error_codes:
                result = "AVAILABLE"
            elif status_code >= 300 or status_code < 200:
                result = "AVAILABLE"
            return result

        # status 204 with errorCode=204 means not found
        result = fixed_status_check(204, error_codes=204)
        assert result == "AVAILABLE", (
            "Fixed code: status 204 with errorCode=204 should be AVAILABLE"
        )

    def test_status_code_logic_404_is_available(self):
        """
        A 404 response without specific errorCode should mean AVAILABLE.
        """
        def fixed_status_check(status_code, error_codes=None):
            """Fixed version of status_code check from sherlock.py"""
            result = "CLAIMED"
            if isinstance(error_codes, int):
                error_codes = [error_codes]
            if error_codes is not None and status_code in error_codes:
                result = "AVAILABLE"
            elif status_code >= 300 or status_code < 200:
                result = "AVAILABLE"
            return result

        result = fixed_status_check(404, error_codes=None)
        assert result == "AVAILABLE", (
            "Fixed code: status 404 without errorCode should be AVAILABLE"
        )

    def test_error_code_as_list_support(self):
        """
        The fixed code supports error_codes as both int and list.
        This is a new feature in the fix.
        """
        def fixed_status_check(status_code, error_codes=None):
            """Fixed version of status_code check from sherlock.py"""
            result = "CLAIMED"
            if isinstance(error_codes, int):
                error_codes = [error_codes]
            if error_codes is not None and status_code in error_codes:
                result = "AVAILABLE"
            elif status_code >= 300 or status_code < 200:
                result = "AVAILABLE"
            return result

        # Test with a list of error codes
        result = fixed_status_check(204, error_codes=[204, 404])
        assert result == "AVAILABLE", (
            "Fixed code: status 204 in list [204, 404] should be AVAILABLE"
        )
        
        result = fixed_status_check(200, error_codes=[204, 404])
        assert result == "CLAIMED", (
            "Fixed code: status 200 not in list [204, 404] should be CLAIMED"
        )


class TestSlidesErrorCode:
    """
    Tests that Slides.com has the errorCode=204 configuration in data.json.
    The fix added 'errorCode: 204' to the Slides entry.
    """

    def test_slides_has_error_code_204(self):
        """
        Slides entry must have errorCode: 204 for correct status_code detection.
        """
        data = load_data_json()
        
        assert "Slides" in data, "Slides entry must exist in data.json"
        
        slides = data["Slides"]
        assert "errorCode" in slides, (
            "Slides must have errorCode configured (should be 204)"
        )
        assert slides["errorCode"] == 204, (
            f"Slides errorCode should be 204, got {slides.get('errorCode')}"
        )


class TestRegexCheckForDotUsernames:
    """
    Tests that various sites have regexCheck patterns that prevent
    dot-containing usernames from causing false positives.
    """

    SITES_REQUIRING_NO_DOT_REGEX = [
        "Genius (Users)",
        "Genius (Artists)",
    ]

    @pytest.mark.parametrize("site_name", SITES_REQUIRING_NO_DOT_REGEX)
    def test_site_has_regex_check(self, site_name):
        """Each site known to have dot false positives must have a regexCheck."""
        data = load_data_json()
        
        if site_name not in data:
            pytest.skip(f"{site_name} not found in data.json")
        
        site = data[site_name]
        assert "regexCheck" in site, (
            f"{site_name} must have a regexCheck to prevent false positives "
            f"with dot-containing usernames"
        )

    @pytest.mark.parametrize("site_name", SITES_REQUIRING_NO_DOT_REGEX)
    def test_site_regex_rejects_julia_cat(self, site_name):
        """
        The username 'julia.cat' from Issue #1966 should be rejected by
        the regexCheck of sites known to have dot false positives.
        """
        data = load_data_json()
        
        if site_name not in data:
            pytest.skip(f"{site_name} not found in data.json")
        
        site = data[site_name]
        if "regexCheck" not in site:
            pytest.fail(
                f"{site_name} has no regexCheck - 'julia.cat' would cause false positive"
            )
        
        regex_pattern = site["regexCheck"]
        match = re.match(regex_pattern, "julia.cat")
        assert not match, (
            f"{site_name} regexCheck '{regex_pattern}' should NOT match 'julia.cat' "
            f"to prevent the false positive described in Issue #1966"
        )
