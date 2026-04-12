# Suggested file path: tests/test_ollama_chat_format_role_bug.py
# -*- coding: utf-8 -*-
"""Regression test for GitHub Issue #441:
Incorrect role in OllamaChatWrapper.format causing missing assistant messages.
The bug: system_message was created with role="system" instead of role="user".
The fix: Change role from "system" to "user" in the system_message dict.
"""
import unittest
from unittest.mock import MagicMock, patch

import agentscope
from agentscope.message import Msg
from agentscope.models import OllamaChatWrapper


class TestOllamaChatFormatRoleBug(unittest.TestCase):
    """Regression test for issue #441: incorrect role in OllamaChatWrapper.format"""

    def setUp(self) -> None:
        """Set up test fixtures."""
        agentscope.init(disable_saving=True)

    @patch("ollama.Client")
    def test_format_system_message_role_is_user(
        self, mock_client: MagicMock
    ) -> None:
        """Test that the consolidated system/context message has role='user'.
        
        Bug: The format() method was setting role='system' for the combined
        system prompt message, but it should be role='user' per the docstring
        and correct Ollama chat API usage.
        
        This test FAILS on buggy code (role='system') and PASSES on fixed code (role='user').
        """
        mock_client.return_value = MagicMock()

        model = OllamaChatWrapper(
            config_name="test_ollama",
            model_name="llama3.1",
        )

        inputs = [
            Msg("system", "You are a helpful assistant", role="system"),
            [
                Msg("user", "What is the weather today?", role="user"),
                Msg("assistant", "It is sunny today", role="assistant"),
            ],
        ]

        formatted = model.format(*inputs)

        # The first message should be the consolidated system/context message
        self.assertIsInstance(formatted, list)
        self.assertGreater(len(formatted), 0)

        first_message = formatted[0]
        self.assertIn("role", first_message)

        # This assertion FAILS on buggy code (role='system')
        # and PASSES on fixed code (role='user')
        self.assertEqual(
            first_message["role"],
            "user",
            f"Expected role='user' in the first formatted message, "
            f"but got role='{first_message['role']}'. "
            f"This indicates the bug from issue #441 is present.",
        )

    @patch("ollama.Client")
    def test_format_system_message_role_is_not_system(
        self, mock_client: MagicMock
    ) -> None:
        """Test that the consolidated message does NOT have role='system'.
        
        Complementary check: the buggy code produces role='system' which
        causes Ollama to only receive system messages and no user messages,
        resulting in empty responses.
        """
        mock_client.return_value = MagicMock()

        model = OllamaChatWrapper(
            config_name="test_ollama_2",
            model_name="llama3.1",
        )

        inputs = [
            Msg("system", "You are a helpful assistant", role="system"),
            [
                Msg("user", "Hello there", role="user"),
                Msg("assistant", "Hi!", role="assistant"),
            ],
        ]

        formatted = model.format(*inputs)

        self.assertIsInstance(formatted, list)
        self.assertGreater(len(formatted), 0)

        first_message = formatted[0]

        # On buggy code, this would be 'system' (causing the bug)
        # On fixed code, this is 'user' (correct behavior)
        self.assertNotEqual(
            first_message["role"],
            "system",
            f"The first formatted message has role='system', which is the "
            f"buggy behavior from issue #441. It should be role='user'.",
        )

    @patch("ollama.Client")
    def test_format_matches_expected_ground_truth(
        self, mock_client: MagicMock
    ) -> None:
        """Test that format() output matches the expected ground truth with role='user'.
        
        This directly mirrors the test in tests/format_test.py that was
        updated as part of the fix for issue #441.
        """
        mock_client.return_value = MagicMock()

        model = OllamaChatWrapper(
            config_name="test_ollama_3",
            model_name="llama3.1",
        )

        inputs = [
            Msg("system", "You are a helpful assistant", role="system"),
            [
                Msg("user", "What is the weather today?", role="user"),
                Msg("assistant", "It is sunny today", role="assistant"),
            ],
        ]

        formatted = model.format(*inputs)

        # The first message in the ground truth should have role='user'
        # (not 'system' as in the buggy version)
        expected_first_role = "user"

        self.assertEqual(
            formatted[0]["role"],
            expected_first_role,
            f"Format output first message role is '{formatted[0]['role']}', "
            f"expected '{expected_first_role}'. "
            f"Bug #441: role was incorrectly set to 'system' instead of 'user'.",
        )

        # Also verify the content contains the system prompt
        self.assertIn("You are a helpful assistant", formatted[0]["content"])


if __name__ == "__main__":
    unittest.main()
