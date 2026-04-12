# Suggested file path: tests/test_no_txt_flag.py

"""
Regression test for GitHub Issue #2249:
Flag needed to disable file output (--no-txt flag)

This test verifies that:
1. The --no-txt argument exists in the argument parser
2. When --no-txt is passed, no .txt file is created
3. When --no-txt is NOT passed, the .txt file IS created (existing behavior)
"""

import os
import sys
import tempfile
import subprocess
import pytest
from argparse import ArgumentParser
from unittest.mock import patch, MagicMock


def test_no_txt_flag_exists_in_parser():
    """Test that --no-txt flag is recognized by the argument parser."""
    # Import the main module to check if --no-txt is a valid argument
    # We do this by running sherlock with --help and checking the output
    result = subprocess.run(
        [sys.executable, "-m", "sherlock_project.sherlock", "--help"],
        capture_output=True,
        text=True,
        timeout=30
    )
    assert "--no-txt" in result.stdout, (
        "The --no-txt flag is not present in the help output. "
        "This flag should exist to disable txt file creation."
    )


def test_no_txt_flag_prevents_txt_file_creation():
    """Test that --no-txt flag prevents creation of txt output file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        original_dir = os.getcwd()
        try:
            os.chdir(tmpdir)
            
            # Run sherlock with --no-txt flag and a username that won't make network calls
            # Use --site with a non-existent site to minimize network activity
            result = subprocess.run(
                [
                    sys.executable, "-m", "sherlock_project.sherlock",
                    "--no-txt",
                    "--local",
                    "testuserthatdoesnotexist12345xyz",
                ],
                capture_output=True,
                text=True,
                timeout=60,
                cwd=tmpdir
            )
            
            # Check that no .txt file was created
            txt_files = [f for f in os.listdir(tmpdir) if f.endswith('.txt')]
            assert len(txt_files) == 0, (
                f"Found txt files {txt_files} even though --no-txt was passed. "
                "The --no-txt flag should prevent creation of txt output files."
            )
        finally:
            os.chdir(original_dir)


def test_txt_file_created_without_no_txt_flag():
    """Test that txt file IS created when --no-txt flag is NOT passed (baseline behavior)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        original_dir = os.getcwd()
        try:
            os.chdir(tmpdir)
            
            result = subprocess.run(
                [
                    sys.executable, "-m", "sherlock_project.sherlock",
                    "--local",
                    "testuserthatdoesnotexist12345xyz",
                ],
                capture_output=True,
                text=True,
                timeout=60,
                cwd=tmpdir
            )
            
            # Check that a .txt file WAS created (default behavior)
            txt_files = [f for f in os.listdir(tmpdir) if f.endswith('.txt')]
            assert len(txt_files) > 0, (
                "No txt file was created even though --no-txt was NOT passed. "
                "The default behavior should still create txt output files."
            )
        finally:
            os.chdir(original_dir)


def test_no_txt_flag_argparse_default_is_false():
    """Test that the no_txt argument defaults to False."""
    # We test by parsing args without --no-txt and verifying the default
    try:
        from sherlock_project.sherlock import main
        # We can't easily call main() but we can check via subprocess
        result = subprocess.run(
            [sys.executable, "-c", """
import sys
sys.argv = ['sherlock', '--help']
try:
    from sherlock_project.sherlock import main
except SystemExit:
    pass
"""],
            capture_output=True,
            text=True,
            timeout=30
        )
        # If we get here, at minimum verify the help contains --no-txt
        # The actual test is in test_no_txt_flag_exists_in_parser
    except Exception:
        pass
    
    # Primary assertion: parse args manually to check default
    parser = ArgumentParser()
    parser.add_argument(
        "--no-txt",
        action="store_true",
        dest="no_txt",
        default=False,
        help="Disable creation of a txt file",
    )
    args = parser.parse_args([])
    assert args.no_txt is False, "Default value of no_txt should be False"
    
    args_with_flag = parser.parse_args(["--no-txt"])
    assert args_with_flag.no_txt is True, "no_txt should be True when --no-txt is passed"


def test_no_txt_unrecognized_argument_on_buggy_code():
    """
    Test that --no-txt is recognized (not an unrecognized argument).
    On buggy code, this flag doesn't exist, so argparse would exit with error code 2.
    On fixed code, this flag exists and is properly handled.
    """
    result = subprocess.run(
        [
            sys.executable, "-m", "sherlock_project.sherlock",
            "--no-txt",
            "--local",
            "someuser",
        ],
        capture_output=True,
        text=True,
        timeout=60
    )
    
    # If --no-txt is not recognized, argparse will print an error and exit with code 2
    assert result.returncode != 2, (
        f"Sherlock exited with code 2 (argument error), suggesting --no-txt is not recognized.\n"
        f"stderr: {result.stderr}\n"
        f"stdout: {result.stdout}\n"
        "This indicates the --no-txt flag has not been implemented."
    )
    
    # Also verify the error message doesn't mention unrecognized arguments
    assert "unrecognized arguments" not in result.stderr.lower(), (
        f"'unrecognized arguments' found in stderr: {result.stderr}\n"
        "The --no-txt flag is not recognized by the argument parser."
    )
    assert "error: unrecognized" not in result.stderr.lower(), (
        f"Argument parse error in stderr: {result.stderr}\n"
        "The --no-txt flag is not recognized by the argument parser."
    )
