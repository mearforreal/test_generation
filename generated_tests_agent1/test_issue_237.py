# tests/test_pydantic_parser_regression.py
# -*- coding: utf-8 -*-
"""Regression test for GitHub Issue #237 - Pydantic-based validation in MarkdownJsonDictParser."""
import unittest

from pydantic import BaseModel, Field

from agentscope.models import ModelResponse
from agentscope.parsers import MarkdownJsonDictParser


class TestPydanticParserRegression(unittest.TestCase):
    """Regression tests for Pydantic-based validation support in MarkdownJsonDictParser."""

    def setUp(self) -> None:
        """Set up test fixtures."""

        class Schema(BaseModel):
            speak: str = Field(description="what you speak")
            thought: str = Field(description="what you thought")
            end_discussion: bool = Field(
                description="whether the discussion reached an agreement or not",
            )

        self.Schema = Schema

        self.parser = MarkdownJsonDictParser(
            content_hint=Schema,
            keys_to_memory=["speak", "thought"],
            keys_to_content="speak",
            keys_to_metadata=["end_discussion"],
        )

    def test_pydantic_class_accepted_as_content_hint(self):
        """Test that MarkdownJsonDictParser accepts a Pydantic BaseModel class as content_hint."""
        # This will fail on buggy code because Pydantic support doesn't exist
        try:
            parser = MarkdownJsonDictParser(content_hint=self.Schema)
        except Exception as e:
            self.fail(
                f"MarkdownJsonDictParser should accept Pydantic BaseModel as content_hint, "
                f"but raised: {e}"
            )

    def test_format_instruction_contains_schema(self):
        """Test that format_instruction contains schema information when Pydantic class is used."""
        instruction = self.parser.format_instruction
        # The fixed code should include schema information
        self.assertIn(
            "The generated JSON dictionary MUST follow this schema",
            instruction,
            "format_instruction should contain schema information when Pydantic class is used",
        )
        self.assertIn(
            "{a_JSON_dictionary}",
            instruction,
            "format_instruction should contain {a_JSON_dictionary} placeholder",
        )

    def test_format_instruction_uses_new_template(self):
        """Test that the format instruction uses the new template format."""
        instruction = self.parser.format_instruction
        self.assertIn(
            "Respond a JSON dictionary in a markdown's fenced code block",
            instruction,
            "format_instruction should use new template text",
        )

    def test_pydantic_bool_string_coercion(self):
        """Test that string 'true'/'false' is coerced to bool when Pydantic schema requires bool."""
        # This is the core bug: "true" (string) should be coerced to True (bool)
        response_with_string_bool = ModelResponse(
            text="""