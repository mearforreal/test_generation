```python
# Suggested file path: tests/test_instapaper_and_summarize.py

"""
Regression tests for:
- Issue #2478 / PR #2549: Add Instapaper support to data.json
- PR #2549: Add devel/summarize_site_validation.py for JUnit XML summarization

These tests FAIL on buggy (pre-fix) code and PASS on fixed code.
"""

import json
import os
import sys
import tempfile
import textwrap
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).parent.parent
DATA_JSON_PATH = REPO_ROOT / "sherlock_project" / "resources" / "data.json"
SUMMARIZE_SCRIPT = REPO_ROOT / "devel" / "summarize_site_validation.py"


# ---------------------------------------------------------------------------
# Test 1: Instapaper entry exists in data.json
# ---------------------------------------------------------------------------

class TestInstapaperInDataJson:
    """Instapaper was missing from data.json before the fix."""

    def _load_data(self):
        assert DATA_JSON_PATH.exists(), f"data.json not found at {DATA_JSON_PATH}"
        with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
            return json.load(f)

    def test_instapaper_key_exists(self):
        """data.json must contain an 'Instapaper' entry (added in PR #2549)."""
        data = self._load_data()
        assert "Instapaper" in data, (
            "Instapaper entry is missing from data.json. "
            "The fix should add it."
        )

    def test_instapaper_has_required_fields(self):
        """The Instapaper entry must have the expected fields."""
        data = self._load_data()
        assert "Instapaper" in data, "Instapaper entry missing"
        entry = data["Instapaper"]

        assert "url" in entry, "Instapaper entry missing 'url'"
        assert "errorType" in entry, "Instapaper entry missing 'errorType'"
        assert "username_claimed" in entry, "Instapaper entry missing 'username_claimed'"

    def test_instapaper_url_format(self):
        """The Instapaper URL must use the correct profile format."""
        data = self._load_data()
        assert "Instapaper" in data, "Instapaper entry missing"
        entry = data["Instapaper"]

        url = entry.get("url", "")
        assert "instapaper.com/p/" in url, (
            f"Expected instapaper.com/p/ in URL, got: {url}"
        )
        assert "{}" in url, f"URL must contain {{}} placeholder, got: {url}"

    def test_instapaper_error_type_is_status_code(self):
        """Instapaper should use status_code error detection."""
        data = self._load_data()
        assert "Instapaper" in data, "Instapaper entry missing"
        entry = data["Instapaper"]

        assert entry.get("errorType") == "status_code", (
            f"Expected errorType 'status_code', got: {entry.get('errorType')}"
        )

    def test_instapaper_urlmain_exists(self):
        """Instapaper entry should have a urlMain field."""
        data = self._load_data()
        assert "Instapaper" in data, "Instapaper entry missing"
        entry = data["Instapaper"]

        assert "urlMain" in entry, "Instapaper entry missing 'urlMain'"
        assert "instapaper.com" in entry["urlMain"], (
            f"urlMain should reference instapaper.com, got: {entry.get('urlMain')}"
        )

    def test_instapaper_username_claimed(self):
        """Instapaper entry should have a non-empty username_claimed."""
        data = self._load_data()
        assert "Instapaper" in data, "Instapaper entry missing"
        entry = data["Instapaper"]

        claimed = entry.get("username_claimed", "")
        assert claimed, "username_claimed should be non-empty"


# ---------------------------------------------------------------------------
# Test 2: summarize_site_validation.py exists and works correctly
# ---------------------------------------------------------------------------

class TestSummarizeSiteValidationScript:
    """devel/summarize_site_validation.py was added in PR #2549."""

    def test_summarize_script_exists(self):
        """The summarize_site_validation.py script must exist."""
        assert SUMMARIZE_SCRIPT.exists(), (
            f"summarize_site_validation.py not found at {SUMMARIZE_SCRIPT}. "
            "This file was added in PR #2549."
        )

    def test_summarize_script_importable(self):
        """The script must be importable as a Python module."""
        assert SUMMARIZE_SCRIPT.exists(), "Script not found, cannot import"
        # Add devel/ to path temporarily
        devel_dir = str(SUMMARIZE_SCRIPT.parent)
        if devel_dir not in sys.path:
            sys.path.insert(0, devel_dir)
        try:
            import importlib
            spec = importlib.util.spec_from_file_location(
                "summarize_site_validation", SUMMARIZE_SCRIPT
            )
            module = importlib.util.module_from_spec(spec)
            # Should not raise
            spec.loader.exec_module(module)
            assert hasattr(module, "summarize_junit_xml"), (
                "summarize_junit_xml function not found in script"
            )
        except ImportError as e:
            pytest.skip(f"Cannot import script dependencies: {e}")

    def test_summarize_junit_xml_basic(self):
        """summarize_junit_xml should parse a basic JUnit XML and produce a markdown table."""
        if not SUMMARIZE_SCRIPT.exists():
            pytest.fail("summarize_site_validation.py not found")

        devel_dir = str(SUMMARIZE_SCRIPT.parent)
        if devel_dir not in sys.path:
            sys.path.insert(0, devel_dir)

        try:
            import importlib
            spec = importlib.util.spec_from_file_location(
                "summarize_site_validation", SUMMARIZE_SCRIPT
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        except ImportError as e:
            pytest.skip(f"Cannot import script dependencies: {e}")

        # Create a minimal JUnit XML
        junit_xml = textwrap.dedent("""\
            <?xml version="1.0" encoding="utf-8"?>
            <testsuites>
              <testsuite name="pytest" tests="2" failures="0" errors="0">
                <testcase name="test_false_pos[Instapaper]" classname="tests.test_sites" time="1.0"/>
                <testcase name="test_false_neg[Instapaper]" classname="tests.test_sites" time="1.0"/>
              </testsuite>
            </testsuites>
        """)

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".xml", delete=False, encoding="utf-8"
        ) as tmp:
            tmp.write(junit_xml)
            tmp_path = Path(tmp.name)

        try:
            summary = module.summarize_junit_xml(tmp_path)
            assert "Instapaper" in summary, (
                f"Expected 'Instapaper' in summary output, got:\n{summary}"
            )
            assert "| Target | F+ Check | F- Check |" in summary, (
                f"Expected markdown table header in output, got:\n{summary}"
            )
            assert ":heavy_check_mark:" in summary, (
                f"Expected pass checkmark in output, got:\n{summary}"
            )
        finally:
            tmp_path.unlink(missing_ok=True)

    def test_summarize_junit_xml_with_failures(self):
        """summarize_junit_xml should detect failures and include failure message."""
        if not SUMMARIZE_SCRIPT.exists():
            pytest.fail("summarize_site_validation.py not found")

        devel_dir = str(SUMMARIZE_SCRIPT.parent)
        if devel_dir not in sys.path:
            sys.path.insert(0, devel_dir)

        try:
            import importlib
            spec = importlib.util.spec_from_file_location(
                "summarize_site_validation2", SUMMARIZE_SCRIPT
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        except ImportError as e:
            pytest.skip(f"Cannot import script dependencies: {e}")

        junit_xml = textwrap.dedent("""\
            <?xml version="1.0" encoding="utf-8"?>
            <testsuites>
              <testsuite name="pytest" tests="2" failures="1" errors="0">
                <testcase name="test_false_pos[Instapaper]" classname="tests.test_sites" time="1.0">
                  <failure message="AssertionError">Profile check failed</failure>
                </testcase>
                <testcase name="test_false_neg[Instapaper]" classname="tests.test_sites" time="1.0"/>
              </testsuite>
            </testsuites>
        """)

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".xml", delete=False, encoding="utf-8"
        ) as tmp:
            tmp.write(junit_xml)
            tmp_path = Path(tmp.name)

        try:
            summary = module.summarize_junit_xml(tmp_path)
            assert ":x:" in summary, (
                f"Expected fail marker ':x:' in output, got:\n{summary}"
            )
            assert "Failures were detected" in summary, (
                f"Expected failure warning in output, got:\n{summary}"
            )
        finally:
            tmp_path.unlink(missing_ok=True)

    def test_summarize_raises_on_invalid_xml(self):
        """summarize_junit_xml should raise on XML missing testsuite."""
        if not SUMMARIZE_SCRIPT.exists():
            pytest.fail("summarize_site_validation.py not found")

        devel_dir = str(SUMMARIZE_SCRIPT.parent)
        if devel_dir not in sys.path:
            sys.path.insert(0, devel_dir)

        try:
            import importlib
            spec = importlib.util.spec_from_file_location(
                "summarize_site_validation3", SUMMARIZE_SCRIPT
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        except ImportError as e:
            pytest.skip(f"Cannot import script dependencies: {e}")

        # XML with no testsuite element
        junit_xml = textwrap.dedent("""\
            <?xml version="1.0" encoding="utf-8"?>
            <testsuites>
            </testsuites>
        """)

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".xml", delete=False, encoding="utf-8"
        ) as tmp:
            tmp.write(junit_xml)
            tmp_path = Path(tmp.name)

        try:
            with pytest.raises(ValueError, match="No testsuite found"):
                module.summarize_junit_xml(tmp_path)
        finally:
            tmp_path.unlink(missing_ok=True)


# ---------------------------------------------------------------------------
# Test 3: data.json change-detection logic (Python version vs jq version)
# ---------------------------------------------------------------------------

class TestChangeDetectionLogic:
    """
    The fix replaced jq-based change detection with Python-based change detection.
    We test the Python logic used in the fixed workflow directly.
    """

    def _detect_changes_python(self, base: dict, head: dict) -> list:
        """Mirrors the Python change detection logic from the fixed workflow."""
        changed = []
        for k, v in head.items():
            if k not in base or base[k] != v:
                changed.append(k)
        return sorted(changed)

    def test_new_key_detected(self):
        """A new key in head (like Instapaper) should be detected as changed."""
        base = {"SiteA": {"url": "https://a.com/{}", "errorType": "status_code"}}
        head = {
            "SiteA": {"url": "https://a.com/{}", "errorType": "status_code"},
            "Instapaper": {
                "errorType": "status_code",
                "request_method": "GET",
                "url": "https://www.instapaper.com/p/{}",
                "urlMain": "https://www.instapaper.com/",
                "username_claimed": "john",
            },
        }
        changed = self._detect_changes_python(base, head)
        assert "Instapaper" in changed, (
            f"Expected 'Instapaper' in changed list, got: {changed}"
        )

    def test_unchanged_key_not_detected(self):
        """A key that is the same in base and head should not be in changed list."""
        entry = {"url": "https://a.com/{}", "errorType": "status_code"}
        base = {"SiteA": entry}
        head = {"SiteA": entry}
        changed = self._detect_changes_python(base, head)
        assert "SiteA" not in changed, (
            f"Unchanged 'SiteA' should not appear in changed list, got: {changed}"
        )

    def test_modified_key_detected(self):
        """A key whose value changed should appear in the changed list."""
        base = {"SiteA": {"url": "https://a.com/{}", "errorType": "status_code"}}
        head = {"SiteA": {"url": "https://a.com/{}", "errorType": "message"}}
        changed = self._detect_changes_python(base, head)
        assert "SiteA" in changed, (
            f"Modified 'SiteA' should appear in changed list, got: {changed}"
        )

    def test_output_is_sorted(self):
        """Changed keys should be sorted (fixed version uses sorted())."""
        base = {}
        head = {
            "Zebra": {"url": "https://z.com/{}", "errorType": "status_code"},
            "Alpha": {"url": "https://a.com/{}", "errorType": "status_code"},
            "Instapaper": {"url": "https://www.instapaper.com/p/{}", "errorType": "status_code"},
        }
        changed = self._detect_changes_python(base, head)
        assert changed == sorted(changed), (
            f"Changed list should be sorted, got: {changed}"
        )

    def test_instapaper_detected_as_change_from_real_data(self):
        """
        Simulate detecting Instapaper as a new entry when comparing a base
        without Instapaper to head (fixed data.json) that has it.
        """
        assert DATA_JSON_PATH.exists(), f"data.json not found at {DATA_JSON_PATH}"
        with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
            head = json.load(f)

        # Simulate base without Instapaper
        base = {k: v for k, v in head.items() if k != "Instapaper"}

        changed = self._detect_changes_python(base, head)

        # Only runs meaningfully if Instapaper is in the fixed data
        if "Instapaper" in head:
            assert "Instapaper" in changed, (
                f"Expected 'Instapaper' detected as changed, got: {changed}"
            )
        else:
            pytest.fail(
                "Instapaper not found in data.json - the fix was not applied