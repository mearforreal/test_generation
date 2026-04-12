# Suggested file path: tests/test_hackerearth_config.py

"""
Regression test for GitHub Issue #2642:
False positive for HackerEarth - errorType was wrongly declared as 'message'
instead of 'status_code'.

This test FAILS on the buggy code (where errorType is 'message' and errorMsg
is '404. URL not found.') and PASSES on the fixed code (where errorType is
'status_code' and errorMsg is removed).
"""

import json
import os
import unittest


class TestHackerEarthConfig(unittest.TestCase):
    """Tests to verify HackerEarth configuration is correct in data.json"""

    def setUp(self):
        """Load the data.json file."""
        # Try to find data.json relative to this test file or the project root
        possible_paths = [
            os.path.join(os.path.dirname(__file__), '..', 'sherlock_project', 'resources', 'data.json'),
            os.path.join(os.path.dirname(__file__), 'sherlock_project', 'resources', 'data.json'),
            os.path.join(os.path.dirname(__file__), '..', 'resources', 'data.json'),
            os.path.join('sherlock_project', 'resources', 'data.json'),
            os.path.join('resources', 'data.json'),
        ]

        self.data = None
        for path in possible_paths:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                break

        if self.data is None:
            self.fail("Could not find data.json in expected locations")

    def test_hackerearth_exists_in_data(self):
        """HackerEarth entry should exist in data.json"""
        self.assertIn('HackerEarth', self.data,
                      "HackerEarth entry is missing from data.json")

    def test_hackerearth_error_type_is_status_code(self):
        """
        Regression test for Issue #2642:
        HackerEarth errorType must be 'status_code', not 'message'.
        The bug caused false positives because HackerEarth responds with
        HTTP status codes (not message-based errors) for non-existent users.
        """
        hackerearth = self.data.get('HackerEarth', {})
        error_type = hackerearth.get('errorType')

        self.assertEqual(
            error_type,
            'status_code',
            f"HackerEarth errorType should be 'status_code' but got '{error_type}'. "
            f"This was the bug in issue #2642 causing false positives."
        )

    def test_hackerearth_does_not_use_message_error_type(self):
        """
        HackerEarth must NOT use 'message' as errorType.
        Using 'message' caused false positives since HackerEarth uses
        HTTP status codes, not message-based error detection.
        """
        hackerearth = self.data.get('HackerEarth', {})
        error_type = hackerearth.get('errorType')

        self.assertNotEqual(
            error_type,
            'message',
            "HackerEarth errorType must not be 'message'. "
            "Issue #2642: HackerEarth responds with status codes, not message-based errors. "
            "Using 'message' causes false positives."
        )

    def test_hackerearth_does_not_have_error_msg_with_404_url_not_found(self):
        """
        Regression test for Issue #2642:
        The buggy config had errorMsg set to '404. URL not found.' which was incorrect.
        The fixed version removes errorMsg entirely since status_code is used.
        """
        hackerearth = self.data.get('HackerEarth', {})

        # The buggy version had this specific errorMsg that caused false positives
        error_msg = hackerearth.get('errorMsg')

        self.assertNotEqual(
            error_msg,
            '404. URL not found.',
            "HackerEarth errorMsg should not be '404. URL not found.' - "
            "this was the buggy configuration from issue #2642."
        )

    def test_hackerearth_no_errormsg_when_using_status_code(self):
        """
        When errorType is 'status_code', errorMsg should not be present
        as it is irrelevant and the buggy version had it set incorrectly.
        """
        hackerearth = self.data.get('HackerEarth', {})
        error_type = hackerearth.get('errorType')

        if error_type == 'status_code':
            # errorMsg should not be present when using status_code detection
            self.assertNotIn(
                'errorMsg',
                hackerearth,
                "HackerEarth should not have errorMsg when errorType is 'status_code'. "
                "The presence of errorMsg with errorType='message' was the root cause of issue #2642."
            )

    def test_hackerearth_has_required_fields(self):
        """HackerEarth entry should have all required fields."""
        hackerearth = self.data.get('HackerEarth', {})

        self.assertIn('errorType', hackerearth,
                      "HackerEarth must have 'errorType' field")
        self.assertIn('url', hackerearth,
                      "HackerEarth must have 'url' field")
        self.assertIn('urlMain', hackerearth,
                      "HackerEarth must have 'urlMain' field")
        self.assertIn('username_claimed', hackerearth,
                      "HackerEarth must have 'username_claimed' field")

    def test_hackerearth_url_format(self):
        """HackerEarth URL should contain the username placeholder."""
        hackerearth = self.data.get('HackerEarth', {})
        url = hackerearth.get('url', '')

        self.assertIn('{}', url,
                      "HackerEarth URL must contain '{}' placeholder for username")
        self.assertIn('hackerearth.com', url,
                      "HackerEarth URL must contain 'hackerearth.com'")


if __name__ == '__main__':
    unittest.main()
