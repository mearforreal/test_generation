# Suggested file path: tests/test_facenama_regex.py

"""
Regression test for GitHub Issue #826:
Facenama reports false positive for usernames containing "+"

The fix adds a regexCheck "^[-a-zA-Z0-9_]+$" to the Facenama entry in data.json,
which prevents usernames containing "+" (and other special characters) from being
checked against Facenama (avoiding false positives).
"""

import json
import os
import re
import pytest


def load_data_json():
    """Load the main data.json file."""
    # Try to find data.json relative to the test file or project root
    test_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(test_dir)
    
    candidates = [
        os.path.join(project_root, "sherlock", "resources", "data.json"),
        os.path.join(project_root, "data.json"),
        os.path.join(test_dir, "..", "sherlock", "resources", "data.json"),
        os.path.join(test_dir, "..", "data.json"),
    ]
    
    for candidate in candidates:
        if os.path.exists(candidate):
            with open(candidate, "r", encoding="utf-8") as f:
                return json.load(f)
    
    raise FileNotFoundError("Could not find data.json")


class TestFacenamaRegexCheck:
    """Tests for the Facenama false positive fix (Issue #826)."""

    def test_facenama_has_regex_check(self):
        """
        Facenama entry must have a regexCheck field to prevent false positives.
        
        Bug: Without regexCheck, usernames containing "+" would be checked
        against Facenama and return false positives.
        Fix: Added regexCheck "^[-a-zA-Z0-9_]+$" to Facenama entry.
        """
        data = load_data_json()
        
        assert "Facenama" in data, "Facenama entry should exist in data.json"
        
        facenama = data["Facenama"]
        assert "regexCheck" in facenama, (
            "Facenama entry must have a 'regexCheck' field to prevent false positives "
            "for usernames containing '+' and other special characters (Issue #826)"
        )

    def test_facenama_regex_check_value(self):
        """
        Facenama's regexCheck must be "^[-a-zA-Z0-9_]+$" as specified in the fix.
        """
        data = load_data_json()
        
        assert "Facenama" in data, "Facenama entry should exist in data.json"
        
        facenama = data["Facenama"]
        assert "regexCheck" in facenama, (
            "Facenama entry must have a 'regexCheck' field"
        )
        
        assert facenama["regexCheck"] == "^[-a-zA-Z0-9_]+$", (
            f"Facenama regexCheck should be '^[-a-zA-Z0-9_]+$' but got "
            f"'{facenama.get('regexCheck')}'"
        )

    def test_facenama_regex_rejects_username_with_plus(self):
        """
        The Facenama regexCheck must reject usernames containing '+'.
        
        The example from Issue #826: '4eD29tFpCB89s+wWf' should NOT match
        the Facenama regexCheck, meaning Facenama would be skipped for this username.
        """
        data = load_data_json()
        
        assert "Facenama" in data, "Facenama entry should exist in data.json"
        
        facenama = data["Facenama"]
        assert "regexCheck" in facenama, (
            "Facenama entry must have a 'regexCheck' field"
        )
        
        regex = facenama["regexCheck"]
        
        # The username from the bug report - should NOT match (i.e., should be skipped)
        username_with_plus = "4eD29tFpCB89s+wWf"
        match = re.search(regex, username_with_plus)
        
        assert match is None, (
            f"Facenama regexCheck '{regex}' should NOT match username "
            f"'{username_with_plus}' (containing '+'), but it did. "
            f"This means the false positive bug (Issue #826) is present."
        )

    def test_facenama_regex_accepts_valid_usernames(self):
        """
        The Facenama regexCheck must accept valid usernames (alphanumeric, dash, underscore).
        """
        data = load_data_json()
        
        assert "Facenama" in data, "Facenama entry should exist in data.json"
        
        facenama = data["Facenama"]
        assert "regexCheck" in facenama, (
            "Facenama entry must have a 'regexCheck' field"
        )
        
        regex = facenama["regexCheck"]
        
        valid_usernames = [
            "blue",
            "john_doe",
            "john-doe",
            "JohnDoe123",
            "user_name-123",
        ]
        
        for username in valid_usernames:
            match = re.search(regex, username)
            assert match is not None, (
                f"Facenama regexCheck '{regex}' should match valid username "
                f"'{username}', but it did not."
            )

    def test_facenama_regex_rejects_special_characters(self):
        """
        The Facenama regexCheck must reject usernames with various special characters
        that could cause false positives.
        """
        data = load_data_json()
        
        assert "Facenama" in data, "Facenama entry should exist in data.json"
        
        facenama = data["Facenama"]
        assert "regexCheck" in facenama, (
            "Facenama entry must have a 'regexCheck' field"
        )
        
        regex = facenama["regexCheck"]
        
        # Usernames with special characters that should be rejected
        invalid_usernames = [
            "4eD29tFpCB89s+wWf",  # from bug report
            "user+name",
            "user@name",
            "user name",  # space
            "user.name",
        ]
        
        for username in invalid_usernames:
            match = re.search(regex, username)
            assert match is None, (
                f"Facenama regexCheck '{regex}' should NOT match username "
                f"'{username}' (containing special characters), but it did. "
                f"This could cause false positives."
            )


