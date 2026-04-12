# Suggested file path: tests/test_rag_example_readme_version_spec.py

"""
Regression test for GitHub Issue #245:
[Bug]: conversation_with_RAG_agents/rag_example.py ERROR

The bug was that the README.md for the RAG example specified package
installation without version constraints:
    pip install llama-index tree_sitter tree-sitter-languages

The fix (PR #248) added specific version requirements:
    pip install llama-index==0.10.30 llama-index-readers-docstring-walker==0.1.3 tree-sitter==0.21.3 tree-sitter-languages==1.10.2

This test verifies that the README contains the correct versioned
package specifications.
"""

import os
import re
import unittest


class TestRAGExampleReadmeVersionSpec(unittest.TestCase):
    """Tests that the RAG example README specifies exact package versions."""

    def setUp(self):
        """Locate the README file for the RAG example."""
        # Try to find the README relative to the test file or repo root
        test_dir = os.path.dirname(os.path.abspath(__file__))
        repo_root = os.path.dirname(test_dir)
        
        self.readme_path = os.path.join(
            repo_root,
            "examples",
            "conversation_with_RAG_agents",
            "README.md",
        )

    def _get_readme_content(self):
        """Read and return the README content."""
        self.assertTrue(
            os.path.exists(self.readme_path),
            f"README.md not found at {self.readme_path}",
        )
        with open(self.readme_path, "r", encoding="utf-8") as f:
            return f.read()

    def test_readme_does_not_use_unversioned_tree_sitter(self):
        """
        Buggy code: README specifies 'tree_sitter' without version.
        Fixed code: README specifies 'tree-sitter==0.21.3'.
        
        This test fails on buggy code (where 'tree_sitter' appears without
        version) and passes on fixed code (where versioned spec is used).
        """
        content = self._get_readme_content()
        
        # The buggy install line uses unversioned 'tree_sitter'
        # The fixed install line uses 'tree-sitter==0.21.3'
        # We assert the unversioned form is NOT present in a pip install line
        unversioned_pattern = re.compile(
            r'pip install\b[^\n]*\btree_sitter\b(?!=)',
            re.IGNORECASE,
        )
        match = unversioned_pattern.search(content)
        self.assertIsNone(
            match,
            "README still contains unversioned 'tree_sitter' in pip install "
            "command. Expected 'tree-sitter==0.21.3' instead. "
            f"Found: {match.group(0) if match else ''}",
        )

    def test_readme_does_not_use_unversioned_tree_sitter_languages(self):
        """
        Buggy code: README specifies 'tree-sitter-languages' without version.
        Fixed code: README specifies 'tree-sitter-languages==1.10.2'.
        """
        content = self._get_readme_content()
        
        # Match 'tree-sitter-languages' NOT followed by '=='
        unversioned_pattern = re.compile(
            r'pip install\b[^\n]*\btree-sitter-languages\b(?!==)',
            re.IGNORECASE,
        )
        match = unversioned_pattern.search(content)
        self.assertIsNone(
            match,
            "README still contains unversioned 'tree-sitter-languages' in "
            "pip install command. Expected 'tree-sitter-languages==1.10.2'. "
            f"Found: {match.group(0) if match else ''}",
        )

    def test_readme_does_not_use_unversioned_llama_index(self):
        """
        Buggy code: README specifies 'llama-index' without version.
        Fixed code: README specifies 'llama-index==0.10.30'.
        """
        content = self._get_readme_content()
        
        # Match 'llama-index' NOT followed by '==' (to exclude versioned specs)
        # We need to be careful not to match 'llama-index-readers-docstring-walker'
        unversioned_pattern = re.compile(
            r'pip install\b[^\n]*\bllama-index\b(?![-=])',
            re.IGNORECASE,
        )
        match = unversioned_pattern.search(content)
        self.assertIsNone(
            match,
            "README still contains unversioned 'llama-index' in pip install "
            "command. Expected 'llama-index==0.10.30'. "
            f"Found: {match.group(0) if match else ''}",
        )

    def test_readme_contains_versioned_llama_index(self):
        """
        Fixed code must contain 'llama-index==0.10.30' in the install command.
        """
        content = self._get_readme_content()
        self.assertIn(
            "llama-index==0.10.30",
            content,
            "README does not contain 'llama-index==0.10.30'. "
            "The fix requires specific version pinning to avoid compatibility "
            "issues with tree-sitter.",
        )

    def test_readme_contains_versioned_tree_sitter(self):
        """
        Fixed code must contain 'tree-sitter==0.21.3' in the install command.
        """
        content = self._get_readme_content()
        self.assertIn(
            "tree-sitter==0.21.3",
            content,
            "README does not contain 'tree-sitter==0.21.3'. "
            "The fix requires pinning tree-sitter to version 0.21.3 to avoid "
            "the 'Could not get parser for language python' error.",
        )

    def test_readme_contains_versioned_tree_sitter_languages(self):
        """
        Fixed code must contain 'tree-sitter-languages==1.10.2'.
        """
        content = self._get_readme_content()
        self.assertIn(
            "tree-sitter-languages==1.10.2",
            content,
            "README does not contain 'tree-sitter-languages==1.10.2'. "
            "The fix requires pinning tree-sitter-languages to 1.10.2.",
        )

    def test_readme_contains_llama_index_readers_docstring_walker(self):
        """
        Fixed code must include 'llama-index-readers-docstring-walker==0.1.3'.
        This package was added as part of the fix.
        """
        content = self._get_readme_content()
        self.assertIn(
            "llama-index-readers-docstring-walker==0.1.3",
            content,
            "README does not contain "
            "'llama-index-readers-docstring-walker==0.1.3'. "
            "This package was added as part of the fix in PR #248.",
        )

    def test_readme_pip_install_line_matches_fixed_format(self):
        """
        The pip install line in the fixed README should exactly match the
        format specified in PR #248:
        pip install llama-index==0.10.30 llama-index-readers-docstring-walker==0.1.3 tree-sitter==0.21.3 tree-sitter-languages==1.10.2
        """
        content = self._get_readme_content()
        
        expected_install_line = (
            "pip install llama-index==0.10.30 "
            "llama-index-readers-docstring-walker==0.1.3 "
            "tree-sitter==0.21.3 "
            "tree-sitter-languages==1.10.2"
        )
        
        self.assertIn(
            expected_install_line,
            content,
            f"README does not contain the expected versioned pip install line. "
            f"Expected to find:\n{expected_install_line}\n\n"
            "This version specification is required to fix the compatibility "
            "issue reported in GitHub Issue #245.",
        )


if __name__ == "__main__":
    unittest.main()
