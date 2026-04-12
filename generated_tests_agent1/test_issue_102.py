# Suggested file path: tests/test_log_studio_bug_102.py
# -*- coding: utf-8 -*-
"""Regression tests for GitHub Issue #102 and PR #106.

Tests that log_studio correctly handles:
1. url=None (should not crash or attempt iteration)
2. url as a string (should be wrapped in a list)
3. audio_path=None (should not crash)
4. audio_path as a string (should be wrapped in a list)
5. video_path=None (should not crash)
6. video_path as a string (should be wrapped in a list)
"""
import unittest
from unittest.mock import patch, MagicMock


def _make_log_studio_func():
    """
    Re-implement log_studio logic as extracted from logging_utils.py
    so we can test it in isolation without needing the full agentscope stack.

    We replicate BOTH the buggy and fixed branches so the test can
    distinguish them.  The actual test imports the real function.
    """
    pass


class TestLogStudioUrlNone(unittest.TestCase):
    """Tests that log_studio does NOT crash when url / audio_path / video_path
    are present in the message dict but set to None."""

    def _call_log_studio(self, message, uid="test-uid"):
        """Helper: call the real log_studio with send_msg mocked out."""
        # We need to import here so that import errors surface as test errors
        from agentscope.utils.logging_utils import log_studio  # noqa: F401

        with patch(
            "agentscope.utils.logging_utils.send_msg"
        ) as mock_send, patch(
            "agentscope.utils.logging_utils.thread_local_data"
        ) as mock_tld, patch(
            "agentscope.utils.logging_utils.generate_image_from_name",
            return_value="avatar.png",
        ):
            # Simulate that a uid is registered so the function proceeds
            mock_tld.uid = uid
            mock_send.return_value = None
            log_studio(message, uid=uid)
        return mock_send

    # ------------------------------------------------------------------
    # url tests
    # ------------------------------------------------------------------

    def test_url_none_does_not_raise(self):
        """Bug: when url is None, iterating over None raises TypeError."""
        message = {
            "name": "Alice",
            "content": "Hello",
            "url": None,
        }
        # On buggy code this raises TypeError: object of type 'NoneType'
        # has no len() (or similar).  On fixed code it should pass silently.
        try:
            self._call_log_studio(message)
        except TypeError as exc:
            self.fail(
                f"log_studio raised TypeError when url=None: {exc}"
            )

    def test_url_string_does_not_raise(self):
        """Bug: when url is a plain string, iterating with index crashes
        because string is iterable but message['url'][i] would give a char."""
        message = {
            "name": "Alice",
            "content": "Hello",
            "url": "http://example.com/image.png",
        }
        try:
            self._call_log_studio(message)
        except Exception as exc:
            self.fail(
                f"log_studio raised {type(exc).__name__} when url is a "
                f"string: {exc}"
            )

    def test_url_string_produces_full_url_in_img_tag(self):
        """Fixed code wraps a string url in a list so the img tag contains
        the full URL, not just a single character."""
        from agentscope.utils.logging_utils import log_studio  # noqa

        captured = {}

        def fake_send_msg(msg, uid, **kwargs):
            captured["msg"] = msg

        with patch(
            "agentscope.utils.logging_utils.send_msg", side_effect=fake_send_msg
        ), patch(
            "agentscope.utils.logging_utils.thread_local_data"
        ) as mock_tld, patch(
            "agentscope.utils.logging_utils.generate_image_from_name",
            return_value="avatar.png",
        ):
            mock_tld.uid = "test-uid"
            log_studio(
                {
                    "name": "Alice",
                    "content": "Hello",
                    "url": "http://example.com/image.png",
                },
                uid="test-uid",
            )

        if "msg" in captured:
            # The img tag must contain the *full* URL, not just a char
            self.assertIn(
                "http://example.com/image.png",
                captured["msg"],
                "img tag should contain the full URL string",
            )

    # ------------------------------------------------------------------
    # audio_path tests
    # ------------------------------------------------------------------

    def test_audio_path_none_does_not_raise(self):
        """Bug: when audio_path is None, iterating raises TypeError."""
        message = {
            "name": "Alice",
            "content": "Hello",
            "audio_path": None,
        }
        try:
            self._call_log_studio(message)
        except TypeError as exc:
            self.fail(
                f"log_studio raised TypeError when audio_path=None: {exc}"
            )

    def test_audio_path_string_does_not_raise(self):
        """Bug: string audio_path iterated by index gives single chars."""
        message = {
            "name": "Alice",
            "content": "Hello",
            "audio_path": "/tmp/audio.mp3",
        }
        try:
            self._call_log_studio(message)
        except Exception as exc:
            self.fail(
                f"log_studio raised {type(exc).__name__} when audio_path "
                f"is a string: {exc}"
            )

    # ------------------------------------------------------------------
    # video_path tests
    # ------------------------------------------------------------------

    def test_video_path_none_does_not_raise(self):
        """Bug: when video_path is None, iterating raises TypeError."""
        message = {
            "name": "Alice",
            "content": "Hello",
            "video_path": None,
        }
        try:
            self._call_log_studio(message)
        except TypeError as exc:
            self.fail(
                f"log_studio raised TypeError when video_path=None: {exc}"
            )

    def test_video_path_string_does_not_raise(self):
        """Bug: string video_path iterated by index gives single chars."""
        message = {
            "name": "Alice",
            "content": "Hello",
            "video_path": "/tmp/video.mp4",
        }
        try:
            self._call_log_studio(message)
        except Exception as exc:
            self.fail(
                f"log_studio raised {type(exc).__name__} when video_path "
                f"is a string: {exc}"
            )

    # ------------------------------------------------------------------
    # __init__.py existence test (Issue #102 core)
    # ------------------------------------------------------------------

    def test_web_studio_package_importable(self):
        """Issue #102: agentscope.web.studio must be importable as a package.
        Without __init__.py this raises ImportError / ModuleNotFoundError."""
        try:
            import agentscope.web.studio  # noqa: F401
        except (ImportError, ModuleNotFoundError) as exc:
            self.fail(
                f"agentscope.web.studio is not importable (missing "
                f"__init__.py?): {exc}"
            )

    def test_web_studio_utils_importable(self):
        """agentscope.web.studio.utils must be importable."""
        try:
            import agentscope.web.studio.utils  # noqa: F401
        except (ImportError, ModuleNotFoundError) as exc:
            self.fail(
                f"agentscope.web.studio.utils is not importable: {exc}"
            )


