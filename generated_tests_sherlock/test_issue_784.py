# Suggested file path: tests/test_regression_issue_784.py
"""
Regression tests for GitHub Issue #784 - 4PDA false positive
and related false positive sites removed in PR #800.

These tests verify that sites known to produce false positives
(4pda, Instagram, CashMe, Photobucket, PokerStrategy) are NOT
present in the active data.json site list.
"""

import json
import os
import pytest


def load_data_json():
    """Load the sherlock data.json file."""
    # Try multiple possible paths
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'resources', 'data.json'),
        os.path.join(os.path.dirname(os.path.dirname(__file__)), 'sherlock', 'resources', 'data.json'),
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
        os.path.join(os.path.dirname(os.path.dirname(__file__)), 'removed_sites.json'),
    ]
    
    for path in possible_paths:
        normalized = os.path.normpath(path)
        if os.path.exists(normalized):
            with open(normalized, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    return None  # removed_sites.json may not exist in all versions


class TestFalsePositiveSitesRemovedFromDataJson:
    """
    Tests verifying that sites known to produce false positives
    have been removed from the active data.json.
    
    These sites were reported in issues #784, #764, #777, #776, #785
    and removed in PR #800.
    """

    def setup_method(self):
        """Load data.json before each test."""
        self.data = load_data_json()

    def test_4pda_not_in_active_sites(self):
        """
        Regression test for issue #784.
        4pda.ru was returning false positives for random/nonexistent usernames.
        It should be removed from data.json.
        """
        assert "4pda" not in self.data, (
            "4pda is present in data.json but it produces false positives. "
            "See GitHub issue #784. It should be in removed_sites.json instead."
        )

    def test_instagram_not_in_active_sites(self):
        """
        Regression test for issue #764.
        Instagram was returning false positives.
        It should be removed from data.json.
        """
        assert "Instagram" not in self.data, (
            "Instagram is present in data.json but it produces false positives. "
            "See GitHub issue #764. It should be in removed_sites.json instead."
        )

    def test_cashme_not_in_active_sites(self):
        """
        Regression test for issue #777.
        CashMe was returning false positives.
        It should be removed from data.json.
        """
        assert "CashMe" not in self.data, (
            "CashMe is present in data.json but it produces false positives. "
            "See GitHub issue #777. It should be in removed_sites.json instead."
        )

    def test_photobucket_not_in_active_sites(self):
        """
        Regression test for issue #785.
        Photobucket was returning false positives.
        It should be removed from data.json.
        """
        assert "Photobucket" not in self.data, (
            "Photobucket is present in data.json but it produces false positives. "
            "See GitHub issue #785. It should be in removed_sites.json instead."
        )

    def test_pokerstrategy_not_in_active_sites(self):
        """
        Regression test for issue #776.
        PokerStrategy was returning false positives.
        It should be removed from data.json.
        """
        assert "PokerStrategy" not in self.data, (
            "PokerStrategy is present in data.json but it produces false positives. "
            "See GitHub issue #776. It should be in removed_sites.json instead."
        )


class TestFalsePositiveSitesInRemovedSitesJson:
    """
    Tests verifying that sites known to produce false positives
    have been added to removed_sites.json for documentation.
    """

    def setup_method(self):
        """Load removed_sites.json before each test."""
        self.removed_data = load_removed_sites_json()

    def test_removed_sites_json_exists(self):
        """removed_sites.json should exist to document removed sites."""
        assert self.removed_data is not None, (
            "removed_sites.json does not exist. "
            "This file should document sites removed due to false positives."
        )

    def test_4pda_documented_in_removed_sites(self):
        """
        4pda should be documented in removed_sites.json
        after being removed from data.json due to false positives (#784).
        """
        if self.removed_data is None:
            pytest.skip("removed_sites.json not found")
        
        assert "4pda" in self.removed_data, (
            "4pda is not documented in removed_sites.json. "
            "After removing it from data.json due to false positives (#784), "
            "it should be added to removed_sites.json."
        )

    def test_instagram_documented_in_removed_sites(self):
        """
        Instagram should be documented in removed_sites.json
        after being removed from data.json due to false positives (#764).
        """
        if self.removed_data is None:
            pytest.skip("removed_sites.json not found")
        
        assert "Instagram" in self.removed_data, (
            "Instagram is not documented in removed_sites.json. "
            "After removing it from data.json due to false positives (#764), "
            "it should be added to removed_sites.json."
        )

    def test_cashme_documented_in_removed_sites(self):
        """
        CashMe should be documented in removed_sites.json
        after being removed from data.json due to false positives (#777).
        """
        if self.removed_data is None:
            pytest.skip("removed_sites.json not found")
        
        assert "CashMe" in self.removed_data, (
            "CashMe is not documented in removed_sites.json. "
            "After removing it from data.json due to false positives (#777), "
            "it should be added to removed_sites.json."
        )

    def test_photobucket_documented_in_removed_sites(self):
        """
        Photobucket should be documented in removed_sites.json
        after being removed from data.json due to false positives (#785).
        """
        if self.removed_data is None:
            pytest.skip("removed_sites.json not found")
        
        assert "Photobucket" in self.removed_data, (
            "Photobucket is not documented in removed_sites.json. "
            "After removing it from data.json due to false positives (#785), "
            "it should be added to removed_sites.json."
        )

    def test_pokerstrategy_documented_in_removed_sites(self):
        """
        PokerStrategy should be documented in removed_sites.json
        after being removed from data.json due to false positives (#776).
        """
        if self.removed_data is None:
            pytest.skip("removed_sites.json not found")
        
        assert "PokerStrategy" in self.removed_data, (
            "PokerStrategy is not documented in removed_sites.json. "
            "After removing it from data.json due to false positives (#776), "
            "it should be added to removed_sites.json."
        )


class TestDataJsonIntegrity:
    """
    Additional integrity tests for data.json to ensure
    the false positive sites are truly gone.
    """

    def setup_method(self):
        """Load data.json before each test."""
        self.data = load_data_json()

    def test_no_4pda_url_in_any_site(self):
        """
        No site in data.json should reference 4pda.ru URLs,
        as this site is known to produce false positives.
        """
        for site_name, site_data in self.data.items():
            url = site_data.get('url', '')
            url_main = site_data.get('urlMain', '')
            url_probe = site_data.get('urlProbe', '')
            
            assert '4pda.ru' not in url, (
                f"Site '{site_name}' references 4pda.ru in its URL. "
                "4pda was removed due to false positives (issue #784)."
            )
            assert '4pda.ru' not in url_main, (
                f"Site '{site_name}' references 4pda.ru in its urlMain. "
                "4pda was removed due to false positives (issue #784)."
            )
            assert '4pda.ru' not in url_probe, (
                f"Site '{site_name}' references 4pda.ru in its urlProbe. "
                "4pda was removed due to false positives (issue #784)."
            )

    def test_no_instagram_url_in_active_sites(self):
        """
        No site in data.json should reference instagram.com URLs,
        as Instagram is known to produce false positives.
        """
        for site_name, site_data in self.data.items():
            url = site_data.get('url', '')
            url_main = site_data.get('urlMain', '')
            
            assert 'instagram.com' not in url, (
                f"Site '{site_name}' references instagram.com in its URL. "
                "Instagram was removed due to false positives (issue #764)."
            )
            assert 'instagram.com' not in url_main, (
                f"Site '{site_name}' references instagram.com in its urlMain. "
                "Instagram was removed due to false positives (issue #764)."
            )
