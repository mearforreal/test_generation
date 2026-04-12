# Suggested file path: tests/test_type_hints_regression.py

"""
Regression tests for GitHub Issue #869 / PR #877:
Add type hints to all functions and methods.

These tests verify that:
1. QueryResult is importable from result module
2. QueryNotify is importable from notify module
3. QueryResult is importable from notify module (the key bug fix)
4. Future is importable from concurrent.futures._base
5. List is importable from typing (used in sites.py)
6. Type hints are present on the relevant functions/methods
"""

import pytest
import sys
import os
import inspect

# Add sherlock directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'sherlock'))


class TestImports:
    """Test that all required imports work correctly after the fix."""

    def test_query_result_importable_from_result(self):
        """QueryResult should be importable from result module."""
        try:
            from result import QueryResult
            assert QueryResult is not None
        except ImportError as e:
            pytest.fail(f"Failed to import QueryResult from result: {e}")

    def test_query_status_importable_from_result(self):
        """QueryStatus should be importable from result module."""
        try:
            from result import QueryStatus
            assert QueryStatus is not None
        except ImportError as e:
            pytest.fail(f"Failed to import QueryStatus from result: {e}")

    def test_query_result_importable_from_notify(self):
        """
        QueryResult should be importable from notify module after fix.
        
        Bug: notify.py only imported QueryStatus, not QueryResult.
        Fix: notify.py now imports both QueryStatus and QueryResult.
        """
        try:
            # The buggy version of notify.py only imports QueryStatus
            # The fixed version imports both QueryStatus and QueryResult
            import notify
            # Check that notify module has access to QueryResult
            # by importing it directly as the fixed code does
            from result import QueryResult
            # Verify notify module imports QueryResult (fixed behavior)
            import importlib
            notify_source = inspect.getsource(notify)
            assert 'QueryResult' in notify_source, \
                "notify.py should import QueryResult (added in fix)"
        except ImportError as e:
            pytest.fail(f"Import error: {e}")

    def test_query_notify_importable_from_notify(self):
        """
        QueryNotify should be importable from notify module.
        
        Bug: sherlock.py didn't import QueryNotify from notify.
        Fix: sherlock.py now imports QueryNotify from notify.
        """
        try:
            from notify import QueryNotify
            assert QueryNotify is not None
        except ImportError as e:
            pytest.fail(f"Failed to import QueryNotify from notify: {e}")

    def test_query_notify_print_importable_from_notify(self):
        """QueryNotifyPrint should be importable from notify module."""
        try:
            from notify import QueryNotifyPrint
            assert QueryNotifyPrint is not None
        except ImportError as e:
            pytest.fail(f"Failed to import QueryNotifyPrint from notify: {e}")

    def test_future_importable_from_concurrent_futures(self):
        """Future should be importable from concurrent.futures._base."""
        try:
            from concurrent.futures._base import Future
            assert Future is not None
        except ImportError as e:
            pytest.fail(f"Failed to import Future from concurrent.futures._base: {e}")

    def test_list_importable_from_typing(self):
        """List should be importable from typing (used in sites.py)."""
        try:
            from typing import List
            assert List is not None
        except ImportError as e:
            pytest.fail(f"Failed to import List from typing: {e}")


class TestNotifyModuleImportsQueryResult:
    """Test that notify.py properly imports QueryResult."""

    def test_notify_module_imports_query_result(self):
        """
        The notify module should import QueryResult from result.
        
        This is the core fix: buggy code only had 'from result import QueryStatus'
        Fixed code has 'from result import QueryStatus, QueryResult'
        """
        import notify
        notify_source = inspect.getsource(notify)
        
        # The fixed version should have QueryResult in the import from result
        assert 'QueryResult' in notify_source, \
            "notify.py must import QueryResult from result module"
        
        # Specifically check the import line contains QueryResult
        import_lines = [line for line in notify_source.split('\n') 
                       if 'from result import' in line]
        assert len(import_lines) > 0, "notify.py should have 'from result import' statement"
        
        combined_imports = ' '.join(import_lines)
        assert 'QueryResult' in combined_imports, \
            f"'from result import' in notify.py should include QueryResult. Found: {import_lines}"


class TestSherlockModuleImports:
    """Test that sherlock.py has the correct imports."""

    def test_sherlock_imports_query_notify(self):
        """
        sherlock.py should import QueryNotify from notify.
        
        Bug: sherlock.py only imported QueryNotifyPrint from notify.
        Fix: sherlock.py now imports both QueryNotifyPrint and QueryNotify.
        """
        try:
            import sherlock
            sherlock_source = inspect.getsource(sherlock)
            
            # Check that QueryNotify is imported in sherlock
            assert 'QueryNotify' in sherlock_source, \
                "sherlock.py should import QueryNotify"
            
            # Check the import line
            import_lines = [line for line in sherlock_source.split('\n')
                           if 'from notify import' in line]
            assert len(import_lines) > 0, "sherlock.py should have 'from notify import' statement"
            
            combined_imports = ' '.join(import_lines)
            assert 'QueryNotify' in combined_imports, \
                f"sherlock.py should import QueryNotify from notify. Found: {import_lines}"
        except ImportError as e:
            pytest.skip(f"Could not import sherlock module (may need dependencies): {e}")

    def test_sherlock_imports_future(self):
        """
        sherlock.py should import Future from concurrent.futures._base.
        
        This was added in the fix.
        """
        try:
            import sherlock
            sherlock_source = inspect.getsource(sherlock)
            
            assert 'Future' in sherlock_source, \
                "sherlock.py should import Future from concurrent.futures._base"
            assert 'concurrent.futures._base' in sherlock_source, \
                "sherlock.py should import from concurrent.futures._base"
        except ImportError as e:
            pytest.skip(f"Could not import sherlock module (may need dependencies): {e}")


