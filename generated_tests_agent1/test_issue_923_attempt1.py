# tests/test_mem0_utils_tool_results_format.py

import pytest
import sys
import os
from unittest.mock import MagicMock, patch


def test_agentscope_llm_parse_response_method_exists():
    """Test that _parse_response method exists in the fixed version."""
    # Add src to path to import the module
    src_path = os.path.join(os.path.dirname(__file__), '..', 'src')
    if src_path not in sys.path:
        sys.path.insert(0, src_path)
    
    # Mock the mem0 dependencies before importing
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
        class MockBaseLlmConfig:
            def __init__(self, **kwargs):
                self.model = kwargs.get('model')
        
        class MockLLMBase:
            def __init__(self, config=None):
                self.config = config
        
        class MockChatModelBase:
            pass
            
        class MockChatResponse:
            def __init__(self, content=None):
                self.content = content or []
        
        # Patch the base classes
        sys.modules['mem0.configs.llms.base'].BaseLlmConfig = MockBaseLlmConfig
        sys.modules['mem0.llms.base'].LLMBase = MockLLMBase
        
        # Mock agentscope imports
        with patch.dict('sys.modules', {
            'agentscope.embedding': MagicMock(),
            'agentscope.model': MagicMock(),
        }):
            sys.modules['agentscope.model'].ChatModelBase = MockChatModelBase
            sys.modules['agentscope.model'].ChatResponse = MockChatResponse
            sys.modules['agentscope.embedding'].EmbeddingModelBase = object
            
            try:
                from agentscope.memory._mem0_utils import AgentScopeLLM
                
                # Create instance
                mock_model = MagicMock(spec=MockChatModelBase)
                config = MockBaseLlmConfig(model=mock_model)
                llm = AgentScopeLLM(config)
                
                # In the buggy version, _parse_response method doesn't exist
                # In the fixed version, it does exist
                assert hasattr(llm, '_parse_response'), "AgentScopeLLM should have _parse_response method in fixed version"
                
            except ImportError as e:
                pytest.skip(f"Could not import AgentScopeLLM: {e}")


def test_parse_response_returns_dict_with_tools():
    """Test that _parse_response returns dict format when has_tool=True."""
    src_path = os.path.join(os.path.dirname(__file__), '..', 'src')
    if src_path not in sys.path:
        sys.path.insert(0, src_path)
    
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
        class MockBaseLlmConfig:
            def __init__(self, **kwargs):
                self.model = kwargs.get('model')
        
        class MockLLMBase:
            def __init__(self, config=None):
                self.config = config
        
        class MockChatModelBase:
            pass
            
        class MockChatResponse:
            def __init__(self, content=None):
                self.content = content or []
        
        sys.modules['mem0.configs.llms.base'].BaseLlmConfig = MockBaseLlmConfig
        sys.modules['mem0.llms.base'].LLMBase = MockLLMBase
        
        with patch.dict('sys.modules', {
            'agentscope.embedding': MagicMock(),
            'agentscope.model': MagicMock(),
        }):
            sys.modules['agentscope.model'].ChatModelBase = MockChatModelBase
            sys.modules['agentscope.model'].ChatResponse = MockChatResponse
            sys.modules['agentscope.embedding'].EmbeddingModelBase = object
            
            try:
                from agentscope.memory._mem0_utils import AgentScopeLLM
                
                mock_model = MagicMock(spec=MockChatModelBase)
                config = MockBaseLlmConfig(model=mock_model)
                llm = AgentScopeLLM(config)
                
                if not hasattr(llm, '_parse_response'):
                    pytest.fail("_parse_response method missing - this is the buggy version")
                
                # Test with tool use block
                response = MockChatResponse(content=[
                    {"type": "text", "text": "I'll search for that"},
                    {
                        "type": "tool_use", 
                        "name": "search_memory",
                        "input": {"query": "user preferences"}
                    }
                ])
                
                result = llm._parse_response(response, has_tool=True)
                
                # In fixed version, should return dict with 'content' and 'tool_calls'
                assert isinstance(result, dict), "With tools, _parse_response should return dict, not string"
                assert "content" in result, "Result dict should have 'content' key"
                assert "tool_calls" in result, "Result dict should have 'tool_calls' key"
                
                # Tool calls should be list of dicts with 'name' and 'arguments'
                assert isinstance(result["tool_calls"], list), "tool_calls should be a list"
                assert len(result["tool_calls"]) == 1, "Should have one tool call"
                
                tool_call = result["tool_calls"][0]
                assert isinstance(tool_call, dict), "Each tool call should be a dict"
                assert "name" in tool_call, "Tool call should have 'name' key"
                assert "arguments" in tool_call, "Tool call should have 'arguments' key"
                assert tool_call["name"] == "search_memory", "Tool name should be preserved"
                assert tool_call["arguments"] == {"query": "user preferences"}, "Tool arguments should be preserved"
                
            except ImportError as e:
                pytest.skip(f"Could not import AgentScopeLLM: {e}")


