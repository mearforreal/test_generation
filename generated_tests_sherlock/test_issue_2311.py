# Suggested file path: tests/test_vlr_gg_support.py

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file in the project."""
    # Try common paths
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock_project', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock_project', 'resources', 'data.json'),
        os.path.join('sherlock_project', 'resources', 'data.json'),
        os.path.join('sherlock', 'resources', 'data.json'),
    ]
    for path in possible_paths:
        if os.path.exists(path):
            return os.path.abspath(path)
    raise FileNotFoundError("Could not find data.json in any expected location")


@pytest.fixture
def data():
    """Load the data.json file."""
    path = get_data_json_path()
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestVLRggSupport:
    """Regression tests for VLR.gg support (Issue #2311, PR #2310)."""

    def test_vlr_entry_exists(self, data):
        """
        Test that VLR.gg entry exists in data.json.
        
        This test FAILS on buggy code (missing VLR entry) and
        PASSES on fixed code (VLR entry added).
        """
        assert "VLR" in data, (
            "VLR.gg entry is missing from data.json. "
            "This was added in PR #2310 to support VLR.gg (Issue #2311)."
        )

    def test_vlr_url_is_correct(self, data):
        """
        Test that VLR.gg URL is correctly configured.
        """
        assert "VLR" in data, "VLR entry missing from data.json"
        vlr = data["VLR"]
        assert vlr.get("url") == "https://www.vlr.gg/user/{}", (
            f"VLR URL is incorrect. Expected 'https://www.vlr.gg/user/{{}}', "
            f"got '{vlr.get('url')}'"
        )

    def test_vlr_url_main_is_correct(self, data):
        """
        Test that VLR.gg urlMain is correctly configured.
        """
        assert "VLR" in data, "VLR entry missing from data.json"
        vlr = data["VLR"]
        assert vlr.get("urlMain") == "https://www.vlr.gg", (
            f"VLR urlMain is incorrect. Expected 'https://www.vlr.gg', "
            f"got '{vlr.get('urlMain')}'"
        )

    def test_vlr_error_type_is_status_code(self, data):
        """
        Test that VLR.gg uses status_code error detection.
        """
        assert "VLR" in data, "VLR entry missing from data.json"
        vlr = data["VLR"]
        assert vlr.get("errorType") == "status_code", (
            f"VLR errorType is incorrect. Expected 'status_code', "
            f"got '{vlr.get('errorType')}'"
        )

    def test_vlr_username_claimed_is_set(self, data):
        """
        Test that VLR.gg has a username_claimed value set.
        """
        assert "VLR" in data, "VLR entry missing from data.json"
        vlr = data["VLR"]
        assert "username_claimed" in vlr, "VLR entry is missing 'username_claimed' field"
        assert vlr.get("username_claimed") == "optms", (
            f"VLR username_claimed is incorrect. Expected 'optms', "
            f"got '{vlr.get('username_claimed')}'"
        )

    def test_vlr_entry_has_required_fields(self, data):
        """
        Test that VLR.gg entry has all required fields.
        """
        assert "VLR" in data, "VLR entry missing from data.json"
        vlr = data["VLR"]
        required_fields = ["errorType", "url", "urlMain", "username_claimed"]
        for field in required_fields:
            assert field in vlr, (
                f"VLR entry is missing required field: '{field}'"
            )

    def test_vlr_url_contains_placeholder(self, data):
        """
        Test that VLR.gg URL contains the username placeholder {}.
        """
        assert "VLR" in data, "VLR entry missing from data.json"
        vlr = data["VLR"]
        url = vlr.get("url", "")
        assert "{}" in url, (
            f"VLR URL does not contain username placeholder '{{}}'. URL: '{url}'"
        )

    def test_data_json_contains_vlr_gg_site(self, data):
        """
        High-level test: VLR.gg (vlr.gg) must be supported.
        
        This is the primary regression test for Issue #2311.
        It FAILS on buggy code and PASSES on fixed code.
        """
        vlr_sites = [
            key for key, val in data.items()
            if isinstance(val, dict) and "vlr.gg" in val.get("urlMain", "")
        ]
        assert len(vlr_sites) > 0, (
            "No VLR.gg site found in data.json. "
            "VLR.gg support was requested in Issue #2311 and added in PR #2310. "
            "Please ensure an entry with urlMain containing 'vlr.gg' exists."
        )
