# Suggested file path: tests/test_requirements_txt_exists.py

import os
import pytest


def get_project_root():
    """Get the project root directory."""
    # Navigate up from this test file to find the project root
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # Try parent directory (common test structure)
    parent_dir = os.path.dirname(current_dir)
    return parent_dir


def test_requirements_txt_exists():
    """
    Regression test for GitHub Issue #2336:
    requirements.txt file must exist in the project root.
    
    This test FAILS on buggy code (requirements.txt missing)
    and PASSES on fixed code (requirements.txt present).
    """
    project_root = get_project_root()
    requirements_path = os.path.join(project_root, "requirements.txt")
    
    assert os.path.exists(requirements_path), (
        f"requirements.txt not found at {requirements_path}. "
        "The file requirements.txt must exist in the project root directory. "
        "See GitHub Issue #2336."
    )


def test_requirements_txt_is_file():
    """
    Ensure requirements.txt is a regular file (not a directory or symlink issue).
    """
    project_root = get_project_root()
    requirements_path = os.path.join(project_root, "requirements.txt")
    
    assert os.path.isfile(requirements_path), (
        f"requirements.txt at {requirements_path} is not a regular file. "
        "It must be a valid file that pip can read."
    )


def test_requirements_txt_contains_colorama():
    """
    Ensure requirements.txt contains at least the 'colorama' dependency
    as added in PR #2337.
    """
    project_root = get_project_root()
    requirements_path = os.path.join(project_root, "requirements.txt")
    
    assert os.path.exists(requirements_path), (
        f"requirements.txt not found at {requirements_path}."
    )
    
    with open(requirements_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    assert "colorama" in content, (
        "requirements.txt must contain 'colorama' as a dependency. "
        "See PR #2337 which added colorama to requirements.txt."
    )


def test_requirements_txt_is_not_empty():
    """
    Ensure requirements.txt is not empty so pip install -r requirements.txt works.
    """
    project_root = get_project_root()
    requirements_path = os.path.join(project_root, "requirements.txt")
    
    assert os.path.exists(requirements_path), (
        f"requirements.txt not found at {requirements_path}."
    )
    
    file_size = os.path.getsize(requirements_path)
    assert file_size > 0, (
        "requirements.txt exists but is empty. "
        "It must contain at least one dependency (e.g., colorama)."
    )


def test_requirements_txt_readable_by_pip():
    """
    Ensure requirements.txt can be opened and read without errors,
    simulating what pip does when processing the file.
    """
    project_root = get_project_root()
    requirements_path = os.path.join(project_root, "requirements.txt")
    
    assert os.path.exists(requirements_path), (
        f"requirements.txt not found at {requirements_path}. "
        "ERROR: Could not open requirements file: "
        "[Errno 2] No such file or directory: 'requirements.txt' - "
        "See GitHub Issue #2336."
    )
    
    try:
        with open(requirements_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        # Filter out empty lines and comments
        deps = [line.strip() for line in lines 
                if line.strip() and not line.strip().startswith("#")]
        assert len(deps) > 0, "requirements.txt has no valid dependency entries."
    except IOError as e:
        pytest.fail(f"Could not open requirements.txt: {e}")
