# Suggested file path: tests/test_sites_schema_key_regression.py

"""
Regression test for GitHub Issue #2108:
"string indices must be integers, not 'str'"

This test verifies that:
1. SitesInformation can handle JSON data containing a "$schema" key without raising TypeError
2. The "$schema" key (which has a string value, not a dict) is gracefully skipped
3. Valid site entries are still loaded correctly when "$schema" is present
"""

import json
import os
import sys
import tempfile
import unittest

# Ensure the sherlock package is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from sherlock.sites import SitesInformation


class TestSchemaKeyRegression(unittest.TestCase):
    """Tests for the $schema key regression (Issue #2108)."""

    def _create_data_file(self, data: dict) -> str:
        """Helper to create a temporary JSON data file and return its path."""
        tmp = tempfile.NamedTemporaryFile(
            mode='w', suffix='.json', delete=False, encoding='utf-8'
        )
        json.dump(data, tmp)
        tmp.close()
        return tmp.name

    def test_schema_key_does_not_cause_type_error(self):
        """
        The buggy code raises TypeError when '$schema' key is present in data.json
        because it tries to access string['url'] etc. (string indices must be integers).
        The fixed code should gracefully skip the '$schema' key and continue.
        """
        data_with_schema = {
            "$schema": "data.schema.json",
            "TestSite": {
                "errorType": "status_code",
                "url": "https://testsite.example.com/{}",
                "urlMain": "https://testsite.example.com/",
                "username_claimed": "testuser"
            }
        }
        data_file = self._create_data_file(data_with_schema)
        try:
            # On buggy code: raises TypeError "string indices must be integers, not 'str'"
            # On fixed code: gracefully skips $schema and loads TestSite
            sites = SitesInformation(data_file_path=data_file)
            # If we get here, no TypeError was raised ¡ª the fix is in place
            # Verify that the valid site was still loaded
            site_names = list(sites)
            self.assertIn(
                "TestSite",
                site_names,
                "TestSite should be loaded even when $schema key is present"
            )
        except TypeError as e:
            self.fail(
                f"SitesInformation raised TypeError when '$schema' key was present: {e}\n"
                "This is the bug from Issue #2108. The fix should catch TypeErrors gracefully."
            )
        finally:
            os.unlink(data_file)

    def test_schema_key_is_skipped_not_added_as_site(self):
        """
        Verify that the '$schema' entry is not treated as a valid site entry.
        It should be skipped, so it must not appear in the loaded sites.
        """
        data_with_schema = {
            "$schema": "data.schema.json",
            "AnotherSite": {
                "errorType": "status_code",
                "url": "https://anothersite.example.com/{}",
                "urlMain": "https://anothersite.example.com/",
                "username_claimed": "someuser"
            }
        }
        data_file = self._create_data_file(data_with_schema)
        try:
            sites = SitesInformation(data_file_path=data_file)
            site_names = list(sites)
            self.assertNotIn(
                "$schema",
                site_names,
                "'$schema' should NOT be treated as a site entry"
            )
            self.assertIn(
                "AnotherSite",
                site_names,
                "AnotherSite should be loaded correctly"
            )
        except TypeError as e:
            self.fail(
                f"SitesInformation raised TypeError when '$schema' key was present: {e}\n"
                "This is the bug from Issue #2108."
            )
        finally:
            os.unlink(data_file)

    def test_no_schema_key_works_correctly(self):
        """
        Baseline: data.json without '$schema' should work fine on both
        buggy and fixed code.
        """
        data_without_schema = {
            "SomeValidSite": {
                "errorType": "status_code",
                "url": "https://somevalidsite.example.com/{}",
                "urlMain": "https://somevalidsite.example.com/",
                "username_claimed": "validuser"
            }
        }
        data_file = self._create_data_file(data_without_schema)
        try:
            sites = SitesInformation(data_file_path=data_file)
            site_names = list(sites)
            self.assertIn("SomeValidSite", site_names)
        finally:
            os.unlink(data_file)

    def test_multiple_valid_sites_with_schema_key(self):
        """
        When '$schema' is present alongside multiple valid sites, all valid
        sites should be loaded and '$schema' should be skipped.
        """
        data_with_schema = {
            "$schema": "data.schema.json",
            "Site1": {
                "errorType": "status_code",
                "url": "https://site1.example.com/{}",
                "urlMain": "https://site1.example.com/",
                "username_claimed": "user1"
            },
            "Site2": {
                "errorType": "message",
                "errorMsg": "Not Found",
                "url": "https://site2.example.com/{}",
                "urlMain": "https://site2.example.com/",
                "username_claimed": "user2"
            }
        }
        data_file = self._create_data_file(data_with_schema)
        try:
            sites = SitesInformation(data_file_path=data_file)
            site_names = list(sites)
            self.assertIn("Site1", site_names)
            self.assertIn("Site2", site_names)
            self.assertNotIn("$schema", site_names)
            self.assertEqual(len(site_names), 2)
        except TypeError as e:
            self.fail(
                f"SitesInformation raised TypeError when '$schema' key was present: {e}\n"
                "This is the bug from Issue #2108."
            )
        finally:
            os.unlink(data_file)


if __name__ == '__main__':
    unittest.main()
