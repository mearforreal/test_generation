# Suggested file path: tests/test_issue_1417_removed_sites.py

"""
Regression tests for GitHub Issue #1417:
Verifies that non-functional sites (Atom Discussions, Gam1ng, OGUsers, Otzovik, radio_echo_msk)
have been removed from the active data.json and added to removed_sites.json.
"""

import json
import os
import pytest

# Determine paths relative to this test file
TEST_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(TEST_DIR)

DATA_JSON_PATH = os.path.join(PROJECT_ROOT, "sherlock", "resources", "data.json")
REMOVED_SITES_JSON_PATH = os.path.join(PROJECT_ROOT, "removed_sites.json")


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


SITES_TO_BE_REMOVED = [
    "Atom Discussions",
    "Gam1ng",
    "OGUsers",
    "Otzovik",
    "radio_echo_msk",
]


class TestIssue1417RemovedSites:
    """Tests that non-functional sites are removed from data.json."""

    def setup_method(self):
        self.data = load_json(DATA_JSON_PATH)

    @pytest.mark.parametrize("site_name", SITES_TO_BE_REMOVED)
    def test_site_not_in_data_json(self, site_name):
        """
        Each non-functional site should NOT be present in the active data.json.
        This test FAILS on buggy code (sites still present) and
        PASSES on fixed code (sites removed).
        """
        assert site_name not in self.data, (
            f"Site '{site_name}' should have been removed from data.json "
            f"because it is non-functional (Issue #1417), but it is still present."
        )


class TestIssue1417RemovedSitesArchived:
    """Tests that non-functional sites have been added to removed_sites.json."""

    def setup_method(self):
        self.removed = load_json(REMOVED_SITES_JSON_PATH)

    @pytest.mark.parametrize("site_name", SITES_TO_BE_REMOVED)
    def test_site_in_removed_sites_json(self, site_name):
        """
        Each non-functional site SHOULD be present in removed_sites.json
        after the fix is applied.
        This test FAILS on buggy code (not yet archived) and
        PASSES on fixed code (properly archived).
        """
        assert site_name in self.removed, (
            f"Site '{site_name}' should have been added to removed_sites.json "
            f"(Issue #1417), but it was not found there."
        )


class TestIssue1417AtomDiscussionsDetails:
    """Spot-check the details of the Atom Discussions entry in removed_sites.json."""

    def setup_method(self):
        self.removed = load_json(REMOVED_SITES_JSON_PATH)

    def test_atom_discussions_url_in_removed(self):
        """Atom Discussions entry in removed_sites.json should have the correct URL."""
        assert "Atom Discussions" in self.removed, (
            "Atom Discussions must be in removed_sites.json"
        )
        entry = self.removed["Atom Discussions"]
        assert entry.get("url") == "https://discuss.atom.io/u/{}/summary", (
            "Atom Discussions URL in removed_sites.json is incorrect."
        )

    def test_atom_discussions_error_type_in_removed(self):
        """Atom Discussions entry in removed_sites.json should have errorType 'message'."""
        assert "Atom Discussions" in self.removed
        entry = self.removed["Atom Discussions"]
        assert entry.get("errorType") == "message"


class TestIssue1417SiteCountReduced:
    """Verifies the total count of sites in data.json was reduced by the fix."""

    def test_removed_sites_not_in_active_data(self):
        """
        Collectively, none of the 5 removed sites should appear in data.json.
        """
        data = load_json(DATA_JSON_PATH)
        found = [site for site in SITES_TO_BE_REMOVED if site in data]
        assert found == [], (
            f"The following non-functional sites are still present in data.json "
            f"and should be removed (Issue #1417): {found}"
        )
