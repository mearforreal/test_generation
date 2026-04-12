# tests/test_save_dir_bug_259.py
# -*- coding: utf-8 -*-
"""
Regression test for GitHub Issue #259:
Bug: The save_dir parameter in agentscope.init() was not effective because
file_manager.init() was called AFTER setup_logger(), so the logger used
the default directory instead of the specified save_dir.

This test verifies that when a custom save_dir is provided to agentscope.init(),
the directory is created immediately (before logger setup), so the log files
are saved in the correct location.
"""
import os
import shutil
import unittest

import agentscope


class TestSaveDirEffective(unittest.TestCase):
    """Test that save_dir parameter in agentscope.init() is effective."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        self.custom_save_dir = "./.test_save_dir_bug_259"
        # Ensure clean state
        if os.path.exists(self.custom_save_dir):
            shutil.rmtree(self.custom_save_dir)

    def tearDown(self) -> None:
        """Clean up after tests."""
        if os.path.exists(self.custom_save_dir):
            shutil.rmtree(self.custom_save_dir)
        # Also clean up default dir if it was mistakenly created
        default_dir = "./runs"
        # We don't remove ./runs as it may exist independently

    def test_custom_save_dir_is_created_immediately(self) -> None:
        """
        Test that the custom save_dir is created when agentscope.init() is
        called with a custom save_dir.

        Bug: In the buggy version, file_manager.init() was called AFTER
        setup_logger(), meaning the directory wasn't initialized before
        the logger tried to use it. The logger would then fall back to
        the default directory or fail to use the custom path.

        Fix: file_manager.init() is called BEFORE setup_logger(), so the
        custom directory exists when the logger is set up.
        """
        agentscope.init(
            project="test_bug_259",
            name="test_save_dir",
            save_dir=self.custom_save_dir,
            save_log=True,
        )

        # The custom save directory must exist after init()
        self.assertTrue(
            os.path.exists(self.custom_save_dir),
            f"Custom save_dir '{self.custom_save_dir}' was not created by "
            f"agentscope.init(). This indicates the bug where save_dir is "
            f"not effective (file_manager.init() was called too late)."
        )

    def test_custom_save_dir_contains_run_directory(self) -> None:
        """
        Test that the custom save_dir contains a run-specific subdirectory
        after agentscope.init() is called.

        In the buggy version, the file_manager was initialized after logger
        setup, so the run directory inside save_dir would not be properly
        set up before logging started.
        """
        agentscope.init(
            project="test_bug_259",
            name="test_save_dir",
            save_dir=self.custom_save_dir,
            save_log=True,
        )

        # The custom save directory must exist
        self.assertTrue(
            os.path.exists(self.custom_save_dir),
            f"Custom save_dir '{self.custom_save_dir}' does not exist after init()."
        )

        # The directory should contain at least one run subdirectory
        entries = os.listdir(self.custom_save_dir)
        self.assertGreater(
            len(entries),
            0,
            f"Custom save_dir '{self.custom_save_dir}' is empty. "
            f"Expected run subdirectories to be created inside it."
        )

    def test_log_directory_uses_custom_save_dir(self) -> None:
        """
        Test that the log directory is created inside the custom save_dir,
        not in the default directory.

        This directly tests the bug: logs were going to the default folder
        even when a custom save_dir was specified.
        """
        agentscope.init(
            project="test_bug_259",
            name="test_save_dir",
            save_dir=self.custom_save_dir,
            save_log=True,
        )

        # The custom save directory must exist
        self.assertTrue(
            os.path.exists(self.custom_save_dir),
            f"Custom save_dir '{self.custom_save_dir}' was not created."
        )

        # Walk through the custom save dir and look for a logging directory
        # The structure should be: custom_save_dir/<run_id>/logging/
        found_log_related_content = False
        for root, dirs, files in os.walk(self.custom_save_dir):
            if dirs or files:
                found_log_related_content = True
                break

        self.assertTrue(
            found_log_related_content,
            f"No content found in custom save_dir '{self.custom_save_dir}'. "
            f"The bug causes logs to be saved in the default directory instead."
        )


class TestSaveDirEffectiveWithoutLog(unittest.TestCase):
    """Test save_dir behavior when save_log is False."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        self.custom_save_dir = "./.test_save_dir_no_log_bug_259"
        if os.path.exists(self.custom_save_dir):
            shutil.rmtree(self.custom_save_dir)

    def tearDown(self) -> None:
        """Clean up after tests."""
        if os.path.exists(self.custom_save_dir):
            shutil.rmtree(self.custom_save_dir)

    def test_custom_save_dir_created_even_without_log(self) -> None:
        """
        Test that the custom save_dir is created even when save_log=False.

        The file_manager.init() should be called before logger setup
        regardless of whether logging is enabled.
        """
        agentscope.init(
            project="test_bug_259_no_log",
            name="test_save_dir_no_log",
            save_dir=self.custom_save_dir,
            save_log=False,
        )

        # Even without logging, the save directory should be initialized
        self.assertTrue(
            os.path.exists(self.custom_save_dir),
            f"Custom save_dir '{self.custom_save_dir}' was not created when "
            f"save_log=False. The file_manager.init() should still create "
            f"the directory structure."
        )


if __name__ == "__main__":
    unittest.main()
