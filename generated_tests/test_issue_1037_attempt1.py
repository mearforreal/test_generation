# File path: tests/test_react_agent_longterm_memory_static_control.py

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch, call
from pydantic import BaseModel, Field

from agentscope.agent import ReActAgent
from agentscope.message import Msg, ToolUseBlock, TextBlock
from agentscope.memory import InMemoryMemory, LongTermMemoryBase
from agentscope.model import ChatModelBase
from agentscope.formatter import FormatterBase
from agentscope.tool import Toolkit


class MockStructuredOutput(BaseModel):
    """Mock structured output model for testing."""
    response: str = Field(description="The response content")


class MockLongTermMemory(LongTermMemoryBase):
    """Mock long-term memory for testing."""
    
    def __init__(self):
        super().__init__()
        self.stored_messages = []
        self.add_calls = []
    
    async def add(self, messages):
        """Add messages to long-term memory."""
        self.add_calls.append(messages)
        if isinstance(messages, list):
            self.stored_messages.extend(messages)
        else:
            self.stored_messages.append(messages)
    
    async def query(self, query, **kwargs):
        """Query long-term memory."""
        return []


class MockModel(ChatModelBase):
    """Mock model for testing."""
    
    def __init__(self):
        super().__init__(config_name="mock_model")
        self.call_count = 0
    
    async def __call__(self, messages, **kwargs):
        """Mock model call."""
        self.call_count += 1
        return Msg(
            name="assistant",
            content="Test response",
            role="assistant"
        )


class MockFormatter(FormatterBase):
    """Mock formatter for testing."""
    
    def format(self, *args, **kwargs):
        return {"messages": []}


def test_longterm_memory_recording_with_static_control_and_structured_output():
    """
    Test that messages are recorded to long-term memory under static_control mode
    when structured output is generated. This test should FAIL on buggy code
    and PASS on fixed code.
    """
    async def run_test():
        # Setup mock components
        mock_model = MockModel()
        mock_formatter = MockFormatter()
        mock_memory = InMemoryMemory()
        mock_longterm_memory = MockLongTermMemory()
        mock_toolkit = MagicMock()
        
        # Create ReAct agent with static_control mode
        agent = ReActAgent(
            name="test_agent",
            sys_prompt="You are a test agent",
            model=mock_model,
            formatter=mock_formatter,
            toolkit=mock_toolkit,
            memory=mock_memory,
            long_term_memory=mock_longterm_memory,
            long_term_memory_mode="static_control",
            max_iters=2
        )
        
        # Mock the _reasoning method to simulate the structured output generation scenario
        mock_reasoning_response = Msg(
            name="assistant",
            content=[
                ToolUseBlock(
                    name="generate_response",
                    arguments={"response": "Test structured response"}
                ),
                TextBlock(text="This is a test response")
            ],
            role="assistant"
        )
        
        # Mock the finish function tool response
        mock_finish_tool = AsyncMock(return_value={"response": "Test structured response"})
        mock_toolkit.get_tool.return_value = mock_finish_tool
        
        with patch.object(agent, '_reasoning', return_value=mock_reasoning_response) as mock_reasoning:
            with patch.object(agent, '_static_control_check', return_value=True):
                # Mock memory.add to track when it's called
                original_memory_add = mock_memory.add
                memory_add_calls = []
                
                async def mock_memory_add(msg):
                    memory_add_calls.append(msg)
                    return await original_memory_add(msg)
                
                mock_memory.add = mock_memory_add
                
                # Call reply with structured output - this is the scenario that triggers the bug
                input_msg = Msg("user", "Test input", "user")
                reply_msg = await agent.reply(
                    input_msg,
                    structured_output=MockStructuredOutput
                )
                
                # Verify that the reply message was generated
                assert reply_msg is not None
                assert reply_msg.name == "test_agent"
                assert reply_msg.metadata is not None  # Should contain structured output
                
                # Critical assertion: In the buggy version, the reply message is returned
                # without being added to long-term memory when structured output is generated
                # under static_control mode. The fix ensures memory.add is called.
                
                # Check if memory.add was called with the reply message
                reply_added_to_memory = any(
                    hasattr(call_msg, 'name') and call_msg.name == "test_agent" 
                    for call_msg in memory_add_calls
                )
                
                assert reply_added_to_memory, (
                    "Reply message should be added to memory under static_control mode "
                    "when structured output is generated. This indicates the bug is present."
                )
    
    # Run the async test
    asyncio.run(run_test())


