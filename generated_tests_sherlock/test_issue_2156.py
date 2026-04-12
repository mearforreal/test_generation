# tests/test_docs_install_regression.py
"""
Regression tests for GitHub Issue #2156:
"Installation from sources" - missing requirements.txt note in INSTALL.md

These tests verify that docs/INSTALL.md contains the necessary note about
requirements.txt not being required when installing from source with Poetry,
and that docs/README.md contains the updated installation options.
"""

import os
import pytest


REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
INSTALL_MD_PATH = os.path.join(REPO_ROOT, "docs", "INSTALL.md")
README_MD_PATH = os.path.join(REPO_ROOT, "docs", "README.md")


def read_file(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


class TestInstallMdRequirementsTxtNote:
    """Tests that INSTALL.md contains the note about requirements.txt and Poetry."""

    def test_install_md_contains_poetry_note(self):
        """INSTALL.md must mention that requirements.txt is no longer required due to Poetry."""
        content = read_file(INSTALL_MD_PATH)
        assert "Poetry" in content, (
            "INSTALL.md should mention Poetry as the reason requirements.txt is not needed"
        )

    def test_install_md_contains_requirements_txt_note(self):
        """INSTALL.md must explain that requirements.txt is not required."""
        content = read_file(INSTALL_MD_PATH)
        assert "no longer requires a `requirements.txt`" in content or \
               "no longer requires a requirements.txt" in content or \
               "requirements.txt` file" in content, (
            "INSTALL.md should contain a note about requirements.txt not being required"
        )

    def test_install_md_contains_pyproject_toml_reference(self):
        """INSTALL.md must mention pyproject.toml as the source of dependencies."""
        content = read_file(INSTALL_MD_PATH)
        assert "pyproject.toml" in content, (
            "INSTALL.md should mention pyproject.toml as where dependencies are specified"
        )

    def test_install_md_contains_poetry_export_command(self):
        """INSTALL.md must contain poetry export command for generating requirements.txt."""
        content = read_file(INSTALL_MD_PATH)
        assert "poetry export" in content, (
            "INSTALL.md should provide a 'poetry export' command to generate requirements.txt for users who need it"
        )

    def test_install_md_requirements_note_before_build_instructions(self):
        """The requirements.txt note must appear in the 'Build live package from source' section."""
        content = read_file(INSTALL_MD_PATH)
        build_section_marker = "### Build live package from source"
        run_section_marker = "### Run package from source"

        assert build_section_marker in content, (
            "INSTALL.md should have a 'Build live package from source' section"
        )

        build_section_start = content.index(build_section_marker)

        if run_section_marker in content:
            build_section_end = content.index(run_section_marker)
        else:
            build_section_end = len(content)

        build_section = content[build_section_start:build_section_end]

        assert "requirements.txt" in build_section, (
            "The 'Build live package from source' section must contain a note about requirements.txt"
        )

    def test_install_md_note_callout_format(self):
        """INSTALL.md must use a Note callout format for the requirements.txt information."""
        content = read_file(INSTALL_MD_PATH)
        # The fix uses > [!Note] callout format
        assert "[!Note]" in content or "[!NOTE]" in content, (
            "INSTALL.md should use a Note callout (> [!Note]) to highlight the requirements.txt information"
        )


class TestReadmeMdInstallOptions:
    """Tests that README.md contains updated installation options."""

    def test_readme_contains_debian_family(self):
        """README.md must contain Debian family installation option."""
        content = read_file(README_MD_PATH)
        assert "Debian" in content or "apt install sherlock" in content, (
            "README.md should contain Debian family installation option"
        )

    def test_readme_contains_blackarch(self):
        """README.md must contain BlackArch installation option."""
        content = read_file(README_MD_PATH)
        assert "BlackArch" in content or "pacman -S sherlock" in content, (
            "README.md should contain BlackArch installation option"
        )

    def test_readme_contains_community_supported_note(self):
        """README.md must clarify which packages are community supported vs maintained by project."""
        content = read_file(README_MD_PATH)
        # The fix adds: "PyPI and DockerHub images are mainaintenced by the Sherlock Project. Others are community supported."
        assert "community supported" in content.lower(), (
            "README.md should clarify which install methods are community supported"
        )

    def test_readme_homebrew_no_longer_only_community_note(self):
        """README.md should have updated the install table to include more options."""
        content = read_file(README_MD_PATH)
        # The fix adds Kali/Parrot/BlackArch entries to the table
        assert "pacman" in content or "BlackArch" in content, (
            "README.md install table should include BlackArch/pacman option"
        )

    def test_readme_apt_install_sherlock(self):
        """README.md must contain apt install command for Debian-based systems."""
        content = read_file(README_MD_PATH)
        assert "apt install sherlock" in content, (
            "README.md should include 'apt install sherlock' for Kali/Parrot/Debian users"
        )

    def test_readme_pacman_install_sherlock(self):
        """README.md must contain pacman install command for BlackArch."""
        content = read_file(README_MD_PATH)
        assert "pacman -S sherlock" in content, (
            "README.md should include 'pacman -S sherlock' for BlackArch users"
        )
