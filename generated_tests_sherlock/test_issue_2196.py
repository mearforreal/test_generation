# Suggested file path: tests/test_dockerfile_and_workflow.py

"""
Regression tests for GitHub Issue #2196 / PR #2595:
- Docker build test added to CI workflow
- Dockerfile syntax fix (AS vs as for build stage)
"""

import os
import re
import pytest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOCKERFILE_PATH = os.path.join(REPO_ROOT, "Dockerfile")
WORKFLOW_PATH = os.path.join(REPO_ROOT, ".github", "workflows", "regression.yml")


class TestDockerfileSyntax:
    """Tests for Dockerfile syntax correctness."""

    def test_dockerfile_uses_uppercase_AS_for_build_stage(self):
        """
        Regression test: Dockerfile should use uppercase 'AS' for build stage alias.
        Using lowercase 'as' produces a syntax warning with newer Docker versions.
        Buggy code: 'FROM python:3.12-slim-bullseye as build'
        Fixed code:  'FROM python:3.12-slim-bullseye AS build'
        """
        assert os.path.isfile(DOCKERFILE_PATH), f"Dockerfile not found at {DOCKERFILE_PATH}"

        with open(DOCKERFILE_PATH, "r") as f:
            content = f.read()

        # Check that the FROM line uses uppercase AS, not lowercase as
        from_lines = [line for line in content.splitlines() if line.strip().upper().startswith("FROM")]

        for line in from_lines:
            if " as " in line:
                pytest.fail(
                    f"Dockerfile uses lowercase 'as' in FROM statement: '{line}'\n"
                    "Should use uppercase 'AS' instead."
                )

        # Positively assert that the build stage uses uppercase AS
        has_uppercase_as_build = any(
            re.search(r"FROM\s+\S+\s+AS\s+build", line, re.IGNORECASE)
            and "AS" in line  # must be uppercase AS
            for line in from_lines
        )

        # More specific check: ensure 'FROM ... AS build' (uppercase) is present
        assert re.search(
            r"FROM\s+python:3\.12-slim-bullseye\s+AS\s+build",
            content
        ), (
            "Expected 'FROM python:3.12-slim-bullseye AS build' (uppercase AS) "
            "in Dockerfile, but it was not found. "
            "Buggy code uses lowercase 'as' which triggers Docker syntax warnings."
        )

    def test_dockerfile_does_not_use_lowercase_as_for_build_stage(self):
        """
        Ensures the specific buggy pattern 'as build' (lowercase) is not present.
        """
        assert os.path.isfile(DOCKERFILE_PATH), f"Dockerfile not found at {DOCKERFILE_PATH}"

        with open(DOCKERFILE_PATH, "r") as f:
            content = f.read()

        # The buggy line was: FROM python:3.12-slim-bullseye as build
        buggy_pattern = r"FROM\s+python:3\.12-slim-bullseye\s+as\s+build"
        assert not re.search(buggy_pattern, content), (
            "Found buggy Dockerfile syntax: 'FROM python:3.12-slim-bullseye as build'\n"
            "Should be: 'FROM python:3.12-slim-bullseye AS build' (uppercase AS)"
        )


