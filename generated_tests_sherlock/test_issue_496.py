# Suggested file path: tests/test_requirements.py

"""
Regression test for GitHub Issue #496:
Verifies that requirements.txt uses the PyPI version of stem
instead of a git-based editable install, which caused installation issues.
"""

import os
import pytest


def get_requirements_path():
    """Find the requirements.txt file relative to this test file."""
    # Try to find requirements.txt in common locations
    test_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(test_dir, '..', 'requirements.txt'),
        os.path.join(test_dir, 'requirements.txt'),
        os.path.join(os.getcwd(), 'requirements.txt'),
    ]
    for path in candidates:
        if os.path.exists(path):
            return os.path.abspath(path)
    return None


def read_requirements():
    """Read the requirements.txt file and return its contents."""
    req_path = get_requirements_path()
    if req_path is None:
        pytest.skip("requirements.txt not found")
    with open(req_path, 'r') as f:
        return f.read()


def get_requirement_lines():
    """Return non-empty, non-comment lines from requirements.txt."""
    content = read_requirements()
    lines = []
    for line in content.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith('#'):
            lines.append(stripped)
    return lines


class TestRequirementsStemPackage:
    """Tests to verify stem package is specified correctly in requirements.txt"""

    def test_stem_not_installed_from_git(self):
        """
        Regression test for issue #496:
        stem should NOT be installed from a git repository using -e flag.
        The git-based install caused installation failures for many users.
        """
        lines = get_requirement_lines()
        git_stem_lines = [
            line for line in lines
            if '-e git+' in line and 'stem' in line
        ]
        assert len(git_stem_lines) == 0, (
            f"Found git-based editable install for stem in requirements.txt: "
            f"{git_stem_lines}. "
            f"This causes installation issues (issue #496). "
            f"Use 'stem>=1.8.0' from PyPI instead."
        )

    def test_stem_not_editable_install(self):
        """
        Regression test for issue #496:
        requirements.txt should not contain any editable (-e) installs for stem.
        """
        lines = get_requirement_lines()
        editable_stem_lines = [
            line for line in lines
            if line.startswith('-e') and 'stem' in line
        ]
        assert len(editable_stem_lines) == 0, (
            f"Found editable install (-e) for stem in requirements.txt: "
            f"{editable_stem_lines}. "
            f"This causes installation issues (issue #496). "
            f"Use 'stem>=1.8.0' from PyPI instead."
        )

    def test_stem_installed_from_pypi(self):
        """
        Regression test for issue #496:
        stem should be installed from PyPI with a version specifier >= 1.8.0.
        """
        lines = get_requirement_lines()
        pypi_stem_lines = [
            line for line in lines
            if line.lower().startswith('stem') and '>=' in line
        ]
        assert len(pypi_stem_lines) >= 1, (
            f"Expected to find 'stem>=1.8.0' (or similar) in requirements.txt, "
            f"but it was not found. "
            f"Current non-comment lines: {lines}. "
            f"The stem package should be installed from PyPI to fix issue #496."
        )

    def test_stem_version_is_1_8_0_or_greater(self):
        """
        Regression test for issue #496:
        stem version requirement should be >= 1.8.0 as specified in the fix.
        """
        lines = get_requirement_lines()
        stem_lines = [
            line for line in lines
            if line.lower().startswith('stem') and not line.startswith('-e')
        ]
        assert len(stem_lines) >= 1, (
            f"No PyPI stem requirement found in requirements.txt. "
            f"Expected 'stem>=1.8.0'. Current lines: {lines}"
        )

        # Check the version specifier
        for line in stem_lines:
            assert '>=' in line, (
                f"stem requirement '{line}' does not have a >= version specifier. "
                f"Expected 'stem>=1.8.0'."
            )
            # Extract version number after '>='
            version_part = line.split('>=')[1].strip()
            # Parse major.minor.patch
            version_nums = version_part.split('.')
            major = int(version_nums[0]) if len(version_nums) > 0 else 0
            minor = int(version_nums[1]) if len(version_nums) > 1 else 0

            assert (major, minor) >= (1, 8), (
                f"stem version requirement '{line}' specifies version < 1.8.0. "
                f"The fix requires stem>=1.8.0 to resolve issue #496."
            )

    def test_requirements_contains_stem(self):
        """
        Verify that stem is still present in requirements.txt after the fix.
        """
        content = read_requirements()
        assert 'stem' in content.lower(), (
            "The 'stem' package is missing entirely from requirements.txt. "
            "It should be present as 'stem>=1.8.0'."
        )

    def test_no_torproject_git_url_in_requirements(self):
        """
        Regression test for issue #496:
        requirements.txt should not reference git.torproject.org for stem installation.
        """
        content = read_requirements()
        lines = content.splitlines()
        torproject_lines = [
            line for line in lines
            if 'git.torproject.org' in line and not line.strip().startswith('#')
        ]
        assert len(torproject_lines) == 0, (
            f"Found reference to git.torproject.org in requirements.txt: "
            f"{torproject_lines}. "
            f"This causes installation issues (issue #496). "
            f"Use 'stem>=1.8.0' from PyPI instead."
        )
