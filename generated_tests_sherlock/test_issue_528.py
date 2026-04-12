# Suggested file path: tests/test_data_json_regression_issue_528.py

"""
Regression tests for GitHub Issue #528 and PR #556.

These tests verify that:
1. Pexels and Pixabay (which use Cloudflare) are removed from data.json
   and moved to data_bad_site.json
2. Problematic sites (Basecamp, Brew, Canva, Fanpop) are removed from data.json
3. BuyMeACoffee uses status_code error type (not message)
4. Codechef uses response_url error type (not status_code)
5. Rajce.net uses status_code error type (not message)
6. The version has been updated to 0.10.8
"""

import json
import os
import sys
import unittest

# Determine base directory (project root)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_JSON = os.path.join(BASE_DIR, "data.json")
DATA_BAD_SITE_JSON = os.path.join(BASE_DIR, "data_bad_site.json")
SHERLOCK_PY = os.path.join(BASE_DIR, "sherlock.py")


def load_data_json():
    with open(DATA_JSON, "r", encoding="utf-8") as f:
        return json.load(f)


def load_data_bad_site_json():
    with open(DATA_BAD_SITE_JSON, "r", encoding="utf-8") as f:
        return json.load(f)


class TestPexelsRemovedFromDataJson(unittest.TestCase):
    """Pexels uses Cloudflare and should be removed from data.json (issue #528)."""

    def test_pexels_not_in_data_json(self):
        """Pexels should NOT be present in data.json (causes false negatives via Cloudflare)."""
        data = load_data_json()
        self.assertNotIn(
            "Pexels",
            data,
            "Pexels is still in data.json but it should have been removed "
            "because Cloudflare blocks requests (issue #528)."
        )

    def test_pexels_in_data_bad_site_json(self):
        """Pexels should be present in data_bad_site.json after being removed from data.json."""
        bad_data = load_data_bad_site_json()
        self.assertIn(
            "Pexels",
            bad_data,
            "Pexels should have been moved to data_bad_site.json."
        )


class TestPixabayRemovedFromDataJson(unittest.TestCase):
    """Pixabay uses Cloudflare and should be removed from data.json (issue #528)."""

    def test_pixabay_not_in_data_json(self):
        """Pixabay should NOT be present in data.json (causes false negatives via Cloudflare)."""
        data = load_data_json()
        self.assertNotIn(
            "Pixabay",
            data,
            "Pixabay is still in data.json but it should have been removed "
            "because Cloudflare blocks requests (issue #528)."
        )

    def test_pixabay_in_data_bad_site_json(self):
        """Pixabay should be present in data_bad_site.json after being removed from data.json."""
        bad_data = load_data_bad_site_json()
        self.assertIn(
            "Pixabay",
            bad_data,
            "Pixabay should have been moved to data_bad_site.json."
        )


class TestBasecampRemovedFromDataJson(unittest.TestCase):
    """Basecamp should be removed from data.json (all usernames report as not existing)."""

    def test_basecamp_not_in_data_json(self):
        """Basecamp should NOT be present in data.json."""
        data = load_data_json()
        self.assertNotIn(
            "Basecamp",
            data,
            "Basecamp is still in data.json but it should have been removed "
            "because all usernames are reported as not existing."
        )

    def test_basecamp_in_data_bad_site_json(self):
        """Basecamp should be present in data_bad_site.json."""
        bad_data = load_data_bad_site_json()
        self.assertIn(
            "Basecamp",
            bad_data,
            "Basecamp should have been moved to data_bad_site.json."
        )


class TestBrewRemovedFromDataJson(unittest.TestCase):
    """Brew redirects to BuyMeACoffee and should be removed from data.json."""

    def test_brew_not_in_data_json(self):
        """Brew should NOT be present in data.json (redirects to BuyMeACoffee)."""
        data = load_data_json()
        self.assertNotIn(
            "Brew",
            data,
            "Brew is still in data.json but it should have been removed "
            "because it redirects to BuyMeACoffee."
        )


class TestCanvaRemovedFromDataJson(unittest.TestCase):
    """Canva should be removed from data.json (all usernames report as not existing)."""

    def test_canva_not_in_data_json(self):
        """Canva should NOT be present in data.json."""
        data = load_data_json()
        self.assertNotIn(
            "Canva",
            data,
            "Canva is still in data.json but it should have been removed "
            "because all usernames are reported as not existing."
        )

    def test_canva_in_data_bad_site_json(self):
        """Canva should be present in data_bad_site.json."""
        bad_data = load_data_bad_site_json()
        self.assertIn(
            "Canva",
            bad_data,
            "Canva should have been moved to data_bad_site.json."
        )


class TestFanpopRemovedFromDataJson(unittest.TestCase):
    """Fanpop should be removed from data.json (all usernames report as not existing)."""

    def test_fanpop_not_in_data_json(self):
        """Fanpop should NOT be present in data.json."""
        data = load_data_json()
        self.assertNotIn(
            "fanpop",
            data,
            "fanpop is still in data.json but it should have been removed "
            "because all usernames are reported as not existing."
        )

    def test_fanpop_in_data_bad_site_json(self):
        """Fanpop should be present in data_bad_site.json."""
        bad_data = load_data_bad_site_json()
        self.assertIn(
            "fanpop",
            bad_data,
            "fanpop should have been moved to data_bad_site.json."
        )


