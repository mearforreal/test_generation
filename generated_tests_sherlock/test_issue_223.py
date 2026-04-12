# Suggested file path: tests/test_wattpad_regression.py

"""
Regression test for GitHub Issue #223 - Wattpad False Positive
Tests that the Wattpad entry in data.json uses the correct error message
"userError-404" (HTML div tag id) instead of the outdated "This page seems to be missing..."
"""

import json
import os
import unittest


class TestWattpadConfiguration(unittest.TestCase):
    """Tests for Wattpad site configuration in data.json"""

    def setUp(self):
        """Load the data.json file."""
        # Try to find data.json relative to this test file or in common locations
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        possible_paths = [
            os.path.join(project_root, 'data.json'),
            os.path.join(test_dir, 'data.json'),
            os.path.join(os.getcwd(), 'data.json'),
        ]
        
        self.data = None
        self.data_json_path = None
        
        for path in possible_paths:
            if os.path.exists(path):
                self.data_json_path = path
                with open(path, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                break
        
        if self.data is None:
            self.fail("Could not find data.json file")

    def test_wattpad_exists_in_data(self):
        """Test that Wattpad entry exists in data.json"""
        self.assertIn('Wattpad', self.data, 
                      "Wattpad should be present in data.json")

    def test_wattpad_error_type_is_message(self):
        """Test that Wattpad uses 'message' error type"""
        wattpad = self.data['Wattpad']
        self.assertEqual(wattpad.get('errorType'), 'message',
                         "Wattpad errorType should be 'message'")

    def test_wattpad_error_msg_not_old_text(self):
        """
        Regression test for Issue #223:
        Wattpad changed their error text. The old error message 
        'This page seems to be missing...' is no longer valid and causes
        false positives because the page content has changed.
        
        This test FAILS on buggy code (which uses old error message)
        and PASSES on fixed code (which uses 'userError-404' div id).
        """
        wattpad = self.data['Wattpad']
        error_msg = wattpad.get('errorMsg', '')
        
        self.assertNotEqual(
            error_msg,
            "This page seems to be missing...",
            "Wattpad errorMsg should not be the old outdated text "
            "'This page seems to be missing...' as Wattpad changed their error page. "
            "This causes false positives. See Issue #223."
        )

    def test_wattpad_error_msg_is_html_div_id(self):
        """
        Regression test for Issue #223:
        The fix uses the HTML div tag id 'userError-404' to detect non-existent
        users on Wattpad, which is more reliable than the text-based check.
        
        This test FAILS on buggy code and PASSES on fixed code.
        """
        wattpad = self.data['Wattpad']
        error_msg = wattpad.get('errorMsg', '')
        
        self.assertEqual(
            error_msg,
            "userError-404",
            f"Wattpad errorMsg should be 'userError-404' (the HTML div tag id used "
            f"to detect non-existent users), but got: '{error_msg}'. "
            f"See Issue #223 and PR #244."
        )

    def test_wattpad_has_required_fields(self):
        """Test that Wattpad entry has all required fields"""
        wattpad = self.data['Wattpad']
        required_fields = ['errorMsg', 'errorType', 'url']
        
        for field in required_fields:
            self.assertIn(field, wattpad,
                          f"Wattpad entry should have '{field}' field")

    def test_wattpad_url_format(self):
        """Test that Wattpad URL contains the username placeholder"""
        wattpad = self.data['Wattpad']
        url = wattpad.get('url', '')
        
        self.assertIn('{}', url,
                      "Wattpad URL should contain '{}' placeholder for username")
        self.assertIn('wattpad.com', url,
                      "Wattpad URL should contain 'wattpad.com'")


class TestWattpadFalsePositivePrevention(unittest.TestCase):
    """
    Tests specifically targeting the false positive issue described in #223.
    Wattpad returns HTML with 'userError-404' div id for non-existent users.
    """

    def setUp(self):
        """Load the data.json file."""
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        possible_paths = [
            os.path.join(project_root, 'data.json'),
            os.path.join(test_dir, 'data.json'),
            os.path.join(os.getcwd(), 'data.json'),
        ]
        
        self.data = None
        
        for path in possible_paths:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                break
        
        if self.data is None:
            self.fail("Could not find data.json file")

    def test_wattpad_uses_div_id_for_error_detection(self):
        """
        Issue #223: Wattpad changed error text and page has Unicode encoding issues.
        The fix uses div tag id 'userError-404' instead of text-based detection.
        
        Buggy behavior: errorMsg = "This page seems to be missing..."
        Fixed behavior: errorMsg = "userError-404"
        """
        wattpad_config = self.data.get('Wattpad', {})
        
        # The fix specifically uses the div id 'userError-404'
        self.assertEqual(
            wattpad_config.get('errorMsg'),
            'userError-404',
            "REGRESSION: Wattpad false positive fix (Issue #223) requires "
            "errorMsg to be 'userError-404' to detect non-existent users "
            "via HTML div tag id rather than error text which changed."
        )

    def test_wattpad_false_positive_error_msg_updated(self):
        """
        Verify the complete fix: old message replaced with div id selector.
        This directly tests the one-line change from PR #244.
        """
        wattpad = self.data.get('Wattpad', {})
        error_msg = wattpad.get('errorMsg', '')
        
        # Must NOT be the old buggy value
        old_buggy_value = "This page seems to be missing..."
        new_fixed_value = "userError-404"
        
        self.assertNotEqual(error_msg, old_buggy_value,
                            f"Old error message '{old_buggy_value}' is no longer "
                            f"valid - causes false positives on Wattpad (Issue #223)")
        
        self.assertEqual(error_msg, new_fixed_value,
                         f"Expected fixed error message '{new_fixed_value}' "
                         f"but found '{error_msg}' (Issue #223, PR #244)")


if __name__ == '__main__':
    unittest.main()
