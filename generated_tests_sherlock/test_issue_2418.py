# Suggested file path: tests/test_pronouns_page_support.py

"""
Regression test for GitHub Issue #2418:
Requesting support for pronouns.page

This test verifies that pronouns.page is included in the data.json file
with the correct configuration. It fails on the buggy code (before fix)
and passes on the fixed code (after fix).
"""

import json
import os
import unittest


class TestPronounsPageSupport(unittest.TestCase):
    """Test that pronouns.page is properly supported in data.json"""

    def setUp(self):
        """Load the data.json file"""
        # Try to find data.json relative to this test file or common locations
        possible_paths = [
            os.path.join(os.path.dirname(__file__), '..', 'sherlock_project', 'resources', 'data.json'),
            os.path.join(os.path.dirname(__file__), '..', 'data.json'),
            os.path.join(os.path.dirname(__file__), 'sherlock_project', 'resources', 'data.json'),
            os.path.join(os.getcwd(), 'sherlock_project', 'resources', 'data.json'),
            os.path.join(os.getcwd(), 'data.json'),
        ]
        
        self.data = None
        self.data_path = None
        
        for path in possible_paths:
            if os.path.exists(path):
                self.data_path = path
                with open(path, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                break
        
        if self.data is None:
            self.fail("Could not find data.json in any expected location")

    def test_pronouns_page_exists_in_data_json(self):
        """
        Regression test for #2418: pronouns.page should be present in data.json.
        
        Fails on buggy code (before fix) where 'Pronouns.page' key is missing.
        Passes on fixed code (after fix) where 'Pronouns.page' key is added.
        """
        self.assertIn(
            'Pronouns.page',
            self.data,
            "Pronouns.page should be present in data.json (see issue #2418 and PR #2419)"
        )

    def test_pronouns_page_has_correct_url(self):
        """
        Regression test for #2418: pronouns.page should have the correct profile URL.
        """
        self.assertIn('Pronouns.page', self.data, "Pronouns.page must exist in data.json")
        
        site_data = self.data['Pronouns.page']
        self.assertIn('url', site_data, "Pronouns.page entry should have a 'url' field")
        self.assertEqual(
            site_data['url'],
            'https://pronouns.page/@{}',
            "Pronouns.page URL should be 'https://pronouns.page/@{}'"
        )

    def test_pronouns_page_has_correct_url_main(self):
        """
        Regression test for #2418: pronouns.page should have the correct main URL.
        """
        self.assertIn('Pronouns.page', self.data, "Pronouns.page must exist in data.json")
        
        site_data = self.data['Pronouns.page']
        self.assertIn('urlMain', site_data, "Pronouns.page entry should have a 'urlMain' field")
        self.assertEqual(
            site_data['urlMain'],
            'https://pronouns.page/',
            "Pronouns.page urlMain should be 'https://pronouns.page/'"
        )

    def test_pronouns_page_has_correct_error_type(self):
        """
        Regression test for #2418: pronouns.page should use status_code error type.
        """
        self.assertIn('Pronouns.page', self.data, "Pronouns.page must exist in data.json")
        
        site_data = self.data['Pronouns.page']
        self.assertIn('errorType', site_data, "Pronouns.page entry should have an 'errorType' field")
        self.assertEqual(
            site_data['errorType'],
            'status_code',
            "Pronouns.page errorType should be 'status_code'"
        )

    def test_pronouns_page_has_correct_username_claimed(self):
        """
        Regression test for #2418: pronouns.page should have the correct claimed username.
        """
        self.assertIn('Pronouns.page', self.data, "Pronouns.page must exist in data.json")
        
        site_data = self.data['Pronouns.page']
        self.assertIn('username_claimed', site_data, "Pronouns.page entry should have a 'username_claimed' field")
        self.assertEqual(
            site_data['username_claimed'],
            'andrea',
            "Pronouns.page username_claimed should be 'andrea'"
        )

    def test_pronouns_page_entry_has_all_required_fields(self):
        """
        Regression test for #2418: pronouns.page entry should have all required fields.
        """
        self.assertIn('Pronouns.page', self.data, "Pronouns.page must exist in data.json")
        
        site_data = self.data['Pronouns.page']
        required_fields = ['errorType', 'url', 'urlMain', 'username_claimed']
        
        for field in required_fields:
            self.assertIn(
                field,
                site_data,
                f"Pronouns.page entry should have the '{field}' field"
            )


if __name__ == '__main__':
    unittest.main()
