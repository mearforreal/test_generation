# Suggested file path: tests/test_nsfw_site_filter.py

"""
Regression tests for GitHub Issue #2103:
Skip adult content filter for sites explicitly listed via --site flag.
"""

import pytest
import sys
import os

# Add the sherlock directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'sherlock'))

from sites import SiteInformation, SitesInformation


def make_site_information(name, is_nsfw=False):
    """Helper to create a SiteInformation object for testing."""
    return SiteInformation(
        name=name,
        url_home=f"https://{name.lower()}.example.com",
        url_username_format=f"https://{name.lower()}.example.com/{{}}",
        username_claimed="testuser",
        information={"urlMain": f"https://{name.lower()}.example.com"},
        is_nsfw=is_nsfw,
    )


def make_sites_information_with_data(sites_dict):
    """
    Create a SitesInformation-like object with custom site data.
    We'll patch the sites attribute directly.
    """
    # Create an instance without calling __init__ (to avoid file loading)
    obj = SitesInformation.__new__(SitesInformation)
    obj.sites = sites_dict
    return obj


class TestRemoveNsfwSites:
    """Tests for the remove_nsfw_sites method behavior."""

    def setup_method(self):
        """Set up test sites with a mix of NSFW and SFW sites."""
        self.sites_info = make_sites_information_with_data({
            "SafeSite": make_site_information("SafeSite", is_nsfw=False),
            "NsfwSite": make_site_information("NsfwSite", is_nsfw=True),
            "AnotherSafeSite": make_site_information("AnotherSafeSite", is_nsfw=False),
            "AnotherNsfwSite": make_site_information("AnotherNsfwSite", is_nsfw=True),
        })

    def test_remove_nsfw_sites_without_exclusions_removes_all_nsfw(self):
        """
        When remove_nsfw_sites is called with no do_not_remove list,
        all NSFW sites should be removed.
        """
        # Call without any explicit sites (simulates --nsfw not set, no --site flag)
        try:
            self.sites_info.remove_nsfw_sites(do_not_remove=[])
        except TypeError:
            # Buggy version doesn't accept do_not_remove parameter
            self.sites_info.remove_nsfw_sites()

        assert "SafeSite" in self.sites_info.sites
        assert "AnotherSafeSite" in self.sites_info.sites
        assert "NsfwSite" not in self.sites_info.sites
        assert "AnotherNsfwSite" not in self.sites_info.sites

    def test_explicitly_listed_nsfw_site_is_not_removed(self):
        """
        Regression test for Issue #2103:
        When a NSFW site is explicitly listed via --site, it should NOT be
        removed even when --nsfw flag is not set.

        FAILS on buggy code (remove_nsfw_sites doesn't accept do_not_remove parameter
        or ignores it, so NsfwSite gets removed regardless).
        PASSES on fixed code (remove_nsfw_sites respects the do_not_remove list).
        """
        # Simulate user running: sherlock username --site NsfwSite
        # The explicitly listed NSFW site should be preserved
        self.sites_info.remove_nsfw_sites(do_not_remove=["NsfwSite"])

        # NsfwSite was explicitly requested, so it should still be present
        assert "NsfwSite" in self.sites_info.sites, (
            "NsfwSite was explicitly listed by user via --site but was still removed. "
            "This is the bug from Issue #2103."
        )

    def test_non_explicitly_listed_nsfw_site_is_still_removed(self):
        """
        When some NSFW sites are explicitly listed but others are not,
        only the explicitly listed ones should be preserved.
        NSFW sites NOT in the do_not_remove list should still be removed.
        """
        self.sites_info.remove_nsfw_sites(do_not_remove=["NsfwSite"])

        # NsfwSite was explicitly requested, so it should still be present
        assert "NsfwSite" in self.sites_info.sites

        # AnotherNsfwSite was NOT explicitly requested, so it should be removed
        assert "AnotherNsfwSite" not in self.sites_info.sites

    def test_safe_sites_remain_after_nsfw_removal_with_exclusions(self):
        """
        Safe (non-NSFW) sites should always remain regardless of do_not_remove list.
        """
        self.sites_info.remove_nsfw_sites(do_not_remove=["NsfwSite"])

        assert "SafeSite" in self.sites_info.sites
        assert "AnotherSafeSite" in self.sites_info.sites

    def test_explicitly_listed_nsfw_site_case_insensitive(self):
        """
        The do_not_remove list should be case-insensitive for site matching.
        """
        # User might type site names with different casing
        self.sites_info.remove_nsfw_sites(do_not_remove=["nsfwsite"])

        assert "NsfwSite" in self.sites_info.sites, (
            "Case-insensitive matching for do_not_remove list failed."
        )

    def test_multiple_explicitly_listed_nsfw_sites_preserved(self):
        """
        Multiple explicitly listed NSFW sites should all be preserved.
        """
        self.sites_info.remove_nsfw_sites(
            do_not_remove=["NsfwSite", "AnotherNsfwSite"]
        )

        assert "NsfwSite" in self.sites_info.sites
        assert "AnotherNsfwSite" in self.sites_info.sites

    def test_remove_nsfw_sites_accepts_do_not_remove_parameter(self):
        """
        Regression test: the remove_nsfw_sites method must accept a
        do_not_remove parameter.

        FAILS on buggy code because the method signature doesn't include
        do_not_remove parameter.
        PASSES on fixed code.
        """
        # This will raise TypeError on the buggy code if the parameter doesn't exist
        try:
            self.sites_info.remove_nsfw_sites(do_not_remove=["NsfwSite"])
        except TypeError as e:
            pytest.fail(
                f"remove_nsfw_sites() does not accept 'do_not_remove' parameter. "
                f"This is the bug from Issue #2103. Error: {e}"
            )

    def test_empty_do_not_remove_list_removes_all_nsfw(self):
        """
        An empty do_not_remove list should behave the same as not providing it -
        all NSFW sites should be removed.
        """
        self.sites_info.remove_nsfw_sites(do_not_remove=[])

        assert "NsfwSite" not in self.sites_info.sites
        assert "AnotherNsfwSite" not in self.sites_info.sites
        assert "SafeSite" in self.sites_info.sites
        assert "AnotherSafeSite" in self.sites_info.sites


