# Suggested file path: tests/test_multisource_rag_app_readme.py

"""
Regression test for GitHub Issue #549:
Verifies that the path in multisource_rag_app/README.md uses 'applications'
(with 's') instead of the buggy 'application' (without 's').
"""

import os
import unittest


class TestMultisourceRagAppReadmePath(unittest.TestCase):
    """Test that the README.md contains the correct directory path."""

    def setUp(self):
        """Set up the path to the README file."""
        # Navigate from this test file to the README
        # Assumes tests are run from the repo root or the test file is in tests/
        repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.readme_path = os.path.join(
            repo_root,
            "applications",
            "multisource_rag_app",
            "README.md"
        )

    def test_readme_exists(self):
        """Verify the README file exists at the expected location."""
        self.assertTrue(
            os.path.isfile(self.readme_path),
            f"README.md not found at: {self.readme_path}"
        )

    def test_correct_cd_path_applications_with_s(self):
        """
        Regression test for issue #549:
        README.md should use 'cd applications/multisource_rag_app'
        not 'cd application/multisource_rag_app' (missing 's').
        """
        with open(self.readme_path, "r", encoding="utf-8") as f:
            content = f.read()

        # The correct path should be present
        self.assertIn(
            "cd applications/multisource_rag_app",
            content,
            "README.md should contain 'cd applications/multisource_rag_app' "
            "(with 's' in 'applications')"
        )

    def test_buggy_cd_path_application_without_s_not_present(self):
        """
        Regression test for issue #549:
        README.md must NOT contain the typo 'cd application/multisource_rag_app'
        (missing the trailing 's' in 'applications').
        """
        with open(self.readme_path, "r", encoding="utf-8") as f:
            content = f.read()

        # The buggy path must NOT be present
        # We check specifically for 'cd application/' without the trailing 's'
        # to avoid false positives from matching 'cd applications/'
        lines = content.splitlines()
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("cd application/multisource_rag_app"):
                self.fail(
                    f"Found buggy path in README.md: '{stripped}'\n"
                    "The path 'application/multisource_rag_app' is missing "
                    "the 's' in 'applications'. "
                    "It should be 'applications/multisource_rag_app'."
                )


if __name__ == "__main__":
    unittest.main()
