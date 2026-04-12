# Suggested file path: tests/test_regression_235.py
"""Regression Test for Issue #235 / PR #248

This test verifies that:
1. The SherlockDetectTests class has the new test methods introduced in the fix
   (test_detect_true_via_message, test_detect_true_via_status_code,
    test_detect_true_via_response_url) and does NOT have the old
   monolithic test_detect_true method.
2. The test methods use site_data from the JSON (username_claimed /
   username_unclaimed) rather than hard-coded, potentially-stale usernames.
3. Each "true" detection test validates the site's errorType before running,
   ensuring the detection method matches expectations.
"""

import unittest
import inspect
import importlib


class TestRegressionIssue235(unittest.TestCase):
    """Regression tests that fail on the buggy code and pass on the fixed code."""

    def _get_sherlock_detect_tests_class(self):
        """Import and return the SherlockDetectTests class from tests.all."""
        module = importlib.import_module('tests.all')
        cls = getattr(module, 'SherlockDetectTests', None)
        self.assertIsNotNone(cls, "SherlockDetectTests class not found in tests.all")
        return cls

    def test_old_monolithic_test_detect_true_does_not_exist(self):
        """The old test_detect_true method should NOT exist in the fixed code.

        The buggy code had a single test_detect_true that checked multiple
        sites with hard-coded usernames (jack/Twitter, dfox/devRant, etc.).
        The fix replaced it with per-detection-method tests.

        FAILS on buggy code: test_detect_true exists.
        PASSES on fixed code: test_detect_true does not exist.
        """
        cls = self._get_sherlock_detect_tests_class()
        self.assertFalse(
            hasattr(cls, 'test_detect_true'),
            "test_detect_true should have been removed in the fix and replaced "
            "with per-detection-method tests (test_detect_true_via_message, etc.)"
        )

    def test_new_test_detect_true_via_message_exists(self):
        """The fixed code must have test_detect_true_via_message.

        FAILS on buggy code: method does not exist.
        PASSES on fixed code: method exists.
        """
        cls = self._get_sherlock_detect_tests_class()
        self.assertTrue(
            hasattr(cls, 'test_detect_true_via_message'),
            "test_detect_true_via_message should exist in the fixed code"
        )

    def test_new_test_detect_true_via_status_code_exists(self):
        """The fixed code must have test_detect_true_via_status_code.

        FAILS on buggy code: method does not exist.
        PASSES on fixed code: method exists.
        """
        cls = self._get_sherlock_detect_tests_class()
        self.assertTrue(
            hasattr(cls, 'test_detect_true_via_status_code'),
            "test_detect_true_via_status_code should exist in the fixed code"
        )

    def test_new_test_detect_true_via_response_url_exists(self):
        """The fixed code must have test_detect_true_via_response_url.

        FAILS on buggy code: method does not exist.
        PASSES on fixed code: method exists.
        """
        cls = self._get_sherlock_detect_tests_class()
        self.assertTrue(
            hasattr(cls, 'test_detect_true_via_response_url'),
            "test_detect_true_via_response_url should exist in the fixed code"
        )

    def test_detect_false_via_message_uses_site_data_not_hardcoded_username(self):
        """test_detect_false_via_message must use site_data['username_unclaimed'].

        The buggy code used a hard-coded string
        'jackkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk' for the unclaimed username.
        The fix uses site_data["username_unclaimed"] from the JSON data.

        FAILS on buggy code: hard-coded username found in source.
        PASSES on fixed code: dynamic site_data lookup is used.
        """
        cls = self._get_sherlock_detect_tests_class()
        self.assertTrue(
            hasattr(cls, 'test_detect_false_via_message'),
            "test_detect_false_via_message should exist"
        )
        source = inspect.getsource(cls.test_detect_false_via_message)
        # The buggy version had this hard-coded username
        self.assertNotIn(
            'jackkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk',
            source,
            "test_detect_false_via_message should not use hard-coded username; "
            "it should use site_data['username_unclaimed']"
        )
        # The fixed version uses username_unclaimed from site_data
        self.assertIn(
            'username_unclaimed',
            source,
            "test_detect_false_via_message should use site_data['username_unclaimed']"
        )

    def test_detect_false_via_status_code_uses_site_data_not_hardcoded_username(self):
        """test_detect_false_via_status_code must use site_data['username_unclaimed'].

        FAILS on buggy code: hard-coded username found in source.
        PASSES on fixed code: dynamic site_data lookup is used.
        """
        cls = self._get_sherlock_detect_tests_class()
        self.assertTrue(
            hasattr(cls, 'test_detect_false_via_status_code'),
            "test_detect_false_via_status_code should exist"
        )
        source = inspect.getsource(cls.test_detect_false_via_status_code)
        self.assertNotIn(
            'jackkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk',
            source,
            "test_detect_false_via_status_code should not use hard-coded username; "
            "it should use site_data['username_unclaimed']"
        )
        self.assertIn(
            'username_unclaimed',
            source,
            "test_detect_false_via_status_code should use site_data['username_unclaimed']"
        )

    def test_detect_false_via_response_url_uses_site_data_not_hardcoded_username(self):
        """test_detect_false_via_response_url must use site_data['username_unclaimed'].

        The buggy code checked 'Pinterest' with a hard-coded long username.
        The fix uses Quora and reads from site_data["username_unclaimed"].

        FAILS on buggy code: hard-coded username found in source.
        PASSES on fixed code: dynamic site_data lookup is used.
        """
        cls = self._get_sherlock_detect_tests_class()
        self.assertTrue(
            hasattr(cls, 'test_detect_false_via_response_url'),
            "test_detect_false_via_response_url should exist"
        )
        source = inspect.getsource(cls.test_detect_false_via_response_url)
        self.assertNotIn(
            'jackkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk',
            source,
            "test_detect_false_via_response_url should not use hard-coded username; "
            "it should use site_data['username_unclaimed']"
        )
        self.assertIn(
            'username_unclaimed',
            source,
            "test_detect_false_via_response_url should use site_data['username_unclaimed']"
        )

    def test_detect_false_via_message_validates_error_type(self):
        """test_detect_false_via_message must assert on errorType.

        The fix adds a check: self.assertEqual("message", site_data["errorType"])
        to ensure the site's detection method hasn't changed.

        FAILS on buggy code: no errorType validation.
        PASSES on fixed code: errorType validation present.
        """
        cls = self._get_sherlock_detect_tests_class()
        source = inspect.getsource(cls.test_detect_false_via_message)
        self.assertIn(
            'errorType',
            source,
            "test_detect_false_via_message should validate errorType from site_data"
        )

    def test_detect_false_via_status_code_validates_error_type(self):
        """test_detect_false_via_status_code must assert on errorType.

        FAILS on buggy code: no errorType validation.
        PASSES on fixed code: errorType validation present.
        """
        cls = self._get_sherlock_detect_tests_class()
        source = inspect.getsource(cls.test_detect_false_via_status_code)
        self.assertIn(
            'errorType',
            source,
            "test_detect_false_via_status_code should validate errorType from site_data"
        )

    def test_detect_false_via_response_url_validates_error_type(self):
        """test_detect_false_via_response_url must assert on errorType.

        FAILS on buggy code: no errorType validation.
        PASSES on fixed code: errorType validation present.
        """
        cls = self._get_sherlock_detect_tests_class()
        source = inspect.getsource(cls.test_detect_false_via_response_url)
        self.assertIn(
            'errorType',
            source,
            "test_detect_false_via_response_url should validate errorType from site_data"
        )

    def test_travis_yml_runs_specific_test_class(self):
        """The .travis.yml script line must target SherlockDetectTests specifically.

        The buggy .travis.yml ran 'python -m unittest tests.all' which runs ALL
        tests including unreliable site-coverage tests.
        The fix changes it to 'python -m unittest tests.all.SherlockDetectTests'
        to only run the more reliable detection tests.

        FAILS on buggy code: travis.yml uses 'tests.all' without class specifier.
        PASSES on fixed code: travis.yml uses 'tests.all.SherlockDetectTests'.
        """
        try:
            with open('.travis.yml', 'r') as f:
                content = f.read()
        except FileNotFoundError:
            self.skipTest(".travis.yml not found in current directory")

        # Find the script section line
        script_lines = [
            line.strip() for line in content.splitlines()
            if 'python -m unittest' in line
        ]
        self.assertTrue(
            len(script_lines) > 0,
            "No 'python -m unittest' line found in .travis.yml"
        )

        for line in script_lines:
            self.assertIn(
                'tests.all.SherlockDetectTests',
                line,
                f"The travis.yml test command should target 'tests.all.SherlockDetectTests' "
                f"specifically, not just 'tests.all'. Found: {line!r}"
            )


if __name__ == '__main__':
    unittest.main()
