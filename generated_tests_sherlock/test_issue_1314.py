# Suggested file path: tests/test_issue_1314_raidforums_false_positive.py

"""
Regression tests for GitHub Issue #1314:
Raidforums (and other sites) always give false positive results.

These tests verify that problematic sites (Raidforums, Snapchat, Steam, Spotify,
Gab, Venmo, Chess, Codeforces, Smashcast, Countable, FanCentro, CapFriendly)
have been removed from data.json to prevent false positives.

Tests FAIL on buggy code (sites present in data.json) and
PASS on fixed code (sites removed from data.json).
"""

import json
import os
import unittest


def load_data_json():
    """Load the sherlock data.json file."""
    # Try multiple possible paths
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock', 'resources', 'data.json'),
        'sherlock/resources/data.json',
        'data/data.json',
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(
        "Could not find data.json. Tried paths: {}".format(possible_paths)
    )


class TestRaidforumsFalsePositiveRemoved(unittest.TestCase):
    """
    Tests that sites causing false positives (Issue #1314 and related issues)
    have been removed from data.json.
    """

    @classmethod
    def setUpClass(cls):
        """Load data.json once for all tests."""
        cls.data = load_data_json()

    def test_raidforums_not_in_data_json(self):
        """
        Issue #1314: Raidforums always gives false positives because the site
        has been taken over by the government (FBI). It must be removed from data.json.
        
        FAILS on buggy code (Raidforums present in data.json).
        PASSES on fixed code (Raidforums removed from data.json).
        """
        self.assertNotIn(
            'Raidforums',
            self.data,
            "Raidforums should not be in data.json as it causes false positives "
            "(site taken over by FBI/government). See Issue #1314."
        )

    def test_snapchat_not_in_data_json(self):
        """
        Issue #1314 related: Snapchat returns false positives.
        It must be removed from data.json.
        
        FAILS on buggy code (Snapchat present in data.json).
        PASSES on fixed code (Snapchat removed from data.json).
        """
        self.assertNotIn(
            'Snapchat',
            self.data,
            "Snapchat should not be in data.json as it causes false positives. "
            "See PR #1326."
        )

    def test_steam_not_in_data_json(self):
        """
        Issue #1314 related: Steam returns false positives.
        It must be removed from data.json.
        
        FAILS on buggy code (Steam present in data.json).
        PASSES on fixed code (Steam removed from data.json).
        """
        self.assertNotIn(
            'Steam',
            self.data,
            "Steam should not be in data.json as it causes false positives. "
            "See PR #1326."
        )

    def test_spotify_not_in_data_json(self):
        """
        Issue #1314 related: Spotify returns false positives.
        It must be removed from data.json.
        
        FAILS on buggy code (Spotify present in data.json).
        PASSES on fixed code (Spotify removed from data.json).
        """
        self.assertNotIn(
            'Spotify',
            self.data,
            "Spotify should not be in data.json as it causes false positives. "
            "See PR #1326."
        )

    def test_gab_not_in_data_json(self):
        """
        Issue #1314 related: Gab returns false positives due to CloudFlare.
        It must be removed from data.json.
        
        FAILS on buggy code (Gab present in data.json).
        PASSES on fixed code (Gab removed from data.json).
        """
        self.assertNotIn(
            'Gab',
            self.data,
            "Gab should not be in data.json as it causes false positives "
            "(CloudFlare). See PR #1326."
        )

    def test_venmo_not_in_data_json(self):
        """
        Issue #1314 related: Venmo returns false positives.
        It must be removed from data.json.
        
        FAILS on buggy code (Venmo present in data.json).
        PASSES on fixed code (Venmo removed from data.json).
        """
        self.assertNotIn(
            'Venmo',
            self.data,
            "Venmo should not be in data.json as it causes false positives. "
            "See PR #1326."
        )

    def test_chess_not_in_data_json(self):
        """
        Issue #1314 related: Chess.com returns false positives.
        It must be removed from data.json.
        
        FAILS on buggy code (Chess present in data.json).
        PASSES on fixed code (Chess removed from data.json).
        """
        self.assertNotIn(
            'Chess',
            self.data,
            "Chess should not be in data.json as it causes false positives. "
            "See PR #1326."
        )

    def test_codeforces_not_in_data_json(self):
        """
        Issue #1314 related: Codeforces returns false positives.
        It must be removed from data.json.
        
        FAILS on buggy code (Codeforces present in data.json).
        PASSES on fixed code (Codeforces removed from data.json).
        """
        self.assertNotIn(
            'Codeforces',
            self.data,
            "Codeforces should not be in data.json as it causes false positives. "
            "See PR #1326."
        )

    def test_smashcast_not_in_data_json(self):
        """
        Issue #1314 related: Smashcast is down / returns false positives.
        It must be removed from data.json.
        
        FAILS on buggy code (Smashcast present in data.json).
        PASSES on fixed code (Smashcast removed from data.json).
        """
        self.assertNotIn(
            'Smashcast',
            self.data,
            "Smashcast should not be in data.json as it is down / causes false positives. "
            "See PR #1326."
        )

    def test_countable_not_in_data_json(self):
        """
        Issue #1314 related: Countable returns false positives.
        It must be removed from data.json.
        
        FAILS on buggy code (Countable present in data.json).
        PASSES on fixed code (Countable removed from data.json).
        """
        self.assertNotIn(
            'Countable',
            self.data,
            "Countable should not be in data.json as it causes false positives. "
            "See PR #1326."
        )

    def test_fancentro_not_in_data_json(self):
        """
        Issue #1314 related: FanCentro returns false positives.
        It must be removed from data.json.
        
        FAILS on buggy code (FanCentro present in data.json).
        PASSES on fixed code (FanCentro removed from data.json).
        """
        self.assertNotIn(
            'FanCentro',
            self.data,
            "FanCentro should not be in data.json as it causes false positives. "
            "See PR #1326."
        )

    def test_capfriendly_not_in_data_json(self):
        """
        Issue #1314 related: CapFriendly always shows that a username exists
        even though it doesn't. It must be removed from data.json.
        
        FAILS on buggy code (CapFriendly present in data.json).
        PASSES on fixed code (CapFriendly removed from data.json).
        """
        self.assertNotIn(
            'CapFriendly',
            self.data,
            "CapFriendly should not be in data.json as it always shows usernames "
            "exist (false positives). See PR #1326."
        )

    def test_raidforums_moved_to_removed_sites(self):
        """
        Verify that Raidforums entry exists in removed_sites.json,
        confirming it was properly documented as removed.
        
        FAILS on buggy code (Raidforums not in removed_sites.json).
        PASSES on fixed code (Raidforums added to removed_sites.json).
        """
        possible_paths = [
            os.path.join(os.path.dirname(__file__), '..', 'removed_sites.json'),
            'removed_sites.json',
        ]
        
        removed_sites_path = None
        for path in possible_paths:
            if os.path.exists(path):
                removed_sites_path = path
                break
        
        if removed_sites_path is None:
            self.skipTest("removed_sites.json not found, skipping this check.")
        
        with open(removed_sites_path, 'r', encoding='utf-8') as f:
            removed_sites = json.load(f)
        
        self.assertIn(
            'Raidforums',
            removed_sites,
            "Raidforums should be documented in removed_sites.json. "
            "See Issue #1314 and PR #1326."
        )

    def test_no_raidforums_url_in_data_json(self):
        """
        Verify that no entry in data.json uses the raidforums.com domain,
        as the site is now operated by the FBI/government and causes false positives.
        
        FAILS on buggy code (raidforums.com URL present in data.json).
        PASSES on fixed code (raidforums.com URL absent from data.json).
        """
        raidforums_entries = [
            site_name for site_name, site_data in self.data.items()
            if isinstance(site_data, dict) and 
            'raidforums.com' in site_data.get('url', '')
        ]
        
        self.assertEqual(
            raidforums_entries,
            [],
            "No entries should reference raidforums.com in data.json. "
            "Found: {}. See Issue #1314.".format(raidforums_entries)
        )


