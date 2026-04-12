# Suggested file path: tests/test_regression_issue_785.py
"""
Regression tests for GitHub Issue #785 - Photobucket False Positive
and related issues fixed in PR #800.

These tests verify that sites known to produce false positives
(Photobucket, 4pda, CashMe, PokerStrategy, Instagram) have been
removed from the main data.json file.
"""

import json
import os
import pytest


def load_data_json():
    """Load the main data.json file used by sherlock."""
    # Try multiple possible paths relative to the test file
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock', 'resources', 'data.json'),
        os.path.join('sherlock', 'resources', 'data.json'),
        os.path.join('data', 'data.json'),
    ]
    
    for path in possible_paths:
        normalized = os.path.normpath(path)
        if os.path.exists(normalized):
            with open(normalized, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(
        f"Could not find data.json. Tried: {possible_paths}"
    )


def load_removed_sites_json():
    """Load the removed_sites.json file."""
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'removed_sites.json'),
        os.path.join('removed_sites.json'),
    ]
    
    for path in possible_paths:
        normalized = os.path.normpath(path)
        if os.path.exists(normalized):
            with open(normalized, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(
        f"Could not find removed_sites.json. Tried: {possible_paths}"
    )


class TestPhotobucketFalsePositiveRemoved:
    """Tests verifying false positive sites are removed from data.json (Issue #785)."""

    def test_photobucket_not_in_data_json(self):
        """
        Photobucket should NOT be in data.json because it returns false positives.
        Bug: Photobucket was present in data.json causing false positive results.
        Fix: Photobucket was removed from data.json and moved to removed_sites.json.
        """
        data = load_data_json()
        assert "Photobucket" not in data, (
            "Photobucket should have been removed from data.json due to false positives "
            "(Issue #785). It redirects random usernames to https://app.photobucket.com/explore"
        )

    def test_4pda_not_in_data_json(self):
        """
        4pda should NOT be in data.json because it returns false positives.
        Bug: 4pda was present in data.json causing false positive results.
        Fix: 4pda was removed from data.json and moved to removed_sites.json.
        """
        data = load_data_json()
        assert "4pda" not in data, (
            "4pda should have been removed from data.json due to false positives "
            "(Issue #784). Random usernames were reported as claimed."
        )

    def test_cashme_not_in_data_json(self):
        """
        CashMe should NOT be in data.json because it returns false positives.
        Bug: CashMe was present in data.json causing false positive results.
        Fix: CashMe was removed from data.json and moved to removed_sites.json.
        """
        data = load_data_json()
        assert "CashMe" not in data, (
            "CashMe should have been removed from data.json due to false positives "
            "(Issue #777)."
        )

    def test_pokerstrategy_not_in_data_json(self):
        """
        PokerStrategy should NOT be in data.json because it returns false positives.
        Bug: PokerStrategy was present in data.json causing false positive results.
        Fix: PokerStrategy was removed from data.json and moved to removed_sites.json.
        """
        data = load_data_json()
        assert "PokerStrategy" not in data, (
            "PokerStrategy should have been removed from data.json due to false positives "
            "(Issue #776)."
        )

    def test_instagram_not_in_data_json(self):
        """
        Instagram should NOT be in data.json because it returns false positives.
        Bug: Instagram was present in data.json causing false positive results.
        Fix: Instagram was removed from data.json and moved to removed_sites.json.
        """
        data = load_data_json()
        assert "Instagram" not in data, (
            "Instagram should have been removed from data.json due to false positives "
            "(Issue #764)."
        )


class TestRemovedSitesDocumented:
    """Tests verifying that removed sites are documented in removed_sites.json."""

    def test_photobucket_in_removed_sites_json(self):
        """
        Photobucket should be documented in removed_sites.json.
        After the fix, Photobucket should appear in the removed sites documentation.
        """
        removed = load_removed_sites_json()
        assert "Photobucket" in removed, (
            "Photobucket should be documented in removed_sites.json "
            "with the reason for its removal (false positives - Issue #785)."
        )

    def test_4pda_in_removed_sites_json(self):
        """
        4pda should be documented in removed_sites.json.
        """
        removed = load_removed_sites_json()
        assert "4pda" in removed, (
            "4pda should be documented in removed_sites.json "
            "with the reason for its removal (false positives - Issue #784)."
        )

    def test_cashme_in_removed_sites_json(self):
        """
        CashMe should be documented in removed_sites.json.
        """
        removed = load_removed_sites_json()
        assert "CashMe" in removed, (
            "CashMe should be documented in removed_sites.json "
            "with the reason for its removal (false positives - Issue #777)."
        )

    def test_pokerstrategy_in_removed_sites_json(self):
        """
        PokerStrategy should be documented in removed_sites.json.
        """
        removed = load_removed_sites_json()
        assert "PokerStrategy" in removed, (
            "PokerStrategy should be documented in removed_sites.json "
            "with the reason for its removal (false positives - Issue #776)."
        )

    def test_instagram_in_removed_sites_json(self):
        """
        Instagram should be documented in removed_sites.json.
        """
        removed = load_removed_sites_json()
        assert "Instagram" in removed, (
            "Instagram should be documented in removed_sites.json "
            "with the reason for its removal (false positives - Issue #764)."
        )


class TestPhotobucketUrlNotPresent:
    """Additional tests verifying the specific URLs of false positive sites are removed."""

    def test_photobucket_url_not_in_any_site(self):
        """
        The Photobucket URL pattern should not appear in data.json.
        """
        data = load_data_json()
        for site_name, site_data in data.items():
            url = site_data.get('url', '')
            assert 'photobucket.com/user' not in url, (
                f"Found Photobucket URL in site '{site_name}'. "
                "Photobucket should have been removed from data.json (Issue #785)."
            )

    def test_instagram_url_not_in_data_json(self):
        """
        The Instagram URL pattern (instagram.com/{}) should not appear in data.json.
        """
        data = load_data_json()
        for site_name, site_data in data.items():
            url = site_data.get('url', '')
            url_main = site_data.get('urlMain', '')
            if 'instagram.com' in url_main and 'instagram.com/{}' in url:
                pytest.fail(
                    f"Found Instagram entry '{site_name}' in data.json. "
                    "Instagram should have been removed from data.json (Issue #764)."
                )
