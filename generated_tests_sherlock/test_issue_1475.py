# Suggested file path: tests/test_nsfw_sites.py

"""
Regression tests for GitHub Issue #1475 / PR #1477:
- NSFW sites should be excluded by default
- SiteInformation should have is_nsfw attribute
- SitesInformation should have remove_nsfw_sites() method
- NSFW sites in data.json should have isNSFW: true flag
"""

import pytest
import sys
import os

# Add the sherlock directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'sherlock'))

from sites import SiteInformation, SitesInformation


class TestSiteInformationNSFWAttribute:
    """Test that SiteInformation has is_nsfw attribute."""

    def test_site_information_accepts_is_nsfw_parameter(self):
        """SiteInformation should accept is_nsfw parameter."""
        site = SiteInformation(
            name="TestSite",
            url_home="https://example.com",
            url_username_format="https://example.com/{}",
            username_claimed="testuser",
            username_unclaimed="noonewouldeverusethis7",
            information={"errorType": "status_code"},
            is_nsfw=True
        )
        assert hasattr(site, 'is_nsfw'), "SiteInformation should have is_nsfw attribute"

    def test_site_information_is_nsfw_true(self):
        """SiteInformation should correctly store is_nsfw=True."""
        site = SiteInformation(
            name="NSFWSite",
            url_home="https://nsfwexample.com",
            url_username_format="https://nsfwexample.com/{}",
            username_claimed="testuser",
            username_unclaimed="noonewouldeverusethis7",
            information={"errorType": "status_code"},
            is_nsfw=True
        )
        assert site.is_nsfw is True, "is_nsfw should be True when set to True"

    def test_site_information_is_nsfw_false(self):
        """SiteInformation should correctly store is_nsfw=False."""
        site = SiteInformation(
            name="SafeSite",
            url_home="https://safeexample.com",
            url_username_format="https://safeexample.com/{}",
            username_claimed="testuser",
            username_unclaimed="noonewouldeverusethis7",
            information={"errorType": "status_code"},
            is_nsfw=False
        )
        assert site.is_nsfw is False, "is_nsfw should be False when set to False"


class TestSitesInformationRemoveNSFW:
    """Test that SitesInformation has remove_nsfw_sites() method."""

    def test_sites_information_has_remove_nsfw_sites_method(self):
        """SitesInformation should have remove_nsfw_sites method."""
        sites = SitesInformation()
        assert hasattr(sites, 'remove_nsfw_sites'), \
            "SitesInformation should have remove_nsfw_sites() method"
        assert callable(sites.remove_nsfw_sites), \
            "remove_nsfw_sites should be callable"

    def test_remove_nsfw_sites_removes_nsfw_entries(self):
        """remove_nsfw_sites() should remove sites with is_nsfw=True."""
        sites = SitesInformation()
        
        # Check that remove_nsfw_sites method exists and works
        sites.remove_nsfw_sites()
        
        # After removal, no NSFW sites should remain
        for site_name, site_info in sites.sites.items():
            assert not site_info.is_nsfw, \
                f"Site '{site_name}' is NSFW but was not removed by remove_nsfw_sites()"

    def test_remove_nsfw_sites_keeps_non_nsfw_entries(self):
        """remove_nsfw_sites() should keep non-NSFW sites."""
        sites = SitesInformation()
        
        # Count non-NSFW sites before removal
        non_nsfw_before = sum(
            1 for site_info in sites.sites.values() if not site_info.is_nsfw
        )
        
        sites.remove_nsfw_sites()
        
        # Count sites after removal
        sites_after = len(sites.sites)
        
        assert sites_after == non_nsfw_before, \
            "remove_nsfw_sites() should keep all non-NSFW sites"
        assert sites_after > 0, \
            "There should be some non-NSFW sites remaining after removal"


