# Suggested file path: tests/test_data_json_regression.py

"""
Regression tests for GitHub Issue #480 and PR #500.
Tests verify:
1. "ingvarr.net.ru" site is present in data.json
2. "easyen" site is present in data.json (reinstated)
3. "nnRU" site is present in data.json
4. "phpRU" has the correct claimed username ("apple" not "blue")
5. "ingvarr.net.ru" has correct urlMain (not double https)
"""

import json
import os
import unittest


def load_data_json():
    """Load the data.json file from the project root."""
    # Try to find data.json relative to this test file
    test_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Check parent directory (project root)
    project_root = os.path.dirname(test_dir)
    data_json_path = os.path.join(project_root, 'data.json')
    
    if not os.path.exists(data_json_path):
        # Try current directory
        data_json_path = os.path.join(os.getcwd(), 'data.json')
    
    if not os.path.exists(data_json_path):
        # Try test directory itself
        data_json_path = os.path.join(test_dir, 'data.json')
    
    with open(data_json_path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestIngvarrSiteAddition(unittest.TestCase):
    """Tests for the addition of ingvarr.net.ru site (Issue #480)."""

    def setUp(self):
        self.data = load_data_json()

    def test_ingvarr_site_exists(self):
        """ingvarr.net.ru should be present in data.json after fix."""
        self.assertIn(
            'ingvarr.net.ru',
            self.data,
            "Site 'ingvarr.net.ru' should be present in data.json but was not found. "
            "This was added in PR #500 to fix Issue #480."
        )

    def test_ingvarr_has_correct_url(self):
        """ingvarr.net.ru should have the correct URL template."""
        self.assertIn('ingvarr.net.ru', self.data)
        site = self.data['ingvarr.net.ru']
        self.assertIn('url', site)
        self.assertEqual(
            site['url'],
            'http://ingvarr.net.ru/index/8-0-{}',
            "ingvarr.net.ru URL should be 'http://ingvarr.net.ru/index/8-0-{}'"
        )

    def test_ingvarr_has_correct_url_main(self):
        """ingvarr.net.ru urlMain should not have double https (buggy version had 'https://http://...')."""
        self.assertIn('ingvarr.net.ru', self.data)
        site = self.data['ingvarr.net.ru']
        self.assertIn('urlMain', site)
        # The fixed version should have correct urlMain
        self.assertEqual(
            site['urlMain'],
            'http://ingvarr.net.ru/',
            "ingvarr.net.ru urlMain should be 'http://ingvarr.net.ru/', not the malformed version."
        )
        # Should not have double protocol
        self.assertNotIn(
            'https://http://',
            site['urlMain'],
            "ingvarr.net.ru urlMain should not contain malformed 'https://http://'"
        )

    def test_ingvarr_has_correct_error_type(self):
        """ingvarr.net.ru should use message-based error detection."""
        self.assertIn('ingvarr.net.ru', self.data)
        site = self.data['ingvarr.net.ru']
        self.assertEqual(site.get('errorType'), 'message')

    def test_ingvarr_has_correct_error_message(self):
        """ingvarr.net.ru should have the Russian 'user not found' error message."""
        self.assertIn('ingvarr.net.ru', self.data)
        site = self.data['ingvarr.net.ru']
        self.assertIn('errorMsg', site)
        # "§±§à§Ý§î§Ù§à§Ó§Ñ§ä§Ö§Ý§î §ß§Ö §ß§Ñ§Û§Õ§Ö§ß" in unicode
        expected_msg = '\u041f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u0435\u043b\u044c \u043d\u0435 \u043d\u0430\u0439\u0434\u0435\u043d'
        self.assertEqual(site['errorMsg'], expected_msg)

    def test_ingvarr_has_correct_username_claimed(self):
        """ingvarr.net.ru should use 'red' as the claimed username."""
        self.assertIn('ingvarr.net.ru', self.data)
        site = self.data['ingvarr.net.ru']
        self.assertEqual(
            site.get('username_claimed'),
            'red',
            "ingvarr.net.ru username_claimed should be 'red'"
        )

    def test_ingvarr_has_username_unclaimed(self):
        """ingvarr.net.ru should have an unclaimed username defined."""
        self.assertIn('ingvarr.net.ru', self.data)
        site = self.data['ingvarr.net.ru']
        self.assertIn('username_unclaimed', site)
        self.assertEqual(site['username_unclaimed'], 'noonewouldeverusethis7')


class TestEasyenSiteReinstatement(unittest.TestCase):
    """Tests for the reinstatement of easyen site (PR #500)."""

    def setUp(self):
        self.data = load_data_json()

    def test_easyen_site_exists_in_data_json(self):
        """easyen should be present in data.json (reinstated in PR #500)."""
        self.assertIn(
            'easyen',
            self.data,
            "Site 'easyen' should be present in data.json. "
            "It was reinstated in PR #500."
        )

    def test_easyen_has_correct_username_claimed(self):
        """easyen should use 'wd' as the claimed username (fixed in PR #500)."""
        self.assertIn('easyen', self.data)
        site = self.data['easyen']
        self.assertEqual(
            site.get('username_claimed'),
            'wd',
            "easyen username_claimed should be 'wd', not 'blue' (buggy version used 'blue')"
        )


class TestNnRUSiteAddition(unittest.TestCase):
    """Tests for the addition of nnRU site (Issue #479, PR #500)."""

    def setUp(self):
        self.data = load_data_json()

    def test_nnru_site_exists(self):
        """nnRU should be present in data.json after fix."""
        self.assertIn(
            'nnRU',
            self.data,
            "Site 'nnRU' should be present in data.json. "
            "It was added in PR #500 to fix Issue #479."
        )

    def test_nnru_has_correct_url(self):
        """nnRU should have correct URL template."""
        self.assertIn('nnRU', self.data)
        site = self.data['nnRU']
        self.assertIn('url', site)
        self.assertEqual(site['url'], 'https://{}.www.nn.ru/')


class TestPhpRUClaimedUsernamefix(unittest.TestCase):
    """Tests for the fix of phpRU claimed username (PR #500)."""

    def setUp(self):
        self.data = load_data_json()

    def test_phpru_claimed_username_is_apple(self):
        """phpRU should use 'apple' as claimed username, not 'blue'."""
        self.assertIn('phpRU', self.data)
        site = self.data['phpRU']
        self.assertEqual(
            site.get('username_claimed'),
            'apple',
            "phpRU username_claimed should be 'apple' (fixed in PR #500). "
            "Buggy version had 'blue' which caused false negatives."
        )

    def test_phpru_claimed_username_is_not_blue(self):
        """phpRU should not use 'blue' as claimed username (that was the bug)."""
        self.assertIn('phpRU', self.data)
        site = self.data['phpRU']
        self.assertNotEqual(
            site.get('username_claimed'),
            'blue',
            "phpRU username_claimed should not be 'blue'. This was fixed in PR #500."
        )


class TestDataJsonIntegrity(unittest.TestCase):
    """General integrity tests for data.json after PR #500 changes."""

    def setUp(self):
        self.data = load_data_json()

    def test_all_sites_have_required_fields(self):
        """All sites in data.json should have at minimum url and urlMain."""
        for site_name, site_data in self.data.items():
            self.assertIn(
                'url', site_data,
                f"Site '{site_name}' is missing 'url' field"
            )
            self.assertIn(
                'urlMain', site_data,
                f"Site '{site_name}' is missing 'urlMain' field"
            )

    def test_all_sites_have_error_type(self):
        """All sites should have an errorType defined."""
        for site_name, site_data in self.data.items():
            self.assertIn(
                'errorType', site_data,
                f"Site '{site_name}' is missing 'errorType' field"
            )

    def test_pr500_added_sites_count(self):
        """After PR #500, data.json should contain the newly added sites."""
        new_sites = ['ingvarr.net.ru', 'easyen', 'nnRU']
        for site in new_sites:
            self.assertIn(
                site,
                self.data,
                f"Site '{site}' should exist in data.json after PR #500"
            )


if __name__ == '__main__':
    unittest.main()
