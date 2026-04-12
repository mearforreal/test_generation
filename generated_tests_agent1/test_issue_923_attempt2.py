# tests/test_mem0_utils_tool_results_format.py

import pytest
from unittest.mock import MagicMock, patch
import sys
import os


class TestMem0UtilsToolResultsFormat:
    """Test that tool results format is correctly handled in mem0 utils."""
    
    def setup_method(self):
        """Setup method to add src to path."""
        self.src_path = os.path.join(os.path.dirname(__file__), '..', 'src')
        if self.src_path not in sys.path:
            sys.path.insert(0, self.src_path)
    
    def test_generate_response_tool_format_compatibility(self):
        """Test that generate_response returns correct format for tools.
        
        In the buggy version, the tool results format is not aligned with 
        mem0's required format. The fixed version should return a dict with
        'content' and 'tool_calls' keys when tools are present.
        """
        # Mock all mem0 dependencies
        mock_mem0_modules = {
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
        }
        
        with patch.dict('sys.modules', mock_mem0_modules):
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
            
            # Set up the mock classes
            sys.modules['mem0.configs.llms.base'].BaseLlmConfig = MockBaseLlmConfig
            sys.modules['mem0.llms.base'].LLMBase = MockLLMBase
            
            # Mock agentscope imports
            mock_agentscope_modules = {
                'agentscope.embedding': MagicMock(),
                'agentscope.model': MagicMock(),
            }
            
            with patch.dict('sys.modules', mock_agentscope_modules):
                sys.modules['agentscope.model'].ChatModelBase = MockChatModelBase
                sys.modules['agentscope.model'].ChatResponse = MockChatResponse
                sys.modules['agentscope.embedding'].EmbeddingModelBase = object
                
                from agentscope.memory._mem0_utils import AgentScopeLLM
                
                # Create mock model that returns tool use response
                mock_model = MagicMock(spec=MockChatModelBase)
                
                # Create response with tool use
                tool_response = MockChatResponse(content=[
                    {"type": "text", "text": "I'll help you search"},
                    {
                        "type": "tool_use",
                        "name": "search_tool", 
                        "input": {"query": "test query"}
                    }
                ])
                
                mock_model.return_value = tool_response
                
                config = MockBaseLlmConfig(model=mock_model)
                llm = AgentScopeLLM(config)
                
                # Test generate_response with tools
                messages = [{"role": "user", "content": "Search for something"}]
                tools = [{"name": "search_tool", "description": "Search tool"}]
                
                result = llm.generate_response(
                    messages=messages,
                    tools=tools,
                    tool_choice="auto"
                )
                
                # In the buggy version, this would return a string
                # In the fixed version, this should return a dict with content and tool_calls
                if hasattr(llm, '_parse_response'):
                    # Fixed version - should return dict format
                    assert isinstance(result, dict), "Fixed version should return dict when tools are present"
                    assert "content" in result, "Result should have 'content' key"
                    assert "tool_calls" in result, "Result should have 'tool_calls' key"
                    
                    # Verify tool_calls structure
                    assert isinstance(result["tool_calls"], list), "tool_calls should be a list"
                    assert len(result["tool_calls"]) == 1, "Should have one tool call"
                    
                    tool_call = result["tool_calls"][0]
                    assert "name" in tool_call, "Tool call should have name"
                    assert "arguments" in tool_call, "Tool call should have arguments"
                    assert tool_call["name"] == "search_tool"
                    assert tool_call["arguments"] == {"query": "test query"}
                else:
                    # Buggy version - would return string, causing mem0 format issues
                    pytest.fail("This is the buggy version - _parse_response method missing, tool format will be wrong")

    def test_mem0_long_term_memory_relations_handling(self):
        """Test that relations are properly handled in retrieve operations.
        
        The buggy version doesn't handle 'relations' in search results.
        The fixed version should include formatted relations in the output.
        """
        # Mock mem0 dependencies
        mock_mem0_modules = {
            'mem0': MagicMock(),
            'mem0.configs': MagicMock(), 
            'mem0.configs.base': MagicMock(),
            'mem0.vector_stores': MagicMock(),
            'mem0.vector_stores.configs': MagicMock(),
        }
        
        with patch.dict('sys.modules', mock_mem0_modules):
            class MockMemoryConfig:
                pass
            class MockVectorStoreConfig:
                pass
                
            sys.modules['mem0.configs.base'].MemoryConfig = MockMemoryConfig
            sys.modules['mem0.vector_stores.configs'].VectorStoreConfig = MockVectorStoreConfig
            
            mock_agentscope_modules = {
                'agentscope.embedding': MagicMock(),
                'agentscope.model': MagicMock(), 
                'agentscope.message': MagicMock(),
                'agentscope.tool': MagicMock(),
            }
            
            with patch.dict('sys.modules', mock_agentscope_modules):
                sys.modules['agentscope.embedding'].EmbeddingModelBase = object
                sys.modules['agentscope.model'].ChatModelBase = object
                sys.modules['agentscope.message'].Msg = object
                sys.modules['agentscope.message'].TextBlock = object
                
                class MockToolResponse:
                    def __init__(self, content):
                        self.content = content
                
                sys.modules['agentscope.tool'].ToolResponse = MockToolResponse
                
                from agentscope.memory._mem0_long_term_memory import Mem0LongTermMemory
                
                # Create instance (bypass __init__)
                instance = object.__new__(Mem0LongTermMemory)
                
                # Test with search result containing relations
                search_result = {
                    "results": [{"memory": "User likes cats"}],
                    "relations": [
                        {
                            "source": "User",
                            "relationship": "prefers", 
                            "destination": "hotels"
                        }
                    ]
                }
                
                if hasattr(instance, '_format_relations'):
                    # Fixed version - should handle relations
                    formatted_relations = instance._format_relations(search_result)
                    
                    assert isinstance(formatted_relations, list), "Should return list of formatted relations"
                    assert len(formatted_relations) == 1, "Should format one relation"
                    assert "User -- prefers -- hotels" in formatted_relations, "Should format relation correctly"
                    
                    # Test empty relations
                    empty_result = {"results": []}
                    empty_formatted = instance._format_relations(empty_result)
                    assert empty_formatted == [], "Should return empty list for no relations"
                    
                else:
                    # Buggy version - missing _format_relations method
                    pytest.fail("This is the buggy version - _format_relations method missing, relations won't be handled")

    def test_agentscope_llm_missing_parse_response_method(self):
        """Test that demonstrates the bug - missing _parse_response method in buggy version."""
        # Mock mem0 dependencies
        mock_mem0_modules = {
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
        }
        
        with patch.dict('sys.modules', mock_mem0_modules):
            class MockBaseLlmConfig:
                def __init__(self, **kwargs):
                    self.model = kwargs.get('model')
            
            class MockLLMBase:
                def __init__(self, config=None):
                    self.config = config
            
            class MockChatModelBase:
                pass
            
            sys.modules['mem0.configs.llms.base'].BaseLlmConfig = MockBaseLlmConfig
            sys.modules['mem0.llms.base'].LLMBase = MockLLMBase
            
            mock_agentscope_modules = {
                'agentscope.embedding': MagicMock(),
                'agentscope.model': MagicMock(),
            }
            
            with patch.dict('sys.modules', mock_agentscope_modules):
                sys.modules['agentscope.model'].ChatModelBase = MockChatModelBase
                sys.modules['agentscope.embedding'].EmbeddingModelBase = object
                
                from agentscope.memory._mem0_utils import AgentScopeLLM
                
                mock_model = MagicMock(spec=MockChatModelBase)
                config = MockBaseLlmConfig(model=mock_model)
                llm = AgentScopeLLM(config)
                
                # The key test: in buggy version _parse_response doesn't exist
                # In fixed version it does exist
                assert hasattr(llm, '_parse_response'), (
                    "AgentScopeLLM should have _parse_response method to handle tool results format correctly. "
                    "Missing method indicates buggy version that doesn't align with mem0's required format."
                )
