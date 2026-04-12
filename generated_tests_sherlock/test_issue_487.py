```python
# Suggested file path: tests/test_data_json_fixes.py

"""
Regression tests for GitHub Issue #487 / PR #499:
Fix data.json (self-test revealed violations)

These tests verify the specific data.json corrections made in the fix:
- Insanejournal: username_unclaimed changed from "noneownsthisusername" to "dlyr6cd"
- Brew: urlProbe field removed
- KiwiFarms: site removed from data.json (moved to data_bad_site.json)
- LOR: username_claimed changed from "blue" to "red"
- Gitee: username_claimed changed from "blue" to "wizzer"
- Football: username_claimed changed from "blue" to "solo87"
- opennet: username_claimed changed from "blue" to "anonismus"
- toster: username_claimed changed from "blue" to "adam"
- Codementor: removed from data.json (moved to data_bad_site.json)
- YandexMarket: removed from data.json (moved to data_bad_site.json)
- RamblerDating: removed from data.json (moved to data_bad_site.json)
"""

import json
import os
import unittest


def load_data_json():
    """Load the main data.json file."""
    data_json_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data.json")
    with open(data_json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_data_bad_site_json():
    """Load the data_bad_site.json file."""
    data_bad_site_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "data_bad_site.json"
    )
    with open(data_bad_site_path, "r", encoding="utf-8") as f:
        return json.load(f)


class TestInsanerjournalFix(unittest.TestCase):
    """Tests for Insanejournal username_unclaimed fix."""

    def setUp(self):
        self.data = load_data_json()

    def test_insanejournal_username_unclaimed_is_not_old_value(self):
        """
        Bug: Insanejournal had username_unclaimed = "noneownsthisusername" which was actually claimed.
        Fix: Changed to "dlyr6cd".
        This test FAILS on buggy code (old value) and PASSES on fixed code (new value).
        """
        self.assertIn("Insanejournal", self.data, "Insanejournal should exist in data.json")
        site = self.data["Insanejournal"]
        self.assertNotEqual(
            site["username_unclaimed"],
            "noneownsthisusername",
            "Insanejournal username_unclaimed should not be 'noneownsthisusername' (it was a claimed username)"
        )

    def test_insanejournal_username_unclaimed_is_correct_value(self):
        """
        Fix: Insanejournal username_unclaimed should be 'dlyr6cd'.
        """
        self.assertIn("Insanejournal", self.data)
        site = self.data["Insanejournal"]
        self.assertEqual(
            site["username_unclaimed"],
            "dlyr6cd",
            "Insanejournal username_unclaimed should be 'dlyr6cd'"
        )


class TestBrewFix(unittest.TestCase):
    """Tests for Brew urlProbe removal."""

    def setUp(self):
        self.data = load_data_json()

    def test_brew_does_not_have_urlProbe(self):
        """
        Bug: Brew had urlProbe pointing to an API that requires authentication.
        Fix: urlProbe field removed from Brew entry.
        This test FAILS on buggy code (urlProbe present) and PASSES on fixed code (urlProbe absent).
        """
        self.assertIn("Brew", self.data, "Brew should exist in data.json")
        site = self.data["Brew"]
        self.assertNotIn(
            "urlProbe",
            site,
            "Brew should not have a urlProbe field (API requires authentication now)"
        )


class TestKiwiFarmsRemoval(unittest.TestCase):
    """Tests for KiwiFarms removal from data.json."""

    def setUp(self):
        self.data = load_data_json()

    def test_kiwifarms_removed_from_data_json(self):
        """
        Bug: KiwiFarms was in data.json but causes false positives (requires login).
        Fix: KiwiFarms removed from data.json.
        This test FAILS on buggy code (KiwiFarms present) and PASSES on fixed code (KiwiFarms absent).
        """
        self.assertNotIn(
            "KiwiFarms",
            self.data,
            "KiwiFarms should not be in data.json (requires login to view profiles)"
        )


class TestKiwiFarmsInBadSiteJson(unittest.TestCase):
    """Tests for KiwiFarms being present in data_bad_site.json."""

    def setUp(self):
        try:
            self.bad_data = load_data_bad_site_json()
            self.bad_data_loaded = True
        except FileNotFoundError:
            self.bad_data_loaded = False

    def test_kiwifarms_in_bad_site_json(self):
        """
        Fix: KiwiFarms should be moved to data_bad_site.json.
        """
        if not self.bad_data_loaded:
            self.skipTest("data_bad_site.json not found")
        self.assertIn(
            "KiwiFarms",
            self.bad_data,
            "KiwiFarms should be in data_bad_site.json"
        )


class TestLORFix(unittest.TestCase):
    """Tests for LOR username_claimed fix."""

    def setUp(self):
        self.data = load_data_json()

    def test_lor_username_claimed_is_not_blue(self):
        """
        Bug: LOR had username_claimed = "blue" which doesn't exist on that site.
        Fix: Changed to "red".
        This test FAILS on buggy code (username_claimed = "blue") and PASSES on fixed code.
        """
        self.assertIn("LOR", self.data, "LOR should exist in data.json")
        site = self.data["LOR"]
        self.assertNotEqual(
            site["username_claimed"],
            "blue",
            "LOR username_claimed should not be 'blue' (username does not exist on that site)"
        )

    def test_lor_username_claimed_is_correct_value(self):
        """
        Fix: LOR username_claimed should be 'red'.
        """
        self.assertIn("LOR", self.data)
        site = self.data["LOR"]
        self.assertEqual(
            site["username_claimed"],
            "red",
            "LOR username_claimed should be 'red'"
        )


class TestGiteeFix(unittest.TestCase):
    """Tests for Gitee username_claimed fix."""

    def setUp(self):
        self.data = load_data_json()

    def test_gitee_username_claimed_is_not_blue(self):
        """
        Bug: Gitee had username_claimed = "blue" which doesn't exist (Latin usernames not present).
        Fix: Changed to "wizzer".
        This test FAILS on buggy code (username_claimed = "blue") and PASSES on fixed code.
        """
        self.assertIn("Gitee", self.data, "Gitee should exist in data.json")
        site = self.data["Gitee"]
        self.assertNotEqual(
            site["username_claimed"],
            "blue",
            "Gitee username_claimed should not be 'blue' (username does not exist on that site)"
        )

    def test_gitee_username_claimed_is_correct_value(self):
        """
        Fix: Gitee username_claimed should be 'wizzer'.
        """
        self.assertIn("Gitee", self.data)
        site = self.data["Gitee"]
        self.assertEqual(
            site["username_claimed"],
            "wizzer",
            "Gitee username_claimed should be 'wizzer'"
        )


class TestFootballFix(unittest.TestCase):
    """Tests for Football username_claimed fix."""

    def setUp(self):
        self.data = load_data_json()

    def test_football_username_claimed_is_not_blue(self):
        """
        Bug: Football had username_claimed = "blue" which doesn't exist.
        Fix: Changed to "solo87".
        This test FAILS on buggy code and PASSES on fixed code.
        """
        self.assertIn("Football", self.data, "Football should exist in data.json")
        site = self.data["Football"]
        self.assertNotEqual(
            site["username_claimed"],
            "blue",
            "Football username_claimed should not be 'blue'"
        )

    def test_football_username_claimed_is_correct_value(self):
        """
        Fix: Football username_claimed should be 'solo87'.
        """
        self.assertIn("Football", self.data)
        site = self.data["Football"]
        self.assertEqual(
            site["username_claimed"],
            "solo87",
            "Football username_claimed should be 'solo87'"
        )


class TestOpennetFix(unittest.TestCase):
    """Tests for opennet username_claimed fix."""

    def setUp(self):
        self.data = load_data_json()

    def test_opennet_username_claimed_is_not_blue(self):
        """
        Bug: opennet had username_claimed = "blue" which doesn't exist.
        Fix: Changed to "anonismus".
        This test FAILS on buggy code and PASSES on fixed code.
        """
        self.assertIn("opennet", self.data, "opennet should exist in data.json")
        site = self.data["opennet"]
        self.assertNotEqual(
            site["username_claimed"],
            "blue",
            "opennet username_claimed should not be 'blue'"
        )

    def test_opennet_username_claimed_is_correct_value(self):
        """
        Fix: opennet username_claimed should be 'anonismus'.
        """
        self.assertIn("opennet", self.data)
        site = self.data["opennet"]
        self.assertEqual(
            site["username_claimed"],
            "anonismus",
            "opennet username_claimed should be 'anonismus'"
        )


class TestTosterFix(unittest.TestCase):
    """Tests for toster username_claimed fix."""

    def setUp(self):
        self.data = load_data_json()

    def test_toster_username_claimed_is_not_blue(self):
        """
        Bug: toster had username_claimed = "blue" which doesn't exist.
        Fix: Changed to "adam".
        This test FAILS on buggy code and PASSES on fixed code.
        """
        self.assertIn("toster", self.data, "toster should exist in data.json")
        site = self.data["toster"]
        self.assertNotEqual(
            site["username_claimed"],
            "blue",
            "toster username_claimed should not be 'blue'"
        )

    def test_toster_username_claimed_is_correct_value(self):
        """
        Fix: toster username_claimed should be 'adam'.
        """
        self.assertIn("toster", self.data)
        site = self.data["toster"]
        self.assertEqual(
            site["username_claimed"],
            "adam",
            "toster username_claimed should be 'adam'"
        )


class TestCodementorRemoval(unittest.TestCase):
    """Tests for Codementor removal from data.json."""

    def setUp(self):
        self.data = load_data_json()

    def test_codementor_removed_from_data_json(self):
        """
        Bug: Codementor was in data.json but all usernames come back as unclaimed.
        Fix: Codementor removed from data.json.
        This test FAILS on buggy code (Codementor present) and PASSES on fixed code (absent).
        """
        self.assertNotIn(
            "Codementor",
            self.data,
            "Codementor should not be in data.json (all usernames reported as unclaimed)"
        )


class TestYandexMarketRemoval(unittest.TestCase):
    """Tests for YandexMarket removal from data.json."""

    def setUp(self):
        self.data = load_data_json()

    def test_yandexmarket_removed_from_data_json(self):
        """
        Bug: YandexMarket was in data.json but all usernames are reported as existing.
        Fix: YandexMarket removed from data.json.
        This test FAILS on buggy code (YandexMarket present) and PASSES on fixed code (absent).
        """
        self.assertNotIn(
            "YandexMarket",
            self.data,
            "YandexMarket should not be in data.json (all usernames reported as existing)"
        )


class TestRamblerDatingRemoval(unittest.TestCase):
    """Tests for RamblerDating removal from data.json."""

    def setUp(self):
        self.data = load_data_json()

    def test_ramblerdating_removed_from_data_json(self):
        """
        Bug: RamblerDating was in data.json but always times out.
        Fix: RamblerDating removed from data.json.
        This test FAILS on buggy code (RamblerDating present) and PASSES on fixed code (absent).
        """
        self.assertNotIn(
            "RamblerDating",
            self.data,
            "RamblerDating should not be in data.json (site always times out)"
        )


class TestRamblerDatingInBadSiteJson(unittest.TestCase):
    """Tests for RamblerDating being present in data_bad_site.json."""

    def setUp(self):
        try:
            self.bad_data = load_data_bad_site_json()
            self.bad_data_loaded = True
        except FileNotFoundError:
            self.bad_data_loaded = False

    def test_ramblerdating_in_bad_site_json(self):
        """
        Fix: RamblerDating should be moved to data_bad_site.json.
        """
        if not self.bad_data_loaded:
            self.skipTest("data_bad_site.json not found")
        self.assertIn(
            "RamblerDating",
            self.bad_data,
            "RamblerDating should be in data_bad_site.json"
        )


class TestYandexMarketInBadSiteJson(unittest.TestCase):
    """Tests for YandexMarket being present in data_bad_site.json."""

    def setUp(self):
        try:
            self.bad_data = load_data_bad_site_json()
            self.bad_data_loaded = True
        except FileNotFoundError:
            self.bad_data_loaded = False

    def test_yandexmarket_in_bad_site_json(self):
        """
        Fix: YandexMarket should be moved to data_bad_site.json.
        """
        if not self.bad_data_loaded:
            self.skipTest("data_bad_site.json not found")
        self.assertIn(
            "YandexMarket",
            self.bad_data,
            "YandexMarket should be in data_bad_site.json"
        )


class TestCodementorInBadSiteJson(unittest.TestCase):
    """Tests for Codementor being present in data_bad_site.json."""

    def setUp(self):
        try:
            self.bad_data = load_data_bad_site_json()
            self.bad_data_loaded = True
        except FileNotFoundError:
            self.bad_data_loaded