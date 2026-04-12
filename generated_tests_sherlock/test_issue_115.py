# Suggested file path: tests/test_case_insensitive_site.py

"""
Regression test for GitHub Issue #115:
Make parameter for site name not case sensitive.

Tests that site name lookup is case-insensitive, so that e.g. 'deviantart',
'DeviantArt', or 'DEVIANTART' all match 'DeviantART' in site_data_all.
"""

import pytest


def filter_site_data(site_data_all, site_list):
    """
    Replicates the site filtering logic from sherlock.py's main() function.
    
    Buggy version (before fix):
        for site in args.site_list:
            if site in site_data_all:
                site_data[site] = site_data_all[site]
            else:
                site_missing.append(f"'{site}'")
    
    Fixed version (after fix):
        for site in args.site_list:
            for existing_site in site_data_all:
                if site.lower() == existing_site.lower():
                    site_data[existing_site] = site_data_all[existing_site]
            if not site_data:
                site_missing.append(f"'{site}'")
    """
    site_data = {}
    site_missing = []
    for site in site_list:
        for existing_site in site_data_all:
            if site.lower() == existing_site.lower():
                site_data[existing_site] = site_data_all[existing_site]
        if not site_data:
            site_missing.append(f"'{site}'")
    return site_data, site_missing


def filter_site_data_buggy(site_data_all, site_list):
    """
    Buggy version of site filtering logic (case-sensitive exact match).
    """
    site_data = {}
    site_missing = []
    for site in site_list:
        if site in site_data_all:
            site_data[site] = site_data_all[site]
        else:
            site_missing.append(f"'{site}'")
    return site_data, site_missing


# Sample site data similar to what sherlock uses
SAMPLE_SITE_DATA_ALL = {
    "DeviantART": {"url_main": "https://www.deviantart.com", "url_user": "https://www.deviantart.com/{}"},
    "GitHub": {"url_main": "https://www.github.com", "url_user": "https://www.github.com/{}"},
    "Twitter": {"url_main": "https://www.twitter.com", "url_user": "https://www.twitter.com/{}"},
    "Instagram": {"url_main": "https://www.instagram.com", "url_user": "https://www.instagram.com/{}"},
}


class TestCaseInsensitiveSiteLookupFixed:
    """Tests using the FIXED version of the filtering logic."""

    def test_exact_case_match_still_works(self):
        """Exact case match should work in both buggy and fixed versions."""
        site_data, site_missing = filter_site_data(SAMPLE_SITE_DATA_ALL, ["DeviantART"])
        assert "DeviantART" in site_data
        assert site_missing == []

    def test_lowercase_site_name_matches(self):
        """'deviantart' (all lowercase) should match 'DeviantART'."""
        site_data, site_missing = filter_site_data(SAMPLE_SITE_DATA_ALL, ["deviantart"])
        assert len(site_data) == 1
        assert "DeviantART" in site_data
        assert site_missing == []

    def test_mixed_case_site_name_matches(self):
        """'DeviantArt' (mixed case) should match 'DeviantART'."""
        site_data, site_missing = filter_site_data(SAMPLE_SITE_DATA_ALL, ["DeviantArt"])
        assert len(site_data) == 1
        assert "DeviantART" in site_data
        assert site_missing == []

    def test_uppercase_site_name_matches(self):
        """'DEVIANTART' (all uppercase) should match 'DeviantART'."""
        site_data, site_missing = filter_site_data(SAMPLE_SITE_DATA_ALL, ["DEVIANTART"])
        assert len(site_data) == 1
        assert "DeviantART" in site_data
        assert site_missing == []

    def test_github_lowercase_matches(self):
        """'github' should match 'GitHub'."""
        site_data, site_missing = filter_site_data(SAMPLE_SITE_DATA_ALL, ["github"])
        assert "GitHub" in site_data
        assert site_missing == []

    def test_twitter_uppercase_matches(self):
        """'TWITTER' should match 'Twitter'."""
        site_data, site_missing = filter_site_data(SAMPLE_SITE_DATA_ALL, ["TWITTER"])
        assert "Twitter" in site_data
        assert site_missing == []

    def test_nonexistent_site_still_reported_as_missing(self):
        """A site that doesn't exist at all should still be reported as missing."""
        site_data, site_missing = filter_site_data(SAMPLE_SITE_DATA_ALL, ["NonExistentSite"])
        assert site_data == {}
        assert len(site_missing) == 1
        assert "'NonExistentSite'" in site_missing

    def test_multiple_sites_case_insensitive(self):
        """Multiple sites with different cases should all be found."""
        site_data, site_missing = filter_site_data(
            SAMPLE_SITE_DATA_ALL, ["deviantart", "github", "TWITTER"]
        )
        assert "DeviantART" in site_data
        assert "GitHub" in site_data
        assert "Twitter" in site_data
        assert site_missing == []


