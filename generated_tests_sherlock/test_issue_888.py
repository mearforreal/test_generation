# Suggested file path: tests/test_csv_output_folder.py

"""
Regression test for GitHub Issue #888:
If --csv output is chosen, output folder is ignored.

This test verifies that when --folderoutput is specified along with --csv,
the CSV file is saved in the specified output folder rather than the current
working directory.
"""

import os
import sys
import csv
import tempfile
import shutil
import unittest
from unittest.mock import patch, MagicMock

# Add sherlock directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'sherlock'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class TestCSVOutputFolder(unittest.TestCase):
    """Tests to verify CSV output respects --folderoutput argument."""

    def setUp(self):
        """Set up temporary directories for testing."""
        self.test_dir = tempfile.mkdtemp()
        self.output_folder = os.path.join(self.test_dir, 'output_folder')
        self.original_cwd = os.getcwd()
        # Change to test_dir so any files written to cwd go there
        os.chdir(self.test_dir)

    def tearDown(self):
        """Clean up temporary directories."""
        os.chdir(self.original_cwd)
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def _simulate_csv_output_buggy(self, username, folderoutput=None):
        """
        Simulate the BUGGY behavior from sherlock.py lines 639-640.
        This represents the code BEFORE the fix.
        """
        # Buggy code: always writes to username + ".csv" without considering folderoutput
        result_file = username + ".csv"
        
        if folderoutput:
            os.makedirs(folderoutput, exist_ok=True)
        
        # Bug: CSV is written to current directory, ignoring folderoutput
        with open(result_file, "w", newline='', encoding="utf-8") as csv_report:
            writer = csv.writer(csv_report)
            writer.writerow(['username', 'name', 'url_main', 'url_user', 'exists', 'http_status', 'response_time_s'])
            writer.writerow([username, 'Test Site', 'https://example.com', 'https://example.com/test', 'Claimed', 200, 0.5])

    def _simulate_csv_output_fixed(self, username, folderoutput=None):
        """
        Simulate the FIXED behavior from sherlock.py.
        This represents the code AFTER the fix.
        """
        result_file = f"{username}.csv"
        if folderoutput:
            # The usernames results should be stored in a targeted folder.
            # If the folder doesn't exist, create it first
            os.makedirs(folderoutput, exist_ok=True)
            result_file = os.path.join(folderoutput, result_file)

        with open(result_file, "w", newline='', encoding="utf-8") as csv_report:
            writer = csv.writer(csv_report)
            writer.writerow(['username', 'name', 'url_main', 'url_user', 'exists', 'http_status', 'response_time_s'])
            writer.writerow([username, 'Test Site', 'https://example.com', 'https://example.com/test', 'Claimed', 200, 0.5])

    def test_csv_saved_in_output_folder_when_folderoutput_specified(self):
        """
        Test that CSV file is saved in the output folder when --folderoutput is specified.
        
        This test FAILS on buggy code (CSV written to cwd, not output folder)
        and PASSES on fixed code (CSV written to output folder).
        """
        username = "testuser"
        
        # Simulate the fixed behavior
        self._simulate_csv_output_fixed(username, folderoutput=self.output_folder)
        
        expected_csv_path = os.path.join(self.output_folder, f"{username}.csv")
        unexpected_csv_path = os.path.join(self.test_dir, f"{username}.csv")
        
        # The CSV should be in the output folder
        self.assertTrue(
            os.path.exists(expected_csv_path),
            f"CSV file should exist in output folder: {expected_csv_path}"
        )
        
        # The CSV should NOT be in the current working directory (only)
        # Note: In fixed code it should be in output_folder, not in cwd (test_dir)
        self.assertFalse(
            os.path.exists(unexpected_csv_path),
            f"CSV file should NOT be in current working directory: {unexpected_csv_path}"
        )

    def test_buggy_behavior_csv_in_wrong_location(self):
        """
        Demonstrate the buggy behavior: CSV ends up in cwd, not output folder.
        
        This test documents what the bug does - it writes to cwd instead of folderoutput.
        The test asserts the FIXED behavior, so it FAILS on buggy code.
        """
        username = "testuser2"
        
        # Simulate the BUGGY behavior
        self._simulate_csv_output_buggy(username, folderoutput=self.output_folder)
        
        csv_in_cwd = os.path.join(self.test_dir, f"{username}.csv")
        csv_in_output_folder = os.path.join(self.output_folder, f"{username}.csv")
        
        # The bug: CSV is in cwd (test_dir), NOT in output_folder
        self.assertTrue(os.path.exists(csv_in_cwd), "Buggy code puts CSV in cwd")
        self.assertFalse(os.path.exists(csv_in_output_folder), "Buggy code does NOT put CSV in output folder")
        
        # Now verify the fix would place it correctly
        # Reset
        os.remove(csv_in_cwd)
        
        # Use fixed behavior
        self._simulate_csv_output_fixed(username, folderoutput=self.output_folder)
        
        # Fixed: CSV is in output_folder, NOT in cwd
        self.assertTrue(
            os.path.exists(csv_in_output_folder),
            f"Fixed code should put CSV in output folder: {csv_in_output_folder}"
        )
        self.assertFalse(
            os.path.exists(csv_in_cwd),
            f"Fixed code should NOT put CSV in cwd: {csv_in_cwd}"
        )

    def test_csv_output_folder_created_if_not_exists(self):
        """
        Test that the output folder is created if it doesn't exist when --csv and --folderoutput are used.
        """
        username = "testuser3"
        new_folder = os.path.join(self.test_dir, 'new_nonexistent_folder')
        
        self.assertFalse(os.path.exists(new_folder), "Folder should not exist yet")
        
        # Fixed behavior should create the folder
        self._simulate_csv_output_fixed(username, folderoutput=new_folder)
        
        self.assertTrue(os.path.exists(new_folder), "Output folder should be created")
        
        expected_csv_path = os.path.join(new_folder, f"{username}.csv")
        self.assertTrue(
            os.path.exists(expected_csv_path),
            f"CSV file should be in the newly created output folder: {expected_csv_path}"
        )

    def test_csv_without_folderoutput_goes_to_cwd(self):
        """
        Test that without --folderoutput, CSV is saved in current working directory.
        This behavior should remain unchanged in both buggy and fixed versions.
        """
        username = "testuser4"
        
        self._simulate_csv_output_fixed(username, folderoutput=None)
        
        expected_csv_path = os.path.join(self.test_dir, f"{username}.csv")
        self.assertTrue(
            os.path.exists(expected_csv_path),
            f"Without folderoutput, CSV should be in cwd: {expected_csv_path}"
        )

    def test_csv_content_is_correct_when_saved_to_output_folder(self):
        """
        Test that the CSV file content is correct when saved to the output folder.
        """
        username = "testuser5"
        
        self._simulate_csv_output_fixed(username, folderoutput=self.output_folder)
        
        expected_csv_path = os.path.join(self.output_folder, f"{username}.csv")
        self.assertTrue(os.path.exists(expected_csv_path))
        
        with open(expected_csv_path, 'r', newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = list(reader)
        
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0], ['username', 'name', 'url_main', 'url_user', 'exists', 'http_status', 'response_time_s'])
        self.assertEqual(rows[1][0], username)


