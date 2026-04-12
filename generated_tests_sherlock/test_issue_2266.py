# tests/test_python_version_requirement.py

"""
Regression test for GitHub Issue #2266: Deprecate support for Python 3.8

This test verifies that:
1. The minimum Python version requirement is 3.9 (not 3.8)
2. The version check message mentions Python 3.9+
3. The pyproject.toml specifies python = "^3.9"
4. The tox.ini does not include py38 in gh-actions mapping
"""

import sys
import os
import re
import pytest


def get_project_root():
    """Find the project root directory."""
    # Start from the test file's directory and walk up
    current = os.path.dirname(os.path.abspath(__file__))
    # If we're in tests/, go up one level
    if os.path.basename(current) == 'tests':
        return os.path.dirname(current)
    return current


PROJECT_ROOT = get_project_root()


class TestPythonVersionRequirement:
    """Tests to verify Python 3.8 support has been deprecated in favor of 3.9+"""

    def test_main_module_requires_python_39_not_38(self):
        """
        Verifies that __main__.py checks for Python 3.9+, not 3.8+.
        
        FAILS on buggy code: checks for (3, 8)
        PASSES on fixed code: checks for (3, 9)
        """
        main_py_path = os.path.join(PROJECT_ROOT, 'sherlock_project', '__main__.py')
        
        assert os.path.exists(main_py_path), f"Could not find {main_py_path}"
        
        with open(main_py_path, 'r') as f:
            content = f.read()
        
        # The fixed code should check for (3, 9), not (3, 8)
        assert '(3, 9)' in content, (
            "Expected version check for Python 3.9+ in __main__.py, "
            "but found check for an older version. "
            "Python 3.8 support should be deprecated."
        )
        
        # Ensure it's NOT checking for (3, 8) as the minimum
        assert 'sys.version_info < (3, 8)' not in content, (
            "Found Python 3.8 version check in __main__.py. "
            "Should be updated to require Python 3.9+."
        )

    def test_main_module_error_message_mentions_python_39(self):
        """
        Verifies that the error message in __main__.py mentions Python 3.9+.
        
        FAILS on buggy code: message says "Python 3.8+"
        PASSES on fixed code: message says "Python 3.9+"
        """
        main_py_path = os.path.join(PROJECT_ROOT, 'sherlock_project', '__main__.py')
        
        assert os.path.exists(main_py_path), f"Could not find {main_py_path}"
        
        with open(main_py_path, 'r') as f:
            content = f.read()
        
        # The error message should reference Python 3.9+
        assert 'Python 3.9+' in content, (
            "Expected error message to say 'Python 3.9+' in __main__.py, "
            "but it appears to reference an older version. "
            "Python 3.8 support should be deprecated."
        )
        
        # Must NOT mention Python 3.8+ in the error message
        assert 'Python 3.8+' not in content, (
            "Found 'Python 3.8+' in __main__.py error message. "
            "Should be updated to 'Python 3.9+' since 3.8 is deprecated."
        )

    def test_pyproject_toml_requires_python_39(self):
        """
        Verifies that pyproject.toml specifies python = "^3.9".
        
        FAILS on buggy code: python = "^3.8"
        PASSES on fixed code: python = "^3.9"
        """
        pyproject_path = os.path.join(PROJECT_ROOT, 'pyproject.toml')
        
        assert os.path.exists(pyproject_path), f"Could not find {pyproject_path}"
        
        with open(pyproject_path, 'r') as f:
            content = f.read()
        
        # The fixed version should require python ^3.9
        assert 'python = "^3.9"' in content, (
            "Expected pyproject.toml to specify python = \"^3.9\", "
            "but it appears to allow an older version. "
            "Python 3.8 support should be deprecated."
        )
        
        # Must NOT specify python ^3.8
        assert 'python = "^3.8"' not in content, (
            "Found python = \"^3.8\" in pyproject.toml. "
            "Should be updated to \"^3.9\" since Python 3.8 is deprecated."
        )

    def test_pyproject_toml_pandas_version_bumped(self):
        """
        Verifies that pyproject.toml specifies pandas ^2.2.1 (not the old broad range).
        
        FAILS on buggy code: pandas = ">=1.0.0,<3.0.0"
        PASSES on fixed code: pandas = "^2.2.1"
        """
        pyproject_path = os.path.join(PROJECT_ROOT, 'pyproject.toml')
        
        assert os.path.exists(pyproject_path), f"Could not find {pyproject_path}"
        
        with open(pyproject_path, 'r') as f:
            content = f.read()
        
        # The fixed version should use pandas ^2.2.1
        assert 'pandas = "^2.2.1"' in content, (
            "Expected pyproject.toml to specify pandas = \"^2.2.1\", "
            "but found a different version constraint. "
            "Pandas version should be bumped to ^2.2.1 after dropping Python 3.8."
        )
        
        # Must NOT use the old broad range that was needed for Python 3.8 compat
        assert 'pandas = ">=1.0.0,<3.0.0"' not in content, (
            "Found old pandas version constraint '>=1.0.0,<3.0.0' in pyproject.toml. "
            "Should be updated to '^2.2.1' since Python 3.8 is deprecated."
        )

    def test_tox_ini_does_not_map_python_38(self):
        """
        Verifies that tox.ini [gh-actions] section does not map Python 3.8 to py38.
        
        FAILS on buggy code: contains "3.8: py38"
        PASSES on fixed code: "3.8: py38" is removed
        """
        tox_ini_path = os.path.join(PROJECT_ROOT, 'tox.ini')
        
        assert os.path.exists(tox_ini_path), f"Could not find {tox_ini_path}"
        
        with open(tox_ini_path, 'r') as f:
            content = f.read()
        
        # The gh-actions section should NOT map Python 3.8
        # Look for the pattern in the [gh-actions] section
        gh_actions_section = re.search(r'\[gh-actions\](.*?)(?:\[|$)', content, re.DOTALL)
        
        if gh_actions_section:
            gh_actions_content = gh_actions_section.group(1)
            assert '3.8: py38' not in gh_actions_content, (
                "Found '3.8: py38' in [gh-actions] section of tox.ini. "
                "Python 3.8 support should be removed from tox gh-actions mapping."
            )
        else:
            # If we can't find the section, check the whole file
            assert '3.8: py38' not in content, (
                "Found '3.8: py38' in tox.ini. "
                "Python 3.8 support should be removed from tox gh-actions mapping."
            )

    def test_sherlock_interactives_uses_modern_type_hint(self):
        """
        Verifies that tests/sherlock_interactives.py uses list[str] instead of list.
        
        FAILS on buggy code: uses -> list: (with comment about Python 3.8 compat)
        PASSES on fixed code: uses -> list[str]:
        """
        interactives_path = os.path.join(PROJECT_ROOT, 'tests', 'sherlock_interactives.py')
        
        assert os.path.exists(interactives_path), f"Could not find {interactives_path}"
        
        with open(interactives_path, 'r') as f:
            content = f.read()
        
        # The fixed version should use list[str] return type hint
        assert 'def walk_sherlock_for_files_with(pattern: str) -> list[str]:' in content, (
            "Expected walk_sherlock_for_files_with to have return type 'list[str]' "
            "in tests/sherlock_interactives.py. "
            "Should use modern type hints since Python 3.8 support is deprecated."
        )
        
        # Must NOT have the old comment about Python 3.8 compatibility
        assert '# -> list[str] is prefered, but will require deprecation of support for Python 3.8' not in content, (
            "Found Python 3.8 compatibility comment in tests/sherlock_interactives.py. "
            "This comment should be removed since Python 3.8 is now deprecated."
        )

    def test_regression_workflow_does_not_include_python_38(self):
        """
        Verifies that .github/workflows/regression.yml does not test Python 3.8.
        
        FAILS on buggy code: includes '3.8' in python-version matrix
        PASSES on fixed code: '3.8' is removed from python-version matrix
        """
        workflow_path = os.path.join(PROJECT_ROOT, '.github', 'workflows', 'regression.yml')
        
        assert os.path.exists(workflow_path), f"Could not find {workflow_path}"
        
        with open(workflow_path, 'r') as f:
            content = f.read()
        
        # Find the python-version section in the matrix
        # Look for the pattern where '3.8' appears as a matrix version
        python_matrix_match = re.search(
            r'python-version:\s*\[(.*?)\]',
            content,
            re.DOTALL
        )
        
        if python_matrix_match:
            matrix_content = python_matrix_match.group(1)
            assert "'3.8'" not in matrix_content and '"3.8"' not in matrix_content, (
                "Found Python '3.8' in the python-version matrix of regression.yml. "
                "Python 3.8 should be removed from the CI matrix since it's deprecated."
            )
        else:
            # Fallback: check for the specific line pattern
            assert "          '3.8'," not in content and '          "3.8",' not in content, (
                "Found Python '3.8' in regression.yml. "
                "Python 3.8 should be removed from the CI matrix since it's deprecated."
            )


class TestCurrentPythonVersionCompatibility:
    """Tests to verify the current Python version meets requirements."""

    def test_current_python_meets_minimum_requirement(self):
        """
        Verifies the current Python version is at least 3.9.
        
        This test documents the new minimum version requirement.
        """
        assert sys.version_info >= (3, 9), (
            f"Python 3.9+ is required, but running on Python {sys.version_info.major}.{sys.version_info.minor}. "
            "Please upgrade to Python 3.9 or higher."
        )
