# Suggested file path: tests/test_bug_report_template.py

"""
Regression test for GitHub Issue #2353:
Verify that the bug report issue template contains a "Package version" field.
This test FAILS on the buggy code (missing field) and PASSES on the fixed code.
"""

import os
import unittest

import yaml


TEMPLATE_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    ".github",
    "ISSUE_TEMPLATE",
    "bug-report.yml",
)


class TestBugReportTemplate(unittest.TestCase):
    """Tests for the bug report issue template."""

    def setUp(self):
        """Load and parse the bug report template."""
        self.assertTrue(
            os.path.exists(TEMPLATE_PATH),
            f"Bug report template not found at: {TEMPLATE_PATH}",
        )
        with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
            self.template = yaml.safe_load(f)

    def _get_field_ids(self):
        """Extract all field IDs from the template body."""
        body = self.template.get("body", [])
        return [item.get("id") for item in body if item.get("id")]

    def _get_field_by_id(self, field_id):
        """Retrieve a specific field from the template body by its ID."""
        body = self.template.get("body", [])
        for item in body:
            if item.get("id") == field_id:
                return item
        return None

    def test_package_version_field_exists(self):
        """
        Regression test for Issue #2353:
        The bug report template must contain a 'package-version' input field.
        FAILS on buggy code (field absent), PASSES on fixed code (field present).
        """
        field_ids = self._get_field_ids()
        self.assertIn(
            "package-version",
            field_ids,
            "Bug report template is missing the 'package-version' field. "
            "See GitHub Issue #2353 and PR #2357.",
        )

    def test_package_version_field_is_input_type(self):
        """
        The 'package-version' field must be of type 'input'.
        FAILS on buggy code (field absent), PASSES on fixed code (type is 'input').
        """
        field = self._get_field_by_id("package-version")
        self.assertIsNotNone(
            field,
            "The 'package-version' field does not exist in the bug report template.",
        )
        self.assertEqual(
            field.get("type"),
            "input",
            "The 'package-version' field must be of type 'input'.",
        )

    def test_package_version_field_is_required(self):
        """
        The 'package-version' field must be marked as required.
        FAILS on buggy code (field absent), PASSES on fixed code (required: true).
        """
        field = self._get_field_by_id("package-version")
        self.assertIsNotNone(
            field,
            "The 'package-version' field does not exist in the bug report template.",
        )
        validations = field.get("validations", {})
        self.assertTrue(
            validations.get("required", False),
            "The 'package-version' field must have 'required: true' in its validations.",
        )

    def test_package_version_field_has_label(self):
        """
        The 'package-version' field must have the label 'Package version'.
        FAILS on buggy code (field absent), PASSES on fixed code (label present).
        """
        field = self._get_field_by_id("package-version")
        self.assertIsNotNone(
            field,
            "The 'package-version' field does not exist in the bug report template.",
        )
        attributes = field.get("attributes", {})
        self.assertEqual(
            attributes.get("label"),
            "Package version",
            "The 'package-version' field must have the label 'Package version'.",
        )

    def test_package_version_field_description_mentions_sherlock_version(self):
        """
        The 'package-version' field description should mention 'sherlock --version'.
        FAILS on buggy code (field absent), PASSES on fixed code (description present).
        """
        field = self._get_field_by_id("package-version")
        self.assertIsNotNone(
            field,
            "The 'package-version' field does not exist in the bug report template.",
        )
        attributes = field.get("attributes", {})
        description = attributes.get("description", "")
        self.assertIn(
            "sherlock --version",
            description,
            "The 'package-version' field description should mention 'sherlock --version'.",
        )

    def test_package_version_field_position_after_installation_method(self):
        """
        The 'package-version' field should appear after the 'package' (installation method) field.
        FAILS on buggy code (field absent), PASSES on fixed code (correct ordering).
        """
        body = self.template.get("body", [])
        ids = [item.get("id") for item in body if item.get("id")]

        self.assertIn("package", ids, "The 'package' field must exist in the template.")
        self.assertIn(
            "package-version",
            ids,
            "The 'package-version' field must exist in the template.",
        )

        package_index = ids.index("package")
        package_version_index = ids.index("package-version")

        self.assertGreater(
            package_version_index,
            package_index,
            "The 'package-version' field should appear after the 'package' field.",
        )


if __name__ == "__main__":
    unittest.main()
