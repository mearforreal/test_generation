# tests/test_readme_docker_hub.py

import os
import unittest


class TestReadmeDockerHubSection(unittest.TestCase):
    """Regression test for GitHub Issue #74 - Docker Hub image availability documentation."""

    def setUp(self):
        """Find and read the README.md file."""
        # Try to find README.md relative to this test file or in common locations
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        readme_path = os.path.join(base_dir, 'README.md')
        
        if not os.path.exists(readme_path):
            # Try current directory
            readme_path = 'README.md'
        
        if not os.path.exists(readme_path):
            self.fail(f"README.md not found at expected path: {readme_path}")
        
        with open(readme_path, 'r', encoding='utf-8') as f:
            self.readme_content = f.read()

    def test_docker_hub_image_reference_exists(self):
        """
        Test that README.md contains reference to the Docker Hub image 'theyahya/sherlock'.
        
        Bug: Issue #74 - The project was not available on Docker Hub and README
        did not document how to use the pre-built Docker Hub image.
        Fix: PR #84 added documentation for running sherlock via Docker Hub image.
        """
        self.assertIn(
            'theyahya/sherlock',
            self.readme_content,
            "README.md should contain reference to Docker Hub image 'theyahya/sherlock'"
        )

    def test_docker_hub_run_command_exists(self):
        """
        Test that README.md contains the docker run command using the Docker Hub image.
        
        Bug: Issue #74 - No instructions for running sherlock from Docker Hub image.
        Fix: PR #84 added 'docker run theyahya/sherlock user123' command to README.
        """
        self.assertIn(
            'docker run theyahya/sherlock user123',
            self.readme_content,
            "README.md should contain the command 'docker run theyahya/sherlock user123'"
        )

    def test_docker_hub_section_description_exists(self):
        """
        Test that README.md contains text describing Docker Hub usage as a simpler alternative.
        
        Bug: Issue #74 - README only documented building docker image locally.
        Fix: PR #84 added a section explaining users can simply use docker to run sherlock.
        """
        self.assertIn(
            'simply use docker to run',
            self.readme_content,
            "README.md should contain text about simply using docker to run sherlock"
        )

    def test_docker_hub_option_is_documented_after_docker_notes(self):
        """
        Test that the Docker Hub option appears in the Docker Notes section of README.
        
        Bug: Issue #74 - Docker Hub pre-built image was not mentioned anywhere.
        Fix: PR #84 added Docker Hub usage after the existing Docker Notes section.
        """
        docker_notes_pos = self.readme_content.find('## Docker Notes')
        docker_hub_pos = self.readme_content.find('theyahya/sherlock')
        
        self.assertGreater(
            docker_notes_pos,
            -1,
            "README.md should contain '## Docker Notes' section"
        )
        self.assertGreater(
            docker_hub_pos,
            -1,
            "README.md should contain 'theyahya/sherlock' Docker Hub reference"
        )
        self.assertGreater(
            docker_hub_pos,
            docker_notes_pos,
            "Docker Hub image reference should appear after the Docker Notes section"
        )


if __name__ == '__main__':
    unittest.main()
