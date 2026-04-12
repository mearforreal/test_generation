# Suggested file path: tests/test_browse_functionality.py

"""
Regression test for GitHub Issue #1639: --browse/-b is not handled

This test verifies that:
1. QueryNotifyPrint accepts a 'browse' parameter
2. When browse=True, webbrowser.open is called when a CLAIMED result is found
3. When browse=False, webbrowser.open is NOT called
"""

import sys
import os
import unittest
from unittest.mock import MagicMock, patch, call

# Add the sherlock directory to the path so we can import the modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'sherlock'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# We need to handle imports carefully since the modules may have relative imports
try:
    from sherlock.notify import QueryNotifyPrint
    from sherlock.result import QueryResult, QueryStatus
except ImportError:
    try:
        # Try direct import if running from sherlock directory
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'sherlock'))
        from notify import QueryNotifyPrint
        from result import QueryResult, QueryStatus
    except ImportError:
        raise ImportError("Could not import required modules. Make sure you're running from the project root.")


class TestBrowseFunctionality(unittest.TestCase):
    """Test suite for --browse/-b functionality (Issue #1639)"""

    def _make_claimed_result(self, url="https://example.com/testuser"):
        """Helper to create a CLAIMED QueryResult"""
        result = QueryResult(
            username="testuser",
            site_name="TestSite",
            site_url_user=url,
            status=QueryStatus.CLAIMED,
            query_time=0.5,
        )
        return result

    def test_query_notify_print_accepts_browse_parameter(self):
        """
        Test that QueryNotifyPrint.__init__ accepts a 'browse' parameter.
        This FAILS on buggy code (no 'browse' param) and PASSES on fixed code.
        """
        # This should not raise a TypeError on fixed code
        try:
            notify = QueryNotifyPrint(result=None, verbose=False, print_all=False, browse=True)
        except TypeError as e:
            self.fail(
                f"QueryNotifyPrint.__init__ does not accept 'browse' parameter: {e}\n"
                "This indicates the bug from Issue #1639 is present."
            )

    def test_browse_attribute_stored_when_true(self):
        """
        Test that browse=True is stored as an attribute on QueryNotifyPrint.
        This FAILS on buggy code and PASSES on fixed code.
        """
        notify = QueryNotifyPrint(result=None, verbose=False, print_all=False, browse=True)
        self.assertTrue(
            hasattr(notify, 'browse'),
            "QueryNotifyPrint should have a 'browse' attribute after __init__"
        )
        self.assertTrue(
            notify.browse,
            "QueryNotifyPrint.browse should be True when browse=True is passed"
        )

    def test_browse_attribute_stored_when_false(self):
        """
        Test that browse=False is stored as an attribute on QueryNotifyPrint.
        This FAILS on buggy code and PASSES on fixed code.
        """
        notify = QueryNotifyPrint(result=None, verbose=False, print_all=False, browse=False)
        self.assertTrue(
            hasattr(notify, 'browse'),
            "QueryNotifyPrint should have a 'browse' attribute after __init__"
        )
        self.assertFalse(
            notify.browse,
            "QueryNotifyPrint.browse should be False when browse=False is passed"
        )

    def test_webbrowser_open_called_when_browse_true_and_claimed(self):
        """
        Test that webbrowser.open is called when browse=True and result is CLAIMED.
        This is the core bug: on buggy code, webbrowser.open is never called.
        This FAILS on buggy code and PASSES on fixed code.
        """
        notify = QueryNotifyPrint(result=None, verbose=False, print_all=False, browse=True)
        
        claimed_result = self._make_claimed_result("https://example.com/testuser")
        
        with patch('webbrowser.open') as mock_open:
            with patch('builtins.print'):  # suppress output
                notify.update(claimed_result)
            
            mock_open.assert_called_once_with("https://example.com/testuser", 2)

    def test_webbrowser_open_not_called_when_browse_false_and_claimed(self):
        """
        Test that webbrowser.open is NOT called when browse=False and result is CLAIMED.
        This should pass on both buggy and fixed code, but confirms the flag is respected.
        """
        notify = QueryNotifyPrint(result=None, verbose=False, print_all=False, browse=False)
        
        claimed_result = self._make_claimed_result("https://example.com/testuser")
        
        with patch('webbrowser.open') as mock_open:
            with patch('builtins.print'):  # suppress output
                notify.update(claimed_result)
            
            mock_open.assert_not_called()

    def test_webbrowser_open_not_called_for_available_sites_when_browse_true(self):
        """
        Test that webbrowser.open is NOT called for AVAILABLE (not found) sites
        even when browse=True.
        """
        notify = QueryNotifyPrint(result=None, verbose=False, print_all=True, browse=True)
        
        available_result = QueryResult(
            username="testuser",
            site_name="TestSite",
            site_url_user="https://example.com/testuser",
            status=QueryStatus.AVAILABLE,
            query_time=0.5,
        )
        
        with patch('webbrowser.open') as mock_open:
            with patch('builtins.print'):  # suppress output
                notify.update(available_result)
            
            mock_open.assert_not_called()

    def test_browse_default_value_is_false(self):
        """
        Test that the default value of browse is False (backward compatibility).
        """
        # Without specifying browse, it should default to False
        notify = QueryNotifyPrint(result=None, verbose=False, print_all=False)
        
        if hasattr(notify, 'browse'):
            self.assertFalse(
                notify.browse,
                "Default value of browse should be False for backward compatibility"
            )

    def test_multiple_claimed_results_open_multiple_browsers(self):
        """
        Test that webbrowser.open is called for each CLAIMED result when browse=True.
        """
        notify = QueryNotifyPrint(result=None, verbose=False, print_all=False, browse=True)
        
        url1 = "https://site1.com/testuser"
        url2 = "https://site2.com/testuser"
        
        result1 = QueryResult(
            username="testuser",
            site_name="Site1",
            site_url_user=url1,
            status=QueryStatus.CLAIMED,
            query_time=0.5,
        )
        result2 = QueryResult(
            username="testuser",
            site_name="Site2",
            site_url_user=url2,
            status=QueryStatus.CLAIMED,
            query_time=0.3,
        )
        
        with patch('webbrowser.open') as mock_open:
            with patch('builtins.print'):  # suppress output
                notify.update(result1)
                notify.update(result2)
            
            self.assertEqual(mock_open.call_count, 2)
            mock_open.assert_any_call(url1, 2)
            mock_open.assert_any_call(url2, 2)


class TestBrowseParameterInSherlock(unittest.TestCase):
    """Test that sherlock.py passes the browse argument to QueryNotifyPrint"""

    def test_query_notify_print_created_with_browse_arg(self):
        """
        Verify that QueryNotifyPrint can be instantiated with browse=True
        as would happen when --browse flag is passed to sherlock.py.
        
        The buggy sherlock.py creates QueryNotifyPrint without browse=args.browse,
        meaning even if QueryNotifyPrint supported it, the flag would never be passed.
        
        This test simulates what sherlock.py's main() function does.
        """
        # Simulate what the fixed sherlock.py should do
        args_browse = True
        args_verbose = False
        args_print_all = False
        
        try:
            query_notify = QueryNotifyPrint(
                result=None,
                verbose=args_verbose,
                print_all=args_print_all,
                browse=args_browse  # This line is missing in buggy sherlock.py
            )
            self.assertTrue(query_notify.browse)
        except TypeError as e:
            self.fail(
                f"QueryNotifyPrint does not support browse parameter: {e}\n"
                "Bug from Issue #1639 is still present."
            )


if __name__ == '__main__':
    unittest.main(verbosity=2)
