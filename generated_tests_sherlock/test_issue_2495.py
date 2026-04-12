# Suggested file path: tests/test_regression_issue_2495.py

"""
Regression tests for GitHub Issue #2495 and related PR #2493 fixes.
Tests verify:
1. README.md uses valid HTML attribute syntax: align="center" (quoted)
2. data.json is valid JSON (no trailing comma bug)
3. data.json does not contain TorrentGalaxy entry (removed)
4. data.json contains Pychess entry (added)
"""

import json
import os
import re
import pytest


def get_project_root():
    """Get the project root directory."""
    # Walk up from current file to find project root
    current = os.path.dirname(os.path.abspath(__file__))
    # Try going up one level if we're in a tests/ directory
    for _ in range(3):
        if os.path.exists(os.path.join(current, 'docs', 'README.md')):
            return current
        current = os.path.dirname(current)
    # Fallback to current working directory
    return os.getcwd()


PROJECT_ROOT = get_project_root()
README_PATH = os.path.join(PROJECT_ROOT, 'docs', 'README.md')
DATA_JSON_PATH = os.path.join(PROJECT_ROOT, 'sherlock_project', 'resources', 'data.json')


class TestReadmeSyntax:
    """Tests for README.md HTML syntax correctness."""

    def test_readme_exists(self):
        """Ensure README.md exists at the expected path."""
        assert os.path.exists(README_PATH), f"README.md not found at {README_PATH}"

    def test_p_align_attribute_uses_quoted_value(self):
        """
        Regression test for Issue #2495:
        <p align=center> is not valid HTML syntax.
        The attribute value must be quoted: <p align="center">
        
        FAILS on buggy code: <p align=center>
        PASSES on fixed code: <p align="center">
        """
        with open(README_PATH, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check that unquoted align=center does NOT exist
        unquoted_pattern = r'<p\s+align=center\b'
        matches = re.findall(unquoted_pattern, content, re.IGNORECASE)
        assert len(matches) == 0, (
            f"Found invalid HTML syntax '<p align=center>' (unquoted attribute) "
            f"in README.md. Should be '<p align=\"center\">'. "
            f"Found {len(matches)} occurrence(s)."
        )

    def test_p_align_attribute_is_properly_quoted(self):
        """
        Verify that when align attribute is used on <p> tags, it uses quoted values.
        
        FAILS on buggy code: <p align=center>
        PASSES on fixed code: <p align="center">
        """
        with open(README_PATH, 'r', encoding='utf-8') as f:
            content = f.read()

        # Find all <p> tags with align attribute
        p_align_pattern = r'<p\s+align=["\']?([^"\'>\s]+)["\']?'
        matches = re.findall(p_align_pattern, content, re.IGNORECASE)

        # Verify the first occurrence uses quoted syntax
        # The fix changes line 1 from <p align=center> to <p align="center">
        quoted_pattern = r'<p\s+align="center">'
        unquoted_pattern = r'<p\s+align=center>'

        unquoted_matches = re.findall(unquoted_pattern, content, re.IGNORECASE)
        assert unquoted_matches == [], (
            f"README.md contains unquoted HTML attribute: '<p align=center>'. "
            f"This is invalid HTML. Use '<p align=\"center\">' instead."
        )

    def test_readme_first_p_tag_has_valid_syntax(self):
        """
        Test specifically that the first <p> tag in README.md has valid HTML.
        The bug was on line 1: <p align=center> should be <p align="center">
        
        FAILS on buggy code (first line is <p align=center>)
        PASSES on fixed code (first line is <p align="center">)
        """
        with open(README_PATH, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        # Find the first line containing a <p> tag with align
        for i, line in enumerate(lines):
            if '<p' in line and 'align' in line:
                # This should use quoted attribute
                assert 'align="center"' in line or "align='center'" in line, (
                    f"Line {i + 1} contains invalid HTML attribute syntax: {line.strip()!r}. "
                    f"Expected quoted attribute value like align=\"center\"."
                )
                break


class TestDataJson:
    """Tests for sherlock_project/resources/data.json correctness."""

    def _load_data_json(self):
        """Load and parse data.json, raising assertion error if it fails."""
        assert os.path.exists(DATA_JSON_PATH), f"data.json not found at {DATA_JSON_PATH}"
        with open(DATA_JSON_PATH, 'r', encoding='utf-8') as f:
            content = f.read()
        return content

    def test_data_json_is_valid_json(self):
        """
        Regression test: data.json must be valid JSON.
        The buggy version had a trailing comma in the CashApp entry:
          "username_claimed": "hotdiggitydog",  <- trailing comma (invalid JSON)
        
        FAILS on buggy code (trailing comma makes JSON invalid)
        PASSES on fixed code (trailing comma removed)
        """
        content = self._load_data_json()
        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            pytest.fail(
                f"data.json contains invalid JSON syntax: {e}. "
                f"This may be caused by a trailing comma in an object."
            )
        assert isinstance(data, dict), "data.json should parse to a dictionary"

    def test_cash_app_entry_no_trailing_comma(self):
        """
        Regression test: The CashApp entry had a trailing comma after username_claimed.
        
        Buggy: "username_claimed": "hotdiggitydog",
        Fixed: "username_claimed": "hotdiggitydog"
        
        FAILS on buggy code (trailing comma = invalid JSON)
        PASSES on fixed code
        """
        content = self._load_data_json()

        # If it parses successfully, there's no trailing comma issue
        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            pytest.fail(
                f"data.json is not valid JSON (likely trailing comma issue): {e}"
            )

        # Verify CashApp entry exists and is properly structured
        assert "Cash App" in data or any(
            k.lower().replace(' ', '') == 'cashapp' for k in data.keys()
        ), "CashApp entry should exist in data.json"

    def test_torrentgalaxy_removed_from_data_json(self):
        """
        Regression test: TorrentGalaxy should be removed from data.json
        as the site went offline and hasn't come back.
        
        FAILS on buggy code (TorrentGalaxy entry exists)
        PASSES on fixed code (TorrentGalaxy entry removed)
        """
        content = self._load_data_json()
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            pytest.skip("data.json is not valid JSON, skipping this check")

        assert "TorrentGalaxy" not in data, (
            "TorrentGalaxy should have been removed from data.json "
            "as the site appears to have gone offline."
        )

    def test_pychess_added_to_data_json(self):
        """
        Regression test: Pychess should be added to data.json.
        
        FAILS on buggy code (Pychess entry does not exist)
        PASSES on fixed code (Pychess entry added)
        """
        content = self._load_data_json()
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            pytest.skip("data.json is not valid JSON, skipping this check")

        assert "Pychess" in data, (
            "Pychess entry should have been added to data.json. "
            "Expected entry with url 'https://www.pychess.org/@/{}'"
        )

    def test_pychess_entry_has_correct_fields(self):
        """
        Verify that the Pychess entry in data.json has the correct fields.
        
        FAILS on buggy code (Pychess entry does not exist)
        PASSES on fixed code
        """
        content = self._load_data_json()
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            pytest.skip("data.json is not valid JSON, skipping this check")

        if "Pychess" not in data:
            pytest.fail("Pychess entry not found in data.json")

        pychess = data["Pychess"]
        assert pychess.get("errorType") == "message", \
            "Pychess errorType should be 'message'"
        assert pychess.get("errorMsg") == "404", \
            "Pychess errorMsg should be '404'"
        assert "pychess.org" in pychess.get("url", ""), \
            "Pychess url should contain 'pychess.org'"
        assert pychess.get("username_claimed") == "gbtami", \
            "Pychess username_claimed should be 'gbtami'"


class TestRemovedSitesMd:
    """Tests for docs/removed-sites.md correctness."""

    REMOVED_SITES_PATH = os.path.join(PROJECT_ROOT, 'docs', 'removed-sites.md')

    def test_torrentgalaxy_documented_in_removed_sites(self):
        """
        TorrentGalaxy should be documented in removed-sites.md after being removed.
        
        FAILS on buggy code (TorrentGalaxy not in removed-sites.md)
        PASSES on fixed code (TorrentGalaxy added to removed-sites.md)
        """
        if not os.path.exists(self.REMOVED_SITES_PATH):
            pytest.skip(f"removed-sites.md not found at {self.REMOVED_SITES_PATH}")

        with open(self.REMOVED_SITES_PATH, 'r', encoding='utf-8') as f:
            content = f.read()

        assert "TorrentGalaxy" in content, (
            "TorrentGalaxy should be documented in removed-sites.md "
            "after being removed from data.json"
        )
