# tests/test_mem0_tool_format_regression.py
# -*- coding: utf-8 -*-
"""Regression test for GitHub issue #923: tool_results format in mem0 utils."""

import asyncio
import pytest
from unittest.mock import Mock, patch, AsyncMock
from typing import Dict, List, Any

from agentscope.memory._mem0_utils import AgentScopeLLM
from agentscope.model import ChatModelBase, ChatResponse
from mem0.configs.llms.base import BaseLlmConfig


class TestMem0ToolFormatRegression:
    """Test cases for mem0 tool results format bug."""

    def setup_method(self):
        """Set up test fixtures."""
        self.mock_model = Mock(spec=ChatModelBase)
        self.mock_config = Mock(spec=BaseLlmConfig)
        self.mock_config.model = self.mock_model
        
    def test_tool_response_format_with_tools_present(self):
        """Test that tool calls are properly formatted when tools are provided.
        
        This test catches the bug where tool responses were not formatted
        correctly for mem0's expected format when graph stores are used.
        """
        # Setup
        llm = AgentScopeLLM(config=self.mock_config)
        
        # Mock response with tool use blocks
        mock_response = Mock(spec=ChatResponse)
        mock_response.content = [
            {
                "type": "text",
                "text": "I'll help you with that task."
            },
            {
                "type": "tool_use", 
                "name": "search_memory",
                "input": {"query": "user preferences"}
            }
        ]
        
        # Mock the async call
        async def mock_async_call():
            return mock_response
            
        with patch.object(asyncio, 'run', return_value=mock_response):
            with patch.object(self.mock_model, '__call__', return_value=mock_response):
                result = llm.generate_response(
                    messages=[{"role": "user", "content": "test"}],
                    tools=[{"name": "search_memory", "description": "Search memory"}]
                )
        
        # The fixed version should return a dict with content and tool_calls
        # The buggy version would return a string with tool info embedded
        assert isinstance(result, dict), "Result should be dict when tools are present"
        assert "content" in result, "Result should have 'content' key"
        assert "tool_calls" in result, "Result should have 'tool_calls' key"
        assert result["content"] == "I'll help you with that task."
        assert len(result["tool_calls"]) == 1
        assert result["tool_calls"][0]["name"] == "search_memory"
        assert result["tool_calls"][0]["arguments"] == {"query": "user preferences"}

    def test_tool_response_format_without_tools(self):
        """Test that responses are strings when no tools are provided."""
        # Setup
        llm = AgentScopeLLM(config=self.mock_config)
        
        # Mock response without tool use blocks
        mock_response = Mock(spec=ChatResponse)
        mock_response.content = [
            {
                "type": "text",
                "text": "Here is my response without tools."
            }
        ]
        
        with patch.object(asyncio, 'run', return_value=mock_response):
            with patch.object(self.mock_model, '__call__', return_value=mock_response):
                result = llm.generate_response(
                    messages=[{"role": "user", "content": "test"}],
                    tools=None
                )
        
        # Should return string when no tools
        assert isinstance(result, str), "Result should be string when no tools"
        assert result == "Here is my response without tools."

    def test_empty_response_with_tools_present(self):
        """Test empty response handling when tools are present."""
        # Setup
        llm = AgentScopeLLM(config=self.mock_config)
        
        # Mock empty response
        mock_response = Mock(spec=ChatResponse)
        mock_response.content = []
        
        with patch.object(asyncio, 'run', return_value=mock_response):
            with patch.object(self.mock_model, '__call__', return_value=mock_response):
                result = llm.generate_response(
                    messages=[{"role": "user", "content": "test"}],
                    tools=[{"name": "search_memory", "description": "Search memory"}]
                )
        
        # Fixed version should return proper dict structure even when empty
        assert isinstance(result, dict), "Empty result should be dict when tools present"
        assert result["content"] == ""
        assert result["tool_calls"] == []

    def test_empty_response_without_tools(self):
        """Test empty response handling when no tools are present."""
        # Setup
        llm = AgentScopeLLM(config=self.mock_config)
        
        # Mock empty response
        mock_response = Mock(spec=ChatResponse)
        mock_response.content = []
        
        with patch.object(asyncio, 'run', return_value=mock_response):
            with patch.object(self.mock_model, '__call__', return_value=mock_response):
                result = llm.generate_response(
                    messages=[{"role": "user", "content": "test"}],
                    tools=None
                )
        
        # Should return empty string when no tools
        assert isinstance(result, str), "Empty result should be string when no tools"
        assert result == ""

    def test_mixed_content_blocks_with_tools(self):
        """Test handling of mixed content blocks when tools are present."""
        # Setup  
        llm = AgentScopeLLM(config=self.mock_config)
        
        # Mock response with mixed content types
        mock_response = Mock(spec=ChatResponse)
        mock_response.content = [
            {
                "type": "thinking",
                "thinking": "Let me think about this"
            },
            {
                "type": "text", 
                "text": "Based on my analysis"
            },
            {
                "type": "tool_use",
                "name": "graph_search", 
                "input": {"entity": "user", "relation": "prefers"}
            }
        ]
        
        with patch.object(asyncio, 'run', return_value=mock_response):
            with patch.object(self.mock_model, '__call__', return_value=mock_response):
                result = llm.generate_response(
                    messages=[{"role": "user", "content": "test"}],
                    tools=[{"name": "graph_search", "description": "Search graph"}]
                )
        
        # Verify proper format for mem0 compatibility
        assert isinstance(result, dict)
        assert "content" in result and "tool_calls" in result
        expected_content = "[Thinking: Let me think about this]\nBased on my analysis"
        assert result["content"] == expected_content
        assert len(result["tool_calls"]) == 1
        assert result["tool_calls"][0]["name"] == "graph_search"
        assert result["tool_calls"][0]["arguments"] == {"entity": "user", "relation": "prefers"}
