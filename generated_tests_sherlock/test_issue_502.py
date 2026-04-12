# Suggested file path: tests/test_data_json_new_sites.py

import json
import os
import pytest

# Load the data.json file relative to this test file
DATA_JSON_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.json")


@pytest.fixture(scope="module")
def data():
    with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


EXPECTED_NEW_SITES = [
    "Career.habr",
    "Euw",
    "Freelance.habr",
    "Kali community",
    "Lolchess",
    "Raidforums",
    "Realmeye",
    "Steamid",
]


@pytest.mark.parametrize("site_name", EXPECTED_NEW_SITES)
def test_new_site_present_in_data_json(data, site_name):
    """Test that newly added sites from PR #567 (fixing issue #502) are present in data.json."""
    assert site_name in data, (
        f"Site '{site_name}' is missing from data.json. "
        f"This site should have been added as part of issue #502 fix."
    )


def test_career_habr_configuration(data):
    """Test that Career.habr has correct configuration."""
    assert "Career.habr" in data, "Career.habr is missing from data.json"
    site = data["Career.habr"]
    assert site["errorType"] == "message", "Career.habr should have errorType 'message'"
    assert site["url"] == "https://career.habr.com/{}", "Career.habr has incorrect URL"
    assert site["urlMain"] == "https://career.habr.com/", "Career.habr has incorrect urlMain"
    assert "errorMsg" in site, "Career.habr should have an errorMsg"
    assert site["username_claimed"] == "blue", "Career.habr should have username_claimed 'blue'"
    assert site["username_unclaimed"] == "noonewouldeverusethis7", "Career.habr has incorrect username_unclaimed"


def test_euw_configuration(data):
    """Test that Euw has correct configuration."""
    assert "Euw" in data, "Euw is missing from data.json"
    site = data["Euw"]
    assert site["errorType"] == "message", "Euw should have errorType 'message'"
    assert site["url"] == "https://euw.op.gg/summoner/userName={}", "Euw has incorrect URL"
    assert site["urlMain"] == "https://euw.op.gg/", "Euw has incorrect urlMain"
    assert "errorMsg" in site, "Euw should have an errorMsg"
    assert site["username_claimed"] == "blue", "Euw should have username_claimed 'blue'"
    assert site["username_unclaimed"] == "noonewouldeverusethis7", "Euw has incorrect username_unclaimed"


def test_freelance_habr_configuration(data):
    """Test that Freelance.habr has correct configuration."""
    assert "Freelance.habr" in data, "Freelance.habr is missing from data.json"
    site = data["Freelance.habr"]
    assert site["errorType"] == "message", "Freelance.habr should have errorType 'message'"
    assert site["url"] == "https://freelance.habr.com/freelancers/{}", "Freelance.habr has incorrect URL"
    assert site["urlMain"] == "https://freelance.habr.com/", "Freelance.habr has incorrect urlMain"
    assert "errorMsg" in site, "Freelance.habr should have an errorMsg"
    assert site["username_claimed"] == "adam", "Freelance.habr should have username_claimed 'adam'"
    assert site["username_unclaimed"] == "noonewouldeverusethis7", "Freelance.habr has incorrect username_unclaimed"


def test_kali_community_configuration(data):
    """Test that Kali community has correct configuration."""
    assert "Kali community" in data, "Kali community is missing from data.json"
    site = data["Kali community"]
    assert site["errorType"] == "message", "Kali community should have errorType 'message'"
    assert site["url"] == "https://forums.kali.org/member.php?username={}", "Kali community has incorrect URL"
    assert site["urlMain"] == "https://forums.kali.org/", "Kali community has incorrect urlMain"
    assert "errorMsg" in site, "Kali community should have an errorMsg"
    assert site["username_claimed"] == "blue", "Kali community should have username_claimed 'blue'"
    assert site["username_unclaimed"] == "noonewouldeverusethis7", "Kali community has incorrect username_unclaimed"


