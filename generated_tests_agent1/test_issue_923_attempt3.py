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
    
    def test_agentscope_llm_parse_response_method_exists(self):
        """Test that AgentScopeLLM has _parse_response method in fixed version.
        
        The buggy version is missing the _parse_response method which causes
        tool results format to not align with mem0's required format.
        """
        # Mock mem0 dependencies first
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
        
        class MockEmbeddingModelBase:
            pass
        
        # Set up mocks
        mock_mem0_modules['mem0.configs.llms.base'].BaseLlmConfig = MockBaseLlmConfig
        mock_mem0_modules['mem0.llms.base'].LLMBase = MockLLMBase
        
        with patch.dict('sys.modules', mock_mem0_modules):
            # Mock agentscope modules
            with patch('agentscope.model.ChatModelBase', MockChatModelBase), \
                 patch('agentscope.model.ChatResponse', MockChatResponse), \
                 patch('agentscope.embedding.EmbeddingModelBase', MockEmbeddingModelBase):
                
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
    
    def test_parse_response_tool_format_when_method_exists(self):
        """Test _parse_response method returns correct format for tools when it exists."""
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
        
        class MockEmbeddingModelBase:
            pass
        
        mock_mem0_modules['mem0.configs.llms.base'].BaseLlmConfig = MockBaseLlmConfig
        mock_mem0_modules['mem0.llms.base'].LLMBase = MockLLMBase
        
        with patch.dict('sys.modules', mock_mem0_modules):
            with patch('agentscope.model.ChatModelBase', MockChatModelBase), \
                 patch('agentscope.model.ChatResponse', MockChatResponse), \
                 patch('agentscope.embedding.EmbeddingModelBase', MockEmbeddingModelBase):
                
                from agentscope.memory._mem0_utils import AgentScopeLLM
                
                mock_model = MagicMock(spec=MockChatModelBase)
                config = MockBaseLlmConfig(model=mock_model)
                llm = AgentScopeLLM(config)
                
                # Skip this test if _parse_response doesn't exist (buggy version)
                if not hasattr(llm, '_parse_response'):
                    pytest.skip("_parse_response method not available in this version")
                
                # Create response with tool use
                tool_response = MockChatResponse(content=[
                    {"type": "text", "text": "I'll help you search"},
                    {
                        "type": "tool_use",
                        "name": "search_tool", 
                        "input": {"query": "test query"}
                    }
                ])
                
                # Test _parse_response with tools
                result = llm._parse_response(tool_response, has_tool=True)
                
                # Should return dict format for mem0 compatibility
                assert isinstance(result, dict), "Should return dict when tools are present"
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

    def test_mem0_long_term_memory_format_relations_method_exists(self):
        """Test that Mem0LongTermMemory has _format_relations method in fixed version.
        
        The buggy version is missing the _format_relations method which causes
        relations from search results to not be properly handled.
        """
        # Mock mem0 dependencies
        mock_mem0_modules = {
            'mem0': MagicMock(),
            'mem0.configs': MagicMock(), 
            'mem0.configs.base': MagicMock(),
            'mem0.vector_stores': MagicMock(),
            'mem0.vector_stores.configs': MagicMock(),
        }
        
        class MockMemoryConfig:
            pass
        class MockVectorStoreConfig:
            pass
        class MockToolResponse:
            def __init__(self, content):
                self.content = content
        class MockMsg:
            pass
        class MockTextBlock:
            pass
        class MockChatModelBase:
            pass
        class MockEmbeddingModelBase:
            pass
            
        mock_mem0_modules['mem0.configs.base'].MemoryConfig = MockMemoryConfig
        mock_mem0_modules['mem0.vector_stores.configs'].VectorStoreConfig = MockVectorStoreConfig
        
        with patch.dict('sys.modules', mock_mem0_modules):
            with patch('agentscope.embedding.EmbeddingModelBase', MockEmbeddingModelBase), \
                 patch('agentscope.model.ChatModelBase', MockChatModelBase), \
                 patch('agentscope.message.Msg', MockMsg), \
                 patch('agentscope.message.TextBlock', MockTextBlock), \
                 patch('agentscope.tool.ToolResponse', MockToolResponse):
                
                from agentscope.memory._mem0_long_term_memory import Mem0LongTermMemory
                
                # Create instance (bypass __init__)
                instance = object.__new__(Mem0LongTermMemory)
                
                # The key test: in buggy version _format_relations doesn't exist
                # In fixed version it does exist
                assert hasattr(instance, '_format_relations'), (
                    "Mem0LongTermMemory should have _format_relations method to handle relations in search results. "
                    "Missing method indicates buggy version that doesn't properly format relations for mem0."
                )

    def test_format_relations_functionality_when_method_exists(self):
        """Test _format_relations method works correctly when it exists."""
        # Mock mem0 dependencies
        mock_mem0_modules = {
            'mem0': MagicMock(),
            'mem0.configs': MagicMock(), 
            'mem0.configs.base': MagicMock(),
            'mem0.vector_stores': MagicMock(),
            'mem0.vector_stores.configs': MagicMock(),
        }
        
        class MockMemoryConfig:
            pass
        class MockVectorStoreConfig:
            pass
        class MockToolResponse:
            def __init__(self, content):
                self.content = content
        class MockMsg:
            pass
        class MockTextBlock:
            pass
        class MockChatModelBase:
            pass
        class MockEmbeddingModelBase:
            pass
            
        mock_mem0_modules['mem0.configs.base'].MemoryConfig = MockMemoryConfig
        mock_mem0_modules['mem0.vector_stores.configs'].VectorStoreConfig = MockVectorStoreConfig
        
        with patch.dict('sys.modules', mock_mem0_modules):
            with patch('agentscope.embedding.EmbeddingModelBase', MockEmbeddingModelBase), \
                 patch('agentscope.model.ChatModelBase', MockChatModelBase), \
                 patch('agentscope.message.Msg', MockMsg), \
                 patch('agentscope.message.TextBlock', MockTextBlock), \
                 patch('agentscope.tool.ToolResponse', MockToolResponse):
                
                from agentscope.memory._mem0_long_term_memory import Mem0LongTermMemory
                
                # Create instance (bypass __init__)
                instance = object.__new__(Mem0LongTermMemory)
                
                # Skip this test if _format_relations doesn't exist (buggy version)
                if not hasattr(instance, '_format_relations'):
                    pytest.skip("_format_relations method not available in this version")
                
                # Test with search result containing relations
                search_result = {
                    "results": [{"memory": "User likes cats"}],
                    "relations": [
                        {
                            "source": "User",
                            "relationship": "prefers", 
                            "destination": "hotels"
                        },
                        {
                            "source": "User",
                            "relationship": "dislikes", 
                            "destination": "crowded places"
                        }
                    ]
                }
                
                formatted_relations = instance._format_relations(search_result)
                
                assert isinstance(formatted_relations, list), "Should return list of formatted relations"
                assert len(formatted_relations) == 2, "Should format two relations"
                assert "User -- prefers -- hotels" in formatted_relations, "Should format first relation correctly"
                assert "User -- dislikes -- crowded places" in formatted_relations, "Should format second relation correctly"
                
                # Test empty relations
                empty_result = {"results": []}
                empty_formatted = instance._format_relations(empty_result)
                assert empty_formatted == [], "Should return empty list for no relations"
                
                # Test result without relations key
                no_relations_result = {"results": [{"memory": "Some memory"}]}
                no_relations_formatted = instance._format_relations(no_relations_result)
                assert no_relations_formatted == [], "Should return empty list when no relations key"
