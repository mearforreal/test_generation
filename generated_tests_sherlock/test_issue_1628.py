# Suggested file path: tests/test_sites_username_unclaimed.py

"""
Regression tests for GitHub Issue #1628:
"Remove fixed value of username unclaimed"

Tests verify that:
1. SiteInformation no longer uses a fixed hardcoded username_unclaimed value
2. The username_unclaimed is generated dynamically using secrets.token_urlsafe
3. Two different SiteInformation instances have different username_unclaimed values
4. The username_unclaimed is not any of the known hardcoded values from data.json
"""

import pytest
import sys
import os

# Add the project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sherlock.sites import SiteInformation


# Known hardcoded values that were used in the buggy version
HARDCODED_UNCLAIMED_USERNAMES = [
    "noonewouldeverusethis7",
    "noonewouldeverusethis77777",
    "noonewouldeverusethis",
    "noonewouldeverusethis76543",
    "noonewouldeverusethis789",
    "noonewould_everusethis7",
    "noonewouldeverusethis77",
    "noneownsthisusername7",
    "noonewouldusethis298",
    "noonewould",
    "dlyr6cd",
    "xgtrq",
]


def make_site_information(username_unclaimed="noonewouldeverusethis7"):
    """Helper to create a SiteInformation instance."""
    return SiteInformation(
        name="TestSite",
        url_home="https://example.com/",
        url_username_format="https://example.com/{}",
        username_claimed="blue",
        username_unclaimed=username_unclaimed,
        information={
            "errorType": "status_code",
            "url": "https://example.com/{}",
            "urlMain": "https://example.com/",
            "username_claimed": "blue",
        },
        is_nsfw=False,
    )


class TestUsernameUnclaimedNotHardcoded:
    """Tests that username_unclaimed is not a fixed hardcoded value."""

    def test_username_unclaimed_is_not_noonewouldeverusethis7(self):
        """
        The buggy code uses the passed-in username_unclaimed value directly.
        The fixed code ignores the passed-in value and generates a random token.
        
        This test passes "noonewouldeverusethis7" as the unclaimed username,
        and asserts that the stored value is NOT that hardcoded string.
        On the buggy code, it will be stored as-is and the test will FAIL.
        On the fixed code, secrets.token_urlsafe(32) is used instead, so the
        test will PASS.
        """
        site = make_site_information(username_unclaimed="noonewouldeverusethis7")
        assert site.username_unclaimed != "noonewouldeverusethis7", (
            "username_unclaimed should not be the hardcoded value 'noonewouldeverusethis7'. "
            "It should be dynamically generated."
        )

    def test_username_unclaimed_not_any_known_hardcoded_value(self):
        """
        Verify that username_unclaimed is not any of the known hardcoded values
        that appeared in the buggy data.json / removed_sites.json files.
        """
        site = make_site_information(username_unclaimed="noonewouldeverusethis7")
        assert site.username_unclaimed not in HARDCODED_UNCLAIMED_USERNAMES, (
            f"username_unclaimed '{site.username_unclaimed}' matches a known hardcoded value. "
            "It should be dynamically generated."
        )

    def test_username_unclaimed_is_dynamically_generated(self):
        """
        The fixed code generates a new random token using secrets.token_urlsafe(32).
        Two different instances should (with overwhelming probability) have different
        username_unclaimed values.
        
        On the buggy code, both will have the same hardcoded value -> test FAILS.
        On the fixed code, they will have different random values -> test PASSES.
        """
        site1 = make_site_information(username_unclaimed="noonewouldeverusethis7")
        site2 = make_site_information(username_unclaimed="noonewouldeverusethis7")
        
        assert site1.username_unclaimed != site2.username_unclaimed, (
            "Two different SiteInformation instances should have different username_unclaimed "
            "values since they are randomly generated. If they are the same, a fixed hardcoded "
            "value is being used."
        )

    def test_username_unclaimed_has_sufficient_length(self):
        """
        secrets.token_urlsafe(32) produces a base64url-encoded string of at least 32 chars.
        The hardcoded values like 'noonewouldeverusethis7' are much shorter.
        This verifies that a properly random token is being used.
        """
        site = make_site_information(username_unclaimed="noonewouldeverusethis7")
        # secrets.token_urlsafe(32) produces ~43 characters
        # All known hardcoded values are <= 26 characters
        assert len(site.username_unclaimed) > 26, (
            f"username_unclaimed '{site.username_unclaimed}' (length {len(site.username_unclaimed)}) "
            "is too short to be a secrets.token_urlsafe(32) generated value. "
            "It appears to be a hardcoded value."
        )

    def test_username_unclaimed_ignores_passed_in_value(self):
        """
        In the fixed code, the constructor ignores the username_unclaimed parameter
        and generates its own value. We pass different values and verify neither
        is used as the stored value.
        """
        site_a = make_site_information(username_unclaimed="noonewouldeverusethis7")
        site_b = make_site_information(username_unclaimed="xgtrq")
        
        # Neither should store the passed-in value
        assert site_a.username_unclaimed != "noonewouldeverusethis7", (
            "Fixed code should ignore the passed-in 'noonewouldeverusethis7' value."
        )
        assert site_b.username_unclaimed != "xgtrq", (
            "Fixed code should ignore the passed-in 'xgtrq' value."
        )
        # Both should be different from each other (randomly generated)
        assert site_a.username_unclaimed != site_b.username_unclaimed, (
            "Both instances should have unique randomly generated username_unclaimed values."
        )


class TestDataJsonNoHardcodedUnclaimedUsernames:
    """Tests that data.json entries do not contain hardcoded username_unclaimed values."""

    def _load_data_json(self):
        """Load the data.json file."""
        possible_paths = [
            os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         "sherlock", "resources", "data.json"),
            os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         "data.json"),
        ]
        for path in possible_paths:
            if os.path.exists(path):
                import json
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
        pytest.skip("data.json not found, skipping data.json tests")

    def test_data_json_entries_have_no_username_unclaimed_field(self):
        """
        The fixed data.json removes the 'username_unclaimed' field from all entries.
        The buggy version contains hardcoded 'username_unclaimed' values.
        
        This test verifies that no entry in data.json has a 'username_unclaimed' field.
        """
        data = self._load_data_json()
        
        sites_with_hardcoded_unclaimed = []
        for site_name, site_data in data.items():
            if "username_unclaimed" in site_data:
                sites_with_hardcoded_unclaimed.append(
                    f"{site_name}: '{site_data['username_unclaimed']}'"
                )
        
        assert len(sites_with_hardcoded_unclaimed) == 0, (
            f"The following sites in data.json still have hardcoded 'username_unclaimed' values "
            f"(should be removed per fix for issue #1628):\n" +
            "\n".join(sites_with_hardcoded_unclaimed)
        )

    def test_data_json_no_noonewouldeverusethis_values(self):
        """
        Specifically check that no entry contains the problematic 'noonewouldeverusethis7'
        or similar values.
        """
        data = self._load_data_json()
        
        problematic_entries = []
        for site_name, site_data in data.items():
            unclaimed = site_data.get("username_unclaimed", "")
            if unclaimed in HARDCODED_UNCLAIMED_USERNAMES:
                problematic_entries.append(f"{site_name}: '{unclaimed}'")
        
        assert len(problematic_entries) == 0, (
            f"The following sites have known problematic hardcoded username_unclaimed values:\n" +
            "\n".join(problematic_entries)
        )
