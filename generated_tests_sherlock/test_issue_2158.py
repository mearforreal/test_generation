# Suggested file path: tests/test_regression_workflow.py

"""
Regression test for GitHub Issue #2158:
Only run GitHub action if it is actually needed (path filters).

This test verifies that the regression workflow YAML file contains
the required 'paths' filters for both pull_request and push events,
so that the CI action only runs when code files are modified.
"""

import os
import pytest

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


WORKFLOW_FILE_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    '.github', 'workflows', 'regression.yml'
)

EXPECTED_PATHS = [
    '**/*.json',
    '**/*.py',
    '**/*.ini',
    '**/*.toml',
]


def get_workflow_content():
    """Read the regression workflow YAML file."""
    if not os.path.exists(WORKFLOW_FILE_PATH):
        pytest.skip(f"Workflow file not found at {WORKFLOW_FILE_PATH}")
    with open(WORKFLOW_FILE_PATH, 'r') as f:
        return f.read()


def get_workflow_data():
    """Parse the regression workflow YAML file."""
    content = get_workflow_content()
    if HAS_YAML:
        return yaml.safe_load(content)
    return None


class TestRegressionWorkflowPathFilters:
    """Tests that verify the regression workflow only runs when needed."""

    def test_workflow_file_exists(self):
        """Verify the regression workflow file exists."""
        assert os.path.exists(WORKFLOW_FILE_PATH), (
            f"Workflow file not found at {WORKFLOW_FILE_PATH}"
        )

    def test_pull_request_has_paths_filter(self):
        """
        Verify pull_request trigger has paths filter defined.
        
        Bug: The buggy code runs CI on ALL pull requests to master,
        even doc-only changes. The fix adds a 'paths' filter.
        """
        content = get_workflow_content()
        
        # The 'paths' keyword must appear in the file
        assert 'paths:' in content, (
            "Workflow file is missing 'paths:' filter. "
            "Without path filters, the CI runs even for doc-only changes "
            "(GitHub Issue #2158)."
        )

    def test_pull_request_trigger_has_paths_section(self):
        """
        Verify pull_request event trigger includes paths configuration.
        
        Bug: pull_request trigger lacked paths filter, causing CI to run
        unnecessarily on documentation-only changes.
        """
        if not HAS_YAML:
            pytest.skip("PyYAML not available, using string-based test instead")
        
        data = get_workflow_data()
        
        assert 'on' in data, "Workflow missing 'on' trigger configuration"
        
        on_config = data['on']
        assert 'pull_request' in on_config, "Workflow missing 'pull_request' trigger"
        
        pull_request_config = on_config['pull_request']
        assert pull_request_config is not None, "pull_request config is None"
        assert 'paths' in pull_request_config, (
            "pull_request trigger is missing 'paths' filter. "
            "This means CI runs for ALL pull requests including doc-only changes. "
            "Fix: add paths filter with '**/*.json', '**/*.py', '**/*.ini', '**/*.toml'"
        )

    def test_push_trigger_has_paths_section(self):
        """
        Verify push event trigger includes paths configuration.
        
        Bug: push trigger lacked paths filter, causing CI to run
        unnecessarily on documentation-only pushes.
        """
        if not HAS_YAML:
            pytest.skip("PyYAML not available, using string-based test instead")
        
        data = get_workflow_data()
        
        assert 'on' in data, "Workflow missing 'on' trigger configuration"
        
        on_config = data['on']
        assert 'push' in on_config, "Workflow missing 'push' trigger"
        
        push_config = on_config['push']
        assert push_config is not None, "push config is None"
        assert 'paths' in push_config, (
            "push trigger is missing 'paths' filter. "
            "This means CI runs for ALL pushes including doc-only changes. "
            "Fix: add paths filter with '**/*.json', '**/*.py', '**/*.ini', '**/*.toml'"
        )

    def test_pull_request_paths_include_python_files(self):
        """
        Verify pull_request paths filter includes Python files.
        """
        if not HAS_YAML:
            pytest.skip("PyYAML not available")
        
        data = get_workflow_data()
        on_config = data['on']
        pull_request_config = on_config.get('pull_request', {})
        
        if pull_request_config is None or 'paths' not in pull_request_config:
            pytest.fail(
                "pull_request trigger is missing 'paths' filter entirely. "
                "CI runs for ALL pull requests (Issue #2158)."
            )
        
        paths = pull_request_config['paths']
        assert '**/*.py' in paths, (
            f"pull_request paths filter {paths} does not include '**/*.py'. "
            "Python file changes should trigger CI."
        )

    def test_pull_request_paths_include_json_files(self):
        """
        Verify pull_request paths filter includes JSON files.
        """
        if not HAS_YAML:
            pytest.skip("PyYAML not available")
        
        data = get_workflow_data()
        on_config = data['on']
        pull_request_config = on_config.get('pull_request', {})
        
        if pull_request_config is None or 'paths' not in pull_request_config:
            pytest.fail(
                "pull_request trigger is missing 'paths' filter entirely."
            )
        
        paths = pull_request_config['paths']
        assert '**/*.json' in paths, (
            f"pull_request paths filter {paths} does not include '**/*.json'."
        )

    def test_pull_request_paths_include_ini_files(self):
        """
        Verify pull_request paths filter includes INI files.
        """
        if not HAS_YAML:
            pytest.skip("PyYAML not available")
        
        data = get_workflow_data()
        on_config = data['on']
        pull_request_config = on_config.get('pull_request', {})
        
        if pull_request_config is None or 'paths' not in pull_request_config:
            pytest.fail(
                "pull_request trigger is missing 'paths' filter entirely."
            )
        
        paths = pull_request_config['paths']
        assert '**/*.ini' in paths, (
            f"pull_request paths filter {paths} does not include '**/*.ini'."
        )

    def test_pull_request_paths_include_toml_files(self):
        """
        Verify pull_request paths filter includes TOML files.
        """
        if not HAS_YAML:
            pytest.skip("PyYAML not available")
        
        data = get_workflow_data()
        on_config = data['on']
        pull_request_config = on_config.get('pull_request', {})
        
        if pull_request_config is None or 'paths' not in pull_request_config:
            pytest.fail(
                "pull_request trigger is missing 'paths' filter entirely."
            )
        
        paths = pull_request_config['paths']
        assert '**/*.toml' in paths, (
            f"pull_request paths filter {paths} does not include '**/*.toml'."
        )

    def test_push_paths_include_all_expected_patterns(self):
        """
        Verify push paths filter includes all required file patterns.
        """
        if not HAS_YAML:
            pytest.skip("PyYAML not available")
        
        data = get_workflow_data()
        on_config = data['on']
        push_config = on_config.get('push', {})
        
        if push_config is None or 'paths' not in push_config:
            pytest.fail(
                "push trigger is missing 'paths' filter entirely. "
                "CI runs for ALL pushes (Issue #2158)."
            )
        
        paths = push_config['paths']
        for expected_path in EXPECTED_PATHS:
            assert expected_path in paths, (
                f"push paths filter {paths} does not include '{expected_path}'. "
                f"Expected all of: {EXPECTED_PATHS}"
            )

    def test_workflow_without_yaml_library_string_check(self):
        """
        Fallback test using string matching to verify paths filters exist.
        
        This test checks raw content to ensure 'paths:' configuration
        appears after both 'pull_request:' and 'push:' triggers.
        
        Bug: Without paths filters, CI unnecessarily runs on doc-only changes.
        """
        content = get_workflow_content()
        lines = content.splitlines()
        
        # Track positions
        pull_request_line = None
        push_line = None
        pull_request_has_paths = False
        push_has_paths = False
        
        in_pull_request = False
        in_push = False
        
        for i, line in enumerate(lines):
            stripped = line.strip()
            
            if stripped == 'pull_request:':
                pull_request_line = i
                in_pull_request = True
                in_push = False
            elif stripped == 'push:':
                push_line = i
                in_push = True
                in_pull_request = False
            elif stripped.startswith('paths:'):
                if in_pull_request:
                    pull_request_has_paths = True
                    in_pull_request = False
                elif in_push:
                    push_has_paths = True
                    in_push = False
            elif stripped and not stripped.startswith('-') and not stripped.startswith('branches'):
                # New section started, reset
                if stripped.endswith(':') and not stripped.startswith('paths'):
                    in_pull_request = False
                    in_push = False
        
        assert pull_request_line is not None, (
            "Could not find 'pull_request:' trigger in workflow file"
        )
        assert push_line is not None, (
            "Could not find 'push:' trigger in workflow file"
        )
        
        # Count occurrences of 'paths:' in the on: section
        paths_count = sum(1 for line in lines if 'paths:' in line and not line.startswith('#'))
        
        assert paths_count >= 2, (
            f"Expected at least 2 'paths:' entries (one for pull_request, one for push), "
            f"but found {paths_count}. "
            "Without path filters, CI runs unnecessarily on doc-only changes (Issue #2158)."
        )


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
