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
        # Don't pass config_name to parent - it doesn't accept it
        super().__init__()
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
        mock_toolkit = Toolkit()
        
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
        
        # Track calls to memory.add to detect the bug
        memory_add_calls = []
        original_memory_add = mock_memory.add
        
        async def track_memory_add(msg):
            memory_add_calls.append(msg)
            return await original_memory_add(msg)
        
        mock_memory.add = track_memory_add
        
        # Mock the _reasoning method to return a structured output scenario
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
        
        # Mock the finish function (generate_response tool)
        def mock_generate_response(**kwargs):
            return {"response": "Test structured response"}
        
        # Register the mock tool
        mock_toolkit.register_tool(
            func=mock_generate_response,
            name="generate_response"
        )
        
        with patch.object(agent, '_reasoning', return_value=mock_reasoning_response):
            with patch.object(agent, '_static_control_check', return_value=True):
                # Mock _summarizing in case max_iters is reached
                mock_summary = Msg(
                    name="test_agent", 
                    content="Summary response", 
                    role="assistant"
                )
                with patch.object(agent, '_summarizing', return_value=mock_summary):
                    # Call reply with structured output - this triggers the bug scenario
                    input_msg = Msg("user", "Test input", "user")
                    reply_msg = await agent.reply(
                        input_msg,
                        structured_output=MockStructuredOutput
                    )
                    
                    # Verify that the reply message was generated
                    assert reply_msg is not None
                    assert reply_msg.name == "test_agent"
                    
                    # Critical assertion: Check if the reply message was added to memory
                    # In the buggy version, when structured output is generated under static_control,
                    # the message is returned without being added to memory
                    reply_added_to_memory = any(
                        hasattr(msg, 'name') and msg.name == "test_agent" and msg.content is not None
                        for msg in memory_add_calls
                    )
                    
                    # This assertion should FAIL on buggy code (no memory.add call)
                    # and PASS on fixed code (memory.add is called)
                    assert reply_added_to_memory, (
                        "Reply message should be added to memory under static_control mode "
                        "when structured output is generated. Bug: message returned without recording to memory."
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
        mock_toolkit = Toolkit()
        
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
        
        # Track memory calls
        memory_add_calls = []
        original_memory_add = mock_memory.add
        
        async def track_memory_add(msg):
            memory_add_calls.append(msg)
            return await original_memory_add(msg)
        
        mock_memory.add = track_memory_add
        
        # Mock reasoning to return a text-only response (no structured output)
        mock_reasoning_response = Msg(
            name="assistant",
            content=[TextBlock(text="Plain text response without structured output")],
            role="assistant"
        )
        
        with patch.object(agent, '_reasoning', return_value=mock_reasoning_response):
            with patch.object(agent, '_static_control_check', return_value=True):
                # Call reply without structured output
                input_msg = Msg("user", "Test input", "user")
                reply_msg = await agent.reply(input_msg)
                
                # Verify that the reply message was generated
                assert reply_msg is not None
                
                # This should work in both versions since it's not the buggy scenario
                reply_added = any(
                    hasattr(msg, 'name') and msg.name == "assistant"
                    for msg in memory_add_calls
                )
                
                assert reply_added, "Text-only responses should be added to memory"
    
    # Run the async test
    asyncio.run(run_test())