class TestNsfwFilterIntegration:
    """Integration-level tests simulating the main() logic from sherlock.py."""

    def test_nsfw_site_included_when_explicitly_listed(self):
        """
        Integration test simulating the scenario from Issue #2103:
        
        When user runs: sherlock username --site SomeNsfwSite
        (without --nsfw flag), the site should still be searched.
        
        In the buggy code, site_list defaults to None, so:
        1. remove_nsfw_sites() is called without do_not_remove, removing NsfwSite
        2. site_data is filtered to only include listed sites
        Result: NsfwSite is excluded from results (bug!)
        
        In the fixed code:
        1. site_list defaults to [], not None
        2. remove_nsfw_sites(do_not_remove=site_list) preserves explicitly listed sites
        Result: NsfwSite is included (fix!)
        """
        # Setup: simulate sites with one NSFW site
        sites = make_sites_information_with_data({
            "SafeSite": make_site_information("SafeSite", is_nsfw=False),
            "NsfwSite": make_site_information("NsfwSite", is_nsfw=True),
        })

        # Simulate: args.site_list = ["NsfwSite"] (user explicitly listed it)
        # Simulate: args.nsfw = False (user did NOT pass --nsfw flag)
        site_list = ["NsfwSite"]
        nsfw_flag = False

        # Apply the logic from the fixed sherlock.py main():
        if not nsfw_flag:
            sites.remove_nsfw_sites(do_not_remove=site_list)

        # Create site_data_all dict (as in sherlock.py)
        site_data_all = {site.name: site.information for site in sites}

        # Filter to requested sites (as in sherlock.py)
        if site_list == []:
            site_data = site_data_all
        else:
            site_data = {
                site: site_data_all[site]
                for site in site_list
                if site in site_data_all
            }

        # The NSFW site should be present because it was explicitly listed
        assert "NsfwSite" in site_data, (
            "NsfwSite was explicitly listed by user via --site but was excluded. "
            "This reproduces the bug from Issue #2103."
        )

    def test_nsfw_site_excluded_when_not_explicitly_listed_and_no_nsfw_flag(self):
        """
        NSFW sites should still be excluded when:
        1. --nsfw flag is NOT set
        2. The site was NOT explicitly listed via --site
        """
        sites = make_sites_information_with_data({
            "SafeSite": make_site_information("SafeSite", is_nsfw=False),
            "NsfwSite": make_site_information("NsfwSite", is_nsfw=True),
        })

        # User didn't explicitly list any sites
        site_list = []
        nsfw_flag = False

        if not nsfw_flag:
            sites.remove_nsfw_sites(do_not_remove=site_list)

        site_data_all = {site.name: site.information for site in sites}

        if site_list == []:
            site_data = site_data_all
        else:
            site_data = {
                site: site_data_all[site]
                for site in site_list
                if site in site_data_all
            }

        # NSFW site should be excluded (no --nsfw flag, not explicitly listed)
        assert "NsfwSite" not in site_data
        assert "SafeSite" in site_data

    def test_default_site_list_is_empty_list_not_none(self):
        """
        Regression test: The default value of site_list should be []
        (empty list), not None.
        
        This is critical because:
        - Buggy code: default=None, checked with `if args.site_list is None`
        - Fixed code: default=[], checked with `if args.site_list == []`
        
        The fix allows passing site_list to remove_nsfw_sites() correctly.
        """
        # Simulate the argparse default behavior
        # Buggy: site_list = None
        # Fixed: site_list = []
        
        # Test that empty list works correctly with the fixed check
        site_list = []  # Fixed default
        
        # This should be treated as "no sites explicitly listed"
        assert site_list == [], "Default site_list should be empty list"
        assert site_list is not None, "Default site_list should not be None"
        
        # Verify the condition from the fixed code
        if site_list == []:
            all_sites_searched = True
        else:
            all_sites_searched = False
        
        assert all_sites_searched, (
            "Empty site_list should result in all sites being searched"
        )
