# Suggested file path: tests/test_requirements_no_conflict.py

"""
Regression test for GitHub Issue #295:
Potential dependency conflicts between sherlock and chardet, idna and urllib3.

This test verifies that:
1. chardet, idna, and urllib3 are NOT listed as direct dependencies in requirements.txt
   (they should be pulled in transitively via requests with proper version constraints)
2. All packages in requirements.txt have version constraints (>= at minimum)
3. requests is pinned to a version that brings in compatible chardet, idna, urllib3
"""

import os
import re
import pytest


def get_requirements_path():
    """Find requirements.txt relative to this test file or project root."""
    # Try relative to this test file
    test_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Check parent directory (project root)
    parent_dir = os.path.dirname(test_dir)
    req_path = os.path.join(parent_dir, 'requirements.txt')
    if os.path.exists(req_path):
        return req_path
    
    # Check same directory
    req_path = os.path.join(test_dir, 'requirements.txt')
    if os.path.exists(req_path):
        return req_path
    
    # Check current working directory
    req_path = os.path.join(os.getcwd(), 'requirements.txt')
    if os.path.exists(req_path):
        return req_path
    
    raise FileNotFoundError("Could not find requirements.txt")


def parse_requirements(req_path):
    """Parse requirements.txt and return list of (package_name, version_spec) tuples."""
    requirements = []
    with open(req_path, 'r') as f:
        for line in f:
            line = line.strip()
            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue
            # Parse package name and version spec
            match = re.match(r'^([A-Za-z0-9_\-\.]+)(.*)?$', line)
            if match:
                pkg_name = match.group(1).lower()
                version_spec = match.group(2).strip() if match.group(2) else ''
                requirements.append((pkg_name, version_spec, line))
    return requirements


class TestRequirementsNoDependencyConflict:
    
    def setup_method(self):
        """Load requirements.txt before each test."""
        self.req_path = get_requirements_path()
        self.requirements = parse_requirements(self.req_path)
        self.package_names = [pkg for pkg, _, _ in self.requirements]
    
    def test_chardet_not_directly_specified(self):
        """
        chardet should NOT be a direct dependency in requirements.txt.
        It should be pulled in transitively via requests.
        Having chardet listed directly causes version conflicts with requests' constraints.
        """
        assert 'chardet' not in self.package_names, (
            "chardet should not be listed as a direct dependency in requirements.txt. "
            "It causes version conflicts since requests requires chardet>=3.0.2,<3.1.0. "
            "Let requests pull in the correct version of chardet transitively."
        )
    
    def test_idna_not_directly_specified(self):
        """
        idna should NOT be a direct dependency in requirements.txt.
        It should be pulled in transitively via requests.
        Having idna listed directly causes version conflicts with requests' constraints.
        """
        assert 'idna' not in self.package_names, (
            "idna should not be listed as a direct dependency in requirements.txt. "
            "It causes version conflicts since requests requires idna>=2.5,<2.9. "
            "Let requests pull in the correct version of idna transitively."
        )
    
    def test_urllib3_not_directly_specified(self):
        """
        urllib3 should NOT be a direct dependency in requirements.txt.
        It should be pulled in transitively via requests.
        Having urllib3 listed directly causes version conflicts with requests' constraints.
        """
        assert 'urllib3' not in self.package_names, (
            "urllib3 should not be listed as a direct dependency in requirements.txt. "
            "It causes version conflicts since requests requires urllib3>=1.21.1,<1.26. "
            "Let requests pull in the correct version of urllib3 transitively."
        )
    
    def test_all_packages_have_version_constraints(self):
        """
        All packages in requirements.txt should have version constraints.
        This prevents unexpected version conflicts in the future.
        """
        packages_without_constraints = []
        for pkg_name, version_spec, raw_line in self.requirements:
            if not version_spec or not re.search(r'[><=!]', version_spec):
                packages_without_constraints.append(pkg_name)
        
        assert len(packages_without_constraints) == 0, (
            f"The following packages have no version constraints in requirements.txt: "
            f"{packages_without_constraints}. "
            f"All packages should have version constraints (e.g., >=X.Y.Z) to prevent "
            f"dependency conflicts."
        )
    
    def test_requests_has_version_constraint(self):
        """
        requests should be in requirements.txt with a version constraint.
        This ensures compatible versions of chardet, idna, urllib3 are used.
        """
        requests_entries = [(pkg, spec, raw) for pkg, spec, raw in self.requirements 
                           if pkg == 'requests']
        
        assert len(requests_entries) > 0, (
            "requests should be listed as a direct dependency in requirements.txt"
        )
        
        pkg_name, version_spec, raw_line = requests_entries[0]
        assert version_spec and re.search(r'[><=!]', version_spec), (
            f"requests should have a version constraint in requirements.txt, "
            f"but found: '{raw_line}'. "
            f"Example: requests>=2.22.0"
        )
    
    def test_torrequest_present(self):
        """
        torrequest should be present in requirements.txt (was missing from buggy version's
        listing but present in the actual file, and explicitly added with version in fix).
        """
        assert 'torrequest' in self.package_names, (
            "torrequest should be listed in requirements.txt"
        )
    
    def test_no_conflicting_direct_transitive_deps(self):
        """
        Packages that are transitive dependencies of requests should not be 
        directly specified without proper constraints, as this can lead to 
        version conflicts.
        
        The problematic packages from issue #295 are: chardet, idna, urllib3
        """
        conflicting_packages = {'chardet', 'idna', 'urllib3'}
        found_conflicts = conflicting_packages.intersection(set(self.package_names))
        
        assert len(found_conflicts) == 0, (
            f"Found packages {found_conflicts} directly listed in requirements.txt. "
            f"These packages are transitive dependencies of 'requests' and listing them "
            f"directly without careful version pinning causes dependency conflicts. "
            f"Remove them and let 'requests' manage the correct versions. "
            f"This is the root cause of issue #295."
        )
    
    def test_beautifulsoup4_has_version_constraint(self):
        """beautifulsoup4 should have a version constraint."""
        bs4_entries = [(pkg, spec, raw) for pkg, spec, raw in self.requirements 
                      if pkg == 'beautifulsoup4']
        
        assert len(bs4_entries) > 0, "beautifulsoup4 should be in requirements.txt"
        
        _, version_spec, raw_line = bs4_entries[0]
        assert version_spec and re.search(r'[><=!]', version_spec), (
            f"beautifulsoup4 should have a version constraint, found: '{raw_line}'"
        )
    
    def test_colorama_has_version_constraint(self):
        """colorama should have a version constraint."""
        colorama_entries = [(pkg, spec, raw) for pkg, spec, raw in self.requirements 
                           if pkg == 'colorama']
        
        assert len(colorama_entries) > 0, "colorama should be in requirements.txt"
        
        _, version_spec, raw_line = colorama_entries[0]
        assert version_spec and re.search(r'[><=!]', version_spec), (
            f"colorama should have a version constraint, found: '{raw_line}'"
        )
    
    def test_stem_has_version_constraint(self):
        """stem should have a version constraint."""
        stem_entries = [(pkg, spec, raw) for pkg, spec, raw in self.requirements 
                       if pkg == 'stem']
        
        assert len(stem_entries) > 0, "stem should be in requirements.txt"
        
        _, version_spec, raw_line = stem_entries[0]
        assert version_spec and re.search(r'[><=!]', version_spec), (
            f"stem should have a version constraint, found: '{raw_line}'"
        )


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
