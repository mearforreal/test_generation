# Suggested file path: tests/test_data_json_keys.py

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file relative to this test file."""
    # Try common locations
    candidates = [
        os.path.join(os.path.dirname(__file__), '..', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'data.json'),
        'data.json',
    ]
    for path in candidates:
        if os.path.exists(path):
            return os.path.abspath(path)
    raise FileNotFoundError("Could not find data.json")


def load_data_json():
    path = get_data_json_path()
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestDataJsonKeys:
    """Regression tests for issue #447 - extra space in key name causes KeyError."""

    def test_no_keys_with_leading_spaces(self):
        """
        Regression test for GitHub issue #447.
        The buggy data.json had ' errorType' (with leading space) instead of 'errorType'
        for the 'babyRU' entry. This caused a KeyError when the code tried to access
        the 'errorType' key.
        
        This test fails on buggy code (which has ' errorType') and passes on fixed code
        (which has 'errorType').
        """
        data = load_data_json()
        
        for site_name, site_data in data.items():
            for key in site_data.keys():
                assert key == key.strip(), (
                    f"Site '{site_name}' has a key with leading/trailing whitespace: '{key}'. "
                    f"This causes KeyError when accessing the clean key name. "
                    f"Fix: remove the extra space from data.json."
                )

    def test_babyru_has_valid_error_type_key(self):
        """
        Specific regression test for the 'babyRU' entry in data.json.
        The buggy version had ' errorType' (with leading space) instead of 'errorType'.
        """
        data = load_data_json()
        
        assert 'babyRU' in data, "babyRU entry should exist in data.json"
        
        babyru_data = data['babyRU']
        
        # The fixed version should have 'errorType' without leading space
        assert 'errorType' in babyru_data, (
            "babyRU entry should have 'errorType' key (without leading space). "
            "Found keys: {}".format(list(babyru_data.keys()))
        )
        
        # The buggy version had ' errorType' with a leading space
        assert ' errorType' not in babyru_data, (
            "babyRU entry has ' errorType' key with a leading space. "
            "This is the bug from issue #447. Remove the leading space in data.json."
        )

    def test_all_sites_have_accessible_error_type(self):
        """
        Test that all sites with an errorType field have it accessible via the
        expected key name 'errorType' (without any whitespace prefix/suffix).
        """
        data = load_data_json()
        
        valid_error_types = {'status_code', 'message', 'response_url'}
        
        for site_name, site_data in data.items():
            # Check if any key looks like errorType but has spaces
            for key in site_data.keys():
                if key.strip() == 'errorType' and key != 'errorType':
                    pytest.fail(
                        f"Site '{site_name}' has malformed errorType key: '{key}'. "
                        f"Expected 'errorType' without whitespace. "
                        f"This is the bug from issue #447."
                    )
            
            # If site has errorType, it must be accessible and valid
            if 'errorType' in site_data:
                error_type = site_data['errorType']
                assert error_type in valid_error_types, (
                    f"Site '{site_name}' has unexpected errorType value: '{error_type}'"
                )

    def test_data_json_ends_with_newline_or_is_valid(self):
        """
        The fix also added a newline at end of file.
        This test verifies the file is valid JSON (which it must be to load).
        """
        path = get_data_json_path()
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Should be parseable as valid JSON
        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            pytest.fail(f"data.json is not valid JSON: {e}")
        
        assert isinstance(data, dict), "data.json root should be a JSON object/dict"
