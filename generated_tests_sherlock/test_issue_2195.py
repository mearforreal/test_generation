# Suggested file path: tests/test_dockerfile.py

"""
Regression test for GitHub Issue #2195:
Dockerfile reliant upon requirements.txt and local build.

Tests that the Dockerfile:
1. Does NOT depend on requirements.txt (uses PyPI instead)
2. Uses sherlock-project PyPI package installation
3. Uses python:3.12 base image (not 3.11)
4. Has correct WORKDIR set to /sherlock (not /opt/sherlock)
5. Does NOT copy local source files (COPY . /opt/sherlock/)
6. Contains VERSION_TAG arg for PyPI install
7. Contains SHERLOCK_ENV environment variable
8. Has additional labels (name, version, website)
"""

import os
import re
import pytest


DOCKERFILE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Dockerfile")


def read_dockerfile():
    with open(DOCKERFILE_PATH, "r") as f:
        return f.read()


class TestDockerfileNotReliantOnRequirementsTxt:
    """Tests that Dockerfile does not depend on requirements.txt (Issue #2195)."""

    def test_dockerfile_exists(self):
        """Dockerfile must exist."""
        assert os.path.exists(DOCKERFILE_PATH), f"Dockerfile not found at {DOCKERFILE_PATH}"

    def test_no_copy_requirements_txt(self):
        """
        Buggy Dockerfile copies requirements.txt; fixed version should not.
        FAIL on buggy: COPY requirements.txt /opt/sherlock/ is present
        PASS on fixed: no COPY requirements.txt line
        """
        content = read_dockerfile()
        assert "requirements.txt" not in content, (
            "Dockerfile should not depend on requirements.txt. "
            "It should install from PyPI instead."
        )

    def test_installs_from_pypi_not_local_build(self):
        """
        Buggy Dockerfile builds from source using local files;
        fixed version installs sherlock-project from PyPI.
        FAIL on buggy: pip3 install . -f /wheels (local build)
        PASS on fixed: pip3 install sherlock-project
        """
        content = read_dockerfile()
        assert "sherlock-project" in content, (
            "Dockerfile should install sherlock-project from PyPI "
            "(pip3 install sherlock-project), not build from source."
        )

    def test_no_local_source_copy(self):
        """
        Buggy Dockerfile copies local source with 'COPY . /opt/sherlock/';
        fixed version does not copy local source files.
        FAIL on buggy: COPY . /opt/sherlock/ is present
        PASS on fixed: no such COPY instruction
        """
        content = read_dockerfile()
        # Match pattern: COPY . <some_path>
        assert not re.search(r"COPY\s+\.\s+/", content), (
            "Dockerfile should not copy local source files (COPY . /...). "
            "It should use PyPI package instead."
        )

    def test_no_wheels_workdir(self):
        """
        Buggy Dockerfile uses WORKDIR /wheels for build stage;
        fixed version uses WORKDIR /sherlock.
        FAIL on buggy: WORKDIR /wheels is present
        PASS on fixed: no WORKDIR /wheels
        """
        content = read_dockerfile()
        assert "WORKDIR /wheels" not in content, (
            "Dockerfile should not use WORKDIR /wheels. "
            "Fixed version uses WORKDIR /sherlock."
        )

    def test_no_build_essential_dependency(self):
        """
        Buggy Dockerfile installs build-essential to compile packages;
        fixed version doesn't need it since it uses pre-built PyPI packages.
        FAIL on buggy: apt-get install -y build-essential is present
        PASS on fixed: no build-essential
        """
        content = read_dockerfile()
        assert "build-essential" not in content, (
            "Dockerfile should not install build-essential. "
            "PyPI installation doesn't require compilation."
        )

    def test_uses_python_312_not_311(self):
        """
        Buggy Dockerfile uses python:3.11-slim-bullseye;
        fixed version uses python:3.12-slim-bullseye.
        FAIL on buggy: python:3.11 is used
        PASS on fixed: python:3.12 is used
        """
        content = read_dockerfile()
        assert "python:3.11" not in content, (
            "Dockerfile should not use python:3.11. "
            "Fixed version uses python:3.12."
        )
        assert "python:3.12" in content, (
            "Dockerfile should use python:3.12-slim-bullseye."
        )

    def test_workdir_is_sherlock_not_opt_sherlock(self):
        """
        Buggy Dockerfile uses WORKDIR /opt/sherlock;
        fixed version uses WORKDIR /sherlock.
        FAIL on buggy: /opt/sherlock workdir is present
        PASS on fixed: /sherlock workdir is used
        """
        content = read_dockerfile()
        assert "/opt/sherlock" not in content, (
            "Dockerfile should not use /opt/sherlock directory. "
            "Fixed version uses /sherlock."
        )
        assert "WORKDIR /sherlock" in content, (
            "Dockerfile should use WORKDIR /sherlock."
        )

    def test_has_version_tag_arg(self):
        """
        Buggy Dockerfile doesn't have VERSION_TAG ARG;
        fixed version uses VERSION_TAG for PyPI installation.
        FAIL on buggy: no VERSION_TAG arg
        PASS on fixed: VERSION_TAG arg is present
        """
        content = read_dockerfile()
        assert "VERSION_TAG" in content, (
            "Dockerfile should have VERSION_TAG ARG for specifying "
            "which version to install from PyPI."
        )

    def test_has_sherlock_env_environment_variable(self):
        """
        Buggy Dockerfile doesn't set SHERLOCK_ENV;
        fixed version sets ENV SHERLOCK_ENV=docker.
        FAIL on buggy: no SHERLOCK_ENV
        PASS on fixed: ENV SHERLOCK_ENV=docker is present
        """
        content = read_dockerfile()
        assert "SHERLOCK_ENV" in content, (
            "Dockerfile should set ENV SHERLOCK_ENV=docker."
        )

    def test_has_additional_labels(self):
        """
        Buggy Dockerfile only has vcs-ref and vcs-url labels;
        fixed version adds name, version, and website labels.
        FAIL on buggy: missing additional labels
        PASS on fixed: all labels present
        """
        content = read_dockerfile()
        assert "org.label-schema.name" in content, (
            "Dockerfile should have org.label-schema.name label."
        )
        assert "org.label-schema.version" in content, (
            "Dockerfile should have org.label-schema.version label."
        )
        assert "website" in content, (
            "Dockerfile should have website label."
        )

    def test_no_pip_wheel_command(self):
        """
        Buggy Dockerfile uses 'pip3 wheel' to build wheels from requirements.txt;
        fixed version does not use pip wheel.
        FAIL on buggy: pip3 wheel command is present
        PASS on fixed: no pip wheel command
        """
        content = read_dockerfile()
        assert "pip3 wheel" not in content, (
            "Dockerfile should not use 'pip3 wheel' to build from requirements.txt. "
            "It should install directly from PyPI."
        )

    def test_pypi_install_command_format(self):
        """
        Fixed Dockerfile should install sherlock-project from PyPI.
        FAIL on buggy: no sherlock-project install command
        PASS on fixed: pip3 install --no-cache-dir sherlock-project is present
        """
        content = read_dockerfile()
        assert re.search(r"pip3\s+install.*sherlock-project", content), (
            "Dockerfile should contain 'pip3 install ... sherlock-project' command."
        )
