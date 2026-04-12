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
        # Mock the base classes but don't override the actual AgentScopeLLM methods
        mock_base_llm_config = MagicMock()
        mock_llm_base_class = MagicMock()
        
        # Import after setting up mocks
        sys.modules['mem0.configs.llms.base'].BaseLlmConfig = mock_base_llm_config
        sys.modules['mem0.llms.base'].LLMBase = mock_llm_base_class
        
        from agentscope.memory._mem0_utils import AgentScopeLLM
        from agentscope.model import ChatModelBase
        
        # Create mock model and config
        mock_model = Mock(spec=ChatModelBase)
        mock_config = Mock()
        mock_config.model = mock_model
        
        # Create AgentScopeLLM instance
        llm = AgentScopeLLM(config=mock_config)
        
        # Test that _parse_response method exists (added in the fix)
        # In buggy version, this method doesn't exist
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
        # Mock the base classes
        mock_base_llm_config = MagicMock()
        mock_llm_base_class = MagicMock()
        
        # Import after setting up mocks
        sys.modules['mem0.configs.llms.base'].BaseLlmConfig = mock_base_llm_config
        sys.modules['mem0.llms.base'].LLMBase = mock_llm_base_class
        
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
        # Mock the base classes
        mock_base_llm_config = MagicMock()
        mock_llm_base_class = MagicMock()
        
        # Import after setting up mocks
        sys.modules['mem0.configs.llms.base'].BaseLlmConfig = mock_base_llm_config
        sys.modules['mem0.llms.base'].LLMBase = mock_llm_base_class
        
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


def test_mem0_long_term_memory_format_relations_method():
    """Test that _format_relations method exists in Mem0LongTermMemory.
    
    This method was added in the fix to properly handle graph store relations.
    """
    # Mock all mem0 dependencies
    with patch.dict('sys.modules', {
        'mem0': MagicMock(),
        'mem0.configs': MagicMock(),
        'mem0.configs.base': MagicMock(),
        'mem0.vector_stores': MagicMock(),
        'mem0.vector_stores.configs': MagicMock(),
    }):
        from agentscope.memory._mem0_long_term_memory import Mem0LongTermMemory
        from agentscope.model import ChatModelBase
        from agentscope.embedding import EmbeddingModelBase
        
        # Create mock dependencies
        mock_model = Mock(spec=ChatModelBase)
        mock_embedding = Mock(spec=EmbeddingModelBase)
        
        # Create Mem0LongTermMemory instance
        with patch('agentscope.memory._mem0_long_term_memory.Memory') as mock_memory_class:
            mock_memory_class.return_value = MagicMock()
            
            memory = Mem0LongTermMemory(
                agent_name="test_agent",
                user_name="test_user", 
                model=mock_model,
                embedding_model=mock_embedding
            )
            
            # Test that _format_relations method exists (added in the fix)
            assert hasattr(memory, '_format_relations'), \
                "Fixed version should have _format_relations method"


def test_mem0_long_term_memory_format_relations_functionality():
    """Test that _format_relations properly formats relation data.
    
    This tests the specific formatting added to handle graph store relations.
    """
    # Mock all mem0 dependencies
    with patch.dict('sys.modules', {
        'mem0': MagicMock(),
        'mem0.configs': MagicMock(),
        'mem0.configs.base': MagicMock(),
        'mem0.vector_stores': MagicMock(),
        'mem0.vector_stores.configs': MagicMock(),
    }):
        from agentscope.memory._mem0_long_term_memory import Mem0LongTermMemory
        from agentscope.model import ChatModelBase
        from agentscope.embedding import EmbeddingModelBase
        
        # Create mock dependencies
        mock_model = Mock(spec=ChatModelBase)
        mock_embedding = Mock(spec=EmbeddingModelBase)
        
        # Create Mem0LongTermMemory instance
        with patch('agentscope.memory._mem0_long_term_memory.Memory') as mock_memory_class:
            mock_memory_class.return_value = MagicMock()
            
            memory = Mem0LongTermMemory(
                agent_name="test_agent",
                user_name="test_user", 
                model=mock_model,
                embedding_model=mock_embedding
            )
            
            # Skip test if method doesn't exist (buggy version)
            if not hasattr(memory, '_format_relations'):
                pytest.skip("_format_relations method not found - buggy version")
            
            # Test with relations data
            result_with_relations = {
                "results": [{"memory": "User likes pizza"}],
                "relations": [
                    {
                        "source": "user123",
                        "relationship": "likes", 
                        "destination": "pizza"
                    },
                    {
                        "source": "user123",
                        "relationship": "prefers",
                        "destination": "Italian food"
                    }
                ]
            }
            
            formatted = memory._format_relations(result_with_relations)
            
            # Verify proper formatting
            assert len(formatted) == 2
            assert "user123 -- likes -- pizza" in formatted
            assert "user123 -- prefers -- Italian food" in formatted
            
            # Test with no relations
            result_no_relations = {"results": [{"memory": "User likes pizza"}]}
            formatted_empty = memory._format_relations(result_no_relations)
            assert formatted_empty == []
