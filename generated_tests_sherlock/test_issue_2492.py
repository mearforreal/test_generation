# Suggested file path: tests/test_regression_2492.py

"""
Regression tests for GitHub Issue #2492 and PR #2493:
- Pychess support added to data.json
- TorrentGalaxy removed from data.json
- README.md fix for align attribute
"""

import json
import os
import pytest

# Path to the data.json file relative to the project root
DATA_JSON_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "sherlock_project", "resources", "data.json"
)

README_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "docs", "README.md"
)


@pytest.fixture(scope="module")
def data():
    with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


class TestPychessSupport:
    """Tests that Pychess site is present in data.json (Issue #2492)."""

    def test_pychess_entry_exists(self, data):
        """Pychess should be present in data.json after the fix."""
        assert "Pychess" in data, (
            "Pychess entry is missing from data.json. "
            "Expected it to be added as part of Issue #2492 fix."
        )

    def test_pychess_error_type(self, data):
        """Pychess entry should have errorType set to 'message'."""
        assert "Pychess" in data
        assert data["Pychess"]["errorType"] == "message", (
            f"Expected errorType 'message', got {data['Pychess'].get('errorType')}"
        )

    def test_pychess_error_msg(self, data):
        """Pychess entry should have errorMsg set to '404'."""
        assert "Pychess" in data
        assert data["Pychess"]["errorMsg"] == "404", (
            f"Expected errorMsg '404', got {data['Pychess'].get('errorMsg')}"
        )

    def test_pychess_url(self, data):
        """Pychess entry should have correct URL."""
        assert "Pychess" in data
        assert data["Pychess"]["url"] == "https://www.pychess.org/@/{}", (
            f"Expected url 'https://www.pychess.org/@/{{}}', got {data['Pychess'].get('url')}"
        )

    def test_pychess_url_main(self, data):
        """Pychess entry should have correct urlMain."""
        assert "Pychess" in data
        assert data["Pychess"]["urlMain"] == "https://www.pychess.org", (
            f"Expected urlMain 'https://www.pychess.org', got {data['Pychess'].get('urlMain')}"
        )

    def test_pychess_username_claimed(self, data):
        """Pychess entry should have a username_claimed field."""
        assert "Pychess" in data
        assert "username_claimed" in data["Pychess"], (
            "Pychess entry is missing 'username_claimed' field."
        )
        assert data["Pychess"]["username_claimed"] == "gbtami", (
            f"Expected username_claimed 'gbtami', got {data['Pychess'].get('username_claimed')}"
        )


class TestTorrentGalaxyRemoved:
    """Tests that TorrentGalaxy is removed from data.json (PR #2493)."""

    def test_torrentgalaxy_removed(self, data):
        """TorrentGalaxy should NOT be present in data.json after the fix."""
        assert "TorrentGalaxy" not in data, (
            "TorrentGalaxy entry should have been removed from data.json "
            "as the site went offline (PR #2493)."
        )


class TestDataJsonValidity:
    """Tests that data.json is valid JSON and has required structure."""

    def test_data_json_is_valid_json(self):
        """data.json should be parseable as valid JSON (no trailing commas, etc.)."""
        with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError as e:
                pytest.fail(f"data.json is not valid JSON: {e}")
        assert isinstance(data, dict), "data.json root should be a JSON object."

    def test_cash_app_no_trailing_comma(self, data):
        """
        The Cash App entry had a trailing comma bug (before fix).
        Verify the JSON parses correctly - if it had a trailing comma,
        json.load would have failed. This test validates the fix indirectly.
        """
        # If we get here, JSON parsed correctly, which means no trailing comma issue
        assert "Cash App" in data, (
            "Cash App entry should be present in data.json."
        )

    def test_cash_app_username_claimed(self, data):
        """Cash App entry should have username_claimed set correctly."""
        assert "Cash App" in data
        assert data["Cash App"]["username_claimed"] == "hotdiggitydog", (
            f"Expected username_claimed 'hotdiggitydog', "
            f"got {data['Cash App'].get('username_claimed')}"
        )


class TestReadmeAlignAttribute:
    """Tests that README.md has correct HTML attribute syntax (docs fix)."""

    def test_readme_uses_quoted_align_attribute(self):
        """README.md should use align=\"center\" not align=center."""
        if not os.path.exists(README_PATH):
            pytest.skip(f"README.md not found at {README_PATH}")

        with open(README_PATH, "r", encoding="utf-8") as f:
            content = f.read()

        # The buggy version has <p align=center> (unquoted)
        assert "<p align=center>" not in content, (
            "README.md contains unquoted HTML attribute 'align=center'. "
            "It should be 'align=\"center\"' after the fix."
        )

    def test_readme_first_paragraph_has_quoted_align(self):
        """The first <p> tag in README.md should use align=\"center\"."""
        if not os.path.exists(README_PATH):
            pytest.skip(f"README.md not found at {README_PATH}")

        with open(README_PATH, "r", encoding="utf-8") as f:
            content = f.read()

        # After fix, the first <p> tag should be <p align="center">
        assert '<p align="center">' in content, (
            "README.md should contain '<p align=\"center\">' after the fix."
        )
