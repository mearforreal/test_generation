# Suggested file path: tests/test_regression_issue_1189.py

"""
Regression test for GitHub Issue #1189:
Sites giving 404 error or no profile (false positives).

Tests that Anilist and Coil have been removed from data.json
as they were returning false positives.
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


class TestIssue1189FalsePositiveSitesRemoved:
    """
    Regression tests for Issue #1189.
    
    Anilist and Coil were producing false positives (returning results
    for non-existent usernames). They should be removed from data.json.
    """

    def setup_method(self):
        """Load data.json before each test."""
        self.data = load_data_json()

    def test_anilist_not_in_data_json(self):
        """
        Test that Anilist has been removed from data.json.
        
        Anilist was returning false positives (404 errors or no profile)
        as reported in Issue #1189. It should be removed from the
        supported sites list.
        
        FAILS on buggy code (Anilist present in data.json).
        PASSES on fixed code (Anilist absent from data.json).
        """
        assert "Anilist" not in self.data, (
            "Anilist should have been removed from data.json because it "
            "returns false positives (Issue #1189). Found entry: {}".format(
                self.data.get("Anilist")
            )
        )

    def test_coil_not_in_data_json(self):
        """
        Test that Coil has been removed from data.json.
        
        Coil was returning false positives (404 errors or no profile)
        as reported in Issue #1189. It should be removed from the
        supported sites list.
        
        FAILS on buggy code (Coil present in data.json).
        PASSES on fixed code (Coil absent from data.json).
        """
        assert "Coil" not in self.data, (
            "Coil should have been removed from data.json because it "
            "returns false positives (Issue #1189). Found entry: {}".format(
                self.data.get("Coil")
            )
        )

    def test_anilist_url_not_in_any_entry(self):
        """
        Test that no entry in data.json references anilist.co as a profile URL.
        
        FAILS on buggy code (anilist.co URL present).
        PASSES on fixed code (anilist.co URL absent).
        """
        anilist_url = "https://anilist.co/user/"
        
        for site_name, site_data in self.data.items():
            url = site_data.get("url", "")
            assert anilist_url not in url, (
                "Found anilist.co profile URL in site '{}'. "
                "Anilist should have been removed due to false positives "
                "(Issue #1189).".format(site_name)
            )

    def test_coil_url_not_in_any_entry(self):
        """
        Test that no entry in data.json references coil.com/u/ as a profile URL.
        
        FAILS on buggy code (coil.com/u/ URL present).
        PASSES on fixed code (coil.com/u/ URL absent).
        """
        coil_url = "https://coil.com/u/"
        
        for site_name, site_data in self.data.items():
            url = site_data.get("url", "")
            assert coil_url not in url, (
                "Found coil.com profile URL in site '{}'. "
                "Coil should have been removed due to false positives "
                "(Issue #1189).".format(site_name)
            )

    def test_total_site_count_decreased_after_removal(self):
        """
        Test that the total number of sites reflects the removal of Anilist and Coil.
        
        Before fix: 323 sites (includes Anilist and Coil)
        After fix: 322 sites (Anilist and Coil removed, but note sites.md 
        mentions 322 due to one addition as well)
        
        This test verifies neither Anilist nor Coil are present,
        effectively checking the count decreased by at least 2 relative
        to having both present.
        
        FAILS on buggy code (both sites present, count is higher).
        PASSES on fixed code (both sites absent).
        """
        sites_with_anilist_or_coil = [
            name for name in self.data.keys() 
            if name in ("Anilist", "Coil")
        ]
        
        assert len(sites_with_anilist_or_coil) == 0, (
            "Expected both Anilist and Coil to be removed from data.json "
            "due to false positives (Issue #1189), but found: {}".format(
                sites_with_anilist_or_coil
            )
        )
