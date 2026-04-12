# Suggested file path: tests/test_regression_issue_776_pokerstrategy_false_positive.py

"""
Regression tests for GitHub Issue #776 and PR #800.

These tests verify that sites known to produce false positives
(PokerStrategy, Instagram, Photobucket, 4pda, CashMe) have been
removed from the active data.json site list.

- FAILS on buggy code (sites still present in data.json)
- PASSES on fixed code (sites removed from data.json)
"""

import json
import os
import unittest


def load_data_json():
    """Load the sherlock data.json file."""
    # Try multiple possible locations
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data.json'),
        os.path.join('sherlock', 'resources', 'data.json'),
        os.path.join('data.json'),
    ]
    
    for path in possible_paths:
        normalized = os.path.normpath(path)
        if os.path.exists(normalized):
            with open(normalized, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(
        "Could not find data.json in expected locations: {}".format(possible_paths)
    )


class TestFalsePositiveSitesRemoved(unittest.TestCase):
    """
    Regression tests verifying that sites causing false positives
    have been removed from the active data.json configuration.
    
    Related to Issue #776 (pokerstrategy.org 100% false positive)
    and PR #800 (removal of false positive sites).
    """

    @classmethod
    def setUpClass(cls):
        """Load data.json once for all tests."""
        cls.data = load_data_json()

    def test_pokerstrategy_removed_from_data_json(self):
        """
        PokerStrategy should NOT be in data.json.
        
        Issue #776: pokerstrategy.org causes 100% false positives due to
        redirect to pokerstrategy.org/russia for Russian users.
        """
        self.assertNotIn(
            'PokerStrategy',
            self.data,
            "PokerStrategy is still in data.json but should have been removed "
            "due to false positives (Issue #776). It redirects all Russian users "
            "to pokerstrategy.org/russia, causing every username to appear claimed."
        )

    def test_instagram_removed_from_data_json(self):
        """
        Instagram should NOT be in data.json.
        
        Issue #764: Instagram returns false positives.
        """
        self.assertNotIn(
            'Instagram',
            self.data,
            "Instagram is still in data.json but should have been removed "
            "due to false positives (Issue #764)."
        )

    def test_photobucket_removed_from_data_json(self):
        """
        Photobucket should NOT be in data.json.
        
        Issue #785: Photobucket returns false positives.
        """
        self.assertNotIn(
            'Photobucket',
            self.data,
            "Photobucket is still in data.json but should have been removed "
            "due to false positives (Issue #785)."
        )

    def test_4pda_removed_from_data_json(self):
        """
        4pda should NOT be in data.json.
        
        Issue #784: 4pda returns false positives.
        """
        self.assertNotIn(
            '4pda',
            self.data,
            "4pda is still in data.json but should have been removed "
            "due to false positives (Issue #784)."
        )

    def test_cashme_removed_from_data_json(self):
        """
        CashMe should NOT be in data.json.
        
        Issue #777: CashMe returns false positives.
        """
        self.assertNotIn(
            'CashMe',
            self.data,
            "CashMe is still in data.json but should have been removed "
            "due to false positives (Issue #777)."
        )

    def test_pokerstrategy_url_not_present(self):
        """
        Verify that no entry in data.json points to pokerstrategy.net user profiles.
        
        This catches the specific URL pattern from Issue #776.
        """
        pokerstrategy_urls = [
            site_name for site_name, site_data in self.data.items()
            if 'pokerstrategy' in site_data.get('url', '').lower()
        ]
        self.assertEqual(
            pokerstrategy_urls,
            [],
            "Found entries in data.json with pokerstrategy URLs: {}. "
            "These should have been removed due to false positives.".format(
                pokerstrategy_urls
            )
        )

    def test_no_false_positive_sites_present(self):
        """
        Combined test: none of the known false positive sites from PR #800
        should be present in data.json.
        """
        false_positive_sites = ['PokerStrategy', 'Instagram', 'Photobucket', '4pda', 'CashMe']
        
        sites_still_present = [
            site for site in false_positive_sites
            if site in self.data
        ]
        
        self.assertEqual(
            sites_still_present,
            [],
            "The following sites known to cause false positives are still "
            "present in data.json and should be removed (PR #800): {}".format(
                sites_still_present
            )
        )


class TestRemovedSitesDocumentation(unittest.TestCase):
    """
    Tests verifying that removed sites are documented in removed_sites.json
    and/or removed_sites.md.
    """

    def _load_removed_sites_json(self):
        """Load removed_sites.json if it exists."""
        possible_paths = [
            os.path.join(os.path.dirname(__file__), '..', 'removed_sites.json'),
            os.path.join('removed_sites.json'),
        ]
        for path in possible_paths:
            normalized = os.path.normpath(path)
            if os.path.exists(normalized):
                with open(normalized, 'r', encoding='utf-8') as f:
                    return json.load(f)
        return None

    def test_pokerstrategy_documented_in_removed_sites(self):
        """
        PokerStrategy should be documented in removed_sites.json
        after being removed from data.json.
        """
        removed = self._load_removed_sites_json()
        if removed is None:
            self.skipTest("removed_sites.json not found")
        
        self.assertIn(
            'PokerStrategy',
            removed,
            "PokerStrategy should be documented in removed_sites.json "
            "since it was removed from data.json due to false positives."
        )

    def test_instagram_documented_in_removed_sites(self):
        """
        Instagram should be documented in removed_sites.json
        after being removed from data.json.
        """
        removed = self._load_removed_sites_json()
        if removed is None:
            self.skipTest("removed_sites.json not found")
        
        self.assertIn(
            'Instagram',
            removed,
            "Instagram should be documented in removed_sites.json "
            "since it was removed from data.json due to false positives."
        )

    def test_photobucket_documented_in_removed_sites(self):
        """
        Photobucket should be documented in removed_sites.json
        after being removed from data.json.
        """
        removed = self._load_removed_sites_json()
        if removed is None:
            self.skipTest("removed_sites.json not found")
        
        self.assertIn(
            'Photobucket',
            removed,
            "Photobucket should be documented in removed_sites.json "
            "since it was removed from data.json due to false positives."
        )

    def test_4pda_documented_in_removed_sites(self):
        """
        4pda should be documented in removed_sites.json
        after being removed from data.json.
        """
        removed = self._load_removed_sites_json()
        if removed is None:
            self.skipTest("removed_sites.json not found")
        
        self.assertIn(
            '4pda',
            removed,
            "4pda should be documented in removed_sites.json "
            "since it was removed from data.json due to false positives."
        )

    def test_cashme_documented_in_removed_sites(self):
        """
        CashMe should be documented in removed_sites.json
        after being removed from data.json.
        """
        removed = self._load_removed_sites_json()
        if removed is None:
            self.skipTest("removed_sites.json not found")
        
        self.assertIn(
            'CashMe',
            removed,
            "CashMe should be documented in removed_sites.json "
            "since it was removed from data.json due to false positives."
        )


if __name__ == '__main__':
    unittest.main()