class TestBuyMeACoffeeUpdated(unittest.TestCase):
    """BuyMeACoffee should use status_code error type instead of message."""

    def test_buymeacoffee_uses_status_code(self):
        """BuyMeACoffee errorType should be 'status_code', not 'message'."""
        data = load_data_json()
        self.assertIn("BuyMeACoffee", data, "BuyMeACoffee should still be in data.json.")
        entry = data["BuyMeACoffee"]
        self.assertEqual(
            entry["errorType"],
            "status_code",
            f"BuyMeACoffee errorType is '{entry['errorType']}' but should be 'status_code'. "
            "The site gives a clean 404 error when a username is not found."
        )

    def test_buymeacoffee_does_not_use_message_type(self):
        """BuyMeACoffee should not use 'message' errorType anymore."""
        data = load_data_json()
        if "BuyMeACoffee" not in data:
            self.skipTest("BuyMeACoffee not in data.json")
        entry = data["BuyMeACoffee"]
        self.assertNotEqual(
            entry["errorType"],
            "message",
            "BuyMeACoffee still uses 'message' errorType, should be 'status_code'."
        )


class TestCodechefUpdated(unittest.TestCase):
    """Codechef should use response_url error type instead of status_code."""

    def test_codechef_uses_response_url(self):
        """Codechef errorType should be 'response_url', not 'status_code'."""
        data = load_data_json()
        self.assertIn("Codechef", data, "Codechef should still be in data.json.")
        entry = data["Codechef"]
        self.assertEqual(
            entry["errorType"],
            "response_url",
            f"Codechef errorType is '{entry['errorType']}' but should be 'response_url'. "
            "Codechef updated their site and now redirects when username doesn't exist."
        )

    def test_codechef_has_error_url(self):
        """Codechef should have an errorUrl field when using response_url detection."""
        data = load_data_json()
        if "Codechef" not in data:
            self.skipTest("Codechef not in data.json")
        entry = data["Codechef"]
        self.assertIn(
            "errorUrl",
            entry,
            "Codechef should have an 'errorUrl' field when using 'response_url' errorType."
        )
        self.assertEqual(
            entry["errorUrl"],
            "https://www.codechef.com/",
            f"Codechef errorUrl is '{entry.get('errorUrl')}' but should be 'https://www.codechef.com/'."
        )

    def test_codechef_does_not_use_status_code(self):
        """Codechef should not use 'status_code' errorType anymore."""
        data = load_data_json()
        if "Codechef" not in data:
            self.skipTest("Codechef not in data.json")
        entry = data["Codechef"]
        self.assertNotEqual(
            entry["errorType"],
            "status_code",
            "Codechef still uses 'status_code' errorType, should be 'response_url'."
        )


class TestRajceNetUpdated(unittest.TestCase):
    """Rajce.net should use status_code error type instead of message."""

    def test_rajcenet_uses_status_code(self):
        """Rajce.net errorType should be 'status_code', not 'message'."""
        data = load_data_json()
        self.assertIn("Rajce.net", data, "Rajce.net should still be in data.json.")
        entry = data["Rajce.net"]
        self.assertEqual(
            entry["errorType"],
            "status_code",
            f"Rajce.net errorType is '{entry['errorType']}' but should be 'status_code'."
        )

    def test_rajcenet_does_not_use_message_type(self):
        """Rajce.net should not use 'message' errorType anymore."""
        data = load_data_json()
        if "Rajce.net" not in data:
            self.skipTest("Rajce.net not in data.json")
        entry = data["Rajce.net"]
        self.assertNotEqual(
            entry["errorType"],
            "message",
            "Rajce.net still uses 'message' errorType, should be 'status_code'."
        )


class TestVersionUpdated(unittest.TestCase):
    """The version number should be updated to 0.10.8."""

    def test_version_is_0_10_8(self):
        """sherlock.py __version__ should be '0.10.8'."""
        version = None
        try:
            with open(SHERLOCK_PY, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip().startswith("__version__"):
                        # e.g. __version__ = "0.10.8"
                        parts = line.split("=", 1)
                        if len(parts) == 2:
                            version = parts[1].strip().strip('"').strip("'")
                        break
        except FileNotFoundError:
            self.skipTest(f"sherlock.py not found at {SHERLOCK_PY}")

        self.assertIsNotNone(version, "Could not find __version__ in sherlock.py")
        self.assertEqual(
            version,
            "0.10.8",
            f"Version is '{version}' but should be '0.10.8' after the fix."
        )


class TestSiteCountReduced(unittest.TestCase):
    """The number of sites in data.json should be reduced after removing broken sites."""

    def test_data_json_does_not_contain_all_removed_sites(self):
        """
        After the fix, removed sites (Pexels, Pixabay, Basecamp, Brew, Canva, fanpop)
        should not be in data.json.
        """
        data = load_data_json()
        removed_sites = ["Pexels", "Pixabay", "Basecamp", "Brew", "Canva", "fanpop"]
        found_removed = [site for site in removed_sites if site in data]
        self.assertEqual(
            found_removed,
            [],
            f"The following sites that should have been removed are still in data.json: "
            f"{found_removed}"
        )


if __name__ == "__main__":
    unittest.main()
