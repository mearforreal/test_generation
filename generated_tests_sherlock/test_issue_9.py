# Suggested file path: test_sherlock_regression.py

import pytest
import unittest
from unittest.mock import patch, MagicMock, mock_open
import json
import sys
import os

# Test data simulating a data.json with a site that doesn't support periods
# and one that does
MOCK_DATA = {
    "TestSite": {
        "url": "https://testsite.com/{}",
        "errorType": "status_code",
        "noPeriod": None
    },
    "NoPeriodSite": {
        "url": "https://noperiodsite.com/{}",
        "errorType": "status_code",
        "noPeriod": "True"
    }
}


class TestMakeRequestFunction(unittest.TestCase):
    """Test that make_request function exists and handles errors gracefully."""

    def test_make_request_function_exists(self):
        """The fixed code introduces make_request function; buggy code doesn't have it."""
        try:
            from sherlock import make_request
            # If we can import it, the fixed code is in place
            self.assertTrue(callable(make_request))
        except ImportError:
            self.fail("make_request function does not exist - this is the buggy version")

    def test_make_request_returns_none_on_connection_error(self):
        """make_request should return (None, '') on connection errors instead of crashing."""
        try:
            from sherlock import make_request
        except ImportError:
            self.fail("make_request function does not exist - this is the buggy version")

        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.12; rv:55.0) Gecko/20100101 Firefox/55.0'
        }

        with patch('requests.get') as mock_get:
            mock_get.side_effect = Exception("Connection failed")
            # The buggy code would crash here; fixed code should handle it
            try:
                result = make_request(
                    url="https://example.com/user.name",
                    headers=headers,
                    error_type="status_code",
                    social_network="TestSite"
                )
                # Fixed code returns (None, "") on error
                r, error_type = result
                self.assertIsNone(r)
                self.assertEqual(error_type, "")
            except Exception as e:
                self.fail(f"make_request crashed instead of handling error: {e}")

    def test_make_request_handles_request_exception(self):
        """make_request should gracefully handle requests.exceptions.RequestException."""
        try:
            from sherlock import make_request
        except ImportError:
            self.fail("make_request function does not exist - this is the buggy version")

        import requests

        headers = {'User-Agent': 'test'}

        with patch('requests.get') as mock_get:
            mock_get.side_effect = requests.exceptions.RequestException("Some error")
            
            r, error_type = make_request(
                url="https://example.com/user.with.dots",
                headers=headers,
                error_type="message",
                social_network="TestSite"
            )
            self.assertIsNone(r)
            self.assertEqual(error_type, "")

    def test_make_request_handles_connection_error(self):
        """make_request should gracefully handle requests.exceptions.ConnectionError."""
        try:
            from sherlock import make_request
        except ImportError:
            self.fail("make_request function does not exist - this is the buggy version")

        import requests

        headers = {'User-Agent': 'test'}

        with patch('requests.get') as mock_get:
            mock_get.side_effect = requests.exceptions.ConnectionError("Connection error")
            
            r, error_type = make_request(
                url="https://example.com/user.with.dots",
                headers=headers,
                error_type="status_code",
                social_network="TestSite"
            )
            self.assertIsNone(r)
            self.assertEqual(error_type, "")

    def test_make_request_handles_timeout(self):
        """make_request should gracefully handle requests.exceptions.Timeout."""
        try:
            from sherlock import make_request
        except ImportError:
            self.fail("make_request function does not exist - this is the buggy version")

        import requests

        headers = {'User-Agent': 'test'}

        with patch('requests.get') as mock_get:
            mock_get.side_effect = requests.exceptions.Timeout("Timeout")
            
            r, error_type = make_request(
                url="https://example.com/user.name",
                headers=headers,
                error_type="status_code",
                social_network="TestSite"
            )
            self.assertIsNone(r)
            self.assertEqual(error_type, "")

    def test_make_request_success(self):
        """make_request should return (response, error_type) on success."""
        try:
            from sherlock import make_request
        except ImportError:
            self.fail("make_request function does not exist - this is the buggy version")

        headers = {'User-Agent': 'test'}
        mock_response = MagicMock()
        mock_response.status_code = 200

        with patch('requests.get', return_value=mock_response):
            r, error_type = make_request(
                url="https://example.com/user.name",
                headers=headers,
                error_type="status_code",
                social_network="TestSite"
            )
            self.assertEqual(r, mock_response)
            self.assertEqual(error_type, "status_code")