def test_format_relations_method_exists():
    """Test that _format_relations method exists in Mem0LongTermMemory."""
    src_path = os.path.join(os.path.dirname(__file__), '..', 'src')
    if src_path not in sys.path:
        sys.path.insert(0, src_path)
    
    # Mock all mem0 dependencies
    with patch.dict('sys.modules', {
        'mem0': MagicMock(),
        'mem0.configs': MagicMock(),
        'mem0.configs.base': MagicMock(),
        'mem0.vector_stores': MagicMock(),
        'mem0.vector_stores.configs': MagicMock(),
    }):
        class MockMemoryConfig:
            pass
        class MockVectorStoreConfig:
            pass
            
        sys.modules['mem0.configs.base'].MemoryConfig = MockMemoryConfig
        sys.modules['mem0.vector_stores.configs'].VectorStoreConfig = MockVectorStoreConfig
        
        with patch.dict('sys.modules', {
            'agentscope.embedding': MagicMock(),
            'agentscope.model': MagicMock(),
            'agentscope.message': MagicMock(),
            'agentscope.tool': MagicMock(),
        }):
            # Mock the base classes and imports
            sys.modules['agentscope.embedding'].EmbeddingModelBase = object
            sys.modules['agentscope.model'].ChatModelBase = object
            sys.modules['agentscope.message'].Msg = object
            sys.modules['agentscope.message'].TextBlock = object
            sys.modules['agentscope.tool'].ToolResponse = object
            
            try:
                from agentscope.memory._mem0_long_term_memory import Mem0LongTermMemory
                
                # Create a minimal instance to test the method exists
                # We'll bypass __init__ by creating the instance directly
                instance = object.__new__(Mem0LongTermMemory)
                
                # In the fixed version, _format_relations method should exist
                assert hasattr(instance, '_format_relations'), "Mem0LongTermMemory should have _format_relations method in fixed version"
                
            except ImportError as e:
                pytest.skip(f"Could not import Mem0LongTermMemory: {e}")


def test_format_relations_functionality():
    """Test that _format_relations correctly formats relation data."""
    src_path = os.path.join(os.path.dirname(__file__), '..', 'src')
    if src_path not in sys.path:
        sys.path.insert(0, src_path)
    
    with patch.dict('sys.modules', {
        'mem0': MagicMock(),
        'mem0.configs': MagicMock(),
        'mem0.configs.base': MagicMock(),
        'mem0.vector_stores': MagicMock(),
        'mem0.vector_stores.configs': MagicMock(),
    }):
        class MockMemoryConfig:
            pass
        class MockVectorStoreConfig:
            pass
            
        sys.modules['mem0.configs.base'].MemoryConfig = MockMemoryConfig
        sys.modules['mem0.vector_stores.configs'].VectorStoreConfig = MockVectorStoreConfig
        
        with patch.dict('sys.modules', {
            'agentscope.embedding': MagicMock(),
            'agentscope.model': MagicMock(),
            'agentscope.message': MagicMock(),
            'agentscope.tool': MagicMock(),
        }):
            sys.modules['agentscope.embedding'].EmbeddingModelBase = object
            sys.modules['agentscope.model'].ChatModelBase = object
            sys.modules['agentscope.message'].Msg = object
            sys.modules['agentscope.message'].TextBlock = object
            sys.modules['agentscope.tool'].ToolResponse = object
            
            try:
                from agentscope.memory._mem0_long_term_memory import Mem0LongTermMemory
                
                instance = object.__new__(Mem0LongTermMemory)
                
                if not hasattr(instance, '_format_relations'):
                    pytest.fail("_format_relations method missing - this is the buggy version")
                
                # Test formatting relations
                result_with_relations = {
                    "relations": [
                        {
                            "source": "User",
                            "relationship": "likes",
                            "destination": "cats"
                        },
                        {
                            "source": "User", 
                            "relationship": "owns",
                            "destination": "house"
                        }
                    ]
                }
                
                formatted = instance._format_relations(result_with_relations)
                
                assert isinstance(formatted, list), "_format_relations should return a list"
                assert len(formatted) == 2, "Should format both relations"
                assert "User -- likes -- cats" in formatted, "First relation should be properly formatted"
                assert "User -- owns -- house" in formatted, "Second relation should be properly formatted"
                
                # Test with no relations
                result_no_relations = {"results": []}
                formatted_empty = instance._format_relations(result_no_relations)
                assert formatted_empty == [], "Should return empty list when no relations"
                
            except ImportError as e:
                pytest.skip(f"Could not import Mem0LongTermMemory: {e}")
