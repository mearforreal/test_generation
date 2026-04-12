# Suggested file path: tests/test_ray_evaluator_import.py

import pytest
import sys
from unittest.mock import patch


def test_ray_evaluator_import_without_ray_installed():
    """
    Test that RayEvaluator fails gracefully when ray is not installed.
    This test should FAIL on buggy code (AttributeError on @ray.remote)
    and PASS on fixed code (proper ImportError with helpful message).
    """
    # Mock ray as not installed by removing it from sys.modules
    # and making import ray raise ImportError
    original_modules = sys.modules.copy()
    
    # Remove ray from sys.modules if it exists
    if 'ray' in sys.modules:
        del sys.modules['ray']
    
    # Mock the import to always fail
    def mock_import(name, *args, **kwargs):
        if name == 'ray':
            raise ImportError("No module named 'ray'")
        return original_import(name, *args, **kwargs)
    
    original_import = __builtins__['__import__']
    
    try:
        with patch('builtins.__import__', side_effect=mock_import):
            # This should trigger the bug in the original code
            # The buggy code tries to use @ray.remote decorator even when ray=None
            # which would cause AttributeError: 'NoneType' object has no attribute 'remote'
            
            # Import the module - this is where the bug manifests
            from agentscope.evaluate._evaluator._ray_evaluator import RayEvaluationActor
            
            # In the fixed version, the classes should import successfully
            # because the decorator is conditional
            assert RayEvaluationActor is not None
            
            # However, trying to use RayEvaluator should raise proper ImportError
            from agentscope.evaluate._evaluator._ray_evaluator import _check_ray_available
            
            with pytest.raises(ImportError, match="Ray is not installed"):
                _check_ray_available()
                
    finally:
        # Restore original modules
        sys.modules.clear()
        sys.modules.update(original_modules)
        __builtins__['__import__'] = original_import


def test_ray_evaluator_decorator_without_ray():
    """
    Test that the ray remote decorator works correctly when ray is not available.
    This specifically tests the @ray.remote decorator issue.
    """
    original_modules = sys.modules.copy()
    
    # Remove ray from sys.modules if it exists
    if 'ray' in sys.modules:
        del sys.modules['ray']
    
    def mock_import(name, *args, **kwargs):
        if name == 'ray':
            raise ImportError("No module named 'ray'")
        return original_import(name, *args, **kwargs)
    
    original_import = __builtins__['__import__']
    
    try:
        with patch('builtins.__import__', side_effect=mock_import):
            # In buggy code, this would fail with AttributeError because
            # ray is None and @ray.remote tries to access None.remote
            from agentscope.evaluate._evaluator._ray_evaluator import (
                RayEvaluationActor, 
                RaySolutionActor,
                _ray_remote_decorator
            )
            
            # Test that the decorator returns the class unchanged when ray is not available
            class TestClass:
                pass
            
            decorated_class = _ray_remote_decorator(TestClass)
            assert decorated_class is TestClass
            
    finally:
        # Restore original modules
        sys.modules.clear()
        sys.modules.update(original_modules)
        __builtins__['__import__'] = original_import


def test_ray_evaluator_classes_instantiation_without_ray():
    """
    Test that attempting to use RayEvaluator classes without ray installed
    gives proper error messages in fixed code, but fails with AttributeError in buggy code.
    """
    original_modules = sys.modules.copy()
    
    if 'ray' in sys.modules:
        del sys.modules['ray']
    
    def mock_import(name, *args, **kwargs):
        if name == 'ray':
            raise ImportError("No module named 'ray'")
        return original_import(name, *args, **kwargs)
    
    original_import = __builtins__['__import__']
    
    try:
        with patch('builtins.__import__', side_effect=mock_import):
            # This import should work in fixed code but fail in buggy code
            # due to @ray.remote decorator trying to access None.remote
            from agentscope.evaluate._evaluator._ray_evaluator import RaySolutionActor
            
            # The class should be importable (fixed version)
            assert RaySolutionActor is not None
            
            # But actually using it should fail appropriately
            # In the fixed version, it would fail when trying to call .remote()
            # In the buggy version, it would have failed already at import time
            
    finally:
        sys.modules.clear()
        sys.modules.update(original_modules)
        __builtins__['__import__'] = original_import
