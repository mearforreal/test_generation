# Suggested file path: tests/test_issue_2242_dot_username_regex.py

"""
Regression test for GitHub Issue #2242:
Having a '.' at the end of a username causes an error.

The fix added regexCheck patterns to Exposure, SmugMug, and Weebly sites
to prevent usernames with dots from being used in subdomain-based URLs.
"""

import json
import re
import unittest
from pathlib import Path


def load_data_json():
    """Load the data.json file from the sherlock project resources."""
    # Try multiple possible locations
    possible_paths = [
        Path(__file__).parent.parent / "sherlock_project" / "resources" / "data.json",
        Path(__file__).parent / "sherlock_project" / "resources" / "data.json",
        Path("sherlock_project") / "resources" / "data.json",
        Path("data.json"),
    ]
    
    for path in possible_paths:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    
    raise FileNotFoundError(
        "Could not find data.json. Tried: " + str(possible_paths)
    )


class TestDotUsernameRegexCheck(unittest.TestCase):
    """
    Tests that sites using subdomain-based URLs have proper regexCheck
    patterns to prevent usernames with dots from causing URL errors.
    
    Issue #2242: A username ending with '.' would create an invalid URL
    like 'username..exposure.co' which causes connection errors.
    """

    @classmethod
    def setUpClass(cls):
        cls.data = load_data_json()

    def _check_site_rejects_dot_username(self, site_name, test_username="user."):
        """Helper to verify a site's regexCheck rejects usernames with dots."""
        self.assertIn(
            site_name, 
            self.data, 
            f"Site '{site_name}' not found in data.json"
        )
        
        site_data = self.data[site_name]
        
        # The site must have a regexCheck field
        self.assertIn(
            "regexCheck",
            site_data,
            f"Site '{site_name}' is missing 'regexCheck' field. "
            f"Without it, usernames with dots can cause invalid subdomain URLs. "
            f"(Bug #2242)"
        )
        
        regex_pattern = site_data["regexCheck"]
        
        # The regexCheck must reject usernames ending with a dot
        match = re.search(regex_pattern, test_username)
        self.assertIsNone(
            match,
            f"Site '{site_name}' regexCheck '{regex_pattern}' "
            f"should reject username '{test_username}' (contains dot) "
            f"but it matched. (Bug #2242)"
        )

    def _check_site_rejects_dot_only_username(self, site_name):
        """Helper to verify a site's regexCheck rejects dot-only usernames."""
        self._check_site_rejects_dot_username(site_name, test_username=".")

    def test_exposure_has_regex_check(self):
        """
        Exposure site must have a regexCheck to prevent dot usernames.
        URL format: https://{username}.exposure.co/
        A username with a dot creates invalid URL like 'user..exposure.co'
        """
        self.assertIn("Exposure", self.data, "Exposure site not found in data.json")
        site_data = self.data["Exposure"]
        
        self.assertIn(
            "regexCheck",
            site_data,
            "Exposure site is missing 'regexCheck' field. "
            "Usernames with dots cause invalid subdomain URLs. (Bug #2242)"
        )

    def test_exposure_regex_rejects_dot_suffix_username(self):
        """
        Exposure's regexCheck must reject usernames ending with a dot.
        e.g., 'user.' would create URL 'user..exposure.co' which is invalid.
        """
        self._check_site_rejects_dot_username("Exposure", "user.")

    def test_exposure_regex_rejects_dot_in_username(self):
        """
        Exposure's regexCheck must reject usernames containing dots.
        e.g., 'user.name' would create URL 'user.name.exposure.co' 
        which is a different subdomain, not the user's profile.
        """
        self._check_site_rejects_dot_username("Exposure", "user.name")

    def test_exposure_regex_accepts_valid_username(self):
        """
        Exposure's regexCheck should still accept valid usernames (no dots).
        """
        self.assertIn("Exposure", self.data)
        site_data = self.data["Exposure"]
        self.assertIn("regexCheck", site_data)
        
        regex_pattern = site_data["regexCheck"]
        valid_username = "validuser123"
        match = re.search(regex_pattern, valid_username)
        self.assertIsNotNone(
            match,
            f"Exposure regexCheck '{regex_pattern}' should accept "
            f"valid username '{valid_username}' but rejected it."
        )

    def test_smugmug_has_regex_check(self):
        """
        SmugMug site must have a regexCheck to prevent dot usernames.
        URL format: https://{username}.smugmug.com
        """
        self.assertIn("SmugMug", self.data, "SmugMug site not found in data.json")
        site_data = self.data["SmugMug"]
        
        self.assertIn(
            "regexCheck",
            site_data,
            "SmugMug site is missing 'regexCheck' field. "
            "Usernames with dots cause invalid subdomain URLs. (Bug #2242)"
        )

    def test_smugmug_regex_rejects_dot_suffix_username(self):
        """
        SmugMug's regexCheck must reject usernames ending with a dot.
        """
        self._check_site_rejects_dot_username("SmugMug", "user.")

    def test_smugmug_regex_rejects_dot_in_username(self):
        """
        SmugMug's regexCheck must reject usernames containing dots.
        """
        self._check_site_rejects_dot_username("SmugMug", "user.name")

    def test_smugmug_regex_accepts_valid_username(self):
        """
        SmugMug's regexCheck should accept valid usernames (no dots).
        """
        self.assertIn("SmugMug", self.data)
        site_data = self.data["SmugMug"]
        self.assertIn("regexCheck", site_data)
        
        regex_pattern = site_data["regexCheck"]
        valid_username = "validuser"
        match = re.search(regex_pattern, valid_username)
        self.assertIsNotNone(
            match,
            f"SmugMug regexCheck '{regex_pattern}' should accept "
            f"valid username '{valid_username}' but rejected it."
        )

    def test_weebly_has_regex_check(self):
        """
        Weebly site must have a regexCheck to prevent dot usernames.
        URL format: https://{username}.weebly.com/
        """
        self.assertIn("Weebly", self.data, "Weebly site not found in data.json")
        site_data = self.data["Weebly"]
        
        self.assertIn(
            "regexCheck",
            site_data,
            "Weebly site is missing 'regexCheck' field. "
            "Usernames with dots cause invalid subdomain URLs. (Bug #2242)"
        )

    def test_weebly_regex_rejects_dot_suffix_username(self):
        """
        Weebly's regexCheck must reject usernames ending with a dot.
        e.g., 'user.' would create URL 'user..weebly.com' which is invalid.
        """
        self._check_site_rejects_dot_username("Weebly", "user.")

    def test_weebly_regex_rejects_dot_in_username(self):
        """
        Weebly's regexCheck must reject usernames containing dots.
        """
        self._check_site_rejects_dot_username("Weebly", "user.name")

    def test_weebly_regex_accepts_valid_username(self):
        """
        Weebly's regexCheck should accept valid usernames (no dots).
        """
        self.assertIn("Weebly", self.data)
        site_data = self.data["Weebly"]
        self.assertIn("regexCheck", site_data)
        
        regex_pattern = site_data["regexCheck"]
        valid_username = "validuser123"
        match = re.search(regex_pattern, valid_username)
        self.assertIsNotNone(
            match,
            f"Weebly regexCheck '{regex_pattern}' should accept "
            f"valid username '{valid_username}' but rejected it."
        )

    def test_subdomain_sites_reject_trailing_dot(self):
        """
        All three affected sites (Exposure, SmugMug, Weebly) must have
        regexCheck patterns that reject the exact problematic input from
        the bug report: a username ending with '.'.
        """
        subdomain_sites = ["Exposure", "SmugMug", "Weebly"]
        problematic_username = "testuser."
        
        for site_name in subdomain_sites:
            with self.subTest(site=site_name):
                self.assertIn(site_name, self.data, 
                              f"Site {site_name} not in data.json")
                
                site_data = self.data[site_name]
                
                self.assertIn(
                    "regexCheck", 
                    site_data,
                    f"{site_name} missing regexCheck (Bug #2242)"
                )
                
                pattern = site_data["regexCheck"]
                match = re.search(pattern, problematic_username)
                self.assertIsNone(
                    match,
                    f"{site_name} regexCheck '{pattern}' should reject "
                    f"username '{problematic_username}' (Bug #2242)"
                )

    def test_exposure_url_uses_subdomain(self):
        """Verify Exposure indeed uses subdomain URL format (requires the fix)."""
        self.assertIn("Exposure", self.data)
        url = self.data["Exposure"].get("url", "")
        self.assertIn("{}", url, "Exposure URL should contain {} placeholder")
        # The URL should be subdomain based
        self.assertRegex(
            url, 
            r"https://\{\}\.",
            "Exposure URL should use subdomain format https://{}.domain.com"
        )

    def test_smugmug_url_uses_subdomain(self):
        """Verify SmugMug indeed uses subdomain URL format (requires the fix)."""
        self.assertIn("SmugMug", self.data)
        url = self.data["SmugMug"].get("url", "")
        self.assertIn("{}", url, "SmugMug URL should contain {} placeholder")
        self.assertRegex(
            url,
            r"https://\{\}\.",
            "SmugMug URL should use subdomain format https://{}.domain.com"
        )

    def test_weebly_url_uses_subdomain(self):
        """Verify Weebly indeed uses subdomain URL format (requires the fix)."""
        self.assertIn("Weebly", self.data)
        url = self.data["Weebly"].get("url", "")
        self.assertIn("{}", url, "Weebly URL should contain {} placeholder")
        self.assertRegex(
            url,
            r"https://\{\}\.",
            "Weebly URL should use subdomain format https://{}.domain.com"
        )


