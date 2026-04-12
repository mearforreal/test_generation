# Suggested file path: tests/test_regression_763_taringa_false_positive.py

import json
import os
import pytest

# Paths to the JSON files relative to the project root
DATA_JSON_PATH = os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json')
REMOVED_SITES_JSON_PATH = os.path.join(os.path.dirname(__file__), '..', 'removed_sites.json')


def load_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestTaringaFalsePositiveFix:
    """Regression tests for GitHub Issue #763 - Taringa false positive"""

    def test_taringa_not_in_data_json(self):
        """
        Taringa should NOT be in data.json (active sites) after the fix.
        Before fix: Taringa was present in data.json causing false positives.
        After fix: Taringa is removed from data.json and moved to removed_sites.json.
        """
        data = load_json(DATA_JSON_PATH)
        assert 'Taringa' not in data, (
            "Taringa should not be in sherlock/resources/data.json as it causes false positives. "
            "It should be in removed_sites.json instead."
        )

    def test_taringa_in_removed_sites_json(self):
        """
        Taringa SHOULD be in removed_sites.json after the fix.
        Before fix: Taringa was not in removed_sites.json.
        After fix: Taringa is added to removed_sites.json with errorType 'status_code'.
        """
        removed = load_json(REMOVED_SITES_JSON_PATH)
        assert 'Taringa' in removed, (
            "Taringa should be in removed_sites.json to document the false positive issue."
        )

    def test_taringa_removed_entry_has_correct_url(self):
        """
        Taringa entry in removed_sites.json should have the correct URL.
        """
        removed = load_json(REMOVED_SITES_JSON_PATH)
        assert 'Taringa' in removed
        assert removed['Taringa']['url'] == 'https://www.taringa.net/{}', (
            "Taringa URL in removed_sites.json should be 'https://www.taringa.net/{}'."
        )

    def test_taringa_removed_entry_has_correct_error_type(self):
        """
        Taringa entry in removed_sites.json should have errorType 'status_code'.
        """
        removed = load_json(REMOVED_SITES_JSON_PATH)
        assert 'Taringa' in removed
        assert removed['Taringa']['errorType'] == 'status_code', (
            "Taringa errorType in removed_sites.json should be 'status_code'."
        )

    def test_taringa_removed_entry_has_regex_check(self):
        """
        Taringa entry in removed_sites.json should have regexCheck set to '^[^.]*$'.
        """
        removed = load_json(REMOVED_SITES_JSON_PATH)
        assert 'Taringa' in removed
        assert removed['Taringa'].get('regexCheck') == '^[^.]*$', (
            "Taringa regexCheck in removed_sites.json should be '^[^.]*$'."
        )


class TestLinkedinFalsePositiveFix:
    """Regression tests for LinkedIn false positive (also fixed in PR #773)"""

    def test_linkedin_not_in_data_json(self):
        """
        Linkedin should NOT be in data.json after the fix.
        Before fix: Linkedin was in data.json causing false positives.
        After fix: Linkedin is removed from data.json and moved to removed_sites.json.
        """
        data = load_json(DATA_JSON_PATH)
        assert 'Linkedin' not in data, (
            "Linkedin should not be in sherlock/resources/data.json as it causes false positives. "
            "It should be in removed_sites.json instead."
        )

    def test_linkedin_in_removed_sites_json(self):
        """
        Linkedin SHOULD be in removed_sites.json after the fix.
        Before fix: Linkedin entry in removed_sites.json had key 'linkedin.com'.
        After fix: Linkedin entry in removed_sites.json has key 'Linkedin' with updated errorMsg.
        """
        removed = load_json(REMOVED_SITES_JSON_PATH)
        assert 'Linkedin' in removed, (
            "Linkedin should be in removed_sites.json with key 'Linkedin' to document the false positive."
        )

    def test_linkedin_removed_entry_has_updated_error_msg(self):
        """
        The Linkedin entry in removed_sites.json should have the updated errorMsg 'could not be found'.
        Before fix: errorMsg was 'This profile is not available' under key 'linkedin.com'.
        After fix: errorMsg is 'could not be found' under key 'Linkedin'.
        """
        removed = load_json(REMOVED_SITES_JSON_PATH)
        assert 'Linkedin' in removed
        assert removed['Linkedin']['errorMsg'] == 'could not be found', (
            "Linkedin errorMsg in removed_sites.json should be 'could not be found'."
        )

    def test_old_linkedin_key_not_in_removed_sites(self):
        """
        The old key 'linkedin.com' should NOT be in removed_sites.json after the fix.
        Before fix: removed_sites.json had 'linkedin.com' as the key.
        After fix: the key is renamed to 'Linkedin'.
        """
        removed = load_json(REMOVED_SITES_JSON_PATH)
        assert 'linkedin.com' not in removed, (
            "The old 'linkedin.com' key should be replaced with 'Linkedin' in removed_sites.json."
        )


class TestTracrFalsePositiveFix:
    """Regression tests for tracr.co false positive (also fixed in PR #773)"""

    def test_tracr_not_in_data_json(self):
        """
        tracr.co should NOT be in data.json after the fix.
        Before fix: tracr.co was in data.json causing false positives.
        After fix: tracr.co is removed from data.json and moved to removed_sites.json.
        """
        data = load_json(DATA_JSON_PATH)
        assert 'tracr.co' not in data, (
            "tracr.co should not be in sherlock/resources/data.json as it causes false positives. "
            "It should be in removed_sites.json instead."
        )

    def test_tracr_in_removed_sites_json(self):
        """
        tracr.co SHOULD be in removed_sites.json after the fix.
        """
        removed = load_json(REMOVED_SITES_JSON_PATH)
        assert 'tracr.co' in removed, (
            "tracr.co should be in removed_sites.json to document the false positive issue."
        )

    def test_tracr_removed_entry_has_correct_error_msg(self):
        """
        tracr.co entry in removed_sites.json should have errorMsg 'No search results'.
        """
        removed = load_json(REMOVED_SITES_JSON_PATH)
        assert 'tracr.co' in removed
        assert removed['tracr.co']['errorMsg'] == 'No search results', (
            "tracr.co errorMsg in removed_sites.json should be 'No search results'."
        )


class TestSiteCountConsistency:
    """Test that the site count in data.json is consistent with the fix"""

    def test_data_json_does_not_contain_false_positive_sites(self):
        """
        After the fix, the three false positive sites (Taringa, Linkedin, tracr.co)
        should all be absent from data.json.
        """
        data = load_json(DATA_JSON_PATH)
        false_positive_sites = ['Taringa', 'Linkedin', 'tracr.co']
        found_sites = [site for site in false_positive_sites if site in data]
        assert len(found_sites) == 0, (
            f"The following false positive sites should not be in data.json: {found_sites}"
        )
