# Suggested file path: tests/test_gitlab_config.py

import json
import os
import unittest


class TestGitLabConfiguration(unittest.TestCase):
    """Regression tests for Issue #232 - GitLab check method fix."""

    def setUp(self):
        """Load the data.json file."""
        # Try to find data.json relative to this test file or in common locations
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(test_dir)
        
        # Check multiple possible locations
        possible_paths = [
            os.path.join(project_root, 'data.json'),
            os.path.join(test_dir, 'data.json'),
            os.path.join(os.getcwd(), 'data.json'),
        ]
        
        self.data_json_path = None
        for path in possible_paths:
            if os.path.exists(path):
                self.data_json_path = path
                break
        
        self.assertIsNotNone(
            self.data_json_path,
            "Could not find data.json in expected locations"
        )
        
        with open(self.data_json_path, 'r', encoding='utf-8') as f:
            self.data = json.load(f)

    def test_gitlab_entry_exists(self):
        """GitLab entry should exist in data.json."""
        self.assertIn('GitLab', self.data, "GitLab entry missing from data.json")

    def test_gitlab_has_url_probe(self):
        """
        Regression test for Issue #232:
        GitLab config should have a urlProbe pointing to the API endpoint
        for accurate username existence checking.
        
        FAILS on buggy code (no urlProbe field).
        PASSES on fixed code (urlProbe added).
        """
        gitlab_config = self.data['GitLab']
        self.assertIn(
            'urlProbe',
            gitlab_config,
            "GitLab config is missing 'urlProbe' field. "
            "Issue #232: GitLab should use API endpoint to check username existence "
            "instead of relying on message-based error detection."
        )

    def test_gitlab_url_probe_uses_api(self):
        """
        Regression test for Issue #232:
        GitLab's urlProbe should point to the GitLab API users endpoint.
        
        FAILS on buggy code (no urlProbe field).
        PASSES on fixed code (urlProbe = 'https://gitlab.com/api/v4/users?username={}').
        """
        gitlab_config = self.data['GitLab']
        self.assertIn('urlProbe', gitlab_config)
        
        url_probe = gitlab_config['urlProbe']
        self.assertIn(
            'api/v4/users',
            url_probe,
            f"GitLab urlProbe '{url_probe}' should use the GitLab API endpoint "
            "(https://gitlab.com/api/v4/users?username={{}}) for username checking."
        )

    def test_gitlab_url_probe_contains_placeholder(self):
        """
        GitLab's urlProbe should contain '{}' placeholder for username substitution.
        
        FAILS on buggy code (no urlProbe field).
        PASSES on fixed code.
        """
        gitlab_config = self.data['GitLab']
        self.assertIn('urlProbe', gitlab_config)
        
        url_probe = gitlab_config['urlProbe']
        self.assertIn(
            '{}',
            url_probe,
            f"GitLab urlProbe '{url_probe}' should contain '{{}}' placeholder for username."
        )

    def test_gitlab_error_msg_is_empty_array(self):
        """
        Regression test for Issue #232:
        GitLab's errorMsg should be '[]' (empty JSON array) since the API
        returns an empty array when a username doesn't exist.
        
        FAILS on buggy code (errorMsg = 'You need to sign in or sign up before continuing.').
        PASSES on fixed code (errorMsg = '[]').
        """
        gitlab_config = self.data['GitLab']
        
        error_msg = gitlab_config.get('errorMsg', '')
        self.assertEqual(
            error_msg,
            '[]',
            f"GitLab errorMsg should be '[]' (empty API response for non-existent users), "
            f"but got: '{error_msg}'. "
            "Issue #232: The old sign-in redirect message is not reliable for detection."
        )

    def test_gitlab_error_msg_not_signin_message(self):
        """
        Regression test for Issue #232:
        GitLab's errorMsg should NOT be the sign-in page message.
        The old behavior was to check for 'You need to sign in or sign up before continuing.'
        but this was unreliable.
        
        FAILS on buggy code.
        PASSES on fixed code.
        """
        gitlab_config = self.data['GitLab']
        error_msg = gitlab_config.get('errorMsg', '')
        
        old_buggy_error_msg = "You need to sign in or sign up before continuing."
        self.assertNotEqual(
            error_msg,
            old_buggy_error_msg,
            "GitLab errorMsg should not use the sign-in page message. "
            "Issue #232: GitLab redirects unauthenticated requests to sign-in page, "
            "making this error message check unreliable."
        )

    def test_gitlab_url_probe_exact_value(self):
        """
        GitLab's urlProbe should be exactly the API endpoint specified in the fix.
        
        FAILS on buggy code (no urlProbe field).
        PASSES on fixed code.
        """
        gitlab_config = self.data['GitLab']
        self.assertIn('urlProbe', gitlab_config)
        
        expected_probe = 'https://gitlab.com/api/v4/users?username={}'
        actual_probe = gitlab_config['urlProbe']
        
        self.assertEqual(
            actual_probe,
            expected_probe,
            f"GitLab urlProbe should be '{expected_probe}', but got '{actual_probe}'."
        )

    def test_gitlab_error_type_is_message(self):
        """
        GitLab's errorType should remain 'message' (checking response body content).
        This verifies the fix didn't break the error type configuration.
        """
        gitlab_config = self.data['GitLab']
        self.assertEqual(
            gitlab_config.get('errorType'),
            'message',
            "GitLab errorType should be 'message' to check API response content."
        )

    def test_gitlab_url_unchanged(self):
        """
        GitLab's main URL should remain unchanged after the fix.
        """
        gitlab_config = self.data['GitLab']
        self.assertEqual(
            gitlab_config.get('url'),
            'https://gitlab.com/{}',
            "GitLab URL should remain 'https://gitlab.com/{{}}'."
        )


if __name__ == '__main__':
    unittest.main()
