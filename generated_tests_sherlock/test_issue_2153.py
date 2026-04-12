# tests/test_regression_issue_2153.py
"""
Regression tests for GitHub Issue #2153 (Zhihu false positive) and PR #2186 (Fix false positives).

These tests verify:
1. Zhihu has been removed from data.json (was causing false positives)
2. LibraryThing errorMsg is updated to the correct value
3. freecodecamp errorType is changed from "message" to "status_code"
"""

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file relative to the test file."""
    # Try multiple possible locations
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(base_dir, "sherlock", "resources", "data.json"),
        os.path.join(base_dir, "resources", "data.json"),
        os.path.join(base_dir, "data.json"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    raise FileNotFoundError(f"Could not find data.json. Tried: {candidates}")


@pytest.fixture(scope="module")
def data():
    """Load data.json once for all tests."""
    path = get_data_json_path()
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


class TestZhihuRemoved:
    """Tests that Zhihu has been removed from data.json due to false positives (Issue #2153)."""

    def test_zhihu_not_in_data_json(self, data):
        """
        Zhihu should NOT be present in data.json.
        
        Buggy behavior: Zhihu entry exists with errorMsg "404" and errorType "message",
        causing false positives because Zhihu obfuscates returned code.
        
        Fixed behavior: Zhihu entry is removed entirely from data.json.
        """
        assert "Zhihu" not in data, (
            "Zhihu should have been removed from data.json due to false positives "
            "(Issue #2153). Zhihu obfuscates returned code causing false positives."
        )


class TestLibraryThingFalsePositiveFix:
    """Tests that LibraryThing errorMsg is fixed to prevent false positives."""

    def test_librarything_present(self, data):
        """LibraryThing should still be present in data.json."""
        assert "LibraryThing" in data, "LibraryThing should be present in data.json"

    def test_librarything_error_msg_not_old_value(self, data):
        """
        LibraryThing errorMsg should NOT be 'This user doesn't exist'.
        
        Buggy behavior: errorMsg was "This user doesn't exist" which caused false positives.
        Fixed behavior: errorMsg is "Catalog your books online".
        """
        assert "LibraryThing" in data
        entry = data["LibraryThing"]
        old_error_msg = "This user doesn't exist"
        assert entry.get("errorMsg") != old_error_msg, (
            f"LibraryThing errorMsg should not be '{old_error_msg}' as it causes false positives. "
            f"Current value: {entry.get('errorMsg')!r}"
        )

    def test_librarything_error_msg_is_correct(self, data):
        """
        LibraryThing errorMsg should be 'Catalog your books online'.
        
        Fixed behavior: errorMsg is updated to a string that correctly identifies
        when a user does not exist on LibraryThing.
        """
        assert "LibraryThing" in data
        entry = data["LibraryThing"]
        expected_error_msg = "Catalog your books online"
        assert entry.get("errorMsg") == expected_error_msg, (
            f"LibraryThing errorMsg should be '{expected_error_msg}' but got: "
            f"{entry.get('errorMsg')!r}"
        )

    def test_librarything_error_type(self, data):
        """LibraryThing should use 'message' errorType."""
        assert "LibraryThing" in data
        entry = data["LibraryThing"]
        assert entry.get("errorType") == "message", (
            f"LibraryThing errorType should be 'message' but got: {entry.get('errorType')!r}"
        )


class TestFreeCodeCampFalsePositiveFix:
    """Tests that freecodecamp detection method is fixed to prevent false positives."""

    def test_freecodecamp_present(self, data):
        """freecodecamp should still be present in data.json."""
        assert "freecodecamp" in data, "freecodecamp should be present in data.json"

    def test_freecodecamp_error_type_is_status_code(self, data):
        """
        freecodecamp errorType should be 'status_code', not 'message'.
        
        Buggy behavior: errorType was "message" with errorMsg "{}" (the username itself),
        which caused false positives.
        Fixed behavior: errorType is "status_code" using the API probe URL.
        """
        assert "freecodecamp" in data
        entry = data["freecodecamp"]
        assert entry.get("errorType") == "status_code", (
            f"freecodecamp errorType should be 'status_code' but got: "
            f"{entry.get('errorType')!r}. "
            "The old 'message' errorType with errorMsg '{{}}' caused false positives."
        )

    def test_freecodecamp_no_username_as_error_msg(self, data):
        """
        freecodecamp should NOT have errorMsg set to '{}' (the username placeholder).
        
        Buggy behavior: errorMsg was "{}" which would match the username in any response,
        causing false positives.
        """
        assert "freecodecamp" in data
        entry = data["freecodecamp"]
        error_msg = entry.get("errorMsg")
        assert error_msg != "{}", (
            "freecodecamp errorMsg should not be '{}' (username placeholder) as it "
            "causes false positives - any page containing the username would match."
        )

    def test_freecodecamp_has_url_probe(self, data):
        """
        freecodecamp should use the API probe URL for detection.
        
        Fixed behavior: Uses urlProbe pointing to the API endpoint.
        """
        assert "freecodecamp" in data
        entry = data["freecodecamp"]
        url_probe = entry.get("urlProbe", "")
        assert "api.freecodecamp.org" in url_probe, (
            f"freecodecamp should use the API probe URL but got: {url_probe!r}"
        )
