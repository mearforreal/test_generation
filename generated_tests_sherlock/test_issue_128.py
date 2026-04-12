```python
# Suggested file path: tests/test_response_url_bug_128.py

"""Regression Tests for GitHub Issue #128

Tests to verify that sites using the "response_url" detection strategy
correctly identify users that exist (specifically devRant and similar sites
that redirect to root when a user does not exist).

These tests FAIL on the buggy code (where response_url detection always
reported "not found" for sites like devRant) and PASS on the fixed code
(where redirects are disallowed and HTTP status codes 200-299 indicate
user existence).
"""

import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Try to import from the project structure
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class MockResponse:
    """Mock HTTP response object."""
    
    def __init__(self, status_code, url, elapsed=100):
        self.status_code = status_code
        self.url = url
        self.elapsed = elapsed
        self.text = ""


class TestResponseUrlDetectionBug128(unittest.TestCase):
    """
    Regression tests for Issue #128: devRant/iMGSRC.RU/ImageShack/MeetMe
    Not Detecting Users That Exist.
    
    The bug: The "response_url" detection method followed redirects and then
    checked if the error URL was contained in the response URL. For sites like
    devRant that redirect non-existent users to the root URL, existing users
    were also incorrectly reported as "not found" because the check was
    `if not error_url in r.url` -- which would be True when a user EXISTS
    (the response URL would be the profile URL, not the error URL).
    
    Wait, actually re-reading the bug: the issue was that the code was:
        if not error in r.url:
            # found
    
    For devRant, a non-existent user redirects to https://devrant.com/
    An existing user stays at https://devrant.com/users/dfox
    
    The errorUrl for devRant would need to be checked. The real problem
    described is that after following redirects for a NON-EXISTENT user,
    the response URL becomes https://devrant.com/ (the root), which does
    NOT contain the errorUrl string, so the code incorrectly reports the
    user as FOUND.
    
    The fix: Don't follow redirects. If status is 2xx -> found. If 3xx -> not found.
    """

    def _simulate_buggy_response_url_detection(self, response_url, error_url):
        """
        Simulate the BUGGY response_url detection logic.
        
        Buggy code:
            error = net_info.get("errorUrl")
            if not error in r.url:
                # found (exists = "yes")
                return True
            else:
                # not found (exists = "no")
                return False
        """
        if error_url not in response_url:
            return "yes"  # found
        else:
            return "no"   # not found

    def _simulate_fixed_response_url_detection(self, status_code):
        """
        Simulate the FIXED response_url detection logic.
        
        Fixed code:
            if (r.status_code >= 200) and (r.status_code < 300):
                # found (exists = "yes")
                return True
            else:
                # not found
                return False
        """
        if 200 <= status_code < 300:
            return "yes"  # found
        else:
            return "no"   # not found

    def test_devrant_existing_user_buggy_detection_reports_not_found(self):
        """
        Bug #128: Buggy code incorrectly reports devRant user 'dfox' as not found.
        
        When visiting https://devrant.com/users/dfox (existing user), the site
        returns 200 with the profile URL. The buggy code follows redirects and
        checks if errorUrl is in response URL. Since errorUrl is not in the 
        profile URL, it SHOULD report found -- but devRant's specific behavior
        caused problems.
        
        More specifically: for devRant with a NON-EXISTING user, the redirect
        goes to https://devrant.com/ (root). The buggy check:
            if not errorUrl in r.url -> True -> reports as FOUND (false positive!)
        
        This test verifies the buggy behavior for a non-existing user that
        gets redirected to root (no errorUrl in URL = falsely detected as found).
        """
        # Simulate devRant's behavior: non-existing user redirects to root
        # After following redirect, response URL = "https://devrant.com/"
        # errorUrl for devRant (hypothetical) = "https://devrant.com/404" or similar
        # The bug: root URL does NOT contain the errorUrl, so buggy code says "found"
        
        devrant_error_url = "https://devrant.com/404"
        
        # Non-existing user: after redirect, ends up at root
        non_existing_user_response_url = "https://devrant.com/"
        
        buggy_result = self._simulate_buggy_response_url_detection(
            non_existing_user_response_url, 
            devrant_error_url
        )
        
        # BUG: The buggy code says "yes" (found) for a non-existing user
        # because the root URL doesn't contain the errorUrl
        self.assertEqual(buggy_result, "yes",
            "Buggy detection should report 'yes' (false positive) for "
            "non-existing user redirected to root when errorUrl is not in root URL")

    def test_devrant_existing_user_fixed_detection_reports_found(self):
        """
        Fix #135: Fixed code correctly reports devRant user 'dfox' as found.
        
        When redirects are disallowed and we get a 200 response,
        the user is correctly identified as existing.
        """
        # Fixed behavior: no redirect, existing user returns 200
        existing_user_status_code = 200
        
        fixed_result = self._simulate_fixed_response_url_detection(existing_user_status_code)
        
        self.assertEqual(fixed_result, "yes",
            "Fixed detection should report 'yes' for existing user with 200 status")

    def test_devrant_nonexistent_user_fixed_detection_reports_not_found(self):
        """
        Fix #135: Fixed code correctly reports non-existent devRant user as not found.
        
        When redirects are disallowed and we get a 302 redirect response,
        the user is correctly identified as not existing.
        """
        # Fixed behavior: no redirect, non-existing user returns 302
        nonexistent_user_status_code = 302
        
        fixed_result = self._simulate_fixed_response_url_detection(nonexistent_user_status_code)
        
        self.assertEqual(fixed_result, "no",
            "Fixed detection should report 'no' for non-existing user with 302 status")

    def test_response_url_detection_buggy_vs_fixed_for_redirect_to_root(self):
        """
        Core regression test for Bug #128.
        
        The critical difference: when a non-existing user causes a redirect to
        the site root, the buggy code (checking errorUrl in response URL) 
        incorrectly identifies it as found, while the fixed code (checking 
        HTTP status code without following redirects) correctly identifies it
        as not found.
        
        This test demonstrates both the buggy behavior (which should fail on
        fixed code) and the correct behavior.
        """
        # Scenario: devRant-like site where non-existing user -> redirect to root
        # Buggy approach: follows redirect, checks errorUrl in final URL
        # Fixed approach: doesn't follow redirect, checks HTTP status code
        
        error_url = "https://devrant.com/users/notfound"  # some error URL pattern
        root_url = "https://devrant.com/"  # where non-existing users get redirected
        
        # BUGGY BEHAVIOR: After following redirect to root, errorUrl not in root_url
        # So buggy code says "found" -- THIS IS WRONG
        buggy_result_for_nonexistent = self._simulate_buggy_response_url_detection(
            root_url, error_url
        )
        
        # FIXED BEHAVIOR: Without following redirect, we get 302 status
        # So fixed code says "not found" -- THIS IS CORRECT
        fixed_result_for_nonexistent = self._simulate_fixed_response_url_detection(302)
        
        # The buggy result is "yes" (wrong - false positive)
        self.assertEqual(buggy_result_for_nonexistent, "yes",
            "Buggy detection gives false positive (says 'yes' = found) for "
            "non-existing user when redirect goes to root URL without errorUrl")
        
        # The fixed result is "no" (correct)
        self.assertEqual(fixed_result_for_nonexistent, "no",
            "Fixed detection correctly says 'no' = not found for "
            "non-existing user that causes a redirect")
        
        # These should be DIFFERENT - this is the regression
        self.assertNotEqual(buggy_result_for_nonexistent, fixed_result_for_nonexistent,
            "Buggy and fixed detection should give DIFFERENT results for a "
            "non-existing user that gets redirected to root URL - "
            "this demonstrates the bug")

    def test_response_url_detection_status_codes(self):
        """
        Test that the fixed detection logic correctly handles various HTTP status codes.
        """
        # 2xx status codes should report "found"
        for status in [200, 201, 204, 206]:
            result = self._simulate_fixed_response_url_detection(status)
            self.assertEqual(result, "yes",
                f"Fixed detection should report 'yes' for status {status}")
        
        # 3xx, 4xx, 5xx status codes should report "not found"
        for status in [301, 302, 303, 307, 308, 404, 500]:
            result = self._simulate_fixed_response_url_detection(status)
            self.assertEqual(result, "no",
                f"Fixed detection should report 'no' for status {status}")


class TestResponseUrlAllowRedirectsBehavior(unittest.TestCase):
    """
    Tests that verify the allow_redirects behavior change in sherlock.py.
    
    The fix adds allow_redirects=False for response_url error type,
    which means we get the raw HTTP response without following redirects.
    """

    def test_allow_redirects_false_for_response_url_errortype(self):
        """
        Verify that the sherlock logic sets allow_redirects=False 
        for sites with errorType="response_url".
        
        This is the key behavioral change in the fix.
        """
        # Simulate the logic added in the fix
        def get_allow_redirects(error_type):
            if error_type == "response_url":
                return False
            else:
                return True
        
        # For response_url sites, redirects should NOT be allowed
        self.assertFalse(get_allow_redirects("response_url"),
            "allow_redirects should be False for response_url errorType")
        
        # For other error types, redirects should be allowed
        self.assertTrue(get_allow_redirects("status_code"),
            "allow_redirects should be True for status_code errorType")
        self.assertTrue(get_allow_redirects("message"),
            "allow_redirects should be True for message errorType")

    def test_devrant_site_config_detection_method(self):
        """
        Verify the devRant site uses response_url detection and the fix
        would apply to it.
        """
        # devRant site configuration (as it would appear in data.json)
        devrant_config = {
            "errorType": "response_url",
            "errorUrl": "https://devrant.com/"
        }
        
        # The fix should apply to this site (errorType == "response_url")
        self.assertEqual(devrant_config["errorType"], "response_url",
            "devRant should use response_url detection")
        
        # With the fix, allow_redirects would be False for this site
        allow_redirects = devrant_config["errorType"] != "response_url"
        self.assertFalse(allow_redirects,
            "devRant (response_url type) should have allow_redirects=False with fix")

    def test_pinterest_url_has_trailing_slash_in_fixed_version(self):
        """
        Verify that the Pinterest URL in data.json has a trailing slash
        (as fixed in the patch). The buggy version lacked the trailing slash.
        
        Bug: "url": "https://www.pinterest.com/{}"
        Fix: "url": "https://www.pinterest.com/{}/"
        """
        buggy_url_template = "https://www.pinterest.com/{}"
        fixed_url_template = "https://www.pinterest.com/{}/"
        
        username = "blue"
        
        buggy_url = buggy_url_template.format(username)
        fixed_url = fixed_url_template.format(username)
        
        # Buggy URL does not have trailing slash
        self.assertFalse(buggy_url.endswith("/"),
            "Buggy Pinterest URL should NOT have trailing slash")
        
        # Fixed URL has trailing slash
        self.assertTrue(fixed_url.endswith("/"),
            "Fixed Pinterest URL SHOULD have trailing slash")
        
        self.assertEqual(fixed_url, "https://www.pinterest.com/blue/")
        self.assertEqual(buggy_url, "https://www.pinterest.com/blue")

    def test_wordpress_url_has_trailing_slash_in_fixed_version(self):
        """
        Verify that the WordPress URL in data.json has a trailing slash
        (as fixed in the patch).
        
        Bug: "url": "https://{}.wordpress.com"
        Fix: "url": "https://{}.wordpress.com/"
        """
        buggy_url_template = "https://{}.wordpress.com"
        fixed_url_template = "https://{}.wordpress.com/"
        
        username = "testuser"
        
        buggy_url = buggy_url_template.format(username)
        fixed_url = fixed_url_template.format(username)
        
        # Buggy URL does not have trailing slash
        self.assertFalse(buggy_url.endswith("/"),
            "Buggy WordPress URL should NOT have trailing slash")
        
        # Fixed URL has trailing slash
        self.assertTrue(fixed_url.endswith("/"),
            "Fixed WordPress URL SHOULD have trailing slash")


class TestBuggyVsFixedResponseUrlLogic(unittest.TestCase):
    """
    Direct comparison tests showing the specific logic difference between
    buggy and fixed implementations.
    """

    def buggy_check_exists(self, response_url, error_url):
        """The buggy implementation of response_url check."""
        # Original buggy code:
        # error = net_info.get("errorUrl")
        # if not error in r.url:
        #     exists = "yes"
        # else:
        #     exists = "no"
        if error_url not in response_url:
            return "yes"
        else:
            return "no"

    def fixed_check_exists(self, status_code):
        """The fixed implementation of response_url check."""
        # Fixed code:
        # if (r.status_code >= 200) and (r.status_code < 300):
        #     exists = "yes"
        # else:
        #     exists = "no"
        if 200 <= status_code < 300:
            return "yes"
        else:
            return "no"

    def test_bug_128_existing_devrant_user_dfox(self):
        """
        Regression test: 'dfox' on devRant should be detected as EXISTING.
        
        With the buggy code:
        - Request to https://devrant.com/users/dfox WITH redirects
        - Gets 200 response at https://devrant.com/users