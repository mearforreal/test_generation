```python
# Suggested file path: tests/test_dot_username_regression.py

"""
Regression test for GitHub Issue #1519:
Errors when username contains dot ('.')

Tests that sites with subdomain-based URLs (e.g., https://{}.booth.pm/)
have a regexCheck that prevents usernames with dots from being used,
which would cause malformed URLs like 'user..booth.pm'.
"""

import json
import os
import re
import unittest


class TestDotUsernameRegression(unittest.TestCase):
    """
    Regression tests for Issue #1519: Errors when username contains dot ('.')
    
    When a username contains a dot and is used in a subdomain-based URL
    (e.g., https://{}.booth.pm/), it creates invalid URLs like
    'user..booth.pm' which cause LocationParseError.
    
    The fix adds regexCheck fields to sites with subdomain-based URLs
    to reject usernames containing dots.
    """

    @classmethod
    def setUpClass(cls):
        """Load the data.json file from the sherlock resources directory."""
        # Try multiple possible paths for data.json
        possible_paths = [
            os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
            os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'data.json'),
            os.path.join(os.path.dirname(__file__), '..', 'data.json'),
            os.path.join('sherlock', 'resources', 'data.json'),
            os.path.join('sherlock', 'data.json'),
            'data.json',
        ]
        
        cls.data = None
        cls.data_path = None
        
        for path in possible_paths:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    cls.data = json.load(f)
                cls.data_path = path
                break
        
        if cls.data is None:
            raise FileNotFoundError(
                "Could not find data.json. Tried: " + str(possible_paths)
            )

    def _is_subdomain_url(self, url):
        """
        Check if a URL uses the username as a subdomain component.
        e.g., https://{}.booth.pm/ -> True
              https://booth.pm/u/{} -> False
        """
        # Check if {} appears before a domain (i.e., as subdomain)
        # Pattern: starts with protocol, then {}.
        return bool(re.search(r'https?://\{\}\.', url))

    def _username_with_dot_would_be_invalid(self, url):
        """
        Check if inserting a username with a dot would create an invalid URL.
        e.g., https://{}.booth.pm/ + 'user.' -> 'https://user..booth.pm/' (invalid)
        """
        if self._is_subdomain_url(url):
            # A username ending with dot or containing consecutive dots
            # would make the URL invalid
            return True
        return False

    def test_booth_has_regex_check(self):
        """
        BOOTH site must have a regexCheck to prevent dot-usernames.
        
        Without regexCheck, username 'user.' would generate URL
        'https://user..booth.pm/' causing LocationParseError.
        """
        self.assertIn('BOOTH', self.data, "BOOTH site should exist in data.json")
        booth = self.data['BOOTH']
        
        # Verify BOOTH uses subdomain URL pattern
        url = booth.get('url', '')
        self.assertTrue(
            self._is_subdomain_url(url),
            f"BOOTH URL '{url}' should use subdomain pattern https://{{}}.booth.pm/"
        )
        
        # The fix: BOOTH must have a regexCheck
        self.assertIn(
            'regexCheck', booth,
            "BOOTH must have 'regexCheck' to prevent usernames with dots "
            "from causing 'https://user..booth.pm' URL errors (Issue #1519)"
        )

    def test_booth_regex_rejects_dot_usernames(self):
        """
        BOOTH regexCheck must reject usernames containing dots.
        """
        self.assertIn('BOOTH', self.data)
        booth = self.data['BOOTH']
        
        self.assertIn('regexCheck', booth,
                      "BOOTH must have 'regexCheck' field (Issue #1519 fix)")
        
        regex = booth['regexCheck']
        
        # Usernames with dots must NOT match (should be rejected)
        dot_usernames = ['user.', '.user', 'us.er', 'user..name', '.']
        for username in dot_usernames:
            match = re.search(regex, username)
            self.assertIsNone(
                match,
                f"BOOTH regexCheck '{regex}' should reject username '{username}' "
                f"containing a dot (would create invalid subdomain URL)"
            )

    def test_booth_regex_accepts_valid_usernames(self):
        """
        BOOTH regexCheck must still accept valid usernames (no dots).
        """
        self.assertIn('BOOTH', self.data)
        booth = self.data['BOOTH']
        
        self.assertIn('regexCheck', booth,
                      "BOOTH must have 'regexCheck' field (Issue #1519 fix)")
        
        regex = booth['regexCheck']
        
        # Valid usernames (no dots) should match
        valid_usernames = ['username', 'user123', 'user_name', 'user-name', 'User123']
        for username in valid_usernames:
            match = re.search(regex, username)
            self.assertIsNotNone(
                match,
                f"BOOTH regexCheck '{regex}' should accept valid username '{username}'"
            )

    def test_carbonmade_has_regex_check(self):
        """
        Carbonmade site must have a regexCheck to prevent dot-usernames.
        URL: https://{}.carbonmade.com
        """
        self.assertIn('Carbonmade', self.data, "Carbonmade site should exist in data.json")
        site = self.data['Carbonmade']
        
        url = site.get('url', '')
        self.assertTrue(
            self._is_subdomain_url(url),
            f"Carbonmade URL '{url}' should use subdomain pattern"
        )
        
        self.assertIn(
            'regexCheck', site,
            "Carbonmade must have 'regexCheck' to prevent dot-username URL errors (Issue #1519)"
        )

    def test_crevado_has_regex_check(self):
        """
        Crevado site must have a regexCheck to prevent dot-usernames.
        URL: https://{}.crevado.com
        """
        self.assertIn('Crevado', self.data, "Crevado site should exist in data.json")
        site = self.data['Crevado']
        
        url = site.get('url', '')
        self.assertTrue(
            self._is_subdomain_url(url),
            f"Crevado URL '{url}' should use subdomain pattern"
        )
        
        self.assertIn(
            'regexCheck', site,
            "Crevado must have 'regexCheck' to prevent dot-username URL errors (Issue #1519)"
        )

    def test_gitbook_has_regex_check(self):
        """
        GitBook site must have a regexCheck to prevent dot-usernames.
        URL: https://{}.gitbook.io/
        """
        self.assertIn('GitBook', self.data, "GitBook site should exist in data.json")
        site = self.data['GitBook']
        
        url = site.get('url', '')
        self.assertTrue(
            self._is_subdomain_url(url),
            f"GitBook URL '{url}' should use subdomain pattern"
        )
        
        self.assertIn(
            'regexCheck', site,
            "GitBook must have 'regexCheck' to prevent dot-username URL errors (Issue #1519)"
        )

    def test_itchio_has_regex_check(self):
        """
        Itch.io site must have a regexCheck to prevent dot-usernames.
        URL: https://{}.itch.io/
        """
        self.assertIn('Itch.io', self.data, "Itch.io site should exist in data.json")
        site = self.data['Itch.io']
        
        url = site.get('url', '')
        self.assertTrue(
            self._is_subdomain_url(url),
            f"Itch.io URL '{url}' should use subdomain pattern"
        )
        
        self.assertIn(
            'regexCheck', site,
            "Itch.io must have 'regexCheck' to prevent dot-username URL errors (Issue #1519)"
        )

    def test_jimdo_has_regex_check(self):
        """
        Jimdo site must have a regexCheck to prevent dot-usernames.
        URL: https://{}.jimdosite.com
        """
        self.assertIn('Jimdo', self.data, "Jimdo site should exist in data.json")
        site = self.data['Jimdo']
        
        url = site.get('url', '')
        self.assertTrue(
            self._is_subdomain_url(url),
            f"Jimdo URL '{url}' should use subdomain pattern"
        )
        
        self.assertIn(
            'regexCheck', site,
            "Jimdo must have 'regexCheck' to prevent dot-username URL errors (Issue #1519)"
        )

    def test_skyrock_has_regex_check(self):
        """
        skyrock site must have a regexCheck to prevent dot-usernames.
        URL: https://{}.skyrock.com/
        """
        self.assertIn('skyrock', self.data, "skyrock site should exist in data.json")
        site = self.data['skyrock']
        
        url = site.get('url', '')
        self.assertTrue(
            self._is_subdomain_url(url),
            f"skyrock URL '{url}' should use subdomain pattern"
        )
        
        self.assertIn(
            'regexCheck', site,
            "skyrock must have 'regexCheck' to prevent dot-username URL errors (Issue #1519)"
        )

    def test_wix_has_regex_check(self):
        """
        Wix site must have a regexCheck to prevent dot-usernames.
        URL: https://{}.wix.com
        """
        self.assertIn('Wix', self.data, "Wix site should exist in data.json")
        site = self.data['Wix']
        
        url = site.get('url', '')
        self.assertTrue(
            self._is_subdomain_url(url),
            f"Wix URL '{url}' should use subdomain pattern"
        )
        
        self.assertIn(
            'regexCheck', site,
            "Wix must have 'regexCheck' to prevent dot-username URL errors (Issue #1519)"
        )

    def test_webnode_has_regex_check(self):
        """
        WebNode site must have a regexCheck to prevent dot-usernames.
        URL: https://{}.webnode.cz/
        """
        self.assertIn('WebNode', self.data, "WebNode site should exist in data.json")
        site = self.data['WebNode']
        
        url = site.get('url', '')
        self.assertTrue(
            self._is_subdomain_url(url),
            f"WebNode URL '{url}' should use subdomain pattern"
        )
        
        self.assertIn(
            'regexCheck', site,
            "WebNode must have 'regexCheck' to prevent dot-username URL errors (Issue #1519)"
        )

    def test_nnru_has_regex_check(self):
        """
        nnRU site must have a regexCheck to prevent dot-usernames.
        URL: https://{}.www.nn.ru/
        """
        self.assertIn('nnRU', self.data, "nnRU site should exist in data.json")
        site = self.data['nnRU']
        
        url = site.get('url', '')
        self.assertTrue(
            self._is_subdomain_url(url),
            f"nnRU URL '{url}' should use subdomain pattern"
        )
        
        self.assertIn(
            'regexCheck', site,
            "nnRU must have 'regexCheck' to prevent dot-username URL errors (Issue #1519)"
        )

    def test_rajce_has_regex_check(self):
        """
        Rajce.net site must have a regexCheck to prevent dot-usernames.
        URL: https://{}.rajce.idnes.cz/
        """
        self.assertIn('Rajce.net', self.data, "Rajce.net site should exist in data.json")
        site = self.data['Rajce.net']
        
        url = site.get('url', '')
        self.assertTrue(
            self._is_subdomain_url(url),
            f"Rajce.net URL '{url}' should use subdomain pattern"
        )
        
        self.assertIn(
            'regexCheck', site,
            "Rajce.net must have 'regexCheck' to prevent dot-username URL errors (Issue #1519)"
        )

    def test_all_subdomain_sites_have_regex_check(self):
        """
        All sites using subdomain URL pattern (https://{}.domain.com) must have
        a regexCheck that prevents usernames with dots.
        
        This is the core regression test for Issue #1519.
        """
        # Sites that are known to use subdomain patterns and were fixed
        subdomain_sites_fixed = [
            'BOOTH', 'Carbonmade', 'Crevado', 'GitBook', 'Itch.io',
            'Jimdo', 'Rajce.net', 'WebNode', 'Wix', 'nnRU', 'skyrock'
        ]
        
        missing_regex = []
        
        for site_name in subdomain_sites_fixed:
            if site_name not in self.data:
                continue
                
            site = self.data[site_name]
            url = site.get('url', '')
            
            if self._is_subdomain_url(url):
                if 'regexCheck' not in site:
                    missing_regex.append(site_name)
        
        self.assertEqual(
            missing_regex, [],
            f"The following subdomain-URL sites are missing 'regexCheck' "
            f"(Issue #1519 fix): {missing_regex}. "
            f"Sites with URLs like 'https://{{}}.domain.com' must have a "
            f"regexCheck to prevent dot-containing usernames from creating "
            f"malformed URLs like 'user..domain.com'."
        )

    def test_dot_username_would_cause_double_dot_url_for_booth(self):
        """
        Demonstrate that without regexCheck, a dot-username creates invalid URL.
        
        This test verifies the regexCheck is both present AND rejects dot usernames,
        which would otherwise create URLs like 'https://user..booth.pm/'.
        """
        self.assertIn('BOOTH', self.data)
        booth = self.data['BOOTH']
        
        url_template = booth.get('url', '')
        
        # Simulate what happens with a dot-username
        dot_username = 'user.'
        would_be_url = url_template.replace('{}', dot_username)
        
        # The problematic URL would be 'https://user..booth.pm/'
        self.assertIn(
            '..', would_be_url,
            "Sanity check: dot username creates double