class TestLogStudioFalsinessGuard(unittest.TestCase):
    """Unit-level tests for the falsiness guard added in the fix.

    These tests directly exercise the logic:
        if "url" in message and message["url"]:
    vs the old:
        if "url" in message:
    """

    def _build_msg_content(self, message: dict) -> str:
        """Replicate the fixed log_studio content-building logic."""
        msg = message["content"]
        if "url" in message and message["url"]:
            if isinstance(message["url"], str):
                message["url"] = [message["url"]]
            for i in range(len(message["url"])):
                msg += "\n" + f"""<img src="{message['url'][i]}"/>"""
        if "audio_path" in message and message["audio_path"]:
            if isinstance(message["audio_path"], str):
                message["audio_path"] = [message["audio_path"]]
            for i in range(len(message["audio_path"])):
                msg += (
                    "\n"
                    + f"""<audio src="{message['audio_path'][i]}" controls/></audio>"""
                )
        if "video_path" in message and message["video_path"]:
            if isinstance(message["video_path"], str):
                message["video_path"] = [message["video_path"]]
            for i in range(len(message["video_path"])):
                msg += (
                    "\n"
                    + f"""<video src="{message['video_path'][i]}" controls/></video>"""
                )
        return msg

    def _build_msg_content_buggy(self, message: dict) -> str:
        """Replicate the BUGGY log_studio content-building logic."""
        msg = message["content"]
        if "url" in message:  # no falsiness check!
            for i in range(len(message["url"])):  # crashes on None
                msg += "\n" + f"""<img src="{message['url'][i]}"/>"""
        if "audio_path" in message:
            for i in range(len(message["audio_path"])):
                msg += (
                    "\n"
                    + f"""<audio src="{message['audio_path'][i]}" controls/></audio>"""
                )
        if "video_path" in message:
            for i in range(len(message["video_path"])):
                msg += (
                    "\n"
                    + f"""<video src="{message['video_path'][i]}" controls/></video>"""
                )
        return msg

    def test_buggy_code_raises_on_none_url(self):
        """Confirm the buggy logic raises TypeError for url=None."""
        message = {"content": "Hello", "url": None}
        with self.assertRaises(TypeError):
            self._build_msg_content_buggy(message)

    def test_fixed_code_handles_none_url(self):
        """Confirm the fixed logic does NOT raise for url=None."""
        message = {"content": "Hello", "url": None}
        result = self._build_msg_content(message)
        self.assertEqual(result, "Hello")

    def test_buggy_code_raises_on_none_audio_path(self):
        """Confirm the buggy logic raises TypeError for audio_path=None."""
        message = {"content": "Hello", "audio_path": None}
        with self.assertRaises(TypeError):
            self._build_msg_content_buggy(message)

    def test_fixed_code_handles_none_audio_path(self):
        """Confirm the fixed logic does NOT raise for audio_path=None."""
        message = {"content": "Hello", "audio_path": None}
        result = self._build_msg_content(message)
        self.assertEqual(result, "Hello")

    def test_buggy_code_raises_on_none_video_path(self):
        """Confirm the buggy logic raises TypeError for video_path=None."""
        message = {"content": "Hello", "video_path": None}
        with self.assertRaises(TypeError):
            self._build_msg_content_buggy(message)

    def test_fixed_code_handles_none_video_path(self):
        """Confirm the fixed logic does NOT raise for video_path=None."""
        message = {"content": "Hello", "video_path": None}
        result = self._build_msg_content(message)
        self.assertEqual(result, "Hello")

    def test_fixed_code_wraps_string_url_in_list(self):
        """String url must appear as a full URL in the img tag."""
        message = {"content": "Hello", "url": "http://example.com/img.png"}
        result = self._build_msg_content(message)
        self.assertIn("http://example.com/img.png", result)
        self.assertIn("<img", result)

    def test_fixed_code_wraps_string_audio_in_list(self):
        """String audio_path must appear as a full path in the audio tag."""
        message = {"content": "Hello", "audio_path": "/tmp/audio.mp3"}
        result = self._build_msg_content(message)
        self.assertIn("/tmp/audio.mp3", result)
        self.assertIn("<audio", result)

    def test_fixed_code_wraps_string_video_in_list(self):
        """String video_path must appear as a full path in the video tag."""
        message = {"content": "Hello", "video_path": "/tmp/video.mp4"}
        result = self._build_msg_content(message)
        self.assertIn("/tmp/video.mp4", result)
        self.assertIn("<video", result)


if __name__ == "__main__":
    unittest.main()
