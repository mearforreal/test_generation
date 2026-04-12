# tests/test_mem0_tool_format_regression.py
# -*- coding: utf-8 -*-
"""Regression test for GitHub issue #923: tool_results format in mem0 utils."""

import pytest
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, List, Any

# Mock mem0 imports before importing the actual module
mock_base_embedder_config = MagicMock()
mock_base_llm_config = MagicMock()
mock_embedding_base = MagicMock()
mock_llm_base = MagicMock()

with patch.dict('sys.modules', {
    'mem0': MagicMock(),
    'mem0.configs': MagicMock(),
    'mem0.configs.embeddings': MagicMock(),
    'mem0.configs.embeddings.base': MagicMock(),
    'mem0.configs.llms': MagicMock(),
    'mem0.configs.llms.base': MagicMock(),
    'mem0.embeddings': MagicMock(),
    'mem0.embeddings.base': MagicMock(),
    'mem0.llms': MagicMock(),
    'mem0.llms.base': MagicMock(),
}):
    with patch('agentscope.memory._mem0_utils.BaseEmbedderConfig', mock_base_embedder_config):
        with patch('agentscope.memory._mem0_utils.BaseLlmConfig', mock_base_llm_config):
            with patch('agentscope.memory._mem0_utils.EmbeddingBase', mock_embedding_base):
                with patch('agentscope.memory._mem0_utils.LLMBase', mock_llm_base):
                    from agentscope.memory._mem0_utils import AgentScopeLLM
                    from agentscope.model import ChatModelBase, ChatResponse


class TestMem0ToolFormatRegression:
    """Test cases for mem0 tool results format bug."""

    def setup_method(self):
        """Set up test fixtures."""
        self.mock_model = Mock(spec=ChatModelBase)
        self.mock_config = Mock()
        self.mock_config.model = self.mock_model
        
    def test_parse_response_with_tools_returns_dict(self):
        """Test that _parse_response returns dict format when has_tool=True.
        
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
        
        # Test the _parse_response method directly (this method exists in fixed version)
        if hasattr(llm, '_parse_response'):
            result = llm._parse_response(mock_response, has_tool=True)
            
            # The fixed version should return a dict with content and tool_calls
            assert isinstance(result, dict), "Result should be dict when tools are present"
            assert "content" in result, "Result should have 'content' key"
            assert "tool_calls" in result, "Result should have 'tool_calls' key"
            assert result["content"] == "I'll help you with that task."
            assert len(result["tool_calls"]) == 1
            assert result["tool_calls"][0]["name"] == "search_memory"
            assert result["tool_calls"][0]["arguments"] == {"query": "user preferences"}
        else:
            # Buggy version doesn't have _parse_response method
            pytest.fail("_parse_response method not found - this indicates the buggy version")

    def test_parse_response_without_tools_returns_string(self):
        """Test that _parse_response returns string when has_tool=False."""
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
        
        # Test the _parse_response method directly
        if hasattr(llm, '_parse_response'):
            result = llm._parse_response(mock_response, has_tool=False)
            
            # Should return string when no tools
            assert isinstance(result, str), "Result should be string when no tools"
            assert result == "Here is my response without tools."
        else:
            # Buggy version doesn't have _parse_response method
            pytest.fail("_parse_response method not found - this indicates the buggy version")

    def test_parse_response_with_mixed_content_blocks(self):
        """Test handling of mixed content blocks including thinking blocks."""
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
        
        if hasattr(llm, '_parse_response'):
            result = llm._parse_response(mock_response, has_tool=True)
            
            # Verify proper format for mem0 compatibility
            assert isinstance(result, dict)
            assert "content" in result and "tool_calls" in result
            expected_content = "[Thinking: Let me think about this]\nBased on my analysis"
            assert result["content"] == expected_content
            assert len(result["tool_calls"]) == 1
            assert result["tool_calls"][0]["name"] == "graph_search"
            assert result["tool_calls"][0]["arguments"] == {"entity": "user", "relation": "prefers"}
        else:
            # Buggy version doesn't have _parse_response method
            pytest.fail("_parse_response method not found - this indicates the buggy version")

    def test_parse_response_empty_content_with_tools(self):
        """Test empty response handling when tools are present."""
        # Setup
        llm = AgentScopeLLM(config=self.mock_config)
        
        # Mock empty response
        mock_response = Mock(spec=ChatResponse)
        mock_response.content = []
        
        if hasattr(llm, '_parse_response'):
            result = llm._parse_response(mock_response, has_tool=True)
            
            # Fixed version should return proper dict structure even when empty
            assert isinstance(result, dict), "Empty result should be dict when tools present"
            assert result["content"] == ""
            assert result["tool_calls"] == []
        else:
            # Buggy version doesn't have _parse_response method
            pytest.fail("_parse_response method not found - this indicates the buggy version")

    def test_parse_response_only_tool_calls_no_text(self):
        """Test response with only tool calls and no text content."""
        # Setup
        llm = AgentScopeLLM(config=self.mock_config)
        
        # Mock response with only tool use blocks
        mock_response = Mock(spec=ChatResponse)
        mock_response.content = [
            {
                "type": "tool_use",
                "name": "memory_search", 
                "input": {"query": "user data"}
            },
            {
                "type": "tool_use",
                "name": "graph_query",
                "input": {"entity": "user123"}
            }
        ]
        
        if hasattr(llm, '_parse_response'):
            result = llm._parse_response(mock_response, has_tool=True)
            
            # Should handle multiple tool calls properly
            assert isinstance(result, dict)
            assert result["content"] == ""  # No text content
            assert len(result["tool_calls"]) == 2
            assert result["tool_calls"][0]["name"] == "memory_search"
            assert result["tool_calls"][0]["arguments"] == {"query": "user data"}
            assert result["tool_calls"][1]["name"] == "graph_query"
            assert result["tool_calls"][1]["arguments"] == {"entity": "user123"}
        else:
            # Buggy version doesn't have _parse_response method
            pytest.fail("_parse_response method not found - this indicates the buggy version")
