# Suggested file path: tests/test_domain_migration_tracr.py

import json
import os
import unittest


class TestDomainMigrationTracrCo(unittest.TestCase):
    """
    Regression tests for GitHub Issue #561:
    dis.cool domain was changed to tracr.co
    """

    def setUp(self):
        """Load the data.json file from the project root."""
        # Try to find data.json relative to this test file or the project root
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        data_json_path = os.path.join(project_root, 'data.json')
        if not os.path.exists(data_json_path):
            # Try current directory
            data_json_path = os.path.join(os.getcwd(), 'data.json')
        
        with open(data_json_path, 'r', encoding='utf-8') as f:
            self.data = json.load(f)

    def test_tracr_co_entry_exists(self):
        """
        Fixed code should have 'tracr.co' entry in data.json.
        Buggy code does not have this entry.
        """
        self.assertIn(
            'tracr.co',
            self.data,
            "data.json should contain 'tracr.co' entry (domain migration from dis.cool)"
        )

    def test_dis_cool_entry_removed(self):
        """
        Fixed code should NOT have 'dis.cool' entry in data.json.
        Buggy code still has the old 'dis.cool' entry.
        """
        self.assertNotIn(
            'dis.cool',
            self.data,
            "data.json should not contain 'dis.cool' entry (it was renamed to tracr.co)"
        )

    def test_tracr_co_url_is_correct(self):
        """
        The 'tracr.co' entry should have the correct URL pointing to tracr.co.
        """
        self.assertIn('tracr.co', self.data)
        entry = self.data['tracr.co']
        self.assertIn('url', entry)
        self.assertIn('tracr.co', entry['url'],
                      "tracr.co entry URL should point to tracr.co domain")
        self.assertNotIn('dis.cool', entry['url'],
                         "tracr.co entry URL should not reference dis.cool")

    def test_tracr_co_url_main_is_correct(self):
        """
        The 'tracr.co' entry should have the correct urlMain pointing to tracr.co.
        """
        self.assertIn('tracr.co', self.data)
        entry = self.data['tracr.co']
        self.assertIn('urlMain', entry)
        self.assertIn('tracr.co', entry['urlMain'],
                      "tracr.co urlMain should point to tracr.co domain")

    def test_tracr_co_has_required_fields(self):
        """
        The 'tracr.co' entry should have all required fields.
        """
        self.assertIn('tracr.co', self.data)
        entry = self.data['tracr.co']
        
        required_fields = ['errorMsg', 'errorType', 'url', 'urlMain',
                           'username_claimed', 'username_unclaimed']
        for field in required_fields:
            self.assertIn(field, entry,
                          f"tracr.co entry should have '{field}' field")

    def test_tracr_co_error_type_is_message(self):
        """
        The 'tracr.co' entry should use message-based error detection.
        """
        self.assertIn('tracr.co', self.data)
        entry = self.data['tracr.co']
        self.assertEqual(entry.get('errorType'), 'message',
                         "tracr.co errorType should be 'message'")

    def test_tracr_co_error_message_is_correct(self):
        """
        The 'tracr.co' entry should have the correct error message.
        """
        self.assertIn('tracr.co', self.data)
        entry = self.data['tracr.co']
        self.assertEqual(entry.get('errorMsg'), 'No search results',
                         "tracr.co errorMsg should be 'No search results'")

    def test_tracr_co_url_format(self):
        """
        The 'tracr.co' entry URL should have the correct format with placeholder.
        """
        self.assertIn('tracr.co', self.data)
        entry = self.data['tracr.co']
        expected_url = 'https://tracr.co/users/1/{}'
        self.assertEqual(entry.get('url'), expected_url,
                         f"tracr.co URL should be '{expected_url}'")

    def test_tracr_co_url_main_format(self):
        """
        The 'tracr.co' entry urlMain should have the correct format.
        """
        self.assertIn('tracr.co', self.data)
        entry = self.data['tracr.co']
        expected_url_main = 'https://tracr.co/'
        self.assertEqual(entry.get('urlMain'), expected_url_main,
                         f"tracr.co urlMain should be '{expected_url_main}'")

    def test_no_dis_cool_references_in_urls(self):
        """
        No entry in data.json should reference dis.cool in its URLs.
        """
        for site_name, site_data in self.data.items():
            if isinstance(site_data, dict):
                url = site_data.get('url', '')
                url_main = site_data.get('urlMain', '')
                self.assertNotIn('dis.cool', url,
                                 f"Site '{site_name}' URL should not reference dis.cool")
                self.assertNotIn('dis.cool', url_main,
                                 f"Site '{site_name}' urlMain should not reference dis.cool")

    def test_tracr_co_regex_check_exists(self):
        """
        The 'tracr.co' entry should have a regexCheck field for username validation.
        """
        self.assertIn('tracr.co', self.data)
        entry = self.data['tracr.co']
        self.assertIn('regexCheck', entry,
                      "tracr.co entry should have 'regexCheck' field")


class TestSitesMdDomainMigration(unittest.TestCase):
    """
    Regression tests for sites.md domain migration.
    """

    def setUp(self):
        """Load the sites.md file from the project root."""
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        sites_md_path = os.path.join(project_root, 'sites.md')
        if not os.path.exists(sites_md_path):
            sites_md_path = os.path.join(os.getcwd(), 'sites.md')
        
        if os.path.exists(sites_md_path):
            with open(sites_md_path, 'r', encoding='utf-8') as f:
                self.content = f.read()
            self.file_exists = True
        else:
            self.content = ''
            self.file_exists = False

    def test_tracr_co_mentioned_in_sites_md(self):
        """
        sites.md should reference tracr.co.
        """
        if not self.file_exists:
            self.skipTest("sites.md not found")
        
        self.assertIn('tracr.co', self.content,
                      "sites.md should contain reference to tracr.co")

    def test_dis_cool_not_mentioned_in_sites_md(self):
        """
        sites.md should not reference dis.cool.
        """
        if not self.file_exists:
            self.skipTest("sites.md not found")
        
        self.assertNotIn('dis.cool', self.content,
                         "sites.md should not contain reference to dis.cool (renamed to tracr.co)")


if __name__ == '__main__':
    unittest.main()
