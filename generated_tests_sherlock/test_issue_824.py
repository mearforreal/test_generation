```python
# Suggested file path: tests/test_regression_issue_824_false_positives.py

"""
Regression tests for GitHub Issue #824 and PR #839.
Tests verify that false positive sites have been properly fixed in data.json
and that problematic sites have been removed from removed_sites.json.
"""

import json
import os
import pytest


def load_data_json():
    """Load the main data.json file."""
    # Try common paths relative to test file location
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock', 'resources', 'data.json'),
    ]
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    raise FileNotFoundError("Could not find data.json")


def load_removed_sites_json():
    """Load the removed_sites.json file."""
    possible_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'removed_sites.json'),
        os.path.join(os.path.dirname(__file__), 'removed_sites.json'),
    ]
    for path in possible_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    raise FileNotFoundError("Could not find removed_sites.json")


class TestMediumFalsePositiveFix:
    """Tests for Medium false positive fix (Issue #824)."""

    def test_medium_uses_message_error_type_not_status_code(self):
        """Medium should use 'message' errorType, not 'status_code', to avoid false positives."""
        data = load_data_json()
        assert "Medium" in data, "Medium should be present in data.json"
        medium = data["Medium"]
        # The fix changed errorType from "status_code" to "message"
        assert medium["errorType"] == "message", (
            f"Medium errorType should be 'message' to avoid false positives, got '{medium['errorType']}'"
        )

    def test_medium_has_error_message(self):
        """Medium should have an errorMsg defined for message-based detection."""
        data = load_data_json()
        assert "Medium" in data, "Medium should be present in data.json"
        medium = data["Medium"]
        assert "errorMsg" in medium, "Medium should have errorMsg when using message errorType"
        assert medium["errorMsg"] == "<body", (
            f"Medium errorMsg should be '<body', got '{medium.get('errorMsg')}'"
        )

    def test_medium_has_url_probe(self):
        """Medium should have a urlProbe pointing to the feed URL."""
        data = load_data_json()
        assert "Medium" in data, "Medium should be present in data.json"
        medium = data["Medium"]
        assert "urlProbe" in medium, "Medium should have urlProbe to use feed URL for detection"
        assert "feed" in medium["urlProbe"], (
            f"Medium urlProbe should point to feed URL, got '{medium.get('urlProbe')}'"
        )


class TestEyeEmFalsePositiveFix:
    """Tests for EyeEm false positive fix."""

    def test_eyeem_uses_status_code_not_message(self):
        """EyeEm should use status_code errorType, not message."""
        data = load_data_json()
        assert "EyeEm" in data, "EyeEm should be present in data.json"
        eyeem = data["EyeEm"]
        assert eyeem["errorType"] == "status_code", (
            f"EyeEm errorType should be 'status_code', got '{eyeem['errorType']}'"
        )

    def test_eyeem_does_not_have_error_msg(self):
        """EyeEm should not have errorMsg since it uses status_code detection."""
        data = load_data_json()
        assert "EyeEm" in data, "EyeEm should be present in data.json"
        eyeem = data["EyeEm"]
        assert "errorMsg" not in eyeem, (
            "EyeEm should not have errorMsg when using status_code errorType"
        )


class TestReplitFalsePositiveFix:
    """Tests for Repl.it false positive fix."""

    def test_replit_uses_status_code_not_message(self):
        """Repl.it should use status_code errorType, not message."""
        data = load_data_json()
        assert "Repl.it" in data, "Repl.it should be present in data.json"
        replit = data["Repl.it"]
        assert replit["errorType"] == "status_code", (
            f"Repl.it errorType should be 'status_code', got '{replit['errorType']}'"
        )

    def test_replit_does_not_have_error_msg(self):
        """Repl.it should not have errorMsg since it uses status_code detection."""
        data = load_data_json()
        assert "Repl.it" in data, "Repl.it should be present in data.json"
        replit = data["Repl.it"]
        assert "errorMsg" not in replit, (
            "Repl.it should not have errorMsg when using status_code errorType"
        )


class TestWattpadFalsePositiveFix:
    """Tests for WattPad false positive fix."""

    def test_wattpad_uses_status_code_not_message(self):
        """Wattpad should use status_code errorType, not message."""
        data = load_data_json()
        assert "Wattpad" in data, "Wattpad should be present in data.json"
        wattpad = data["Wattpad"]
        assert wattpad["errorType"] == "status_code", (
            f"Wattpad errorType should be 'status_code', got '{wattpad['errorType']}'"
        )

    def test_wattpad_has_url_probe(self):
        """Wattpad should have a urlProbe for API-based detection."""
        data = load_data_json()
        assert "Wattpad" in data, "Wattpad should be present in data.json"
        wattpad = data["Wattpad"]
        assert "urlProbe" in wattpad, "Wattpad should have urlProbe for API-based detection"
        assert "api" in wattpad["urlProbe"].lower(), (
            f"Wattpad urlProbe should point to API URL, got '{wattpad.get('urlProbe')}'"
        )

    def test_wattpad_does_not_have_error_msg(self):
        """Wattpad should not have errorMsg since it uses status_code detection."""
        data = load_data_json()
        assert "Wattpad" in data, "Wattpad should be present in data.json"
        wattpad = data["Wattpad"]
        assert "errorMsg" not in wattpad, (
            "Wattpad should not have errorMsg when using status_code errorType"
        )


class TestVirusTotalFalsePositiveFix:
    """Tests for VirusTotal false positive fix."""

    def test_virustotal_uses_status_code_not_message(self):
        """VirusTotal should use status_code errorType, not message."""
        data = load_data_json()
        assert "VirusTotal" in data, "VirusTotal should be present in data.json"
        virustotal = data["VirusTotal"]
        assert virustotal["errorType"] == "status_code", (
            f"VirusTotal errorType should be 'status_code', got '{virustotal['errorType']}'"
        )

    def test_virustotal_has_url_probe(self):
        """VirusTotal should have a urlProbe for detection."""
        data = load_data_json()
        assert "VirusTotal" in data, "VirusTotal should be present in data.json"
        virustotal = data["VirusTotal"]
        assert "urlProbe" in virustotal, "VirusTotal should have urlProbe for detection"

    def test_virustotal_has_request_head_only_false(self):
        """VirusTotal should have request_head_only set to false."""
        data = load_data_json()
        assert "VirusTotal" in data, "VirusTotal should be present in data.json"
        virustotal = data["VirusTotal"]
        assert "request_head_only" in virustotal, "VirusTotal should have request_head_only setting"
        assert virustotal["request_head_only"] == False, (
            "VirusTotal request_head_only should be false"
        )

    def test_virustotal_does_not_have_error_msg(self):
        """VirusTotal should not have errorMsg since it uses status_code detection."""
        data = load_data_json()
        assert "VirusTotal" in data, "VirusTotal should be present in data.json"
        virustotal = data["VirusTotal"]
        assert "errorMsg" not in virustotal, (
            "VirusTotal should not have errorMsg when using status_code errorType"
        )


class TestVeroFalsePositiveFix:
    """Tests for Vero false positive fix."""

    def test_vero_has_request_head_only_false(self):
        """Vero should have request_head_only set to false."""
        data = load_data_json()
        assert "Vero" in data, "Vero should be present in data.json"
        vero = data["Vero"]
        assert "request_head_only" in vero, "Vero should have request_head_only setting"
        assert vero["request_head_only"] == False, (
            "Vero request_head_only should be false to avoid false positives"
        )


class TestOpennetFalsePositiveFix:
    """Tests for opennet false positive fix (Issue #825)."""

    def test_opennet_regex_check_excludes_hyphens(self):
        """opennet regexCheck should exclude hyphens (^[^-]*$), not underscores (^[^_]*$)."""
        data = load_data_json()
        assert "opennet" in data, "opennet should be present in data.json"
        opennet = data["opennet"]
        assert "regexCheck" in opennet, "opennet should have regexCheck"
        # The fix changed from "^[^_]*$" to "^[^-]*$"
        assert opennet["regexCheck"] == "^[^-]*$", (
            f"opennet regexCheck should be '^[^-]*$' (exclude hyphens), got '{opennet['regexCheck']}'"
        )

    def test_opennet_regex_check_not_old_value(self):
        """opennet regexCheck should not be the old incorrect value that excluded underscores."""
        data = load_data_json()
        assert "opennet" in data, "opennet should be present in data.json"
        opennet = data["opennet"]
        assert opennet.get("regexCheck") != "^[^_]*$", (
            "opennet regexCheck should not be '^[^_]*$' (the old buggy value that excluded underscores)"
        )


class TestFacenamFalsePositiveFix:
    """Tests for Facenama false positive fix (Issue #826)."""

    def test_facenama_has_regex_check(self):
        """Facenama should have a regexCheck to prevent false positives."""
        data = load_data_json()
        assert "Facenama" in data, "Facenama should be present in data.json"
        facenama = data["Facenama"]
        assert "regexCheck" in facenama, (
            "Facenama should have regexCheck to filter invalid usernames and prevent false positives"
        )

    def test_facenama_regex_check_value(self):
        """Facenama regexCheck should only allow alphanumeric, hyphens, and underscores."""
        data = load_data_json()
        assert "Facenama" in data, "Facenama should be present in data.json"
        facenama = data["Facenama"]
        assert facenama.get("regexCheck") == "^[-a-zA-Z0-9_]+$", (
            f"Facenama regexCheck should be '^[-a-zA-Z0-9_]+$', got '{facenama.get('regexCheck')}'"
        )


class TestImgurFalsePositiveFix:
    """Tests for Imgur false positive fix."""

    def test_imgur_in_data_json_not_removed_sites(self):
        """Imgur should be in data.json (with a fix) and not in removed_sites.json."""
        data = load_data_json()
        assert "Imgur" in data, (
            "Imgur should be present in data.json with a proper fix, not in removed_sites.json"
        )

    def test_imgur_has_url_probe(self):
        """Imgur should have a urlProbe using the API for detection."""
        data = load_data_json()
        assert "Imgur" in data, "Imgur should be present in data.json"
        imgur = data["Imgur"]
        assert "urlProbe" in imgur, "Imgur should have urlProbe for API-based detection"
        assert "api.imgur.com" in imgur["urlProbe"], (
            f"Imgur urlProbe should use api.imgur.com, got '{imgur.get('urlProbe')}'"
        )

    def test_imgur_not_in_removed_sites(self):
        """Imgur should not be in removed_sites.json after the fix."""
        try:
            removed = load_removed_sites_json()
            assert "Imgur" not in removed, (
                "Imgur should not be in removed_sites.json after the false positive fix"
            )
        except FileNotFoundError:
            pytest.skip("removed_sites.json not found")


class TestCodepenFalsePositiveFix:
    """Tests for Codepen false positive fix."""

    def test_codepen_in_data_json(self):
        """Codepen should be in data.json (moved back from removed_sites.json with a fix)."""
        data = load_data_json()
        assert "Codepen" in data, (
            "Codepen should be present in data.json with a proper fix"
        )

    def test_codepen_not_in_removed_sites(self):
        """Codepen should not be in removed_sites.json after the fix."""
        try:
            removed = load_removed_sites_json()
            assert "Codepen" not in removed, (
                "Codepen should not be in removed_sites.json after the false positive fix"
            )
        except FileNotFoundError:
            pytest.skip("removed_sites.json not found")


class TestColourLoversFalsePositiveFix:
    """Tests for ColourLovers false positive fix."""

    def test_colourlovers_in_data_json(self):
        """ColourLovers should be in data.json (moved back from removed_sites.json with a fix)."""
        data = load_data_json()
        assert "ColourLovers" in data, (
            "ColourLovers should be present in data.json with a proper fix"
        )

    def test_colourlovers_not_in_removed_sites(self):
        """ColourLovers should not be in removed_sites.json after the fix."""
        try:
            removed = load_removed_sites_json