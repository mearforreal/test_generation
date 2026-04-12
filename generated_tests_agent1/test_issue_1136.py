# tests/test_regression_issue_1136_tool_call_empty_content.py
# -*- coding: utf-8 -*-
"""
Regression test for GitHub Issue #1136:
Repeated Tool Calls with Identical Parameters in Qwen3-Max.

The bug: When an assistant message contains only tool_use blocks (no text),
the formatter was setting content to [{"text": None}] instead of [].
This caused qwen3-max to repeatedly invoke tools with identical parameters.

The fix: Use an empty list [] for messages without valid content blocks.
"""
import asyncio
import os
from unittest.async_case import IsolatedAsyncioTestCase
from unittest.mock import patch, MagicMock

from agentscope.formatter import DashScopeChatFormatter
from agentscope.message import (
    Msg,
    ToolUseBlock,
    ToolResultBlock,
    TextBlock,
)


class TestIssue1136ToolCallEmptyContent(IsolatedAsyncioTestCase):
    """
    Regression tests for issue #1136.

    Ensures that assistant messages containing only tool_use blocks
    (no text content) have their 'content' field set to [] (empty list)
    rather than [{"text": None}] in the formatted output.
    """

    async def test_chat_formatter_tool_call_message_has_empty_list_content(
        self,
    ) -> None:
        """
        When a DashScopeChatFormatter formats an assistant message that
        contains only a ToolUseBlock (no text), the resulting formatted
        message must have content == [] (not [{"text": None}]).

        FAILS on buggy code (content is [{"text": None}]).
        PASSES on fixed code (content is []).
        """
        formatter = DashScopeChatFormatter()

        # An assistant message that only has a tool call (no text content)
        msgs = [
            Msg(
                "user",
                "What is 2 + 3?",
                "user",
            ),
            Msg(
                "assistant",
                [
                    ToolUseBlock(
                        type="tool_use",
                        id="call_001",
                        name="calc_plus",
                        input={"num1": 2, "num2": 3},
                    ),
                ],
                "assistant",
            ),
        ]

        with patch(
            "agentscope.formatter._dashscope_formatter."
            "_is_accessible_local_file",
            return_value=False,
        ):
            formatted = await formatter._format(msgs)

        # Find the assistant message that has tool_calls
        tool_call_messages = [
            m for m in formatted 
            if m.get("role") == "assistant" and m.get("tool_calls")
        ]
        
        self.assertEqual(
            len(tool_call_messages), 
            1,
            "Expected exactly one formatted message with tool_calls"
        )

        tc_msg = tool_call_messages[0]
        content = tc_msg.get("content")
        
        # THE KEY ASSERTION: content must be [] not [{"text": None}]
        self.assertNotEqual(
            content,
            [{"text": None}],
            "Bug #1136: content must not be [{'text': None}] for tool "
            "call messages. It should be [] to avoid repeated tool calls "
            "in qwen3-max.",
        )
        self.assertEqual(
            content,
            [],
            f"content must be [] for tool_call messages without text, "
            f"but got: {content!r}",
        )

    async def test_chat_formatter_no_none_text_in_content(self) -> None:
        """
        Ensures no {"text": None} appears anywhere in the formatted content.

        FAILS on buggy code.
        PASSES on fixed code.
        """
        formatter = DashScopeChatFormatter()

        msgs = [
            Msg(
                "user",
                "Calculate 1 + 2",
                "user",
            ),
            Msg(
                "assistant",
                [
                    ToolUseBlock(
                        type="tool_use",
                        id="tool_123",
                        name="calc_plus",
                        input={"num1": 1, "num2": 2},
                    ),
                ],
                "assistant",
            ),
        ]

        with patch(
            "agentscope.formatter._dashscope_formatter."
            "_is_accessible_local_file",
            return_value=False,
        ):
            formatted = await formatter._format(msgs)

        # Check that no message contains {"text": None} in its content
        for msg in formatted:
            content = msg.get("content")
            if content is not None and isinstance(content, list):
                for block in content:
                    self.assertNotEqual(
                        block,
                        {"text": None},
                        "Bug #1136: content must not contain {'text': None}. "
                        "This causes qwen3-max to repeatedly invoke tools.",
                    )

    async def test_multiple_tool_calls_all_have_empty_content(self) -> None:
        """
        Multiple tool-call-only assistant messages should all have
        content == [] to prevent the repeated invocation bug.

        FAILS on buggy code.
        PASSES on fixed code.
        """
        formatter = DashScopeChatFormatter()

        msgs = [
            Msg(
                "user",
                "Do calculations",
                "user",
            ),
            Msg(
                "assistant",
                [
                    ToolUseBlock(
                        type="tool_use",
                        id="call_a",
                        name="calc_plus",
                        input={"num1": 1, "num2": 2},
                    ),
                ],
                "assistant",
            ),
            Msg(
                "assistant",
                [
                    ToolUseBlock(
                        type="tool_use",
                        id="call_b",
                        name="calc_plus",
                        input={"num1": 3, "num2": 4},
                    ),
                ],
                "assistant",
            ),
        ]

        with patch(
            "agentscope.formatter._dashscope_formatter."
            "_is_accessible_local_file",
            return_value=False,
        ):
            formatted = await formatter._format(msgs)

        tool_call_messages = [
            m for m in formatted 
            if m.get("role") == "assistant" and m.get("tool_calls")
        ]
        
        self.assertGreaterEqual(
            len(tool_call_messages),
            1,
            "Expected at least one tool_call message in formatted output",
        )

        for tc_msg in tool_call_messages:
            content = tc_msg.get("content")
            self.assertEqual(
                content,
                [],
                f"Bug #1136: Every tool-call-only message must have "
                f"content=[], but got: {content!r}",
            )

    async def test_core_buggy_behavior_content_blocks_or_none_text(self) -> None:
        """
        Directly tests the core fix: when content_blocks is empty/falsy,
        the formatter should use [] instead of [{"text": None}].

        This targets the exact line changed:
        - Buggy:   "content": content_blocks or [{"text": None}]
        - Fixed:   "content": content_blocks

        FAILS on buggy code (returns [{"text": None}]).
        PASSES on fixed code (returns []).
        """
        formatter = DashScopeChatFormatter()

        # Message with only tool use - generates empty content_blocks
        msgs = [
            Msg(
                "user", 
                "Test", 
                "user"
            ),
            Msg(
                "assistant",
                [
                    ToolUseBlock(
                        type="tool_use",
                        id="test_id",
                        name="test_tool",
                        input={"test": "value"},
                    ),
                ],
                "assistant",
            ),
        ]

        with patch(
            "agentscope.formatter._dashscope_formatter."
            "_is_accessible_local_file",
            return_value=False,
        ):
            formatted = await formatter._format(msgs)

        # Find the assistant message with tool_calls
        assistant_with_tools = None
        for msg in formatted:
            if (msg.get("role") == "assistant" and 
                msg.get("tool_calls") and 
                len(msg.get("tool_calls", [])) > 0):
                assistant_with_tools = msg
                break

        self.assertIsNotNone(
            assistant_with_tools,
            "Should have found an assistant message with tool_calls"
        )

        content = assistant_with_tools["content"]
        
        # This is the core regression test
        # Buggy code would have [{"text": None}], fixed code has []
        self.assertEqual(
            content,
            [],
            f"Fix verification failed: when content_blocks is empty but "
            f"tool_calls exist, content should be [] not [{{\"text\": None}}]. "
            f"Got: {content!r}. This is the exact regression for issue #1136."
        )
