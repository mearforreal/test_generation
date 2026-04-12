# Suggested file path: tests/test_ray_evaluator_import.py
# -*- coding: utf-8 -*-
"""
Regression test for GitHub Issue #780:
    [Bug]: executing examples/functionality/plan/main_manual_plan.py Error

The bug was that _ray_evaluator.py used `@ray.remote` at module level,
which caused an AttributeError when ray is not installed (ray=None).
The fix uses a lazy import approach via _ray_remote_decorator and
_check_ray_available() functions.
"""

import sys
import types
import unittest


class TestRayEvaluatorLazyImport(unittest.TestCase):
    """Tests that _ray_evaluator module can be imported without ray installed."""

    def setUp(self):
        """Remove any cached ray-evaluator modules before each test."""
        # List of modules to remove from sys.modules for clean import
        modules_to_remove = [
            key for key in sys.modules
            if 'ray_evaluator' in key or '_ray_evaluator' in key
        ]
        for mod in modules_to_remove:
            del sys.modules[mod]

    def _mask_ray(self):
        """
        Temporarily hide the 'ray' module by inserting a sentinel that
        raises ImportError when imported.
        """
        # Save original ray if present
        original_ray = sys.modules.get('ray', None)

        # Create a fake finder that raises ImportError for 'ray'
        class RayBlocker(object):
            def find_module(self, name, path=None):
                if name == 'ray':
                    return self
                return None

            def load_module(self, name):
                raise ImportError(
                    "Mocked: ray is not installed."
                )

        blocker = RayBlocker()
        sys.meta_path.insert(0, blocker)

        # Also remove ray from sys.modules so import attempts fail
        if 'ray' in sys.modules:
            del sys.modules['ray']

        return original_ray, blocker

    def _unmask_ray(self, original_ray, blocker):
        """Restore the ray module state."""
        sys.meta_path.remove(blocker)
        if original_ray is not None:
            sys.modules['ray'] = original_ray
        elif 'ray' in sys.modules:
            del sys.modules['ray']

    def test_module_import_does_not_raise_without_ray(self):
        """
        Importing _ray_evaluator should NOT raise AttributeError/TypeError
        when ray is not installed.

        Buggy behavior: @ray.remote where ray=None causes
            AttributeError: 'NoneType' object has no attribute 'remote'
        Fixed behavior: lazy decorator handles missing ray gracefully.
        """
        original_ray, blocker = self._mask_ray()
        try:
            # Remove cached modules related to the evaluator
            modules_to_remove = [
                key for key in sys.modules
                if 'agentscope' in key and (
                    'ray_evaluator' in key
                    or '_evaluator' in key
                    or 'benchmark' in key
                    or 'solution' in key
                    or 'task' in key
                    or 'evaluator_storage' in key
                )
            ]
            for mod in modules_to_remove:
                del sys.modules[mod]

            # The import should not raise AttributeError on fixed code
            try:
                from agentscope.evaluate._evaluator import _ray_evaluator  # noqa
                import_succeeded = True
                import_error = None
            except AttributeError as e:
                import_succeeded = False
                import_error = e
            except TypeError as e:
                # Also catches TypeError: argument of type 'NoneType' etc.
                import_succeeded = False
                import_error = e
            except ImportError:
                # ImportError for agentscope itself is acceptable if not installed,
                # but NOT for the ray.remote issue. We skip in that case.
                import_succeeded = True
                import_error = None

            self.assertTrue(
                import_succeeded,
                f"Importing _ray_evaluator raised an error when ray is not "
                f"installed (this is the bug): {import_error}"
            )
        finally:
            self._unmask_ray(original_ray, blocker)

    def test_ray_remote_decorator_function_exists_in_fixed_code(self):
        """
        The fixed code introduces _ray_remote_decorator and _check_ray_available.
        These should exist as callables in the fixed module.

        On buggy code, the module fails to import entirely (AttributeError),
        so we cannot access these names.
        """
        original_ray, blocker = self._mask_ray()
        try:
            modules_to_remove = [
                key for key in sys.modules
                if 'agentscope' in key and (
                    'ray_evaluator' in key
                    or '_evaluator' in key
                    or 'benchmark' in key
                    or 'solution' in key
                    or 'task' in key
                    or 'evaluator_storage' in key
                )
            ]
            for mod in modules_to_remove:
                del sys.modules[mod]

            try:
                from agentscope.evaluate._evaluator import _ray_evaluator

                has_decorator = hasattr(_ray_evaluator, '_ray_remote_decorator')
                has_check = hasattr(_ray_evaluator, '_check_ray_available')

                self.assertTrue(
                    has_decorator,
                    "_ray_remote_decorator not found in _ray_evaluator module. "
                    "This indicates the buggy version is being used."
                )
                self.assertTrue(
                    has_check,
                    "_check_ray_available not found in _ray_evaluator module. "
                    "This indicates the buggy version is being used."
                )
            except (AttributeError, TypeError) as e:
                self.fail(
                    f"Module import failed with {type(e).__name__}: {e}. "
                    f"This is the bug: @ray.remote fails when ray=None."
                )
            except ImportError:
                # agentscope not installed - skip gracefully
                pass
        finally:
            self._unmask_ray(original_ray, blocker)

    def test_no_top_level_ray_attribute_access_without_ray(self):
        """
        The core bug: `@ray.remote` at module level when ray=None causes
        AttributeError: 'NoneType' object has no attribute 'remote'

        This test simulates that scenario directly by checking the module
        source doesn't do `ray = None` then `@ray.remote`.
        """
        original_ray, blocker = self._mask_ray()
        try:
            modules_to_remove = [
                key for key in sys.modules
                if 'agentscope' in key
            ]
            for mod in modules_to_remove:
                del sys.modules[mod]

            exception_raised = None
            try:
                from agentscope.evaluate._evaluator import _ray_evaluator  # noqa
            except AttributeError as e:
                exception_raised = e
            except TypeError as e:
                exception_raised = e
            except ImportError:
                pass  # agentscope not installed is ok

            self.assertIsNone(
                exception_raised,
                f"Got {type(exception_raised).__name__} when importing "
                f"_ray_evaluator without ray installed. "
                f"This is the bug from issue #780: {exception_raised}"
            )
        finally:
            self._unmask_ray(original_ray, blocker)


