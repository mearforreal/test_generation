# Suggested file path: tests/test_onlyfans_false_positive.py

"""
Regression test for GitHub Issue #1174: False Positive - OnlyFans

Tests that the OnlyFans entry in data.json has a `urlProbe` field pointing to
the API endpoint, which prevents false positives when checking random/nonexistent
usernames.

The bug: OnlyFans profile pages return HTTP 200 for non-existent users (the page
renders but shows no user), causing false positives when using status_code error
detection on the profile URL.

The fix: Add `urlProbe` pointing to the API endpoint which returns proper 404
for non-existent users.
"""

import json
import os
import unittest


class TestOnlyFansFalsePositiveFix(unittest.TestCase):
    """Regression tests for the OnlyFans false positive bug (Issue #1174)."""

    def setUp(self):
        """Load the data.json file."""
        # Try to find data.json relative to this test file or common locations
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        possible_paths = [
            os.path.join(base_dir, "sherlock", "resources", "data.json"),
            os.path.join(base_dir, "resources", "data.json"),
            os.path.join(base_dir, "data.json"),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sherlock", "resources", "data.json"),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resources", "data.json"),
        ]
        
        self.data_json_path = None
        for path in possible_paths:
            if os.path.exists(path):
                self.data_json_path = path
                break
        
        if self.data_json_path is None:
            self.fail(
                "Could not find data.json. Tried paths: {}".format(possible_paths)
            )
        
        with open(self.data_json_path, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def test_onlyfans_exists_in_data(self):
        """Verify OnlyFans entry exists in data.json."""
        self.assertIn(
            "OnlyFans",
            self.data,
            "OnlyFans entry should exist in data.json"
        )

    def test_onlyfans_has_url_probe(self):
        """
        Regression test for Issue #1174: OnlyFans false positive.
        
        The fix requires adding a `urlProbe` field that points to the API endpoint.
        Without `urlProbe`, the profile URL returns HTTP 200 for non-existent users,
        causing false positives.
        
        This test FAILS on the buggy code (no urlProbe) and PASSES on the fixed code.
        """
        onlyfans_entry = self.data.get("OnlyFans", {})
        
        self.assertIn(
            "urlProbe",
            onlyfans_entry,
            "OnlyFans entry must have a 'urlProbe' field to avoid false positives. "
            "Without urlProbe, the profile URL returns HTTP 200 for non-existent users. "
            "See Issue #1174 and PR #1175."
        )

    def test_onlyfans_url_probe_uses_api(self):
        """
        Verify that the OnlyFans urlProbe points to the API endpoint.
        
        The fix specifies using the API endpoint (onlyfans.com/api2/v2/users/{})
        which correctly returns 404 for non-existent users.
        """
        onlyfans_entry = self.data.get("OnlyFans", {})
        url_probe = onlyfans_entry.get("urlProbe", "")
        
        self.assertIn(
            "api2",
            url_probe,
            "OnlyFans urlProbe should point to the API endpoint containing 'api2'. "
            "Got: '{}'".format(url_probe)
        )

    def test_onlyfans_url_probe_format(self):
        """
        Verify that the OnlyFans urlProbe has the correct format with username placeholder.
        """
        onlyfans_entry = self.data.get("OnlyFans", {})
        url_probe = onlyfans_entry.get("urlProbe", "")
        
        self.assertIn(
            "{}",
            url_probe,
            "OnlyFans urlProbe should contain '{{}}' as username placeholder. "
            "Got: '{}'".format(url_probe)
        )

    def test_onlyfans_url_probe_is_api_users_endpoint(self):
        """
        Verify the exact API endpoint used in the fix.
        
        Per PR #1175, the urlProbe should be:
        https://onlyfans.com/api2/v2/users/{}
        """
        onlyfans_entry = self.data.get("OnlyFans", {})
        url_probe = onlyfans_entry.get("urlProbe", "")
        
        expected_probe = "https://onlyfans.com/api2/v2/users/{}"
        
        self.assertEqual(
            url_probe,
            expected_probe,
            "OnlyFans urlProbe should be '{}' to fix the false positive issue. "
            "Got: '{}'".format(expected_probe, url_probe)
        )

    def test_onlyfans_error_type_is_status_code(self):
        """
        Verify that OnlyFans still uses status_code error detection.
        The urlProbe endpoint should return proper status codes (200 vs 404).
        """
        onlyfans_entry = self.data.get("OnlyFans", {})
        error_type = onlyfans_entry.get("errorType", "")
        
        self.assertEqual(
            error_type,
            "status_code",
            "OnlyFans should use 'status_code' error detection. Got: '{}'".format(error_type)
        )

    def test_onlyfans_profile_url_unchanged(self):
        """
        Verify that the main profile URL is still present and correct.
        The fix should only add urlProbe, not change the existing url.
        """
        onlyfans_entry = self.data.get("OnlyFans", {})
        url = onlyfans_entry.get("url", "")
        
        self.assertEqual(
            url,
            "https://onlyfans.com/{}",
            "OnlyFans profile URL should remain 'https://onlyfans.com/{{}}'. "
            "Got: '{}'".format(url)
        )

    def test_onlyfans_url_probe_differs_from_url(self):
        """
        Verify that urlProbe is different from url.
        If they were the same, the urlProbe would provide no benefit.
        """
        onlyfans_entry = self.data.get("OnlyFans", {})
        url = onlyfans_entry.get("url", "")
        url_probe = onlyfans_entry.get("urlProbe", "")
        
        # First check urlProbe exists
        self.assertTrue(
            url_probe,
            "OnlyFans must have a urlProbe field set."
        )
        
        self.assertNotEqual(
            url,
            url_probe,
            "OnlyFans urlProbe must be different from url. "
            "The urlProbe should point to the API endpoint to avoid false positives."
        )


class TestOnlyFansFalsePositiveDataIntegrity(unittest.TestCase):
    """Additional integrity tests for the OnlyFans data.json entry."""

    def setUp(self):
        """Load the data.json file."""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        possible_paths = [
            os.path.join(base_dir, "sherlock", "resources", "data.json"),
            os.path.join(base_dir, "resources", "data.json"),
            os.path.join(base_dir, "data.json"),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sherlock", "resources", "data.json"),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resources", "data.json"),
        ]
        
        self.data_json_path = None
        for path in possible_paths:
            if os.path.exists(path):
                self.data_json_path = path
                break
        
        if self.data_json_path is None:
            self.fail(
                "Could not find data.json. Tried paths: {}".format(possible_paths)
            )
        
        with open(self.data_json_path, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def test_onlyfans_has_required_fields(self):
        """Verify all required fields are present in the OnlyFans entry."""
        onlyfans_entry = self.data.get("OnlyFans", {})
        required_fields = ["errorType", "url", "urlMain", "username_claimed", "username_unclaimed"]
        
        for field in required_fields:
            self.assertIn(
                field,
                onlyfans_entry,
                "OnlyFans entry is missing required field: '{}'".format(field)
            )

    def test_data_json_is_valid(self):
        """Verify data.json is valid JSON and contains expected structure."""
        self.assertIsInstance(self.data, dict, "data.json should contain a JSON object")
        self.assertGreater(len(self.data), 0, "data.json should not be empty")


if __name__ == "__main__":
    unittest.main()
