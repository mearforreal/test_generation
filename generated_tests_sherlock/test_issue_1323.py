# Suggested file path: tests/test_ebay_removed.py

"""
Regression test for GitHub Issue #1323 - eBay false positive.

eBay was returning HTTP 200 for non-existent users, causing false positives.
The fix removes eBay.com and eBay.de from sherlock/resources/data.json
and adds them to removed_sites.json.

This test verifies that:
1. eBay.com is NOT present in sherlock/resources/data.json (active sites)
2. eBay.de is NOT present in sherlock/resources/data.json (active sites)
3. eBay.com IS present in removed_sites.json
4. eBay.de IS present in removed_sites.json
"""

import json
import os
import pytest


def get_data_json_path():
    """Get the path to sherlock/resources/data.json"""
    # Try different possible locations
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data.json'),
        os.path.join('sherlock', 'resources', 'data.json'),
        'data.json',
    ]
    for path in possible_paths:
        normalized = os.path.normpath(path)
        if os.path.exists(normalized):
            return normalized
    raise FileNotFoundError("Could not find data.json")


def get_removed_sites_json_path():
    """Get the path to removed_sites.json"""
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'removed_sites.json'),
        'removed_sites.json',
    ]
    for path in possible_paths:
        normalized = os.path.normpath(path)
        if os.path.exists(normalized):
            return normalized
    raise FileNotFoundError("Could not find removed_sites.json")


def load_data_json():
    """Load and parse sherlock/resources/data.json"""
    path = get_data_json_path()
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_removed_sites_json():
    """Load and parse removed_sites.json"""
    path = get_removed_sites_json_path()
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestEbayRemovedFromActiveSites:
    """Tests verifying eBay sites are removed from active site list."""

    def test_ebay_com_not_in_data_json(self):
        """
        Regression test for issue #1323: eBay.com should NOT be in data.json
        because it returns HTTP 200 for non-existent users (false positive).
        
        FAILS on buggy code (eBay.com present in data.json)
        PASSES on fixed code (eBay.com removed from data.json)
        """
        data = load_data_json()
        assert "eBay.com" not in data, (
            "eBay.com should NOT be in sherlock/resources/data.json. "
            "eBay returns HTTP 200 for non-existent users, causing false positives. "
            "See GitHub Issue #1323."
        )

    def test_ebay_de_not_in_data_json(self):
        """
        Regression test for issue #1323: eBay.de should NOT be in data.json
        because it returns HTTP 200 for non-existent users (false positive).
        
        FAILS on buggy code (eBay.de present in data.json)
        PASSES on fixed code (eBay.de removed from data.json)
        """
        data = load_data_json()
        assert "eBay.de" not in data, (
            "eBay.de should NOT be in sherlock/resources/data.json. "
            "eBay returns HTTP 200 for non-existent users, causing false positives. "
            "See GitHub Issue #1323."
        )

    def test_no_ebay_urls_in_data_json(self):
        """
        Regression test for issue #1323: No eBay user profile URLs should be
        in data.json as active sites.
        
        FAILS on buggy code (eBay URLs present in data.json)
        PASSES on fixed code (eBay URLs removed from data.json)
        """
        data = load_data_json()
        ebay_sites_found = []
        for site_name, site_data in data.items():
            url = site_data.get('url', '')
            url_main = site_data.get('urlMain', '')
            if 'ebay.com/usr/' in url or 'ebay.de/usr/' in url:
                ebay_sites_found.append(site_name)
        
        assert len(ebay_sites_found) == 0, (
            f"Found eBay user profile URLs in data.json for sites: {ebay_sites_found}. "
            "eBay returns HTTP 200 for non-existent users (false positives). "
            "See GitHub Issue #1323."
        )


class TestEbayInRemovedSites:
    """Tests verifying eBay sites are properly documented in removed_sites.json."""

    def test_ebay_com_in_removed_sites(self):
        """
        Regression test for issue #1323: eBay.com SHOULD be in removed_sites.json
        documenting why it was removed (false positive behavior).
        
        FAILS on buggy code (eBay.com not in removed_sites.json)
        PASSES on fixed code (eBay.com added to removed_sites.json)
        """
        try:
            removed = load_removed_sites_json()
        except FileNotFoundError:
            pytest.skip("removed_sites.json not found, skipping removed sites check")
        
        assert "eBay.com" in removed, (
            "eBay.com SHOULD be in removed_sites.json. "
            "It was removed from active sites because it returns HTTP 200 "
            "for non-existent users (false positives). "
            "See GitHub Issue #1323 and PR #1412."
        )

    def test_ebay_de_in_removed_sites(self):
        """
        Regression test for issue #1323: eBay.de SHOULD be in removed_sites.json
        documenting why it was removed (false positive behavior).
        
        FAILS on buggy code (eBay.de not in removed_sites.json)
        PASSES on fixed code (eBay.de added to removed_sites.json)
        """
        try:
            removed = load_removed_sites_json()
        except FileNotFoundError:
            pytest.skip("removed_sites.json not found, skipping removed sites check")
        
        assert "eBay.de" in removed, (
            "eBay.de SHOULD be in removed_sites.json. "
            "It was removed from active sites because it returns HTTP 200 "
            "for non-existent users (false positives). "
            "See GitHub Issue #1323 and PR #1412."
        )

    def test_ebay_com_removed_entry_has_correct_error_type(self):
        """
        Verify eBay.com entry in removed_sites.json has message-based error detection.
        """
        try:
            removed = load_removed_sites_json()
        except FileNotFoundError:
            pytest.skip("removed_sites.json not found")
        
        if "eBay.com" not in removed:
            pytest.fail("eBay.com not in removed_sites.json")
        
        ebay_entry = removed["eBay.com"]
        assert ebay_entry.get("errorType") == "message", (
            "eBay.com in removed_sites.json should have errorType 'message'"
        )

    def test_ebay_de_removed_entry_has_correct_error_type(self):
        """
        Verify eBay.de entry in removed_sites.json has message-based error detection.
        """
        try:
            removed = load_removed_sites_json()
        except FileNotFoundError:
            pytest.skip("removed_sites.json not found")
        
        if "eBay.de" not in removed:
            pytest.fail("eBay.de not in removed_sites.json")
        
        ebay_entry = removed["eBay.de"]
        assert ebay_entry.get("errorType") == "message", (
            "eBay.de in removed_sites.json should have errorType 'message'"
        )


class TestEbayFalsePositivePrevention:
    """
    Integration-style tests ensuring eBay false positive issue is fully addressed.
    """

    def test_data_json_does_not_contain_status_code_check_for_ebay(self):
        """
        Ensure no status_code-based eBay entries exist in data.json.
        Status code checking on eBay would cause false positives since
        eBay returns 200 for all user profile URLs regardless of existence.
        """
        data = load_data_json()
        problematic_ebay_entries = []
        
        for site_name, site_data in data.items():
            url = site_data.get('url', '')
            url_main = site_data.get('urlMain', '')
            is_ebay = (
                'ebay.com' in url.lower() or 
                'ebay.de' in url.lower() or
                'ebay.com' in url_main.lower() or
                'ebay.de' in url_main.lower()
            )
            if is_ebay:
                problematic_ebay_entries.append(site_name)
        
        assert len(problematic_ebay_entries) == 0, (
            f"Found eBay-related entries in active data.json: {problematic_ebay_entries}. "
            "eBay causes false positives and should not be in active sites list. "
            "See GitHub Issue #1323."
        )
