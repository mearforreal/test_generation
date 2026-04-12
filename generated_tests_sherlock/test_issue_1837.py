# Suggested file path: sherlock/tests/test_regression_1837.py

"""Regression Tests for GitHub Issues #1837 and related fixes.

This module tests that:
1. The Quizlet entry uses 'status_code' errorType (not 'message' with 'Page Unavailable</title>')
2. AllMyLinks is NOT present in data.json (it was removed due to false positives)
3. The test suite uses 'minds' instead of 'AllMyLinks' for message-based detection tests
"""

import json
import os
import unittest


def load_data_json():
    """Load the main data.json file."""
    # Try several possible paths
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'resources', 'data.json'),
        'sherlock/resources/data.json',
        'data.json',
    ]
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    raise FileNotFoundError("Could not find data.json in expected locations")


class TestQuizletFalsePositiveFix(unittest.TestCase):
    """Tests for the Quizlet false positive fix (Issue #1837)."""

    def setUp(self):
        self.data = load_data_json()

    def test_quizlet_uses_status_code_error_type(self):
        """Quizlet should use 'status_code' errorType, not 'message'.
        
        Bug: Quizlet used errorType='message' with errorMsg='Page Unavailable</title>'
        which caused false positives for all usernames.
        Fix: Changed to errorType='status_code'.
        
        FAILS on buggy code (errorType='message'), PASSES on fixed code (errorType='status_code').
        """
        self.assertIn('Quizlet', self.data, "Quizlet entry should exist in data.json")
        quizlet_data = self.data['Quizlet']
        self.assertEqual(
            'status_code',
            quizlet_data['errorType'],
            "Quizlet errorType should be 'status_code' to fix false positives. "
            "The buggy version used errorType='message' which caused all usernames "
            "to appear as claimed (false positives)."
        )

    def test_quizlet_does_not_use_message_error_type(self):
        """Quizlet should NOT use 'message' errorType.
        
        The buggy version used errorType='message' with errorMsg='Page Unavailable</title>'
        which caused false positives.
        
        FAILS on buggy code, PASSES on fixed code.
        """
        self.assertIn('Quizlet', self.data, "Quizlet entry should exist in data.json")
        quizlet_data = self.data['Quizlet']
        self.assertNotEqual(
            'message',
            quizlet_data['errorType'],
            "Quizlet should not use errorType='message' as it caused false positives (Issue #1837)."
        )

    def test_quizlet_has_no_error_msg(self):
        """Quizlet entry should not have 'errorMsg' field after the fix.
        
        The buggy version had errorMsg='Page Unavailable</title>' which was causing
        false positives because the message matched even for non-existent users.
        
        FAILS on buggy code (has errorMsg), PASSES on fixed code (no errorMsg).
        """
        self.assertIn('Quizlet', self.data, "Quizlet entry should exist in data.json")
        quizlet_data = self.data['Quizlet']
        self.assertNotIn(
            'errorMsg',
            quizlet_data,
            "Quizlet should not have an 'errorMsg' field after the fix. "
            "The buggy errorMsg='Page Unavailable</title>' caused false positives."
        )


class TestAllMyLinksRemovedFromDataJson(unittest.TestCase):
    """Tests that AllMyLinks was removed from data.json due to false positives."""

    def setUp(self):
        self.data = load_data_json()

    def test_allmylinks_not_in_data_json(self):
        """AllMyLinks should NOT be present in data.json.
        
        AllMyLinks was causing false positives due to Cloudflare verification,
        so it was removed from data.json in PR #1843.
        
        FAILS on buggy code (AllMyLinks present), PASSES on fixed code (AllMyLinks absent).
        """
        self.assertNotIn(
            'AllMyLinks',
            self.data,
            "AllMyLinks should have been removed from data.json because it uses "
            "Cloudflare verification which causes all usernames to be reported as claimed (false positives)."
        )


