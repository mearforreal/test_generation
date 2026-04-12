# Suggested file path: test_sites_alphabetical.py

"""
Regression test for GitHub Issue #131 / PR #139:
Sites should be sorted alphabetically in data.json and sites.md.

- FAILS on buggy code (unsorted data.json / sites.md)
- PASSES on fixed code (sorted alphabetically)
"""

import json
import os
import unittest


class TestSitesAlphabeticalSorting(unittest.TestCase):
    """Tests that sites in data.json and sites.md are sorted alphabetically."""

    def _get_data_json_path(self):
        """Locate data.json relative to this test file."""
        test_dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(test_dir, "data.json")

    def _get_sites_md_path(self):
        """Locate sites.md relative to this test file."""
        test_dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(test_dir, "sites.md")

    def test_data_json_keys_are_sorted_alphabetically(self):
        """
        data.json top-level keys (site names) must be in alphabetical order.
        Buggy code has Instagram first, then Twitter, Facebook, etc. (insertion order).
        Fixed code starts with 500px, 9GAG, About.me, ... sorted alphabetically.
        """
        data_json_path = self._get_data_json_path()
        self.assertTrue(
            os.path.exists(data_json_path),
            f"data.json not found at {data_json_path}"
        )

        with open(data_json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        keys = list(data.keys())
        sorted_keys = sorted(keys, key=lambda s: s.lower())

        self.assertEqual(
            keys,
            sorted_keys,
            "data.json keys are not sorted alphabetically.\n"
            f"First few actual keys: {keys[:10]}\n"
            f"First few expected (sorted) keys: {sorted_keys[:10]}"
        )

    def test_data_json_first_key_is_500px(self):
        """
        After sorting, '500px' should be the first entry in data.json.
        Buggy code has 'Instagram' as the first key.
        """
        data_json_path = self._get_data_json_path()
        self.assertTrue(
            os.path.exists(data_json_path),
            f"data.json not found at {data_json_path}"
        )

        with open(data_json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        keys = list(data.keys())
        self.assertGreater(len(keys), 0, "data.json appears to be empty")

        first_key = keys[0]
        self.assertEqual(
            first_key,
            "500px",
            f"Expected first key to be '500px' (alphabetical order), "
            f"but got '{first_key}'. "
            f"This indicates data.json is not sorted alphabetically."
        )

    def test_data_json_instagram_not_first(self):
        """
        'Instagram' should NOT be the first key in data.json.
        In the buggy code, Instagram was the first entry.
        """
        data_json_path = self._get_data_json_path()
        self.assertTrue(
            os.path.exists(data_json_path),
            f"data.json not found at {data_json_path}"
        )

        with open(data_json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        keys = list(data.keys())
        self.assertGreater(len(keys), 0, "data.json appears to be empty")

        first_key = keys[0]
        self.assertNotEqual(
            first_key,
            "Instagram",
            "data.json starts with 'Instagram', indicating it is NOT sorted alphabetically. "
            "The fix should sort keys alphabetically so '500px' comes first."
        )

    def test_data_json_last_key_is_last_fm(self):
        """
        After alphabetical sorting (case-insensitive), 'last.fm' should be
        among the last entries. In the fixed version it's the last key.
        """
        data_json_path = self._get_data_json_path()
        self.assertTrue(
            os.path.exists(data_json_path),
            f"data.json not found at {data_json_path}"
        )

        with open(data_json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        keys = list(data.keys())
        self.assertGreater(len(keys), 0, "data.json appears to be empty")

        last_key = keys[-1]
        self.assertEqual(
            last_key,
            "last.fm",
            f"Expected last key to be 'last.fm' (alphabetical order), "
            f"but got '{last_key}'."
        )

    def test_sites_md_lists_sites_in_alphabetical_order(self):
        """
        sites.md should list sites in alphabetical order.
        Buggy code lists Instagram first (line 1 after header), then Twitter, etc.
        Fixed code lists 500px first.
        """
        sites_md_path = self._get_sites_md_path()
        self.assertTrue(
            os.path.exists(sites_md_path),
            f"sites.md not found at {sites_md_path}"
        )

        with open(sites_md_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        # Find site lines (lines that match "N. [SiteName](url)")
        import re
        site_names = []
        pattern = re.compile(r'^\d+\.\s+\[([^\]]+)\]\(([^)]+)\)')
        for line in lines:
            match = pattern.match(line.strip())
            if match:
                site_names.append(match.group(1))

        self.assertGreater(len(site_names), 0, "No site entries found in sites.md")

        sorted_names = sorted(site_names, key=lambda s: s.lower())

        self.assertEqual(
            site_names,
            sorted_names,
            "sites.md entries are not sorted alphabetically.\n"
            f"First few actual entries: {site_names[:10]}\n"
            f"First few expected (sorted) entries: {sorted_names[:10]}"
        )

    def test_sites_md_first_entry_is_500px(self):
        """
        The first site in sites.md should be '500px' (alphabetical order).
        Buggy code has Instagram as the first site.
        """
        sites_md_path = self._get_sites_md_path()
        self.assertTrue(
            os.path.exists(sites_md_path),
            f"sites.md not found at {sites_md_path}"
        )

        with open(sites_md_path, "r", encoding="utf-8") as f:
            content = f.read()

        import re
        # Find the first site entry
        pattern = re.compile(r'^1\.\s+\[([^\]]+)\]', re.MULTILINE)
        match = pattern.search(content)

        self.assertIsNotNone(match, "Could not find entry '1.' in sites.md")
        first_site = match.group(1)

        self.assertEqual(
            first_site,
            "500px",
            f"Expected first site in sites.md to be '500px', "
            f"but got '{first_site}'. "
            f"This indicates sites.md is not sorted alphabetically."
        )

    def test_data_json_relative_order_500px_before_instagram(self):
        """
        '500px' must appear before 'Instagram' in data.json key order.
        Buggy code had Instagram before 500px.
        """
        data_json_path = self._get_data_json_path()
        self.assertTrue(
            os.path.exists(data_json_path),
            f"data.json not found at {data_json_path}"
        )

        with open(data_json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        keys = list(data.keys())
        self.assertIn("500px", keys, "'500px' not found in data.json")
        self.assertIn("Instagram", keys, "'Instagram' not found in data.json")

        idx_500px = keys.index("500px")
        idx_instagram = keys.index("Instagram")

        self.assertLess(
            idx_500px,
            idx_instagram,
            f"'500px' (index {idx_500px}) should come before 'Instagram' "
            f"(index {idx_instagram}) in alphabetical order, but it doesn't."
        )

    def test_data_json_relative_order_twitter_after_trakt(self):
        """
        'Twitter' must appear after 'Trakt' in data.json key order (alphabetical).
        This checks that the sort is consistent throughout the file.
        """
        data_json_path = self._get_data_json_path()
        self.assertTrue(
            os.path.exists(data_json_path),
            f"data.json not found at {data_json_path}"
        )

        with open(data_json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        keys = list(data.keys())
        self.assertIn("Twitter", keys, "'Twitter' not found in data.json")
        self.assertIn("Trakt", keys, "'Trakt' not found in data.json")

        idx_twitter = keys.index("Twitter")
        idx_trakt = keys.index("Trakt")

        self.assertGreater(
            idx_twitter,
            idx_trakt,
            f"'Twitter' (index {idx_twitter}) should come after 'Trakt' "
            f"(index {idx_trakt}) in alphabetical order, but it doesn't."
        )


if __name__ == "__main__":
    unittest.main()
