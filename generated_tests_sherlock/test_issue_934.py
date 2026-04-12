# Suggested file path: tests/test_ruqqus_site_addition.py

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file relative to this test file."""
    # Try common locations
    test_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(test_dir)
    
    candidates = [
        os.path.join(project_root, "sherlock", "resources", "data.json"),
        os.path.join(project_root, "data.json"),
        os.path.join(test_dir, "..", "sherlock", "resources", "data.json"),
    ]
    
    for path in candidates:
        if os.path.exists(path):
            return path
    
    raise FileNotFoundError("Could not find data.json in expected locations")


def get_sites_md_path():
    """Find the sites.md file relative to this test file."""
    test_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(test_dir)
    
    candidates = [
        os.path.join(project_root, "sites.md"),
        os.path.join(test_dir, "..", "sites.md"),
    ]
    
    for path in candidates:
        if os.path.exists(path):
            return path
    
    raise FileNotFoundError("Could not find sites.md in expected locations")


def load_data_json():
    """Load and parse data.json."""
    path = get_data_json_path()
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_sites_md():
    """Load sites.md content."""
    path = get_sites_md_path()
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


class TestRuqqusSiteAddition:
    """Tests to verify ruqqus.com has been added to supported sites."""

    def test_ruqqus_exists_in_data_json(self):
        """
        Test that 'ruqqus' key exists in data.json.
        Fails on buggy code (missing entry), passes on fixed code.
        """
        data = load_data_json()
        assert "ruqqus" in data, (
            "Expected 'ruqqus' to be present in data.json but it was not found. "
            "This site should have been added as part of issue #934."
        )

    def test_ruqqus_has_correct_url(self):
        """
        Test that ruqqus entry has the correct URL format.
        Fails on buggy code (missing entry), passes on fixed code.
        """
        data = load_data_json()
        assert "ruqqus" in data, "ruqqus entry missing from data.json"
        
        ruqqus = data["ruqqus"]
        assert "url" in ruqqus, "ruqqus entry missing 'url' field"
        assert ruqqus["url"] == "https://ruqqus.com/@{}", (
            f"Expected URL 'https://ruqqus.com/@{{}}' but got '{ruqqus['url']}'"
        )

    def test_ruqqus_has_correct_url_main(self):
        """
        Test that ruqqus entry has the correct main URL.
        Fails on buggy code (missing entry), passes on fixed code.
        """
        data = load_data_json()
        assert "ruqqus" in data, "ruqqus entry missing from data.json"
        
        ruqqus = data["ruqqus"]
        assert "urlMain" in ruqqus, "ruqqus entry missing 'urlMain' field"
        assert ruqqus["urlMain"] == "https://ruqqus.com/", (
            f"Expected urlMain 'https://ruqqus.com/' but got '{ruqqus['urlMain']}'"
        )

    def test_ruqqus_has_correct_error_type(self):
        """
        Test that ruqqus entry uses status_code error type.
        Fails on buggy code (missing entry), passes on fixed code.
        """
        data = load_data_json()
        assert "ruqqus" in data, "ruqqus entry missing from data.json"
        
        ruqqus = data["ruqqus"]
        assert "errorType" in ruqqus, "ruqqus entry missing 'errorType' field"
        assert ruqqus["errorType"] == "status_code", (
            f"Expected errorType 'status_code' but got '{ruqqus['errorType']}'"
        )

    def test_ruqqus_has_username_claimed(self):
        """
        Test that ruqqus entry has username_claimed field.
        Fails on buggy code (missing entry), passes on fixed code.
        """
        data = load_data_json()
        assert "ruqqus" in data, "ruqqus entry missing from data.json"
        
        ruqqus = data["ruqqus"]
        assert "username_claimed" in ruqqus, "ruqqus entry missing 'username_claimed' field"
        assert ruqqus["username_claimed"] == "blue", (
            f"Expected username_claimed 'blue' but got '{ruqqus['username_claimed']}'"
        )

    def test_ruqqus_has_username_unclaimed(self):
        """
        Test that ruqqus entry has username_unclaimed field.
        Fails on buggy code (missing entry), passes on fixed code.
        """
        data = load_data_json()
        assert "ruqqus" in data, "ruqqus entry missing from data.json"
        
        ruqqus = data["ruqqus"]
        assert "username_unclaimed" in ruqqus, "ruqqus entry missing 'username_unclaimed' field"
        assert ruqqus["username_unclaimed"] == "noonewouldeverusethis7", (
            f"Expected username_unclaimed 'noonewouldeverusethis7' but got '{ruqqus['username_unclaimed']}'"
        )

    def test_data_json_is_valid_json(self):
        """
        Test that data.json is valid JSON (i.e., properly closed).
        The buggy version was missing the closing brace.
        Fails on buggy code, passes on fixed code.
        """
        path = get_data_json_path()
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert isinstance(data, dict), "data.json should parse to a dictionary"
        except json.JSONDecodeError as e:
            pytest.fail(f"data.json is not valid JSON: {e}")

    def test_site_count_includes_ruqqus(self):
        """
        Test that data.json contains at least 306 sites (including ruqqus).
        Fails on buggy code (305 sites), passes on fixed code (306 sites).
        """
        data = load_data_json()
        site_count = len(data)
        assert site_count >= 306, (
            f"Expected at least 306 sites in data.json but found {site_count}. "
            "ruqqus may not have been added."
        )

    def test_sites_md_mentions_ruqqus(self):
        """
        Test that sites.md mentions ruqqus.
        Fails on buggy code (missing entry), passes on fixed code.
        """
        try:
            content = load_sites_md()
            assert "ruqqus" in content.lower(), (
                "Expected 'ruqqus' to appear in sites.md but it was not found."
            )
        except FileNotFoundError:
            pytest.skip("sites.md not found, skipping this test")

    def test_sites_md_shows_306_total(self):
        """
        Test that sites.md header shows 306 sites total.
        Fails on buggy code (305), passes on fixed code (306).
        """
        try:
            content = load_sites_md()
            assert "306 Sites" in content, (
                f"Expected '306 Sites' in sites.md header but found '305 Sites'. "
                "The site count should be updated to reflect ruqqus addition."
            )
        except FileNotFoundError:
            pytest.skip("sites.md not found, skipping this test")

    def test_ruqqus_entry_complete_structure(self):
        """
        Test that the ruqqus entry has all required fields with correct values.
        This is a comprehensive test that fails on buggy code and passes on fixed code.
        """
        data = load_data_json()
        
        assert "ruqqus" in data, (
            "The 'ruqqus' site entry is completely missing from data.json. "
            "It should have been added to resolve GitHub issue #934."
        )
        
        ruqqus = data["ruqqus"]
        
        expected = {
            "errorType": "status_code",
            "url": "https://ruqqus.com/@{}",
            "urlMain": "https://ruqqus.com/",
            "username_claimed": "blue",
            "username_unclaimed": "noonewouldeverusethis7",
        }
        
        for key, expected_value in expected.items():
            assert key in ruqqus, f"ruqqus entry missing required field '{key}'"
            assert ruqqus[key] == expected_value, (
                f"ruqqus['{key}']: expected '{expected_value}', got '{ruqqus[key]}'"
            )
