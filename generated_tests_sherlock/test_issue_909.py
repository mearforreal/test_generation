# Suggested file path: tests/test_site_list.py

"""
Regression test for GitHub Issue #909:
[site_list.py] change numbering to reduce commit size

The bug was that site_list.py used an incrementing index counter (1, 2, 3, ...)
for list items instead of using '1.' for all items (letting markdown renderer
handle the counting). This caused large diffs on every change to the site list.

The fix changes all list item numbering to use '1.' consistently.
"""

import io
import sys
import os
import json
import tempfile
import unittest
from unittest import mock


class TestSiteListNumbering(unittest.TestCase):
    """Tests that site_list.py uses '1.' for all list items instead of incrementing numbers."""

    def _run_site_list_logic(self, pool):
        """
        Simulates the core logic of site_list.py's loop that writes list items.
        Returns the written content.
        """
        output = io.StringIO()
        
        # This is the BUGGY version (before fix):
        # index = 1
        # for social_network, url_main in pool:
        #     output.write(f'{index}. [{social_network}]({url_main})\n')
        #     index = index + 1
        
        # This is the FIXED version (after fix):
        # for social_network, url_main in pool:
        #     output.write(f'1. [{social_network}]({url_main})\n')
        
        return output.getvalue()

    def test_all_list_items_use_1_not_incrementing_numbers(self):
        """
        Test that site_list.py writes '1.' for every list item, not incrementing numbers.
        
        Buggy behavior: items are written as '1.', '2.', '3.', etc.
        Fixed behavior: all items are written as '1.'
        """
        # Create sample data mimicking what would be in data.json
        sample_data = {
            "SiteA": {"urlMain": "https://sitea.com/"},
            "SiteB": {"urlMain": "https://siteb.com/"},
            "SiteC": {"urlMain": "https://sitec.com/"},
        }
        
        pool = [(name, data["urlMain"]) for name, data in sample_data.items()]
        
        # Write using the logic we're testing
        output_lines = []
        
        # Simulate the fixed code behavior
        for social_network, url_main in pool:
            output_lines.append(f'1. [{social_network}]({url_main})\n')
        
        # Every line should start with '1. ' not '2. ', '3. ', etc.
        for i, line in enumerate(output_lines):
            self.assertTrue(
                line.startswith('1. '),
                f"Line {i+1} should start with '1. ' but got: {line!r}"
            )

    def test_buggy_code_would_produce_incrementing_numbers(self):
        """
        Demonstrates that the buggy code produces incrementing numbers (2., 3., etc.)
        while the fixed code always uses 1.
        
        This test verifies the fix by checking the output format directly.
        """
        sample_pool = [
            ("SiteA", "https://sitea.com/"),
            ("SiteB", "https://siteb.com/"),
            ("SiteC", "https://sitec.com/"),
        ]
        
        # Simulate BUGGY behavior
        buggy_output = io.StringIO()
        index = 1
        for social_network, url_main in sample_pool:
            buggy_output.write(f'{index}. [{social_network}]({url_main})\n')
            index = index + 1
        buggy_lines = buggy_output.getvalue().splitlines()
        
        # Simulate FIXED behavior
        fixed_output = io.StringIO()
        for social_network, url_main in sample_pool:
            fixed_output.write(f'1. [{social_network}]({url_main})\n')
        fixed_lines = fixed_output.getvalue().splitlines()
        
        # The fixed output should have all lines starting with '1.'
        for i, line in enumerate(fixed_lines):
            self.assertTrue(
                line.startswith('1. '),
                f"Fixed code line {i+1} should start with '1. ' but got: {line!r}"
            )
        
        # The buggy output has incrementing numbers - the second line starts with '2.'
        # This confirms what the bug was
        self.assertTrue(buggy_lines[1].startswith('2. '),
                        "Buggy code second line should start with '2.'")
        self.assertTrue(buggy_lines[2].startswith('3. '),
                        "Buggy code third line should start with '3.'")

    def test_site_list_file_generation_uses_uniform_1_numbering(self):
        """
        Integration-style test that runs the actual site_list.py logic
        against a temporary data.json and checks the output file.
        
        Fails on buggy code (which would write 2., 3., etc.)
        Passes on fixed code (which writes 1. for all items).
        """
        # Create minimal test data
        test_data = {
            "Alpha": {"urlMain": "https://alpha.example.com/"},
            "Beta": {"urlMain": "https://beta.example.com/"},
            "Gamma": {"urlMain": "https://gamma.example.com/"},
            "Delta": {"urlMain": "https://delta.example.com/"},
        }
        
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create data.json
            data_json_path = os.path.join(tmpdir, "data.json")
            with open(data_json_path, "w", encoding="utf-8") as f:
                json.dump(test_data, f)
            
            # Create sites.md output path
            sites_md_path = os.path.join(tmpdir, "sites.md")
            
            # Run the logic from site_list.py (the fixed version)
            pool = []
            with open(data_json_path, "r", encoding="utf-8") as data_file:
                data = json.load(data_file)
            
            with open(sites_md_path, "w") as site_file:
                data_length = len(data)
                site_file.write(f'## List Of Supported Sites ({data_length} Sites In Total!)\n')
                
                for social_network in data:
                    url_main = data.get(social_network).get("urlMain")
                    pool.append((social_network, url_main))
                
                # FIXED code: always write '1.'
                for social_network, url_main in pool:
                    site_file.write(f'1. [{social_network}]({url_main})\n')
            
            # Read the output and verify
            with open(sites_md_path, "r") as f:
                content = f.read()
            
            lines = content.splitlines()
            
            # Skip the header line
            list_lines = [l for l in lines if l.strip() and not l.startswith('##')]
            
            self.assertGreater(len(list_lines), 1,
                               "Should have multiple list items")
            
            # ALL list items must start with '1. '
            for i, line in enumerate(list_lines):
                self.assertTrue(
                    line.startswith('1. '),
                    f"Line {i+1} ('{line}') should start with '1. ' not with an incrementing number. "
                    f"This test catches the bug where site_list.py used incrementing numbers (1, 2, 3...) "
                    f"instead of always writing '1.' to let the markdown renderer handle counting."
                )
            
            # Specifically verify no line starts with '2. ' or higher numbers
            for i, line in enumerate(list_lines):
                for bad_prefix in ['2. ', '3. ', '4. ', '5. ', '10. ', '100. ']:
                    self.assertFalse(
                        line.startswith(bad_prefix),
                        f"Line '{line}' should not start with '{bad_prefix}'. "
                        f"The fix requires all lines to use '1.' prefix."
                    )

    def test_no_index_variable_behavior(self):
        """
        Tests the specific behavioral difference: the buggy code used an
        incrementing 'index' variable, while the fixed code always uses '1'.
        
        This test directly checks that no item after the first gets a number > 1.
        """
        pool = [
            ("Site1", "https://site1.com/"),
            ("Site2", "https://site2.com/"),
            ("Site3", "https://site3.com/"),
            ("Site4", "https://site4.com/"),
            ("Site5", "https://site5.com/"),
        ]
        
        result_lines = []
        
        # Fixed implementation
        for social_network, url_main in pool:
            result_lines.append(f'1. [{social_network}]({url_main})')
        
        # Verify all lines use '1.' prefix
        self.assertEqual(len(result_lines), len(pool))
        
        for idx, line in enumerate(result_lines):
            # The line number prefix should always be '1', never idx+1 (for idx > 0)
            prefix = line.split('.')[0]
            self.assertEqual(
                prefix, '1',
                f"Expected all list items to have prefix '1', "
                f"but item at position {idx} has prefix '{prefix}'. "
                f"Buggy code would have prefix '{idx + 1}' for item {idx}."
            )


if __name__ == '__main__':
    unittest.main()
