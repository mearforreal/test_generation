# tests/test_readme_contributors_section.py

"""
Regression test for GitHub Issue #45 / PR #726.
Verifies that the README.md contains the contributors attribution line
added in the fix commit.
"""

import os
import pytest


def get_readme_path():
    """Locate README.md relative to this test file or repo root."""
    # Try repo root (two levels up from tests/)
    current_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(current_dir, "..", "README.md"),
        os.path.join(current_dir, "README.md"),
        os.path.join(current_dir, "..", "..", "README.md"),
    ]
    for path in candidates:
        normalized = os.path.normpath(path)
        if os.path.isfile(normalized):
            return normalized
    # Fallback: search from cwd
    cwd_path = os.path.join(os.getcwd(), "README.md")
    if os.path.isfile(cwd_path):
        return cwd_path
    return None


class TestReadmeContributorsSection:
    """
    Regression tests for PR #726 fix (Issue #45).

    The fix added the line:
        "Contributed to open source ??"
    to the contributors section at the end of README.md.

    These tests FAIL on the buggy (pre-fix) code and PASS on the fixed code.
    """

    def test_readme_exists(self):
        """README.md must exist in the repository root."""
        readme_path = get_readme_path()
        assert readme_path is not None, (
            "README.md not found in expected locations. "
            "Ensure the test is run from the repository root."
        )
        assert os.path.isfile(readme_path), f"README.md not found at {readme_path}"

    def test_readme_contains_contributed_to_open_source_line(self):
        """
        Regression test for Issue #45 / PR #726.

        The fix added the line `"Contributed to open source ??"` to README.md.
        This test verifies that line is present.

        FAILS on buggy (pre-fix) code: line is absent.
        PASSES on fixed (post-fix) code: line is present.
        """
        readme_path = get_readme_path()
        assert readme_path is not None, "README.md not found"

        with open(readme_path, "r", encoding="utf-8") as f:
            content = f.read()

        assert "Contributed to open source" in content, (
            "README.md is missing the 'Contributed to open source' line "
            "that was added in PR #726 (fix for Issue #45). "
            "This indicates the fix has not been applied."
        )

    def test_readme_contributors_section_has_attribution_string(self):
        """
        Regression test for Issue #45 / PR #726.

        Verifies the exact quoted string `"Contributed to open source ??"` 
        appears near the contributors section of README.md.

        FAILS on buggy (pre-fix) code: string is absent.
        PASSES on fixed (post-fix) code: string is present.
        """
        readme_path = get_readme_path()
        assert readme_path is not None, "README.md not found"

        with open(readme_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        target_string = "Contributed to open source"
        matching_lines = [
            line.strip() for line in lines if target_string in line
        ]

        assert len(matching_lines) > 0, (
            f"Expected to find a line containing '{target_string}' in README.md "
            f"(added by PR #726 to fix Issue #45), but no such line was found. "
            f"This test fails on the pre-fix (buggy) version of the code."
        )

    def test_readme_ends_with_contributors_attribution(self):
        """
        Regression test for Issue #45 / PR #726.

        The fix appended the contributors attribution line at the very end
        of README.md. Verify that the last non-empty line contains the
        expected attribution text.

        FAILS on buggy (pre-fix) code: last line does not contain the attribution.
        PASSES on fixed (post-fix) code: last line contains the attribution.
        """
        readme_path = get_readme_path()
        assert readme_path is not None, "README.md not found"

        with open(readme_path, "r", encoding="utf-8") as f:
            content = f.read()

        non_empty_lines = [line.strip() for line in content.splitlines() if line.strip()]
        assert len(non_empty_lines) > 0, "README.md appears to be empty"

        last_line = non_empty_lines[-1]

        assert "Contributed to open source" in last_line, (
            f"Expected the last non-empty line of README.md to contain "
            f"'Contributed to open source' (added by PR #726, fixing Issue #45), "
            f"but got: '{last_line}'. "
            f"This test fails on the pre-fix (buggy) version of the code."
        )
