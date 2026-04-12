# Suggested file path: tests/test_zhihu_regression.py

"""
Regression test for GitHub Issue #1386: zhihu.com false positive

Tests that the Zhihu site configuration uses "message" errorType with "404" errorMsg
instead of "response_url" errorType, which was causing false positives.
"""

import json
import os
import unittest


class TestZhihuConfiguration(unittest.TestCase):
    """Test that Zhihu site configuration is correct to avoid false positives."""

    def setUp(self):
        """Load the data.json file."""
        # Try multiple possible paths for data.json
        possible_paths = [
            os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
            os.path.join(os.path.dirname(__file__), '..', 'resources', 'data.json'),
            os.path.join(os.path.dirname(__file__), 'resources', 'data.json'),
            os.path.join(os.path.dirname(__file__), '..', 'data.json'),
        ]
        
        self.data = None
        self.data_path = None
        
        for path in possible_paths:
            normalized = os.path.normpath(path)
            if os.path.exists(normalized):
                self.data_path = normalized
                with open(normalized, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                break
        
        if self.data is None:
            self.fail(f"Could not find data.json in any of the expected locations: {possible_paths}")

    def test_zhihu_exists_in_data(self):
        """Test that Zhihu entry exists in data.json."""
        self.assertIn('Zhihu', self.data, "Zhihu entry should exist in data.json")

    def test_zhihu_error_type_is_message_not_response_url(self):
        """
        Regression test for Issue #1386: Zhihu false positive.
        
        The bug was that errorType was set to "response_url" which caused false positives.
        The fix changes errorType to "message".
        
        This test FAILS on buggy code (errorType == "response_url")
        and PASSES on fixed code (errorType == "message").
        """
        zhihu = self.data['Zhihu']
        
        self.assertEqual(
            zhihu.get('errorType'),
            'message',
            f"Zhihu errorType should be 'message' to avoid false positives, "
            f"but got '{zhihu.get('errorType')}'. "
            f"Using 'response_url' causes false positives (Issue #1386)."
        )

    def test_zhihu_error_type_is_not_response_url(self):
        """
        Explicit test that errorType is NOT 'response_url' for Zhihu.
        
        The buggy code had errorType = "response_url" which caused false positives.
        """
        zhihu = self.data['Zhihu']
        
        self.assertNotEqual(
            zhihu.get('errorType'),
            'response_url',
            "Zhihu errorType must NOT be 'response_url' - this causes false positives (Issue #1386). "
            "It should be 'message' instead."
        )

    def test_zhihu_has_error_msg_404(self):
        """
        Regression test for Issue #1386: Zhihu should use errorMsg "404".
        
        The fix sets errorMsg to "404" to properly detect non-existent users.
        
        This test FAILS on buggy code (no errorMsg field or wrong value)
        and PASSES on fixed code (errorMsg == "404").
        """
        zhihu = self.data['Zhihu']
        
        self.assertIn(
            'errorMsg',
            zhihu,
            "Zhihu entry should have 'errorMsg' field set to '404' (Issue #1386 fix)."
        )
        
        self.assertEqual(
            zhihu.get('errorMsg'),
            '404',
            f"Zhihu errorMsg should be '404' to detect non-existent users, "
            f"but got '{zhihu.get('errorMsg')}'. "
            f"This is required to fix false positives (Issue #1386)."
        )

    def test_zhihu_does_not_have_error_url(self):
        """
        Regression test for Issue #1386: Zhihu should not use errorUrl.
        
        The buggy code had an errorUrl field which is associated with 'response_url' errorType.
        The fix removes this field and uses 'message' + 'errorMsg' instead.
        """
        zhihu = self.data['Zhihu']
        
        self.assertNotIn(
            'errorUrl',
            zhihu,
            "Zhihu entry should NOT have 'errorUrl' field. "
            "The buggy version used 'response_url' errorType with 'errorUrl', "
            "which caused false positives (Issue #1386). "
            "The fix removes 'errorUrl' and uses 'message' errorType with 'errorMsg': '404'."
        )

    def test_zhihu_url_configuration(self):
        """Test that Zhihu URL configuration is correct."""
        zhihu = self.data['Zhihu']
        
        self.assertIn('url', zhihu, "Zhihu should have a 'url' field")
        self.assertIn('urlMain', zhihu, "Zhihu should have a 'urlMain' field")
        
        self.assertEqual(
            zhihu.get('url'),
            'https://www.zhihu.com/people/{}',
            "Zhihu URL should be 'https://www.zhihu.com/people/{}'"
        )
        
        self.assertEqual(
            zhihu.get('urlMain'),
            'https://www.zhihu.com/',
            "Zhihu urlMain should be 'https://www.zhihu.com/'"
        )

    def test_zhihu_complete_fixed_configuration(self):
        """
        Comprehensive test that verifies the complete fixed configuration for Zhihu.
        
        Buggy config:
            errorType: "response_url"
            errorUrl: "https://www.zhihu.com/people/{}"
        
        Fixed config:
            errorType: "message"
            errorMsg: "404"
        """
        zhihu = self.data['Zhihu']
        
        # These conditions must ALL be true for the fixed version
        conditions = [
            (zhihu.get('errorType') == 'message', 
             f"errorType should be 'message', got '{zhihu.get('errorType')}'"),
            (zhihu.get('errorMsg') == '404',
             f"errorMsg should be '404', got '{zhihu.get('errorMsg')}'"),
            ('errorUrl' not in zhihu,
             "errorUrl should not be present in fixed configuration"),
            (zhihu.get('url') == 'https://www.zhihu.com/people/{}',
             f"url should be 'https://www.zhihu.com/people/{{}}', got '{zhihu.get('url')}'"),
        ]
        
        failures = [msg for condition, msg in conditions if not condition]
        
        if failures:
            self.fail(
                "Zhihu configuration is incorrect (Issue #1386 - false positive fix):\n" +
                "\n".join(f"  - {msg}" for msg in failures)
            )


if __name__ == '__main__':
    unittest.main()
