# Suggested file path: tests/test_trip_false_positive_regression.py

"""
Regression test for GitHub Issue #325 / PR #328:
False positive on Trip Skyscanner due to incorrect error detection method.

The bug: Trip site entry used errorType "message" with errorMsg "Page not found",
which caused false positives. The fix converts it to use "status_code" detection.
"""

import json
import os
import sys
import unittest

# Determine the path to data.json relative to this test file
TEST_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(TEST_DIR)
DATA_JSON_PATH = os.path.join(PROJECT_ROOT, "data.json")

# Also check if data.json is in the same directory as this test
if not os.path.exists(DATA_JSON_PATH):
    DATA_JSON_PATH = os.path.join(TEST_DIR, "data.json")

# Try current working directory as fallback
if not os.path.exists(DATA_JSON_PATH):
    DATA_JSON_PATH = "data.json"


class TestTripFalsePositiveRegression(unittest.TestCase):
    """
    Regression tests for Issue #325: False positive on Trip Skyscanner.
    
    The bug was that Trip used errorType "message" with errorMsg "Page not found",
    which caused false positives. The fix uses errorType "status_code" instead.
    """

    def setUp(self):
        """Load the data.json file."""
        self.assertTrue(
            os.path.exists(DATA_JSON_PATH),
            f"data.json not found at {DATA_JSON_PATH}"
        )
        with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def test_trip_entry_exists(self):
        """Verify that the Trip entry exists in data.json."""
        self.assertIn("Trip", self.data, "Trip entry should exist in data.json")

    def test_trip_uses_status_code_error_type(self):
        """
        Trip should use 'status_code' errorType, not 'message'.
        
        BUG: Trip used errorType "message" which caused false positives.
        FIX: Trip now uses errorType "status_code" for more reliable detection.
        
        This test FAILS on buggy code (errorType == "message") and
        PASSES on fixed code (errorType == "status_code").
        """
        trip_data = self.data.get("Trip", {})
        error_type = trip_data.get("errorType")
        self.assertEqual(
            error_type,
            "status_code",
            f"Trip should use 'status_code' errorType to avoid false positives, "
            f"but found: '{error_type}'. "
            f"This is the regression for Issue #325 where Trip gave false positives "
            f"due to using 'message' error detection."
        )

    def test_trip_does_not_use_message_error_type(self):
        """
        Trip should NOT use 'message' errorType.
        
        The old buggy configuration used errorType "message" with 
        errorMsg "Page not found" which caused false positives.
        
        This test FAILS on buggy code and PASSES on fixed code.
        """
        trip_data = self.data.get("Trip", {})
        error_type = trip_data.get("errorType")
        self.assertNotEqual(
            error_type,
            "message",
            "Trip should NOT use 'message' errorType as it causes false positives "
            "(Issue #325). It should use 'status_code' instead."
        )

    def test_trip_does_not_have_error_msg_field(self):
        """
        Trip should NOT have an 'errorMsg' field after the fix.
        
        The buggy version had: errorMsg: "Page not found"
        The fixed version removes this field entirely.
        
        This test FAILS on buggy code and PASSES on fixed code.
        """
        trip_data = self.data.get("Trip", {})
        self.assertNotIn(
            "errorMsg",
            trip_data,
            "Trip should not have an 'errorMsg' field. "
            "The buggy version had errorMsg='Page not found' which caused "
            "false positives (Issue #325). The fix removes this field and "
            "uses status_code detection instead."
        )

    def test_trip_has_required_fields(self):
        """
        Trip entry should have required fields for status_code detection.
        """
        trip_data = self.data.get("Trip", {})
        required_fields = ["errorType", "url", "urlMain"]
        for field in required_fields:
            self.assertIn(
                field,
                trip_data,
                f"Trip entry should have '{field}' field"
            )

    def test_trip_url_format(self):
        """
        Verify Trip URL format is correct for user profile lookup.
        """
        trip_data = self.data.get("Trip", {})
        url = trip_data.get("url", "")
        self.assertIn(
            "trip.skyscanner.com",
            url,
            "Trip URL should reference trip.skyscanner.com"
        )
        self.assertIn(
            "{}",
            url,
            "Trip URL should contain '{}' placeholder for username"
        )


class TestVersionAfterFix(unittest.TestCase):
    """
    Test that the version number reflects the fix (0.8.7).
    """

    def test_sherlock_version_is_updated(self):
        """
        After fixing the Trip false positive (PR #328), version should be 0.8.7.
        
        This test FAILS on buggy code (version 0.8.6) and 
        PASSES on fixed code (version 0.8.7).
        """
        sherlock_path = os.path.join(PROJECT_ROOT, "sherlock.py")
        if not os.path.exists(sherlock_path):
            sherlock_path = "sherlock.py"

        if not os.path.exists(sherlock_path):
            self.skipTest("sherlock.py not found, skipping version test")

        with open(sherlock_path, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertIn(
            '__version__ = "0.8.7"',
            content,
            "sherlock.py version should be 0.8.7 after the Trip false positive fix (PR #328). "
            "Found version 0.8.6 indicates buggy code."
        )


class TestDataJsonTripConfiguration(unittest.TestCase):
    """
    Comprehensive configuration tests for Trip in data.json.
    """

    def setUp(self):
        """Load the data.json file."""
        if not os.path.exists(DATA_JSON_PATH):
            self.skipTest(f"data.json not found at {DATA_JSON_PATH}")
        with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def test_trip_configuration_matches_fixed_version(self):
        """
        Comprehensive test that Trip configuration matches the fixed version.
        
        Fixed version should have:
        - errorType: "status_code"  (NOT "message")
        - NO errorMsg field
        - rank: 2558
        - url containing trip.skyscanner.com
        
        This test FAILS on buggy code and PASSES on fixed code.
        """
        trip_data = self.data.get("Trip", {})

        # Must use status_code
        self.assertEqual(
            trip_data.get("errorType"),
            "status_code",
            "Trip errorType must be 'status_code' (not 'message') to prevent false positives"
        )

        # Must NOT have errorMsg
        self.assertNotIn(
            "errorMsg",
            trip_data,
            "Trip must not have 'errorMsg' field in fixed version"
        )

    def test_buggy_trip_configuration_is_absent(self):
        """
        Verify the specific buggy configuration is not present.
        
        The buggy config had:
          "errorMsg": "Page not found",
          "errorType": "message"
        
        This test FAILS on buggy code and PASSES on fixed code.
        """
        trip_data = self.data.get("Trip", {})
        
        # The buggy combination: errorType=message AND errorMsg="Page not found"
        has_buggy_error_type = trip_data.get("errorType") == "message"
        has_buggy_error_msg = trip_data.get("errorMsg") == "Page not found"
        
        self.assertFalse(
            has_buggy_error_type and has_buggy_error_msg,
            "Trip has the buggy configuration that causes false positives! "
            "errorType='message' with errorMsg='Page not found' was causing "
            "false positives on Trip Skyscanner (Issue #325). "
            "Fix: use errorType='status_code' instead."
        )


if __name__ == "__main__":
    unittest.main()