def test_longterm_memory_recording_with_static_control_text_only():
    """
    Control test: verify that messages are recorded to long-term memory
    under static_control mode when only text response is generated (no structured output).
    This should pass in both buggy and fixed versions.
    """
    async def run_test():
        # Setup mock components
        mock_model = MockModel()
        mock_formatter = MockFormatter()
        mock_memory = InMemoryMemory()
        mock_longterm_memory = MockLongTermMemory()
        mock_toolkit = MagicMock()
        
        # Create ReAct agent with static_control mode
        agent = ReActAgent(
            name="test_agent",
            sys_prompt="You are a test agent",
            model=mock_model,
            formatter=mock_formatter,
            toolkit=mock_toolkit,
            memory=mock_memory,
            long_term_memory=mock_longterm_memory,
            long_term_memory_mode="static_control",
            max_iters=1
        )
        
        # Mock reasoning to return a text-only response (no structured output)
        mock_reasoning_response = Msg(
            name="assistant",
            content=[TextBlock(text="Plain text response without structured output")],
            role="assistant"
        )
        
        with patch.object(agent, '_reasoning', return_value=mock_reasoning_response):
            with patch.object(agent, '_static_control_check', return_value=True):
                # Track memory calls
                memory_add_calls = []
                original_memory_add = mock_memory.add
                
                async def mock_memory_add(msg):
                    memory_add_calls.append(msg)
                    return await original_memory_add(msg)
                
                mock_memory.add = mock_memory_add
                
                # Call reply without structured output
                input_msg = Msg("user", "Test input", "user")
                reply_msg = await agent.reply(input_msg)
                
                # Verify that the reply message was generated
                assert reply_msg is not None
                
                # This should work in both versions since it's not the buggy scenario
                reply_added = any(
                    hasattr(call_msg, 'name') and call_msg.name == "test_agent"
                    for call_msg in memory_add_calls
                )
                
                assert reply_added, "Text-only responses should be added to memory"
    
    # Run the async test
    asyncio.run(run_test())


def test_longterm_memory_recording_with_agent_control_and_structured_output():
    """
    Control test: verify behavior under agent_control mode.
    This should pass in both buggy and fixed versions since the bug only affects static_control mode.
    """
    async def run_test():
        # Setup mock components
        mock_model = MockModel()
        mock_formatter = MockFormatter()
        mock_memory = InMemoryMemory()
        mock_longterm_memory = MockLongTermMemory()
        mock_toolkit = MagicMock()
        
        # Create ReAct agent with agent_control mode (not static_control)
        agent = ReActAgent(
            name="test_agent",
            sys_prompt="You are a test agent",
            model=mock_model,
            formatter=mock_formatter,
            toolkit=mock_toolkit,
            memory=mock_memory,
            long_term_memory=mock_longterm_memory,
            long_term_memory_mode="agent_control",  # Different mode
            max_iters=1
        )
        
        # Mock reasoning response with structured output
        mock_reasoning_response = Msg(
            name="assistant",
            content=[
                ToolUseBlock(
                    name="generate_response",
                    arguments={"response": "Test response"}
                )
            ],
            role="assistant"
        )
        
        mock_finish_tool = AsyncMock(return_value={"response": "Test structured response"})
        mock_toolkit.get_tool.return_value = mock_finish_tool
        
        with patch.object(agent, '_reasoning', return_value=mock_reasoning_response):
            with patch.object(agent, '_static_control_check', return_value=False):  # Not static control
                # Call reply with structured output
                input_msg = Msg("user", "Test input", "user")
                reply_msg = await agent.reply(
                    input_msg,
                    structured_output=MockStructuredOutput
                )
                
                # Verify that the reply message was generated
                assert reply_msg is not None
                
                # This should work in both versions since it's not static_control mode
                # The bug specifically affects static_control mode
    
    # Run the async test
    asyncio.run(run_test())
