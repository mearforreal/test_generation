# Suggested file path: tests/test_slides_site_exists.py

import json
import os
import pytest


def load_data_json():
    """Load the data.json file from the sherlock resources directory."""
    # Try multiple possible paths relative to the test file or project root
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'data.json'),
        'sherlock/resources/data.json',
        'data.json',
    ]
    
    for path in possible_paths:
        normalized = os.path.normpath(path)
        if os.path.exists(normalized):
            with open(normalized, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    raise FileNotFoundError(
        f"Could not find data.json. Tried paths: {possible_paths}"
    )


class TestSlidesSiteEntry:
    """Regression tests for GitHub Issue #1512 - Add new site slides.com"""

    def test_slides_site_exists_in_data_json(self):
        """
        Regression test: Verify that 'Slides' site entry exists in data.json.
        
        Bug: slides.com was missing from the site list (Issue #1512).
        Fix: Added 'Slides' entry to data.json (PR #1513).
        
        This test FAILS on buggy code (missing Slides entry) and 
        PASSES on fixed code (Slides entry present).
        """
        data = load_data_json()
        assert "Slides" in data, (
            "Site 'Slides' (slides.com) is missing from data.json. "
            "This was reported in Issue #1512 and fixed in PR #1513."
        )

    def test_slides_site_has_correct_url(self):
        """
        Verify that the 'Slides' entry has the correct URL template.
        """
        data = load_data_json()
        assert "Slides" in data, "Slides entry missing from data.json"
        
        slides = data["Slides"]
        assert "url" in slides, "Slides entry missing 'url' field"
        assert slides["url"] == "https://slides.com/{}", (
            f"Expected URL 'https://slides.com/{{}}', got '{slides['url']}'"
        )

    def test_slides_site_has_correct_main_url(self):
        """
        Verify that the 'Slides' entry has the correct main URL.
        """
        data = load_data_json()
        assert "Slides" in data, "Slides entry missing from data.json"
        
        slides = data["Slides"]
        assert "urlMain" in slides, "Slides entry missing 'urlMain' field"
        assert slides["urlMain"] == "https://slides.com/", (
            f"Expected urlMain 'https://slides.com/', got '{slides['urlMain']}'"
        )

    def test_slides_site_has_correct_error_type(self):
        """
        Verify that the 'Slides' entry uses 'status_code' error type.
        """
        data = load_data_json()
        assert "Slides" in data, "Slides entry missing from data.json"
        
        slides = data["Slides"]
        assert "errorType" in slides, "Slides entry missing 'errorType' field"
        assert slides["errorType"] == "status_code", (
            f"Expected errorType 'status_code', got '{slides['errorType']}'"
        )

    def test_slides_site_has_username_claimed(self):
        """
        Verify that the 'Slides' entry has a claimed username for testing.
        """
        data = load_data_json()
        assert "Slides" in data, "Slides entry missing from data.json"
        
        slides = data["Slides"]
        assert "username_claimed" in slides, "Slides entry missing 'username_claimed' field"
        assert slides["username_claimed"] == "blue", (
            f"Expected username_claimed 'blue', got '{slides['username_claimed']}'"
        )

    def test_slides_site_has_username_unclaimed(self):
        """
        Verify that the 'Slides' entry has an unclaimed username for testing.
        """
        data = load_data_json()
        assert "Slides" in data, "Slides entry missing from data.json"
        
        slides = data["Slides"]
        assert "username_unclaimed" in slides, "Slides entry missing 'username_unclaimed' field"
        assert slides["username_unclaimed"] == "noonewouldeverusethis7", (
            f"Expected username_unclaimed 'noonewouldeverusethis7', got '{slides['username_unclaimed']}'"
        )

    def test_slides_site_complete_entry_structure(self):
        """
        Verify the complete structure of the 'Slides' entry matches what was added in PR #1513.
        """
        data = load_data_json()
        assert "Slides" in data, "Slides entry missing from data.json"
        
        slides = data["Slides"]
        expected = {
            "errorType": "status_code",
            "url": "https://slides.com/{}",
            "urlMain": "https://slides.com/",
            "username_claimed": "blue",
            "username_unclaimed": "noonewouldeverusethis7"
        }
        
        for key, value in expected.items():
            assert key in slides, f"Slides entry missing required field: '{key}'"
            assert slides[key] == value, (
                f"Slides entry field '{key}': expected '{value}', got '{slides[key]}'"
            )