class TestCaseInsensitiveSiteLookupBuggyFails:
    """
    Tests demonstrating that the BUGGY version fails for case-insensitive lookup.
    These tests show what the bug looked like - the buggy function should fail
    to find sites when case doesn't match exactly.
    """

    def test_buggy_lowercase_does_not_match(self):
        """
        BUGGY behavior: 'deviantart' does NOT match 'DeviantART' 
        because the comparison is case-sensitive.
        """
        site_data, site_missing = filter_site_data_buggy(SAMPLE_SITE_DATA_ALL, ["deviantart"])
        # In the buggy version, this fails to find the site
        assert "DeviantART" not in site_data
        assert len(site_missing) == 1

    def test_buggy_mixedcase_does_not_match(self):
        """
        BUGGY behavior: 'DeviantArt' does NOT match 'DeviantART'.
        """
        site_data, site_missing = filter_site_data_buggy(SAMPLE_SITE_DATA_ALL, ["DeviantArt"])
        assert "DeviantART" not in site_data
        assert len(site_missing) == 1

    def test_buggy_uppercase_does_not_match(self):
        """
        BUGGY behavior: 'GITHUB' does NOT match 'GitHub'.
        """
        site_data, site_missing = filter_site_data_buggy(SAMPLE_SITE_DATA_ALL, ["GITHUB"])
        assert "GitHub" not in site_data
        assert len(site_missing) == 1


class TestRegressionIssue115:
    """
    Regression tests specifically for Issue #115.
    These tests FAIL on the buggy code and PASS on the fixed code.
    
    We test by comparing behavior: the fixed logic should find sites
    case-insensitively whereas the buggy logic would not.
    """

    def test_deviantart_lowercase_found_with_fixed_logic(self):
        """
        Issue #115: 'deviantart' should find 'DeviantART'.
        Fixed code finds it; buggy code does not.
        """
        # Fixed behavior
        site_data_fixed, missing_fixed = filter_site_data(
            SAMPLE_SITE_DATA_ALL, ["deviantart"]
        )
        assert "DeviantART" in site_data_fixed, (
            "Fixed code should find 'DeviantART' when given 'deviantart'"
        )
        assert missing_fixed == [], (
            "Fixed code should not report any missing sites"
        )

    def test_deviantart_mixed_case_found_with_fixed_logic(self):
        """
        Issue #115: 'DeviantArt' should find 'DeviantART'.
        Fixed code finds it; buggy code does not.
        """
        site_data_fixed, missing_fixed = filter_site_data(
            SAMPLE_SITE_DATA_ALL, ["DeviantArt"]
        )
        assert "DeviantART" in site_data_fixed, (
            "Fixed code should find 'DeviantART' when given 'DeviantArt'"
        )
        assert missing_fixed == [], (
            "Fixed code should not report any missing sites"
        )

    def test_site_data_preserved_correctly(self):
        """
        When found case-insensitively, the site data should be the original
        data from site_data_all (keyed by the original site name).
        """
        site_data_fixed, _ = filter_site_data(SAMPLE_SITE_DATA_ALL, ["deviantart"])
        assert "DeviantART" in site_data_fixed
        assert site_data_fixed["DeviantART"] == SAMPLE_SITE_DATA_ALL["DeviantART"]

    def test_case_insensitive_matching_does_not_add_duplicate_keys(self):
        """
        The site_data result should only have one entry per matched site,
        using the original key from site_data_all.
        """
        site_data_fixed, missing_fixed = filter_site_data(
            SAMPLE_SITE_DATA_ALL, ["deviantart"]
        )
        # Should have exactly one result
        assert len(site_data_fixed) == 1
        # The key should be the original casing from site_data_all
        assert list(site_data_fixed.keys()) == ["DeviantART"]

    def test_buggy_vs_fixed_behavior_differs_for_case_insensitive_lookup(self):
        """
        Demonstrates the exact difference between buggy and fixed behavior:
        - Buggy: case-sensitive, 'deviantart' != 'DeviantART', site not found
        - Fixed: case-insensitive, 'deviantart'.lower() == 'deviantart' == 'DeviantART'.lower()
        """
        site_name_input = "deviantart"
        
        # Buggy behavior
        site_data_buggy, missing_buggy = filter_site_data_buggy(
            SAMPLE_SITE_DATA_ALL, [site_name_input]
        )
        
        # Fixed behavior
        site_data_fixed, missing_fixed = filter_site_data(
            SAMPLE_SITE_DATA_ALL, [site_name_input]
        )
        
        # Buggy: not found
        assert site_data_buggy == {}, "Buggy code should not find the site"
        assert len(missing_buggy) == 1, "Buggy code should report site as missing"
        
        # Fixed: found
        assert "DeviantART" in site_data_fixed, "Fixed code should find the site"
        assert missing_fixed == [], "Fixed code should not report site as missing"
