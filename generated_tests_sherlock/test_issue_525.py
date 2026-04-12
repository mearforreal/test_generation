# Suggested file path: tests/test_ebay_error_msg.py

"""
Regression test for GitHub Issue #525 / PR #713:
Fixed eBay False Positive on Other Languages

The bug: eBay's errorMsg was set to an English-only string
"The User ID you entered was not found", which caused false positives
when eBay returned error pages in other languages (e.g., Russian/Cyrillic).

The fix: Changed errorMsg to use the HTML title tag
"<title>eBay Profile - error</title>" which is language-independent.
"""

import json
import os
import unittest


class TestEbayErrorMsg(unittest.TestCase):
    """Test that eBay's errorMsg uses a language-independent error indicator."""

    def setUp(self):
        """Load the data.json file."""
        # Try to find data.json relative to the test file or common locations
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        possible_paths = [
            os.path.join(project_root, 'sherlock', 'resources', 'data.json'),
            os.path.join(project_root, 'data.json'),
            os.path.join(test_dir, '..', 'sherlock', 'resources', 'data.json'),
            os.path.join(test_dir, '..', 'data.json'),
        ]
        
        self.data_json_path = None
        for path in possible_paths:
            if os.path.exists(path):
                self.data_json_path = path
                break
        
        if self.data_json_path is None:
            self.fail(
                "Could not find data.json. Searched paths: {}".format(possible_paths)
            )
        
        with open(self.data_json_path, 'r', encoding='utf-8') as f:
            self.data = json.load(f)

    def test_ebay_entry_exists(self):
        """Test that Ebay entry exists in data.json."""
        self.assertIn('Ebay', self.data, "Ebay entry not found in data.json")

    def test_ebay_error_type_is_message(self):
        """Test that Ebay uses 'message' errorType."""
        ebay = self.data['Ebay']
        self.assertEqual(
            ebay.get('errorType'), 
            'message',
            "Ebay errorType should be 'message'"
        )

    def test_ebay_error_msg_is_not_english_only(self):
        """
        Test that eBay's errorMsg is NOT the English-only string that causes
        false positives for non-English users.
        
        Bug: errorMsg was "The User ID you entered was not found" (English only)
        Fix: errorMsg should be "<title>eBay Profile - error</title>" (language-independent)
        
        This test FAILS on buggy code and PASSES on fixed code.
        """
        ebay = self.data['Ebay']
        english_only_error_msg = "The User ID you entered was not found"
        
        self.assertNotEqual(
            ebay.get('errorMsg'),
            english_only_error_msg,
            "eBay errorMsg should not be the English-only string '{}'. "
            "This causes false positives when eBay returns errors in other languages. "
            "Use a language-independent error indicator instead.".format(english_only_error_msg)
        )

    def test_ebay_error_msg_uses_language_independent_title(self):
        """
        Test that eBay's errorMsg uses the HTML title which is consistent
        across all languages.
        
        The fix uses "<title>eBay Profile - error</title>" which appears in
        the HTML regardless of the user's language setting.
        
        This test FAILS on buggy code and PASSES on fixed code.
        """
        ebay = self.data['Ebay']
        expected_error_msg = "<title>eBay Profile - error</title>"
        
        self.assertEqual(
            ebay.get('errorMsg'),
            expected_error_msg,
            "eBay errorMsg should be '{}' (language-independent HTML title), "
            "but got '{}'. The English-only error message causes false positives "
            "for users with non-English locale settings.".format(
                expected_error_msg, ebay.get('errorMsg')
            )
        )

    def test_ebay_config_complete(self):
        """Test that Ebay entry has all required fields with correct values."""
        ebay = self.data['Ebay']
        
        self.assertIn('errorMsg', ebay, "Ebay entry missing 'errorMsg' field")
        self.assertIn('errorType', ebay, "Ebay entry missing 'errorType' field")
        self.assertIn('url', ebay, "Ebay entry missing 'url' field")
        self.assertIn('urlMain', ebay, "Ebay entry missing 'urlMain' field")
        
        self.assertEqual(ebay['errorType'], 'message')
        self.assertEqual(ebay['url'], 'https://www.ebay.com/usr/{}')
        self.assertEqual(ebay['urlMain'], 'https://www.ebay.com/')
        self.assertEqual(ebay['errorMsg'], '<title>eBay Profile - error</title>')


if __name__ == '__main__':
    unittest.main()
