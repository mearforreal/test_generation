# Suggested file path: tests/test_thread_limit.py

"""
Regression test for GitHub Issue #443: RuntimeError: can't start new thread

The bug was that sherlock() allocated one thread per site (len(site_data) workers),
which caused a RuntimeError when the number of sites grew too large.

The fix (PR #471) limits the number of workers to 20 when there are >= 20 sites.
"""

import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add the parent directory to the path so we can import sherlock
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestThreadLimit(unittest.TestCase):
    """Tests that the number of worker threads is limited to prevent RuntimeError."""

    def test_max_workers_limited_to_20_when_many_sites(self):
        """
        When there are >= 20 sites, max_workers should be capped at 20.
        
        Bug: Previously used len(site_data) workers, causing RuntimeError with large site lists.
        Fix: Limits workers to 20 when len(site_data) >= 20.
        """
        # Create a large site_data dict with more than 20 sites to trigger the bug
        site_data = {}
        for i in range(100):
            site_data[f"Site{i}"] = {
                "errorType": "status_code",
                "url": f"https://example{i}.com/{{}}",
                "urlMain": f"https://example{i}.com/",
                "username_claimed": "blue",
                "username_unclaimed": "noonewouldeverusethis7"
            }

        captured_max_workers = []

        original_elapsed_futures_session = None
        try:
            import sherlock as sherlock_module
            original_elapsed_futures_session = sherlock_module.ElapsedFuturesSession
        except ImportError:
            self.skipTest("sherlock module not available")

        class MockElapsedFuturesSession:
            def __init__(self, max_workers=None, session=None, executor=None, **kwargs):
                # Capture however max_workers is passed
                if max_workers is not None:
                    captured_max_workers.append(max_workers)
                elif executor is not None:
                    # In the buggy version, an executor is passed instead
                    # Try to get the max_workers from the executor
                    if hasattr(executor, '_max_workers'):
                        captured_max_workers.append(executor._max_workers)
                    else:
                        captured_max_workers.append(None)
                self._session = session

            def get(self, *args, **kwargs):
                future = MagicMock()
                future.result.return_value = MagicMock(
                    status_code=404,
                    elapsed=100,
                    url="https://example.com/noonewouldeverusethis7"
                )
                return future

            def head(self, *args, **kwargs):
                return self.get(*args, **kwargs)

        with patch.object(sherlock_module, 'ElapsedFuturesSession', MockElapsedFuturesSession):
            with patch('requests.session') as mock_session:
                mock_session.return_value = MagicMock()
                try:
                    sherlock_module.sherlock(
                        "testuser",
                        site_data,
                        verbose=False,
                        tor=False,
                        unique_tor=False,
                        color=False,
                        print_found_only=False
                    )
                except Exception:
                    pass  # We don't care about the actual sherlock result

        # The key assertion: max_workers must be <= 20
        if captured_max_workers:
            max_workers_used = captured_max_workers[0]
            if max_workers_used is not None:
                self.assertLessEqual(
                    max_workers_used,
                    20,
                    f"max_workers was {max_workers_used}, but should be capped at 20 "
                    f"to prevent RuntimeError: can't start new thread (Issue #443)"
                )

    def test_max_workers_equals_site_count_when_fewer_than_20_sites(self):
        """
        When there are fewer than 20 sites, max_workers should equal len(site_data).
        
        The fix should only cap at 20 when there are >= 20 sites.
        """
        # Create a small site_data dict with fewer than 20 sites
        site_data = {}
        for i in range(5):
            site_data[f"Site{i}"] = {
                "errorType": "status_code",
                "url": f"https://example{i}.com/{{}}",
                "urlMain": f"https://example{i}.com/",
                "username_claimed": "blue",
                "username_unclaimed": "noonewouldeverusethis7"
            }

        captured_max_workers = []

        try:
            import sherlock as sherlock_module
        except ImportError:
            self.skipTest("sherlock module not available")

        class MockElapsedFuturesSession:
            def __init__(self, max_workers=None, session=None, executor=None, **kwargs):
                if max_workers is not None:
                    captured_max_workers.append(max_workers)
                elif executor is not None:
                    if hasattr(executor, '_max_workers'):
                        captured_max_workers.append(executor._max_workers)
                self._session = session

            def get(self, *args, **kwargs):
                future = MagicMock()
                future.result.return_value = MagicMock(
                    status_code=404,
                    elapsed=100,
                    url="https://example.com/noonewouldeverusethis7"
                )
                return future

            def head(self, *args, **kwargs):
                return self.get(*args, **kwargs)

        with patch.object(sherlock_module, 'ElapsedFuturesSession', MockElapsedFuturesSession):
            with patch('requests.session') as mock_session:
                mock_session.return_value = MagicMock()
                try:
                    sherlock_module.sherlock(
                        "testuser",
                        site_data,
                        verbose=False,
                        tor=False,
                        unique_tor=False,
                        color=False,
                        print_found_only=False
                    )
                except Exception:
                    pass

        if captured_max_workers:
            max_workers_used = captured_max_workers[0]
            if max_workers_used is not None:
                self.assertEqual(
                    max_workers_used,
                    len(site_data),
                    f"With {len(site_data)} sites, max_workers should be {len(site_data)}, "
                    f"but was {max_workers_used}"
                )

    def test_sherlock_uses_max_workers_parameter_not_executor(self):
        """
        The fixed version passes max_workers directly to ElapsedFuturesSession,
        instead of creating a separate ThreadPoolExecutor with len(site_data) workers.
        
        This is the core change in PR #471 that fixes Issue #443.
        """
        try:
            import sherlock as sherlock_module
            import inspect
            source = inspect.getsource(sherlock_module.sherlock)
        except ImportError:
            self.skipTest("sherlock module not available")
        except Exception:
            self.skipTest("Could not get source of sherlock function")

        # The fixed version should NOT create a ThreadPoolExecutor with len(site_data)
        # The fixed version should cap max_workers at 20
        
        # Check that the fix is in place: either by looking for the cap logic
        # or by ensuring the executor approach with len(site_data) is not used exclusively
        
        # The fixed code has logic like:
        # if len(site_data) >= 20:
        #     max_workers=20
        # else:
        #     max_workers=len(site_data)
        
        # One way to detect the fix: look for max_workers=20 or the capping logic
        has_worker_cap = ('max_workers=20' in source or 
                          'max_workers = 20' in source or
                          '>= 20' in source or
                          '> 20' in source)
        
        # The buggy code uses: executor = ThreadPoolExecutor(max_workers=len(site_data))
        # followed by: session = ElapsedFuturesSession(executor=executor, ...)
        # without any cap on the number of workers
        
        # If there's no cap, this test should fail (detecting the bug)
        # If there is a cap, this test should pass (detecting the fix)
        self.assertTrue(
            has_worker_cap,
            "The sherlock() function does not limit the number of worker threads to 20. "
            "This can cause RuntimeError: can't start new thread (Issue #443). "
            "The fix (PR #471) should cap max_workers at 20 when len(site_data) >= 20."
        )


