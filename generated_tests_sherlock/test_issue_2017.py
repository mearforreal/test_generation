# Suggested file path: tests/test_pyproject_toml.py

"""
Regression test for GitHub Issue #2017 / PR #2036
Tests that pyproject.toml exists and is properly configured for pip installation
with a 'sherlock' console script entry point.
"""

import os
import pytest


def get_project_root():
    """Get the project root directory (parent of tests/ or sherlock/)."""
    test_dir = os.path.dirname(os.path.abspath(__file__))
    # Try parent directory (project root)
    project_root = os.path.dirname(test_dir)
    return project_root


def get_pyproject_path():
    """Return path to pyproject.toml."""
    return os.path.join(get_project_root(), "pyproject.toml")


class TestPyprojectToml:
    """Tests verifying pyproject.toml exists and is correctly configured."""

    def test_pyproject_toml_exists(self):
        """
        Fail on buggy code: pyproject.toml does not exist.
        Pass on fixed code: pyproject.toml is present.
        """
        pyproject_path = get_pyproject_path()
        assert os.path.isfile(pyproject_path), (
            f"pyproject.toml not found at {pyproject_path}. "
            "The project must include pyproject.toml for pip installation support."
        )

    def test_pyproject_toml_has_build_system(self):
        """
        Fail on buggy code: pyproject.toml does not exist, so no build-system section.
        Pass on fixed code: pyproject.toml contains [build-system] section.
        """
        pyproject_path = get_pyproject_path()
        assert os.path.isfile(pyproject_path), "pyproject.toml not found"

        with open(pyproject_path, "r", encoding="utf-8") as f:
            content = f.read()

        assert "[build-system]" in content, (
            "pyproject.toml must contain a [build-system] section."
        )

    def test_pyproject_toml_has_sherlock_console_script(self):
        """
        Fail on buggy code: pyproject.toml does not exist, so no console_scripts entry.
        Pass on fixed code: pyproject.toml defines 'sherlock' as a console script entry point.
        """
        pyproject_path = get_pyproject_path()
        assert os.path.isfile(pyproject_path), "pyproject.toml not found"

        with open(pyproject_path, "r", encoding="utf-8") as f:
            content = f.read()

        assert "[project.scripts]" in content, (
            "pyproject.toml must contain a [project.scripts] section defining the 'sherlock' entry point."
        )
        assert "sherlock" in content, (
            "pyproject.toml must define the 'sherlock' console script entry point."
        )

    def test_pyproject_toml_sherlock_entry_point_format(self):
        """
        Fail on buggy code: pyproject.toml does not exist.
        Pass on fixed code: the sherlock entry point in pyproject.toml points to sherlock:main.
        """
        pyproject_path = get_pyproject_path()
        assert os.path.isfile(pyproject_path), "pyproject.toml not found"

        with open(pyproject_path, "r", encoding="utf-8") as f:
            content = f.read()

        # The entry point should map 'sherlock' command to 'sherlock:main'
        assert "sherlock" in content, (
            "pyproject.toml must define the 'sherlock' console script."
        )
        # Check that it maps to a callable (sherlock:main)
        assert "sherlock:main" in content or "sherlock.sherlock:main" in content, (
            "pyproject.toml must map the 'sherlock' script to 'sherlock:main' or 'sherlock.sherlock:main'."
        )

    def test_pyproject_toml_has_project_section(self):
        """
        Fail on buggy code: pyproject.toml does not exist.
        Pass on fixed code: pyproject.toml has a [project] section with name = 'sherlock'.
        """
        pyproject_path = get_pyproject_path()
        assert os.path.isfile(pyproject_path), "pyproject.toml not found"

        with open(pyproject_path, "r", encoding="utf-8") as f:
            content = f.read()

        assert "[project]" in content, (
            "pyproject.toml must contain a [project] section."
        )
        assert 'name = "sherlock"' in content or "name = 'sherlock'" in content, (
            "pyproject.toml must define name = \"sherlock\" in the [project] section."
        )

    def test_pyproject_toml_references_requirements(self):
        """
        Fail on buggy code: pyproject.toml does not exist so requirements.txt is not
        referenced for dynamic dependencies.
        Pass on fixed code: pyproject.toml references requirements.txt for dependencies.
        """
        pyproject_path = get_pyproject_path()
        assert os.path.isfile(pyproject_path), "pyproject.toml not found"

        with open(pyproject_path, "r", encoding="utf-8") as f:
            content = f.read()

        assert "requirements.txt" in content, (
            "pyproject.toml must reference requirements.txt for dynamic dependencies."
        )

    def test_pyproject_toml_uses_setuptools_backend(self):
        """
        Fail on buggy code: pyproject.toml does not exist.
        Pass on fixed code: pyproject.toml specifies setuptools as the build backend.
        """
        pyproject_path = get_pyproject_path()
        assert os.path.isfile(pyproject_path), "pyproject.toml not found"

        with open(pyproject_path, "r", encoding="utf-8") as f:
            content = f.read()

        assert "setuptools" in content, (
            "pyproject.toml must use setuptools as the build backend."
        )
        assert "setuptools.build_meta" in content, (
            "pyproject.toml must specify 'setuptools.build_meta' as build-backend."
        )


