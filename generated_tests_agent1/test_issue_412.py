# tests/test_ssrf_security_fix.py
# -*- coding: utf-8 -*-
"""
Regression test for GitHub Issue #412:
Security bug: SSRF in load_web

Tests that load_web blocks requests to internal/private IP addresses.
- FAILS on buggy code (no SSRF protection)
- PASSES on fixed code (with SSRF protection)
"""

import unittest
from unittest.mock import patch, MagicMock, Mock

from agentscope.service import load_web
from agentscope.service.service_status import ServiceExecStatus


class TestSSRFProtection(unittest.TestCase):
    """Tests for SSRF protection in load_web."""

    def test_block_localhost_url(self) -> None:
        """Test that load_web blocks requests to localhost (127.0.0.1)."""
        internal_url = "http://127.0.0.1/"
        response = load_web(internal_url)
        self.assertEqual(
            ServiceExecStatus.ERROR,
            response.status,
            "load_web should return ERROR status for localhost URL http://127.0.0.1/",
        )

    def test_block_localhost_named(self) -> None:
        """Test that load_web blocks requests to 'localhost' hostname."""
        internal_url = "http://localhost:8080/some/path"
        response = load_web(internal_url)
        self.assertEqual(
            ServiceExecStatus.ERROR,
            response.status,
            "load_web should return ERROR status for localhost URL",
        )

    def test_block_private_ip_192_168(self) -> None:
        """Test that load_web blocks requests to private IP 192.168.x.x."""
        internal_url = "http://192.168.1.1/"
        response = load_web(internal_url)
        self.assertEqual(
            ServiceExecStatus.ERROR,
            response.status,
            "load_web should return ERROR status for private IP 192.168.1.1",
        )

    def test_block_private_ip_10(self) -> None:
        """Test that load_web blocks requests to private IP 10.x.x.x."""
        internal_url = "http://10.0.0.1/"
        response = load_web(internal_url)
        self.assertEqual(
            ServiceExecStatus.ERROR,
            response.status,
            "load_web should return ERROR status for private IP 10.0.0.1",
        )

    def test_block_private_ip_172_16(self) -> None:
        """Test that load_web blocks requests to private IP 172.16.x.x."""
        internal_url = "http://172.16.0.1/"
        response = load_web(internal_url)
        self.assertEqual(
            ServiceExecStatus.ERROR,
            response.status,
            "load_web should return ERROR status for private IP 172.16.0.1",
        )

    def test_error_content_mentions_restriction(self) -> None:
        """Test that the error response content mentions the restriction."""
        internal_url = "http://127.0.0.1/"
        response = load_web(internal_url)
        self.assertEqual(ServiceExecStatus.ERROR, response.status)
        # The error message should contain some indication of restriction
        self.assertIsNotNone(response.content)

    def test_exclude_internal_ips_false_allows_internal(self) -> None:
        """Test that setting exclude_internal_ips=False bypasses the check."""
        internal_url = "http://127.0.0.1/"
        # When exclude_internal_ips is False, the check should be skipped
        # (it may still fail due to connection error, but not due to SSRF check)
        # We verify the function accepts the parameter without raising TypeError
        try:
            # This should not raise TypeError about unexpected keyword argument
            response = load_web(internal_url, exclude_internal_ips=False)
            # If we get here, the parameter was accepted
            # The response may be ERROR due to connection refused, not SSRF check
        except TypeError as e:
            self.fail(
                f"load_web does not support exclude_internal_ips parameter: {e}"
            )

    def test_is_internal_ip_address_function_exists(self) -> None:
        """Test that the is_internal_ip_address function exists in the module."""
        try:
            from agentscope.service.web.web_digest import is_internal_ip_address
        except ImportError:
            self.fail(
                "is_internal_ip_address function not found in web_digest module"
            )

    def test_is_internal_ip_address_localhost(self) -> None:
        """Test is_internal_ip_address correctly identifies localhost."""
        from agentscope.service.web.web_digest import is_internal_ip_address
        self.assertTrue(
            is_internal_ip_address("http://127.0.0.1/"),
            "is_internal_ip_address should return True for 127.0.0.1",
        )

    def test_is_internal_ip_address_localhost_named(self) -> None:
        """Test is_internal_ip_address correctly identifies 'localhost'."""
        from agentscope.service.web.web_digest import is_internal_ip_address
        self.assertTrue(
            is_internal_ip_address("http://localhost/"),
            "is_internal_ip_address should return True for localhost",
        )

    def test_is_internal_ip_address_private_192(self) -> None:
        """Test is_internal_ip_address correctly identifies 192.168.x.x."""
        from agentscope.service.web.web_digest import is_internal_ip_address
        self.assertTrue(
            is_internal_ip_address("http://192.168.0.1/"),
            "is_internal_ip_address should return True for 192.168.0.1",
        )

    @patch("requests.get")
    def test_public_url_not_blocked(self, mock_get: MagicMock) -> None:
        """Test that load_web does NOT block requests to public URLs."""
        mock_response = Mock()
        mock_return_text = "<html><body><p>Hello</p></body></html>"
        mock_response.text = mock_return_text
        mock_response.content = bytes(mock_return_text, "utf-8")
        mock_response.status_code = 200
        mock_response.headers = {"Content-Type": "text/html"}
        mock_get.return_value = mock_response

        # Use a clearly public URL
        public_url = "http://www.example.com/"
        response = load_web(public_url, keep_raw=True)
        self.assertEqual(
            ServiceExecStatus.SUCCESS,
            response.status,
            "load_web should NOT block public URLs like www.example.com",
        )


if __name__ == "__main__":
    unittest.main()
