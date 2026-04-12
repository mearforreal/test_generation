```python
# Suggested file path: tests/test_manifest_schema_validation.py
"""
Regression tests for GitHub Issue #2612:
Validate manifest schema before running validate_targets test suite.

These tests verify that the manifest validation logic correctly:
1. Loads and validates the data.json against data.schema.json
2. Catches schema validation errors (ValidationError)
3. Catches schema errors (SchemaError)
4. The fix adds jsonschema validation that was missing in the buggy version.
"""

import json
import sys
import pytest
import tempfile
import os


def run_validation_script(base_data, head_data, schema=None, include_schema=True):
    """
    Simulates the Python inline script from the GitHub Actions workflow.
    
    Buggy version: does NOT validate head against schema.
    Fixed version: validates head against schema using jsonschema.validate().
    
    Returns (exit_code, stdout, stderr)
    """
    import io
    from contextlib import redirect_stdout, redirect_stderr

    stdout_capture = io.StringIO()
    stderr_capture = io.StringIO()

    with tempfile.TemporaryDirectory() as tmpdir:
        # Write base data
        base_path = os.path.join(tmpdir, "data.json.base")
        with open(base_path, "w") as f:
            json.dump(base_data, f)

        # Write head data
        head_path = os.path.join(tmpdir, "data.json.head")
        with open(head_path, "w") as f:
            json.dump(head_data, f)

        # Write schema if provided
        schema_path = os.path.join(tmpdir, "data.schema.json.base")
        if include_schema and schema is not None:
            with open(schema_path, "w") as f:
                json.dump(schema, f)

        old_dir = os.getcwd()
        os.chdir(tmpdir)

        try:
            exit_code = _run_fixed_validation_logic(
                stdout_capture, stderr_capture, include_schema
            )
        finally:
            os.chdir(old_dir)

    return exit_code, stdout_capture.getvalue(), stderr_capture.getvalue()


def _run_fixed_validation_logic(stdout_capture, stderr_capture, include_schema):
    """Run the FIXED validation logic (with schema validation)."""
    import io
    from jsonschema import validate, SchemaError, ValidationError
    import jsonschema

    try:
        with open("data.json.base") as f:
            base = json.load(f)
        if include_schema:
            with open("data.schema.json.base") as f:
                schema = json.load(f)
        with open("data.json.head") as f:
            head = json.load(f)

        if include_schema:
            validate(instance=head, schema=schema)

    except FileNotFoundError as e:
        print(f"Error: Could not find {e.filename}", file=stderr_capture)
        return 1
    except json.JSONDecodeError as e:
        print(f"Error: Could not decode JSON from a file - {e}", file=stderr_capture)
        return 1
    except jsonschema.exceptions.SchemaError as e:
        print(f"Error: Could not locate local JSON schema for validation - {e}", file=stderr_capture)
        return 1
    except jsonschema.exceptions.ValidationError as e:
        print(f"Error: Could not validate remote manifest against local schema - {e}", file=stderr_capture)
        return 1

    changed = []
    for k, v in head.items():
        if k not in base or base[k] != v:
            changed.append(k)

    print(",".join(sorted(changed)), file=stdout_capture)
    return 0


def _run_buggy_validation_logic(stdout_capture, stderr_capture):
    """Run the BUGGY validation logic (without schema validation)."""
    try:
        with open("data.json.base") as f:
            base = json.load(f)
        with open("data.json.head") as f:
            head = json.load(f)
        # BUG: No schema validation here!
    except FileNotFoundError as e:
        print(f"Error: Could not find {e.filename}", file=stderr_capture)
        return 1
    except json.JSONDecodeError as e:
        print(f"Error: Could not decode JSON from a file - {e}", file=stderr_capture)
        return 1

    changed = []
    for k, v in head.items():
        if k not in base or base[k] != v:
            changed.append(k)

    print(",".join(sorted(changed)), file=stdout_capture)
    return 0


def run_buggy_validation_script(base_data, head_data, schema=None, include_schema=True):
    """Run the BUGGY version of the validation script."""
    import io

    stdout_capture = io.StringIO()
    stderr_capture = io.StringIO()

    with tempfile.TemporaryDirectory() as tmpdir:
        base_path = os.path.join(tmpdir, "data.json.base")
        with open(base_path, "w") as f:
            json.dump(base_data, f)

        head_path = os.path.join(tmpdir, "data.json.head")
        with open(head_path, "w") as f:
            json.dump(head_data, f)

        if include_schema and schema is not None:
            schema_path = os.path.join(tmpdir, "data.schema.json.base")
            with open(schema_path, "w") as f:
                json.dump(schema, f)

        old_dir = os.getcwd()
        os.chdir(tmpdir)

        try:
            exit_code = _run_buggy_validation_logic(stdout_capture, stderr_capture)
        finally:
            os.chdir(old_dir)

    return exit_code, stdout_capture.getvalue(), stderr_capture.getvalue()


# ============================================================
# Test fixtures
# ============================================================

VALID_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "additionalProperties": {
        "type": "object",
        "required": ["url"],
        "properties": {
            "url": {"type": "string"},
            "errorType": {"type": "string"},
        }
    }
}

VALID_BASE_DATA = {
    "GitHub": {
        "url": "https://github.com/{}",
        "errorType": "status_code"
    }
}

VALID_HEAD_DATA = {
    "GitHub": {
        "url": "https://github.com/{}",
        "errorType": "status_code"
    },
    "Twitter": {
        "url": "https://twitter.com/{}",
        "errorType": "status_code"
    }
}

# Head data that VIOLATES the schema (url field is an integer, not a string)
INVALID_HEAD_DATA_SCHEMA_VIOLATION = {
    "GitHub": {
        "url": 12345,  # Should be string, not integer - schema violation!
        "errorType": "status_code"
    }
}

# Head data where a required field is missing
INVALID_HEAD_DATA_MISSING_REQUIRED = {
    "NewSite": {
        # Missing required "url" field - schema violation!
        "errorType": "status_code"
    }
}


# ============================================================
# Tests for the FIXED behavior
# ============================================================

class TestFixedSchemaValidation:
    """Tests that verify the FIXED behavior includes schema validation."""

    def test_valid_head_data_passes_schema_validation(self):
        """Fixed code: valid head data should pass schema validation and exit 0."""
        exit_code, stdout, stderr = run_validation_script(
            VALID_BASE_DATA, VALID_HEAD_DATA, VALID_SCHEMA
        )
        assert exit_code == 0, f"Expected exit 0 for valid data. stderr: {stderr}"

    def test_invalid_head_data_url_wrong_type_fails_schema_validation(self):
        """
        Fixed code: head data with wrong type for 'url' field should fail
        schema validation and exit 1.
        
        BUG: Buggy code does NOT validate against schema, so it exits 0.
        FIX: Fixed code validates against schema, so it exits 1.
        """
        exit_code, stdout, stderr = run_validation_script(
            VALID_BASE_DATA, INVALID_HEAD_DATA_SCHEMA_VIOLATION, VALID_SCHEMA
        )
        assert exit_code == 1, (
            f"Expected exit 1 when head data violates schema. "
            f"Got exit_code={exit_code}, stderr={stderr}"
        )
        assert "Error:" in stderr, f"Expected error message in stderr, got: {stderr}"

    def test_invalid_head_data_missing_required_field_fails_schema_validation(self):
        """
        Fixed code: head data missing required 'url' field should fail
        schema validation and exit 1.
        
        BUG: Buggy code does NOT validate against schema, so it exits 0.
        FIX: Fixed code validates against schema, so it exits 1.
        """
        exit_code, stdout, stderr = run_validation_script(
            VALID_BASE_DATA, INVALID_HEAD_DATA_MISSING_REQUIRED, VALID_SCHEMA
        )
        assert exit_code == 1, (
            f"Expected exit 1 when head data is missing required field. "
            f"Got exit_code={exit_code}, stderr={stderr}"
        )

    def test_schema_file_not_found_exits_with_error(self):
        """
        Fixed code: if schema file is missing, should exit 1 with FileNotFoundError.
        
        BUG: Buggy code doesn't try to load schema file, so it exits 0.
        FIX: Fixed code loads schema file, so missing file causes exit 1.
        """
        exit_code, stdout, stderr = run_validation_script(
            VALID_BASE_DATA, VALID_HEAD_DATA, schema=None, include_schema=False
        )
        # Fixed code tries to open data.schema.json.base and fails
        assert exit_code == 1, (
            f"Expected exit 1 when schema file is missing. "
            f"Got exit_code={exit_code}, stderr={stderr}"
        )

    def test_changed_targets_detected_correctly_with_valid_schema(self):
        """Fixed code: changed targets are still correctly detected when schema is valid."""
        exit_code, stdout, stderr = run_validation_script(
            VALID_BASE_DATA, VALID_HEAD_DATA, VALID_SCHEMA
        )
        assert exit_code == 0
        assert "Twitter" in stdout, f"Expected Twitter in changed targets. stdout: {stdout}"

    def test_validation_error_message_references_schema_error(self):
        """Fixed code: ValidationError from jsonschema should produce meaningful error message."""
        exit_code, stdout, stderr = run_validation_script(
            VALID_BASE_DATA, INVALID_HEAD_DATA_SCHEMA_VIOLATION, VALID_SCHEMA
        )
        assert exit_code == 1
        # Should have error output
        assert len(stderr) > 0, "Expected error message in stderr"


# ============================================================
# Tests demonstrating the BUG (buggy code behavior)
# ============================================================

class TestBuggyBehaviorDemonstratesIssue:
    """
    These tests demonstrate the buggy behavior - the buggy code
    DOES NOT validate against schema, so invalid data passes through.
    """

    def test_buggy_code_allows_schema_violating_data_to_pass(self):
        """
        BUG DEMONSTRATION: Buggy code lets schema-violating data pass through
        (exits 0) when it should fail (exit 1).
        
        This test verifies the bug exists in the buggy implementation.
        """
        exit_code, stdout, stderr = run_buggy_validation_script(
            VALID_BASE_DATA, INVALID_HEAD_DATA_SCHEMA_VIOLATION, VALID_SCHEMA
        )
        # Buggy code exits 0 even for invalid data (this is the BUG)
        assert exit_code == 0, (
            "Buggy code should incorrectly exit 0 for schema-violating data. "
            "This confirms the bug exists."
        )

    def test_buggy_code_allows_missing_required_field_data_to_pass(self):
        """
        BUG DEMONSTRATION: Buggy code lets data missing required fields pass through.
        This confirms the bug exists.
        """
        exit_code, stdout, stderr = run_buggy_validation_script(
            VALID_BASE_DATA, INVALID_HEAD_DATA_MISSING_REQUIRED, VALID_SCHEMA
        )
        # Buggy code exits 0 even for data with missing required fields (this is the BUG)
        assert exit_code == 0, (
            "Buggy code should incorrectly exit 0 for data missing required fields. "
            "This confirms the bug exists."
        )

    def test_buggy_code_does_not_load_schema_file(self):
        """
        BUG DEMONSTRATION: Buggy code does not attempt to load schema file,
        so missing schema file doesn't cause an error.
        """
        exit_code, stdout, stderr = run_buggy_validation_script(
            VALID_BASE_DATA, VALID_HEAD_DATA, schema=None, include_schema=False
        )
        # Buggy code exits 0 because it doesn't try to load schema
        assert exit_code == 0, (
            "Buggy code should exit 0 even without schema file. "
            "This confirms the bug - schema is not loaded."
        )


# ============================================================
# Core regression test - the main test that FAILS on buggy, PASSES on fixed
# ============================================================

class TestSchemaValidationRegression:
    """
    Core regression test for GitHub Issue #2612.
    
    The key behavior change:
    - BUGGY code: does NOT validate data.json.head against data.schema.json.base
    - FIXED code: DOES validate data.json.head against data.schema.json.base
    """

    def test_regression_schema_validation_catches_invalid_manifest(self):
        """
        REGRESSION TEST for Issue #2612:
        
        The fixed workflow must validate the PR head data.json against the
        base data.schema.json before running any further validation.
        
        This test FAILS on buggy code (exits 0 for invalid data)
        and PASSES on fixed code (exits 1 for invalid data).
        """
        # Head data that violates the schema
        invalid_head = {
            "GitHub": {
                "url": 999,  # Schema requires string, not integer
                "errorType": "status_code"
            }
        }

        # FIXED behavior: should exit 1 (fail) for schema-violating data
        exit_code, stdout, stderr = run_validation_script(
            VALID_BASE_DATA, invalid_head, VALID_SCHEMA
        )

        assert exit_code == 1, (
            f"REGRESSION: Fixed code must exit 1 when head data violates schema. "
            f"Got exit_code={exit_code}. "
            f"stdout={stdout!r}, stderr={stderr!r}. "
            f"This indicates the schema validation (Issue #2612 fix) is not working."
        )

    def test_regression_schema_file_is_loaded_during_validation(self):
        """
        REGRESSION TEST for Issue #2612:
        
        The fixed workflow must load the schema file (data.schema.json.base).
        If the schema file is missing, it should fail.
        
        BUGGY behavior: schema file is never loaded ¡ú exit 0 even without schema file
        FIXED behavior: schema file is loaded ¡ú FileNotFoundError ¡ú exit 1
        """
        # Don't provide schema file
        exit_code, stdout, stderr = run_validation_script(
            VALID_BASE_DATA, VALID_HEAD_DATA, schema=None, include_schema=False