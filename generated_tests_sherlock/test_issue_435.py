# Suggested file path: tests/test_data_json_baby_sites.py

import json
import os
import pytest


def load_data_json():
    """Load the data.json file from the project root."""
    # Try to find data.json relative to this test file or in the project root
    test_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(test_dir)
    
    data_json_path = os.path.join(project_root, 'data.json')
    if not os.path.exists(data_json_path):
        # Try current directory
        data_json_path = 'data.json'
    
    with open(data_json_path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestBabySitesAdded:
    """Tests to verify that baby-related sites were added to data.json (Issue #435)."""

    def test_babyRU_site_exists(self):
        """Test that babyRU site entry exists in data.json."""
        data = load_data_json()
        assert 'babyRU' in data, "babyRU site should be present in data.json (Issue #435)"

    def test_babyblogRU_site_exists(self):
        """Test that babyblogRU site entry exists in data.json."""
        data = load_data_json()
        assert 'babyblogRU' in data, "babyblogRU site should be present in data.json (Issue #435)"

    def test_babyRU_has_correct_url(self):
        """Test that babyRU has the correct URL template."""
        data = load_data_json()
        assert 'babyRU' in data, "babyRU site should be present in data.json"
        assert data['babyRU']['url'] == 'https://www.baby.ru/u/{}/', \
            "babyRU should have correct URL template"

    def test_babyRU_has_correct_url_main(self):
        """Test that babyRU has the correct main URL."""
        data = load_data_json()
        assert 'babyRU' in data, "babyRU site should be present in data.json"
        assert data['babyRU']['urlMain'] == 'https://www.baby.ru/', \
            "babyRU should have correct urlMain"

    def test_babyRU_has_error_type(self):
        """Test that babyRU has a valid errorType field (not a typo with leading space)."""
        data = load_data_json()
        assert 'babyRU' in data, "babyRU site should be present in data.json"
        site_data = data['babyRU']
        
        # Check that 'errorType' exists (not ' errorType' with a leading space - which is the bug)
        assert 'errorType' in site_data, \
            "babyRU should have 'errorType' key (not ' errorType' with leading space - this was the bug in PR #444)"
        
        # Also verify there's no key with leading space
        assert ' errorType' not in site_data, \
            "babyRU should not have ' errorType' key with leading space"

    def test_babyRU_error_type_is_message(self):
        """Test that babyRU errorType is 'message'."""
        data = load_data_json()
        assert 'babyRU' in data, "babyRU site should be present in data.json"
        assert 'errorType' in data['babyRU'], "babyRU should have 'errorType' key"
        assert data['babyRU']['errorType'] == 'message', \
            "babyRU errorType should be 'message'"

    def test_babyRU_has_error_msg(self):
        """Test that babyRU has the correct error message."""
        data = load_data_json()
        assert 'babyRU' in data, "babyRU site should be present in data.json"
        assert 'errorMsg' in data['babyRU'], "babyRU should have 'errorMsg' key"
        assert '§µ§á§ã' in data['babyRU']['errorMsg'], \
            "babyRU errorMsg should contain the Russian error text"

    def test_babyblogRU_has_correct_url(self):
        """Test that babyblogRU has the correct URL template."""
        data = load_data_json()
        assert 'babyblogRU' in data, "babyblogRU site should be present in data.json"
        assert data['babyblogRU']['url'] == 'https://www.babyblog.ru/user/info/{}', \
            "babyblogRU should have correct URL template"

    def test_babyblogRU_has_error_type(self):
        """Test that babyblogRU has a valid errorType field."""
        data = load_data_json()
        assert 'babyblogRU' in data, "babyblogRU site should be present in data.json"
        assert 'errorType' in data['babyblogRU'], "babyblogRU should have 'errorType' key"
        assert data['babyblogRU']['errorType'] == 'status_code', \
            "babyblogRU errorType should be 'status_code'"

    def test_babyRU_has_username_claimed(self):
        """Test that babyRU has username_claimed field."""
        data = load_data_json()
        assert 'babyRU' in data, "babyRU site should be present in data.json"
        assert 'username_claimed' in data['babyRU'], "babyRU should have 'username_claimed' key"
        assert data['babyRU']['username_claimed'] == 'blue', \
            "babyRU username_claimed should be 'blue'"

    def test_babyRU_has_username_unclaimed(self):
        """Test that babyRU has username_unclaimed field."""
        data = load_data_json()
        assert 'babyRU' in data, "babyRU site should be present in data.json"
        assert 'username_unclaimed' in data['babyRU'], "babyRU should have 'username_unclaimed' key"

    def test_data_json_all_sites_have_valid_error_type_key(self):
        """Test that no site in data.json has a key with leading/trailing whitespace for errorType."""
        data = load_data_json()
        for site_name, site_data in data.items():
            # Check that none of the keys have leading/trailing spaces
            for key in site_data.keys():
                assert key == key.strip(), \
                    f"Site '{site_name}' has a key with whitespace: '{key}'"

    def test_additional_sites_from_pr_444_trashbox(self):
        """Test that TrashboxRU site was also added in PR #444."""
        data = load_data_json()
        assert 'TrashboxRU' in data, "TrashboxRU site should be present in data.json (PR #444)"

    def test_additional_sites_from_pr_444_hackthebox(self):
        """Test that HackTheBox site was also added in PR #444."""
        data = load_data_json()
        assert 'HackTheBox' in data, "HackTheBox site should be present in data.json (PR #444)"

    def test_additional_sites_from_pr_444_leasehackr(self):
        """Test that leasehackr site was also added in PR #444."""
        data = load_data_json()
        assert 'leasehackr' in data, "leasehackr site should be present in data.json (PR #444)"

    def test_additional_sites_from_pr_444_akniga(self):
        """Test that akniga site was also added in PR #444."""
        data = load_data_json()
        assert 'akniga' in data, "akniga site should be present in data.json (PR #444)"

    def test_additional_sites_from_pr_444_gunsandammo(self):
        """Test that GunsAndAmmo site was also added in PR #444."""
        data = load_data_json()
        assert 'GunsAndAmmo' in data, "GunsAndAmmo site should be present in data.json (PR #444)"

    def test_data_json_is_valid_json(self):
        """Test that data.json can be loaded as valid JSON."""
        try:
            data = load_data_json()
            assert isinstance(data, dict), "data.json should contain a JSON object"
        except json.JSONDecodeError as e:
            pytest.fail(f"data.json is not valid JSON: {e}")

    def test_total_site_count_increased_with_new_sites(self):
        """Test that data.json contains at least the newly added sites count."""
        data = load_data_json()
        new_sites = ['babyRU', 'babyblogRU', 'TrashboxRU', 'HackTheBox', 'leasehackr', 'akniga', 'GunsAndAmmo']
        for site in new_sites:
            assert site in data, f"Site '{site}' should be present in data.json after PR #444"
