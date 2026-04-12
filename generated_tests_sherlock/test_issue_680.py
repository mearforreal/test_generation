# Suggested file path: tests/test_mixer_removed.py

"""
Regression test for GitHub Issue #680:
Mixer has shut down and was returning false positives.
This test verifies that mixer.com is NOT present in the main data.json
(it should have been removed), and that it IS present in data_bad_site.json
(as a known bad/removed site).
"""

import json
import os
import unittest


class TestMixerRemoved(unittest.TestCase):
    """Tests to verify that mixer.com has been removed from active sites."""

    def get_data_json_path(self):
        """Get the path to the main data.json file."""
        # Try various possible paths relative to the test file or working directory
        possible_paths = [
            os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
            os.path.join(os.path.dirname(__file__), 'sherlock', 'resources', 'data.json'),
            os.path.join('sherlock', 'resources', 'data.json'),
            'data.json',
        ]
        for path in possible_paths:
            if os.path.exists(path):
                return os.path.abspath(path)
        raise FileNotFoundError("Could not find sherlock/resources/data.json")

    def get_data_bad_site_json_path(self):
        """Get the path to the data_bad_site.json file."""
        possible_paths = [
            os.path.join(os.path.dirname(__file__), '..', 'data_bad_site.json'),
            os.path.join(os.path.dirname(__file__), 'data_bad_site.json'),
            'data_bad_site.json',
        ]
        for path in possible_paths:
            if os.path.exists(path):
                return os.path.abspath(path)
        raise FileNotFoundError("Could not find data_bad_site.json")

    def get_removed_sites_path(self):
        """Get the path to the removed_sites.md file."""
        possible_paths = [
            os.path.join(os.path.dirname(__file__), '..', 'removed_sites.md'),
            os.path.join(os.path.dirname(__file__), 'removed_sites.md'),
            'removed_sites.md',
        ]
        for path in possible_paths:
            if os.path.exists(path):
                return os.path.abspath(path)
        raise FileNotFoundError("Could not find removed_sites.md")

    def test_mixer_not_in_main_data_json(self):
        """
        Regression test for Issue #680:
        mixer.com should NOT be present in the main data.json since the service
        has shut down. The buggy code contained mixer.com in data.json causing
        false positives.
        """
        data_json_path = self.get_data_json_path()
        with open(data_json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # mixer.com should NOT be in the active sites list
        self.assertNotIn(
            'mixer.com',
            data,
            "mixer.com should NOT be in sherlock/resources/data.json because "
            "Mixer has shut down and was causing false positives (Issue #680). "
            "It should be removed from the active sites list."
        )

    def test_mixer_url_not_in_main_data_json(self):
        """
        Verify that no entry in data.json points to mixer.com URLs,
        since the service has shut down.
        """
        data_json_path = self.get_data_json_path()
        with open(data_json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        for site_name, site_data in data.items():
            url = site_data.get('url', '')
            url_main = site_data.get('urlMain', '')
            url_probe = site_data.get('urlProbe', '')
            
            self.assertNotIn(
                'mixer.com',
                url,
                f"Site '{site_name}' has a mixer.com URL which should have been removed (Issue #680)"
            )
            self.assertNotIn(
                'mixer.com',
                url_main,
                f"Site '{site_name}' has a mixer.com urlMain which should have been removed (Issue #680)"
            )
            self.assertNotIn(
                'mixer.com',
                url_probe,
                f"Site '{site_name}' has a mixer.com urlProbe which should have been removed (Issue #680)"
            )

    def test_mixer_in_bad_site_json(self):
        """
        Verify that mixer.com IS present in data_bad_site.json as a known
        bad/removed site. This was added as part of the fix (PR #682).
        """
        data_bad_site_path = self.get_data_bad_site_json_path()
        with open(data_bad_site_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # mixer.com should be in the bad sites list
        self.assertIn(
            'mixer.com',
            data,
            "mixer.com should be in data_bad_site.json to document that it "
            "was removed because Mixer has shut down (PR #682 fix for Issue #680)"
        )

    def test_mixer_removed_sites_documentation(self):
        """
        Verify that removed_sites.md documents the removal of Mixer,
        explaining that the service has shut down.
        """
        removed_sites_path = self.get_removed_sites_path()
        with open(removed_sites_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # The fixed version should document that Mixer was removed
        self.assertIn(
            'Mixer',
            content,
            "removed_sites.md should document that Mixer was removed because "
            "the service has shut down (PR #682 fix for Issue #680)"
        )

    def test_mixer_bad_site_has_correct_structure(self):
        """
        Verify that the mixer.com entry in data_bad_site.json has the
        correct structure as documented in the fix.
        """
        data_bad_site_path = self.get_data_bad_site_json_path()
        with open(data_bad_site_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.assertIn('mixer.com', data, 
                      "mixer.com should be present in data_bad_site.json")
        
        mixer_data = data['mixer.com']
        
        # Verify the entry has the expected fields
        self.assertIn('errorType', mixer_data)
        self.assertEqual(mixer_data['errorType'], 'status_code')
        self.assertIn('url', mixer_data)
        self.assertIn('mixer.com', mixer_data['url'])
        self.assertIn('urlMain', mixer_data)
        self.assertIn('mixer.com', mixer_data['urlMain'])


if __name__ == '__main__':
    unittest.main()
