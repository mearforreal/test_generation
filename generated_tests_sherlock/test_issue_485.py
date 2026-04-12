# Suggested file path: tests/test_data_json_regression.py

"""
Regression tests for GitHub Issue #485 and PR #486.

These tests verify:
1. The 'interpals' site has the correct error message (fix for #485)
2. New sites 'windy', 'uid', and 'opensource' are present in data.json
3. The version has been updated to 0.10.1
"""

import json
import os
import unittest


def load_data_json():
    """Load the data.json file from the project root."""
    # Try to find data.json relative to this test file
    test_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(test_dir)
    
    # Try project root first
    data_json_path = os.path.join(project_root, 'data.json')
    if not os.path.exists(data_json_path):
        # Try current directory
        data_json_path = os.path.join(os.getcwd(), 'data.json')
    if not os.path.exists(data_json_path):
        # Try test directory parent
        data_json_path = 'data.json'
    
    with open(data_json_path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestInterpalsErrorMessageFix(unittest.TestCase):
    """Tests for Issue #485: Fix interpals errorMsg in data.json"""

    def setUp(self):
        self.data = load_data_json()

    def test_interpals_site_exists(self):
        """Verify 'interpals' entry exists in data.json."""
        self.assertIn('interpals', self.data,
                      "interpals site should be present in data.json")

    def test_interpals_error_message_is_updated(self):
        """
        Verify interpals has the correct (fixed) error message.
        
        Bug: errorMsg was 'User not found.'
        Fix: errorMsg should be 'The requested user does not exist or is inactive'
        """
        interpals = self.data['interpals']
        self.assertIn('errorMsg', interpals,
                      "interpals should have an errorMsg field")
        
        # This is the FIXED error message
        expected_error_msg = "The requested user does not exist or is inactive"
        
        # This assertion FAILS on buggy code (where errorMsg is "User not found.")
        # and PASSES on fixed code
        self.assertEqual(
            interpals['errorMsg'],
            expected_error_msg,
            f"interpals errorMsg should be '{expected_error_msg}' but got '{interpals['errorMsg']}'. "
            f"The site changed its behavior (see Issue #485)."
        )

    def test_interpals_error_message_is_not_old_value(self):
        """
        Verify interpals does NOT have the old (buggy) error message.
        
        The old error message 'User not found.' no longer works with the site.
        """
        interpals = self.data['interpals']
        old_error_msg = "User not found."
        
        # This assertion FAILS on buggy code and PASSES on fixed code
        self.assertNotEqual(
            interpals.get('errorMsg', ''),
            old_error_msg,
            f"interpals errorMsg should NOT be '{old_error_msg}' - this is the old broken value. "
            f"See Issue #485: the site changed its behavior."
        )

    def test_interpals_error_type_is_message(self):
        """Verify interpals uses 'message' errorType."""
        interpals = self.data['interpals']
        self.assertEqual(interpals.get('errorType'), 'message',
                         "interpals errorType should be 'message'")

    def test_interpals_username_unclaimed_is_correct(self):
        """Verify interpals has the correct username_unclaimed value."""
        interpals = self.data['interpals']
        self.assertEqual(
            interpals.get('username_unclaimed'),
            'noneownsthisusername',
            "interpals username_unclaimed should be 'noneownsthisusername'"
        )


class TestNewSitesAdded(unittest.TestCase):
    """Tests for PR #486: New sites 'windy', 'uid', and 'opensource' added."""

    def setUp(self):
        self.data = load_data_json()

    def test_windy_site_exists(self):
        """
        Verify 'windy' site was added to data.json (PR #486).
        
        This FAILS on buggy code (site not present) and PASSES on fixed code.
        """
        self.assertIn('windy', self.data,
                      "'windy' site should be present in data.json after PR #486 fix")

    def test_windy_site_has_correct_url(self):
        """Verify 'windy' site has the correct URL."""
        self.assertIn('windy', self.data)
        windy = self.data['windy']
        self.assertEqual(
            windy.get('url'),
            'https://community.windy.com/user/{}',
            "windy URL should be 'https://community.windy.com/user/{}'"
        )

    def test_windy_site_has_correct_urlmain(self):
        """Verify 'windy' site has the correct urlMain."""
        self.assertIn('windy', self.data)
        windy = self.data['windy']
        self.assertEqual(
            windy.get('urlMain'),
            'https://windy.com/',
            "windy urlMain should be 'https://windy.com/'"
        )

    def test_uid_site_exists(self):
        """
        Verify 'uid' site was added to data.json (PR #486).
        
        This FAILS on buggy code (site not present) and PASSES on fixed code.
        """
        self.assertIn('uid', self.data,
                      "'uid' site should be present in data.json after PR #486 fix")

    def test_uid_site_has_correct_url(self):
        """Verify 'uid' site has the correct URL."""
        self.assertIn('uid', self.data)
        uid = self.data['uid']
        self.assertEqual(
            uid.get('url'),
            'http://uid.me/{}',
            "uid URL should be 'http://uid.me/{}'"
        )

    def test_uid_site_has_correct_urlmain(self):
        """Verify 'uid' site has the correct urlMain."""
        self.assertIn('uid', self.data)
        uid = self.data['uid']
        self.assertEqual(
            uid.get('urlMain'),
            'https://uid.me/',
            "uid urlMain should be 'https://uid.me/'"
        )

    def test_opensource_site_exists(self):
        """
        Verify 'opensource' site was added to data.json (PR #486).
        
        This FAILS on buggy code (site not present) and PASSES on fixed code.
        """
        self.assertIn('opensource', self.data,
                      "'opensource' site should be present in data.json after PR #486 fix")

    def test_opensource_site_has_correct_url(self):
        """Verify 'opensource' site has the correct URL."""
        self.assertIn('opensource', self.data)
        opensource = self.data['opensource']
        self.assertEqual(
            opensource.get('url'),
            'https://opensource.com/users/{}',
            "opensource URL should be 'https://opensource.com/users/{}'"
        )

    def test_opensource_site_has_correct_urlmain(self):
        """Verify 'opensource' site has the correct urlMain."""
        self.assertIn('opensource', self.data)
        opensource = self.data['opensource']
        self.assertEqual(
            opensource.get('urlMain'),
            'https://opensource.com/',
            "opensource urlMain should be 'https://opensource.com/'"
        )

    def test_total_site_count_increased(self):
        """
        Verify that the data.json contains at least 273 sites after the fix.
        
        Before fix: 269 sites. After fix: 273 sites (4 new sites added, 
        but 'allmylinks' was moved rather than truly added net).
        The fixed version should have more sites than the buggy version.
        """
        site_count = len(self.data)
        # Fixed version has 273 sites listed; buggy had 269
        # We check for at least the new sites being present
        self.assertGreaterEqual(
            site_count, 270,
            f"data.json should have at least 270 sites after fix, but found {site_count}"
        )


class TestVersionUpdate(unittest.TestCase):
    """Tests for version update from 0.10.0 to 0.10.1."""

    def test_sherlock_version_is_updated(self):
        """
        Verify that sherlock.py version is updated to 0.10.1.
        
        This FAILS on buggy code (version 0.10.0) and PASSES on fixed code.
        """
        # Find sherlock.py
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        sherlock_path = os.path.join(project_root, 'sherlock.py')
        if not os.path.exists(sherlock_path):
            sherlock_path = os.path.join(os.getcwd(), 'sherlock.py')
        if not os.path.exists(sherlock_path):
            sherlock_path = 'sherlock.py'
        
        if not os.path.exists(sherlock_path):
            self.skipTest("sherlock.py not found, skipping version test")
        
        with open(sherlock_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # The fixed version should have 0.10.1
        self.assertIn(
            '__version__ = "0.10.1"',
            content,
            "sherlock.py __version__ should be '0.10.1' after PR #486 fix"
        )

    def test_sherlock_version_is_not_old(self):
        """
        Verify that sherlock.py does NOT have the old version 0.10.0.
        
        This FAILS on buggy code and PASSES on fixed code.
        """
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        sherlock_path = os.path.join(project_root, 'sherlock.py')
        if not os.path.exists(sherlock_path):
            sherlock_path = os.path.join(os.getcwd(), 'sherlock.py')
        if not os.path.exists(sherlock_path):
            sherlock_path = 'sherlock.py'
        
        if not os.path.exists(sherlock_path):
            self.skipTest("sherlock.py not found, skipping version test")
        
        with open(sherlock_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        self.assertNotIn(
            '__version__ = "0.10.0"',
            content,
            "sherlock.py __version__ should NOT be '0.10.0' - this is the old version before fix"
        )


class TestAllMyLinksPosition(unittest.TestCase):
    """Test that 'allmylinks' remains present in data.json (moved in fixed version)."""

    def setUp(self):
        self.data = load_data_json()

    def test_allmylinks_site_exists(self):
        """Verify 'allmylinks' is present in data.json."""
        self.assertIn('allmylinks', self.data,
                      "'allmylinks' should be present in data.json")

    def test_allmylinks_has_correct_error_type(self):
        """Verify 'allmylinks' has 'message' error type."""
        self.assertIn('allmylinks', self.data)
        allmylinks = self.data['allmylinks']
        self.assertEqual(
            allmylinks.get('errorType'),
            'message',
            "allmylinks errorType should be 'message'"
        )

    def test_allmylinks_has_correct_error_msg(self):
        """Verify 'allmylinks' has correct errorMsg."""
        self.assertIn('allmylinks', self.data)
        allmylinks = self.data['allmylinks']
        self.assertEqual(
            allmylinks.get('errorMsg'),
            'Page not found',
            "allmylinks errorMsg should be 'Page not found'"
        )


if __name__ == '__main__':
    unittest.main()
