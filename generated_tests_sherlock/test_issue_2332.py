# Suggested file path: tests/test_issue_2332_8tracks_false_positive.py

"""
Regression test for GitHub Issue #2332:
False positive for 8tracks site.

The fix (PR #2333) removed the '8tracks' entry from data.json to eliminate
false positives. This test verifies that '8tracks' is NOT present in the
site data configuration.
"""

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file in the project."""
    # Try common locations relative to the test file
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    candidates = [
        os.path.join(base_dir, "sherlock_project", "resources", "data.json"),
        os.path.join(base_dir, "sherlock", "resources", "data.json"),
        os.path.join(base_dir, "resources", "data.json"),
        os.path.join(base_dir, "data.json"),
    ]
    
    for path in candidates:
        if os.path.exists(path):
            return path
    
    raise FileNotFoundError(
        f"Could not find data.json in any of: {candidates}"
    )


def load_site_data():
    """Load the site data from data.json."""
    data_path = get_data_json_path()
    with open(data_path, "r", encoding="utf-8") as f:
        return json.load(f)


class TestIssue2332_8TracksRemoved:
    """
    Tests to verify that the '8tracks' site has been removed from data.json
    to fix the false positive issue (#2332).
    """

    def test_8tracks_not_in_site_data(self):
        """
        Test that '8tracks' is NOT present in the site data.
        
        Bug: The '8tracks' entry was causing false positives for nearly all
        usernames tested because the site was no longer functioning correctly.
        Fix: The '8tracks' entry was removed from data.json.
        
        This test FAILS on buggy code (8tracks present) and 
        PASSES on fixed code (8tracks absent).
        """
        site_data = load_site_data()
        
        assert "8tracks" not in site_data, (
            "The '8tracks' site should have been removed from data.json "
            "to fix false positives (Issue #2332). "
            "Found '8tracks' entry: {}".format(site_data.get("8tracks"))
        )

    def test_8tracks_false_positive_site_removed(self):
        """
        Verify that the site known to cause false positives (8tracks) 
        has been removed from the configuration.
        
        The presence of 8tracks with errorMsg 'This page has vanished' 
        and errorType 'message' was causing false positives because the 
        site was returning different content than expected.
        """
        site_data = load_site_data()
        
        # The buggy entry had these specific properties
        buggy_8tracks_entry = {
            "errorMsg": "This page has vanished",
            "errorType": "message",
            "url": "https://8tracks.com/{}",
            "urlMain": "https://8tracks.com/",
            "username_claimed": "blue"
        }
        
        # Assert the site is not present at all
        assert "8tracks" not in site_data, (
            "Found '8tracks' in site data - this site should be removed "
            "because it causes false positives (Issue #2332). "
            f"Entry found: {site_data.get('8tracks')}"
        )

    def test_no_8tracks_url_in_any_site(self):
        """
        Test that no site entry uses the 8tracks.com URL pattern,
        which was the source of false positives.
        """
        site_data = load_site_data()
        
        eight_tracks_sites = {
            name: info 
            for name, info in site_data.items() 
            if isinstance(info, dict) and 
            "8tracks.com" in info.get("url", "")
        }
        
        assert len(eight_tracks_sites) == 0, (
            f"Found site(s) using 8tracks.com URL that may cause false positives: "
            f"{eight_tracks_sites}"
        )

    def test_sites_before_and_after_8tracks_are_present(self):
        """
        Test that the sites adjacent to the removed 8tracks entry
        (7Cups and 9GAG) are still present in the data, confirming
        only 8tracks was removed and not other data.
        """
        site_data = load_site_data()
        
        # These sites should still be present (they were neighbors of 8tracks)
        assert "7Cups" in site_data, (
            "'7Cups' should still be present in site data"
        )
        assert "9GAG" in site_data, (
            "'9GAG' should still be present in site data"
        )
        
        # But 8tracks should be gone
        assert "8tracks" not in site_data, (
            "'8tracks' should have been removed to fix Issue #2332"
        )
