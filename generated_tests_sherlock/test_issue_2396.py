# Suggested file path: tests/test_instagram_middleware_fix.py

"""
Regression test for GitHub Issue #2396 / PR #2403:
- Instagram urlProbe should use imginn.com, not picuki.com
- AskFM should not be present in data.json
"""

import json
import os
import pytest


DATA_JSON_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "sherlock_project",
    "resources",
    "data.json",
)


def load_data():
    with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def test_instagram_urlprobe_is_not_picuki():
    """
    Regression test for issue #2396:
    Instagram urlProbe must NOT point to picuki.com (which switched to TikTok).
    Buggy code: urlProbe = "https://www.picuki.com/profile/{}"
    Fixed code: urlProbe = "https://imginn.com/{}"
    """
    data = load_data()
    assert "Instagram" in data, "Instagram entry must exist in data.json"
    instagram = data["Instagram"]
    url_probe = instagram.get("urlProbe", "")
    assert "picuki.com" not in url_probe, (
        f"Instagram urlProbe still points to picuki.com: '{url_probe}'. "
        "This site no longer supports Instagram lookups (issue #2396)."
    )


def test_instagram_urlprobe_is_imginn():
    """
    Regression test for PR #2403:
    Instagram urlProbe must point to imginn.com after the fix.
    """
    data = load_data()
    assert "Instagram" in data, "Instagram entry must exist in data.json"
    instagram = data["Instagram"]
    url_probe = instagram.get("urlProbe", "")
    assert "imginn.com" in url_probe, (
        f"Instagram urlProbe does not point to imginn.com: '{url_probe}'. "
        "Expected the updated middleware from PR #2403."
    )


def test_instagram_urlprobe_contains_placeholder():
    """
    Instagram urlProbe must contain the '{}' username placeholder.
    """
    data = load_data()
    assert "Instagram" in data, "Instagram entry must exist in data.json"
    instagram = data["Instagram"]
    url_probe = instagram.get("urlProbe", "")
    assert "{}" in url_probe, (
        f"Instagram urlProbe does not contain '{{}}' placeholder: '{url_probe}'."
    )


def test_askfm_removed_from_data():
    """
    Regression test for PR #2403:
    AskFM should be removed from data.json as part of the cleanup.
    Buggy code: AskFM entry exists in data.json
    Fixed code: AskFM entry is removed
    """
    data = load_data()
    assert "AskFM" not in data, (
        "AskFM entry still exists in data.json but should have been removed in PR #2403."
    )


def test_instagram_main_url_unchanged():
    """
    The Instagram main URL and profile URL should remain unchanged.
    Only the urlProbe (middleware) should be updated.
    """
    data = load_data()
    assert "Instagram" in data, "Instagram entry must exist in data.json"
    instagram = data["Instagram"]
    assert instagram.get("url") == "https://instagram.com/{}", (
        f"Instagram url changed unexpectedly: {instagram.get('url')}"
    )
    assert instagram.get("urlMain") == "https://instagram.com/", (
        f"Instagram urlMain changed unexpectedly: {instagram.get('urlMain')}"
    )


def test_instagram_has_urlprobe():
    """
    Instagram entry must have a urlProbe field defined (middleware is required).
    """
    data = load_data()
    assert "Instagram" in data, "Instagram entry must exist in data.json"
    instagram = data["Instagram"]
    assert "urlProbe" in instagram, (
        "Instagram entry is missing the 'urlProbe' field entirely."
    )
