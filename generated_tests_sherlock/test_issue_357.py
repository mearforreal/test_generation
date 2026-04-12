# tests/test_timeout_regression.py
"""
Regression test for GitHub Issue #357 / PR #403:
Sherlock freezes mid-program due to missing timeout on HTTP requests.

This test verifies that:
1. The timeout_limit global variable exists and is set to a positive value
2. HTTP requests made by sherlock include a timeout parameter
3. The sherlock function completes within a reasonable time even when
   a server hangs (does not respond)
"""

import sys
import os
import time
import threading
import unittest
from unittest.mock import patch, MagicMock, call
import socket
import socketserver
import http.server

# Ensure the sherlock module is importable
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))


class TestTimeoutExists(unittest.TestCase):
    """Test that the timeout_limit global variable is defined in sherlock."""

    def test_timeout_limit_global_exists(self):
        """The timeout_limit global variable must exist in sherlock module."""
        import sherlock as sherlock_module
        self.assertTrue(
            hasattr(sherlock_module, 'timeout_limit'),
            "sherlock module must have a 'timeout_limit' global variable"
        )

    def test_timeout_limit_is_positive(self):
        """The timeout_limit must be a positive number."""
        import sherlock as sherlock_module
        self.assertGreater(
            sherlock_module.timeout_limit,
            0,
            "timeout_limit must be greater than 0"
        )

    def test_timeout_limit_is_reasonable(self):
        """The timeout_limit should be set to 10 seconds as per the fix."""
        import sherlock as sherlock_module
        self.assertEqual(
            sherlock_module.timeout_limit,
            10,
            "timeout_limit should be 10 seconds as per PR #403"
        )


class TestTimeoutPassedToRequests(unittest.TestCase):
    """Test that timeout is passed to HTTP requests."""

    def setUp(self):
        """Set up test fixtures."""
        import sherlock as sherlock_module
        self.sherlock_module = sherlock_module

    def test_request_called_with_timeout(self):
        """
        Verify that when sherlock makes requests, it passes the timeout parameter.
        This is the core fix for issue #357 - without timeout, requests can hang forever.
        """
        import sherlock as sherlock_module

        # We'll capture the kwargs passed to request methods
        captured_kwargs = []

        # Create a minimal site_data for testing
        site_data = {
            "TestSite": {
                "errorType": "status_code",
                "url": "https://example.com/{}",
                "urlMain": "https://example.com/",
                "username_claimed": "blue",
                "username_unclaimed": "noonewouldeverusethis7",
                "rank": 1
            }
        }

        # Mock response
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.elapsed = 100
        mock_response.text = ""

        # We need to intercept the future creation to capture kwargs
        original_get = None
        original_head = None

        def mock_request(*args, **kwargs):
            captured_kwargs.append(kwargs)
            future = MagicMock()
            future.result.return_value = mock_response
            return future

        # Patch both get and head methods on any FuturesSession instance
        with patch('requests_futures.sessions.FuturesSession.get', side_effect=mock_request), \
             patch('requests_futures.sessions.FuturesSession.head', side_effect=mock_request):

            try:
                result = sherlock_module.sherlock(
                    "testuser",
                    site_data,
                    verbose=False,
                    tor=False,
                    unique_tor=False,
                    proxy=None
                )
            except Exception:
                # Even if sherlock raises, we still check captured kwargs
                pass

        # Verify that at least one request was made with a timeout
        self.assertGreater(
            len(captured_kwargs),
            0,
            "At least one HTTP request should have been made"
        )

        for i, kwargs in enumerate(captured_kwargs):
            self.assertIn(
                'timeout',
                kwargs,
                f"Request #{i+1} must include 'timeout' parameter to prevent hanging (Issue #357)"
            )
            self.assertIsNotNone(
                kwargs['timeout'],
                f"Request #{i+1} timeout must not be None"
            )
            self.assertGreater(
                kwargs['timeout'],
                0,
                f"Request #{i+1} timeout must be positive"
            )


