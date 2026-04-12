# Suggested file path: tests/test_data_json_issue_440.py

import json
import os
import pytest


def load_data_json():
    """Load the data.json file from the project root."""
    # Try to find data.json relative to this test file or the project root
    test_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(test_dir)
    
    candidates = [
        os.path.join(project_root, "data.json"),
        os.path.join(test_dir, "..", "data.json"),
        os.path.join(os.getcwd(), "data.json"),
    ]
    
    for path in candidates:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    
    raise FileNotFoundError("Could not find data.json")


def test_guns_and_ammo_site_exists():
    """Test that GunsAndAmmo site is present in data.json (issue #440)."""
    data = load_data_json()
    assert "GunsAndAmmo" in data, "GunsAndAmmo should be present in data.json"


def test_guns_and_ammo_url():
    """Test that GunsAndAmmo has the correct URL."""
    data = load_data_json()
    assert "GunsAndAmmo" in data, "GunsAndAmmo should be present in data.json"
    site = data["GunsAndAmmo"]
    assert site["url"] == "https://forums.gunsandammo.com/profile/{}", \
        "GunsAndAmmo URL should be https://forums.gunsandammo.com/profile/{}"


def test_guns_and_ammo_url_main():
    """Test that GunsAndAmmo has the correct main URL."""
    data = load_data_json()
    assert "GunsAndAmmo" in data, "GunsAndAmmo should be present in data.json"
    site = data["GunsAndAmmo"]
    assert site["urlMain"] == "https://gunsandammo.com/", \
        "GunsAndAmmo urlMain should be https://gunsandammo.com/"


def test_guns_and_ammo_error_type():
    """Test that GunsAndAmmo has the correct error type."""
    data = load_data_json()
    assert "GunsAndAmmo" in data, "GunsAndAmmo should be present in data.json"
    site = data["GunsAndAmmo"]
    assert site["errorType"] == "status_code", \
        "GunsAndAmmo errorType should be 'status_code'"


def test_guns_and_ammo_username_claimed():
    """Test that GunsAndAmmo has the correct claimed username."""
    data = load_data_json()
    assert "GunsAndAmmo" in data, "GunsAndAmmo should be present in data.json"
    site = data["GunsAndAmmo"]
    assert site["username_claimed"] == "adam", \
        "GunsAndAmmo username_claimed should be 'adam'"


def test_guns_and_ammo_username_unclaimed():
    """Test that GunsAndAmmo has the correct unclaimed username."""
    data = load_data_json()
    assert "GunsAndAmmo" in data, "GunsAndAmmo should be present in data.json"
    site = data["GunsAndAmmo"]
    assert site["username_unclaimed"] == "noonewouldeverusethis7", \
        "GunsAndAmmo username_unclaimed should be 'noonewouldeverusethis7'"


def test_guns_and_ammo_rank():
    """Test that GunsAndAmmo has the correct rank."""
    data = load_data_json()
    assert "GunsAndAmmo" in data, "GunsAndAmmo should be present in data.json"
    site = data["GunsAndAmmo"]
    assert site["rank"] == 212975, \
        "GunsAndAmmo rank should be 212975"


def test_new_sites_added_in_pr_444():
    """Test that all 7 new sites added in PR #444 are present in data.json."""
    data = load_data_json()
    new_sites = [
        "babyRU",
        "babyblogRU",
        "TrashboxRU",
        "HackTheBox",
        "leasehackr",
        "akniga",
        "GunsAndAmmo",
    ]
    for site_name in new_sites:
        assert site_name in data, \
            f"Site '{site_name}' should be present in data.json (added in PR #444)"


def test_data_json_is_valid_json():
    """Test that data.json is valid JSON and can be parsed."""
    test_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(test_dir)
    
    candidates = [
        os.path.join(project_root, "data.json"),
        os.path.join(test_dir, "..", "data.json"),
        os.path.join(os.getcwd(), "data.json"),
    ]
    
    data_json_path = None
    for path in candidates:
        if os.path.exists(path):
            data_json_path = path
            break
    
    assert data_json_path is not None, "Could not find data.json"
    
    with open(data_json_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # This will raise json.JSONDecodeError if invalid
    parsed = json.loads(content)
    assert isinstance(parsed, dict), "data.json should parse to a dictionary"


def test_guns_and_ammo_has_required_fields():
    """Test that GunsAndAmmo entry has all required fields."""
    data = load_data_json()
    assert "GunsAndAmmo" in data, "GunsAndAmmo should be present in data.json"
    site = data["GunsAndAmmo"]
    
    required_fields = ["errorType", "rank", "url", "urlMain", 
                       "username_claimed", "username_unclaimed"]
    for field in required_fields:
        assert field in site, \
            f"GunsAndAmmo entry should have field '{field}'"
