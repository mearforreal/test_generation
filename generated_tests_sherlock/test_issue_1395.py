# Suggested file path: tests/test_dockerfile.py

"""
Regression test for GitHub Issue #1395: Docker run fails
Tests that the Dockerfile uses a non-Alpine base image (slim-bullseye)
which has the required shared libraries (libstdc++.so.6) for pandas.
"""

import os
import re
import pytest


DOCKERFILE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Dockerfile")


def read_dockerfile():
    with open(DOCKERFILE_PATH, "r") as f:
        return f.read()


def test_dockerfile_does_not_use_alpine_base_image():
    """
    Bug #1395: Using python:3.7-alpine as base image causes ImportError for pandas
    because libstdc++.so.6 is missing. The fix changes the base image to
    python:3.7-slim-bullseye which includes the required shared libraries.
    
    This test FAILS on buggy code (alpine) and PASSES on fixed code (slim-bullseye).
    """
    content = read_dockerfile()
    
    # The buggy version uses alpine images
    alpine_pattern = re.compile(r'FROM\s+python:.*alpine', re.MULTILINE)
    alpine_matches = alpine_pattern.findall(content)
    
    assert len(alpine_matches) == 0, (
        f"Dockerfile uses Alpine-based image(s): {alpine_matches}. "
        "Alpine is missing libstdc++.so.6 required by pandas (Issue #1395). "
        "Use a non-Alpine base image like python:3.7-slim-bullseye instead."
    )


def test_dockerfile_uses_bullseye_base_image():
    """
    Bug #1395: The fix uses python:3.7-slim-bullseye as base image.
    This test verifies the correct base image is used.
    
    This test FAILS on buggy code (alpine) and PASSES on fixed code (slim-bullseye).
    """
    content = read_dockerfile()
    
    # The fixed version uses bullseye images
    bullseye_pattern = re.compile(r'FROM\s+python:.*bullseye', re.MULTILINE)
    bullseye_matches = bullseye_pattern.findall(content)
    
    assert len(bullseye_matches) >= 1, (
        "Dockerfile does not use bullseye-based image. "
        "The fix for Issue #1395 requires using python:3.7-slim-bullseye "
        "to provide the necessary shared libraries for pandas."
    )


def test_dockerfile_build_stage_does_not_use_alpine():
    """
    Bug #1395: The build stage also used Alpine, causing missing library issues.
    The fix changes both stages to use slim-bullseye.
    
    This test FAILS on buggy code (alpine) and PASSES on fixed code (slim-bullseye).
    """
    content = read_dockerfile()
    
    # Find all FROM statements
    from_pattern = re.compile(r'^FROM\s+(\S+)', re.MULTILINE)
    from_statements = from_pattern.findall(content)
    
    assert len(from_statements) >= 1, "Dockerfile should have at least one FROM statement"
    
    for base_image in from_statements:
        # Strip the "as <name>" part if present
        image_name = base_image.split()[0] if ' ' in base_image else base_image
        assert 'alpine' not in image_name.lower(), (
            f"FROM statement uses Alpine image '{image_name}'. "
            "Alpine is missing libstdc++.so.6 required by pandas (Issue #1395). "
            "All stages must use non-Alpine base images."
        )


def test_dockerfile_uses_apt_not_apk():
    """
    Bug #1395: The buggy version uses apk (Alpine package manager).
    The fixed version uses apt-get (Debian/Ubuntu package manager).
    
    This test FAILS on buggy code (apk) and PASSES on fixed code (apt-get).
    """
    content = read_dockerfile()
    
    # The buggy version uses apk add
    apk_pattern = re.compile(r'\bapk\s+add\b', re.MULTILINE)
    apk_matches = apk_pattern.findall(content)
    
    assert len(apk_matches) == 0, (
        f"Dockerfile uses 'apk add' ({len(apk_matches)} occurrence(s)), "
        "which is the Alpine package manager. The fix for Issue #1395 "
        "requires switching to a Debian-based image using 'apt-get'."
    )


def test_dockerfile_uses_pip_no_cache_dir():
    """
    The fixed Dockerfile uses --no-cache-dir flag for pip3 install,
    which is a best practice and part of the fix.
    
    This test FAILS on buggy code and PASSES on fixed code.
    """
    content = read_dockerfile()
    
    # The fixed version uses --no-cache-dir
    assert '--no-cache-dir' in content, (
        "Dockerfile pip3 install should use --no-cache-dir flag. "
        "This is part of the fix for Issue #1395 which updates the Dockerfile."
    )


def test_dockerfile_build_stage_uses_apt_get():
    """
    Bug #1395: The build stage should use apt-get for Debian/Ubuntu package management.
    The buggy version uses apk for Alpine.
    
    This test FAILS on buggy code and PASSES on fixed code.
    """
    content = read_dockerfile()
    
    # The fixed version uses apt-get
    apt_pattern = re.compile(r'apt-get\s+update', re.MULTILINE)
    apt_matches = apt_pattern.findall(content)
    
    assert len(apt_matches) >= 1, (
        "Dockerfile should use 'apt-get update' for package management. "
        "The fix for Issue #1395 switches from Alpine (apk) to Debian (apt-get)."
    )
