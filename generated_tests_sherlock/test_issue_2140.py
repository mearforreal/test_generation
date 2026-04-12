# Suggested file path: tests/test_site_list_paths.py

"""
Regression test for GitHub Issue #2140:
Verifies that devel/site-list.py uses correct relative paths
('sherlock/resources/data.json') instead of incorrect paths
('../sherlock/resources/data.json').
"""

import ast
import os
import unittest


class TestSiteListPaths(unittest.TestCase):
    """Test that site-list.py uses correct file paths."""

    def setUp(self):
        """Load and parse the site-list.py source file."""
        # Find the site-list.py file relative to the project root
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        self.site_list_path = os.path.join(project_root, "devel", "site-list.py")

        with open(self.site_list_path, "r", encoding="utf-8") as f:
            self.source_code = f.read()

    def test_data_json_read_path_does_not_use_parent_directory(self):
        """
        Regression test for Issue #2140:
        The read path for data.json should NOT contain '../' prefix.
        Buggy code: '../sherlock/resources/data.json'
        Fixed code: 'sherlock/resources/data.json'
        """
        self.assertNotIn(
            "../sherlock/resources/data.json",
            self.source_code,
            "Bug #2140: site-list.py uses incorrect path '../sherlock/resources/data.json' "
            "for reading data.json. Should be 'sherlock/resources/data.json'."
        )

    def test_data_json_write_path_does_not_use_parent_directory(self):
        """
        Regression test for Issue #2140:
        The write path for data.json should NOT contain '../' prefix.
        Buggy code: '../sherlock/resources/data.json'
        Fixed code: 'sherlock/resources/data.json'
        """
        # Count occurrences - both read and write used the wrong path
        buggy_path_count = self.source_code.count("../sherlock/resources/data.json")
        self.assertEqual(
            buggy_path_count,
            0,
            f"Bug #2140: Found {buggy_path_count} occurrence(s) of incorrect path "
            "'../sherlock/resources/data.json' in site-list.py. "
            "Should use 'sherlock/resources/data.json' instead."
        )

    def test_data_json_correct_path_is_used(self):
        """
        Regression test for Issue #2140:
        The correct path 'sherlock/resources/data.json' should be used.
        """
        correct_path = "sherlock/resources/data.json"
        self.assertIn(
            correct_path,
            self.source_code,
            f"site-list.py should contain the correct path '{correct_path}' "
            "but it was not found."
        )

    def test_data_json_correct_path_used_for_both_read_and_write(self):
        """
        Regression test for Issue #2140:
        The correct path 'sherlock/resources/data.json' should appear
        at least twice (once for read, once for write).
        """
        correct_path = "sherlock/resources/data.json"
        correct_path_count = self.source_code.count(correct_path)
        self.assertGreaterEqual(
            correct_path_count,
            2,
            f"site-list.py should contain '{correct_path}' at least twice "
            f"(for both read and write operations), but found {correct_path_count} occurrence(s)."
        )

    def test_open_calls_use_correct_paths_via_ast(self):
        """
        Regression test for Issue #2140:
        Parse the AST to verify open() calls use correct paths.
        """
        tree = ast.parse(self.source_code)

        open_call_paths = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                # Check for open() calls
                func = node.func
                is_open_call = (
                    (isinstance(func, ast.Name) and func.id == "open") or
                    (isinstance(func, ast.Attribute) and func.attr == "open")
                )
                if is_open_call and node.args:
                    first_arg = node.args[0]
                    if isinstance(first_arg, ast.Constant) and isinstance(first_arg.value, str):
                        open_call_paths.append(first_arg.value)

        # Check that none of the open() calls use the buggy path
        for path in open_call_paths:
            if "data.json" in path:
                self.assertFalse(
                    path.startswith("../"),
                    f"Bug #2140: open() call uses incorrect path '{path}'. "
                    "data.json paths should not start with '../'."
                )
                self.assertEqual(
                    path,
                    "sherlock/resources/data.json",
                    f"Bug #2140: open() call uses incorrect path '{path}'. "
                    "Expected 'sherlock/resources/data.json'."
                )


if __name__ == "__main__":
    unittest.main()
