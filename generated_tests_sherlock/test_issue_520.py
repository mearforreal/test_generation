# Suggested file path: tests/test_data_json_issue_520.py

import json
import os
import pytest


def load_data_json():
    """Load the data.json file from the project root."""
    # Try to find data.json relative to this test file
    test_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(test_dir)
    data_json_path = os.path.join(project_root, "data.json")
    
    if not os.path.exists(data_json_path):
        # Try current working directory
        data_json_path = os.path.join(os.getcwd(), "data.json")
    
    with open(data_json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def test_raidforums_entry_exists():
    """Test that Raidforums entry exists in data.json (issue #520)."""
    data = load_data_json()
    assert "Raidforums" in data, (
        "Raidforums entry is missing from data.json. "
        "This was requested in issue #520."
    )


def test_raidforums_url():
    """Test that Raidforums has the correct URL format."""
    data = load_data_json()
    assert "Raidforums" in data, "Raidforums entry is missing from data.json."
    raidforums = data["Raidforums"]
    assert raidforums.get("url") == "https://raidforums.com/User-{}", (
        f"Raidforums URL is incorrect. Expected 'https://raidforums.com/User-{{}}', "
        f"got '{raidforums.get('url')}'"
    )


def test_raidforums_url_main():
    """Test that Raidforums has the correct main URL."""
    data = load_data_json()
    assert "Raidforums" in data, "Raidforums entry is missing from data.json."
    raidforums = data["Raidforums"]
    assert raidforums.get("urlMain") == "https://raidforums.com/", (
        f"Raidforums urlMain is incorrect. Expected 'https://raidforums.com/', "
        f"got '{raidforums.get('urlMain')}'"
    )


def test_raidforums_error_type():
    """Test that Raidforums has the correct error type."""
    data = load_data_json()
    assert "Raidforums" in data, "Raidforums entry is missing from data.json."
    raidforums = data["Raidforums"]
    assert raidforums.get("errorType") == "message", (
        f"Raidforums errorType is incorrect. Expected 'message', "
        f"got '{raidforums.get('errorType')}'"
    )


def test_raidforums_error_message():
    """Test that Raidforums has the correct error message."""
    data = load_data_json()
    assert "Raidforums" in data, "Raidforums entry is missing from data.json."
    raidforums = data["Raidforums"]
    expected_error_msg = "The member you specified is either invalid or doesn't exist."
    assert raidforums.get("errorMsg") == expected_error_msg, (
        f"Raidforums errorMsg is incorrect. Expected '{expected_error_msg}', "
        f"got '{raidforums.get('errorMsg')}'"
    )


def test_raidforums_username_claimed():
    """Test that Raidforums has a claimed username set."""
    data = load_data_json()
    assert "Raidforums" in data, "Raidforums entry is missing from data.json."
    raidforums = data["Raidforums"]
    assert raidforums.get("username_claimed") == "red", (
        f"Raidforums username_claimed is incorrect. Expected 'red', "
        f"got '{raidforums.get('username_claimed')}'"
    )


def test_raidforums_username_unclaimed():
    """Test that Raidforums has an unclaimed username set."""
    data = load_data_json()
    assert "Raidforums" in data, "Raidforums entry is missing from data.json."
    raidforums = data["Raidforums"]
    assert raidforums.get("username_unclaimed") == "noonewouldeverusethis7", (
        f"Raidforums username_unclaimed is incorrect. Expected 'noonewouldeverusethis7', "
        f"got '{raidforums.get('username_unclaimed')}'"
    )


def test_raidforums_rank():
    """Test that Raidforums has the correct rank."""
    data = load_data_json()
    assert "Raidforums" in data, "Raidforums entry is missing from data.json."
    raidforums = data["Raidforums"]
    assert raidforums.get("rank") == 28869, (
        f"Raidforums rank is incorrect. Expected 28869, "
        f"got '{raidforums.get('rank')}'"
    )


def test_new_sites_added_in_pr_567():
    """Test that all 6 new websites added in PR #567 are present in data.json."""
    data = load_data_json()
    
    new_sites = [
        "Career.habr",
        "Euw",
        "Freelance.habr",
        "Kali community",
        "Raidforums",
        "Realmeye",
        "Steamid",
        "Lolchess",
    ]
    
    missing_sites = [site for site in new_sites if site not in data]
    
    assert not missing_sites, (
        f"The following sites are missing from data.json: {missing_sites}. "
        f"These were added in PR #567."
    )


def test_career_habr_entry_exists():
    """Test that Career.habr entry exists in data.json."""
    data = load_data_json()
    assert "Career.habr" in data, "Career.habr entry is missing from data.json."
    career_habr = data["Career.habr"]
    assert career_habr.get("url") == "https://career.habr.com/{}"
    assert career_habr.get("urlMain") == "https://career.habr.com/"
    assert career_habr.get("errorType") == "message"


def test_realmeye_entry_exists():
    """Test that Realmeye entry exists in data.json."""
    data = load_data_json()
    assert "Realmeye" in data, "Realmeye entry is missing from data.json."
    realmeye = data["Realmeye"]
    assert realmeye.get("url") == "https://www.realmeye.com/player/{}"
    assert realmeye.get("urlMain") == "https://www.realmeye.com/"
    assert realmeye.get("errorType") == "message"


def test_steamid_entry_exists():
    """Test that Steamid entry exists in data.json."""
    data = load_data_json()
    assert "Steamid" in data, "Steamid entry is missing from data.json."
    steamid = data["Steamid"]
    assert steamid.get("url") == "https://steamid.uk/profile/{}"
    assert steamid.get("urlMain") == "https://steamid.uk/"
    assert steamid.get("errorType") == "message"


def test_data_json_is_valid():
    """Test that data.json is valid JSON and can be loaded without errors."""
    try:
        data = load_data_json()
        assert isinstance(data, dict), "data.json should contain a JSON object/dict"
        assert len(data) > 0, "data.json should not be empty"
    except json.JSONDecodeError as e:
        pytest.fail(f"data.json is not valid JSON: {e}")


def test_raidforums_has_all_required_fields():
    """Test that Raidforums entry has all required fields."""
    data = load_data_json()
    assert "Raidforums" in data, "Raidforums entry is missing from data.json."
    raidforums = data["Raidforums"]
    
    required_fields = ["errorType", "url", "urlMain", "username_claimed", "username_unclaimed"]
    missing_fields = [field for field in required_fields if field not in raidforums]
    
    assert not missing_fields, (
        f"Raidforums entry is missing required fields: {missing_fields}"
    )