class TestOpennetRegexCheck:
    """Tests for the opennet false positive fix (Issue #825)."""

    def test_opennet_regex_check_does_not_reject_underscore(self):
        """
        opennet's regexCheck was changed from "^[^_]*$" to "^[^-]*$".
        The old regex rejected usernames with underscores; the new one rejects
        usernames with hyphens instead.
        
        This is Issue #825 fix verification.
        """
        data = load_data_json()
        
        assert "opennet" in data, "opennet entry should exist in data.json"
        
        opennet = data["opennet"]
        assert "regexCheck" in opennet, (
            "opennet entry must have a 'regexCheck' field"
        )
        
        regex = opennet["regexCheck"]
        
        # The fixed regex should be "^[^-]*$" not "^[^_]*$"
        assert regex == "^[^-]*$", (
            f"opennet regexCheck should be '^[^-]*$' (rejects hyphens) "
            f"but got '{regex}'. The buggy version was '^[^_]*$' which "
            f"incorrectly rejected underscores (Issue #825)."
        )

    def test_opennet_regex_rejects_hyphen_usernames(self):
        """
        opennet's fixed regexCheck "^[^-]*$" should reject usernames with hyphens.
        """
        data = load_data_json()
        
        assert "opennet" in data, "opennet entry should exist in data.json"
        opennet = data["opennet"]
        assert "regexCheck" in opennet, "opennet must have regexCheck"
        
        regex = opennet["regexCheck"]
        
        username_with_hyphen = "user-name"
        match = re.search(regex, username_with_hyphen)
        assert match is None, (
            f"opennet regexCheck should reject usernames with hyphens, "
            f"but '{username_with_hyphen}' matched."
        )

    def test_opennet_regex_accepts_underscore_usernames(self):
        """
        opennet's fixed regexCheck "^[^-]*$" should accept usernames with underscores.
        The buggy regex "^[^_]*$" would have rejected these.
        """
        data = load_data_json()
        
        assert "opennet" in data, "opennet entry should exist in data.json"
        opennet = data["opennet"]
        assert "regexCheck" in opennet, "opennet must have regexCheck"
        
        regex = opennet["regexCheck"]
        
        username_with_underscore = "user_name"
        match = re.search(regex, username_with_underscore)
        assert match is not None, (
            f"opennet regexCheck '{regex}' should accept usernames with underscores "
            f"like '{username_with_underscore}', but it didn't. "
            f"The buggy version '^[^_]*$' had this problem."
        )


class TestSitesMovedFromRemovedToMain:
    """Tests verifying that sites previously in removed_sites.json are now in data.json."""

    def test_codepen_in_data_json(self):
        """
        Codepen was moved from removed_sites.json to data.json as part of the fix.
        """
        data = load_data_json()
        assert "Codepen" in data, (
            "Codepen should be in data.json (moved from removed_sites.json in PR #839)"
        )

    def test_coloUrlovers_in_data_json(self):
        """
        ColourLovers was moved from removed_sites.json to data.json as part of the fix.
        """
        data = load_data_json()
        assert "ColourLovers" in data, (
            "ColourLovers should be in data.json (moved from removed_sites.json in PR #839)"
        )

    def test_imgur_in_data_json(self):
        """
        Imgur was moved from removed_sites.json to data.json as part of the fix.
        """
        data = load_data_json()
        assert "Imgur" in data, (
            "Imgur should be in data.json (moved from removed_sites.json in PR #839)"
        )

    def test_imgur_has_url_probe(self):
        """
        Imgur in data.json should have a urlProbe field pointing to the API endpoint.
        """
        data = load_data_json()
        assert "Imgur" in data, "Imgur should be in data.json"
        
        imgur = data["Imgur"]
        assert "urlProbe" in imgur, (
            "Imgur entry should have a 'urlProbe' field for the API endpoint"
        )
        assert "api.imgur.com" in imgur["urlProbe"], (
            f"Imgur urlProbe should point to api.imgur.com, got: {imgur.get('urlProbe')}"
        )
