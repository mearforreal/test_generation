# tests/test_toolkit_tool_group_deactivation_regression.py
# -*- coding: utf-8 -*-
"""Regression test for GitHub issue #959 - reset_equipped_tools failing to deactivate tool groups."""

from unittest import IsolatedAsyncioTestCase
from agentscope.message import ToolUseBlock, TextBlock
from agentscope.tool import ToolResponse, Toolkit


def test_tool_function() -> ToolResponse:
    """A test tool function."""
    return ToolResponse(
        content=[
            TextBlock(
                type="text",
                text="test_response",
            ),
        ],
    )


class TestToolGroupDeactivationRegression(IsolatedAsyncioTestCase):
    """Regression test for tool group deactivation bug in reset_equipped_tools."""

    async def asyncSetUp(self) -> None:
        """Set up the test environment."""
        self.toolkit = Toolkit()
        
        # Register the meta tool
        self.toolkit.register_tool_function(self.toolkit.reset_equipped_tools)
        
        # Create a tool group and register a function
        self.toolkit.create_tool_group(
            "test_group",
            "A test tool group",
            notes="Test notes"
        )
        self.toolkit.register_tool_function(
            test_tool_function,
            group_name="test_group"
        )

    async def test_tool_group_deactivation_on_second_call(self) -> None:
        """Test that tool groups are properly deactivated when reset_equipped_tools is called multiple times.
        
        This test reproduces the bug where calling reset_equipped_tools a second time
        would not properly deactivate previously activated tool groups.
        """
        # First call - activate the tool group
        await self.toolkit.call_tool_function(
            ToolUseBlock(
                type="tool_use",
                id="call_1",
                name="reset_equipped_tools",
                input={"test_group": True},
            ),
        )
        
        # Verify the tool group is active (tool function should be available)
        schemas = self.toolkit.get_json_schemas()
        tool_names = [schema["function"]["name"] for schema in schemas]
        self.assertIn("test_tool_function", tool_names, "Tool should be available after activation")
        
        # Second call - do not mention the tool group (should deactivate it)
        await self.toolkit.call_tool_function(
            ToolUseBlock(
                type="tool_use",
                id="call_2", 
                name="reset_equipped_tools",
                input={},  # Empty input should deactivate all groups
            ),
        )
        
        # Verify the tool group is deactivated (tool function should NOT be available)
        schemas = self.toolkit.get_json_schemas()
        tool_names = [schema["function"]["name"] for schema in schemas]
        self.assertNotIn("test_tool_function", tool_names, 
                        "Tool should not be available after deactivation")
        
        # Try to call the deactivated tool function - should get an error
        result = await self.toolkit.call_tool_function(
            ToolUseBlock(
                type="tool_use",
                id="call_3",
                name="test_tool_function",
                input={},
            ),
        )
        
        # Verify we get the expected error message
        async for chunk in result:
            error_text = chunk.content[0]["text"]
            self.assertIn("FunctionInactiveError", error_text)
            self.assertIn("inactive group 'test_group'", error_text)
            self.assertIn("reset_equipped_tools", error_text)

    async def test_absolute_state_setting_behavior(self) -> None:
        """Test that reset_equipped_tools sets absolute final state, not incremental changes."""
        # Create two tool groups
        self.toolkit.create_tool_group("group_a", "Group A")
        self.toolkit.create_tool_group("group_b", "Group B")
        
        # First call - activate both groups
        await self.toolkit.call_tool_function(
            ToolUseBlock(
                type="tool_use",
                id="call_1",
                name="reset_equipped_tools",
                input={"test_group": True, "group_a": True, "group_b": True},
            ),
        )
        
        # Verify all groups are active
        self.assertTrue(self.toolkit.groups["test_group"].active)
        self.assertTrue(self.toolkit.groups["group_a"].active)
        self.assertTrue(self.toolkit.groups["group_b"].active)
        
        # Second call - only activate group_a (should deactivate test_group and group_b)
        await self.toolkit.call_tool_function(
            ToolUseBlock(
                type="tool_use",
                id="call_2",
                name="reset_equipped_tools",
                input={"group_a": True},
            ),
        )
        
        # Verify only group_a is active, others should be deactivated
        self.assertFalse(self.toolkit.groups["test_group"].active, 
                        "test_group should be deactivated when not specified")
        self.assertTrue(self.toolkit.groups["group_a"].active)
        self.assertFalse(self.toolkit.groups["group_b"].active,
                        "group_b should be deactivated when not specified")

    async def asyncTearDown(self) -> None:
        """Clean up after each test."""
        self.toolkit = None
