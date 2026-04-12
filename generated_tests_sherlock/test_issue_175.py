# test/test_dockerfile_vcs_labels.py

"""
Regression test for GitHub Issue #175 / PR #201
Tests that the Dockerfile contains VCS labels and README contains microbadger badge.
These tests FAIL on the buggy code and PASS on the fixed code.
"""

import os
import unittest


def get_project_root():
    """Get the project root directory."""
    # Try to find the project root by looking for Dockerfile
    current = os.path.dirname(os.path.abspath(__file__))
    # Walk up to find the project root
    for _ in range(5):
        if os.path.exists(os.path.join(current, 'Dockerfile')):
            return current
        current = os.path.dirname(current)
    return os.path.dirname(os.path.abspath(__file__))


PROJECT_ROOT = get_project_root()
DOCKERFILE_PATH = os.path.join(PROJECT_ROOT, 'Dockerfile')
README_PATH = os.path.join(PROJECT_ROOT, 'README.md')


class TestDockerfileVCSLabels(unittest.TestCase):
    """Tests that the Dockerfile contains proper VCS label schema metadata."""

    def setUp(self):
        """Read the Dockerfile content."""
        self.assertTrue(
            os.path.exists(DOCKERFILE_PATH),
            f"Dockerfile not found at {DOCKERFILE_PATH}"
        )
        with open(DOCKERFILE_PATH, 'r') as f:
            self.dockerfile_content = f.read()

    def test_dockerfile_has_vcs_ref_build_arg(self):
        """
        Regression test for Issue #175 / PR #201:
        Dockerfile must declare ARG VCS_REF to allow labeling the image
        with the git revision, enabling identification of version mismatches.
        """
        self.assertIn(
            'ARG VCS_REF',
            self.dockerfile_content,
            "Dockerfile is missing 'ARG VCS_REF' build argument. "
            "This is required to label Docker images with git revision info "
            "to help identify version mismatches (Issue #175)."
        )

    def test_dockerfile_has_vcs_url_build_arg(self):
        """
        Regression test for Issue #175 / PR #201:
        Dockerfile must declare ARG VCS_URL for the repository URL label.
        """
        self.assertIn(
            'ARG VCS_URL',
            self.dockerfile_content,
            "Dockerfile is missing 'ARG VCS_URL' build argument. "
            "This is required to label Docker images with the VCS repository URL."
        )

    def test_dockerfile_has_vcs_ref_label(self):
        """
        Regression test for Issue #175 / PR #201:
        Dockerfile must include the org.label-schema.vcs-ref label
        to link the Docker image to the git commit.
        """
        self.assertIn(
            'org.label-schema.vcs-ref',
            self.dockerfile_content,
            "Dockerfile is missing 'org.label-schema.vcs-ref' label. "
            "This label is required to track which git revision the Docker "
            "image was built from (Issue #175)."
        )

    def test_dockerfile_has_vcs_url_label(self):
        """
        Regression test for Issue #175 / PR #201:
        Dockerfile must include the org.label-schema.vcs-url label
        to link the Docker image to the source repository.
        """
        self.assertIn(
            'org.label-schema.vcs-url',
            self.dockerfile_content,
            "Dockerfile is missing 'org.label-schema.vcs-url' label. "
            "This label is required to link the Docker image to its source repository."
        )

    def test_dockerfile_has_label_instruction(self):
        """
        Regression test for Issue #175 / PR #201:
        Dockerfile must contain a LABEL instruction for metadata.
        """
        self.assertIn(
            'LABEL',
            self.dockerfile_content,
            "Dockerfile is missing 'LABEL' instruction. "
            "Labels are required to track Docker image provenance (Issue #175)."
        )

    def test_dockerfile_vcs_url_points_to_sherlock_repo(self):
        """
        Regression test for Issue #175 / PR #201:
        The VCS_URL in Dockerfile must reference the sherlock-project GitHub repository.
        """
        self.assertIn(
            'https://github.com/sherlock-project/sherlock',
            self.dockerfile_content,
            "Dockerfile VCS_URL does not point to the sherlock-project GitHub repository."
        )

    def test_dockerfile_label_uses_vcs_ref_variable(self):
        """
        Regression test for Issue #175 / PR #201:
        The LABEL instruction must reference the $VCS_REF variable so that
        the build arg is actually used in the label.
        """
        self.assertIn(
            '$VCS_REF',
            self.dockerfile_content,
            "Dockerfile LABEL does not use '$VCS_REF' variable. "
            "The VCS_REF build argument must be passed to the label."
        )


class TestReadmeMicrobadger(unittest.TestCase):
    """Tests that the README contains the microbadger Docker image badge."""

    def setUp(self):
        """Read the README content."""
        self.assertTrue(
            os.path.exists(README_PATH),
            f"README.md not found at {README_PATH}"
        )
        with open(README_PATH, 'r') as f:
            self.readme_content = f.read()

    def test_readme_has_microbadger_badge(self):
        """
        Regression test for Issue #175 / PR #201:
        README must contain a microbadger badge link so users can view
        details of the latest Docker image and identify version mismatches.
        """
        self.assertIn(
            'microbadger.com/images/theyahya/sherlock',
            self.readme_content,
            "README.md is missing the microbadger Docker image badge. "
            "This badge helps users identify Docker image versions (Issue #175)."
        )

    def test_readme_has_microbadger_image_badge_src(self):
        """
        Regression test for Issue #175 / PR #201:
        README must contain the microbadger badge image source URL.
        """
        self.assertIn(
            'images.microbadger.com/badges/version/theyahya/sherlock.svg',
            self.readme_content,
            "README.md is missing the microbadger badge image src URL."
        )


if __name__ == '__main__':
    unittest.main()
