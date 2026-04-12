# tests/test_json_loads_with_repair_regression.py
# -*- coding: utf-8 -*-
"""Regression tests for _json_loads_with_repair bug fix (Issue #1058).

These tests verify that _json_loads_with_repair:
1. Does NOT enter an infinite/long repair loop for complex strings with
   special characters (newlines, quotes, multi-line YAML/JSON content).
2. Returns quickly and safely, returning an empty dict when parsing fails.
3. Uses stream_stable=True in repair_json to avoid hangs.
"""
import json
import time
import unittest
from unittest.mock import patch, MagicMock


class TestJsonLoadsWithRepairRegression(unittest.TestCase):
    """Regression tests for the _json_loads_with_repair hang bug."""

    def _import_function(self):
        """Import the function under test."""
        from agentscope._utils._common import _json_loads_with_repair
        return _json_loads_with_repair

    def test_complex_multiline_yaml_content_does_not_hang(self):
        """Test that complex multi-line YAML content doesn't cause a hang.
        
        The buggy code would iterate len(json_str)-1 times trying to repair
        truncations of a long string, causing a system hang.
        The fixed code should return quickly.
        """
        _json_loads_with_repair = self._import_function()
        
        # Simulate a file_content parameter with multi-line YAML content
        # This is the type of input that caused the bug
        yaml_content = """name: test_model
version: "1.0"
fields:
  - name: id
    type: integer
    description: "Primary key"
  - name: title
    type: string
    description: "The title of the item"
  - name: description
    type: text
    description: "A detailed description\\nwith newlines"
  - name: created_at
    type: datetime
relationships:
  - model: User
    type: belongs_to
    foreign_key: user_id
"""
        # Create a JSON string that is malformed - contains the YAML as a value
        # This simulates incomplete streaming output from an LLM tool call
        complex_json_str = '{"file_content": "' + yaml_content.replace('"', '\\"').replace('\n', '\\n') + '"'
        # Note: this is intentionally missing the closing brace to simulate
        # incomplete streaming JSON
        
        start_time = time.time()
        result = _json_loads_with_repair(complex_json_str)
        elapsed = time.time() - start_time
        
        # The function must complete quickly (within 5 seconds)
        # The buggy code would iterate thousands of times and take much longer
        self.assertLess(
            elapsed, 5.0,
            f"_json_loads_with_repair took {elapsed:.2f}s - possible hang! "
            f"The buggy loop iterates len(json_str)-1={len(complex_json_str)-1} times."
        )
        
        # Result must be a dict (either parsed or empty)
        self.assertIsInstance(result, dict)

    def test_multiline_string_with_newlines_does_not_hang(self):
        """Test that strings with actual newline characters don't cause hangs."""
        _json_loads_with_repair = self._import_function()
        
        # Multi-line content with newlines
        content_with_newlines = (
            '{"file_content": "line1\\nline2\\nline3\\n'
            'key: value\\nanother_key: another_value\\n'
        )
        
        start_time = time.time()
        result = _json_loads_with_repair(content_with_newlines)
        elapsed = time.time() - start_time
        
        self.assertLess(elapsed, 5.0,
            f"Function took {elapsed:.2f}s - possible infinite loop!")
        self.assertIsInstance(result, dict)

    def test_large_incomplete_json_returns_quickly(self):
        """Test that large incomplete JSON strings are handled quickly.
        
        The buggy code has O(n^2) behavior for a string of length n,
        since it calls repair_json for each truncation from n-1 down to 1.
        """
        _json_loads_with_repair = self._import_function()
        
        # Create a moderately large malformed JSON string
        # 500 chars * O(n) iterations = potentially very slow in buggy code
        large_value = "x" * 500
        large_json = '{"key": "' + large_value  # Missing closing quote and brace
        
        start_time = time.time()
        result = _json_loads_with_repair(large_json)
        elapsed = time.time() - start_time
        
        # Buggy code would do ~500 iterations, each calling repair_json
        # This should be fast in the fixed version
        self.assertLess(elapsed, 5.0,
            f"Function took {elapsed:.2f}s for string of length {len(large_json)}. "
            f"Buggy code would do O(n^2) work.")
        self.assertIsInstance(result, dict)

    def test_repair_json_called_with_stream_stable_true(self):
        """Test that repair_json is called with stream_stable=True in the fix.
        
        The fix passes stream_stable=True to repair_json to avoid issues
        with incomplete streaming content. The buggy code doesn't pass this.
        """
        _json_loads_with_repair = self._import_function()
        
        with patch('agentscope._utils._common.repair_json') as mock_repair:
            # Make repair_json return a valid JSON dict string
            mock_repair.return_value = '{"key": "value"}'
            
            result = _json_loads_with_repair('{"key": "value"}')
            
            # Verify repair_json was called with stream_stable=True
            mock_repair.assert_called_once()
            call_kwargs = mock_repair.call_args
            
            # Check that stream_stable=True was passed
            # In the fixed code: repair_json(json_str, stream_stable=True)
            if call_kwargs.kwargs:
                self.assertIn('stream_stable', call_kwargs.kwargs,
                    "Fixed code should pass stream_stable=True to repair_json")
                self.assertTrue(call_kwargs.kwargs['stream_stable'],
                    "stream_stable should be True in the fixed code")
            else:
                # If passed as positional arg, check args
                # repair_json(json_str, stream_stable=True)
                self.fail(
                    "repair_json should be called with stream_stable=True keyword argument. "
                    "The buggy code doesn't pass this argument."
                )

    def test_no_truncation_loop_on_failure(self):
        """Test that on failure, the function does NOT iterate through all truncations.
        
        The buggy code has:
            for i in range(len(json_str) - 1, 0, -1):
                repaired = repair_json(json_str[:i])
                ...
        
        The fixed code removes this loop entirely and just returns {}.
        We verify this by checking repair_json is called only once (not n times).
        """
        _json_loads_with_repair = self._import_function()
        
        # Make repair_json always raise an exception to trigger the fallback
        call_count = [0]
        
        def counting_repair_json(s, **kwargs):
            call_count[0] += 1
            raise ValueError("Simulated repair failure")
        
        test_str = '{"broken": "json'  # length = 16, buggy code would call 15 times
        
        with patch('agentscope._utils._common.repair_json', side_effect=counting_repair_json):
            result = _json_loads_with_repair(test_str)
        
        # Fixed code: repair_json called exactly once
        # Buggy code: repair_json called len(test_str)-1 = 15 times
        self.assertEqual(result, {},
            "Should return empty dict when repair fails")
        self.assertEqual(call_count[0], 1,
            f"repair_json should be called exactly once (fixed behavior), "
            f"but was called {call_count[0]} times. "
            f"Buggy code calls it {len(test_str)-1} times in a loop.")

    def test_returns_empty_dict_on_unparseable_input(self):
        """Test that completely unparseable input returns empty dict."""
        _json_loads_with_repair = self._import_function()
        
        # Various inputs that can't be parsed as a dict
        test_cases = [
            "not json at all @#$%",
            "",
            '["list", "not", "dict"]',
        ]
        
        for test_input in test_cases:
            result = _json_loads_with_repair(test_input)
            self.assertIsInstance(result, dict,
                f"Should return dict for input: {test_input!r}")

    def test_valid_json_parsed_correctly(self):
        """Test that valid JSON is still parsed correctly after the fix."""
        _json_loads_with_repair = self._import_function()
        
        valid_cases = [
            ('{"key": "value"}', {"key": "value"}),
            ('{"name": "test", "age": 25}', {"name": "test", "age": 25}),
            ('{"file_content": "hello\\nworld"}', {"file_content": "hello\nworld"}),
        ]
        
        for json_str, expected in valid_cases:
            result = _json_loads_with_repair(json_str)
            self.assertEqual(result, expected,
                f"Valid JSON should parse correctly: {json_str!r}")

    def test_incomplete_json_with_special_chars_returns_quickly(self):
        """Test that incomplete JSON with special characters (the bug trigger) returns quickly.
        
        This specifically tests the scenario described in the bug report:
        file_content parameter with multi-line YAML/JSON content.
        """
        _json_loads_with_repair = self._import_function()
        
        # Simulate what an LLM would stream for a write_file tool call
        # with YAML content - this is the exact scenario from the bug report
        partial_tool_call = '''{
  "filename": "model_definition.yaml",
  "file_content": "name: DataModel\\nversion: \\"1.0.0\\"\\nfields:\\n  - id: integer\\n  - name: string\\n  - created_at: datetime\\nrelationships:\\n  - User: belongs_to\\n'''
        
        start_time = time.time()
        result = _json_loads_with_repair(partial_tool_call)
        elapsed = time.time() - start_time
        
        self.assertLess(elapsed, 5.0,
            f"Should complete quickly, took {elapsed:.2f}s. "
            "This is the exact scenario from bug report #1058.")
        self.assertIsInstance(result, dict)

    def test_warning_logged_on_failure_not_silent(self):
        """Test that a warning is logged when parsing fails (fixed behavior).
        
        The fixed code logs a warning with the (truncated) input string.
        The buggy code also logs but only after exhausting all truncations.
        """
        _json_loads_with_repair = self._import_function()
        
        with patch('agentscope._utils._common.repair_json') as mock_repair, \
             patch('agentscope._utils._common.logger') as mock_logger:
            
            mock_repair.side_effect = Exception("parse error")
            
            result = _json_loads_with_repair("invalid json string")
            
            # The fixed code should log a warning
            self.assertEqual(result, {})
            mock_logger.warning.assert_called_once()
            
            # Check warning message format matches the fixed code
            warning_call = mock_logger.warning.call_args
            warning_msg = warning_call[0][0] if warning_call[0] else ""
            self.assertIn("Failed to load JSON dict",
                warning_msg,
                "Warning message should match fixed code format: "
                "'Failed to load JSON dict from string: ...'")

    def test_long_string_truncated_in_warning(self):
        """Test that long strings are truncated to 100 chars in warning messages.
        
        The fixed code truncates strings > 100 chars with '...' suffix.
        """
        _json_loads_with_repair = self._import_function()
        
        long_str = "x" * 200  # 200 char string
        
        with patch('agentscope._utils._common.repair_json') as mock_repair, \
             patch('agentscope._utils._common.logger') as mock_logger:
            
            mock_repair.side_effect = Exception("parse error")
            
            _json_loads_with_repair(long_str)
            
            # Check that the logged string is truncated
            warning_call = mock_logger.warning.call_args
            if warning_call and len(warning_call[0]) > 1:
                log_str = warning_call[0][1]  # Second positional arg is the log_str
                # Fixed code: log_str = json_str[:100] + "..."
                self.assertLessEqual(len(log_str), 104,  # 100 + len("...")
                    f"Warning string should be truncated to 100 chars + '...', "
                    f"got length {len(log_str)}: {log_str!r}")