class TestExposureRegexSpecific(unittest.TestCase):
    """Specific tests for the Exposure regexCheck pattern from the fix."""

    @classmethod
    def setUpClass(cls):
        cls.data = load_data_json()
        cls.site_data = cls.data.get("Exposure", {})

    def test_exposure_regex_pattern_is_correct(self):
        """
        The Exposure regexCheck should be '^[a-zA-Z0-9-]{1,63}$' as per the fix.
        This pattern excludes dots, preventing invalid subdomain URLs.
        """
        if "regexCheck" not in self.site_data:
            self.fail(
                "Exposure site missing 'regexCheck'. Bug #2242 not fixed."
            )
        
        pattern = self.site_data["regexCheck"]
        
        # Test that dots are rejected
        dot_usernames = ["user.", ".user", "user.name", ".", "user..name"]
        for username in dot_usernames:
            with self.subTest(username=username):
                match = re.search(pattern, username)
                self.assertIsNone(
                    match,
                    f"Exposure regex '{pattern}' should reject '{username}'"
                )


class TestWeeblyRegexSpecific(unittest.TestCase):
    """Specific tests for the Weebly regexCheck pattern from the fix."""

    @classmethod
    def setUpClass(cls):
        cls.data = load_data_json()
        cls.site_data = cls.data.get("Weebly", {})

    def test_weebly_regex_pattern_rejects_dots(self):
        """
        The Weebly regexCheck should reject dot-containing usernames.
        Pattern from fix: '^[a-zA-Z0-9-]{1,63}$'
        """
        if "regexCheck" not in self.site_data:
            self.fail(
                "Weebly site missing 'regexCheck'. Bug #2242 not fixed."
            )
        
        pattern = self.site_data["regexCheck"]
        
        dot_usernames = ["user.", ".user", "user.name", "."]
        for username in dot_usernames:
            with self.subTest(username=username):
                match = re.search(pattern, username)
                self.assertIsNone(
                    match,
                    f"Weebly regex '{pattern}' should reject '{username}'"
                )


class TestSmugMugRegexSpecific(unittest.TestCase):
    """Specific tests for the SmugMug regexCheck pattern from the fix."""

    @classmethod
    def setUpClass(cls):
        cls.data = load_data_json()
        cls.site_data = cls.data.get("SmugMug", {})

    def test_smugmug_regex_pattern_rejects_dots(self):
        """
        The SmugMug regexCheck should reject dot-containing usernames.
        Pattern from fix: '^[a-zA-Z]{1,35}$'
        """
        if "regexCheck" not in self.site_data:
            self.fail(
                "SmugMug site missing 'regexCheck'. Bug #2242 not fixed."
            )
        
        pattern = self.site_data["regexCheck"]
        
        dot_usernames = ["user.", ".user", "user.name", "."]
        for username in dot_usernames:
            with self.subTest(username=username):
                match = re.search(pattern, username)
                self.assertIsNone(
                    match,
                    f"SmugMug regex '{pattern}' should reject '{username}'"
                )


if __name__ == "__main__":
    unittest.main()
