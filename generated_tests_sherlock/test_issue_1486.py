# Suggested file path: tests/test_code_of_conduct.py

import os
import pytest

CODE_OF_CONDUCT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "CODE_OF_CONDUCT.md"
)


def read_code_of_conduct():
    with open(CODE_OF_CONDUCT_PATH, "r", encoding="utf-8") as f:
        return f.read()


def test_code_of_conduct_version_is_2_1():
    """Test that CODE_OF_CONDUCT.md references version 2.1, not 1.4."""
    content = read_code_of_conduct()
    assert "version 2.1" in content or "2/1/code_of_conduct" in content, (
        "CODE_OF_CONDUCT.md should reference Contributor Covenant version 2.1"
    )


def test_code_of_conduct_does_not_reference_version_1_4():
    """Test that CODE_OF_CONDUCT.md does not reference the outdated version 1.4."""
    content = read_code_of_conduct()
    assert "version 1.4" not in content, (
        "CODE_OF_CONDUCT.md should not reference the outdated version 1.4"
    )
    assert "1/4/code-of-conduct" not in content, (
        "CODE_OF_CONDUCT.md should not contain a link to version 1.4"
    )


def test_code_of_conduct_has_enforcement_responsibilities_section():
    """Test that CODE_OF_CONDUCT.md has 'Enforcement Responsibilities' section (v2.1 feature)."""
    content = read_code_of_conduct()
    assert "## Enforcement Responsibilities" in content, (
        "CODE_OF_CONDUCT.md should have an 'Enforcement Responsibilities' section (v2.1)"
    )


def test_code_of_conduct_does_not_have_our_responsibilities_section():
    """Test that CODE_OF_CONDUCT.md does not have the old 'Our Responsibilities' section (v1.4)."""
    content = read_code_of_conduct()
    assert "## Our Responsibilities" not in content, (
        "CODE_OF_CONDUCT.md should not have 'Our Responsibilities' section (belongs to v1.4)"
    )


def test_code_of_conduct_has_enforcement_guidelines_section():
    """Test that CODE_OF_CONDUCT.md has 'Enforcement Guidelines' section (v2.1 feature)."""
    content = read_code_of_conduct()
    assert "## Enforcement Guidelines" in content, (
        "CODE_OF_CONDUCT.md should have an 'Enforcement Guidelines' section (v2.1)"
    )


def test_code_of_conduct_has_community_impact_guidelines():
    """Test that CODE_OF_CONDUCT.md has Community Impact Guidelines (v2.1 feature)."""
    content = read_code_of_conduct()
    assert "Community Impact" in content, (
        "CODE_OF_CONDUCT.md should reference 'Community Impact' Guidelines (v2.1)"
    )


def test_code_of_conduct_has_v2_pledge_language():
    """Test that CODE_OF_CONDUCT.md uses v2.1 pledge language with 'members, contributors, and leaders'."""
    content = read_code_of_conduct()
    assert "members, contributors, and leaders" in content, (
        "CODE_OF_CONDUCT.md should use v2.1 pledge language referencing 'members, contributors, and leaders'"
    )


def test_code_of_conduct_does_not_have_v1_pledge_language():
    """Test that CODE_OF_CONDUCT.md does not use v1.4 pledge language."""
    content = read_code_of_conduct()
    assert "contributors and maintainers pledge to making participation" not in content, (
        "CODE_OF_CONDUCT.md should not use v1.4 pledge language about 'contributors and maintainers'"
    )


def test_code_of_conduct_includes_caste_and_color():
    """Test that CODE_OF_CONDUCT.md includes 'caste' and 'color' in protected characteristics (v2.1)."""
    content = read_code_of_conduct()
    assert "caste" in content, (
        "CODE_OF_CONDUCT.md v2.1 should include 'caste' as a protected characteristic"
    )
    assert "color" in content, (
        "CODE_OF_CONDUCT.md v2.1 should include 'color' as a protected characteristic"
    )


def test_code_of_conduct_has_four_enforcement_levels():
    """Test that CODE_OF_CONDUCT.md has the four enforcement levels from v2.1."""
    content = read_code_of_conduct()
    assert "### 1. Correction" in content, (
        "CODE_OF_CONDUCT.md should have '### 1. Correction' enforcement level"
    )
    assert "### 2. Warning" in content, (
        "CODE_OF_CONDUCT.md should have '### 2. Warning' enforcement level"
    )
    assert "### 3. Temporary Ban" in content, (
        "CODE_OF_CONDUCT.md should have '### 3. Temporary Ban' enforcement level"
    )
    assert "### 4. Permanent Ban" in content, (
        "CODE_OF_CONDUCT.md should have '### 4. Permanent Ban' enforcement level"
    )


def test_code_of_conduct_references_contributor_covenant_v2_1_url():
    """Test that CODE_OF_CONDUCT.md links to v2.1 URL of Contributor Covenant."""
    content = read_code_of_conduct()
    assert "https://www.contributor-covenant.org/version/2/1/code_of_conduct.html" in content, (
        "CODE_OF_CONDUCT.md should link to the v2.1 URL of Contributor Covenant"
    )
