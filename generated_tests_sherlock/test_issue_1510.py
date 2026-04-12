# Suggested file path: tests/test_tumblr_site_regression.py

"""
Regression test for GitHub Issue #1510 / PR #1511
Tests that Tumblr is included in the data.json site list.
- FAILS on buggy code (Tumblr entry missing from data.json)
- PASSES on fixed code (Tumblr entry present in data.json)
"""

import json
import os
import pytest


def get_data_json_path():
    """Locate the data.json file relative to this test file."""
    # Try common locations relative to repo root
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(base_dir, "sherlock", "resources", "data.json"),
        os.path.join(base_dir, "data", "data.json"),
        os.path.join(base_dir, "resources", "data.json"),
        os.path.join(base_dir, "sherlock", "data.json"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    raise FileNotFoundError(
        f"Could not find data.json. Tried: {candidates}"
    )


@pytest.fixture(scope="module")
def site_data():
    path = get_data_json_path()
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


class TestTumblrSiteEntry:
    """Regression tests for Issue #1510: Add site tumblr.com"""

    def test_tumblr_exists_in_data_json(self, site_data):
        """Tumblr must be present as a key in data.json (fails if missing)."""
        assert "Tumblr" in site_data, (
            "Tumblr is not present in data.json. "
            "This is the regression introduced by Issue #1510 and fixed in PR #1511."
        )

    def test_tumblr_has_correct_url(self, site_data):
        """Tumblr entry must have the correct subdomain-based URL pattern."""
        assert "Tumblr" in site_data, "Tumblr entry is missing from data.json"
        url = site_data["Tumblr"].get("url", "")
        assert "tumblr.com" in url, (
            f"Tumblr URL '{url}' does not contain 'tumblr.com'"
        )
        # The URL should use the subdomain pattern: https://{}.tumblr.com/
        assert url.startswith("https://"), (
            f"Tumblr URL '{url}' should use HTTPS"
        )
        assert "{}" in url, (
            f"Tumblr URL '{url}' should contain '{{}}' placeholder for username"
        )

    def test_tumblr_has_correct_url_main(self, site_data):
        """Tumblr entry must have urlMain set to https://tumblr.com/."""
        assert "Tumblr" in site_data, "Tumblr entry is missing from data.json"
        url_main = site_data["Tumblr"].get("urlMain", "")
        assert "tumblr.com" in url_main, (
            f"Tumblr urlMain '{url_main}' does not contain 'tumblr.com'"
        )

    def test_tumblr_has_error_type(self, site_data):
        """Tumblr entry must have an errorType field."""
        assert "Tumblr" in site_data, "Tumblr entry is missing from data.json"
        assert "errorType" in site_data["Tumblr"], (
            "Tumblr entry is missing the 'errorType' field"
        )
        assert site_data["Tumblr"]["errorType"] == "status_code", (
            f"Expected errorType 'status_code', got '{site_data['Tumblr']['errorType']}'"
        )

    def test_tumblr_has_username_claimed(self, site_data):
        """Tumblr entry must have a username_claimed field."""
        assert "Tumblr" in site_data, "Tumblr entry is missing from data.json"
        assert "username_claimed" in site_data["Tumblr"], (
            "Tumblr entry is missing 'username_claimed' field"
        )
        assert site_data["Tumblr"]["username_claimed"], (
            "Tumblr 'username_claimed' should not be empty"
        )

    def test_tumblr_has_username_unclaimed(self, site_data):
        """Tumblr entry must have a username_unclaimed field."""
        assert "Tumblr" in site_data, "Tumblr entry is missing from data.json"
        assert "username_unclaimed" in site_data["Tumblr"], (
            "Tumblr entry is missing 'username_unclaimed' field"
        )
        assert site_data["Tumblr"]["username_unclaimed"], (
            "Tumblr 'username_unclaimed' should not be empty"
        )

    def test_tumblr_url_uses_subdomain_pattern(self, site_data):
        """Tumblr URL must use subdomain format: https://{}.tumblr.com/"""
        assert "Tumblr" in site_data, "Tumblr entry is missing from data.json"
        url = site_data["Tumblr"].get("url", "")
        # The username placeholder should appear before 'tumblr.com'
        # i.e., https://{}.tumblr.com/ not https://tumblr.com/{}
        placeholder_pos = url.find("{}")
        domain_pos = url.find("tumblr.com")
        assert placeholder_pos != -1, f"No {{}} placeholder found in URL: {url}"
        assert domain_pos != -1, f"'tumblr.com' not found in URL: {url}"
        assert placeholder_pos < domain_pos, (
            f"Username placeholder should appear before 'tumblr.com' in subdomain URL, "
            f"got: {url}"
        )
