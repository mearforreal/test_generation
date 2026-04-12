```python
# tests/test_dashscope_multimodal_regression.py
# -*- coding: utf-8 -*-
"""Regression tests for GitHub Issue #88 - DashScope MultiModal wrapper missing.

These tests verify that:
1. DashScopeMultiModalWrapper exists and can be imported
2. The format function produces correct output for image and audio inputs
3. The wrapper can be called successfully (mocked)
4. The _guess_type_by_extension utility function works correctly
"""
import unittest
from unittest.mock import patch, MagicMock


class TestDashScopeMultiModalWrapperExists(unittest.TestCase):
    """Test that DashScopeMultiModalWrapper can be imported."""

    def test_import_dashscope_multimodal_wrapper(self):
        """Test that DashScopeMultiModalWrapper can be imported from agentscope.models."""
        try:
            from agentscope.models import DashScopeMultiModalWrapper
        except ImportError as e:
            self.fail(
                f"DashScopeMultiModalWrapper could not be imported: {e}"
            )

    def test_dashscope_multimodal_wrapper_in_all(self):
        """Test that DashScopeMultiModalWrapper is in __all__ of models module."""
        import agentscope.models as models_module
        self.assertIn(
            "DashScopeMultiModalWrapper",
            models_module.__all__,
            "DashScopeMultiModalWrapper should be in __all__",
        )

    def test_dashscope_multimodal_wrapper_model_type(self):
        """Test that DashScopeMultiModalWrapper has correct model_type."""
        from agentscope.models import DashScopeMultiModalWrapper
        self.assertEqual(
            DashScopeMultiModalWrapper.model_type,
            "dashscope_multimodal",
        )


class TestGuessTypeByExtension(unittest.TestCase):
    """Test the _guess_type_by_extension utility function."""

    def test_guess_type_image_jpg(self):
        """Test that jpg files are recognized as image."""
        from agentscope.utils.tools import _guess_type_by_extension
        self.assertEqual(_guess_type_by_extension("test.jpg"), "image")

    def test_guess_type_image_jpeg(self):
        """Test that jpeg files are recognized as image."""
        from agentscope.utils.tools import _guess_type_by_extension
        self.assertEqual(_guess_type_by_extension("test.jpeg"), "image")

    def test_guess_type_image_png(self):
        """Test that png files are recognized as image."""
        from agentscope.utils.tools import _guess_type_by_extension
        self.assertEqual(_guess_type_by_extension("test.png"), "image")

    def test_guess_type_image_webp(self):
        """Test that webp files are recognized as image."""
        from agentscope.utils.tools import _guess_type_by_extension
        self.assertEqual(_guess_type_by_extension("test.webp"), "image")

    def test_guess_type_audio_mp3(self):
        """Test that mp3 files are recognized as audio."""
        from agentscope.utils.tools import _guess_type_by_extension
        self.assertEqual(_guess_type_by_extension("test.mp3"), "audio")

    def test_guess_type_audio_wav(self):
        """Test that wav files are recognized as audio."""
        from agentscope.utils.tools import _guess_type_by_extension
        self.assertEqual(_guess_type_by_extension("test.wav"), "audio")

    def test_guess_type_video_mp4(self):
        """Test that mp4 files are recognized as video."""
        from agentscope.utils.tools import _guess_type_by_extension
        self.assertEqual(_guess_type_by_extension("test.mp4"), "video")

    def test_guess_type_file_unknown(self):
        """Test that unknown extensions are recognized as file."""
        from agentscope.utils.tools import _guess_type_by_extension
        self.assertEqual(_guess_type_by_extension("test.xyz"), "file")

    def test_guess_type_case_insensitive(self):
        """Test that extension matching is case-insensitive."""
        from agentscope.utils.tools import _guess_type_by_extension
        self.assertEqual(_guess_type_by_extension("test.JPG"), "image")
        self.assertEqual(_guess_type_by_extension("test.PNG"), "image")
        self.assertEqual(_guess_type_by_extension("test.MP3"), "audio")


class TestDashScopeMultiModalWrapperFormat(unittest.TestCase):
    """Test the format function of DashScopeMultiModalWrapper."""

    def setUp(self):
        """Set up the wrapper instance."""
        from agentscope.models import DashScopeMultiModalWrapper
        self.wrapper = DashScopeMultiModalWrapper(
            config_name="test_config",
            model_name="qwen-vl-plus",
            api_key="test_key",
        )

    def test_format_image_messages(self):
        """Test format function with image URLs."""
        from agentscope.message import Msg

        multimodal_input = [
            Msg(
                "system",
                "You are a helpful assistant",
                role="system",
                url="url1.png",
            ),
            [
                Msg(
                    "user",
                    "What is the weather today?",
                    role="user",
                    url="url2.png",
                ),
                Msg(
                    "assistant",
                    "It is sunny today",
                    role="assistant",
                    url="url3.png",
                ),
            ],
        ]

        ground_truth = [
            {
                "role": "system",
                "content": [
                    {"image": "url1.png"},
                    {"text": "You are a helpful assistant"},
                ],
            },
            {
                "role": "user",
                "content": [
                    {"image": "url2.png"},
                    {"image": "url3.png"},
                    {
                        "text": (
                            "## Dialogue History\n"
                            "user: What is the weather today?\n"
                            "assistant: It is sunny today"
                        ),
                    },
                ],
            },
        ]

        prompt = self.wrapper.format(*multimodal_input)
        self.assertListEqual(prompt, ground_truth)

    def test_format_audio_messages(self):
        """Test format function with audio URLs."""
        from agentscope.message import Msg
        from agentscope.models import DashScopeMultiModalWrapper

        audio_wrapper = DashScopeMultiModalWrapper(
            config_name="test_config_audio",
            model_name="qwen-audio-turbo",
            api_key="test_key",
        )

        multimodal_input = [
            Msg(
                "system",
                "You are a helpful assistant",
                role="system",
                url="url1.mp3",
            ),
            [
                Msg(
                    "user",
                    "What is the weather today?",
                    role="user",
                    url="url2.mp3",
                ),
                Msg(
                    "assistant",
                    "It is sunny today",
                    role="assistant",
                    url="url3.mp3",
                ),
            ],
        ]

        ground_truth = [
            {
                "role": "system",
                "content": [
                    {"audio": "url1.mp3"},
                    {"text": "You are a helpful assistant"},
                ],
            },
            {
                "role": "user",
                "content": [
                    {"audio": "url2.mp3"},
                    {"audio": "url3.mp3"},
                    {
                        "text": (
                            "## Dialogue History\n"
                            "user: What is the weather today?\n"
                            "assistant: It is sunny today"
                        ),
                    },
                ],
            },
        ]

        prompt = audio_wrapper.format(*multimodal_input)
        self.assertListEqual(prompt, ground_truth)

    def test_format_without_url(self):
        """Test format function without URLs."""
        from agentscope.message import Msg

        messages = [
            Msg("system", "You are a helpful assistant", role="system"),
            [
                Msg("user", "Hello!", role="user"),
                Msg("assistant", "Hi there!", role="assistant"),
            ],
        ]

        prompt = self.wrapper.format(*messages)

        self.assertEqual(len(prompt), 2)
        self.assertEqual(prompt[0]["role"], "system")
        self.assertEqual(prompt[1]["role"], "user")

        # Check system message content
        sys_content = prompt[0]["content"]
        sys_text = next((c["text"] for c in sys_content if "text" in c), None)
        self.assertEqual(sys_text, "You are a helpful assistant")

        # Check user message contains dialogue history
        user_content = prompt[1]["content"]
        user_text = next((c["text"] for c in user_content if "text" in c), None)
        self.assertIn("Dialogue History", user_text)
        self.assertIn("Hello!", user_text)
        self.assertIn("Hi there!", user_text)

    def test_format_raises_type_error_on_wrong_input(self):
        """Test that format raises TypeError on wrong input types."""
        from agentscope.message import Msg

        wrong_inputs = [
            Msg("system", "You are a helpful assistant", role="system"),
            [
                "What is the weather today?",  # string instead of Msg
                Msg("assistant", "It is sunny today", role="assistant"),
            ],
        ]

        with self.assertRaises(TypeError):
            self.wrapper.format(*wrong_inputs)

    def test_format_single_msg_with_image(self):
        """Test format with a single Msg containing an image URL."""
        from agentscope.message import Msg

        single_msg = Msg(
            "user",
            "Describe this image",
            role="user",
            url="https://example.com/image.jpg",
        )

        prompt = self.wrapper.format(single_msg)

        self.assertEqual(len(prompt), 1)
        self.assertEqual(prompt[0]["role"], "user")

        content = prompt[0]["content"]
        # Should contain an image dict
        image_dicts = [c for c in content if "image" in c]
        self.assertEqual(len(image_dicts), 1)
        self.assertEqual(
            image_dicts[0]["image"],
            "https://example.com/image.jpg",
        )


class TestDashScopeMultiModalWrapperCall(unittest.TestCase):
    """Test the __call__ method of DashScopeMultiModalWrapper."""

    def setUp(self):
        """Set up the wrapper instance."""
        from agentscope.models import DashScopeMultiModalWrapper
        self.wrapper = DashScopeMultiModalWrapper(
            config_name="test_config",
            model_name="qwen-vl-plus",
            api_key="test_key",
        )

    @patch(
        "agentscope.models.dashscope_model."
        "dashscope.MultiModalConversation.call",
    )
    def test_call_success(self, mock_call: MagicMock) -> None:
        """Test successful call to the multimodal API."""
        from agentscope.models import ModelResponse

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.output = {
            "choices": [
                {"message": {"content": [{"text": "This is a dog."}]}},
            ],
        }
        mock_response.usage = {
            "input_tokens": 10,
            "output_tokens": 5,
            "image_tokens": 8,
        }
        mock_call.return_value = mock_response

        messages = [
            {
                "role": "user",
                "content": [
                    {"text": "What is in this image?"},
                    {"image": "https://example.com/dog.jpg"},
                ],
            },
        ]

        response = self.wrapper(messages=messages)

        self.assertIsInstance(response, ModelResponse)
        self.assertEqual(response.text, "This is a dog.")
        self.assertEqual(response.raw, mock_response)

        mock_call.assert_called_once_with(
            model=self.wrapper.model_name,
            messages=messages,
        )

    @patch(
        "agentscope.models.dashscope_model."
        "dashscope.MultiModalConversation.call",
    )
    def test_call_failure_raises_runtime_error(self, mock_call: MagicMock) -> None:
        """Test that a failed API call raises RuntimeError."""
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.request_id = "test_request_id_400"
        mock_response.code = "InvalidParameter"
        mock_response.message = "The model does not support this input."
        mock_call.return_value = mock_response

        messages = [
            {
                "role": "user",
                "content": [
                    {"text": "What is in this image?"},
                    {"image": "https://example.com/dog.jpg"},
                ],
            },
        ]

        with self.assertRaises(RuntimeError) as context:
            self.wrapper(messages=messages)

        error_msg = str(context.exception)
        self.assertIn("InvalidParameter", error_msg)
        self.assertIn("The model does not support this input.", error_msg)
        self.assertIn("test_request_id_400", error_msg)
        self.assertIn("400", error_msg)


class TestDashScopeMultiModalConvertUrl(unittest.TestCase):
    """Test the _convert_url method of DashScopeMultiModalWrapper."""

    def setUp(self):
        """Set up the wrapper instance."""
        from agentscope.models import DashScopeMultiModalWrapper
        self.wrapper = DashScopeMultiModalWrapper(
            config_name="test_config",
            model_name="qwen-vl-plus",
            api_key="test_key",
        )

    def test_convert_url_none(self):
        """Test _convert_url with None returns empty list."""
        result = self.wrapper._convert_url(None)
        self.assertEqual(result, [])

    def test_convert_url_image_http(self):
        """Test _convert_url with an HTTP image URL."""
        result = self.wrapper._convert_url("https://example.com/image.jpg")
        self.assertEqual(result, [{"image": "https://example.com/image.jpg"}])

    def test_convert_url_audio_http(self):
        """Test _convert_url with an HTTP audio URL."""
        result = self.wrapper._convert_url("https://example.com/audio.mp3")
        self.assertEqual(result, [{"audio": "https://example.com/audio.mp3"}])

    def test_convert_url_list_of_urls(self):
        """Test _convert_url with a list of URLs."""
        urls = [
            "https://example.com/image1.jpg",
            "https://example.com/image2.png",
        ]
        result = self.wrapper._convert_url(urls)
        self.assertEqual(
            result,
            [
                {"image": "https://example.com/image1.jpg"},
                {"image": "https://example.com/image2.png"},
            ],
        )

    def test_convert_url_invalid_type_raises_type_error(self):
        """Test _convert_url with invalid type raises TypeError."""
        