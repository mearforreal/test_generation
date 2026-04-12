# Suggested file path: tests/test_paypal_fix.py

"""
Regression test for GitHub Issue #314:
PayPal (and Duolingo) matching every username regardless of existence.

The bug was that PayPal used errorType "message" with an errorMsg that was
always present in the response (the page title), causing every username lookup
to be reported as "found".

The fix changed PayPal to use errorType "response_url" with an errorUrl
pointing to the 404 redirect URL, so only non-existent usernames get
redirected to that URL.
"""

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file relative to this test file or project root."""
    # Try common locations
    candidates = [
        os.path.join(os.path.dirname(__file__), '..', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'data.json'),
        'data.json',
    ]
    for path in candidates:
        if os.path.exists(path):
            return os.path.abspath(path)
    raise FileNotFoundError("Could not find data.json")


@pytest.fixture
def data():
    """Load the site data from data.json."""
    path = get_data_json_path()
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestPayPalConfiguration:
    """Tests for the PayPal entry in data.json to catch Issue #314."""

    def test_paypal_does_not_use_message_error_type(self, data):
        """
        PayPal should NOT use errorType 'message' with the always-present
        page title as errorMsg. This caused every username to match.
        
        FAILS on buggy code (errorType == "message")
        PASSES on fixed code (errorType != "message")
        """
        assert "PayPal" in data, "PayPal entry should exist in data.json"
        paypal = data["PayPal"]
        
        error_type = paypal.get("errorType")
        assert error_type != "message", (
            f"PayPal errorType is 'message' which causes false positives. "
            f"Got: {error_type}. Should be 'response_url' or 'status_code'."
        )

    def test_paypal_uses_response_url_error_type(self, data):
        """
        PayPal should use errorType 'response_url' to detect non-existent
        usernames by checking if the response URL matches the 404 redirect.
        
        FAILS on buggy code (errorType == "message", not "response_url")
        PASSES on fixed code (errorType == "response_url")
        """
        assert "PayPal" in data, "PayPal entry should exist in data.json"
        paypal = data["PayPal"]
        
        error_type = paypal.get("errorType")
        assert error_type == "response_url", (
            f"PayPal should use errorType 'response_url' to avoid false positives. "
            f"Got: {error_type!r}"
        )

    def test_paypal_has_error_url_for_404(self, data):
        """
        PayPal entry should have an 'errorUrl' pointing to the 404 redirect
        URL so non-existent usernames are correctly identified.
        
        FAILS on buggy code (no errorUrl field)
        PASSES on fixed code (errorUrl present and points to 404 page)
        """
        assert "PayPal" in data, "PayPal entry should exist in data.json"
        paypal = data["PayPal"]
        
        assert "errorUrl" in paypal, (
            "PayPal entry should have 'errorUrl' field for response_url error type detection"
        )
        
        error_url = paypal["errorUrl"]
        assert "404" in error_url or "paypal" in error_url.lower(), (
            f"PayPal errorUrl should reference the 404 page. Got: {error_url!r}"
        )

    def test_paypal_error_url_points_to_paypalme_404(self, data):
        """
        PayPal's errorUrl should specifically point to the PayPal.me 404 page.
        
        FAILS on buggy code (errorUrl field absent)
        PASSES on fixed code (errorUrl == "https://www.paypal.com/paypalme2/404")
        """
        assert "PayPal" in data, "PayPal entry should exist in data.json"
        paypal = data["PayPal"]
        
        error_url = paypal.get("errorUrl", "")
        assert "paypal" in error_url.lower() and "404" in error_url, (
            f"PayPal errorUrl should be a PayPal 404 URL. Got: {error_url!r}"
        )

    def test_paypal_does_not_have_always_present_error_msg(self, data):
        """
        The buggy errorMsg was: 'name="twitter:title" content="Get your very
        own PayPal.Me link"' which is always present in every PayPal.me page
        response, causing false positives for all usernames.
        
        FAILS on buggy code (errorMsg contains the always-present string)
        PASSES on fixed code (no such errorMsg)
        """
        assert "PayPal" in data, "PayPal entry should exist in data.json"
        paypal = data["PayPal"]
        
        buggy_error_msg = 'name="twitter:title" content="Get your very own PayPal.Me link"'
        error_msg = paypal.get("errorMsg", "")
        
        assert buggy_error_msg not in error_msg, (
            f"PayPal errorMsg contains the always-present page title string which "
            f"causes every username to be reported as found (false positive). "
            f"This is the bug from issue #314."
        )

    def test_paypal_url_template_present(self, data):
        """PayPal entry should still have the correct URL template."""
        assert "PayPal" in data, "PayPal entry should exist in data.json"
        paypal = data["PayPal"]
        
        assert "url" in paypal, "PayPal should have a 'url' field"
        assert "{}" in paypal["url"], "PayPal URL should contain '{}' placeholder for username"
        assert "paypal.me" in paypal["url"].lower(), (
            f"PayPal URL should point to paypal.me. Got: {paypal['url']!r}"
        )


class TestPayPalFalsePositiveLogic:
    """
    Tests that verify the configuration logic would correctly identify
    non-existent PayPal usernames (regression for Issue #314).
    """

    def test_buggy_config_would_cause_false_positives(self, data):
        """
        Verify that the OLD (buggy) configuration no longer exists.
        
        The bug: using errorType='message' with an errorMsg that appears on
        ALL PayPal.me pages means the "not found" check always passes,
        reporting every username as "found".
        
        FAILS on buggy code
        PASSES on fixed code
        """
        assert "PayPal" in data
        paypal = data["PayPal"]
        
        # The buggy configuration had both of these
        had_buggy_error_type = paypal.get("errorType") == "message"
        had_buggy_error_msg = "PayPal.Me link" in paypal.get("errorMsg", "")
        
        # Both conditions together = the bug
        is_buggy = had_buggy_error_type and had_buggy_error_msg
        
        assert not is_buggy, (
            "PayPal is configured with the buggy 'message' errorType and an "
            "always-present errorMsg. This is the bug from issue #314 that "
            "causes every username to be reported as found."
        )

    def test_fixed_config_uses_redirect_detection(self, data):
        """
        The fixed configuration uses response_url detection:
        if the final response URL matches errorUrl, the username doesn't exist.
        
        This is more reliable because PayPal redirects non-existent usernames
        to a specific 404 URL.
        
        FAILS on buggy code (wrong errorType)
        PASSES on fixed code (correct errorType and errorUrl)
        """
        assert "PayPal" in data
        paypal = data["PayPal"]
        
        # Fixed configuration requirements
        has_correct_error_type = paypal.get("errorType") == "response_url"
        has_error_url = "errorUrl" in paypal
        
        assert has_correct_error_type, (
            f"PayPal must use errorType='response_url', got: {paypal.get('errorType')!r}"
        )
        assert has_error_url, (
            "PayPal must have 'errorUrl' field when using response_url errorType"
        )
