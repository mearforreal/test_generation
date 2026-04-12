# tests/test_markdownjsondictparser_nested_schema.py
# Suggested file path: tests/test_markdownjsondictparser_nested_schema.py

"""
Regression test for GitHub Issue #466:
[Bug]: don't use dict(self.pydantic_class(**response.parsed))

Tests that MarkdownJsonDictParser correctly handles nested Pydantic models
by using model_dump() instead of dict() for serialization.
"""

import json
import unittest
from pydantic import BaseModel, Field

from agentscope.parsers.json_object_parser import MarkdownJsonDictParser
from agentscope.models import ModelResponse


class InsideSchema(BaseModel):
    key: str = Field("value", description="key")


class NestedStructure(BaseModel):
    object: InsideSchema = Field(
        default_factory=InsideSchema, description="object"
    )


class TestMarkdownJsonDictParserNestedSchema(unittest.TestCase):
    """Test MarkdownJsonDictParser with nested Pydantic schema."""

    def test_markdownjsondictparser_with_nested_schema(self):
        """
        Regression test for issue #466.
        
        When using dict() on a Pydantic model with nested models,
        the nested models remain as Pydantic objects instead of being
        converted to plain dicts. This causes JSON serialization to fail.
        
        The fix uses model_dump() which recursively converts all nested
        models to plain dicts.
        """
        parser = MarkdownJsonDictParser(pydantic_class=NestedStructure)

        # Create a response with nested JSON structure
        response_text = '