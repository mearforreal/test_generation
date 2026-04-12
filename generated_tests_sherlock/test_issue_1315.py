# Suggested file path: tests/test_regression_issue_1315_false_positives.py

"""
Regression tests for GitHub Issue #1315 (fiverr false positive) and PR #1326.

These tests verify that sites known to produce false positives have been removed
from the active data.json and moved to removed_sites.json.

Tests FAIL on buggy code (sites present in data.json) and PASS on fixed code
(sites removed from data.json).
"""

import json
import os
import unittest


def load_data_json():
    """Load the main sherlock data.json file."""
    # Try multiple possible paths
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'resources', 'data.json'),
        'sherlock/resources/data.json',
        'data.json',
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(
        "Could not find data.json. Tried: " + ", ".join(possible_paths)
    )


def load_removed_sites_json():
    """Load the removed_sites.json file."""
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'removed_sites.json'),
        'removed_sites.json',
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(
        "Could not find removed_sites.json. Tried: " + ", ".join(possible_paths)
    )


class TestFalsePositiveSitesRemovedFromDataJson(unittest.TestCase):
    """
    Regression tests ensuring that sites known to produce false positives
    (issue #1315 and related) are NOT present in the active data.json.
    
    Each test FAILS if the site is still in data.json (buggy state) and
    PASSES if the site has been removed (fixed state).
    """

    @classmethod
    def setUpClass(cls):
        cls.data = load_data_json()

    def test_fiverr_related_capfriendly_not_in_data_json(self):
        """
        CapFriendly always shows that a username exists even though it doesn't,
        causing false positives. It must be removed from data.json.
        """
        self.assertNotIn(
            'CapFriendly',
            self.data,
            "CapFriendly is in data.json but it produces false positives and should be removed. "
            "See issue #1315 / PR #1326."
        )

    def test_gab_not_in_data_json(self):
        """
        Gab returns false positives because they now use CloudFlare.
        It must be removed from data.json.
        """
        self.assertNotIn(
            'Gab',
            self.data,
            "Gab is in data.json but it produces false positives and should be removed. "
            "See issue #1315 / PR #1326."
        )

    def test_venmo_not_in_data_json(self):
        """
        Venmo returns false positives. It must be removed from data.json.
        """
        self.assertNotIn(
            'Venmo',
            self.data,
            "Venmo is in data.json but it produces false positives and should be removed. "
            "See issue #1315 / PR #1326."
        )

    def test_fancentro_not_in_data_json(self):
        """
        FanCentro returns false positives. It must be removed from data.json.
        """
        self.assertNotIn(
            'FanCentro',
            self.data,
            "FanCentro is in data.json but it produces false positives and should be removed. "
            "See issue #1315 / PR #1326."
        )

    def test_snapchat_not_in_data_json(self):
        """
        Snapchat returns false positives. It must be removed from data.json.
        """
        self.assertNotIn(
            'Snapchat',
            self.data,
            "Snapchat is in data.json but it produces false positives and should be removed. "
            "See issue #1315 / PR #1326."
        )

    def test_chess_not_in_data_json(self):
        """
        Chess.com returns false positives. It must be removed from data.json.
        """
        self.assertNotIn(
            'Chess',
            self.data,
            "Chess is in data.json but it produces false positives and should be removed. "
            "See issue #1315 / PR #1326."
        )

    def test_codeforces_not_in_data_json(self):
        """
        Codeforces returns false positives. It must be removed from data.json.
        """
        self.assertNotIn(
            'Codeforces',
            self.data,
            "Codeforces is in data.json but it produces false positives and should be removed. "
            "See issue #1315 / PR #1326."
        )

    def test_smashcast_not_in_data_json(self):
        """
        Smashcast is down and returns false positives. It must be removed from data.json.
        """
        self.assertNotIn(
            'Smashcast',
            self.data,
            "Smashcast is in data.json but it produces false positives and should be removed. "
            "See issue #1315 / PR #1326."
        )

    def test_countable_not_in_data_json(self):
        """
        Countable returns false positives. It must be removed from data.json.
        """
        self.assertNotIn(
            'Countable',
            self.data,
            "Countable is in data.json but it produces false positives and should be removed. "
            "See issue #1315 / PR #1326."
        )

    def test_spotify_not_in_data_json(self):
        """
        Spotify returns false positives. It must be removed from data.json.
        """
        self.assertNotIn(
            'Spotify',
            self.data,
            "Spotify is in data.json but it produces false positives and should be removed. "
            "See issue #1315 / PR #1326."
        )

    def test_steam_not_in_data_json(self):
        """
        Steam returns false positives. It must be removed from data.json.
        """
        self.assertNotIn(
            'Steam',
            self.data,
            "Steam is in data.json but it produces false positives and should be removed. "
            "See issue #1315 / PR #1326."
        )

    def test_raidforums_not_in_data_json(self):
        """
        Raidforums is now run by the FBI and returns false positives.
        It must be removed from data.json.
        """
        self.assertNotIn(
            'Raidforums',
            self.data,
            "Raidforums is in data.json but it produces false positives and should be removed. "
            "See issue #1315 / PR #1326."
        )