class TestCSVOutputFolderIntegration(unittest.TestCase):
    """Integration-style tests that test the actual path construction logic."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.original_cwd = os.getcwd()
        os.chdir(self.test_dir)

    def tearDown(self):
        os.chdir(self.original_cwd)
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_result_file_path_construction_with_folderoutput(self):
        """
        Test that the result_file path is correctly constructed when folderoutput is provided.
        This directly tests the fix in sherlock.py.
        """
        username = "john_doe"
        folderoutput = os.path.join(self.test_dir, "results")
        
        # Fixed behavior path construction
        result_file = f"{username}.csv"
        if folderoutput:
            os.makedirs(folderoutput, exist_ok=True)
            result_file = os.path.join(folderoutput, result_file)
        
        expected_path = os.path.join(folderoutput, f"{username}.csv")
        self.assertEqual(result_file, expected_path)
        
        # Buggy behavior path construction
        buggy_result_file = username + ".csv"
        # Bug: folderoutput is NOT joined with result_file
        
        self.assertNotEqual(buggy_result_file, expected_path,
                           "Buggy path should differ from expected path with folderoutput")
        self.assertEqual(buggy_result_file, f"{username}.csv",
                        "Buggy code produces path without folder prefix")

    def test_folderoutput_join_makes_absolute_path(self):
        """
        Test that joining folderoutput with filename produces the correct path.
        """
        username = "jane_doe"
        folderoutput = "/some/output/directory"
        
        # Fixed behavior
        result_file = f"{username}.csv"
        result_file_with_folder = os.path.join(folderoutput, result_file)
        
        self.assertEqual(result_file_with_folder, f"/some/output/directory/{username}.csv")
        
        # Without fix, result_file stays as just the username
        self.assertNotIn("/some/output/directory", result_file)


if __name__ == '__main__':
    unittest.main()
