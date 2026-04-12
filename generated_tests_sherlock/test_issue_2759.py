# Suggested file path: tests/test_executable_alias.py

"""
Regression test for GitHub Issue #2759:
Verify that 'sherlock-project' executable alias is defined in pyproject.toml
for uvx users.
"""

import tomllib
import pathlib
import pytest


def get_pyproject_data():
    """Load and return the pyproject.toml data."""
    pyproject_path = pathlib.Path(__file__).parent.parent / "pyproject.toml"
    if not pyproject_path.exists():
        pytest.skip(f"pyproject.toml not found at {pyproject_path}")
    with open(pyproject_path, "rb") as f:
        return tomllib.load(f)


def test_sherlock_project_executable_alias_exists():
    """
    Regression test for issue #2759:
    Verify that 'sherlock-project' is defined as an executable alias
    in [tool.poetry.scripts] section of pyproject.toml.
    
    This test FAILS on buggy code (missing alias) and PASSES on fixed code.
    """
    data = get_pyproject_data()
    
    scripts = data.get("tool", {}).get("poetry", {}).get("scripts", {})
    
    assert "sherlock-project" in scripts, (
        "Missing 'sherlock-project' executable alias in [tool.poetry.scripts]. "
        "This alias is required for uvx users (issue #2759)."
    )


def test_sherlock_project_alias_points_to_main():
    """
    Verify that the 'sherlock-project' alias points to the correct entry point
    'sherlock_project.sherlock:main'.
    """
    data = get_pyproject_data()
    
    scripts = data.get("tool", {}).get("poetry", {}).get("scripts", {})
    
    assert "sherlock-project" in scripts, (
        "Missing 'sherlock-project' executable alias in [tool.poetry.scripts]."
    )
    
    expected_entry_point = "sherlock_project.sherlock:main"
    actual_entry_point = scripts["sherlock-project"]
    
    assert actual_entry_point == expected_entry_point, (
        f"'sherlock-project' alias points to '{actual_entry_point}' "
        f"but expected '{expected_entry_point}'."
    )


def test_sherlock_original_alias_still_exists():
    """
    Verify that the original 'sherlock' executable alias is still present
    (not removed by the fix).
    """
    data = get_pyproject_data()
    
    scripts = data.get("tool", {}).get("poetry", {}).get("scripts", {})
    
    assert "sherlock" in scripts, (
        "Original 'sherlock' executable alias was unexpectedly removed from "
        "[tool.poetry.scripts]."
    )
    
    expected_entry_point = "sherlock_project.sherlock:main"
    assert scripts["sherlock"] == expected_entry_point, (
        f"'sherlock' alias points to '{scripts['sherlock']}' "
        f"but expected '{expected_entry_point}'."
    )


def test_both_aliases_point_to_same_entry_point():
    """
    Verify that both 'sherlock' and 'sherlock-project' aliases point to
    the same entry point, ensuring consistent behavior.
    """
    data = get_pyproject_data()
    
    scripts = data.get("tool", {}).get("poetry", {}).get("scripts", {})
    
    assert "sherlock" in scripts, "Missing 'sherlock' alias."
    assert "sherlock-project" in scripts, "Missing 'sherlock-project' alias."
    
    assert scripts["sherlock"] == scripts["sherlock-project"], (
        f"'sherlock' ({scripts['sherlock']}) and 'sherlock-project' "
        f"({scripts['sherlock-project']}) do not point to the same entry point."
    )
