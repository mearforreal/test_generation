# Suggested file path: tests/test_xlsx_export.py

"""
Regression test for GitHub Issue #1366 / PR #1367
Tests that the --xlsx export functionality exists and works correctly.
Fails on buggy code (missing xlsx support) and passes on fixed code.
"""

import sys
import os
import unittest
import argparse

# Add the sherlock directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'sherlock'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class TestXlsxExportFeature(unittest.TestCase):
    """Test suite for xlsx export functionality (Issue #1366)."""

    def test_pandas_import_in_sherlock(self):
        """
        Test that pandas is imported in sherlock.py.
        Fails on buggy code where pandas is not imported.
        """
        import importlib.util
        sherlock_path = os.path.join(
            os.path.dirname(__file__), '..', 'sherlock', 'sherlock.py'
        )
        if not os.path.exists(sherlock_path):
            sherlock_path = os.path.join(
                os.path.dirname(__file__), '..', 'sherlock.py'
            )
        
        self.assertTrue(
            os.path.exists(sherlock_path),
            f"sherlock.py not found"
        )
        
        with open(sherlock_path, 'r') as f:
            content = f.read()
        
        self.assertIn(
            'import pandas',
            content,
            "pandas is not imported in sherlock.py - xlsx export feature is missing"
        )

    def test_xlsx_argument_parser_exists(self):
        """
        Test that --xlsx argument is registered in the argument parser.
        Fails on buggy code where --xlsx argument doesn't exist.
        """
        sherlock_path = os.path.join(
            os.path.dirname(__file__), '..', 'sherlock', 'sherlock.py'
        )
        if not os.path.exists(sherlock_path):
            sherlock_path = os.path.join(
                os.path.dirname(__file__), '..', 'sherlock.py'
            )
        
        with open(sherlock_path, 'r') as f:
            content = f.read()
        
        self.assertIn(
            '--xlsx',
            content,
            "--xlsx argument is not defined in sherlock.py - xlsx export feature is missing"
        )

    def test_xlsx_dest_in_parser(self):
        """
        Test that --xlsx argument has dest='xlsx' in the parser.
        Fails on buggy code where xlsx argument is not properly configured.
        """
        sherlock_path = os.path.join(
            os.path.dirname(__file__), '..', 'sherlock', 'sherlock.py'
        )
        if not os.path.exists(sherlock_path):
            sherlock_path = os.path.join(
                os.path.dirname(__file__), '..', 'sherlock.py'
            )
        
        with open(sherlock_path, 'r') as f:
            content = f.read()
        
        self.assertIn(
            'dest="xlsx"',
            content,
            "xlsx dest not configured in argument parser"
        )

    def test_pandas_in_requirements(self):
        """
        Test that pandas is listed in requirements.txt.
        Fails on buggy code where pandas is not a dependency.
        """
        req_path = os.path.join(
            os.path.dirname(__file__), '..', 'requirements.txt'
        )
        
        self.assertTrue(
            os.path.exists(req_path),
            "requirements.txt not found"
        )
        
        with open(req_path, 'r') as f:
            content = f.read()
        
        self.assertIn(
            'pandas',
            content,
            "pandas is not listed in requirements.txt - xlsx export dependency is missing"
        )

    def test_openpyxl_in_requirements(self):
        """
        Test that openpyxl is listed in requirements.txt.
        Fails on buggy code where openpyxl is not a dependency.
        """
        req_path = os.path.join(
            os.path.dirname(__file__), '..', 'requirements.txt'
        )
        
        self.assertTrue(
            os.path.exists(req_path),
            "requirements.txt not found"
        )
        
        with open(req_path, 'r') as f:
            content = f.read()
        
        self.assertIn(
            'openpyxl',
            content,
            "openpyxl is not listed in requirements.txt - xlsx export dependency is missing"
        )

    def test_xlsx_export_logic_in_sherlock(self):
        """
        Test that the xlsx export logic (DataFrame creation) exists in sherlock.py.
        Fails on buggy code where the xlsx export logic is missing.
        """
        sherlock_path = os.path.join(
            os.path.dirname(__file__), '..', 'sherlock', 'sherlock.py'
        )
        if not os.path.exists(sherlock_path):
            sherlock_path = os.path.join(
                os.path.dirname(__file__), '..', 'sherlock.py'
            )
        
        with open(sherlock_path, 'r') as f:
            content = f.read()
        
        self.assertIn(
            'to_excel',
            content,
            "xlsx export (to_excel) logic is not implemented in sherlock.py"
        )

    def test_xlsx_gitignore_entry(self):
        """
        Test that *.xlsx is in .gitignore.
        Fails on buggy code where xlsx files are not gitignored.
        """
        gitignore_path = os.path.join(
            os.path.dirname(__file__), '..', '.gitignore'
        )
        
        if not os.path.exists(gitignore_path):
            self.skipTest(".gitignore not found, skipping test")
        
        with open(gitignore_path, 'r') as f:
            content = f.read()
        
        self.assertIn(
            '*.xlsx',
            content,
            "*.xlsx is not in .gitignore - xlsx files may accidentally be committed"
        )

    def test_xlsx_export_creates_file(self):
        """
        Test that xlsx export functionality works end-to-end using pandas directly.
        This validates the core functionality introduced in the fix.
        Fails if pandas/openpyxl are not available (buggy requirements.txt).
        """
        try:
            import pandas as pd
        except ImportError:
            self.fail(
                "pandas cannot be imported - xlsx export feature requires pandas "
                "but it is not installed (missing from requirements.txt)"
            )
        
        try:
            import openpyxl
        except ImportError:
            self.fail(
                "openpyxl cannot be imported - xlsx export feature requires openpyxl "
                "but it is not installed (missing from requirements.txt)"
            )
        
        # Simulate the xlsx export logic from the fixed sherlock.py
        import tempfile
        
        usernames = ['testuser']
        names = ['TestSite']
        url_main = ['https://testsite.com']
        url_user = ['https://testsite.com/testuser']
        exists = ['QueryStatus.CLAIMED']
        http_status = [200]
        response_time_s = [0.5]
        
        df = pd.DataFrame({
            "username": usernames,
            "name": names,
            "url_main": url_main,
            "url_user": url_user,
            "exists": exists,
            "http_status": http_status,
            "response_time_s": response_time_s
        })
        
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            df.to_excel(tmp_path, sheet_name='sheet1', index=False)
            
            self.assertTrue(
                os.path.exists(tmp_path),
                "xlsx file was not created"
            )
            
            # Read back and verify
            df_read = pd.read_excel(tmp_path, sheet_name='sheet1')
            self.assertEqual(len(df_read), 1)
            self.assertEqual(df_read['username'][0], 'testuser')
            self.assertEqual(df_read['name'][0], 'TestSite')
            
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    def test_args_xlsx_attribute_in_main(self):
        """
        Test that args.xlsx is referenced in sherlock.py main function.
        Fails on buggy code where xlsx argument handling is not implemented.
        """
        sherlock_path = os.path.join(
            os.path.dirname(__file__), '..', 'sherlock', 'sherlock.py'
        )
        if not os.path.exists(sherlock_path):
            sherlock_path = os.path.join(
                os.path.dirname(__file__), '..', 'sherlock.py'
            )
        
        with open(sherlock_path, 'r') as f:
            content = f.read()
        
        self.assertIn(
            'args.xlsx',
            content,
            "args.xlsx is not referenced in sherlock.py - xlsx export logic is missing"
        )


if __name__ == '__main__':
    unittest.main()
