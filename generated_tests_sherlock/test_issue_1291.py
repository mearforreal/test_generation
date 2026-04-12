# Suggested file path: tests/test_furaffinity_site.py

"""
Regression test for GitHub Issue #1291 / PR #1416:
Verifies that Furaffinity is present in sherlock/resources/data.json
and NOT present in removed_sites.json.
"""

import json
import os
import pytest


# Paths relative to the project root
DATA_JSON_PATH = os.path.join(
    os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'
)
REMOVED_SITES_JSON_PATH = os.path.join(
    os.path.dirname(__file__), '..', 'removed_sites.json'
)


def load_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestFuraffinityPresenceInDataJson:
    """Tests that furaffinity has been added to the main data.json."""

    def test_furaffinity_exists_in_data_json(self):
        """
        FAILS on buggy code (furaffinity missing from data.json).
        PASSES on fixed code (furaffinity added to data.json).
        """
        data = load_json(DATA_JSON_PATH)
        assert 'furaffinity' in data, (
            "Expected 'furaffinity' to be present in sherlock/resources/data.json "
            "but it was not found. This site should have been added as part of PR #1416."
        )

    def test_furaffinity_has_correct_url(self):
        """
        Verifies the furaffinity entry has the correct URL format.
        FAILS on buggy code, PASSES on fixed code.
        """
        data = load_json(DATA_JSON_PATH)
        assert 'furaffinity' in data, (
            "'furaffinity' not found in data.json"
        )
        entry = data['furaffinity']
        assert entry.get('url') == 'https://www.furaffinity.net/user/{}', (
            f"Expected URL 'https://www.furaffinity.net/user/{{}}' but got '{entry.get('url')}'"
        )

    def test_furaffinity_has_correct_url_main(self):
        """
        Verifies the furaffinity entry has the correct urlMain.
        FAILS on buggy code, PASSES on fixed code.
        """
        data = load_json(DATA_JSON_PATH)
        assert 'furaffinity' in data, (
            "'furaffinity' not found in data.json"
        )
        entry = data['furaffinity']
        assert entry.get('urlMain') == 'https://www.furaffinity.net', (
            f"Expected urlMain 'https://www.furaffinity.net' but got '{entry.get('urlMain')}'"
        )

    def test_furaffinity_has_error_type_message(self):
        """
        Verifies the furaffinity entry uses 'message' errorType.
        FAILS on buggy code, PASSES on fixed code.
        """
        data = load_json(DATA_JSON_PATH)
        assert 'furaffinity' in data, (
            "'furaffinity' not found in data.json"
        )
        entry = data['furaffinity']
        assert entry.get('errorType') == 'message', (
            f"Expected errorType 'message' but got '{entry.get('errorType')}'"
        )

    def test_furaffinity_has_error_msg(self):
        """
        Verifies the furaffinity entry has an errorMsg field.
        FAILS on buggy code, PASSES on fixed code.
        """
        data = load_json(DATA_JSON_PATH)
        assert 'furaffinity' in data, (
            "'furaffinity' not found in data.json"
        )
        entry = data['furaffinity']
        assert 'errorMsg' in entry, (
            "Expected 'errorMsg' field in furaffinity entry but it was not found."
        )
        assert entry['errorMsg'], (
            "Expected non-empty 'errorMsg' in furaffinity entry."
        )

    def test_furaffinity_has_username_claimed(self):
        """
        Verifies the furaffinity entry has a username_claimed field.
        FAILS on buggy code, PASSES on fixed code.
        """
        data = load_json(DATA_JSON_PATH)
        assert 'furaffinity' in data, (
            "'furaffinity' not found in data.json"
        )
        entry = data['furaffinity']
        assert 'username_claimed' in entry, (
            "Expected 'username_claimed' field in furaffinity entry."
        )

    def test_furaffinity_has_username_unclaimed(self):
        """
        Verifies the furaffinity entry has a username_unclaimed field.
        FAILS on buggy code, PASSES on fixed code.
        """
        data = load_json(DATA_JSON_PATH)
        assert 'furaffinity' in data, (
            "'furaffinity' not found in data.json"
        )
        entry = data['furaffinity']
        assert 'username_unclaimed' in entry, (
            "Expected 'username_unclaimed' field in furaffinity entry."
        )


class TestFuraffinityRemovedFromRemovedSites:
    """Tests that furaffinity has been removed from removed_sites.json."""

    def test_furaffinity_not_in_removed_sites_json(self):
        """
        FAILS on buggy code (furaffinity present in removed_sites.json).
        PASSES on fixed code (furaffinity removed from removed_sites.json).
        """
        if not os.path.exists(REMOVED_SITES_JSON_PATH):
            pytest.skip("removed_sites.json not found, skipping test.")

        removed = load_json(REMOVED_SITES_JSON_PATH)
        assert 'furaffinity' not in removed, (
            "Found 'furaffinity' in removed_sites.json but it should have been "
            "removed as part of PR #1416 (the site was re-added to data.json)."
        )


class TestFuraffinityRemovedSitesMd:
    """Tests that furaffinity section has been removed from removed_sites.md."""

    REMOVED_SITES_MD_PATH = os.path.join(
        os.path.dirname(__file__), '..', 'removed_sites.md'
    )

    def test_furaffinity_section_not_in_removed_sites_md(self):
        """
        FAILS on buggy code (furaffinity documented in removed_sites.md).
        PASSES on fixed code (furaffinity section removed from removed_sites.md).
        """
        if not os.path.exists(self.REMOVED_SITES_MD_PATH):
            pytest.skip("removed_sites.md not found, skipping test.")

        with open(self.REMOVED_SITES_MD_PATH, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check that the Furaffinity heading is not present
        assert '## Furaffinity' not in content, (
            "Found '## Furaffinity' section in removed_sites.md but it should have been "
            "removed as part of PR #1416."
        )

    def test_furaffinity_url_not_in_removed_sites_md(self):
        """
        Verifies the furaffinity URL is not listed in removed_sites.md.
        FAILS on buggy code, PASSES on fixed code.
        """
        if not os.path.exists(self.REMOVED_SITES_MD_PATH):
            pytest.skip("removed_sites.md not found, skipping test.")

        with open(self.REMOVED_SITES_MD_PATH, 'r', encoding='utf-8') as f:
            content = f.read()

        # The removed_sites.md should not contain the furaffinity URL block
        assert 'furaffinity.net/user/' not in content, (
            "Found 'furaffinity.net/user/' in removed_sites.md but it should have been "
            "removed as part of PR #1416."
        )
