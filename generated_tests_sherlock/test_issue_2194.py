# Suggested file path: tests/test_regression_workflow_branches.py

"""
Regression test for GitHub Issue #2194:
Master branch CI should also trigger on rc/release branches.

This test verifies that the regression.yml workflow configuration
includes 'release/**' branches in addition to 'master' for both
pull_request and push triggers.
"""

import os
import unittest

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


def get_workflow_path():
    """Find the regression.yml workflow file."""
    # Try relative paths from common test execution directories
    candidates = [
        '.github/workflows/regression.yml',
        '../.github/workflows/regression.yml',
        os.path.join(os.path.dirname(__file__), '..', '.github', 'workflows', 'regression.yml'),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.github', 'workflows', 'regression.yml'),
    ]
    for path in candidates:
        normalized = os.path.normpath(path)
        if os.path.isfile(normalized):
            return normalized
    return None


class TestRegressionWorkflowBranchConfiguration(unittest.TestCase):
    """Tests for GitHub Issue #2194 - CI should trigger on release branches."""

    def setUp(self):
        """Load the workflow YAML file."""
        self.workflow_path = get_workflow_path()
        self.assertIsNotNone(
            self.workflow_path,
            "Could not find .github/workflows/regression.yml"
        )

        if not HAS_YAML:
            self.skipTest("PyYAML not available; install pyyaml to run this test")

        with open(self.workflow_path, 'r') as f:
            self.workflow = yaml.safe_load(f)

    def test_pull_request_trigger_includes_release_branches(self):
        """
        Bug #2194: pull_request trigger should include 'release/**' branches.
        
        Buggy code: branches: [ master ]
        Fixed code: branches: [master, release/**]
        """
        on_config = self.workflow.get('on', {})
        pull_request_config = on_config.get('pull_request', {})
        branches = pull_request_config.get('branches', [])

        self.assertIn(
            'release/**',
            branches,
            "pull_request trigger must include 'release/**' branches "
            "(fix for GitHub Issue #2194)"
        )

    def test_push_trigger_includes_release_branches(self):
        """
        Bug #2194: push trigger should include 'release/**' branches.
        
        Buggy code: branches: [ master ]
        Fixed code: branches: [master, release/**]
        """
        on_config = self.workflow.get('on', {})
        push_config = on_config.get('push', {})
        branches = push_config.get('branches', [])

        self.assertIn(
            'release/**',
            branches,
            "push trigger must include 'release/**' branches "
            "(fix for GitHub Issue #2194)"
        )

    def test_pull_request_trigger_still_includes_master(self):
        """
        Ensure the fix did not remove master from pull_request trigger branches.
        """
        on_config = self.workflow.get('on', {})
        pull_request_config = on_config.get('pull_request', {})
        branches = pull_request_config.get('branches', [])

        self.assertIn(
            'master',
            branches,
            "pull_request trigger must still include 'master' branch"
        )

    def test_push_trigger_still_includes_master(self):
        """
        Ensure the fix did not remove master from push trigger branches.
        """
        on_config = self.workflow.get('on', {})
        push_config = on_config.get('push', {})
        branches = push_config.get('branches', [])

        self.assertIn(
            'master',
            branches,
            "push trigger must still include 'master' branch"
        )

    def test_pull_request_branches_is_list_not_inline(self):
        """
        The branches configuration should be a proper list (either inline or block style).
        Both formats are acceptable as long as release/** is present.
        This test verifies the structure is a list type.
        """
        on_config = self.workflow.get('on', {})
        pull_request_config = on_config.get('pull_request', {})
        branches = pull_request_config.get('branches', [])

        self.assertIsInstance(
            branches,
            list,
            "pull_request branches must be a list"
        )
        self.assertGreaterEqual(
            len(branches),
            2,
            "pull_request branches list must contain at least 2 entries (master and release/**)"
        )

    def test_push_branches_is_list_with_multiple_entries(self):
        """
        The push branches configuration should be a proper list with multiple entries.
        """
        on_config = self.workflow.get('on', {})
        push_config = on_config.get('push', {})
        branches = push_config.get('branches', [])

        self.assertIsInstance(
            branches,
            list,
            "push branches must be a list"
        )
        self.assertGreaterEqual(
            len(branches),
            2,
            "push branches list must contain at least 2 entries (master and release/**)"
        )


class TestRegressionWorkflowBranchConfigurationRawParsing(unittest.TestCase):
    """
    Additional tests that parse the YAML file as raw text to catch
    formatting issues that semantic parsing might miss.
    """

    def setUp(self):
        """Load the raw workflow file content."""
        self.workflow_path = get_workflow_path()
        self.assertIsNotNone(
            self.workflow_path,
            "Could not find .github/workflows/regression.yml"
        )
        with open(self.workflow_path, 'r') as f:
            self.content = f.read()

    def test_release_branch_pattern_present_in_workflow(self):
        """
        Bug #2194: The workflow file must contain 'release/**' pattern.
        This test fails on buggy code (no release/** present) and 
        passes on fixed code.
        """
        self.assertIn(
            'release/**',
            self.content,
            "Workflow file must contain 'release/**' branch pattern "
            "(fix for GitHub Issue #2194)"
        )

    def test_release_branch_pattern_appears_multiple_times(self):
        """
        Both pull_request and push triggers should reference release/**,
        so it should appear at least twice in the file.
        """
        count = self.content.count('release/**')
        self.assertGreaterEqual(
            count,
            2,
            f"'release/**' should appear at least twice in workflow "
            f"(once for pull_request, once for push), but found {count} occurrences"
        )


if __name__ == '__main__':
    unittest.main()
