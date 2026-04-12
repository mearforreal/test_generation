# Suggested file path: tests/test_facebook_regex.py

import re
import json
import os
import pytest

# The buggy regex from before the fix
BUGGY_REGEX = r"^[a-zA-Z0-9]{4,49}(?<!.com|.org|.net)$"

# The fixed regex from after the fix
FIXED_REGEX = r"^[a-zA-Z0-9\.]{3,49}(?<!\\.com|\\.org|\\.net)$"


def get_facebook_regex_from_data():
    """Load the Facebook regexCheck from data.json"""
    data_json_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data.json")
    if not os.path.exists(data_json_path):
        # Try current directory
        data_json_path = "data.json"
    
    with open(data_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    return data["Facebook"]["regexCheck"]


class TestFacebookRegex:
    """Tests for Facebook username regex validation (Issue #262)"""

    def test_cnn_username_is_valid(self):
        """cnn should be a valid Facebook username - was rejected by buggy regex (min length 4 required)"""
        regex = get_facebook_regex_from_data()
        pattern = re.compile(regex)
        assert pattern.match("cnn") is not None, \
            "Username 'cnn' should be valid for Facebook but regex rejected it"

    def test_bbc_username_is_valid(self):
        """bbc should be a valid Facebook username - was rejected by buggy regex (min length 4 required)"""
        regex = get_facebook_regex_from_data()
        pattern = re.compile(regex)
        assert pattern.match("bbc") is not None, \
            "Username 'bbc' should be valid for Facebook but regex rejected it"

    def test_id_co_username_with_dot_is_valid(self):
        """id.co should be a valid Facebook username - buggy regex did not allow dots"""
        regex = get_facebook_regex_from_data()
        pattern = re.compile(regex)
        assert pattern.match("id.co") is not None, \
            "Username 'id.co' should be valid for Facebook but regex rejected it"

    def test_mini_uk_username_with_dot_is_valid(self):
        """MINI.uk should be a valid Facebook username - buggy regex did not allow dots"""
        regex = get_facebook_regex_from_data()
        pattern = re.compile(regex)
        assert pattern.match("MINI.uk") is not None, \
            "Username 'MINI.uk' should be valid for Facebook but regex rejected it"

    def test_lifo_mag_username_with_dot_is_valid(self):
        """lifo.mag should be a valid Facebook username - buggy regex did not allow dots"""
        regex = get_facebook_regex_from_data()
        pattern = re.compile(regex)
        assert pattern.match("lifo.mag") is not None, \
            "Username 'lifo.mag' should be valid for Facebook but regex rejected it"

    def test_lukonet_username_is_valid(self):
        """lukonet should be a valid Facebook username"""
        regex = get_facebook_regex_from_data()
        pattern = re.compile(regex)
        assert pattern.match("lukonet") is not None, \
            "Username 'lukonet' should be valid for Facebook but regex rejected it"

    def test_username_ending_in_dotcom_is_invalid(self):
        """Usernames ending in .com should still be rejected"""
        regex = get_facebook_regex_from_data()
        pattern = re.compile(regex)
        assert pattern.match("example.com") is None, \
            "Username 'example.com' should be invalid for Facebook"

    def test_username_ending_in_dotorg_is_invalid(self):
        """Usernames ending in .org should still be rejected"""
        regex = get_facebook_regex_from_data()
        pattern = re.compile(regex)
        assert pattern.match("example.org") is None, \
            "Username 'example.org' should be invalid for Facebook"

    def test_username_ending_in_dotnet_is_invalid(self):
        """Usernames ending in .net should still be rejected"""
        regex = get_facebook_regex_from_data()
        pattern = re.compile(regex)
        assert pattern.match("example.net") is None, \
            "Username 'example.net' should be invalid for Facebook"

    def test_minimum_length_is_3_not_4(self):
        """Minimum username length should be 3 (not 4 as in buggy version)"""
        regex = get_facebook_regex_from_data()
        pattern = re.compile(regex)
        # 3-character usernames should be valid
        assert pattern.match("abc") is not None, \
            "Username 'abc' (3 chars) should be valid - minimum length should be 3"
        # 2-character usernames should still be invalid
        assert pattern.match("ab") is None, \
            "Username 'ab' (2 chars) should be invalid - minimum length is 3"

    def test_dots_are_allowed_in_username(self):
        """Dots should be allowed in Facebook usernames (fixed regex allows dots)"""
        regex = get_facebook_regex_from_data()
        pattern = re.compile(regex)
        assert pattern.match("user.name") is not None, \
            "Username with dot 'user.name' should be valid for Facebook"

    def test_regex_allows_dots_in_character_class(self):
        """The fixed regex should explicitly allow dots in the character class"""
        regex = get_facebook_regex_from_data()
        # The fixed regex should contain a dot in the character class
        assert "\\." in regex or "[a-zA-Z0-9.]" in regex or "[a-zA-Z0-9\\.]" in regex, \
            f"Regex '{regex}' should allow dots in username characters"

    def test_regex_minimum_length_is_3(self):
        """The fixed regex should have minimum length of 3, not 4"""
        regex = get_facebook_regex_from_data()
        # The regex should have {3, at the start of the quantifier
        assert "{3," in regex, \
            f"Regex '{regex}' should have minimum length of 3 ({{3,...}}), but buggy version had {{4,...}}"


class TestFacebookRegexDirectComparison:
    """Direct comparison tests between buggy and fixed regex behavior"""

    def test_buggy_regex_rejects_cnn(self):
        """Verify that the buggy regex indeed rejects 'cnn' (documents the bug)"""
        buggy_pattern = re.compile(BUGGY_REGEX)
        # cnn has only 3 chars, buggy regex requires min 4
        assert buggy_pattern.match("cnn") is None, \
            "Buggy regex should reject 'cnn' (only 3 chars, minimum was 4)"

    def test_fixed_regex_accepts_cnn(self):
        """Verify that the fixed regex accepts 'cnn'"""
        fixed_pattern = re.compile(FIXED_REGEX)
        assert fixed_pattern.match("cnn") is not None, \
            "Fixed regex should accept 'cnn'"

    def test_buggy_regex_rejects_username_with_dot(self):
        """Verify that the buggy regex rejects usernames with dots (documents the bug)"""
        buggy_pattern = re.compile(BUGGY_REGEX)
        # Buggy regex doesn't include dots in character class
        assert buggy_pattern.match("id.co") is None, \
            "Buggy regex should reject 'id.co' (dots not in character class)"

    def test_fixed_regex_accepts_username_with_dot(self):
        """Verify that the fixed regex accepts usernames with dots"""
        fixed_pattern = re.compile(FIXED_REGEX)
        assert fixed_pattern.match("id.co") is not None, \
            "Fixed regex should accept 'id.co'"
