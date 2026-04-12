# Suggested file path: tests/test_version.py

"""
Regression test for GitHub Issue #44: Version Number System
Tests that the version number follows semantic versioning (major.minor.maintenance)
instead of date-based versioning.
"""

import re
import unittest


class TestVersionNumber(unittest.TestCase):
    """Test that the version number uses semantic versioning instead of date-based versioning."""

    def test_version_is_semantic_not_date_based(self):
        """
        Regression test for Issue #44: Version should use semantic versioning (major.minor.maintenance)
        not date-based versioning like '2018.01.04'.
        
        FAILS on buggy code: __version__ = "2018.01.04"
        PASSES on fixed code: __version__ = "0.1.0"
        """
        import sherlock
        version = sherlock.__version__
        
        # Semantic version pattern: major.minor.patch where numbers are small
        # Date-based versions have a year as the first component (e.g., 2018)
        semantic_version_pattern = re.compile(r'^\d+\.\d+\.\d+$')
        
        # First, ensure it matches the basic x.y.z format
        self.assertRegex(
            version,
            semantic_version_pattern,
            f"Version '{version}' does not match semantic versioning format (major.minor.maintenance)"
        )
        
        # Ensure it's NOT a date-based version (year >= 2000 as first component)
        major = int(version.split('.')[0])
        self.assertLess(
            major,
            100,
            f"Version '{version}' appears to use date-based versioning (year {major} as major version). "
            f"Version should follow semantic versioning like '0.1.0', not date-based like '2018.01.04'."
        )

    def test_version_equals_expected_semantic_version(self):
        """
        Test that version is exactly '0.1.0' as set in the fix for Issue #44.
        
        FAILS on buggy code: __version__ = "2018.01.04"
        PASSES on fixed code: __version__ = "0.1.0"
        """
        import sherlock
        self.assertEqual(
            sherlock.__version__,
            "0.1.0",
            f"Expected version '0.1.0' but got '{sherlock.__version__}'. "
            f"Version should use semantic versioning, not date-based versioning."
        )

    def test_version_not_date_based(self):
        """
        Explicitly test that the version is NOT the old date-based version string.
        
        FAILS on buggy code: __version__ = "2018.01.04"
        PASSES on fixed code: __version__ = "0.1.0"
        """
        import sherlock
        self.assertNotEqual(
            sherlock.__version__,
            "2018.01.04",
            "Version should not use date-based versioning '2018.01.04'. "
            "Use semantic versioning instead (e.g., '0.1.0')."
        )


if __name__ == '__main__':
    unittest.main()
