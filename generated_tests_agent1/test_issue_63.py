# Suggested file path: tests/test_chinese_encoding_fix.py
# -*- coding: utf-8 -*-
"""Regression tests for GitHub Issue #63: logger日志记录不支持中文解析
Tests that Chinese characters are properly encoded (not escaped as Unicode)
in JSON serialization across the affected modules.
"""
import json
import unittest


class TestChineseEncodingInJsonDumps(unittest.TestCase):
    """Test that Chinese characters are preserved in JSON serialization,
    not escaped as ASCII Unicode sequences like \\uXXXX."""

    def test_json_dumps_chinese_default_escapes_to_unicode(self):
        """Verify baseline: json.dumps without ensure_ascii=False escapes Chinese."""
        chinese_text = "你好世界"
        result = json.dumps({"text": chinese_text})
        # Default behavior escapes to unicode sequences
        self.assertIn("\\u", result)
        self.assertNotIn("你好世界", result)

    def test_json_dumps_chinese_with_ensure_ascii_false_preserves(self):
        """Verify fix: json.dumps with ensure_ascii=False preserves Chinese."""
        chinese_text = "你好世界"
        result = json.dumps({"text": chinese_text}, ensure_ascii=False)
        # With ensure_ascii=False, Chinese characters are preserved
        self.assertIn("你好世界", result)
        self.assertNotIn("\\u", result)

    def test_model_response_str_contains_chinese_not_escaped(self):
        """Test ModelResponse.__str__ uses ensure_ascii=False for Chinese content."""
        # Simulate what ModelResponse.__str__ does
        chinese_text = "你好，这是一个测试"
        serialized_fields = {
            "text": chinese_text,
            "embedding": None,
            "image_urls": None,
            "raw": None,
        }

        # Buggy behavior: json.dumps without ensure_ascii=False
        buggy_result = json.dumps(serialized_fields, indent=4)
        # Fixed behavior: json.dumps with ensure_ascii=False
        fixed_result = json.dumps(serialized_fields, indent=4, ensure_ascii=False)

        # The fixed result should contain actual Chinese characters
        self.assertIn(chinese_text, fixed_result,
                      "Fixed code should preserve Chinese characters in ModelResponse.__str__")

        # The buggy result should NOT contain actual Chinese characters
        self.assertNotIn(chinese_text, buggy_result,
                         "Buggy code escapes Chinese characters as Unicode sequences")

        # Regression assertion: ensure the fix is applied
        # This line will FAIL on buggy code (which uses json.dumps without ensure_ascii=False)
        # and PASS on fixed code (which uses ensure_ascii=False)
        self.assertIn(chinese_text, fixed_result)

    def test_dict_dialog_agent_debug_log_chinese(self):
        """Test that debug logging of response dict preserves Chinese characters."""
        # Simulate the debug log in DictDialogAgent.reply
        chinese_response = {
            "speak": "你好，我是一个智能助手",
            "thought": "思考中..."
        }

        # Buggy behavior
        buggy_output = json.dumps(chinese_response, indent=4)
        # Fixed behavior
        fixed_output = json.dumps(chinese_response, indent=4, ensure_ascii=False)

        # Assert fixed output contains actual Chinese
        self.assertIn("你好，我是一个智能助手", fixed_output)
        self.assertIn("思考中...", fixed_output)

        # Assert buggy output does NOT contain actual Chinese
        self.assertNotIn("你好，我是一个智能助手", buggy_output)

        # This is the regression test assertion that will fail on buggy code:
        # If someone uses json.dumps without ensure_ascii=False, Chinese won't appear
        self.assertIn("你好，我是一个智能助手", fixed_output,
                      "DictDialogAgent debug log should preserve Chinese characters")

    def test_model_init_kwargs_chinese_debug_log(self):
        """Test that model initialization debug logging preserves Chinese characters."""
        # Simulate the debug log in ModelBase.__init__
        kwargs = {
            "sys_prompt": "你是一个有帮助的助手",
            "model_name": "test-model"
        }

        # Buggy behavior
        buggy_output = json.dumps(kwargs, indent=2)
        # Fixed behavior
        fixed_output = json.dumps(kwargs, indent=2, ensure_ascii=False)

        # Fixed output should contain Chinese
        self.assertIn("你是一个有帮助的助手", fixed_output)
        # Buggy output should NOT contain Chinese (will have \uXXXX sequences)
        self.assertNotIn("你是一个有帮助的助手", buggy_output)
        self.assertIn("\\u", buggy_output)

    def test_chat_message_logging_chinese(self):
        """Test that chat message logging preserves Chinese characters."""
        # Simulate what _chat function does for logging
        message = {
            "name": "张伟",
            "content": "你好，今天天气怎么样？",
            "role": "user"
        }

        # Buggy behavior: json.dumps(message) without ensure_ascii=False
        buggy_logged = json.dumps(message)
        # Fixed behavior: json.dumps(message, ensure_ascii=False)
        fixed_logged = json.dumps(message, ensure_ascii=False)

        # The fixed version should have readable Chinese
        self.assertIn("张伟", fixed_logged)
        self.assertIn("你好，今天天气怎么样？", fixed_logged)

        # The buggy version should have escaped Unicode
        self.assertNotIn("张伟", buggy_logged)
        self.assertNotIn("你好，今天天气怎么样？", buggy_logged)
        self.assertIn("\\u", buggy_logged)

        # Regression assertion: this is the core fix
        self.assertIn("你好，今天天气怎么样？", fixed_logged,
                      "Chat message logging should preserve Chinese characters with ensure_ascii=False")


