# Suggested file path: tests/test_workflow_dag_utf8.py

"""
Regression test for GitHub Issue #513:
Workstation does not support Chinese characters.

The bug was that the generated Python script did not include the
'# -*- coding: utf-8 -*-' encoding declaration, causing a SyntaxError
when the script contained non-ASCII characters (e.g., Chinese characters).

The fix adds '# -*- coding: utf-8 -*-' as the first line of the generated script.
"""

import unittest


class TestWorkflowDagUTF8Encoding(unittest.TestCase):
    """Tests that the generated Python code includes UTF-8 encoding declaration."""

    def _get_format_python_code_function(self):
        """Import and return the format_python_code function."""
        from agentscope.web.workstation.workflow_dag import format_python_code
        return format_python_code

    def test_generated_code_has_utf8_encoding_declaration(self):
        """
        Test that format_python_code produces a script with
        '# -*- coding: utf-8 -*-' as the first line.
        
        This test FAILS on buggy code (missing encoding declaration)
        and PASSES on fixed code (encoding declaration present).
        """
        format_python_code = self._get_format_python_code_function()
        
        # Generate a simple Python code string
        sample_code = "x = 1\nprint(x)\n"
        result = format_python_code(sample_code)
        
        # The first line must be the UTF-8 encoding declaration
        first_line = result.split('\n')[0]
        self.assertEqual(
            first_line,
            "# -*- coding: utf-8 -*-",
            "Generated script must start with '# -*- coding: utf-8 -*-' "
            "to support non-ASCII characters like Chinese."
        )

    def test_generated_code_starts_with_utf8_declaration(self):
        """
        Test that '# -*- coding: utf-8 -*-' appears at the very beginning
        of the generated script content.
        
        This test FAILS on buggy code and PASSES on fixed code.
        """
        format_python_code = self._get_format_python_code_function()
        
        sample_code = "pass\n"
        result = format_python_code(sample_code)
        
        self.assertTrue(
            result.startswith("# -*- coding: utf-8 -*-"),
            f"Expected generated script to start with UTF-8 encoding declaration, "
            f"but got: {repr(result[:100])}"
        )

    def test_generated_code_with_chinese_characters_has_encoding_declaration(self):
        """
        Test that even when Chinese characters are present in the code,
        the generated script includes the UTF-8 encoding declaration.
        
        Without the encoding declaration, Python 2-style interpretation would
        cause a SyntaxError for non-ASCII characters.
        
        This test FAILS on buggy code and PASSES on fixed code.
        """
        format_python_code = self._get_format_python_code_function()
        
        # Simulate code with Chinese characters (as would appear in workflow)
        chinese_code = '# 你好世界\nmessage = "你好"\nprint(message)\n'
        result = format_python_code(chinese_code)
        
        self.assertIn(
            "# -*- coding: utf-8 -*-",
            result,
            "Generated script must contain UTF-8 encoding declaration "
            "to properly handle Chinese characters."
        )
        
        # Verify it's at the very start (Python requires encoding declaration
        # to be on line 1 or 2)
        lines = result.split('\n')
        encoding_line_found = False
        for i, line in enumerate(lines[:2]):  # Check first 2 lines
            if line.strip() == "# -*- coding: utf-8 -*-":
                encoding_line_found = True
                break
        
        self.assertTrue(
            encoding_line_found,
            "UTF-8 encoding declaration must be within the first 2 lines "
            "of the generated script for Python to recognize it."
        )

    def test_utf8_declaration_is_first_line(self):
        """
        Test that the UTF-8 encoding declaration is specifically the FIRST line.
        
        Python's encoding declaration must be on line 1 or 2 to be effective.
        The fix places it as line 1.
        
        This test FAILS on buggy code (no declaration at all) and 
        PASSES on fixed code (declaration is first line).
        """
        format_python_code = self._get_format_python_code_function()
        
        sample_code = "result = 42\n"
        result = format_python_code(sample_code)
        
        lines = result.split('\n')
        self.assertGreater(len(lines), 0, "Generated script should not be empty")
        self.assertEqual(
            lines[0],
            "# -*- coding: utf-8 -*-",
            f"First line of generated script must be the UTF-8 encoding declaration. "
            f"Got: {repr(lines[0])}"
        )


if __name__ == "__main__":
    unittest.main()
