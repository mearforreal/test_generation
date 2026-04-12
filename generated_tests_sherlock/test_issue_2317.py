# Suggested file path: tests/test_twitter_urlprobe.py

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
    # Try searching from project root
    for root, dirs, files in os.walk('.'):
        for f in files:
            if f == 'data.json' and 'resources' in root:
                return os.path.abspath(os.path.join(root, f))
    raise FileNotFoundError("Could not find data.json")


@pytest.fixture
def data_json():
    """Load the data.json file."""
    path = get_data_json_path()
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestTwitterUrlProbe:
    """Tests for Twitter/X urlProbe configuration (Issue #2317)."""

    def test_twitter_entry_exists(self, data_json):
        """Twitter entry should exist in data.json."""
        assert 'Twitter' in data_json, "Twitter entry not found in data.json"

    def test_twitter_has_urlprobe(self, data_json):
        """Twitter entry should have a urlProbe field."""
        twitter = data_json.get('Twitter', {})
        assert 'urlProbe' in twitter, "Twitter entry does not have urlProbe field"

    def test_twitter_urlprobe_not_nitter_net(self, data_json):
        """
        Twitter urlProbe should NOT use nitter.net (the broken/down instance).
        
        Bug: The urlProbe was set to https://nitter.net/{} which is down,
        causing false negatives (Twitter accounts not being detected).
        Fix: Updated to use a working nitter instance.
        """
        twitter = data_json.get('Twitter', {})
        url_probe = twitter.get('urlProbe', '')
        
        assert 'nitter.net' not in url_probe, (
            f"Twitter urlProbe is still using the broken nitter.net instance: {url_probe}. "
            "nitter.net is down and causes false negatives. "
            "Should use a working nitter instance instead."
        )

    def test_twitter_urlprobe_uses_privacydev_nitter(self, data_json):
        """
        Twitter urlProbe should use nitter.privacydev.net as the working instance.
        
        Fix from PR #2335: Updated urlProbe from https://nitter.net/{} 
        to https://nitter.privacydev.net/{}.
        """
        twitter = data_json.get('Twitter', {})
        url_probe = twitter.get('urlProbe', '')
        
        assert url_probe == 'https://nitter.privacydev.net/{}', (
            f"Twitter urlProbe should be 'https://nitter.privacydev.net/{{}}' "
            f"but got: '{url_probe}'"
        )

    def test_twitter_urlprobe_is_not_old_broken_value(self, data_json):
        """
        Regression test: Twitter urlProbe must not be the old broken value.
        
        The buggy value was: https://nitter.net/{}
        This caused Issue #2317 where Twitter was not detected for users.
        """
        twitter = data_json.get('Twitter', {})
        old_broken_url_probe = 'https://nitter.net/{}'
        url_probe = twitter.get('urlProbe', '')
        
        assert url_probe != old_broken_url_probe, (
            f"Twitter urlProbe is still set to the old broken value '{old_broken_url_probe}'. "
            "nitter.net is down and causes false negatives for Twitter username detection. "
            "This was reported in Issue #2317 and fixed in PR #2335."
        )

    def test_twitter_url_remains_x_com(self, data_json):
        """Twitter url field should still point to x.com (unchanged by fix)."""
        twitter = data_json.get('Twitter', {})
        url = twitter.get('url', '')
        assert 'x.com' in url, (
            f"Twitter url should point to x.com but got: {url}"
        )

    def test_twitter_username_claimed_remains_blue(self, data_json):
        """Twitter username_claimed should still be 'blue' (unchanged by fix)."""
        twitter = data_json.get('Twitter', {})
        username_claimed = twitter.get('username_claimed', '')
        assert username_claimed == 'blue', (
            f"Twitter username_claimed should be 'blue' but got: {username_claimed}"
        )

    def test_twitter_urlmain_remains_x_com(self, data_json):
        """Twitter urlMain should still be https://x.com/ (unchanged by fix)."""
        twitter = data_json.get('Twitter', {})
        url_main = twitter.get('urlMain', '')
        assert url_main == 'https://x.com/', (
            f"Twitter urlMain should be 'https://x.com/' but got: {url_main}"
        )