class TestDockerfileEntrypoint:
    """Tests verifying Dockerfile uses 'sherlock' as entrypoint (not 'python sherlock.py')."""

    def get_dockerfile_path(self):
        return os.path.join(get_project_root(), "Dockerfile")

    def test_dockerfile_uses_sherlock_entrypoint(self):
        """
        Fail on buggy code: Dockerfile ENTRYPOINT is ["python", "sherlock.py"].
        Pass on fixed code: Dockerfile ENTRYPOINT is ["sherlock"].
        """
        dockerfile_path = self.get_dockerfile_path()
        if not os.path.isfile(dockerfile_path):
            pytest.skip("Dockerfile not found, skipping Dockerfile entrypoint test.")

        with open(dockerfile_path, "r", encoding="utf-8") as f:
            content = f.read()

        assert 'ENTRYPOINT ["sherlock"]' in content, (
            'Dockerfile must use ENTRYPOINT ["sherlock"] instead of '
            'ENTRYPOINT ["python", "sherlock.py"].'
        )

    def test_dockerfile_does_not_use_python_sherlock_entrypoint(self):
        """
        Fail on buggy code: Dockerfile still uses 'python sherlock.py' as entrypoint.
        Pass on fixed code: Dockerfile uses 'sherlock' as entrypoint.
        """
        dockerfile_path = self.get_dockerfile_path()
        if not os.path.isfile(dockerfile_path):
            pytest.skip("Dockerfile not found, skipping Dockerfile entrypoint test.")

        with open(dockerfile_path, "r", encoding="utf-8") as f:
            content = f.read()

        assert 'ENTRYPOINT ["python", "sherlock.py"]' not in content, (
            'Dockerfile must NOT use ENTRYPOINT ["python", "sherlock.py"]. '
            'It should use ENTRYPOINT ["sherlock"] after package installation.'
        )

    def test_dockerfile_installs_package_not_requirements(self):
        """
        Fail on buggy code: Dockerfile uses 'pip3 install -r requirements.txt'.
        Pass on fixed code: Dockerfile uses 'pip3 install .' to install as a package.
        """
        dockerfile_path = self.get_dockerfile_path()
        if not os.path.isfile(dockerfile_path):
            pytest.skip("Dockerfile not found, skipping Dockerfile install test.")

        with open(dockerfile_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Fixed code should install the package with '.' not just requirements
        assert "pip3 install --no-cache-dir ." in content or "pip install --no-cache-dir ." in content, (
            "Dockerfile must install the package using 'pip3 install --no-cache-dir .' "
            "instead of 'pip3 install -r requirements.txt'."
        )
