# tests/test_mem0_tool_format_regression.py
# -*- coding: utf-8 -*-
"""Regression test for GitHub issue #923: tool_results format in mem0 utils."""

import pytest
from unittest.mock import Mock, patch, MagicMock
import sys

def test_mem0_parse_response_method_exists():
    """Test that the _parse_response method exists in the fixed version.
    
    This is the core fix for issue #923 - the method was added to properly
    format tool results for mem0's graph store compatibility.
    """
    # Mock all mem0 dependencies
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
        # Create mock base classes
        mock_llm_base = MagicMock()
        mock_base_llm_config = MagicMock()
        
        with patch('agentscope.memory._mem0_utils.LLMBase', mock_llm_base):
            with patch('agentscope.memory._mem0_utils.BaseLlmConfig', mock_base_llm_config):
                from agentscope.memory._mem0_utils import AgentScopeLLM
                from agentscope.model import ChatModelBase, ChatResponse
                
                # Create mock model and config
                mock_model = Mock(spec=ChatModelBase)
                mock_config = Mock()
                mock_config.model = mock_model
                
                # Create AgentScopeLLM instance
                llm = AgentScopeLLM(config=mock_config)
                
                # Test that _parse_response method exists (added in the fix)
                assert hasattr(llm, '_parse_response'), \
                    "Fixed version should have _parse_response method"


def test_mem0_parse_response_tool_format():
    """Test that _parse_response formats tool calls correctly for mem0.
    
    This tests the specific bug fix where tool results need to be in dict format
    with 'content' and 'tool_calls' keys for mem0's graph store compatibility.
    """
    # Mock all mem0 dependencies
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
        # Create mock base classes
        mock_llm_base = MagicMock()
        mock_base_llm_config = MagicMock()
        
        with patch('agentscope.memory._mem0_utils.LLMBase', mock_llm_base):
            with patch('agentscope.memory._mem0_utils.BaseLlmConfig', mock_base_llm_config):
                from agentscope.memory._mem0_utils import AgentScopeLLM
                from agentscope.model import ChatModelBase, ChatResponse
                
                # Create mock model and config
                mock_model = Mock(spec=ChatModelBase)
                mock_config = Mock()
                mock_config.model = mock_model
                
                # Create AgentScopeLLM instance
                llm = AgentScopeLLM(config=mock_config)
                
                # Skip test if method doesn't exist (buggy version)
                if not hasattr(llm, '_parse_response'):
                    pytest.skip("_parse_response method not found - buggy version")
                
                # Create mock response with tool use
                mock_response = Mock(spec=ChatResponse)
                mock_response.content = [
                    {
                        "type": "text",
                        "text": "I'll search the memory for you."
                    },
                    {
                        "type": "tool_use",
                        "name": "search_memory", 
                        "input": {"query": "user preferences", "limit": 10}
                    }
                ]
                
                # Test with tools (should return dict)
                result = llm._parse_response(mock_response, has_tool=True)
                
                # Verify correct format for mem0 compatibility
                assert isinstance(result, dict), \
                    "Result should be dict when tools are present"
                assert "content" in result, \
                    "Result should have 'content' key"
                assert "tool_calls" in result, \
                    "Result should have 'tool_calls' key"
                assert result["content"] == "I'll search the memory for you."
                assert len(result["tool_calls"]) == 1
                assert result["tool_calls"][0]["name"] == "search_memory"
                assert result["tool_calls"][0]["arguments"] == {
                    "query": "user preferences", 
                    "limit": 10
                }


def test_mem0_parse_response_no_tool_format():
    """Test that _parse_response returns string when no tools are present."""
    # Mock all mem0 dependencies  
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
        # Create mock base classes
        mock_llm_base = MagicMock()
        mock_base_llm_config = MagicMock()
        
        with patch('agentscope.memory._mem0_utils.LLMBase', mock_llm_base):
            with patch('agentscope.memory._mem0_utils.BaseLlmConfig', mock_base_llm_config):
                from agentscope.memory._mem0_utils import AgentScopeLLM
                from agentscope.model import ChatModelBase, ChatResponse
                
                # Create mock model and config
                mock_model = Mock(spec=ChatModelBase) 
                mock_config = Mock()
                mock_config.model = mock_model
                
                # Create AgentScopeLLM instance
                llm = AgentScopeLLM(config=mock_config)
                
                # Skip test if method doesn't exist (buggy version)
                if not hasattr(llm, '_parse_response'):
                    pytest.skip("_parse_response method not found - buggy version")
                
                # Create mock response without tools
                mock_response = Mock(spec=ChatResponse)
                mock_response.content = [
                    {
                        "type": "text", 
                        "text": "Here is my response without any tools."
                    }
                ]
                
                # Test without tools (should return string)
                result = llm._parse_response(mock_response, has_tool=False)
                
                # Should return plain string when no tools
                assert isinstance(result, str), \
                    "Result should be string when no tools are present"
                assert result == "Here is my response without any tools."


def test_mem0_parse_response_with_thinking_blocks():
    """Test that _parse_response handles thinking blocks correctly."""
    # Mock all mem0 dependencies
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
        # Create mock base classes
        mock_llm_base = MagicMock()
        mock_base_llm_config = MagicMock()
        
        with patch('agentscope.memory._mem0_utils.LLMBase', mock_llm_base):
            with patch('agentscope.memory._mem0_utils.BaseLlmConfig', mock_base_llm_config):
                from agentscope.memory._mem0_utils import AgentScopeLLM
                from agentscope.model import ChatModelBase, ChatResponse
                
                # Create mock model and config
                mock_model = Mock(spec=ChatModelBase)
                mock_config = Mock()
                mock_config.model = mock_model
                
                # Create AgentScopeLLM instance  
                llm = AgentScopeLLM(config=mock_config)
                
                # Skip test if method doesn't exist (buggy version)
                if not hasattr(llm, '_parse_response'):
                    pytest.skip("_parse_response method not found - buggy version")
                
                # Create mock response with thinking and tool blocks
                mock_response = Mock(spec=ChatResponse)
                mock_response.content = [
                    {
                        "type": "thinking",
                        "thinking": "Let me consider the user's request"
                    },
                    {
                        "type": "text",
                        "text": "Based on my analysis"
                    },
                    {
                        "type": "tool_use", 
                        "name": "graph_query",
                        "input": {"entity": "user123", "relation": "likes"}
                    }
                ]
                
                # Test with mixed content including thinking blocks
                result = llm._parse_response(mock_response, has_tool=True)
                
                # Verify thinking blocks are included in content
                assert isinstance(result, dict)
                expected_content = "[Thinking: Let me consider the user's request]\nBased on my analysis"
                assert result["content"] == expected_content
                assert len(result["tool_calls"]) == 1
                assert result["tool_calls"][0]["name"] == "graph_query"
                assert result["tool_calls"][0]["arguments"] == {
                    "entity": "user123", 
                    "relation": "likes"
                }
