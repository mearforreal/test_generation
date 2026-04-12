# Suggested file path: tests/test_dockerfile_workdir.py

"""
Regression test for GitHub Issue #643:
Missing WORKDIR line in Dockerfile before ENTRYPOINT.

The fix (PR #672) adds 'WORKDIR /opt/sherlock/sherlock' between
the pip install RUN command and the ENTRYPOINT instruction.
"""

import os
import re
import unittest


DOCKERFILE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Dockerfile')


class TestDockerfileWorkdir(unittest.TestCase):
    """Tests to verify the Dockerfile has the required WORKDIR instruction."""

    def setUp(self):
        """Read the Dockerfile content."""
        with open(DOCKERFILE_PATH, 'r') as f:
            self.dockerfile_content = f.read()
        self.lines = self.dockerfile_content.splitlines()

    def test_workdir_sherlock_present(self):
        """
        Regression test for Issue #643:
        Dockerfile must contain 'WORKDIR /opt/sherlock/sherlock'.
        This line was missing in the buggy version.
        """
        workdir_line = 'WORKDIR /opt/sherlock/sherlock'
        self.assertIn(
            workdir_line,
            self.dockerfile_content,
            f"Missing '{workdir_line}' in Dockerfile. "
            "This is required so that 'python sherlock.py' in ENTRYPOINT "
            "runs from the correct directory."
        )

    def test_workdir_sherlock_before_entrypoint(self):
        """
        Regression test for Issue #643:
        'WORKDIR /opt/sherlock/sherlock' must appear before the ENTRYPOINT instruction.
        In the buggy version, the WORKDIR line was missing entirely,
        and the ENTRYPOINT was the last meaningful instruction.
        """
        workdir_index = None
        entrypoint_index = None

        for i, line in enumerate(self.lines):
            stripped = line.strip()
            if stripped == 'WORKDIR /opt/sherlock/sherlock':
                workdir_index = i
            if stripped.startswith('ENTRYPOINT'):
                entrypoint_index = i

        self.assertIsNotNone(
            workdir_index,
            "WORKDIR /opt/sherlock/sherlock not found in Dockerfile."
        )
        self.assertIsNotNone(
            entrypoint_index,
            "ENTRYPOINT not found in Dockerfile."
        )
        self.assertLess(
            workdir_index,
            entrypoint_index,
            "WORKDIR /opt/sherlock/sherlock must appear before ENTRYPOINT in the Dockerfile."
        )

    def test_workdir_sherlock_after_pip_install(self):
        """
        Regression test for Issue #643:
        'WORKDIR /opt/sherlock/sherlock' must appear after the pip3 install RUN block
        and before the ENTRYPOINT.
        """
        # Find the line index of the last line of the pip install block
        pip_install_index = None
        for i, line in enumerate(self.lines):
            if 'pip3 install' in line or ('rm -rf /root/.cache/pip' in line):
                pip_install_index = i

        workdir_index = None
        for i, line in enumerate(self.lines):
            if line.strip() == 'WORKDIR /opt/sherlock/sherlock':
                workdir_index = i

        self.assertIsNotNone(
            pip_install_index,
            "Could not find pip3 install block in Dockerfile."
        )
        self.assertIsNotNone(
            workdir_index,
            "WORKDIR /opt/sherlock/sherlock not found in Dockerfile."
        )
        self.assertGreater(
            workdir_index,
            pip_install_index,
            "WORKDIR /opt/sherlock/sherlock must come after the pip3 install RUN block."
        )

    def test_entrypoint_uses_sherlock_py(self):
        """
        Verify the ENTRYPOINT is configured to run sherlock.py,
        which requires the correct WORKDIR to be set.
        """
        entrypoint_pattern = re.compile(
            r'ENTRYPOINT\s+\["python",\s*"sherlock\.py"\]'
        )
        self.assertTrue(
            entrypoint_pattern.search(self.dockerfile_content),
            'ENTRYPOINT ["python", "sherlock.py"] not found in Dockerfile.'
        )


class TestDockerComposeNoHardcodedImage(unittest.TestCase):
    """Tests to verify docker-compose.yml does not have the hardcoded image name."""

    def setUp(self):
        compose_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'docker-compose.yml'
        )
        if not os.path.exists(compose_path):
            self.skipTest("docker-compose.yml not found")
        with open(compose_path, 'r') as f:
            self.compose_content = f.read()

    def test_no_hardcoded_image_in_compose(self):
        """
        PR #672 also removed the hardcoded 'image: theyahya/sherlock' from
        docker-compose.yml since the image is built locally.
        """
        self.assertNotIn(
            'image: theyahya/sherlock',
            self.compose_content,
            "docker-compose.yml should not contain 'image: theyahya/sherlock'. "
            "The image is built locally via 'build: .'"
        )


if __name__ == '__main__':
    unittest.main()
