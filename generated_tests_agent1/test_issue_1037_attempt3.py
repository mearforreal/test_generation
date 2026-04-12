# tests/test_issue_1037.py
"""
Regression test for GitHub Issue #1037:
Bug: lack record to longterm memory under static control mode,
when the reply condition is met with structured output.

The bug occurs in ReActAgent.reply() when structured_output is satisfied
and the agent has text content - it returns directly without calling
memory.add(), bypassing long-term memory recording in static_control mode.
"""
import asyncio
import unittest
from unittest.mock import AsyncMock, MagicMock, patch, call
from typing import Any, Dict, List, Union

import pytest

from agentscope.agent import ReActAgent
from agentscope.memory import MemoryBase, LongTermMemoryBase
from agentscope.model import ChatModelBase
from agentscope.formatter import FormatterBase
from agentscope.message import Msg, TextBlock
from agentscope.tool import Toolkit


class MockChatModel(ChatModelBase):
    """Mock chat model for testing"""
    
    def __init__(self):
        # ChatModelBase expects different initialization parameters
        super().__init__()
        
    async def a_generate_response(self, messages, **kwargs):
        """Mock response generation that satisfies structured output"""
        response = MagicMock()
        response.text = "Test response"
        response.has_content_blocks = lambda block_type: block_type == "text"
        response.get_content_blocks = lambda block_type: [TextBlock(text="Test response")] if block_type == "text" else []
        response.metadata = None
        return response


class MockFormatter(FormatterBase):
    """Mock formatter for testing"""
    
    def format(self, *args, **kwargs):
        return "formatted message"


class MockMemory(MemoryBase):
    """Mock memory that tracks add() calls"""
    
    def __init__(self):
        super().__init__()
        self.add_calls = []
        self.messages = []
        
    async def add(self, message):
        """Track calls to add()"""
        self.add_calls.append(message)
        self.messages.append(message)
        
    def get_memory(self):
        return self.messages
        
    def delete(self, index):
        pass
        
    def clear(self):
        self.messages.clear()
        
    def size(self):
        return len(self.messages)


class MockLongTermMemory(LongTermMemoryBase):
    """Mock long-term memory for testing"""
    
    def __init__(self):
        super().__init__(config={})
        self.add_calls = []
        
    async def add(self, message):
        """Track calls to long-term memory add()"""
        self.add_calls.append(message)
        
    async def retrieve(self, query, **kwargs):
        return []


class TestReActAgentIssue1037(unittest.IsolatedAsyncioTestCase):
    """
    Regression test for Issue #1037: ReActAgent not recording to long-term 
    memory in static_control mode when structured output condition is met.
    """

    def setUp(self):
        """Set up test fixtures"""
        self.model = MockChatModel()
        self.formatter = MockFormatter()
        self.memory = MockMemory()
        self.long_term_memory = MockLongTermMemory()

    async def test_static_control_memory_recording_with_structured_output(self):
        """
        Test the core bug: In static_control mode with structured output,
        messages should be recorded to memory, but due to early
        return in the loop, memory.add() is bypassed.
        
        This test FAILS on buggy code (no memory recording) and 
        PASSES on fixed code (proper memory recording).
        """
        # Create ReActAgent with static_control mode for long-term memory
        agent = ReActAgent(
            name="test_agent",
            sys_prompt="You are a test agent",
            model=self.model,
            formatter=self.formatter,
            memory=self.memory,
            long_term_memory=self.long_term_memory,
            long_term_memory_mode="static_control",  # Key: static_control mode
            max_iters=1  # Limit iterations for test
        )
        
        # Mock the _check_structured_output_finish to simulate satisfied structured output
        with patch.object(agent, '_check_structured_output_finish') as mock_check_finish:
            
            # Configure mock to simulate the bug scenario:
            # Structured output check returns satisfied condition with some data
            mock_check_finish.return_value = (True, {"result": "structured_output_data"})
            
            # Clear memory call tracking
            self.memory.add_calls.clear()
            self.long_term_memory.add_calls.clear()
            
            # Create test message and call reply with structured output
            test_msg = Msg(name="user", content="Test message", role="user")
            
            # This is the key test: reply() with structured output in static_control mode
            # The bug causes memory.add() to be skipped due to early return
            result = await agent.reply(
                message=test_msg,
                structured_output_model=dict  # Enable structured output
            )
            
            # The bug assertion: In buggy code, memory.add() is never called
            # because the loop uses 'return' instead of 'break', bypassing
            # the post-loop memory recording logic.
            
            # This assertion FAILS on buggy code (0 calls) and PASSES on fixed code (1+ calls)
            memory_calls = len(self.memory.add_calls)
            self.assertGreater(
                memory_calls, 0,
                f"Bug detected: ReActAgent.reply() should record messages to memory "
                f"in static_control mode with structured output, but got {memory_calls} "
                f"memory.add() calls. This indicates the early return bug is present."
            )
            
            # Verify the result is properly structured
            self.assertIsNotNone(result, "Reply should return a message")
            self.assertEqual(result.name, "test_agent", "Reply should have correct agent name")
            
    async def test_memory_recording_flow_with_text_content(self):
        """
        Test the specific scenario where structured output is satisfied
        AND the reasoning message has text content - this is the exact
        condition that triggers the bug.
        """
        agent = ReActAgent(
            name="test_agent2", 
            sys_prompt="Test agent 2",
            model=self.model,
            formatter=self.formatter,
            memory=self.memory,
            long_term_memory=self.long_term_memory,
            long_term_memory_mode="static_control",
            max_iters=1
        )
        
        # Test the scenario that triggers the bug
        with patch.object(agent, '_reasoning') as mock_reasoning, \
             patch.object(agent, '_check_structured_output_finish') as mock_check_finish:
            
            # Setup: Create a reasoning message with text content
            reasoning_msg = Msg(
                name="test_agent2",
                content=[TextBlock(text="This is a reasoning response")],
                role="assistant"
            )
            mock_reasoning.return_value = reasoning_msg
            
            # Structured output is satisfied
            mock_check_finish.return_value = (True, {"data": "test_output"})
            
            # Clear tracking
            self.memory.add_calls.clear()
            
            # Execute the problematic path
            test_msg = Msg(name="user", content="Test input", role="user") 
            result = await agent.reply(
                message=test_msg,
                structured_output_model=dict
            )
            
            # Core assertion: This MUST fail on buggy code, pass on fixed code
            self.assertGreater(
                len(self.memory.add_calls), 0,
                "REGRESSION BUG: Memory recording bypassed in static_control mode "
                "with structured output. The fix should ensure memory.add() is called "
                "even when structured output conditions are satisfied and the message "
                "has text content."
            )
            
            # Additional verification: the reply message should have the structured output metadata
            self.assertIsNotNone(result.metadata, "Result should have structured output metadata")
            self.assertEqual(result.metadata, {"data": "test_output"}, "Metadata should match structured output")


if __name__ == '__main__':
    unittest.main()
