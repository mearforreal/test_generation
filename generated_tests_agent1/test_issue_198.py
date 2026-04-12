# tests/test_readme_content.py

"""
Regression test for GitHub Issue #198:
Typo in Chinese README - wrong date [2024-04-06] for v0.0.4 release
should be [2024-04-30].
"""

import os
import unittest


class TestReadmeZHContent(unittest.TestCase):
    """Tests to verify correct content in README_ZH.md (Chinese README)."""

    def setUp(self):
        """Set up path to README_ZH.md."""
        # Navigate from tests/ directory to repo root
        test_dir = os.path.dirname(os.path.abspath(__file__))
        repo_root = os.path.dirname(test_dir)
        self.readme_zh_path = os.path.join(repo_root, "README_ZH.md")

    def _read_readme_zh(self):
        """Read and return the content of README_ZH.md."""
        if not os.path.exists(self.readme_zh_path):
            self.skipTest(f"README_ZH.md not found at {self.readme_zh_path}")
        with open(self.readme_zh_path, "r", encoding="utf-8") as f:
            return f.read()

    def test_v004_release_date_is_2024_04_30_not_2024_04_06(self):
        """
        Verify that the v0.0.4 release date in README_ZH.md is [2024-04-30],
        not the incorrect [2024-04-06] (which was the bug).
        
        Buggy version: **[2024-04-06]** 我们现在发布了**AgentScope** v0.0.4版本！
        Fixed version: **[2024-04-30]** 我们现在发布了**AgentScope** v0.0.4版本！
        """
        content = self._read_readme_zh()
        
        # The correct date for v0.0.4 release should be 2024-04-30
        correct_entry = "**[2024-04-30]** 我们现在发布了**AgentScope** v0.0.4版本"
        self.assertIn(
            correct_entry,
            content,
            "README_ZH.md should contain '[2024-04-30]' as the release date "
            "for AgentScope v0.0.4, but it was not found. "
            "This indicates the typo bug (Issue #198) is still present."
        )

    def test_v004_release_not_dated_2024_04_06(self):
        """
        Verify that the v0.0.4 release entry does NOT use the wrong date [2024-04-06].
        
        The bug was that v0.0.4 was listed with date [2024-04-06] instead of [2024-04-30].
        """
        content = self._read_readme_zh()
        
        # The buggy entry that should NOT exist
        buggy_entry = "**[2024-04-06]** 我们现在发布了**AgentScope** v0.0.4版本"
        self.assertNotIn(
            buggy_entry,
            content,
            "README_ZH.md contains the incorrect date '[2024-04-06]' for "
            "the AgentScope v0.0.4 release. The correct date should be "
            "'[2024-04-30]'. This is the typo bug reported in Issue #198."
        )


class TestReadmeMDContent(unittest.TestCase):
    """Tests to verify correct content in README.md (English README)."""

    def setUp(self):
        """Set up path to README.md."""
        test_dir = os.path.dirname(os.path.abspath(__file__))
        repo_root = os.path.dirname(test_dir)
        self.readme_path = os.path.join(repo_root, "README.md")

    def _read_readme(self):
        """Read and return the content of README.md."""
        if not os.path.exists(self.readme_path):
            self.skipTest(f"README.md not found at {self.readme_path}")
        with open(self.readme_path, "r", encoding="utf-8") as f:
            return f.read()

    def test_llama3_entry_does_not_have_new_icon(self):
        """
        Verify that the [2024-04-19] Llama3 entry in README.md does NOT
        include the 'new' image icon (which was removed in the fix).
        
        The fix removed the <img> 'new' icon from older news entries.
        """
        content = self._read_readme()
        
        # After the fix, the [2024-04-19] entry should start with "- **[2024-04-19]**"
        # not with "- <img src=.../>**[2024-04-19]**"
        # Check that the Llama3 entry exists without the new icon
        correct_llama3_entry = "- **[2024-04-19]** AgentScope supports Llama3 now"
        self.assertIn(
            correct_llama3_entry,
            content,
            "README.md should have the [2024-04-19] Llama3 entry without "
            "the 'new' image icon (the icon was removed in the fix)."
        )

    def test_v003_release_entry_does_not_have_new_icon(self):
        """
        Verify that the [2024-04-06] v0.0.3 release entry in README.md does NOT
        include the 'new' image icon (which was removed in the fix).
        """
        content = self._read_readme()
        
        correct_v003_entry = "- **[2024-04-06]** We release **AgentScope** v0.0.3 now"
        self.assertIn(
            correct_v003_entry,
            content,
            "README.md should have the [2024-04-06] v0.0.3 release entry "
            "without the 'new' image icon (the icon was removed in the fix)."
        )


if __name__ == "__main__":
    unittest.main()
