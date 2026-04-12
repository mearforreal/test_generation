# Suggested file path: tests/test_pepper_network_sites.py

import json
import os
import pytest

# Path to the data.json file relative to the project root
DATA_JSON_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "sherlock_project",
    "resources",
    "data.json",
)


@pytest.fixture
def data():
    with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


class TestPepperNetworkSites:
    """
    Regression tests for GitHub Issue #2671:
    - Pepper global marketplace sites should be present in data.json
    """

    def test_hotukdeals_present(self, data):
        """HotUKdeals should be present in data.json after the fix."""
        assert "HotUKdeals" in data, (
            "HotUKdeals is missing from data.json. It should have been added as part of the Pepper network sites."
        )

    def test_mydealz_present(self, data):
        """Mydealz should be present in data.json after the fix."""
        assert "Mydealz" in data, (
            "Mydealz is missing from data.json. It should have been added as part of the Pepper network sites."
        )

    def test_chollometro_present(self, data):
        """Chollometro should be present in data.json after the fix."""
        assert "Chollometro" in data, (
            "Chollometro is missing from data.json. It should have been added as part of the Pepper network sites."
        )

    def test_peppernl_present(self, data):
        """PepperNL should be present in data.json after the fix."""
        assert "PepperNL" in data, (
            "PepperNL is missing from data.json. It should have been added as part of the Pepper network sites."
        )

    def test_pepperpl_present(self, data):
        """PepperPL should be present in data.json after the fix."""
        assert "PepperPL" in data, (
            "PepperPL is missing from data.json. It should have been added as part of the Pepper network sites."
        )

    def test_preisjaeger_present(self, data):
        """Preisjaeger should be present in data.json after the fix."""
        assert "Preisjaeger" in data, (
            "Preisjaeger is missing from data.json. It should have been added as part of the Pepper network sites."
        )

    def test_pepperdeals_present(self, data):
        """Pepperdeals should be present in data.json after the fix."""
        assert "Pepperdeals" in data, (
            "Pepperdeals is missing from data.json. It should have been added as part of the Pepper network sites."
        )

    def test_pepperdeals_us_present(self, data):
        """PepperealsUS should be present in data.json after the fix."""
        assert "PepperealsUS" in data, (
            "PepperealsUS is missing from data.json. It should have been added as part of the Pepper network sites."
        )

    def test_promodescuentos_present(self, data):
        """Promodescuentos should be present in data.json after the fix."""
        assert "Promodescuentos" in data, (
            "Promodescuentos is missing from data.json. It should have been added as part of the Pepper network sites."
        )

    def test_hotukdeals_url(self, data):
        """HotUKdeals should have the correct URL."""
        assert "HotUKdeals" in data
        assert data["HotUKdeals"]["url"] == "https://www.hotukdeals.com/profile/{}"

    def test_mydealz_url(self, data):
        """Mydealz should have the correct URL."""
        assert "Mydealz" in data
        assert data["Mydealz"]["url"] == "https://www.mydealz.de/profile/{}"

    def test_chollometro_url(self, data):
        """Chollometro should have the correct URL."""
        assert "Chollometro" in data
        assert data["Chollometro"]["url"] == "https://www.chollometro.com/profile/{}"

    def test_peppernl_url(self, data):
        """PepperNL should have the correct URL."""
        assert "PepperNL" in data
        assert data["PepperNL"]["url"] == "https://nl.pepper.com/profile/{}"

    def test_pepperpl_url(self, data):
        """PepperPL should have the correct URL."""
        assert "PepperPL" in data
        assert data["PepperPL"]["url"] == "https://www.pepper.pl/profile/{}"

    def test_preisjaeger_url(self, data):
        """Preisjaeger should have the correct URL."""
        assert "Preisjaeger" in data
        assert data["Preisjaeger"]["url"] == "https://www.preisjaeger.at/profile/{}"

    def test_pepperdeals_url(self, data):
        """Pepperdeals should have the correct URL."""
        assert "Pepperdeals" in data
        assert data["Pepperdeals"]["url"] == "https://www.pepperdeals.se/profile/{}"

    def test_pepperdeals_us_url(self, data):
        """PepperealsUS should have the correct URL."""
        assert "PepperealsUS" in data
        assert data["PepperealsUS"]["url"] == "https://www.pepperdeals.com/profile/{}"

    def test_promodescuentos_url(self, data):
        """Promodescuentos should have the correct URL."""
        assert "Promodescuentos" in data
        assert data["Promodescuentos"]["url"] == "https://www.promodescuentos.com/profile/{}"

    def test_hotukdeals_error_type(self, data):
        """HotUKdeals should use status_code error type."""
        assert "HotUKdeals" in data
        assert data["HotUKdeals"]["errorType"] == "status_code"

    def test_mydealz_error_type(self, data):
        """Mydealz should use status_code error type."""
        assert "Mydealz" in data
        assert data["Mydealz"]["errorType"] == "status_code"

    def test_new_pepper_sites_count(self, data):
        """There should be at least 9 new Pepper network sites added."""
        new_sites = [
            "HotUKdeals",
            "Mydealz",
            "Chollometro",
            "PepperNL",
            "PepperPL",
            "Preisjaeger",
            "Pepperdeals",
            "PepperealsUS",
            "Promodescuentos",
        ]
        missing = [site for site in new_sites if site not in data]
        assert len(missing) == 0, (
            f"The following Pepper network sites are missing from data.json: {missing}"
        )

    def test_pepper_it_still_present(self, data):
        """PepperIT should still be present in data.json."""
        assert "PepperIT" in data, (
            "PepperIT should still be present in data.json."
        )

    def test_pepper_it_has_error_msg(self, data):
        """PepperIT should still have the Italian error message."""
        assert "PepperIT" in data
        assert data["PepperIT"]["errorMsg"] == "La pagina che hai provato a raggiungere non si trova qui"

    def test_new_sites_have_username_claimed(self, data):
        """All new Pepper network sites should have a username_claimed field."""
        new_sites = [
            "HotUKdeals",
            "Mydealz",
            "Chollometro",
            "PepperNL",
            "PepperPL",
            "Preisjaeger",
            "Pepperdeals",
            "PepperealsUS",
            "Promodescuentos",
        ]
        for site in new_sites:
            if site in data:
                assert "username_claimed" in data[site], (
                    f"{site} is missing 'username_claimed' field."
                )

    def test_new_sites_have_url_main(self, data):
        """All new Pepper network sites should have a urlMain field."""
        new_sites = [
            "HotUKdeals",
            "Mydealz",
            "Chollometro",
            "PepperNL",
            "PepperPL",
            "Preisjaeger",
            "Pepperdeals",
            "PepperealsUS",
            "Promodescuentos",
        ]
        for site in new_sites:
            if site in data:
                assert "urlMain" in data[site], (
                    f"{site} is missing 'urlMain' field."
                )