def test_lolchess_configuration(data):
    """Test that Lolchess has correct configuration."""
    assert "Lolchess" in data, "Lolchess is missing from data.json"
    site = data["Lolchess"]
    assert site["errorType"] == "message", "Lolchess should have errorType 'message'"
    assert site["url"] == "https://lolchess.gg/profile/na/{}", "Lolchess has incorrect URL"
    assert site["urlMain"] == "https://lolchess.gg/", "Lolchess has incorrect urlMain"
    assert "errorMsg" in site, "Lolchess should have an errorMsg"
    assert site["username_claimed"] == "blue", "Lolchess should have username_claimed 'blue'"
    assert site["username_unclaimed"] == "noonewouldeverusethis7", "Lolchess has incorrect username_unclaimed"


def test_raidforums_configuration(data):
    """Test that Raidforums has correct configuration."""
    assert "Raidforums" in data, "Raidforums is missing from data.json"
    site = data["Raidforums"]
    assert site["errorType"] == "message", "Raidforums should have errorType 'message'"
    assert site["url"] == "https://raidforums.com/User-{}", "Raidforums has incorrect URL"
    assert site["urlMain"] == "https://raidforums.com/", "Raidforums has incorrect urlMain"
    assert "errorMsg" in site, "Raidforums should have an errorMsg"
    assert site["username_claimed"] == "red", "Raidforums should have username_claimed 'red'"
    assert site["username_unclaimed"] == "noonewouldeverusethis7", "Raidforums has incorrect username_unclaimed"


def test_realmeye_configuration(data):
    """Test that Realmeye has correct configuration."""
    assert "Realmeye" in data, "Realmeye is missing from data.json"
    site = data["Realmeye"]
    assert site["errorType"] == "message", "Realmeye should have errorType 'message'"
    assert site["url"] == "https://www.realmeye.com/player/{}", "Realmeye has incorrect URL"
    assert site["urlMain"] == "https://www.realmeye.com/", "Realmeye has incorrect urlMain"
    assert "errorMsg" in site, "Realmeye should have an errorMsg"
    assert "Sorry, but we either:" in site["errorMsg"], "Realmeye has incorrect errorMsg"
    assert site["username_claimed"] == "blue", "Realmeye should have username_claimed 'blue'"
    assert site["username_unclaimed"] == "noonewouldeverusethis7", "Realmeye has incorrect username_unclaimed"


def test_steamid_configuration(data):
    """Test that Steamid has correct configuration."""
    assert "Steamid" in data, "Steamid is missing from data.json"
    site = data["Steamid"]
    assert site["errorType"] == "message", "Steamid should have errorType 'message'"
    assert site["url"] == "https://steamid.uk/profile/{}", "Steamid has incorrect URL"
    assert site["urlMain"] == "https://steamid.uk/", "Steamid has incorrect urlMain"
    assert "errorMsg" in site, "Steamid should have an errorMsg"
    assert site["username_claimed"] == "blue", "Steamid should have username_claimed 'blue'"
    assert site["username_unclaimed"] == "noonewouldeverusethis7", "Steamid has incorrect username_unclaimed"


def test_all_new_sites_have_required_fields(data):
    """Test that all newly added sites have the required fields."""
    required_fields = ["errorType", "url", "urlMain", "username_claimed", "username_unclaimed"]
    for site_name in EXPECTED_NEW_SITES:
        assert site_name in data, f"Site '{site_name}' is missing from data.json"
        site = data[site_name]
        for field in required_fields:
            assert field in site, f"Site '{site_name}' is missing required field '{field}'"


def test_message_type_sites_have_error_msg(data):
    """Test that sites with errorType 'message' have an errorMsg field."""
    message_type_sites = [
        "Career.habr",
        "Euw",
        "Freelance.habr",
        "Kali community",
        "Lolchess",
        "Raidforums",
        "Realmeye",
        "Steamid",
    ]
    for site_name in message_type_sites:
        assert site_name in data, f"Site '{site_name}' is missing from data.json"
        site = data[site_name]
        if site.get("errorType") == "message":
            assert "errorMsg" in site, (
                f"Site '{site_name}' has errorType 'message' but is missing 'errorMsg'"
            )
