# tests/test_reset_equipped_tools_deactivation_bug.py
# -*- coding: utf-8 -*-
# mypy: disable-error-code="index"
"""Regression test for bug #959: reset_equipped_tools failing to deactivate tool groups.

This test verifies that:
1. Calling reset_equipped_tools a second time WITHOUT a previously-activated
   group deactivates that group (the core bug).
2. Tool groups not mentioned in a call are deactivated.
3. Calling an inactive tool returns a FunctionInactiveError response.
"""
from unittest import IsolatedAsyncioTestCase

from agentscope.message import ToolUseBlock, TextBlock
from agentscope.tool import ToolResponse, Toolkit


def tool_function_1() -> ToolResponse:
    """Test tool function 1."""
    return ToolResponse(
        content=[
            TextBlock(
                type="text",
                text="1",
            ),
        ],
    )


def tool_function_2() -> ToolResponse:
    """Test tool function 2."""
    return ToolResponse(
        content=[
            TextBlock(
                type="text",
                text="2",
            ),
        ],
    )


class TestResetEquippedToolsDeactivation(IsolatedAsyncioTestCase):
    """Regression tests for bug #959: reset_equipped_tools should deactivate
    previously activated tool groups when they are not listed in a subsequent call."""

    async def asyncSetUp(self) -> None:
        """Set up the test environment before each test."""
        self.toolkit = Toolkit()

        # Register the meta tool
        self.toolkit.register_tool_function(
            self.toolkit.reset_equipped_tools,
        )

        # Create two tool groups
        self.toolkit.create_tool_group(
            "group_a",
            "The group A tools.",
            notes="Note for group A.",
        )
        self.toolkit.register_tool_function(
            tool_function_1,
            group_name="group_a",
        )

        self.toolkit.create_tool_group(
            "group_b",
            "The group B tools.",
        )
        self.toolkit.register_tool_function(
            tool_function_2,
            group_name="group_b",
        )

    async def test_previously_activated_group_is_deactivated_on_second_call(self):
        """Bug #959: A tool group activated in call 1 must be deactivated
        when not listed in call 2."""

        # First call: activate group_a
        res = await self.toolkit.call_tool_function(
            ToolUseBlock(
                type="tool_use",
                id="call-1",
                name="reset_equipped_tools",
                input={"group_a": True},
            ),
        )
        async for _ in res:
            pass  # consume the response

        # Verify group_a is active: tool_function_1 should appear in schemas
        schema_names_after_first_call = [
            s["function"]["name"] for s in self.toolkit.get_json_schemas()
        ]
        self.assertIn(
            "tool_function_1",
            schema_names_after_first_call,
            "tool_function_1 should be active after first call activating group_a",
        )

        # Second call: activate group_b ONLY (do NOT mention group_a)
        res2 = await self.toolkit.call_tool_function(
            ToolUseBlock(
                type="tool_use",
                id="call-2",
                name="reset_equipped_tools",
                input={"group_b": True},
            ),
        )
        async for _ in res2:
            pass  # consume the response

        # After second call, group_a should be DEACTIVATED (the bug: it stayed active)
        schema_names_after_second_call = [
            s["function"]["name"] for s in self.toolkit.get_json_schemas()
        ]

        self.assertNotIn(
            "tool_function_1",
            schema_names_after_second_call,
            "tool_function_1 should be DEACTIVATED after second call that "
            "did not activate group_a (bug: it remained active)",
        )
        self.assertIn(
            "tool_function_2",
            schema_names_after_second_call,
            "tool_function_2 should be active after second call activating group_b",
        )

    async def test_all_groups_deactivated_when_empty_call(self):
        """Calling reset_equipped_tools with no arguments should deactivate all groups."""

        # First activate group_a
        res = await self.toolkit.call_tool_function(
            ToolUseBlock(
                type="tool_use",
                id="call-1",
                name="reset_equipped_tools",
                input={"group_a": True},
            ),
        )
        async for _ in res:
            pass

        # Now call with empty input
        res2 = await self.toolkit.call_tool_function(
            ToolUseBlock(
                type="tool_use",
                id="call-2",
                name="reset_equipped_tools",
                input={},
            ),
        )
        text_response = None
        async for chunk in res2:
            text_response = chunk.content[0]["text"]

        # Check the response text indicates all deactivated
        self.assertEqual(
            text_response,
            "All tool groups are now deactivated currently.",
            "Expected all tool groups deactivated message",
        )

        # No tool functions (other than the meta tool) should be visible
        schema_names = [
            s["function"]["name"] for s in self.toolkit.get_json_schemas()
        ]
        self.assertNotIn(
            "tool_function_1",
            schema_names,
            "tool_function_1 should be deactivated after empty call",
        )
        self.assertNotIn(
            "tool_function_2",
            schema_names,
            "tool_function_2 should be deactivated after empty call",
        )

    async def test_inactive_tool_returns_error_response(self):
        """Calling a tool in an inactive group should return FunctionInactiveError."""

        # Ensure group_a is deactivated (don't activate it)
        res = await self.toolkit.call_tool_function(
            ToolUseBlock(
                type="tool_use",
                id="call-1",
                name="reset_equipped_tools",
                input={},
            ),
        )
        async for _ in res:
            pass

        # Try calling tool_function_1 which belongs to inactive group_a
        res2 = await self.toolkit.call_tool_function(
            ToolUseBlock(
                type="tool_use",
                id="call-2",
                name="tool_function_1",
                input={},
            ),
        )
        text_response = None
        async for chunk in res2:
            text_response = chunk.content[0]["text"]

        self.assertIsNotNone(text_response)
        self.assertIn(
            "FunctionInactiveError",
            text_response,
            "Expected FunctionInactiveError when calling inactive tool",
        )
        self.assertIn(
            "tool_function_1",
            text_response,
        )
        self.assertIn(
            "group_a",
            text_response,
        )

    async def test_reset_is_absolute_not_incremental(self):
        """Each call to reset_equipped_tools sets absolute state of ALL groups.
        This is the core bug: the first activated group must not remain active."""

        # Activate group_a in first call
        res1 = await self.toolkit.call_tool_function(
            ToolUseBlock(
                type="tool_use",
                id="call-1",
                name="reset_equipped_tools",
                input={"group_a": True},
            ),
        )
        async for _ in res1:
            pass

        # Confirm group_a is active
        self.assertTrue(self.toolkit.groups["group_a"].active)
        self.assertFalse(self.toolkit.groups["group_b"].active)

        # Second call activates group_b ONLY
        res2 = await self.toolkit.call_tool_function(
            ToolUseBlock(
                type="tool_use",
                id="call-2",
                name="reset_equipped_tools",
                input={"group_b": True},
            ),
        )
        async for _ in res2:
            pass

        # group_a must be deactivated now (the bug was it stayed active)
        self.assertFalse(
            self.toolkit.groups["group_a"].active,
            "Bug #959: group_a should be DEACTIVATED after second call "
            "that only activates group_b",
        )
        self.assertTrue(
            self.toolkit.groups["group_b"].active,
            "group_b should be ACTIVE after second call",
        )

    async def asyncTearDown(self) -> None:
        """Clean up after each test."""
        self.toolkit = None
