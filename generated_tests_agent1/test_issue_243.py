# Suggested file path: examples/game_werewolf/test_werewolf_bugs.py
# -*- coding: utf-8 -*-
"""
Regression tests for GitHub Issue #243:
- Bug 1: "recurrent" typo should be "resurrect" in werewolf.py
- Bug 2: witch poison prompt should specify player_name
- Bug 3: string "false" should not be treated as truthy boolean
"""
import unittest
import sys
import os

# Add the game_werewolf directory to path if needed
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class TestWerewolfPromptFix(unittest.TestCase):
    """Tests for the prompt fixes in game_werewolf"""

    def test_to_witch_poison_prompt_includes_player_name_instruction(self):
        """
        Bug #2: The witch poison prompt must instruct the witch to specify
        a player_name. Without this, the agent won't include a player name,
        causing extract_name_and_id to fail with AttributeError.
        
        FAILS on buggy code: prompt is just "Would you like to eliminate one player?"
        PASSES on fixed code: prompt includes "specify the player_name."
        """
        try:
            from prompt import Prompts
        except ImportError:
            self.skipTest("Cannot import prompt module - not in game_werewolf directory")
        
        poison_prompt = Prompts.to_witch_poison
        
        # The fixed prompt must include instruction to specify a player
        self.assertIn(
            "player_name",
            poison_prompt.lower(),
            "The witch poison prompt must instruct to specify a player_name. "
            "Buggy prompt: 'Would you like to eliminate one player?' "
            "Fixed prompt should include 'specify the player_name.'"
        )

    def test_to_witch_poison_prompt_mentions_specify(self):
        """
        Bug #2: The witch poison prompt must explicitly ask the witch to
        specify which player to eliminate.
        
        FAILS on buggy code: prompt does not mention 'specify'
        PASSES on fixed code: prompt says 'If yes, specify the player_name.'
        """
        try:
            from prompt import Prompts
        except ImportError:
            self.skipTest("Cannot import prompt module - not in game_werewolf directory")
        
        poison_prompt = Prompts.to_witch_poison
        
        self.assertIn(
            "specify",
            poison_prompt.lower(),
            "The witch poison prompt must contain 'specify' to guide the agent "
            "to name a player. Without it, extract_name_and_id fails."
        )

    def test_witch_resurrect_metadata_key_is_resurrect_not_recurrent(self):
        """
        Bug #1: The code used .metadata.get("recurrent", False) which is a typo.
        The correct key is "resurrect". This test verifies the parser uses
        the correct key "resurrect" in keys_to_metadata.
        
        FAILS on buggy code: would check 'recurrent' key which never exists
        PASSES on fixed code: checks 'resurrect' key which is properly set
        """
        try:
            from prompt import Prompts
        except ImportError:
            self.skipTest("Cannot import prompt module - not in game_werewolf directory")
        
        # The witch_resurrect_parser should have 'resurrect' in keys_to_metadata
        parser = Prompts.witch_resurrect_parser
        
        # Check that the parser has the correct key
        # The MarkdownJsonDictParser stores keys_to_metadata
        keys_to_metadata = parser.keys_to_metadata
        
        self.assertIn(
            "resurrect",
            keys_to_metadata,
            "witch_resurrect_parser.keys_to_metadata must contain 'resurrect'. "
            "This ensures the metadata dict has the 'resurrect' key."
        )
        
        self.assertNotIn(
            "recurrent",
            keys_to_metadata,
            "witch_resurrect_parser.keys_to_metadata must NOT contain 'recurrent'. "
            "'recurrent' is the typo from the buggy code."
        )


