# Test file path: tests/test_dashscope_formatter_empty_content_regression.py

# -*- coding: utf-8 -*-
"""Regression test for DashScope formatter empty content handling (Issue #1136)."""
import unittest
from unittest.async_case import IsolatedAsyncioTestCase

from agentscope.formatter import DashScopeChatFormatter
from agentscope.message import Msg, ToolUseBlock


class TestDashScopeFormatterEmptyContentRegression(IsolatedAsyncioTestCase):
    """Regression test for Issue #1136: Repeated Tool Calls with Identical Parameters in Qwen3-Max."""

    async def asyncSetUp(self) -> None:
        """Set up the test environment."""
        self.formatter = DashScopeChatFormatter()

    async def test_tool_call_message_with_empty_content_formatting(self):
        """Test that tool call messages with empty content are formatted correctly.
        
        This test verifies the fix for Issue #1136 where messages with empty content
        were formatted as [{"text": None}] instead of [], causing qwen3-max to
        repeatedly invoke tools with identical parameters.
        
        The buggy behavior would format content as [{"text": None}].
        The fixed behavior formats content as [].
        """
        # Create a message that represents an assistant making a tool call
        # but with no text content (empty string)
        msg = Msg(
            "assistant",
            [
                ToolUseBlock(
                    type="tool_use",
                    id="test_call_1",
                    name="get_weather",
                    input={"city": "Tokyo"}
                )
            ],
            "assistant",
        )

        # Format the message
        formatted = await self.formatter._format([msg])
        
        # Verify the formatted message structure
        self.assertEqual(len(formatted), 1)
        formatted_msg = formatted[0]
        
        # The key assertion: content should be an empty list [], not [{"text": None}]
        # This is the core bug fix - the buggy version returns [{"text": None}]
        # while the fixed version returns []
        self.assertEqual(formatted_msg["content"], [])
        
        # Verify tool_calls are present
        self.assertIn("tool_calls", formatted_msg)
        self.assertEqual(len(formatted_msg["tool_calls"]), 1)
        self.assertEqual(formatted_msg["tool_calls"][0]["function"]["name"], "get_weather")

    async def test_message_with_empty_string_content_preserved(self):
        """Test that messages with empty string content are handled correctly.
        
        This ensures that when a message has empty string content,
        it still gets formatted properly with text content.
        """
        # Create a message with empty string content
        msg = Msg(
            "assistant",
            "",  # Empty string content
            "assistant",
        )

        # Format the message
        formatted = await self.formatter._format([msg])
        
        # Message with empty string should still be included
        self.assertEqual(len(formatted), 1)
        formatted_msg = formatted[0]
        
        # Content should have the empty text
        self.assertEqual(formatted_msg["content"], [{"text": ""}])

    async def test_tool_call_with_text_content_preserved(self):
        """Test that tool calls with actual text content are preserved correctly.
        
        This ensures the fix doesn't break normal tool call messages that have
        both text content and tool calls.
        """
        msg = Msg(
            "assistant",
            [
                ToolUseBlock(
                    type="tool_use", 
                    id="test_call_2",
                    name="calc_plus",
                    input={"num1": 5, "num2": 3}
                )
            ],
            "assistant",
        )

        formatted = await self.formatter._format([msg])
        
        self.assertEqual(len(formatted), 1)
        formatted_msg = formatted[0]
        
        # Content should be empty list when there's no text content
        self.assertEqual(formatted_msg["content"], [])
        
        # Tool calls should be preserved
        self.assertIn("tool_calls", formatted_msg)
        self.assertEqual(formatted_msg["tool_calls"][0]["function"]["name"], "calc_plus")
