# Suggested file path: tests/test_xhamster_nsfw.py

import json
import os
import unittest


class TestXHamsterNSFW(unittest.TestCase):
    """Regression test for GitHub Issue #1559: xHamster not marked as NSFW"""

    def setUp(self):
        """Load the data.json file from the sherlock resources directory."""
        # Try multiple possible paths for data.json
        possible_paths = [
            os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
            os.path.join(os.path.dirname(__file__), '..', 'data.json'),
            os.path.join(os.path.dirname(__file__), 'sherlock', 'resources', 'data.json'),
            'sherlock/resources/data.json',
            'data.json',
        ]
        
        self.data = None
        for path in possible_paths:
            normalized = os.path.normpath(path)
            if os.path.exists(normalized):
                with open(normalized, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                break
        
        if self.data is None:
            self.fail("Could not find data.json file in expected locations")

    def test_xhamster_exists_in_data(self):
        """Verify that xHamster entry exists in data.json"""
        self.assertIn(
            'xHamster',
            self.data,
            "xHamster entry should exist in data.json"
        )

    def test_xhamster_is_marked_as_nsfw(self):
        """
        Regression test for Issue #1559: xHamster must have isNSFW set to True.
        
        Before fix: xHamster had no 'isNSFW' field, causing it to be displayed
        by default without requiring the --nsfw flag.
        
        After fix: xHamster has 'isNSFW': true, correctly marking it as NSFW content.
        """
        xhamster_data = self.data.get('xHamster', {})
        
        self.assertIn(
            'isNSFW',
            xhamster_data,
            "xHamster entry must have 'isNSFW' field to respect --nsfw argument"
        )
        
        self.assertTrue(
            xhamster_data['isNSFW'],
            "xHamster 'isNSFW' field must be True to be filtered without --nsfw flag"
        )

    def test_xhamster_isnsfw_value_is_boolean_true(self):
        """Verify that xHamster isNSFW is explicitly boolean True, not just truthy."""
        xhamster_data = self.data.get('xHamster', {})
        
        is_nsfw = xhamster_data.get('isNSFW')
        
        self.assertIsNotNone(
            is_nsfw,
            "xHamster 'isNSFW' field should not be None"
        )
        
        self.assertIs(
            is_nsfw,
            True,
            f"xHamster 'isNSFW' must be boolean True, got: {is_nsfw!r}"
        )

    def test_xhamster_url_is_correct(self):
        """Verify xHamster URL format is correct (sanity check)."""
        xhamster_data = self.data.get('xHamster', {})
        
        self.assertEqual(
            xhamster_data.get('url'),
            'https://xhamster.com/users/{}',
            "xHamster URL should be 'https://xhamster.com/users/{}'"
        )

    def test_xhamster_has_error_type(self):
        """Verify xHamster has errorType field (sanity check)."""
        xhamster_data = self.data.get('xHamster', {})
        
        self.assertIn(
            'errorType',
            xhamster_data,
            "xHamster entry should have 'errorType' field"
        )


if __name__ == '__main__':
    unittest.main()
