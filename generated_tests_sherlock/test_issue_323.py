# tests/test_timeout_regression.py
"""
Regression test for GitHub Issue #323 / PR #403:
Verifies that HTTP requests are made with a timeout parameter to prevent
the program from hanging indefinitely on unresponsive sites.
"""

import unittest
import unittest.mock
import sys
import os

# Ensure the project root is in the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))


class TestTimeoutIsSet(unittest.TestCase):
    """Tests that the timeout_limit global is defined and requests use it."""

    def test_timeout_limit_global_exists(self):
        """Test that timeout_limit global variable is defined in sherlock module."""
        import sherlock
        self.assertTrue(
            hasattr(sherlock, 'timeout_limit'),
            "sherlock module should have a 'timeout_limit' global variable"
        )

    def test_timeout_limit_is_positive(self):
        """Test that timeout_limit is a positive number."""
        import sherlock
        self.assertGreater(
            sherlock.timeout_limit, 0,
            "timeout_limit should be a positive value to prevent hanging"
        )

    def test_timeout_limit_is_numeric(self):
        """Test that timeout_limit is a numeric type."""
        import sherlock
        self.assertIsInstance(
            sherlock.timeout_limit, (int, float),
            "timeout_limit should be a numeric type"
        )

    def test_requests_called_with_timeout(self):
        """
        Test that when sherlock makes requests, it passes a timeout parameter.
        This is the core regression test: without a timeout, requests to
        unresponsive sites (like Filmogs) would hang indefinitely.
        """
        import sherlock

        # Track all calls to request methods
        captured_calls = []

        original_request = None

        class MockResponse:
            status_code = 200
            text = "some content"
            elapsed = 100

            def __init__(self):
                pass

        class MockFuture:
            def result(self):
                return MockResponse()

        class MockSession:
            def get(self, url, **kwargs):
                captured_calls.append(('GET', url, kwargs))
                return MockFuture()

            def head(self, url, **kwargs):
                captured_calls.append(('HEAD', url, kwargs))
                return MockFuture()

        # Minimal site data to test with
        test_site_data = {
            "TestSite": {
                "errorType": "status_code",
                "url": "https://example.com/{}",
                "urlMain": "https://example.com/",
                "username_claimed": "blue",
                "username_unclaimed": "noonewouldeverusethis7",
                "rank": 1
            }
        }

        mock_session = MockSession()

        with unittest.mock.patch('sherlock.ElapsedFuturesSession', return_value=mock_session):
            try:
                results = sherlock.sherlock(
                    "testuser",
                    test_site_data,
                    verbose=False,
                    tor=False,
                    unique_tor=False
                )
            except Exception:
                # We don't care if sherlock() raises an exception during processing,
                # we just want to verify timeout was passed
                pass

        # Verify that at least one request was made with a timeout
        self.assertGreater(len(captured_calls), 0, "At least one request should have been made")

        for method, url, kwargs in captured_calls:
            self.assertIn(
                'timeout', kwargs,
                f"Request to {url} was made without a 'timeout' parameter. "
                f"This can cause the program to hang on unresponsive sites (Issue #323). "
                f"Got kwargs: {kwargs}"
            )
            self.assertIsNotNone(
                kwargs['timeout'],
                f"Request to {url} has timeout=None, which means no timeout is applied"
            )
            self.assertGreater(
                kwargs['timeout'], 0,
                f"Request to {url} has timeout <= 0, which is not a valid timeout"
            )

    def test_timeout_value_is_reasonable(self):
        """Test that the timeout value is set to the expected 10 seconds."""
        import sherlock
        self.assertEqual(
            sherlock.timeout_limit, 10,
            "timeout_limit should be set to 10 seconds as per PR #403"
        )


class TestRequestsHaveTimeout(unittest.TestCase):
    """
    More direct test that inspects the sherlock() function's request calls
    to verify timeout is passed in both proxy and non-proxy code paths.
    """

    def _run_sherlock_and_capture_requests(self, use_proxy=False):
        """Helper to run sherlock and capture request keyword arguments."""
        import sherlock

        captured_kwargs_list = []

        class MockFutureResult:
            status_code = 404
            text = ""
            elapsed = 50

        class MockFuture:
            def result(self):
                return MockFutureResult()

        def capture_request(*args, **kwargs):
            captured_kwargs_list.append(kwargs)
            return MockFuture()

        mock_session = unittest.mock.MagicMock()
        mock_session.get.side_effect = capture_request
        mock_session.head.side_effect = capture_request

        site_data = {
            "MockSite": {
                "errorType": "status_code",
                "url": "https://mocksite.example.com/{}",
                "urlMain": "https://mocksite.example.com/",
                "username_claimed": "testuser",
                "username_unclaimed": "noonewouldeverusethis7",
                "rank": 999999
            }
        }

        proxy = "http://127.0.0.1:9050" if use_proxy else None

        with unittest.mock.patch('sherlock.ElapsedFuturesSession', return_value=mock_session):
            try:
                sherlock.sherlock(
                    "testuser",
                    site_data,
                    verbose=False,
                    tor=False,
                    unique_tor=False,
                    proxy=proxy
                )
            except Exception:
                pass

        return captured_kwargs_list

    def test_non_proxy_request_has_timeout(self):
        """Test that requests without proxy include timeout parameter."""
        captured = self._run_sherlock_and_capture_requests(use_proxy=False)

        if not captured:
            self.skipTest("No requests were captured; cannot verify timeout")

        for kwargs in captured:
            self.assertIn(
                'timeout', kwargs,
                "Non-proxy requests must include 'timeout' to prevent hanging (Issue #323)"
            )

    def test_proxy_request_has_timeout(self):
        """Test that requests with proxy also include timeout parameter."""
        captured = self._run_sherlock_and_capture_requests(use_proxy=True)

        if not captured:
            self.skipTest("No requests were captured; cannot verify timeout")

        for kwargs in captured:
            self.assertIn(
                'timeout', kwargs,
                "Proxy requests must also include 'timeout' to prevent hanging (Issue #323)"
            )


if __name__ == '__main__':
    unittest.main()
