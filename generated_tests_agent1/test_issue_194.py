# -*- coding: utf-8 -*-
# Suggested file path: tests/test_memory_bug_194.py
"""
Regression test for GitHub Issue #194:
Memory module load function loads json file/list[dict] into Agent memory,
but loaded memory objects are dict instead of Msg, causing errors in Agent reply.
"""

import os
import json
import unittest
import tempfile

from agentscope.message import Msg, MessageBase
from agentscope.memory import TemporaryMemory


class TestMemoryLoadingBug194(unittest.TestCase):
    """
    Regression tests for Issue #194:
    Loaded memories should be MessageBase instances, not plain dicts.
    """

    def setUp(self):
        self.memory = TemporaryMemory()
        self.tmp_files = []

    def tearDown(self):
        for f in self.tmp_files:
            if os.path.exists(f):
                os.remove(f)

    def _make_tmp_file(self, suffix=".json"):
        fd, path = tempfile.mkstemp(suffix=suffix)
        os.close(fd)
        self.tmp_files.append(path)
        return path

    def test_load_list_of_dicts_produces_msg_instances(self):
        """
        Bug #194: loading a list of dicts should produce Msg instances,
        not plain dicts. On buggy code, loaded items are dicts.
        """
        list_of_dicts = [
            {"name": "user", "content": "Hello", "role": "user"},
            {"name": "agent", "content": "Hi there!", "role": "assistant"},
        ]
        memory = TemporaryMemory()
        memory.load(list_of_dicts)
        retrieved = memory.get_memory()

        self.assertEqual(len(retrieved), 2)
        for item in retrieved:
            self.assertIsInstance(
                item,
                MessageBase,
                f"Expected MessageBase instance but got {type(item)}: {item}",
            )

    def test_add_dict_produces_msg_instance(self):
        """
        Bug #194: adding a dict to memory should convert it to a Msg,
        not store it as a plain dict.
        """
        dict_msg = {"name": "user", "content": "Hello", "role": "user"}
        self.memory.add(dict_msg)
        retrieved = self.memory.get_memory()

        self.assertEqual(len(retrieved), 1)
        self.assertIsInstance(
            retrieved[0],
            MessageBase,
            f"Expected MessageBase instance but got {type(retrieved[0])}: {retrieved[0]}",
        )
        # Should not be a plain dict (without MessageBase)
        self.assertNotEqual(type(retrieved[0]), dict)

    def test_add_list_of_dicts_produces_msg_instances(self):
        """
        Bug #194: adding a list of dicts should convert each to Msg.
        """
        list_of_dicts = [
            {"name": "user", "content": "Hello", "role": "user"},
            {"name": "agent", "content": "Hi!", "role": "assistant"},
        ]
        self.memory.add(list_of_dicts)
        retrieved = self.memory.get_memory()

        self.assertEqual(len(retrieved), 2)
        for item in retrieved:
            self.assertIsInstance(
                item,
                MessageBase,
                f"Expected MessageBase instance but got {type(item)}: {item}",
            )

    def test_load_from_json_file_produces_msg_instances(self):
        """
        Bug #194: loading from a JSON file should produce Msg instances,
        not plain dicts. On buggy code, json.load returns dicts.
        """
        msg1 = Msg(name="user", content="Hello", role="user")
        msg2 = Msg(name="agent", content="How can I help?", role="assistant")

        memory = TemporaryMemory()
        memory.add([msg1, msg2])

        # Export using the fixed export method (serialize)
        tmp_file = self._make_tmp_file(suffix=".txt")
        memory.export(file_path=tmp_file)

        # Now load from the file into a fresh memory
        memory2 = TemporaryMemory()
        memory2.load(tmp_file)
        retrieved = memory2.get_memory()

        self.assertEqual(len(retrieved), 2)
        for item in retrieved:
            self.assertIsInstance(
                item,
                MessageBase,
                f"Expected MessageBase instance but got {type(item)}: {item}",
            )

    def test_invalid_dict_raises_exception(self):
        """
        After fix: adding an invalid dict (missing required fields) should
        raise a ValueError with appropriate message.
        On buggy code, it silently stores the invalid dict.
        """
        invalid = {"invalid_key": "invalid_value"}
        with self.assertRaises(Exception) as context:
            self.memory.add(invalid)
        self.assertIn(
            f"Cannot add {invalid} to memory",
            str(context.exception),
        )

    def test_loaded_memory_items_have_msg_attributes(self):
        """
        Bug #194: after loading list[dict], items should have Msg attributes
        like .name, .content, .role accessible as attributes (not just dict keys).
        On buggy code, items are plain dicts without attribute access patterns
        of MessageBase.
        """
        list_of_dicts = [
            {"name": "user", "content": "Test message", "role": "user"},
        ]
        memory = TemporaryMemory()
        memory.load(list_of_dicts)
        retrieved = memory.get_memory()

        self.assertEqual(len(retrieved), 1)
        item = retrieved[0]

        # These attribute accesses work on MessageBase but may behave
        # differently or fail on plain dicts in agent reply context
        self.assertIsInstance(item, MessageBase)
        # Verify it has the expected message fields
        self.assertEqual(item.name, "user")
        self.assertEqual(item.content, "Test message")
        self.assertEqual(item.role, "user")
        # Verify it has the id attribute (only MessageBase instances have this)
        self.assertTrue(hasattr(item, "id"))

    def test_export_and_reload_preserves_msg_type(self):
        """
        Bug #194: export then reload should preserve Msg type.
        On buggy code (using json.dump/json.load), reloaded items are plain dicts.
        """
        user_input = Msg(name="user", content="Hello")
        agent_input = Msg(name="agent", content="Hello! How can I help you?")

        memory = TemporaryMemory()
        memory.load([user_input, agent_input])

        tmp_file = self._make_tmp_file(suffix=".txt")
        memory.export(file_path=tmp_file)
        memory.clear()

        self.assertEqual(memory.get_memory(), [])

        memory.load(tmp_file)
        retrieved = memory.get_memory()

        self.assertEqual(len(retrieved), 2)
        for item in retrieved:
            self.assertIsInstance(
                item,
                MessageBase,
                f"Expected MessageBase instance after reload, got {type(item)}",
            )
        # Check content is preserved
        self.assertEqual(retrieved[0].name, "user")
        self.assertEqual(retrieved[0].content, "Hello")
        self.assertEqual(retrieved[1].name, "agent")
        self.assertEqual(retrieved[1].content, "Hello! How can I help you?")


if __name__ == "__main__":
    unittest.main()