class TestFalsePositiveSitesInRemovedSites(unittest.TestCase):
    """
    Tests that verify all false-positive sites from PR #1326 
    are documented in removed_sites.json.
    """

    SITES_TO_CHECK = [
        'Raidforums',
        'CapFriendly', 
        'Gab',
        'Venmo',
        'FanCentro',
        'Snapchat',
        'Chess',
        'Codeforces',
        'Smashcast',
        'Countable',
        'Spotify',
        'Steam',
    ]

    @classmethod
    def setUpClass(cls):
        """Load removed_sites.json once for all tests."""
        possible_paths = [
            os.path.join(os.path.dirname(__file__), '..', 'removed_sites.json'),
            'removed_sites.json',
        ]
        
        cls.removed_sites = None
        for path in possible_paths:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    cls.removed_sites = json.load(f)
                break

    def test_all_false_positive_sites_in_removed_sites_json(self):
        """
        All sites removed in PR #1326 due to false positives should be
        documented in removed_sites.json.
        
        FAILS on buggy code (sites not yet added to removed_sites.json).
        PASSES on fixed code (all sites documented in removed_sites.json).
        """
        if self.removed_sites is None:
            self.skipTest("removed_sites.json not found.")
        
        missing_sites = [
            site for site in self.SITES_TO_CHECK 
            if site not in self.removed_sites
        ]
        
        self.assertEqual(
            missing_sites,
            [],
            "The following false-positive sites should be in removed_sites.json "
            "but are missing: {}. See PR #1326.".format(missing_sites)
        )


if __name__ == '__main__':
    unittest.main()