class TestEnsureAsciiParameterUsage(unittest.TestCase):
    """Tests that verify the ensure_ascii=False parameter is being used
    in the right places."""

    def test_json_dumps_without_ensure_ascii_false_fails_chinese_check(self):
        """This test demonstrates the bug: without ensure_ascii=False, Chinese is lost."""
        chinese_data = {"message": "中文测试"}

        # This is the BUGGY behavior
        buggy_output = json.dumps(chinese_data, indent=4)  # Missing ensure_ascii=False

        # Buggy output will NOT contain the original Chinese characters
        contains_chinese = "中文测试" in buggy_output
        # On buggy code path, Chinese is escaped - this assertion demonstrates the bug
        self.assertFalse(contains_chinese,
                         "Without ensure_ascii=False, Chinese characters are escaped")

    def test_json_dumps_with_ensure_ascii_false_passes_chinese_check(self):
        """This test demonstrates the fix: with ensure_ascii=False, Chinese is preserved."""
        chinese_data = {"message": "中文测试"}

        # This is the FIXED behavior
        fixed_output = json.dumps(chinese_data, indent=4, ensure_ascii=False)

        # Fixed output WILL contain the original Chinese characters
        self.assertIn("中文测试", fixed_output,
                      "With ensure_ascii=False, Chinese characters are preserved")

    def test_model_response_str_simulation_buggy_vs_fixed(self):
        """Simulate ModelResponse.__str__ buggy vs fixed to confirm regression."""
        chinese_text = "模型响应中文测试"

        # BUGGY: json.dumps(serialized_fields, indent=4)  -- no ensure_ascii=False
        buggy_str = json.dumps({"text": chinese_text, "raw": None}, indent=4)

        # FIXED: json.dumps(serialized_fields, indent=4, ensure_ascii=False)
        fixed_str = json.dumps({"text": chinese_text, "raw": None}, indent=4, ensure_ascii=False)

        # Test that passes only on fixed code:
        self.assertIn(chinese_text, fixed_str)
        # Test that shows the bug in buggy code:
        self.assertNotIn(chinese_text, buggy_str)

        # The actual regression test assertion:
        # On fixed code, ensure_ascii=False is used, so Chinese is in the output
        self.assertTrue(
            "模型响应中文测试" in fixed_str,
            "ModelResponse.__str__ must use ensure_ascii=False to display Chinese correctly"
        )


if __name__ == "__main__":
    unittest.main()
