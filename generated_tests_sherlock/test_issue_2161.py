# Suggested file path: tests/test_babyru_regression.py

"""
Regression test for GitHub Issue #2161:
False positive for BabyRu (https://www.baby.ru/)

The fix adds BabyRu to data.json with proper errorType "message" and errorMsg
entries to prevent false positives when the site returns error pages.
"""

import json
import os
import pytest


def get_data_json_path():
    """Find the data.json file in the project."""
    # Try common locations
    candidates = [
        os.path.join(os.path.dirname(__file__), '..', 'sherlock_project', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), '..', 'sherlock', 'resources', 'data.json'),
        os.path.join(os.path.dirname(__file__), 'sherlock_project', 'resources', 'data.json'),
        os.path.join('sherlock_project', 'resources', 'data.json'),
        os.path.join('sherlock', 'resources', 'data.json'),
    ]
    for path in candidates:
        if os.path.exists(path):
            return os.path.abspath(path)
    raise FileNotFoundError("Could not find data.json in expected locations")


@pytest.fixture
def data():
    """Load the data.json file."""
    path = get_data_json_path()
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


class TestBabyRuEntry:
    """Tests for the BabyRu entry in data.json to prevent false positives."""

    def test_babyru_exists_in_data_json(self, data):
        """
        BabyRu must be present in data.json.
        Fails on buggy code (missing entry), passes on fixed code.
        """
        assert "BabyRu" in data, (
            "BabyRu entry is missing from data.json. "
            "This causes false positives because any username lookup on baby.ru "
            "would incorrectly report as found."
        )

    def test_babyru_has_error_type_message(self, data):
        """
        BabyRu must use errorType 'message' to properly detect non-existent users.
        Fails on buggy code (no entry), passes on fixed code.
        """
        assert "BabyRu" in data, "BabyRu entry missing from data.json"
        entry = data["BabyRu"]
        assert "errorType" in entry, "BabyRu entry missing 'errorType' field"
        assert entry["errorType"] == "message", (
            f"BabyRu errorType should be 'message' to detect false positives, "
            f"got: {entry.get('errorType')}"
        )

    def test_babyru_has_error_messages(self, data):
        """
        BabyRu must have errorMsg entries (Russian 404/access-restricted messages)
        to correctly identify when a user does not exist.
        Fails on buggy code (no entry), passes on fixed code.
        """
        assert "BabyRu" in data, "BabyRu entry missing from data.json"
        entry = data["BabyRu"]
        assert "errorMsg" in entry, (
            "BabyRu entry is missing 'errorMsg' field. "
            "Without error messages, the site cannot distinguish found vs not-found users."
        )
        error_msg = entry["errorMsg"]
        # errorMsg can be a string or a list
        if isinstance(error_msg, list):
            assert len(error_msg) > 0, "BabyRu errorMsg list is empty"
        else:
            assert error_msg, "BabyRu errorMsg is empty"

    def test_babyru_error_messages_contain_russian_404(self, data):
        """
        BabyRu errorMsg must contain the Russian '404 not found' message
        ('§³§ä§â§Ñ§ß§Ú§è§Ñ, §Ü§à§ä§à§â§å§ð §Ó§í §Ú§ã§Ü§Ñ§Ý§Ú, §ß§Ö §ß§Ñ§Û§Õ§Ö§ß§Ñ') to detect missing profiles.
        Fails on buggy code (no entry), passes on fixed code.
        """
        assert "BabyRu" in data, "BabyRu entry missing from data.json"
        entry = data["BabyRu"]
        assert "errorMsg" in entry, "BabyRu entry missing 'errorMsg' field"

        error_msg = entry["errorMsg"]
        # The Russian message: "§³§ä§â§Ñ§ß§Ú§è§Ñ, §Ü§à§ä§à§â§å§ð §Ó§í §Ú§ã§Ü§Ñ§Ý§Ú, §ß§Ö §ß§Ñ§Û§Õ§Ö§ß§Ñ"
        russian_404 = "\u0421\u0442\u0440\u0430\u043d\u0438\u0446\u0430, \u043a\u043e\u0442\u043e\u0440\u0443\u044e \u0432\u044b \u0438\u0441\u043a\u0430\u043b\u0438, \u043d\u0435 \u043d\u0430\u0439\u0434\u0435\u043d\u0430"

        if isinstance(error_msg, list):
            messages = error_msg
        else:
            messages = [error_msg]

        found = any(russian_404 in msg for msg in messages)
        assert found, (
            f"BabyRu errorMsg must contain the Russian 404 message "
            f"'{russian_404}' to prevent false positives. "
            f"Got: {error_msg}"
        )

    def test_babyru_error_messages_contain_access_restricted(self, data):
        """
        BabyRu errorMsg must contain the Russian access-restricted message
        ('§¥§à§ã§ä§å§á §ã §Ó§Ñ§ê§Ö§Ô§à IP-§Ñ§Õ§â§Ö§ã§Ñ §Ó§â§Ö§Þ§Ö§ß§ß§à §à§Ô§â§Ñ§ß§Ú§é§Ö§ß') to handle rate limiting.
        Fails on buggy code (no entry), passes on fixed code.
        """
        assert "BabyRu" in data, "BabyRu entry missing from data.json"
        entry = data["BabyRu"]
        assert "errorMsg" in entry, "BabyRu entry missing 'errorMsg' field"

        error_msg = entry["errorMsg"]
        # The Russian message: "§¥§à§ã§ä§å§á §ã §Ó§Ñ§ê§Ö§Ô§à IP-§Ñ§Õ§â§Ö§ã§Ñ §Ó§â§Ö§Þ§Ö§ß§ß§à §à§Ô§â§Ñ§ß§Ú§é§Ö§ß"
        russian_restricted = "\u0414\u043e\u0441\u0442\u0443\u043f \u0441 \u0432\u0430\u0448\u0435\u0433\u043e IP-\u0430\u0434\u0440\u0435\u0441\u0430 \u0432\u0440\u0435\u043c\u0435\u043d\u043d\u043e \u043e\u0433\u0440\u0430\u043d\u0438\u0447\u0435\u043d"

        if isinstance(error_msg, list):
            messages = error_msg
        else:
            messages = [error_msg]

        found = any(russian_restricted in msg for msg in messages)
        assert found, (
            f"BabyRu errorMsg must contain the access-restricted message "
            f"'{russian_restricted}' to handle regional restrictions. "
            f"Got: {error_msg}"
        )

    def test_babyru_has_url(self, data):
        """
        BabyRu entry must have a url field with the proper profile URL template.
        Fails on buggy code (no entry), passes on fixed code.
        """
        assert "BabyRu" in data, "BabyRu entry missing from data.json"
        entry = data["BabyRu"]
        assert "url" in entry, "BabyRu entry missing 'url' field"
        assert "baby.ru" in entry["url"], (
            f"BabyRu url should contain 'baby.ru', got: {entry['url']}"
        )
        assert "{}" in entry["url"], (
            f"BabyRu url should contain '{{}}' placeholder for username, got: {entry['url']}"
        )

    def test_babyru_has_url_main(self, data):
        """
        BabyRu entry must have a urlMain field.
        Fails on buggy code (no entry), passes on fixed code.
        """
        assert "BabyRu" in data, "BabyRu entry missing from data.json"
        entry = data["BabyRu"]
        assert "urlMain" in entry, "BabyRu entry missing 'urlMain' field"
        assert "baby.ru" in entry["urlMain"], (
            f"BabyRu urlMain should reference baby.ru, got: {entry['urlMain']}"
        )

    def test_babyru_has_username_claimed(self, data):
        """
        BabyRu entry must have a username_claimed field.
        Fails on buggy code (no entry), passes on fixed code.
        """
        assert "BabyRu" in data, "BabyRu entry missing from data.json"
        entry = data["BabyRu"]
        assert "username_claimed" in entry, "BabyRu entry missing 'username_claimed' field"

    def test_data_json_is_valid_json(self):
        """
        data.json must be valid JSON (including after adding BabyRu entry).
        Fails if the file is malformed.
        """
        path = get_data_json_path()
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        # This will raise json.JSONDecodeError if invalid
        parsed = json.loads(content)
        assert isinstance(parsed, dict), "data.json root must be a JSON object"

    def test_data_json_schema_field_present(self, data):
        """
        data.json must have a $schema field (basic structural integrity check).
        """
        assert "$schema" in data, "data.json missing '$schema' field"
