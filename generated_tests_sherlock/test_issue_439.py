# Suggested file path: tests/test_akniga_and_new_sites.py

import json
import os
import pytest


def load_data_json():
    """Load the data.json file from the project root."""
    # Try to find data.json relative to this test file or the project root
    test_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(test_dir)
    
    # Try common locations
    candidates = [
        os.path.join(project_root, "data.json"),
        os.path.join(test_dir, "..", "data.json"),
        "data.json",
    ]
    
    for path in candidates:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    
    raise FileNotFoundError("Could not find data.json")


def test_akniga_site_present():
    """Test that 'akniga' site entry exists in data.json (added in PR #444 fixing issue #439)."""
    data = load_data_json()
    assert "akniga" in data, "Site 'akniga' should be present in data.json"


def test_akniga_url():
    """Test that 'akniga' has the correct profile URL."""
    data = load_data_json()
    assert "akniga" in data, "Site 'akniga' should be present in data.json"
    akniga = data["akniga"]
    assert akniga["url"] == "https://akniga.org/profile/{}", \
        "akniga URL should be 'https://akniga.org/profile/{}'"


def test_akniga_url_main():
    """Test that 'akniga' has the correct urlMain."""
    data = load_data_json()
    assert "akniga" in data, "Site 'akniga' should be present in data.json"
    akniga = data["akniga"]
    assert akniga["urlMain"] == "https://akniga.org/profile/blue/", \
        "akniga urlMain should be 'https://akniga.org/profile/blue/'"


def test_akniga_error_type():
    """Test that 'akniga' uses status_code error type."""
    data = load_data_json()
    assert "akniga" in data, "Site 'akniga' should be present in data.json"
    akniga = data["akniga"]
    assert akniga["errorType"] == "status_code", \
        "akniga errorType should be 'status_code'"


def test_akniga_username_claimed():
    """Test that 'akniga' has the correct claimed username."""
    data = load_data_json()
    assert "akniga" in data, "Site 'akniga' should be present in data.json"
    akniga = data["akniga"]
    assert akniga["username_claimed"] == "blue", \
        "akniga username_claimed should be 'blue'"


def test_akniga_username_unclaimed():
    """Test that 'akniga' has the correct unclaimed username."""
    data = load_data_json()
    assert "akniga" in data, "Site 'akniga' should be present in data.json"
    akniga = data["akniga"]
    assert akniga["username_unclaimed"] == "noonewouldeverusethis", \
        "akniga username_unclaimed should be 'noonewouldeverusethis'"


def test_akniga_rank():
    """Test that 'akniga' has the correct rank."""
    data = load_data_json()
    assert "akniga" in data, "Site 'akniga' should be present in data.json"
    akniga = data["akniga"]
    assert akniga["rank"] == 25616, \
        "akniga rank should be 25616"


def test_baby_ru_site_present():
    """Test that 'babyRU' site entry exists in data.json (added in PR #444)."""
    data = load_data_json()
    assert "babyRU" in data, "Site 'babyRU' should be present in data.json"


def test_babyblog_ru_site_present():
    """Test that 'babyblogRU' site entry exists in data.json (added in PR #444)."""
    data = load_data_json()
    assert "babyblogRU" in data, "Site 'babyblogRU' should be present in data.json"


def test_trashbox_ru_site_present():
    """Test that 'TrashboxRU' site entry exists in data.json (added in PR #444)."""
    data = load_data_json()
    assert "TrashboxRU" in data, "Site 'TrashboxRU' should be present in data.json"


def test_hackthebox_site_present():
    """Test that 'HackTheBox' site entry exists in data.json (added in PR #444)."""
    data = load_data_json()
    assert "HackTheBox" in data, "Site 'HackTheBox' should be present in data.json"


def test_leasehackr_site_present():
    """Test that 'leasehackr' site entry exists in data.json (added in PR #444)."""
    data = load_data_json()
    assert "leasehackr" in data, "Site 'leasehackr' should be present in data.json"


def test_guns_and_ammo_site_present():
    """Test that 'GunsAndAmmo' site entry exists in data.json (added in PR #444)."""
    data = load_data_json()
    assert "GunsAndAmmo" in data, "Site 'GunsAndAmmo' should be present in data.json"


def test_data_json_is_valid_json():
    """Test that data.json is valid JSON (can be parsed without errors)."""
    data = load_data_json()
    assert isinstance(data, dict), "data.json should parse to a dictionary"


def test_total_new_sites_added():
    """Test that all 7 new sites from PR #444 are present in data.json."""
    data = load_data_json()
    new_sites = ["babyRU", "babyblogRU", "TrashboxRU", "HackTheBox", "leasehackr", "akniga", "GunsAndAmmo"]
    missing_sites = [site for site in new_sites if site not in data]
    assert len(missing_sites) == 0, \
        f"The following new sites are missing from data.json: {missing_sites}"


def test_akniga_has_required_fields():
    """Test that 'akniga' has all required fields."""
    data = load_data_json()
    assert "akniga" in data, "Site 'akniga' should be present in data.json"
    akniga = data["akniga"]
    required_fields = ["errorType", "rank", "url", "urlMain", "username_claimed", "username_unclaimed"]
    for field in required_fields:
        assert field in akniga, f"akniga should have field '{field}'"
