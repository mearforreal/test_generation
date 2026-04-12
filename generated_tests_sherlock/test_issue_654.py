# Suggested file path: tests/test_data_json_pr650.py

import json
import os
import pytest

# Path to the data.json file relative to the project root
DATA_JSON_PATH = os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json')


def load_data_json():
    """Load and parse the data.json file."""
    with open(DATA_JSON_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def test_data_json_is_valid_json():
    """Test that data.json is valid JSON (no parse errors)."""
    try:
        data = load_data_json()
        assert isinstance(data, dict), "data.json should parse to a dictionary"
    except json.JSONDecodeError as e:
        pytest.fail(f"data.json is not valid JSON: {e}")


def test_mercadolivre_site_present():
    """Test that mercadolivre site was added in PR #650."""
    data = load_data_json()
    assert "mercadolivre" in data, (
        "mercadolivre site should be present in data.json (added in PR #650)"
    )


def test_mercadolivre_site_has_required_fields():
    """Test that mercadolivre entry has all required fields."""
    data = load_data_json()
    assert "mercadolivre" in data, "mercadolivre must be in data.json"
    entry = data["mercadolivre"]
    assert entry["errorType"] == "status_code"
    assert entry["url"] == "https://www.mercadolivre.com.br/perfil/{}"
    assert entry["urlMain"] == "https://www.mercadolivre.com.br"
    assert entry["username_claimed"] == "blue"
    assert entry["rank"] == 27839


def test_kofi_site_present():
    """Test that kofi site was added in PR #650."""
    data = load_data_json()
    assert "kofi" in data, (
        "kofi site should be present in data.json (added in PR #650)"
    )


def test_kofi_site_has_required_fields():
    """Test that kofi entry has all required fields."""
    data = load_data_json()
    assert "kofi" in data, "kofi must be in data.json"
    entry = data["kofi"]
    assert entry["errorType"] == "status_code"
    assert entry["url"] == "https://ko-fi.com/{}"
    assert entry["urlMain"] == "https://ko-fi.com"
    assert entry["username_claimed"] == "yeahkenny"
    assert entry["rank"] == 89891


def test_aminoapp_site_present():
    """Test that aminoapp site was added in PR #650."""
    data = load_data_json()
    assert "aminoapp" in data, (
        "aminoapp site should be present in data.json (added in PR #650)"
    )


def test_aminoapp_site_has_required_fields():
    """Test that aminoapp entry has all required fields."""
    data = load_data_json()
    assert "aminoapp" in data, "aminoapp must be in data.json"
    entry = data["aminoapp"]
    assert entry["errorType"] == "status_code"
    assert entry["url"] == "https://aminoapps.com/u/{}"
    assert entry["urlMain"] == "https://aminoapps.com/"
    assert entry["username_claimed"] == "blue"
    assert entry["rank"] == 9125


def test_creative_market_site_present():
    """Test that CreativeMarket site was added in PR #650."""
    data = load_data_json()
    assert "CreativeMarket" in data, (
        "CreativeMarket site should be present in data.json (added in PR #650)"
    )


def test_creative_market_site_has_required_fields():
    """Test that CreativeMarket entry has all required fields."""
    data = load_data_json()
    assert "CreativeMarket" in data, "CreativeMarket must be in data.json"
    entry = data["CreativeMarket"]
    assert entry["errorType"] == "response_url"
    assert entry["url"] == "https://creativemarket.com/users/{}"
    assert entry["urlMain"] == "https://creativemarket.com/"
    assert entry["username_claimed"] == "blue"
    assert entry["rank"] == 1896


def test_redsun_tf_site_present():
    """Test that Redsun.tf site was added in PR #650."""
    data = load_data_json()
    assert "Redsun.tf" in data, (
        "Redsun.tf site should be present in data.json (added in PR #650)"
    )


def test_redsun_tf_site_has_required_fields():
    """Test that Redsun.tf entry has all required fields."""
    data = load_data_json()
    assert "Redsun.tf" in data, "Redsun.tf must be in data.json"
    entry = data["Redsun.tf"]
    assert entry["errorType"] == "message"
    assert entry["url"] == "https://forum.redsun.tf/members/?username={}"
    assert entry["urlMain"] == "https://redsun.tf/"
    assert entry["username_claimed"] == "dan"


def test_tiktok_online_viewer_removed():
    """Test that TikTok Online Viewer site was removed in PR #650."""
    data = load_data_json()
    assert "TikTok Online Viewer" not in data, (
        "TikTok Online Viewer should have been removed from data.json (removed in PR #650)"
    )


def test_easyen_site_present():
    """Test that easyen site was added in PR #650."""
    data = load_data_json()
    assert "easyen" in data, (
        "easyen site should be present in data.json (added in PR #650)"
    )


def test_pedsovet_site_present():
    """Test that pedsovet site was added in PR #650."""
    data = load_data_json()
    assert "pedsovet" in data, (
        "pedsovet site should be present in data.json (added in PR #650)"
    )


def test_pvpru_site_present():
    """Test that pvpru site was added in PR #650."""
    data = load_data_json()
    assert "pvpru" in data, (
        "pvpru site should be present in data.json (added in PR #650)"
    )


def test_radioskot_site_present():
    """Test that radioskot site was added in PR #650."""
    data = load_data_json()
    assert "radioskot" in data, (
        "radioskot site should be present in data.json (added in PR #650)"
    )


def test_all_entries_have_required_fields():
    """Test that all entries in data.json have the minimum required fields."""
    data = load_data_json()
    required_fields = ["errorType", "url", "urlMain", "username_claimed", "username_unclaimed"]
    
    for site_name, site_data in data.items():
        for field in required_fields:
            assert field in site_data, (
                f"Site '{site_name}' is missing required field '{field}'"
            )


def test_all_urls_contain_placeholder():
    """Test that all url fields contain the {} placeholder."""
    data = load_data_json()
    
    for site_name, site_data in data.items():
        url = site_data.get("url", "")
        assert "{}" in url, (
            f"Site '{site_name}' url '{url}' does not contain {{}} placeholder"
        )


def test_data_json_has_new_sites_count():
    """Test that data.json contains the new sites from PR #650 (total count should be higher)."""
    data = load_data_json()
    # The buggy version is missing the new entries: mercadolivre, kofi, aminoapp,
    # CreativeMarket, Redsun.tf, easyen, pedsovet, pvpru, radioskot
    # and still has TikTok Online Viewer removed
    # We check for the presence of multiple new sites to ensure the fix is applied
    new_sites = ["mercadolivre", "kofi", "aminoapp", "CreativeMarket", 
                 "Redsun.tf", "easyen", "pedsovet", "pvpru", "radioskot"]
    
    missing_sites = [site for site in new_sites if site not in data]
    assert len(missing_sites) == 0, (
        f"The following new sites from PR #650 are missing from data.json: {missing_sites}"
    )
