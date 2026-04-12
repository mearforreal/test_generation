# Suggested file path: tests/test_tradingview_request_method.py

import json
import os
import unittest


class TestTradingViewConfiguration(unittest.TestCase):
    """
    Regression test for GitHub Issue #1264:
    False positive in TradingView due to missing request_method field.
    
    The fix in PR #1288 adds "request_method": "GET" to the TradingView entry
    in data.json, which prevents false positives for non-existent usernames.
    """

    def setUp(self):
        """Load the data.json file from the sherlock resources directory."""
        # Try multiple possible paths for data.json
        possible_paths = [
            os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
            os.path.join(os.path.dirname(__file__), '..', 'resources', 'data.json'),
            os.path.join(os.path.dirname(__file__), 'resources', 'data.json'),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sherlock', 'resources', 'data.json'),
        ]
        
        self.data = None
        self.data_json_path = None
        
        for path in possible_paths:
            abs_path = os.path.abspath(path)
            if os.path.exists(abs_path):
                self.data_json_path = abs_path
                with open(abs_path, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                break
        
        if self.data is None:
            self.skipTest("Could not find data.json file")

    def test_tradingview_exists_in_data(self):
        """Verify TradingView entry exists in data.json."""
        self.assertIn(
            "TradingView",
            self.data,
            "TradingView entry should exist in data.json"
        )

    def test_tradingview_has_request_method(self):
        """
        Regression test for Issue #1264:
        TradingView entry must have 'request_method' field specified.
        
        Without this field, Sherlock was using the wrong HTTP method,
        causing false positives for non-existent usernames like 
        'rkkrkaklwlklrkooowpe'.
        
        This test FAILS on the buggy version (missing request_method)
        and PASSES on the fixed version (has request_method: GET).
        """
        self.assertIn(
            "request_method",
            self.data["TradingView"],
            "TradingView entry must have 'request_method' field to prevent false positives (Issue #1264)"
        )

    def test_tradingview_request_method_is_get(self):
        """
        Regression test for Issue #1264:
        TradingView entry must use GET as the request method.
        
        The fix specifies 'GET' as the request method to correctly
        check user existence and avoid false positives.
        
        This test FAILS on the buggy version (missing request_method)
        and PASSES on the fixed version (request_method is 'GET').
        """
        trading_view_entry = self.data.get("TradingView", {})
        
        self.assertIn(
            "request_method",
            trading_view_entry,
            "TradingView must have 'request_method' defined"
        )
        
        self.assertEqual(
            trading_view_entry["request_method"],
            "GET",
            "TradingView 'request_method' must be 'GET' to avoid false positives (Issue #1264)"
        )

    def test_tradingview_error_type_is_status_code(self):
        """
        Verify TradingView uses status_code error detection.
        This should remain unchanged between buggy and fixed versions.
        """
        self.assertEqual(
            self.data["TradingView"].get("errorType"),
            "status_code",
            "TradingView should use 'status_code' error type"
        )

    def test_tradingview_url_configuration(self):
        """
        Verify TradingView URL configuration is correct.
        """
        trading_view = self.data["TradingView"]
        
        self.assertIn("url", trading_view, "TradingView must have 'url' field")
        self.assertIn(
            "tradingview.com",
            trading_view["url"],
            "TradingView URL should point to tradingview.com"
        )
        self.assertIn(
            "{}",
            trading_view["url"],
            "TradingView URL should contain username placeholder '{}'"
        )

    def test_tradingview_complete_configuration_for_false_positive_fix(self):
        """
        Comprehensive regression test for Issue #1264.
        
        Verifies all the required fields that prevent the false positive
        are present in the TradingView configuration.
        
        This test FAILS on the buggy version and PASSES on the fixed version.
        """
        trading_view = self.data.get("TradingView", {})
        
        required_fields = {
            "request_method": "GET",
            "errorType": "status_code",
        }
        
        for field, expected_value in required_fields.items():
            with self.subTest(field=field):
                self.assertIn(
                    field,
                    trading_view,
                    f"TradingView must have '{field}' field (required to fix Issue #1264 false positive)"
                )
                self.assertEqual(
                    trading_view[field],
                    expected_value,
                    f"TradingView '{field}' must be '{expected_value}' (required to fix Issue #1264 false positive)"
                )


if __name__ == '__main__':
    unittest.main()