class TestCIWorkflowDockerJob:
    """Tests for CI workflow containing Docker build test job."""

    def test_workflow_contains_docker_build_test_job(self):
        """
        Regression test: regression.yml must contain a 'docker-build-test' job.
        Buggy code: no docker-build-test job present.
        Fixed code: docker-build-test job added.
        """
        assert os.path.isfile(WORKFLOW_PATH), f"Workflow file not found at {WORKFLOW_PATH}"

        with open(WORKFLOW_PATH, "r") as f:
            content = f.read()

        assert "docker-build-test:" in content, (
            "CI workflow regression.yml is missing the 'docker-build-test' job.\n"
            "This job was added to validate Docker image builds on push/merge to master."
        )

    def test_workflow_docker_job_builds_docker_image(self):
        """
        The docker-build-test job must include a docker build step.
        """
        assert os.path.isfile(WORKFLOW_PATH), f"Workflow file not found at {WORKFLOW_PATH}"

        with open(WORKFLOW_PATH, "r") as f:
            content = f.read()

        assert "docker build" in content, (
            "CI workflow does not contain a 'docker build' command in docker-build-test job."
        )

    def test_workflow_docker_job_tests_image_runs(self):
        """
        The docker-build-test job must include a step that runs the Docker image
        to verify it works correctly (e.g., with --version flag).
        """
        assert os.path.isfile(WORKFLOW_PATH), f"Workflow file not found at {WORKFLOW_PATH}"

        with open(WORKFLOW_PATH, "r") as f:
            content = f.read()

        assert "docker run" in content, (
            "CI workflow does not contain a 'docker run' command to test the built image."
        )

    def test_workflow_docker_job_extracts_version_from_pyproject(self):
        """
        The docker-build-test job must dynamically extract VERSION_TAG from pyproject.toml.
        """
        assert os.path.isfile(WORKFLOW_PATH), f"Workflow file not found at {WORKFLOW_PATH}"

        with open(WORKFLOW_PATH, "r") as f:
            content = f.read()

        assert "pyproject.toml" in content, (
            "CI workflow docker-build-test job does not reference pyproject.toml "
            "for dynamic version extraction."
        )
        assert "VERSION" in content or "version" in content, (
            "CI workflow docker-build-test job does not extract version tag."
        )

    def test_workflow_triggers_on_dockerfile_changes_pull_request(self):
        """
        Regression test: The workflow should trigger on Dockerfile changes for pull_request.
        Buggy code: 'Dockerfile' not in paths triggers for pull_request.
        Fixed code: 'Dockerfile' added to pull_request paths.
        """
        assert os.path.isfile(WORKFLOW_PATH), f"Workflow file not found at {WORKFLOW_PATH}"

        with open(WORKFLOW_PATH, "r") as f:
            content = f.read()

        # Count occurrences of 'Dockerfile' in paths sections
        dockerfile_occurrences = content.count("- 'Dockerfile'")

        assert dockerfile_occurrences >= 1, (
            "Workflow file does not include 'Dockerfile' in the paths trigger list.\n"
            "The workflow should trigger when Dockerfile changes are pushed/PRed."
        )

    def test_workflow_triggers_on_dockerfile_changes_push(self):
        """
        The workflow should trigger on Dockerfile changes for both pull_request and push events.
        Buggy code: 'Dockerfile' not in paths for either trigger.
        Fixed code: 'Dockerfile' added to both pull_request and push paths.
        """
        assert os.path.isfile(WORKFLOW_PATH), f"Workflow file not found at {WORKFLOW_PATH}"

        with open(WORKFLOW_PATH, "r") as f:
            content = f.read()

        # Should appear in both pull_request and push sections
        dockerfile_occurrences = content.count("- 'Dockerfile'")

        assert dockerfile_occurrences >= 2, (
            f"Expected 'Dockerfile' to appear at least twice in workflow paths "
            f"(once for pull_request, once for push), but found {dockerfile_occurrences} occurrence(s).\n"
            "Buggy code had 0 occurrences; fixed code has 2."
        )

    def test_workflow_docker_job_uses_version_tag_build_arg(self):
        """
        The docker build command must pass VERSION_TAG as a build argument.
        """
        assert os.path.isfile(WORKFLOW_PATH), f"Workflow file not found at {WORKFLOW_PATH}"

        with open(WORKFLOW_PATH, "r") as f:
            content = f.read()

        assert "VERSION_TAG" in content, (
            "CI workflow docker build step does not pass VERSION_TAG as a build argument."
        )

    def test_workflow_docker_job_uses_buildx(self):
        """
        The docker-build-test job should use Docker Buildx for building.
        """
        assert os.path.isfile(WORKFLOW_PATH), f"Workflow file not found at {WORKFLOW_PATH}"

        with open(WORKFLOW_PATH, "r") as f:
            content = f.read()

        assert "setup-buildx-action" in content or "docker/setup-buildx-action" in content, (
            "CI workflow docker-build-test job does not set up Docker Buildx."
        )