class TestSherlockFunction(unittest.TestCase):
    """Test that sherlock() function exists (replaces main() in fixed code)."""

    def test_sherlock_function_exists(self):
        """The fixed code introduces sherlock(username) function instead of main()."""
        try:
            from sherlock import sherlock
            self.assertTrue(callable(sherlock))
        except ImportError:
            self.fail("sherlock function does not exist - this is the buggy version")

    def test_sherlock_accepts_username_parameter(self):
        """sherlock() should accept username as a parameter (not prompt via input)."""
        try:
            from sherlock import sherlock
        except ImportError:
            self.fail("sherlock function does not exist - this is the buggy version")

        mock_data = json.dumps(MOCK_DATA)
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "some page content"

        with patch('builtins.open', mock_open(read_data=mock_data)), \
             patch('json.load', return_value=MOCK_DATA), \
             patch('requests.get', return_value=mock_response), \
             patch('os.path.isfile', return_value=False):
            try:
                # Should not prompt for input - username passed as parameter
                sherlock("user.with.dots")
            except SystemExit:
                pass
            except Exception as e:
                # If it tries to call input(), it will fail in test context
                if "input" in str(e).lower() or "EOFError" in type(e).__name__:
                    self.fail("sherlock() is trying to prompt for input instead of accepting parameter")

    def test_username_with_period_does_not_crash(self):
        """Usernames with periods should not cause crashes in the fixed version."""
        try:
            from sherlock import sherlock
        except ImportError:
            self.fail("sherlock function does not exist - this is the buggy version")

        mock_data = {
            "TestSite": {
                "url": "https://testsite.com/{}",
                "errorType": "status_code",
                "noPeriod": None
            }
        }
        
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.text = "not found"

        with patch('builtins.open', mock_open(read_data=json.dumps(mock_data))), \
             patch('json.load', return_value=mock_data), \
             patch('requests.get', return_value=mock_response), \
             patch('os.path.isfile', return_value=False):
            try:
                sherlock("user.name.with.dots")
            except Exception as e:
                self.fail(f"sherlock crashed with username containing dots: {e}")


class TestErrorHandlingIntegration(unittest.TestCase):
    """Integration tests for error handling with usernames containing dots."""

    def test_no_crash_on_http_error_with_dotted_username(self):
        """HTTP errors should not crash the program when username has dots."""
        try:
            from sherlock import make_request
        except ImportError:
            self.fail("make_request function does not exist - this is the buggy version")

        import requests

        headers = {'User-Agent': 'test'}
        username = "user.name"
        url = f"https://example.com/{username}"

        with patch('requests.get') as mock_get:
            mock_get.side_effect = requests.exceptions.HTTPError("HTTP Error")
            
            # This should not raise an exception
            try:
                result = make_request(
                    url=url,
                    headers=headers,
                    error_type="status_code",
                    social_network="TestSite"
                )
                r, et = result
                self.assertIsNone(r)
                self.assertEqual(et, "")
            except Exception as e:
                self.fail(f"make_request crashed on HTTP error: {e}")

    def test_error_type_empty_string_handling(self):
        """When make_request returns ('', error_type=''), sherlock should handle it."""
        try:
            from sherlock import sherlock
        except ImportError:
            self.fail("sherlock function does not exist - this is the buggy version")

        import requests

        mock_data = {
            "TestSite": {
                "url": "https://testsite.com/{}",
                "errorType": "status_code",
                "noPeriod": None
            }
        }

        with patch('builtins.open', mock_open(read_data=json.dumps(mock_data))), \
             patch('json.load', return_value=mock_data), \
             patch('requests.get') as mock_get, \
             patch('os.path.isfile', return_value=False):
            
            mock_get.side_effect = requests.exceptions.ConnectionError("Connection failed")
            
            try:
                sherlock("user.with.period")
            except AttributeError as e:
                # Buggy code would get AttributeError when trying to use None response
                self.fail(f"sherlock crashed with AttributeError - likely NoneType issue: {e}")
            except Exception as e:
                # Other exceptions may be acceptable depending on implementation
                pass


if __name__ == '__main__':
    unittest.main()
