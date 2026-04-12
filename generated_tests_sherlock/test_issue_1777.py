# Suggested file path: sherlock/tests/test_issue_1777_enjin_false_positive.py

"""Regression tests for GitHub Issue #1777: Enjin false positive
and related false positive fixes (PR #1843).

These tests verify that problematic sites (Enjin, AllMyLinks, GunsAndAmmo,
IRL, authorSTREAM, jeuxvideo) have been removed from data.json, and that
the test suite uses 'minds' instead of 'AllMyLinks' for message-based
detection tests.
"""

import json
import os
import unittest


def load_data_json():
    """Load the main data.json file."""
    # Try several possible paths
    candidates = [
        os.path.join(os.path.dirname(__file__), '..', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', '..', 'sherlock', 'resources', 'data.json'),
        'sherlock/resources/data.json',
        'data.json',
    ]
    for path in candidates:
        normalized = os.path.normpath(path)
        if os.path.exists(normalized):
            with open(normalized, 'r', encoding='utf-8') as f:
                return json.load(f)
    raise FileNotFoundError("Could not find data.json")


def load_all_py():
    """Return the content of sherlock/tests/all.py."""
    candidates = [
        os.path.join(os.path.dirname(__file__), 'all.py'),
        os.path.join(os.path.dirname(__file__), '..', 'tests', 'all.py'),
        'sherlock/tests/all.py',
        'tests/all.py',
    ]
    for path in candidates:
        normalized = os.path.normpath(path)
        if os.path.exists(normalized):
            with open(normalized, 'r', encoding='utf-8') as f:
                return f.read()
    raise FileNotFoundError("Could not find sherlock/tests/all.py")


class TestEnjinRemovedFromDataJson(unittest.TestCase):
    """Verify Enjin has been removed from data.json (issue #1777)."""

    def setUp(self):
        self.data = load_data_json()

    def test_enjin_not_in_data_json(self):
        """Enjin should NOT be present in data.json after the fix.
        
        Before fix: 'Enjin' entry existed in data.json causing false positives.
        After fix: 'Enjin' entry is removed from data.json.
        """
        self.assertNotIn(
            'Enjin',
            self.data,
            "Enjin is still present in data.json - it causes false positives "
            "because the site uses user IDs instead of usernames in URLs."
        )


class TestAllMyLinksRemovedFromDataJson(unittest.TestCase):
    """Verify AllMyLinks has been removed from data.json."""

    def setUp(self):
        self.data = load_data_json()

    def test_allmylinks_not_in_data_json(self):
        """AllMyLinks should NOT be present in data.json after the fix.
        
        Before fix: 'AllMyLinks' entry existed in data.json causing false positives
        (Cloudflare verification makes all usernames appear claimed).
        After fix: 'AllMyLinks' entry is removed from data.json.
        """
        self.assertNotIn(
            'AllMyLinks',
            self.data,
            "AllMyLinks is still present in data.json - it causes false positives "
            "due to Cloudflare verification returning positive for all usernames."
        )


class TestGunsAndAmmoRemovedFromDataJson(unittest.TestCase):
    """Verify GunsAndAmmo has been removed from data.json."""

    def setUp(self):
        self.data = load_data_json()

    def test_gunsandammo_not_in_data_json(self):
        """GunsAndAmmo should NOT be present in data.json after the fix.
        
        Before fix: 'GunsAndAmmo' entry existed in data.json causing false positives.
        After fix: 'GunsAndAmmo' entry is removed from data.json.
        """
        self.assertNotIn(
            'GunsAndAmmo',
            self.data,
            "GunsAndAmmo is still present in data.json - it causes false positives."
        )


class TestIRLRemovedFromDataJson(unittest.TestCase):
    """Verify IRL has been removed from data.json."""

    def setUp(self):
        self.data = load_data_json()

    def test_irl_not_in_data_json(self):
        """IRL should NOT be present in data.json after the fix.
        
        Before fix: 'IRL' entry existed in data.json; IRL shut down on June 27th.
        After fix: 'IRL' entry is removed from data.json.
        """
        self.assertNotIn(
            'IRL',
            self.data,
            "IRL is still present in data.json - IRL has shut down and causes false positives."
        )


class TestAuthorSTREAMRemovedFromDataJson(unittest.TestCase):
    """Verify authorSTREAM has been removed from data.json."""

    def setUp(self):
        self.data = load_data_json()

    def test_authorstream_not_in_data_json(self):
        """authorSTREAM should NOT be present in data.json after the fix.
        
        Before fix: 'authorSTREAM' entry existed in data.json.
        After fix: 'authorSTREAM' entry is removed from data.json.
        """
        self.assertNotIn(
            'authorSTREAM',
            self.data,
            "authorSTREAM is still present in data.json - domain is no longer in use."
        )


class TestJeuxvideoRemovedFromDataJson(unittest.TestCase):
    """Verify jeuxvideo has been removed from data.json."""

    def setUp(self):
        self.data = load_data_json()

    def test_jeuxvideo_not_in_data_json(self):
        """jeuxvideo should NOT be present in data.json after the fix.
        
        Before fix: 'jeuxvideo' entry existed in data.json causing false positives.
        After fix: 'jeuxvideo' entry is removed from data.json.
        """
        self.assertNotIn(
            'jeuxvideo',
            self.data,
            "jeuxvideo is still present in data.json - server returns 520 errors."
        )


class TestAllPyUsesMindsNotAllMyLinks(unittest.TestCase):
    """Verify sherlock/tests/all.py uses 'minds' instead of 'AllMyLinks'."""

    def setUp(self):
        self.all_py_content = load_all_py()

    def test_all_py_does_not_use_allmylinks_as_test_site(self):
        """all.py should use 'minds' not 'AllMyLinks' for message-based detection tests.
        
        Before fix: all.py had site = "AllMyLinks" which breaks since AllMyLinks
        was removed from data.json.
        After fix: all.py uses site = "minds" instead.
        """
        self.assertNotIn(
            'site = "AllMyLinks"',
            self.all_py_content,
            "sherlock/tests/all.py still references 'AllMyLinks' as the test site. "
            "It should be changed to 'minds' since AllMyLinks was removed from data.json."
        )

    def test_all_py_uses_minds_as_test_site(self):
        """all.py should reference 'minds' as the site for message-based detection tests.
        
        Before fix: all.py used 'AllMyLinks' which no longer exists in data.json.
        After fix: all.py uses 'minds' which is a valid site in data.json.
        """
        self.assertIn(
            'site = "minds"',
            self.all_py_content,
            "sherlock/tests/all.py should use 'minds' as the test site for "
            "message-based detection tests, but it doesn't."
        )


class TestQuizletUsesStatusCodeNotMessage(unittest.TestCase):
    """Verify Quizlet uses status_code errorType after fix."""

    def setUp(self):
        self.data = load_data_json()

    def test_quizlet_uses_status_code_error_type(self):
        """Quizlet should use errorType 'status_code' not 'message' after fix.
        
        Before fix: Quizlet used errorType 'message' with errorMsg 'Page Unavailable</title>'
        causing false positives.
        After fix: Quizlet uses errorType 'status_code'.
        """
        self.assertIn('Quizlet', self.data, "Quizlet should still be in data.json")
        quizlet_data = self.data['Quizlet']
        self.assertEqual(
            'status_code',
            quizlet_data.get('errorType'),
            f"Quizlet errorType should be 'status_code' but got '{quizlet_data.get('errorType')}'. "
            "The message-based detection was causing false positives."
        )

    def test_quizlet_does_not_have_error_msg(self):
        """Quizlet should not have errorMsg field after switching to status_code.
        
        Before fix: Quizlet had errorMsg = 'Page Unavailable</title>'.
        After fix: Quizlet uses status_code, so errorMsg should not be present.
        """
        self.assertIn('Quizlet', self.data, "Quizlet should still be in data.json")
        quizlet_data = self.data['Quizlet']
        self.assertNotIn(
            'errorMsg',
            quizlet_data,
            "Quizlet should not have errorMsg field when using status_code errorType."
        )


class TestEbioGgUsesResponseUrl(unittest.TestCase):
    """Verify ebio.gg uses response_url errorType and correct URL after fix."""

    def setUp(self):
        self.data = load_data_json()

    def test_ebio_gg_uses_response_url_error_type(self):
        """ebio.gg should use errorType 'response_url' after fix.
        
        Before fix: ebio.gg used errorType 'status_code' causing false positives.
        After fix: ebio.gg uses errorType 'response_url'.
        """
        self.assertIn('ebio.gg', self.data, "ebio.gg should still be in data.json")
        ebio_data = self.data['ebio.gg']
        self.assertEqual(
            'response_url',
            ebio_data.get('errorType'),
            f"ebio.gg errorType should be 'response_url' but got '{ebio_data.get('errorType')}'. "
            "The status_code detection was causing false positives."
        )

    def test_ebio_gg_url_uses_at_symbol(self):
        """ebio.gg URL should use '@{}' format after fix.
        
        Before fix: ebio.gg URL was 'https://ebio.gg/{}' (no @ prefix).
        After fix: ebio.gg URL is 'https://ebio.gg/@{}' (with @ prefix).
        """
        self.assertIn('ebio.gg', self.data, "ebio.gg should still be in data.json")
        ebio_data = self.data['ebio.gg']
        url = ebio_data.get('url', '')
        self.assertIn(
            '@{}',
            url,
            f"ebio.gg URL should contain '@{{}}' but got '{url}'. "
            "The URL format was changed to use @ prefix for usernames."
        )


class TestRemovedSitesAreInRemovedSitesJson(unittest.TestCase):
    """Verify that removed sites are documented in removed_sites.json."""

    def setUp(self):
        candidates = [
            os.path.join(os.path.dirname(__file__), '..', '..', 'removed_sites.json'),
            'removed_sites.json',
        ]
        self.removed_data = None
        for path in candidates:
            normalized = os.path.normpath(path)
            if os.path.exists(normalized):
                with open(normalized, 'r', encoding='utf-8') as f:
                    self.removed_data = json.load(f)
                break

    def test_enjin_in_removed_sites_json(self):
        """Enjin should be documented in removed_sites.json after being removed from data.json.
        
        Before fix: Enjin was in data.json (not in removed_sites.json).
        After fix: Enjin is in removed_sites.json documenting why it was removed.
        """
        if self.removed_data is None:
            self.skipTest("removed_sites.json not found")
        self.assertIn(
            'Enjin',
            self.removed_data,
            "Enjin should be documented in removed_sites.json after being removed from data.json."
        )

    def test_allmylinks_in_removed_sites_json(self):
        """AllMyLinks should be documented in removed_sites.json.
        
        Before fix: AllMyLinks was in data.json (not in removed_sites.json).
        After fix: AllMyLinks is in removed_sites.json.
        """
        if self.removed_data is None:
            self.skipTest("removed_sites.json not found")
        self.assertIn(
            'AllMyLinks',
            self.removed_data,
            "AllMyLinks should be documented in removed_sites.json."
        )

    def test_gunsandammo_in_removed_sites_json(self):
        """GunsAndAmmo should be documented in removed_sites.json.
        
        Before fix: GunsAndAmmo was in data.json.
        After fix: GunsAndAmmo is in removed_sites.json.
        """
        if self.removed_data is None:
            self.skipTest("removed_sites.json not found")
        self.assertIn(
            'GunsAndAmmo',
            self.removed_data,
            "GunsAndAmmo should be documented in removed_sites.json."
        )


if __name__ == '__main__':
    unittest.main()
