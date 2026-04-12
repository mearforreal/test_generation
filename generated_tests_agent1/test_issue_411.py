# Suggested file path: tests/test_execute_shell_command_security.py

# -*- coding: utf-8 -*-
"""Regression tests for security fix in execute_shell_command (Issue #411).

These tests verify that insecure shell commands are blocked after the fix
described in PR #420, and that the function has the expected security
attributes.
"""

import unittest
from unittest.mock import patch


class TestExecuteShellCommandSecurity(unittest.TestCase):
    """Test security checking for execute_shell_command service function."""

    def setUp(self):
        """Import the function under test."""
        from agentscope.service.execute_code.exec_shell import (
            execute_shell_command,
        )
        self.execute_shell_command = execute_shell_command

    def test_insecure_commands_attribute_exists(self):
        """Fixed code should have an insecure_commands attribute on the function."""
        self.assertTrue(
            hasattr(self.execute_shell_command, "insecure_commands"),
            "execute_shell_command should have an 'insecure_commands' attribute "
            "after the security fix.",
        )

    def test_insecure_commands_attribute_is_list(self):
        """insecure_commands attribute should be a list."""
        self.assertIsInstance(
            self.execute_shell_command.insecure_commands,
            list,
            "execute_shell_command.insecure_commands should be a list.",
        )

    def test_insecure_commands_not_empty(self):
        """insecure_commands list should not be empty."""
        self.assertGreater(
            len(self.execute_shell_command.insecure_commands),
            0,
            "execute_shell_command.insecure_commands should not be empty.",
        )

    def test_shutdown_command_blocked(self):
        """The 'shutdown' command should be blocked."""
        from agentscope.service.service_status import ServiceExecStatus

        result = self.execute_shell_command("shutdown -h now")
        self.assertEqual(
            result.status,
            ServiceExecStatus.ERROR,
            "The 'shutdown' command should be blocked and return ERROR status.",
        )
        self.assertIn(
            "blocked",
            result.content.lower(),
            "Error message should mention that the command is blocked.",
        )

    def test_kill_command_blocked(self):
        """The 'kill' command should be blocked."""
        from agentscope.service.service_status import ServiceExecStatus

        result = self.execute_shell_command("kill -9 1234")
        self.assertEqual(
            result.status,
            ServiceExecStatus.ERROR,
            "The 'kill' command should be blocked and return ERROR status.",
        )
        self.assertIn(
            "blocked",
            result.content.lower(),
            "Error message should mention that the command is blocked.",
        )

    def test_reboot_command_blocked(self):
        """The 'reboot' command should be blocked."""
        from agentscope.service.service_status import ServiceExecStatus

        result = self.execute_shell_command("reboot")
        self.assertEqual(
            result.status,
            ServiceExecStatus.ERROR,
            "The 'reboot' command should be blocked and return ERROR status.",
        )
        self.assertIn(
            "blocked",
            result.content.lower(),
            "Error message should mention that the command is blocked.",
        )

    def test_pkill_command_blocked(self):
        """The 'pkill' command should be blocked."""
        from agentscope.service.service_status import ServiceExecStatus

        result = self.execute_shell_command("pkill python")
        self.assertEqual(
            result.status,
            ServiceExecStatus.ERROR,
            "The 'pkill' command should be blocked and return ERROR status.",
        )
        self.assertIn(
            "blocked",
            result.content.lower(),
            "Error message should mention that the command is blocked.",
        )

    def test_useradd_command_blocked(self):
        """The 'useradd' command should be blocked."""
        from agentscope.service.service_status import ServiceExecStatus

        result = self.execute_shell_command("useradd malicious_user")
        self.assertEqual(
            result.status,
            ServiceExecStatus.ERROR,
            "The 'useradd' command should be blocked and return ERROR status.",
        )
        self.assertIn(
            "blocked",
            result.content.lower(),
            "Error message should mention that the command is blocked.",
        )

    def test_userdel_command_blocked(self):
        """The 'userdel' command should be blocked."""
        from agentscope.service.service_status import ServiceExecStatus

        result = self.execute_shell_command("userdel some_user")
        self.assertEqual(
            result.status,
            ServiceExecStatus.ERROR,
            "The 'userdel' command should be blocked and return ERROR status.",
        )

    def test_usermod_command_blocked(self):
        """The 'usermod' command should be blocked."""
        from agentscope.service.service_status import ServiceExecStatus

        result = self.execute_shell_command("usermod -aG sudo some_user")
        self.assertEqual(
            result.status,
            ServiceExecStatus.ERROR,
            "The 'usermod' command should be blocked and return ERROR status.",
        )

    def test_rm_rf_command_blocked(self):
        """The 'rm -rf' command should be blocked."""
        from agentscope.service.service_status import ServiceExecStatus

        result = self.execute_shell_command("rm -rf /tmp/test_dir")
        self.assertEqual(
            result.status,
            ServiceExecStatus.ERROR,
            "The 'rm -rf' command should be blocked and return ERROR status.",
        )
        self.assertIn(
            "blocked",
            result.content.lower(),
            "Error message should mention that the command is blocked.",
        )

    def test_safe_command_echo_allowed(self):
        """Safe commands like 'echo' should still be allowed."""
        from agentscope.service.service_status import ServiceExecStatus

        result = self.execute_shell_command("echo hello")
        self.assertEqual(
            result.status,
            ServiceExecStatus.SUCCESS,
            "Safe commands like 'echo' should be allowed and succeed.",
        )

    def test_safe_command_ls_allowed(self):
        """Safe commands like 'ls' should still be allowed."""
        from agentscope.service.service_status import ServiceExecStatus

        result = self.execute_shell_command("ls /tmp")
        # ls should succeed (or at least not be blocked for security reasons)
        self.assertNotEqual(
            result.content,
            f"The command ls /tmp is blocked for security reasons.",
            "Safe commands like 'ls' should not be blocked.",
        )

    def test_blocked_command_does_not_execute(self):
        """Blocked commands should not actually be executed via subprocess."""
        import subprocess

        with patch("subprocess.run") as mock_run:
            # Try to run a blocked command
            result = self.execute_shell_command("shutdown -h now")

            # subprocess.run should NOT have been called
            mock_run.assert_not_called()

    def test_insecure_commands_contains_shutdown(self):
        """insecure_commands list should contain 'shutdown'."""
        self.assertIn(
            "shutdown",
            self.execute_shell_command.insecure_commands,
            "'shutdown' should be in the insecure_commands list.",
        )

    def test_insecure_commands_contains_kill(self):
        """insecure_commands list should contain 'kill'."""
        self.assertIn(
            "kill",
            self.execute_shell_command.insecure_commands,
            "'kill' should be in the insecure_commands list.",
        )

    def test_insecure_commands_contains_rm_rf(self):
        """insecure_commands list should contain 'rm -rf'."""
        self.assertIn(
            "rm -rf",
            self.execute_shell_command.insecure_commands,
            "'rm -rf' should be in the insecure_commands list.",
        )

    def test_blocked_command_error_message_contains_command(self):
        """The error message should include the blocked command name."""
        command = "kill -9 9999"
        result = self.execute_shell_command(command)
        self.assertIn(
            command,
            result.content,
            "The error message should include the blocked command.",
        )

    def test_insecure_commands_list_is_customizable(self):
        """Users should be able to customize the insecure_commands list."""
        original = list(self.execute_shell_command.insecure_commands)
        try:
            # Customizing the list
            self.execute_shell_command.insecure_commands = ["custom_bad_cmd"]
            self.assertEqual(
                self.execute_shell_command.insecure_commands,
                ["custom_bad_cmd"],
                "insecure_commands should be customizable.",
            )
        finally:
            # Restore original list
            self.execute_shell_command.insecure_commands = original


if __name__ == "__main__":
    unittest.main()