class TestSitesModuleImports:
    """Test that sites.py has the correct imports."""

    def test_sites_imports_list_from_typing(self):
        """
        sites.py should import List from typing.
        
        This was added in the fix for type hints on site_name_list method.
        """
        try:
            import sites
            sites_source = inspect.getsource(sites)
            
            assert 'from typing import' in sites_source, \
                "sites.py should import from typing module"
            assert 'List' in sites_source, \
                "sites.py should import List from typing"
        except ImportError as e:
            pytest.skip(f"Could not import sites module (may need dependencies): {e}")


class TestTypeHintsPresent:
    """Test that type hints are present on key functions/methods."""

    def test_query_result_init_has_type_hints(self):
        """QueryResult.__init__ should have type hints after fix."""
        from result import QueryResult
        
        hints = QueryResult.__init__.__annotations__
        # The fixed version adds type hints to __init__ parameters
        # username: str, site_name: str, site_url_user: str, 
        # status: QueryStatus, query_time: int=None, context: str=None
        assert len(hints) > 0, \
            "QueryResult.__init__ should have type hints (added in fix)"

    def test_query_notify_init_has_type_hints(self):
        """QueryNotify.__init__ should have type hints after fix."""
        from notify import QueryNotify
        
        hints = QueryNotify.__init__.__annotations__
        assert len(hints) > 0, \
            "QueryNotify.__init__ should have type hints (added in fix)"

    def test_query_notify_start_has_type_hints(self):
        """QueryNotify.start should have type hints after fix."""
        from notify import QueryNotify
        
        hints = QueryNotify.start.__annotations__
        assert len(hints) > 0, \
            "QueryNotify.start should have type hints (added in fix)"
        assert 'return' in hints, \
            "QueryNotify.start should have return type hint -> None"

    def test_query_notify_update_has_type_hints(self):
        """QueryNotify.update should have type hints after fix."""
        from notify import QueryNotify
        
        hints = QueryNotify.update.__annotations__
        assert len(hints) > 0, \
            "QueryNotify.update should have type hints (added in fix)"

    def test_query_notify_finish_has_type_hints(self):
        """QueryNotify.finish should have type hints after fix."""
        from notify import QueryNotify
        
        hints = QueryNotify.finish.__annotations__
        assert len(hints) > 0, \
            "QueryNotify.finish should have type hints (added in fix)"
        assert 'return' in hints, \
            "QueryNotify.finish should have return type hint -> None"

    def test_query_notify_print_init_has_type_hints(self):
        """QueryNotifyPrint.__init__ should have type hints after fix."""
        from notify import QueryNotifyPrint
        
        hints = QueryNotifyPrint.__init__.__annotations__
        assert len(hints) > 0, \
            "QueryNotifyPrint.__init__ should have type hints (added in fix)"

    def test_query_notify_print_start_has_type_hints(self):
        """QueryNotifyPrint.start should have type hints after fix."""
        from notify import QueryNotifyPrint
        
        hints = QueryNotifyPrint.start.__annotations__
        assert len(hints) > 0, \
            "QueryNotifyPrint.start should have type hints (added in fix)"


class TestNotifyImportBugSpecific:
    """
    Specific test targeting the exact bug: notify.py missing QueryResult import.
    """

    def test_can_use_query_result_type_in_notify_context(self):
        """
        The core bug was that notify.py did not import QueryResult.
        After fix, QueryResult should be accessible in notify module's namespace.
        """
        import notify
        
        # In the fixed version, QueryResult is imported in notify.py
        # so it should be accessible in the module's namespace
        assert hasattr(notify, 'QueryResult'), \
            ("notify module should have QueryResult in its namespace. "
             "Bug: 'from result import QueryStatus' (missing QueryResult). "
             "Fix: 'from result import QueryStatus, QueryResult'")

    def test_notify_module_has_both_query_status_and_query_result(self):
        """
        notify.py should import both QueryStatus and QueryResult after fix.
        """
        import notify
        
        assert hasattr(notify, 'QueryStatus'), \
            "notify module should have QueryStatus (was present before fix too)"
        
        assert hasattr(notify, 'QueryResult'), \
            ("notify module should have QueryResult (added in fix). "
             "The buggy version only imports QueryStatus, not QueryResult.")