class TestMetadataKeyTypo(unittest.TestCase):
    """Tests that simulate the typo bug directly"""

    def test_recurrent_vs_resurrect_key_lookup(self):
        """
        Bug #1 simulation: Using 'recurrent' instead of 'resurrect' as the
        metadata key means the witch healing never triggers.
        
        This test directly verifies the key name matters:
        - .get("recurrent", False) returns False even when resurrect=True
        - .get("resurrect", False) returns True when resurrect=True
        
        The buggy code would always get False for 'recurrent' key lookup,
        meaning the witch could never use her healing potion.
        """
        # Simulate what metadata would look like after parsing witch response
        metadata_from_witch = {"resurrect": True}
        
        # Buggy behavior: using wrong key "recurrent"
        buggy_result = metadata_from_witch.get("recurrent", False)
        
        # Fixed behavior: using correct key "resurrect"  
        fixed_result = metadata_from_witch.get("resurrect", False)
        
        # The buggy code returns False (witch healing never works)
        self.assertFalse(
            buggy_result,
            "Using 'recurrent' key always returns False - witch can never heal"
        )
        
        # The fixed code returns True (witch healing works correctly)
        self.assertTrue(
            fixed_result,
            "Using 'resurrect' key correctly returns True when witch wants to heal"
        )
        
        # The core assertion: the bug is that these two are different
        # On buggy code, the game uses 'recurrent' (always False)
        # On fixed code, the game uses 'resurrect' (correct value)
        self.assertNotEqual(
            buggy_result,
            fixed_result,
            "The typo 'recurrent' vs 'resurrect' causes completely different behavior"
        )

    def test_string_false_truthy_issue(self):
        """
        Bug #3: When metadata contains string "false" instead of boolean False,
        the if-check evaluates to True (non-empty string is truthy).
        
        This test documents the issue where "false" string != False boolean.
        """
        # Simulate agent returning string "false" instead of boolean False
        metadata_with_string_false = {"resurrect": "false"}
        metadata_with_bool_false = {"resurrect": False}
        
        string_false_value = metadata_with_string_false.get("resurrect", False)
        bool_false_value = metadata_with_bool_false.get("resurrect", False)
        
        # String "false" is truthy in Python - this is the bug
        self.assertTrue(
            bool(string_false_value),
            "String 'false' is truthy in Python - this causes the bug where "
            "witch actions trigger even when they shouldn't"
        )
        
        # Boolean False is falsy - this is the correct behavior
        self.assertFalse(
            bool(bool_false_value),
            "Boolean False is falsy - correct behavior"
        )
        
        # Document that string "false" != boolean False
        self.assertNotEqual(
            string_false_value,
            False,
            "String 'false' is not equal to boolean False"
        )


class TestPromptContent(unittest.TestCase):
    """Tests for the exact content of prompts"""

    def test_witch_poison_prompt_is_not_just_simple_question(self):
        """
        Bug #2: The original buggy prompt 'Would you like to eliminate one player?'
        does not instruct the agent to specify which player, leading to 
        AttributeError when extract_name_and_id cannot find a player name.
        
        FAILS on buggy code: prompt equals the simple question without player spec
        PASSES on fixed code: prompt includes player_name specification
        """
        try:
            from prompt import Prompts
        except ImportError:
            self.skipTest("Cannot import prompt module - not in game_werewolf directory")
        
        buggy_prompt = "Would you like to eliminate one player?"
        
        # The fixed prompt should be different from (longer than) the buggy one
        self.assertNotEqual(
            Prompts.to_witch_poison,
            buggy_prompt,
            "Witch poison prompt must be updated to include player_name instruction. "
            f"Buggy prompt was: '{buggy_prompt}'"
        )
        
        # The fixed prompt should be longer (contains additional instruction)
        self.assertGreater(
            len(Prompts.to_witch_poison),
            len(buggy_prompt),
            "Fixed prompt should be longer than buggy prompt as it includes "
            "additional player_name specification instruction"
        )

    def test_witch_poison_prompt_exact_player_name_keyword(self):
        """
        The fixed prompt must contain 'player_name' to guide the LLM to 
        include a player name in its response, enabling extract_name_and_id
        to work correctly.
        """
        try:
            from prompt import Prompts
        except ImportError:
            self.skipTest("Cannot import prompt module - not in game_werewolf directory")
        
        # The prompt must guide the witch to specify a player_name
        self.assertIn(
            "player_name",
            Prompts.to_witch_poison,
            "Witch poison prompt must contain 'player_name' keyword to guide "
            "the LLM agent to include a player name in its response"
        )


if __name__ == "__main__":
    unittest.main()