class TestSherlockCompletesWithHangingServer(unittest.TestCase):
    """
    Integration test: sherlock should complete within a reasonable time
    even when a server hangs and never responds.
    """

    def setUp(self):
        """Start a server that hangs on all connections."""
        self.hang_port = self._find_free_port()
        self.server = None
        self.server_thread = None
        self._start_hanging_server()

    def _find_free_port(self):
        """Find a free port on localhost."""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('', 0))
            return s.getsockname()[1]

    def _start_hanging_server(self):
        """Start a TCP server that accepts connections but never responds."""
        class HangingHandler(socketserver.BaseRequestHandler):
            def handle(self):
                # Accept the connection but never send any response
                # Sleep for a long time to simulate a hanging server
                time.sleep(60)

        class HangingServer(socketserver.ThreadingTCPServer):
            allow_reuse_address = True
            daemon_threads = True

        self.server = HangingServer(('127.0.0.1', self.hang_port), HangingHandler)
        self.server_thread = threading.Thread(target=self.server.serve_forever)
        self.server_thread.daemon = True
        self.server_thread.start()

    def tearDown(self):
        """Stop the hanging server."""
        if self.server:
            self.server.shutdown()

    def test_sherlock_does_not_hang_on_unresponsive_server(self):
        """
        Sherlock must complete within a reasonable time even when a server
        never responds. Without a timeout, this test would hang indefinitely.
        This directly reproduces Issue #357.
        """
        import sherlock as sherlock_module

        # Temporarily reduce timeout for faster test execution
        original_timeout = sherlock_module.timeout_limit
        sherlock_module.timeout_limit = 2  # 2 seconds for test speed

        site_data = {
            "HangingSite": {
                "errorType": "status_code",
                "url": f"http://127.0.0.1:{self.hang_port}/{{}}",
                "urlMain": f"http://127.0.0.1:{self.hang_port}/",
                "username_claimed": "blue",
                "username_unclaimed": "noonewouldeverusethis7",
                "rank": 1
            }
        }

        # The test should complete within timeout + some buffer
        # If no timeout is set, this will hang indefinitely (the bug)
        max_allowed_time = sherlock_module.timeout_limit * 3  # generous buffer

        start_time = time.time()
        completed = False

        def run_sherlock():
            nonlocal completed
            try:
                sherlock_module.sherlock(
                    "testuser",
                    site_data,
                    verbose=False,
                    tor=False,
                    unique_tor=False,
                    proxy=None
                )
            except Exception:
                pass
            finally:
                completed = True

        sherlock_thread = threading.Thread(target=run_sherlock)
        sherlock_thread.daemon = True
        sherlock_thread.start()
        sherlock_thread.join(timeout=max_allowed_time)

        elapsed = time.time() - start_time

        # Restore original timeout
        sherlock_module.timeout_limit = original_timeout

        self.assertTrue(
            completed,
            f"Sherlock hung for more than {max_allowed_time}s on an unresponsive server. "
            f"This is the bug described in Issue #357. "
            f"Fix: add timeout parameter to requests."
        )

        self.assertLess(
            elapsed,
            max_allowed_time,
            f"Sherlock took {elapsed:.1f}s which exceeds the maximum allowed {max_allowed_time}s. "
            f"Requests must include a timeout to prevent hanging."
        )


class TestTimeoutUsesGlobalVariable(unittest.TestCase):
    """Test that the timeout passed to requests uses the global timeout_limit variable."""

    def test_timeout_value_matches_global_timeout_limit(self):
        """
        The timeout passed to requests should match the global timeout_limit.
        This ensures the fix properly uses the configured timeout.
        """
        import sherlock as sherlock_module

        captured_timeouts = []

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.elapsed = 50
        mock_response.text = "found"

        def mock_request(*args, **kwargs):
            if 'timeout' in kwargs:
                captured_timeouts.append(kwargs['timeout'])
            future = MagicMock()
            future.result.return_value = mock_response
            return future

        site_data = {
            "TestSite": {
                "errorType": "status_code",
                "url": "https://example.com/{}",
                "urlMain": "https://example.com/",
                "username_claimed": "blue",
                "username_unclaimed": "noonewouldeverusethis7",
                "rank": 1
            }
        }

        # Set a specific timeout value
        test_timeout = 10
        sherlock_module.timeout_limit = test_timeout

        with patch('requests_futures.sessions.FuturesSession.get', side_effect=mock_request), \
             patch('requests_futures.sessions.FuturesSession.head', side_effect=mock_request):
            try:
                sherlock_module.sherlock(
                    "blue",
                    site_data,
                    verbose=False,
                    tor=False,
                    unique_tor=False,
                    proxy=None
                )
            except Exception:
                pass

        if captured_timeouts:
            for timeout_val in captured_timeouts:
                self.assertEqual(
                    timeout_val,
                    test_timeout,
                    f"Timeout passed to request ({timeout_val}) must match "
                    f"timeout_limit global ({test_timeout})"
                )
        else:
            self.fail(
                "No timeout parameter was captured in any request. "
                "The fix requires passing 'timeout=timeout_limit' to all requests."
            )


if __name__ == '__main__':
    unittest.main()
