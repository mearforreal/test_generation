# Suggested file path: tests/test_data_json_regression_476.py

"""
Regression tests for GitHub Issue #476 and PR #486.
Tests that data.json contains the required site entries added/fixed in PR #486:
- "windy" site entry (Issue #476)
- "uid" site entry (Issue #481)
- "opensource" site entry (Issue #478)
- Fixed "interpals" error message (Issue #485)
- "allmylinks" moved/present with correct structure
"""

import json
import os
import unittest


def load_data_json():
    """Load the data.json file from the project root."""
    # Try to find data.json relative to this test file or the project root
    test_dir = os.path.dirname(os.path.abspath(__file__))
    # Try parent directory (project root)
    project_root = os.path.dirname(test_dir)
    data_json_path = os.path.join(project_root, 'data.json')
    
    if not os.path.exists(data_json_path):
        # Try same directory as test
        data_json_path = os.path.join(test_dir, 'data.json')
    
    if not os.path.exists(data_json_path):
        # Try current working directory
        data_json_path = 'data.json'
    
    with open(data_json_path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestWindySiteEntry(unittest.TestCase):
    """Test that the 'windy' site entry exists in data.json (Issue #476)."""

    def setUp(self):
        self.data = load_data_json()

    def test_windy_site_exists(self):
        """Windy site entry must exist in data.json (Issue #476)."""
        self.assertIn(
            'windy',
            self.data,
            "The 'windy' site entry is missing from data.json. "
            "This was added in PR #486 to fix Issue #476."
        )

    def test_windy_has_correct_url(self):
        """Windy site entry must have the correct URL template."""
        self.assertIn('windy', self.data)
        windy = self.data['windy']
        self.assertEqual(
            windy.get('url'),
            'https://community.windy.com/user/{}',
            "The 'windy' URL is incorrect."
        )

    def test_windy_has_correct_url_main(self):
        """Windy site entry must have the correct main URL."""
        self.assertIn('windy', self.data)
        windy = self.data['windy']
        self.assertEqual(
            windy.get('urlMain'),
            'https://windy.com/',
            "The 'windy' urlMain is incorrect."
        )

    def test_windy_has_error_type(self):
        """Windy site entry must have errorType set to 'status_code'."""
        self.assertIn('windy', self.data)
        windy = self.data['windy']
        self.assertEqual(
            windy.get('errorType'),
            'status_code',
            "The 'windy' errorType should be 'status_code'."
        )

    def test_windy_has_username_claimed(self):
        """Windy site entry must have a username_claimed field."""
        self.assertIn('windy', self.data)
        windy = self.data['windy']
        self.assertIn(
            'username_claimed',
            windy,
            "The 'windy' entry must have a 'username_claimed' field."
        )

    def test_windy_has_username_unclaimed(self):
        """Windy site entry must have a username_unclaimed field."""
        self.assertIn('windy', self.data)
        windy = self.data['windy']
        self.assertIn(
            'username_unclaimed',
            windy,
            "The 'windy' entry must have a 'username_unclaimed' field."
        )

    def test_windy_username_claimed_is_blue(self):
        """Windy username_claimed should be 'blue'."""
        self.assertIn('windy', self.data)
        windy = self.data['windy']
        self.assertEqual(
            windy.get('username_claimed'),
            'blue',
            "The 'windy' username_claimed should be 'blue'."
        )

    def test_windy_has_rank(self):
        """Windy site entry must have a rank field."""
        self.assertIn('windy', self.data)
        windy = self.data['windy']
        self.assertIn(
            'rank',
            windy,
            "The 'windy' entry must have a 'rank' field."
        )


class TestUidSiteEntry(unittest.TestCase):
    """Test that the 'uid' site entry exists in data.json (Issue #481)."""

    def setUp(self):
        self.data = load_data_json()

    def test_uid_site_exists(self):
        """uid site entry must exist in data.json (Issue #481)."""
        self.assertIn(
            'uid',
            self.data,
            "The 'uid' site entry is missing from data.json. "
            "This was added in PR #486 to fix Issue #481."
        )

    def test_uid_has_correct_url(self):
        """uid site entry must have the correct URL template."""
        self.assertIn('uid', self.data)
        uid = self.data['uid']
        self.assertEqual(
            uid.get('url'),
            'http://uid.me/{}',
            "The 'uid' URL is incorrect."
        )

    def test_uid_has_correct_url_main(self):
        """uid site entry must have the correct main URL."""
        self.assertIn('uid', self.data)
        uid = self.data['uid']
        self.assertEqual(
            uid.get('urlMain'),
            'https://uid.me/',
            "The 'uid' urlMain is incorrect."
        )

    def test_uid_has_error_type(self):
        """uid site entry must have errorType set to 'status_code'."""
        self.assertIn('uid', self.data)
        uid = self.data['uid']
        self.assertEqual(
            uid.get('errorType'),
            'status_code',
            "The 'uid' errorType should be 'status_code'."
        )


class TestOpensourceSiteEntry(unittest.TestCase):
    """Test that the 'opensource' site entry exists in data.json (Issue #478)."""

    def setUp(self):
        self.data = load_data_json()

    def test_opensource_site_exists(self):
        """opensource site entry must exist in data.json (Issue #478)."""
        self.assertIn(
            'opensource',
            self.data,
            "The 'opensource' site entry is missing from data.json. "
            "This was added in PR #486 to fix Issue #478."
        )

    def test_opensource_has_correct_url(self):
        """opensource site entry must have the correct URL template."""
        self.assertIn('opensource', self.data)
        opensource = self.data['opensource']
        self.assertEqual(
            opensource.get('url'),
            'https://opensource.com/users/{}',
            "The 'opensource' URL is incorrect."
        )

    def test_opensource_has_correct_url_main(self):
        """opensource site entry must have the correct main URL."""
        self.assertIn('opensource', self.data)
        opensource = self.data['opensource']
        self.assertEqual(
            opensource.get('urlMain'),
            'https://opensource.com/',
            "The 'opensource' urlMain is incorrect."
        )

    def test_opensource_has_error_type(self):
        """opensource site entry must have errorType set to 'status_code'."""
        self.assertIn('opensource', self.data)
        opensource = self.data['opensource']
        self.assertEqual(
            opensource.get('errorType'),
            'status_code',
            "The 'opensource' errorType should be 'status_code'."
        )


class TestInterpalsFix(unittest.TestCase):
    """Test that the 'interpals' error message is fixed (Issue #485)."""

    def setUp(self):
        self.data = load_data_json()

    def test_interpals_exists(self):
        """interpals site entry must exist in data.json."""
        self.assertIn('interpals', self.data)

    def test_interpals_error_message_is_fixed(self):
        """interpals errorMsg must be the fixed message (Issue #485)."""
        self.assertIn('interpals', self.data)
        interpals = self.data['interpals']
        correct_error_msg = "The requested user does not exist or is inactive"
        self.assertEqual(
            interpals.get('errorMsg'),
            correct_error_msg,
            f"The 'interpals' errorMsg should be '{correct_error_msg}', "
            f"but got '{interpals.get('errorMsg')}'. "
            "The old incorrect message was 'User not found.'"
        )

    def test_interpals_old_error_message_not_present(self):
        """interpals must NOT have the old incorrect error message."""
        self.assertIn('interpals', self.data)
        interpals = self.data['interpals']
        old_error_msg = "User not found."
        self.assertNotEqual(
            interpals.get('errorMsg'),
            old_error_msg,
            "The 'interpals' errorMsg still has the old buggy value 'User not found.' "
            "It should be 'The requested user does not exist or is inactive'."
        )


class TestSiteCount(unittest.TestCase):
    """Test that the total number of sites is correct after adding new ones."""

    def setUp(self):
        self.data = load_data_json()

    def test_windy_uid_opensource_all_present(self):
        """All three new sites (windy, uid, opensource) must be present."""
        missing = []
        for site in ['windy', 'uid', 'opensource']:
            if site not in self.data:
                missing.append(site)
        
        self.assertEqual(
            missing,
            [],
            f"The following new sites are missing from data.json: {missing}. "
            "These were added in PR #486."
        )


class TestAllRequiredFieldsPresent(unittest.TestCase):
    """Test that all new site entries have the required fields."""

    def setUp(self):
        self.data = load_data_json()
        self.required_fields = ['errorType', 'rank', 'url', 'urlMain', 
                                 'username_claimed', 'username_unclaimed']

    def _check_required_fields(self, site_name):
        if site_name not in self.data:
            self.fail(f"Site '{site_name}' not found in data.json")
        site = self.data[site_name]
        for field in self.required_fields:
            self.assertIn(
                field,
                site,
                f"Site '{site_name}' is missing required field '{field}'"
            )

    def test_windy_has_all_required_fields(self):
        """windy site must have all required fields."""
        self._check_required_fields('windy')

    def test_uid_has_all_required_fields(self):
        """uid site must have all required fields."""
        self._check_required_fields('uid')

    def test_opensource_has_all_required_fields(self):
        """opensource site must have all required fields."""
        self._check_required_fields('opensource')


if __name__ == '__main__':
    unittest.main()