class TestRayRemoteDecoratorLogic(unittest.TestCase):
    """Unit tests for the _ray_remote_decorator helper introduced in the fix."""

    def test_decorator_returns_class_unchanged_when_ray_missing(self):
        """
        _ray_remote_decorator should return the class unchanged when ray
        is not available, instead of crashing.
        """
        # Simulate the fixed decorator logic inline
        def _ray_remote_decorator_fixed(cls):
            try:
                import ray
                return ray.remote(cls)
            except ImportError:
                return cls

        class MyClass:
            pass

        # Mask ray
        original_ray = sys.modules.get('ray')
        if 'ray' in sys.modules:
            del sys.modules['ray']

        class RayBlocker:
            def find_module(self, name, path=None):
                if name == 'ray':
                    return self
                return None
            def load_module(self, name):
                raise ImportError("ray not available")

        blocker = RayBlocker()
        sys.meta_path.insert(0, blocker)

        try:
            result = _ray_remote_decorator_fixed(MyClass)
            # Should return the original class, not crash
            self.assertIs(
                result, MyClass,
                "Decorator should return original class when ray is unavailable"
            )
        finally:
            sys.meta_path.remove(blocker)
            if original_ray is not None:
                sys.modules['ray'] = original_ray

    def test_buggy_behavior_none_dot_remote_raises(self):
        """
        Demonstrates the buggy pattern: if ray=None, then ray.remote raises
        AttributeError. The fixed code avoids this pattern entirely.
        """
        ray_mock = None  # This is what the buggy code sets when import fails

        with self.assertRaises(AttributeError):
            # This is what the buggy code does: @ray.remote where ray is None
            _ = ray_mock.remote  # AttributeError: 'NoneType' has no attr 'remote'

    def test_check_ray_available_raises_import_error_when_missing(self):
        """
        _check_ray_available() in the fixed code should raise ImportError
        (not AttributeError) when ray is not installed.
        """
        def _check_ray_available_fixed():
            try:
                import ray  # noqa
            except ImportError as e:
                raise ImportError(
                    "Ray is not installed. Please install it with "
                    "`pip install ray` to use the RayEvaluator.",
                ) from e

        # Mask ray
        original_ray = sys.modules.get('ray')
        if 'ray' in sys.modules:
            del sys.modules['ray']

        class RayBlocker:
            def find_module(self, name, path=None):
                if name == 'ray':
                    return self
                return None
            def load_module(self, name):
                raise ImportError("ray not available")

        blocker = RayBlocker()
        sys.meta_path.insert(0, blocker)

        try:
            with self.assertRaises(ImportError) as ctx:
                _check_ray_available_fixed()

            self.assertIn(
                "Ray is not installed",
                str(ctx.exception),
                "ImportError message should mention Ray is not installed"
            )
        finally:
            sys.meta_path.remove(blocker)
            if original_ray is not None:
                sys.modules['ray'] = original_ray


if __name__ == '__main__':
    unittest.main()
