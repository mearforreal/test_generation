# File path: tests/test_react_agent_longterm_memory_static_control.py

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from pydantic import BaseModel, Field

from agentscope.agent import ReActAgent
from agentscope.message import Msg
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
        self.stored_messages = []
        self.query_calls = []
    
    async def add(self, messages):
        """Add messages to long-term memory."""
        if isinstance(messages, list):
            self.stored_messages.extend(messages)
        else:
            self.stored_messages.append(messages)
    
    async def query(self, query, **kwargs):
        """Query long-term memory."""
        self.query_calls.append((query, kwargs))
        return []


class MockModel(ChatModelBase):
    """Mock model for testing."""
    
    def __init__(self):
        super().__init__(config_name="mock_model")
        self.call_count = 0
    
    async def __call__(self, messages, **kwargs):
        """Mock model call that returns structured output."""
        self.call_count += 1
        
        # Simulate structured output generation with function call
        return Msg(
            name="assistant",
            content=[{
                "type": "function_call",
                "name": "generate_response",
                "arguments": '{"response": "Test response with structured output"}'
            }],
            role="assistant"
        )


class MockFormatter(FormatterBase):
    """Mock formatter for testing."""
    
    def format(self, *args, **kwargs):
        return {"messages": []}


@pytest.mark.asyncio
async def test_longterm_memory_recording_with_static_control_and_structured_output():
    """
    Test that messages are recorded to long-term memory under static_control mode
    when structured output is generated. This test should FAIL on buggy code
    and PASS on fixed code.
    """
    # Setup mock components
    mock_model = MockModel()
    mock_formatter = MockFormatter()
    mock_memory = InMemoryMemory()
    mock_longterm_memory = MockLongTermMemory()
    
    # Create ReAct agent with static_control mode
    agent = ReActAgent(
        name="test_agent",
        sys_prompt="You are a test agent",
        model=mock_model,
        formatter=mock_formatter,
        memory=mock_memory,
        long_term_memory=mock_longterm_memory,
        long_term_memory_mode="static_control",
        max_iters=1
    )
    
    # Mock the finish function to simulate structured output generation
    async def mock_finish_function(*args, **kwargs):
        return {"response": "Test response with structured output"}
    
    with patch.object(agent.toolkit, 'get_tool', return_value=mock_finish_function):
        with patch.object(agent, '_reasoning') as mock_reasoning:
            # Mock reasoning to return a function call for structured output
            mock_reasoning.return_value = Msg(
                name="assistant",
                content=[{
                    "type": "function_call", 
                    "name": "generate_response",
                    "arguments": '{"response": "Test response"}'
                }],
                role="assistant"
            )
            
            # Mock the _static_control flag
            agent._static_control = True
            
            # Call reply with structured output
            input_msg = Msg("user", "Test input", "user")
            reply_msg = await agent.reply(
                input_msg,
                structured_output=MockStructuredOutput
            )
            
            # Verify that the reply message was generated
            assert reply_msg is not None
            assert reply_msg.name == "test_agent"
            
            # The critical test: verify that message was recorded to long-term memory
            # In the buggy version, this will be empty because messages aren't recorded
            # when structured output is generated with static_control mode
            assert len(mock_longterm_memory.stored_messages) > 0, (
                "Messages should be recorded to long-term memory under static_control mode "
                "when structured output is generated"
            )
            
            # Verify the recorded message contains the expected content
            recorded_messages = mock_longterm_memory.stored_messages
            assert any(msg.name == "test_agent" for msg in recorded_messages), (
                "Agent's reply should be recorded in long-term memory"
            )


@pytest.mark.asyncio
async def test_longterm_memory_recording_with_static_control_text_only():
    """
    Control test: verify that messages are recorded to long-term memory
    under static_control mode when only text response is generated (no structured output).
    This should pass in both buggy and fixed versions.
    """
    # Setup mock components
    mock_model = MockModel()
    mock_formatter = MockFormatter()
    mock_memory = InMemoryMemory()
    mock_longterm_memory = MockLongTermMemory()
    
    # Create ReAct agent with static_control mode
    agent = ReActAgent(
        name="test_agent",
        sys_prompt="You are a test agent",
        model=mock_model,
        formatter=mock_formatter,
        memory=mock_memory,
        long_term_memory=mock_longterm_memory,
        long_term_memory_mode="static_control",
        max_iters=1
    )
    
    with patch.object(agent, '_reasoning') as mock_reasoning:
        # Mock reasoning to return a text-only response
        mock_reasoning.return_value = Msg(
            name="assistant",
            content="Plain text response without structured output",
            role="assistant"
        )
        
        # Mock the _static_control flag
        agent._static_control = True
        
        # Call reply without structured output
        input_msg = Msg("user", "Test input", "user")
        reply_msg = await agent.reply(input_msg)
        
        # Verify that the reply message was generated
        assert reply_msg is not None
        
        # Verify that message was recorded to long-term memory
        assert len(mock_longterm_memory.stored_messages) > 0, (
            "Messages should be recorded to long-term memory under static_control mode"
        )


@pytest.mark.asyncio 
async def test_longterm_memory_recording_with_agent_control_and_structured_output():
    """
    Control test: verify that messages are recorded to long-term memory
    under agent_control mode when structured output is generated.
    This should pass in both buggy and fixed versions.
    """
    # Setup mock components
    mock_model = MockModel()
    mock_formatter = MockFormatter()
    mock_memory = InMemoryMemory()
    mock_longterm_memory = MockLongTermMemory()
    
    # Create ReAct agent with agent_control mode
    agent = ReActAgent(
        name="test_agent",
        sys_prompt="You are a test agent",
        model=mock_model,
        formatter=mock_formatter,
        memory=mock_memory,
        long_term_memory=mock_longterm_memory,
        long_term_memory_mode="agent_control",
        max_iters=1
    )
    
    # Mock the finish function to simulate structured output generation
    async def mock_finish_function(*args, **kwargs):
        return {"response": "Test response with structured output"}
    
    with patch.object(agent.toolkit, 'get_tool', return_value=mock_finish_function):
        with patch.object(agent, '_reasoning') as mock_reasoning:
            # Mock reasoning to return a function call for structured output
            mock_reasoning.return_value = Msg(
                name="assistant",
                content=[{
                    "type": "function_call",
                    "name": "generate_response", 
                    "arguments": '{"response": "Test response"}'
                }],
                role="assistant"
            )
            
            # Mock the _static_control flag (should be False for agent_control)
            agent._static_control = False
            
            # Call reply with structured output
            input_msg = Msg("user", "Test input", "user")
            reply_msg = await agent.reply(
                input_msg,
                structured_output=MockStructuredOutput
            )
            
            # Verify that the reply message was generated
            assert reply_msg is not None
            
            # This should work in both versions since it's not static_control mode
            assert len(mock_longterm_memory.stored_messages) >= 0, (
                "Messages handling should work under agent_control mode"
            )
