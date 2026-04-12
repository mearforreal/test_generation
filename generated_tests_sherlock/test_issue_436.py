# Suggested file path: tests/test_issue_436_trashbox.py

import json
import os
import pytest


DATA_JSON_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")


def load_data():
    with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def test_trashbox_ru_site_exists():
    """Test that TrashboxRU site entry exists in data.json (issue #436)."""
    data = load_data()
    assert "TrashboxRU" in data, "TrashboxRU site should be present in data.json"


def test_trashbox_ru_url():
    """Test that TrashboxRU has the correct URL format."""
    data = load_data()
    assert "TrashboxRU" in data
    site = data["TrashboxRU"]
    assert site["url"] == "https://trashbox.ru/users/{}", \
        "TrashboxRU url should be 'https://trashbox.ru/users/{}'"


def test_trashbox_ru_url_main():
    """Test that TrashboxRU has the correct main URL."""
    data = load_data()
    assert "TrashboxRU" in data
    site = data["TrashboxRU"]
    assert site["urlMain"] == "https://trashbox.ru/", \
        "TrashboxRU urlMain should be 'https://trashbox.ru/'"


def test_trashbox_ru_error_type():
    """Test that TrashboxRU has the correct error type."""
    data = load_data()
    assert "TrashboxRU" in data
    site = data["TrashboxRU"]
    assert site["errorType"] == "message", \
        "TrashboxRU errorType should be 'message'"


def test_trashbox_ru_error_msg():
    """Test that TrashboxRU has the correct error message."""
    data = load_data()
    assert "TrashboxRU" in data
    site = data["TrashboxRU"]
    assert site["errorMsg"] == "§±§à§Ý§î§Ù§à§Ó§Ñ§ä§Ö§Ý§î §ß§Ö §ß§Ñ§Û§Õ§Ö§ß", \
        "TrashboxRU errorMsg should be '§±§à§Ý§î§Ù§à§Ó§Ñ§ä§Ö§Ý§î §ß§Ö §ß§Ñ§Û§Õ§Ö§ß'"


def test_trashbox_ru_username_claimed():
    """Test that TrashboxRU has a valid username_claimed."""
    data = load_data()
    assert "TrashboxRU" in data
    site = data["TrashboxRU"]
    assert "username_claimed" in site
    assert site["username_claimed"] == "blue"


def test_trashbox_ru_username_unclaimed():
    """Test that TrashboxRU has a valid username_unclaimed."""
    data = load_data()
    assert "TrashboxRU" in data
    site = data["TrashboxRU"]
    assert "username_unclaimed" in site
    assert site["username_unclaimed"] == "noonewouldeverusethis"


def test_trashbox_ru_rank():
    """Test that TrashboxRU has the correct rank."""
    data = load_data()
    assert "TrashboxRU" in data
    site = data["TrashboxRU"]
    assert site["rank"] == 17945, \
        "TrashboxRU rank should be 17945"


def test_hack_the_box_site_exists():
    """Test that HackTheBox site entry exists in data.json (part of PR #444)."""
    data = load_data()
    assert "HackTheBox" in data, "HackTheBox site should be present in data.json"


def test_baby_ru_site_exists():
    """Test that babyRU site entry exists in data.json (part of PR #444)."""
    data = load_data()
    assert "babyRU" in data, "babyRU site should be present in data.json"


def test_babyblog_ru_site_exists():
    """Test that babyblogRU site entry exists in data.json (part of PR #444)."""
    data = load_data()
    assert "babyblogRU" in data, "babyblogRU site should be present in data.json"


def test_data_json_is_valid_json():
    """Test that data.json is valid JSON and can be parsed."""
    data = load_data()
    assert isinstance(data, dict), "data.json should parse to a dictionary"
    assert len(data) > 0, "data.json should contain at least one entry"


def test_all_entries_have_required_fields():
    """Test that all entries in data.json have required fields including newly added ones."""
    data = load_data()
    required_fields = ["errorType", "url", "urlMain", "username_claimed", "username_unclaimed"]
    
    sites_to_check = ["TrashboxRU", "HackTheBox", "babyRU", "babyblogRU", "leasehackr", "akniga", "GunsAndAmmo"]
    
    for site_name in sites_to_check:
        assert site_name in data, f"{site_name} should be present in data.json"
        site = data[site_name]
        for field in required_fields:
            assert field in site, f"{site_name} should have required field '{field}'"
