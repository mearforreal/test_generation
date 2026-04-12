# Suggested file path: tests/test_openpyxl_version_requirement.py

"""
Regression test for GitHub Issue #2114 / PR #2115
Tests that the openpyxl version requirement in requirements.txt
allows version 3.1.2 (fixed) rather than being capped at 3.0.10 (buggy).
"""

import re
import os
import pytest


def get_requirements_txt_path():
    """Find the requirements.txt file relative to this test file."""
    # Try to find requirements.txt by walking up from the test file
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Check current directory and parent directories
    for _ in range(5):
        candidate = os.path.join(current_dir, 'requirements.txt')
        if os.path.exists(candidate):
            return candidate
        current_dir = os.path.dirname(current_dir)
    
    # Fallback: try relative to cwd
    if os.path.exists('requirements.txt'):
        return 'requirements.txt'
    
    raise FileNotFoundError("Could not find requirements.txt")


def get_openpyxl_requirement():
    """Parse requirements.txt and return the openpyxl version constraint."""
    req_path = get_requirements_txt_path()
    with open(req_path, 'r') as f:
        content = f.read()
    
    for line in content.splitlines():
        line = line.strip()
        if line.startswith('openpyxl'):
            return line
    
    return None


class TestOpenpyxlVersionRequirement:
    
    def test_openpyxl_requirement_exists(self):
        """Test that openpyxl is listed as a requirement."""
        req = get_openpyxl_requirement()
        assert req is not None, "openpyxl should be listed in requirements.txt"
    
    def test_openpyxl_upper_bound_allows_3_1_2(self):
        """
        Regression test for Issue #2114 / PR #2115:
        The openpyxl upper version bound should allow 3.1.2.
        Buggy version: openpyxl<=3.0.10 (does NOT allow 3.1.2)
        Fixed version: openpyxl<=3.1.2 (DOES allow 3.1.2)
        """
        req = get_openpyxl_requirement()
        assert req is not None, "openpyxl should be listed in requirements.txt"
        
        # Extract the upper bound version from the constraint
        # Expected format: openpyxl<=X.Y.Z
        match = re.search(r'openpyxl<=(\d+\.\d+\.\d+)', req)
        assert match is not None, (
            f"Expected openpyxl requirement to have an upper bound (<=X.Y.Z), got: {req}"
        )
        
        upper_bound = match.group(1)
        upper_bound_tuple = tuple(int(x) for x in upper_bound.split('.'))
        
        # The fixed version allows 3.1.2, so the upper bound must be >= 3.1.2
        required_version = (3, 1, 2)
        
        assert upper_bound_tuple >= required_version, (
            f"openpyxl upper bound {upper_bound} does not allow version 3.1.2. "
            f"The upper bound should be >= 3.1.2 (as fixed in PR #2115). "
            f"Buggy version had openpyxl<=3.0.10 which blocked packaging."
        )
    
    def test_openpyxl_upper_bound_is_not_old_buggy_value(self):
        """
        Test that the openpyxl upper bound is NOT the old buggy value of 3.0.10.
        Buggy version: openpyxl<=3.0.10
        Fixed version: openpyxl<=3.1.2
        """
        req = get_openpyxl_requirement()
        assert req is not None, "openpyxl should be listed in requirements.txt"
        
        # The buggy version had this exact constraint
        buggy_constraint = 'openpyxl<=3.0.10'
        
        assert req.strip() != buggy_constraint, (
            f"Found buggy openpyxl constraint '{buggy_constraint}'. "
            f"This should have been updated to 'openpyxl<=3.1.2' per PR #2115."
        )
    
    def test_openpyxl_version_constraint_format(self):
        """
        Test that the openpyxl version constraint follows the expected format
        after the fix: openpyxl<=3.1.2
        """
        req = get_openpyxl_requirement()
        assert req is not None, "openpyxl should be listed in requirements.txt"
        
        # The fixed version should be exactly openpyxl<=3.1.2
        expected = 'openpyxl<=3.1.2'
        assert req.strip() == expected, (
            f"Expected openpyxl requirement to be '{expected}', but got '{req.strip()}'. "
            f"PR #2115 bumped the version from <=3.0.10 to <=3.1.2."
        )


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
