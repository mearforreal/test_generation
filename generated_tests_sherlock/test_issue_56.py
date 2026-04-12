# Suggested file path: tests/test_dailymotion_fix.py

import json
import os
import unittest


class TestDailyMotionConfiguration(unittest.TestCase):
    """
    Regression test for GitHub Issue #56:
    Dailymotion false positives due to incorrect errorType configuration.
    
    The bug: DailyMotion was configured with errorType "message" and 
    errorMsg "Page not found", which failed for non-English locales 
    (e.g., Portuguese) because the error message would be in a different language.
    
    The fix: Changed DailyMotion to use errorType "status_code" instead,
    which is locale-independent.
    """

    def setUp(self):
        """Load the data.json file from the project root."""
        # Try to find data.json relative to this test file or the project root
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        data_json_path = os.path.join(project_root, 'data.json')
        if not os.path.exists(data_json_path):
            # Try looking in the same directory as the test
            data_json_path = os.path.join(test_dir, '..', 'data.json')
        
        with open(data_json_path, 'r', encoding='utf-8') as f:
            self.data = json.load(f)

    def test_dailymotion_uses_status_code_error_type(self):
        """
        Test that DailyMotion uses 'status_code' errorType instead of 'message'.
        
        The buggy version used errorType 'message' which caused false positives
        for users with non-English locales (Issue #56).
        The fixed version uses errorType 'status_code' which is locale-independent.
        """
        self.assertIn('DailyMotion', self.data,
                      "DailyMotion entry should exist in data.json")
        
        dailymotion = self.data['DailyMotion']
        
        self.assertEqual(
            dailymotion.get('errorType'),
            'status_code',
            "DailyMotion should use 'status_code' errorType to avoid false positives "
            "for non-English locales (fix for Issue #56)"
        )

    def test_dailymotion_does_not_use_message_error_type(self):
        """
        Test that DailyMotion does NOT use the buggy 'message' errorType.
        
        The buggy configuration used errorType 'message' with errorMsg 'Page not found',
        which only works for English locales.
        """
        self.assertIn('DailyMotion', self.data,
                      "DailyMotion entry should exist in data.json")
        
        dailymotion = self.data['DailyMotion']
        
        self.assertNotEqual(
            dailymotion.get('errorType'),
            'message',
            "DailyMotion should NOT use 'message' errorType (causes false positives "
            "for non-English locales - Issue #56)"
        )

    def test_dailymotion_does_not_have_error_msg(self):
        """
        Test that DailyMotion does NOT have an errorMsg field.
        
        The buggy version had errorMsg 'Page not found' which is locale-specific.
        The fixed version removes this field entirely, using status_code instead.
        """
        self.assertIn('DailyMotion', self.data,
                      "DailyMotion entry should exist in data.json")
        
        dailymotion = self.data['DailyMotion']
        
        self.assertNotIn(
            'errorMsg',
            dailymotion,
            "DailyMotion should NOT have an 'errorMsg' field after the fix. "
            "The 'Page not found' message is locale-specific and causes false positives "
            "for non-English users (Issue #56)"
        )

    def test_dailymotion_has_required_fields(self):
        """
        Test that DailyMotion configuration has all required fields after the fix.
        """
        self.assertIn('DailyMotion', self.data,
                      "DailyMotion entry should exist in data.json")
        
        dailymotion = self.data['DailyMotion']
        
        # These fields should always be present
        self.assertIn('url', dailymotion,
                      "DailyMotion should have 'url' field")
        self.assertIn('urlMain', dailymotion,
                      "DailyMotion should have 'urlMain' field")
        self.assertIn('errorType', dailymotion,
                      "DailyMotion should have 'errorType' field")
        
        # Verify URL format
        self.assertEqual(
            dailymotion['url'],
            'https://www.dailymotion.com/{}',
            "DailyMotion URL should be 'https://www.dailymotion.com/{}'"
        )


if __name__ == '__main__':
    unittest.main()