class TestJsonLoadsWithRepairPerformance(unittest.TestCase):
    """Performance regression tests to catch the O(n^2) loop bug."""

    def _import_function(self):
        from agentscope._utils._common import _json_loads_with_repair
        return _json_loads_with_repair

    def test_performance_scales_linearly_not_quadratically(self):
        """Test that performance doesn't degrade quadratically with input size.
        
        The buggy code has O(n) calls to repair_json where n = len(json_str),
        and each call to repair_json is O(n), making the total O(n^2).
        
        We test that a 10x larger input doesn't take 100x longer.
        """
        _json_loads_with_repair = self._import_function()
        
        # Small input - baseline
        small_input = '{"key": "' + 'a' * 50 + '"'  # ~60 chars, incomplete
        
        # Large input - should not be 100x slower
        large_input = '{"key": "' + 'a' * 500 + '"'  # ~510 chars, incomplete
        
        # Time small input
        start = time.time()
        for _ in range(3):
            _json_loads_with_repair(small_input)
        small_time = (time.time() - start) / 3
        
        # Time large input
        start = time.time()
        for _ in range(3):
            _json_loads_with_repair(large_input)
        large_time = (time.time() - start) / 3
        
        # If buggy: large_time / small_time ¡Ö (500/50)^2 = 100x
        # If fixed: large_time / small_time ¡Ö 1x (single call to repair_json)
        if small_time > 0:
            ratio = large_time / small_time
            self.assertLess(ratio, 50,
                f"Performance ratio (large/small) = {ratio:.1f}x. "
                f"Buggy O(n^2) code would show ~100x slowdown. "
                f"Small: {small_time*1000:.1f}ms, Large: {large_time*1000:.1f}ms")


if __name__ == "__main__":
    unittest.main()
