# Suggested file path: tests/test_data_json_sites.py

import json
import os
import pytest


def load_data_json():
    """Load the data.json file from the project root."""
    # Try to find data.json relative to this test file or the project root
    test_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(test_dir)
    
    data_json_path = os.path.join(project_root, 'data.json')
    if not os.path.exists(data_json_path):
        # Try current directory
        data_json_path = 'data.json'
    
    with open(data_json_path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestDataJsonMastodonInstances:
    """Tests for Mastodon instances added in PR #521 / Issue #522 fix."""

    def test_mastodon_social_exists(self):
        """Test that mastodon.social is present in data.json (added in fix)."""
        data = load_data_json()
        assert 'mastodon.social' in data, (
            "mastodon.social should be present in data.json after the fix"
        )

    def test_mastodon_xyz_exists(self):
        """Test that mastodon.xyz is present in data.json (added in fix)."""
        data = load_data_json()
        assert 'mastodon.xyz' in data, (
            "mastodon.xyz should be present in data.json after the fix"
        )

    def test_mastodon_cloud_exists(self):
        """Test that mastodon.cloud is present in data.json (added in fix)."""
        data = load_data_json()
        assert 'mastodon.cloud' in data, (
            "mastodon.cloud should be present in data.json after the fix"
        )

    def test_mastodon_technology_exists(self):
        """Test that mastodon.technology is present in data.json (added in fix)."""
        data = load_data_json()
        assert 'mastodon.technology' in data, (
            "mastodon.technology should be present in data.json after the fix"
        )

    def test_chaos_social_exists(self):
        """Test that chaos.social is present in data.json (added in fix)."""
        data = load_data_json()
        assert 'chaos.social' in data, (
            "chaos.social should be present in data.json after the fix"
        )

    def test_social_tchncs_de_exists(self):
        """Test that social.tchncs.de is present in data.json (added in fix)."""
        data = load_data_json()
        assert 'social.tchncs.de' in data, (
            "social.tchncs.de should be present in data.json after the fix"
        )

    def test_mstdn_io_renamed_from_mastodon(self):
        """Test that the old 'Mastodon' entry is renamed to 'mstdn.io' in data.json."""
        data = load_data_json()
        assert 'mstdn.io' in data, (
            "mstdn.io should be present in data.json after the fix (renamed from 'Mastodon')"
        )

    def test_old_mastodon_entry_removed(self):
        """Test that the old generic 'Mastodon' entry is removed and replaced by mstdn.io."""
        data = load_data_json()
        # The old entry 'Mastodon' should be replaced by 'mstdn.io'
        # In the fixed version, 'Mastodon' key should not exist (replaced by 'mstdn.io')
        assert 'Mastodon' not in data, (
            "The generic 'Mastodon' key should be replaced by 'mstdn.io' after the fix"
        )

    def test_pr0gramm_exists(self):
        """Test that pr0gramm is present in data.json (added in fix)."""
        data = load_data_json()
        assert 'pr0gramm' in data, (
            "pr0gramm should be present in data.json after the fix"
        )

    def test_mastodon_social_has_required_fields(self):
        """Test that mastodon.social has all required fields."""
        data = load_data_json()
        assert 'mastodon.social' in data, "mastodon.social must exist"
        site = data['mastodon.social']
        assert 'url' in site, "mastodon.social must have 'url' field"
        assert 'urlMain' in site, "mastodon.social must have 'urlMain' field"
        assert 'errorType' in site, "mastodon.social must have 'errorType' field"
        assert 'username_claimed' in site, "mastodon.social must have 'username_claimed' field"
        assert 'username_unclaimed' in site, "mastodon.social must have 'username_unclaimed' field"

    def test_mastodon_social_url_format(self):
        """Test that mastodon.social URL contains proper placeholder."""
        data = load_data_json()
        assert 'mastodon.social' in data, "mastodon.social must exist"
        site = data['mastodon.social']
        assert '{}' in site['url'], "mastodon.social URL must contain '{}' placeholder"
        assert 'mastodon.social' in site['url'], "mastodon.social URL must point to mastodon.social"

    def test_chaos_social_has_required_fields(self):
        """Test that chaos.social has all required fields."""
        data = load_data_json()
        assert 'chaos.social' in data, "chaos.social must exist"
        site = data['chaos.social']
        assert 'url' in site, "chaos.social must have 'url' field"
        assert 'urlMain' in site, "chaos.social must have 'urlMain' field"
        assert 'errorType' in site, "chaos.social must have 'errorType' field"
        assert 'username_claimed' in site, "chaos.social must have 'username_claimed' field"
        assert 'username_unclaimed' in site, "chaos.social must have 'username_unclaimed' field"

    def test_mstdn_io_url_is_correct(self):
        """Test that mstdn.io has the correct URL."""
        data = load_data_json()
        assert 'mstdn.io' in data, "mstdn.io must exist"
        site = data['mstdn.io']
        assert 'mstdn.io' in site['url'], "mstdn.io URL must point to mstdn.io"

    def test_pr0gramm_has_required_fields(self):
        """Test that pr0gramm has all required fields."""
        data = load_data_json()
        assert 'pr0gramm' in data, "pr0gramm must exist"
        site = data['pr0gramm']
        assert 'url' in site, "pr0gramm must have 'url' field"
        assert 'urlMain' in site, "pr0gramm must have 'urlMain' field"
        assert 'errorType' in site, "pr0gramm must have 'errorType' field"
        assert 'username_claimed' in site, "pr0gramm must have 'username_claimed' field"
        assert 'username_unclaimed' in site, "pr0gramm must have 'username_unclaimed' field"

    def test_data_json_is_valid_json(self):
        """Test that data.json is valid JSON (no syntax errors after edits)."""
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        data_json_path = os.path.join(project_root, 'data.json')
        if not os.path.exists(data_json_path):
            data_json_path = 'data.json'
        
        with open(data_json_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            pytest.fail(f"data.json is not valid JSON: {e}")
        
        assert isinstance(data, dict), "data.json root element must be a dict"

    def test_multiple_mastodon_instances_count(self):
        """Test that there are multiple Mastodon-related instances in data.json."""
        data = load_data_json()
        mastodon_sites = [
            key for key in data.keys()
            if 'mastodon' in key.lower() or key in ('mstdn.io', 'chaos.social', 'social.tchncs.de')
        ]
        assert len(mastodon_sites) >= 5, (
            f"Expected at least 5 Mastodon-related sites, found {len(mastodon_sites)}: {mastodon_sites}"
        )

    def test_new_sites_have_at_sign_in_url(self):
        """Test that Mastodon instance URLs use the @ format for usernames."""
        data = load_data_json()
        mastodon_sites = ['mastodon.social', 'mastodon.xyz', 'mastodon.cloud', 
                         'mastodon.technology', 'chaos.social', 'social.tchncs.de', 'mstdn.io']
        
        for site_name in mastodon_sites:
            if site_name in data:
                site = data[site_name]
                assert '@{}' in site['url'] or '@' in site['url'].replace('{}', '@test'), (
                    f"{site_name} URL should use '@{{}}' format for Mastodon usernames, got: {site['url']}"
                )
