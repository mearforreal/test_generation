# Suggested file path: tests/test_minecraft_site_config.py

"""
Regression test for GitHub Issue #2458 - False negative for Minecraft.
Tests that the Minecraft entry in data.json uses 'message' error type
with the correct error message, not 'status_code' error type.
"""

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file in the project."""
    # Try common locations
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock_project', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock_project', 'resources', 'data.json'),
        os.path.join('sherlock_project', 'resources', 'data.json'),
        os.path.join('sherlock', 'resources', 'data.json'),
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            return os.path.abspath(path)
    
    # Try searching from current working directory
    for root, dirs, files in os.walk('.'):
        for fname in files:
            if fname == 'data.json':
                full_path = os.path.join(root, fname)
                # Make sure it looks like the right file by checking it contains site data
                try:
                    with open(full_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    if 'Minecraft' in data or '1337x' in data:
                        return os.path.abspath(full_path)
                except (json.JSONDecodeError, Exception):
                    pass
    
    return None


@pytest.fixture
def data_json():
    """Load the data.json configuration file."""
    path = get_data_json_path()
    assert path is not None, "Could not find data.json file"
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestMinecraftConfig:
    """Tests for the Minecraft site configuration in data.json."""

    def test_minecraft_entry_exists(self, data_json):
        """Test that the Minecraft entry exists in data.json."""
        assert 'Minecraft' in data_json, "Minecraft entry not found in data.json"

    def test_minecraft_uses_message_error_type_not_status_code(self, data_json):
        """
        Regression test for Issue #2458.
        The buggy code used errorType='status_code' which caused false negatives
        (all usernames returned as 'not found'). The fix changes it to
        errorType='message' so the error message in the response body is checked.
        """
        minecraft_config = data_json['Minecraft']
        
        # This assertion FAILS on buggy code (errorType='status_code')
        # and PASSES on fixed code (errorType='message')
        assert minecraft_config.get('errorType') == 'message', (
            f"Minecraft errorType should be 'message' but got '{minecraft_config.get('errorType')}'. "
            "Using 'status_code' causes false negatives (Issue #2458)."
        )

    def test_minecraft_has_correct_error_message(self, data_json):
        """
        Regression test for Issue #2458.
        The fixed code should use the error message from the API response
        to detect unclaimed usernames.
        """
        minecraft_config = data_json['Minecraft']
        
        # This assertion FAILS on buggy code (no errorMsg field)
        # and PASSES on fixed code (errorMsg = "Couldn't find any profile with name")
        assert 'errorMsg' in minecraft_config, (
            "Minecraft config should have 'errorMsg' field for message-based error detection. "
            "Buggy code uses status_code instead (Issue #2458)."
        )
        
        error_msg = minecraft_config.get('errorMsg')
        assert "Couldn't find any profile with name" in (
            error_msg if isinstance(error_msg, str) else ' '.join(error_msg)
        ), (
            f"Minecraft errorMsg should contain \"Couldn't find any profile with name\" "
            f"but got '{error_msg}'. This message comes from the Mojang API response."
        )

    def test_minecraft_does_not_use_status_code_error_type(self, data_json):
        """
        Explicit test that status_code error type is NOT used for Minecraft.
        The buggy code had errorType='status_code' and errorCode=204,
        which failed because the API doesn't reliably return 204 for missing users.
        """
        minecraft_config = data_json['Minecraft']
        
        # This assertion FAILS on buggy code (errorType='status_code')
        # and PASSES on fixed code (errorType='message')
        assert minecraft_config.get('errorType') != 'status_code', (
            "Minecraft should NOT use 'status_code' errorType. "
            "HTTP status code isn't working for Minecraft API (Issue #2458). "
            "Use 'message' errorType instead."
        )

    def test_minecraft_buggy_error_code_not_present(self, data_json):
        """
        Test that the buggy errorCode=204 configuration is not present.
        The old buggy config had errorCode=204 with status_code error type.
        """
        minecraft_config = data_json['Minecraft']
        
        # The buggy code had errorCode: 204
        # If errorType is 'status_code' AND errorCode is 204, that's the bug
        if minecraft_config.get('errorType') == 'status_code':
            # If we're still using status_code, at minimum it shouldn't be 204
            error_code = minecraft_config.get('errorCode')
            assert error_code != 204, (
                "Minecraft has the buggy configuration: errorType='status_code' with errorCode=204. "
                "This causes false negatives for all username lookups (Issue #2458)."
            )

    def test_minecraft_url_is_mojang_api(self, data_json):
        """Test that the Minecraft URL points to the Mojang API."""
        minecraft_config = data_json['Minecraft']
        url = minecraft_config.get('url', '')
        assert 'api.mojang.com' in url, (
            f"Minecraft URL should use Mojang API (api.mojang.com), got: {url}"
        )
        assert 'users/profiles/minecraft' in url, (
            f"Minecraft URL should use the profiles endpoint, got: {url}"
        )

    def test_minecraft_username_claimed_is_blue(self, data_json):
        """Test that the claimed username for testing is 'blue'."""
        minecraft_config = data_json['Minecraft']
        assert minecraft_config.get('username_claimed') == 'blue', (
            f"Minecraft username_claimed should be 'blue', "
            f"got: {minecraft_config.get('username_claimed')}"
        )
