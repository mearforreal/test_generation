# Suggested file path: tests/test_google_developer_support.py

import json
import os
import pytest

# Path to the data.json file relative to the project root
DATA_JSON_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "sherlock", "resources", "data.json"
)


@pytest.fixture
def data():
    with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


class TestGoogleDeveloperSupport:
    """Regression tests for GitHub Issue #1504 - Add Support for Google Developers"""

    def test_google_developer_site_exists(self, data):
        """Test that 'Google Developer' entry exists in data.json (Issue #1504)"""
        assert "Google Developer" in data, (
            "Google Developer site should be present in data.json but is missing. "
            "This was added in PR #1506 to fix Issue #1504."
        )

    def test_google_developer_url(self, data):
        """Test that 'Google Developer' has the correct profile URL"""
        assert "Google Developer" in data
        entry = data["Google Developer"]
        assert entry.get("url") == "https://g.dev/{}", (
            f"Expected URL 'https://g.dev/{{}}' but got '{entry.get('url')}'"
        )

    def test_google_developer_url_main(self, data):
        """Test that 'Google Developer' has the correct main URL"""
        assert "Google Developer" in data
        entry = data["Google Developer"]
        assert entry.get("urlMain") == "https://g.dev/", (
            f"Expected urlMain 'https://g.dev/' but got '{entry.get('urlMain')}'"
        )

    def test_google_developer_error_type(self, data):
        """Test that 'Google Developer' has the correct error type"""
        assert "Google Developer" in data
        entry = data["Google Developer"]
        assert entry.get("errorType") == "message", (
            f"Expected errorType 'message' but got '{entry.get('errorType')}'"
        )

    def test_google_developer_error_msg(self, data):
        """Test that 'Google Developer' has the correct error message"""
        assert "Google Developer" in data
        entry = data["Google Developer"]
        assert entry.get("errorMsg") == "Sorry, the profile was not found.", (
            f"Expected errorMsg 'Sorry, the profile was not found.' but got '{entry.get('errorMsg')}'"
        )

    def test_google_developer_username_claimed(self, data):
        """Test that 'Google Developer' has a claimed username set"""
        assert "Google Developer" in data
        entry = data["Google Developer"]
        assert entry.get("username_claimed") == "blue", (
            f"Expected username_claimed 'blue' but got '{entry.get('username_claimed')}'"
        )

    def test_google_developer_username_unclaimed(self, data):
        """Test that 'Google Developer' has an unclaimed username set"""
        assert "Google Developer" in data
        entry = data["Google Developer"]
        assert entry.get("username_unclaimed") == "noonewouldeverusethis7", (
            f"Expected username_unclaimed 'noonewouldeverusethis7' but got '{entry.get('username_unclaimed')}'"
        )

    def test_data_json_is_valid_json(self):
        """Test that data.json is valid JSON (no trailing newline issues)"""
        with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
            content = f.read()
        # Should be parseable as JSON
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError as e:
            pytest.fail(f"data.json is not valid JSON: {e}")
        assert isinstance(parsed, dict), "data.json root should be a dict"

    def test_site_count_includes_new_entries(self, data):
        """Test that the total number of sites includes Google Developer"""
        # The fix adds Google Developer (and others), bringing count from 350 to 354
        # At minimum, we verify Google Developer is included
        site_names = list(data.keys())
        assert "Google Developer" in site_names, (
            "Google Developer must be in the list of sites"
        )
        # The count should be at least 351 (original 350 + Google Developer)
        assert len(site_names) >= 351, (
            f"Expected at least 351 sites after adding Google Developer, got {len(site_names)}"
        )

    def test_hashnode_site_exists(self, data):
        """Test that 'Hashnode' entry still exists in data.json after reordering"""
        assert "Hashnode" in data, (
            "Hashnode site should be present in data.json"
        )

    def test_bongacams_has_isnsfw_before_url(self, data):
        """Test that BongaCams has isNSFW field present"""
        assert "BongaCams" in data
        entry = data["BongaCams"]
        assert entry.get("isNSFW") is True, (
            f"BongaCams should have isNSFW=true, got '{entry.get('isNSFW')}'"
        )

    def test_onlyfans_has_isnsfw(self, data):
        """Test that OnlyFans has isNSFW field present"""
        assert "OnlyFans" in data
        entry = data["OnlyFans"]
        assert entry.get("isNSFW") is True, (
            f"OnlyFans should have isNSFW=true, got '{entry.get('isNSFW')}'"
        )