class TestDataJsonNSFWFlags:
    """Test that known NSFW sites in data.json have isNSFW flag set."""

    def test_bongacams_has_nsfw_flag(self):
        """BongaCams should have isNSFW=True in data.json."""
        sites = SitesInformation()
        if "BongaCams" in sites.sites:
            assert sites.sites["BongaCams"].is_nsfw is True, \
                "BongaCams should be flagged as NSFW"

    def test_chaturbate_has_nsfw_flag(self):
        """Chaturbate should have isNSFW=True in data.json."""
        sites = SitesInformation()
        if "Chaturbate" in sites.sites:
            assert sites.sites["Chaturbate"].is_nsfw is True, \
                "Chaturbate should be flagged as NSFW"

    def test_onlyfans_has_nsfw_flag(self):
        """OnlyFans should have isNSFW=True in data.json."""
        sites = SitesInformation()
        if "OnlyFans" in sites.sites:
            assert sites.sites["OnlyFans"].is_nsfw is True, \
                "OnlyFans should be flagged as NSFW"

    def test_pornhub_has_nsfw_flag(self):
        """Pornhub should have isNSFW=True in data.json."""
        sites = SitesInformation()
        if "Pornhub" in sites.sites:
            assert sites.sites["Pornhub"].is_nsfw is True, \
                "Pornhub should be flagged as NSFW"

    def test_xvideos_has_nsfw_flag(self):
        """xVideos should have isNSFW=True in data.json."""
        sites = SitesInformation()
        if "xVideos" in sites.sites:
            assert sites.sites["xVideos"].is_nsfw is True, \
                "xVideos should be flagged as NSFW"

    def test_youporn_has_nsfw_flag(self):
        """YouPorn should have isNSFW=True in data.json."""
        sites = SitesInformation()
        if "YouPorn" in sites.sites:
            assert sites.sites["YouPorn"].is_nsfw is True, \
                "YouPorn should be flagged as NSFW"

    def test_non_nsfw_site_does_not_have_nsfw_flag(self):
        """A regular site like GitHub should NOT have isNSFW=True."""
        sites = SitesInformation()
        # Test a known non-NSFW site if it exists
        non_nsfw_sites = ["GitHub", "Twitter", "Instagram", "Reddit"]
        for site_name in non_nsfw_sites:
            if site_name in sites.sites:
                assert sites.sites[site_name].is_nsfw is False, \
                    f"{site_name} should NOT be flagged as NSFW"
                break


class TestSitesInformationLoadsNSFWFlag:
    """Test that SitesInformation correctly loads isNSFW from data.json."""

    def test_sites_load_is_nsfw_attribute_from_data_json(self):
        """All sites loaded from data.json should have is_nsfw attribute."""
        sites = SitesInformation()
        for site_name, site_info in sites.sites.items():
            assert hasattr(site_info, 'is_nsfw'), \
                f"Site '{site_name}' should have is_nsfw attribute"

    def test_sites_without_nsfw_flag_default_to_false(self):
        """Sites without isNSFW in data.json should default is_nsfw to False."""
        sites = SitesInformation()
        # Most sites won't have isNSFW set, they should default to False
        # We just verify that is_nsfw is a boolean for all sites
        for site_name, site_info in sites.sites.items():
            assert isinstance(site_info.is_nsfw, bool), \
                f"Site '{site_name}'.is_nsfw should be a boolean, got {type(site_info.is_nsfw)}"

    def test_there_are_nsfw_sites_in_data_json(self):
        """data.json should contain at least some NSFW-flagged sites."""
        sites = SitesInformation()
        nsfw_sites = [
            site_name for site_name, site_info in sites.sites.items()
            if site_info.is_nsfw
        ]
        assert len(nsfw_sites) > 0, \
            "data.json should have at least some sites flagged as NSFW"

    def test_remove_nsfw_reduces_site_count(self):
        """Calling remove_nsfw_sites() should reduce the total number of sites."""
        sites = SitesInformation()
        total_before = len(sites.sites)
        
        sites.remove_nsfw_sites()
        
        total_after = len(sites.sites)
        
        assert total_after < total_before, \
            "remove_nsfw_sites() should reduce the number of sites (some NSFW sites should be removed)"