class TestRemovedSitesForFalsePositives(unittest.TestCase):
    """Tests that sites removed for false positives are not in data.json."""

    def setUp(self):
        self.data = load_data_json()

    def test_enjin_not_in_data_json(self):
        """Enjin should NOT be present in data.json.
        
        Enjin was removed because it redirects on every request causing false positives.
        
        FAILS on buggy code (Enjin present), PASSES on fixed code (Enjin absent).
        """
        self.assertNotIn(
            'Enjin',
            self.data,
            "Enjin should have been removed from data.json due to false positives."
        )

    def test_irl_not_in_data_json(self):
        """IRL should NOT be present in data.json.
        
        IRL shut down as of June 27th, causing false positives.
        
        FAILS on buggy code (IRL present), PASSES on fixed code (IRL absent).
        """
        self.assertNotIn(
            'IRL',
            self.data,
            "IRL should have been removed from data.json as it shut down (Issue #1838)."
        )

    def test_gunsandammo_not_in_data_json(self):
        """GunsAndAmmo should NOT be present in data.json.
        
        GunsAndAmmo was removed due to false positives.
        
        FAILS on buggy code (GunsAndAmmo present), PASSES on fixed code (GunsAndAmmo absent).
        """
        self.assertNotIn(
            'GunsAndAmmo',
            self.data,
            "GunsAndAmmo should have been removed from data.json due to false positives."
        )

    def test_authorstream_not_in_data_json(self):
        """authorSTREAM should NOT be present in data.json.
        
        authorSTREAM domain is no longer in use, causing false positives (Issue #1835).
        
        FAILS on buggy code (authorSTREAM present), PASSES on fixed code (authorSTREAM absent).
        """
        self.assertNotIn(
            'authorSTREAM',
            self.data,
            "authorSTREAM should have been removed from data.json as the domain is no longer in use (Issue #1835)."
        )

    def test_jeuxvideo_not_in_data_json(self):
        """jeuxvideo should NOT be present in data.json.
        
        jeuxvideo was removed because the server responds with 520 status code (Issue #904).
        
        FAILS on buggy code (jeuxvideo present), PASSES on fixed code (jeuxvideo absent).
        """
        self.assertNotIn(
            'jeuxvideo',
            self.data,
            "jeuxvideo should have been removed from data.json due to server errors (Issue #904)."
        )


class TestMindsUsedInTestSuite(unittest.TestCase):
    """Tests that 'minds' is available and valid for use in the message detection tests."""

    def setUp(self):
        self.data = load_data_json()

    def test_minds_exists_in_data_json(self):
        """'minds' site should exist in data.json for use in message detection tests.
        
        The test suite was updated to use 'minds' instead of 'AllMyLinks' for
        message-based detection tests. 'minds' must be present in data.json.
        
        FAILS on buggy code if minds is absent (should be present), PASSES on fixed code.
        """
        self.assertIn(
            'minds',
            self.data,
            "'minds' site should be present in data.json as it's used for message detection tests."
        )

    def test_minds_uses_message_error_type(self):
        """'minds' site should use 'message' errorType.
        
        The test suite uses 'minds' for message-based detection tests.
        It must have errorType='message' for those tests to work correctly.
        
        PASSES on both buggy and fixed code IF minds is present with correct config.
        """
        if 'minds' not in self.data:
            self.skipTest("'minds' not found in data.json - covered by test_minds_exists_in_data_json")
        
        minds_data = self.data['minds']
        self.assertEqual(
            'message',
            minds_data['errorType'],
            "'minds' site should use errorType='message' for use in message detection tests."
        )


class TestTestSuiteReferencesMindsNotAllMyLinks(unittest.TestCase):
    """Tests that the test suite file uses 'minds' not 'AllMyLinks'."""

    def _find_test_file(self):
        """Find the all.py test file."""
        possible_paths = [
            os.path.join(os.path.dirname(__file__), 'all.py'),
            os.path.join(os.path.dirname(__file__), '..', 'tests', 'all.py'),
            'sherlock/tests/all.py',
            'tests/all.py',
        ]
        for path in possible_paths:
            if os.path.exists(path):
                return path
        return None

    def test_all_py_uses_minds_not_allmylinks(self):
        """The all.py test file should reference 'minds' not 'AllMyLinks'.
        
        After the fix, the test suite was updated to use 'minds' instead of
        'AllMyLinks' since AllMyLinks was removed from data.json.
        
        FAILS on buggy code (references 'AllMyLinks'), PASSES on fixed code (references 'minds').
        """
        test_file_path = self._find_test_file()
        if test_file_path is None:
            self.skipTest("Could not find sherlock/tests/all.py to check")
        
        with open(test_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        self.assertNotIn(
            '"AllMyLinks"',
            content,
            "sherlock/tests/all.py should not reference 'AllMyLinks' as it was removed from data.json. "
            "The fixed version uses 'minds' instead."
        )

    def test_all_py_does_not_use_allmylinks_as_site(self):
        """The all.py test file variable 'site' should not be set to 'AllMyLinks'.
        
        FAILS on buggy code (site = 'AllMyLinks'), PASSES on fixed code (site = 'minds').
        """
        test_file_path = self._find_test_file()
        if test_file_path is None:
            self.skipTest("Could not find sherlock/tests/all.py to check")
        
        with open(test_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check that AllMyLinks is not being used as a site variable assignment
        self.assertNotIn(
            'site = "AllMyLinks"',
            content,
            "The test suite should not assign site = 'AllMyLinks' since it was removed."
        )


if __name__ == '__main__':
    unittest.main()
