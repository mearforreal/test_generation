# Suggested file path: tests/test_data_json_usernames.py

"""
Regression tests for GitHub Issue #165 and PR #1398.
Tests that data.json contains the correct username values for Pinterest and VK
after the fix was applied.
"""

import json
import os
import pytest


def load_data_json():
    """Load the data.json file from the sherlock resources directory."""
    # Try multiple possible paths
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'data.json'),
    ]
    
    for path in possible_paths:
        abs_path = os.path.abspath(path)
        if os.path.exists(abs_path):
            with open(abs_path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(
        f"Could not find data.json. Tried: {[os.path.abspath(p) for p in possible_paths]}"
    )


class TestDataJsonUsernames:
    """Tests to verify that data.json has correct username configurations."""

    def setup_method(self):
        """Load data.json before each test."""
        self.data = load_data_json()

    def test_pinterest_username_unclaimed_is_not_noonewouldeverusethis7(self):
        """
        Regression test for Issue #165 / PR #1398.
        
        The username 'noonewouldeverusethis7' was claimed on Pinterest,
        so it should no longer be used as the unclaimed username.
        The fix changed it to 'noonewouldeverusethis76543'.
        
        FAILS on buggy code (username_unclaimed = 'noonewouldeverusethis7')
        PASSES on fixed code (username_unclaimed = 'noonewouldeverusethis76543')
        """
        assert 'Pinterest' in self.data, "Pinterest entry not found in data.json"
        
        pinterest = self.data['Pinterest']
        username_unclaimed = pinterest.get('username_unclaimed', '')
        
        assert username_unclaimed != 'noonewouldeverusethis7', (
            f"Pinterest username_unclaimed is still 'noonewouldeverusethis7' which "
            f"is a claimed username. It should have been updated per Issue #165 fix."
        )

    def test_pinterest_username_unclaimed_is_correct_fixed_value(self):
        """
        Regression test for Issue #165 / PR #1398.
        
        After the fix, Pinterest's username_unclaimed should be 'noonewouldeverusethis76543'.
        
        FAILS on buggy code (username_unclaimed = 'noonewouldeverusethis7')
        PASSES on fixed code (username_unclaimed = 'noonewouldeverusethis76543')
        """
        assert 'Pinterest' in self.data, "Pinterest entry not found in data.json"
        
        pinterest = self.data['Pinterest']
        username_unclaimed = pinterest.get('username_unclaimed', '')
        
        assert username_unclaimed == 'noonewouldeverusethis76543', (
            f"Pinterest username_unclaimed should be 'noonewouldeverusethis76543' "
            f"after the fix, but got '{username_unclaimed}'"
        )

    def test_vk_username_claimed_is_not_smith(self):
        """
        Regression test for Issue #165 / PR #1398.
        
        The username 'smith' was no longer valid as a claimed username for VK.
        The fix changed it to 'brown'.
        
        FAILS on buggy code (username_claimed = 'smith')
        PASSES on fixed code (username_claimed = 'brown')
        """
        assert 'VK' in self.data, "VK entry not found in data.json"
        
        vk = self.data['VK']
        username_claimed = vk.get('username_claimed', '')
        
        assert username_claimed != 'smith', (
            f"VK username_claimed is still 'smith' which may not be a valid "
            f"claimed username. It should have been updated per PR #1398 fix."
        )

    def test_vk_username_claimed_is_correct_fixed_value(self):
        """
        Regression test for Issue #165 / PR #1398.
        
        After the fix, VK's username_claimed should be 'brown'.
        
        FAILS on buggy code (username_claimed = 'smith')
        PASSES on fixed code (username_claimed = 'brown')
        """
        assert 'VK' in self.data, "VK entry not found in data.json"
        
        vk = self.data['VK']
        username_claimed = vk.get('username_claimed', '')
        
        assert username_claimed == 'brown', (
            f"VK username_claimed should be 'brown' after the fix, "
            f"but got '{username_claimed}'"
        )

    def test_pinterest_has_required_fields(self):
        """Verify Pinterest entry has all required fields."""
        assert 'Pinterest' in self.data, "Pinterest entry not found in data.json"
        
        pinterest = self.data['Pinterest']
        required_fields = ['url', 'urlMain', 'username_claimed', 'username_unclaimed']
        
        for field in required_fields:
            assert field in pinterest, f"Pinterest entry missing required field: {field}"

    def test_vk_has_required_fields(self):
        """Verify VK entry has all required fields."""
        assert 'VK' in self.data, "VK entry not found in data.json"
        
        vk = self.data['VK']
        required_fields = ['url', 'urlMain', 'username_claimed', 'username_unclaimed']
        
        for field in required_fields:
            assert field in vk, f"VK entry missing required field: {field}"

    def test_vk_username_unclaimed_unchanged(self):
        """
        Verify that VK's username_unclaimed was not changed by the fix.
        It should still be 'blah62831'.
        """
        assert 'VK' in self.data, "VK entry not found in data.json"
        
        vk = self.data['VK']
        username_unclaimed = vk.get('username_unclaimed', '')
        
        assert username_unclaimed == 'blah62831', (
            f"VK username_unclaimed should be 'blah62831' but got '{username_unclaimed}'"
        )


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
