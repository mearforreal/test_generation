# Suggested file path: tests/test_json_schema_and_data_files.py

"""
Regression tests for GitHub Issue #1336 / PR #1338:
- Verifies that data.json contains the $schema property
- Verifies that removed_sites.json contains the $schema property
- Verifies that data.json does NOT contain the deprecated 'noPeriod' property for Jimdo
- Verifies that removed_sites.json entries do NOT contain the deprecated 'rank' property
- Verifies that the data.schema.json file exists
- Verifies that the Insanejournal urlMain is a proper URL (not just 'insanejournal.com')
"""

import json
import os
import unittest


class TestJsonSchemaAndDataFiles(unittest.TestCase):
    
    def setUp(self):
        # Determine the project root directory
        # The test file is in tests/, project root is one level up
        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        self.data_json_path = os.path.join(self.project_root, 'sherlock', 'resources', 'data.json')
        self.removed_sites_json_path = os.path.join(self.project_root, 'removed_sites.json')
        self.schema_json_path = os.path.join(self.project_root, 'sherlock', 'resources', 'data.schema.json')
    
    def load_data_json(self):
        with open(self.data_json_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def load_removed_sites_json(self):
        with open(self.removed_sites_json_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    # --- Tests for data.json ---

    def test_data_json_has_schema_property(self):
        """data.json must contain a $schema property at the top level (added in PR #1338)."""
        data = self.load_data_json()
        self.assertIn(
            '$schema',
            data,
            "data.json is missing the '$schema' property. It should have been added in PR #1338."
        )

    def test_data_json_schema_value_is_not_empty(self):
        """data.json $schema value must be a non-empty string."""
        data = self.load_data_json()
        self.assertIn('$schema', data)
        schema_value = data['$schema']
        self.assertIsInstance(schema_value, str)
        self.assertTrue(len(schema_value) > 0, "data.json '$schema' value should not be empty.")

    def test_data_json_jimdo_does_not_have_noPeriod(self):
        """Jimdo entry in data.json must NOT have the 'noPeriod' property (removed in PR #1338)."""
        data = self.load_data_json()
        if 'Jimdo' in data:
            self.assertNotIn(
                'noPeriod',
                data['Jimdo'],
                "Jimdo entry in data.json should not have the 'noPeriod' property. It was removed in PR #1338."
            )

    # --- Tests for removed_sites.json ---

    def test_removed_sites_json_has_schema_property(self):
        """removed_sites.json must contain a $schema property at the top level (added in PR #1338)."""
        data = self.load_removed_sites_json()
        self.assertIn(
            '$schema',
            data,
            "removed_sites.json is missing the '$schema' property. It should have been added in PR #1338."
        )

    def test_removed_sites_json_schema_value_is_not_empty(self):
        """removed_sites.json $schema value must be a non-empty string."""
        data = self.load_removed_sites_json()
        self.assertIn('$schema', data)
        schema_value = data['$schema']
        self.assertIsInstance(schema_value, str)
        self.assertTrue(len(schema_value) > 0, "removed_sites.json '$schema' value should not be empty.")

    def test_removed_sites_json_no_rank_property(self):
        """No site entry in removed_sites.json should have the 'rank' property (removed in PR #1338)."""
        data = self.load_removed_sites_json()
        sites_with_rank = []
        for site_name, site_data in data.items():
            if site_name == '$schema':
                continue
            if isinstance(site_data, dict) and 'rank' in site_data:
                sites_with_rank.append(site_name)
        
        self.assertEqual(
            [],
            sites_with_rank,
            f"The following sites in removed_sites.json still have the deprecated 'rank' property "
            f"(should have been removed in PR #1338): {sites_with_rank}"
        )

    def test_removed_sites_adobe_forums_no_rank(self):
        """AdobeForums entry in removed_sites.json must not have 'rank' property."""
        data = self.load_removed_sites_json()
        if 'AdobeForums' in data:
            self.assertNotIn(
                'rank',
                data['AdobeForums'],
                "AdobeForums in removed_sites.json should not have 'rank' property."
            )

    def test_removed_sites_angellist_no_rank(self):
        """AngelList entry in removed_sites.json must not have 'rank' property."""
        data = self.load_removed_sites_json()
        if 'AngelList' in data:
            self.assertNotIn(
                'rank',
                data['AngelList'],
                "AngelList in removed_sites.json should not have 'rank' property."
            )

    def test_removed_sites_insanejournal_urlmain_is_valid_url(self):
        """Insanejournal urlMain in removed_sites.json should be a proper URL with scheme."""
        data = self.load_removed_sites_json()
        # Check both possible capitalizations
        for key in ['Insanejournal', 'InsaneJournal']:
            if key in data:
                url_main = data[key].get('urlMain', '')
                self.assertTrue(
                    url_main.startswith('http://') or url_main.startswith('https://'),
                    f"{key} urlMain in removed_sites.json should be a proper URL with http/https scheme, "
                    f"got: '{url_main}'. The buggy version had 'insanejournal.com' without scheme."
                )

    # --- Tests for data.schema.json ---

    def test_data_schema_json_file_exists(self):
        """The data.schema.json file must exist (created in PR #1338)."""
        self.assertTrue(
            os.path.isfile(self.schema_json_path),
            f"data.schema.json should exist at {self.schema_json_path} but was not found. "
            "This file was created in PR #1338."
        )

    def test_data_schema_json_is_valid_json(self):
        """data.schema.json must be valid JSON."""
        self.assertTrue(
            os.path.isfile(self.schema_json_path),
            f"data.schema.json not found at {self.schema_json_path}"
        )
        with open(self.schema_json_path, 'r', encoding='utf-8') as f:
            try:
                schema = json.load(f)
            except json.JSONDecodeError as e:
                self.fail(f"data.schema.json is not valid JSON: {e}")
        
        self.assertIsInstance(schema, dict)

    def test_data_schema_json_has_required_top_level_keys(self):
        """data.schema.json must contain required JSON Schema properties."""
        self.assertTrue(
            os.path.isfile(self.schema_json_path),
            f"data.schema.json not found at {self.schema_json_path}"
        )
        with open(self.schema_json_path, 'r', encoding='utf-8') as f:
            schema = json.load(f)
        
        self.assertIn('$schema', schema, "data.schema.json should have a '$schema' meta-schema reference.")
        self.assertIn('type', schema, "data.schema.json should have a 'type' property.")
        self.assertEqual(schema['type'], 'object', "data.schema.json top-level type should be 'object'.")

    def test_data_schema_json_defines_pattern_properties(self):
        """data.schema.json must define patternProperties for site entries."""
        self.assertTrue(
            os.path.isfile(self.schema_json_path),
            f"data.schema.json not found at {self.schema_json_path}"
        )
        with open(self.schema_json_path, 'r', encoding='utf-8') as f:
            schema = json.load(f)
        
        self.assertIn(
            'patternProperties',
            schema,
            "data.schema.json should have 'patternProperties' to validate site entries."
        )

    def test_data_schema_json_requires_error_type(self):
        """data.schema.json must require 'errorType' in site entries."""
        self.assertTrue(
            os.path.isfile(self.schema_json_path),
            f"data.schema.json not found at {self.schema_json_path}"
        )
        with open(self.schema_json_path, 'r', encoding='utf-8') as f:
            schema = json.load(f)
        
        pattern_props = schema.get('patternProperties', {})
        for pattern, site_schema in pattern_props.items():
            required = site_schema.get('required', [])
            self.assertIn(
                'errorType',
                required,
                f"data.schema.json pattern '{pattern}' should require 'errorType'."
            )

    def test_data_schema_json_requires_url(self):
        """data.schema.json must require 'url' in site entries."""
        self.assertTrue(
            os.path.isfile(self.schema_json_path),
            f"data.schema.json not found at {self.schema_json_path}"
        )
        with open(self.schema_json_path, 'r', encoding='utf-8') as f:
            schema = json.load(f)
        
        pattern_props = schema.get('patternProperties', {})
        for pattern, site_schema in pattern_props.items():
            required = site_schema.get('required', [])
            self.assertIn(
                'url',
                required,
                f"data.schema.json pattern '{pattern}' should require 'url'."
            )

    def test_data_schema_json_requires_url_main(self):
        """data.schema.json must require 'urlMain' in site entries."""
        self.assertTrue(
            os.path.isfile(self.schema_json_path),
            f"data.schema.json not found at {self.schema_json_path}"
        )
        with open(self.schema_json_path, 'r', encoding='utf-8') as f:
            schema = json.load(f)
        
        pattern_props = schema.get('patternProperties', {})
        for pattern, site_schema in pattern_props.items():
            required = site_schema.get('required', [])
            self.assertIn(
                'urlMain',
                required,
                f"data.schema.json pattern '{pattern}' should require 'urlMain'."
            )


if __name__ == '__main__':
    unittest.main()