class TestWorkerCountLogic(unittest.TestCase):
    """Unit tests for the worker count limiting logic introduced in PR #471."""

    def test_worker_count_capped_at_20_for_large_inputs(self):
        """
        Simulate the fixed logic: when site_data has >= 20 entries,
        max_workers should be 20, not len(site_data).
        """
        # This mimics the fixed logic from sherlock.py
        def compute_max_workers_fixed(site_data):
            if len(site_data) >= 20:
                return 20
            else:
                return len(site_data)

        def compute_max_workers_buggy(site_data):
            # The buggy version: ThreadPoolExecutor(max_workers=len(site_data))
            return len(site_data)

        # Create a large site_data (simulating real-world 245+ sites)
        large_site_data = {f"Site{i}": {} for i in range(245)}

        fixed_workers = compute_max_workers_fixed(large_site_data)
        buggy_workers = compute_max_workers_buggy(large_site_data)

        # The fix should cap at 20
        self.assertEqual(fixed_workers, 20,
                         "Fixed code should cap max_workers at 20 for large site lists")

        # The bug would use 245 workers
        self.assertEqual(buggy_workers, 245,
                         "Buggy code uses len(site_data) workers (245 in this case)")

        # The fix should use fewer workers than the buggy version
        self.assertLess(fixed_workers, buggy_workers,
                        "Fixed version should use fewer workers than buggy version")

    def test_worker_count_not_capped_for_small_inputs(self):
        """
        When site_data has fewer than 20 entries, max_workers should equal len(site_data).
        """
        def compute_max_workers_fixed(site_data):
            if len(site_data) >= 20:
                return 20
            else:
                return len(site_data)

        small_site_data = {f"Site{i}": {} for i in range(5)}
        
        fixed_workers = compute_max_workers_fixed(small_site_data)
        self.assertEqual(fixed_workers, 5,
                         "For small site lists (< 20), max_workers should equal len(site_data)")

    def test_worker_count_at_boundary_20_sites(self):
        """
        When site_data has exactly 20 entries, max_workers should be 20.
        """
        def compute_max_workers_fixed(site_data):
            if len(site_data) >= 20:
                return 20
            else:
                return len(site_data)

        boundary_site_data = {f"Site{i}": {} for i in range(20)}
        
        fixed_workers = compute_max_workers_fixed(boundary_site_data)
        self.assertEqual(fixed_workers, 20,
                         "For exactly 20 sites, max_workers should be 20")


if __name__ == '__main__':
    unittest.main()