class TestFalsePositiveSitesMovedToRemovedSitesJson(unittest.TestCase):
    """
    Regression tests ensuring that the false-positive sites have been properly
    documented in removed_sites.json after being removed from data.json.
    
    These tests PASS on the fixed code (sites present in removed_sites.json).
    They would also pass if removed_sites.json doesn't exist yet, since the 
    primary regression is about data.json.
    """

    @classmethod
    def setUpClass(cls):
        try:
            cls.removed = load_removed_sites_json()
        except FileNotFoundError:
            cls.removed = {}

    def test_capfriendly_in_removed_sites_json(self):
        """CapFriendly should be documented in removed_sites.json."""
        self.assertIn(
            'CapFriendly',
            self.removed,
            "CapFriendly should be present in removed_sites.json after being removed from data.json."
        )

    def test_gab_in_removed_sites_json(self):
        """Gab should be documented in removed_sites.json."""
        self.assertIn(
            'Gab',
            self.removed,
            "Gab should be present in removed_sites.json after being removed from data.json."
        )

    def test_venmo_in_removed_sites_json(self):
        """Venmo should be documented in removed_sites.json."""
        self.assertIn(
            'Venmo',
            self.removed,
            "Venmo should be present in removed_sites.json after being removed from data.json."
        )

    def test_fancentro_in_removed_sites_json(self):
        """FanCentro should be documented in removed_sites.json."""
        self.assertIn(
            'FanCentro',
            self.removed,
            "FanCentro should be present in removed_sites.json after being removed from data.json."
        )

    def test_snapchat_in_removed_sites_json(self):
        """Snapchat should be documented in removed_sites.json."""
        self.assertIn(
            'Snapchat',
            self.removed,
            "Snapchat should be present in removed_sites.json after being removed from data.json."
        )

    def test_chess_in_removed_sites_json(self):
        """Chess should be documented in removed_sites.json."""
        self.assertIn(
            'Chess',
            self.removed,
            "Chess should be present in removed_sites.json after being removed from data.json."
        )

    def test_codeforces_in_removed_sites_json(self):
        """Codeforces should be documented in removed_sites.json."""
        self.assertIn(
            'Codeforces',
            self.removed,
            "Codeforces should be present in removed_sites.json after being removed from data.json."
        )

    def test_smashcast_in_removed_sites_json(self):
        """Smashcast should be documented in removed_sites.json."""
        self.assertIn(
            'Smashcast',
            self.removed,
            "Smashcast should be present in removed_sites.json after being removed from data.json."
        )

    def test_countable_in_removed_sites_json(self):
        """Countable should be documented in removed_sites.json."""
        self.assertIn(
            'Countable',
            self.removed,
            "Countable should be present in removed_sites.json after being removed from data.json."
        )

    def test_spotify_in_removed_sites_json(self):
        """Spotify should be documented in removed_sites.json."""
        self.assertIn(
            'Spotify',
            self.removed,
            "Spotify should be present in removed_sites.json after being removed from data.json."
        )

    def test_steam_in_removed_sites_json(self):
        """Steam should be documented in removed_sites.json."""
        self.assertIn(
            'Steam',
            self.removed,
            "Steam should be present in removed_sites.json after being removed from data.json."
        )

    def test_raidforums_in_removed_sites_json(self):
        """Raidforums should be documented in removed_sites.json."""
        self.assertIn(
            'Raidforums',
            self.removed,
            "Raidforums should be present in removed_sites.json after being removed from data.json."
        )


class TestNoSitePresentInBothDataAndRemovedJson(unittest.TestCase):
    """
    Sanity check: a site should not appear in both data.json and removed_sites.json.
    """

    @classmethod
    def setUpClass(cls):
        cls.data = load_data_json()
        try:
            cls.removed = load_removed_sites_json()
        except FileNotFoundError:
            cls.removed = {}

    def test_no_overlap_between_data_and_removed_for_false_positive_sites(self):
        """
        The false-positive sites from issue #1315 should not appear in both files.
        """
        false_positive_sites = [
            'CapFriendly', 'Gab', 'Venmo', 'FanCentro', 'Snapchat',
            'Chess', 'Codeforces', 'Smashcast', 'Countable', 'Spotify',
            'Steam', 'Raidforums',
        ]
        
        overlap = [
            site for site in false_positive_sites
            if site in self.data and site in self.removed
        ]
        
        self.assertEqual(
            [],
            overlap,
            f"These sites appear in BOTH data.json and removed_sites.json: {overlap}. "
            "A site should only be in one of these files."
        )


if __name__ == '__main__':
    unittest.main()
