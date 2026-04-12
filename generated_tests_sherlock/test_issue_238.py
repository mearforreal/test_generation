# Suggested file path: tests/test_docker_config.py

import os
import re
import pytest


DOCKERFILE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Dockerfile')
DOCKERIGNORE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.dockerignore')
README_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'README.md')


def read_file(path):
    with open(path, 'r') as f:
        return f.read()


class TestDockerignore:
    """Tests for .dockerignore improvements (Issue #238)"""

    def test_dockerignore_excludes_screenshot_directory(self):
        """Fixed .dockerignore should exclude screenshot/ directory to improve caching"""
        content = read_file(DOCKERIGNORE_PATH)
        assert 'screenshot/' in content, \
            "'.dockerignore' should contain 'screenshot/' to prevent unnecessary cache busting"

    def test_dockerignore_excludes_tests_directory(self):
        """Fixed .dockerignore should exclude tests/ directory to improve caching"""
        content = read_file(DOCKERIGNORE_PATH)
        assert 'tests/' in content, \
            "'.dockerignore' should contain 'tests/' to prevent unnecessary cache busting"


class TestDockerfile:
    """Tests for Dockerfile improvements (Issue #238)"""

    def test_dockerfile_workdir_set_before_run_in_build_stage(self):
        """Fixed Dockerfile should set WORKDIR before RUN apk in build stage for better caching"""
        content = read_file(DOCKERFILE_PATH)
        lines = content.splitlines()
        
        workdir_line = None
        run_apk_line = None
        
        for i, line in enumerate(lines):
            if 'WORKDIR /wheels' in line and workdir_line is None:
                workdir_line = i
            if 'apk' in line and 'add' in line and run_apk_line is None:
                run_apk_line = i
        
        assert workdir_line is not None, "Dockerfile should have 'WORKDIR /wheels'"
        assert run_apk_line is not None, "Dockerfile should have 'apk add' command"
        assert workdir_line < run_apk_line, \
            "WORKDIR /wheels should come before RUN apk add in build stage for better layer caching"

    def test_dockerfile_workdir_before_copy_in_final_stage(self):
        """Fixed Dockerfile should set WORKDIR before COPY in final stage"""
        content = read_file(DOCKERFILE_PATH)
        
        # Find the second FROM (final stage)
        from_indices = [i for i, line in enumerate(content.splitlines()) if line.startswith('FROM ')]
        assert len(from_indices) >= 2, "Dockerfile should have at least 2 FROM statements (multi-stage build)"
        
        final_stage_start = from_indices[1]
        lines = content.splitlines()
        final_stage_lines = lines[final_stage_start:]
        
        workdir_pos = None
        copy_pos = None
        
        for i, line in enumerate(final_stage_lines):
            if line.startswith('WORKDIR') and workdir_pos is None:
                workdir_pos = i
            if line.startswith('COPY') and copy_pos is None:
                copy_pos = i
        
        assert workdir_pos is not None, "Final stage should have WORKDIR directive"
        assert copy_pos is not None, "Final stage should have COPY directive"
        assert workdir_pos < copy_pos, \
            "WORKDIR should come before COPY in final stage for better layer caching"

    def test_dockerfile_arg_and_label_before_copy_in_final_stage(self):
        """Fixed Dockerfile should place ARG/LABEL before COPY in final stage for better caching"""
        content = read_file(DOCKERFILE_PATH)
        
        from_indices = [i for i, line in enumerate(content.splitlines()) if line.startswith('FROM ')]
        assert len(from_indices) >= 2, "Dockerfile should have at least 2 FROM statements"
        
        final_stage_start = from_indices[1]
        lines = content.splitlines()
        final_stage_lines = lines[final_stage_start:]
        
        arg_pos = None
        copy_from_build_pos = None
        
        for i, line in enumerate(final_stage_lines):
            if line.startswith('ARG') and arg_pos is None:
                arg_pos = i
            if line.startswith('COPY --from=build') and copy_from_build_pos is None:
                copy_from_build_pos = i
        
        assert arg_pos is not None, "Final stage should have ARG directive"
        assert copy_from_build_pos is not None, "Final stage should have COPY --from=build directive"
        assert arg_pos < copy_from_build_pos, \
            "ARG should come before COPY --from=build in final stage for better layer caching"

    def test_dockerfile_uses_apk_update(self):
        """Fixed Dockerfile should use apk update for better package management"""
        content = read_file(DOCKERFILE_PATH)
        assert 'apk update' in content, \
            "Dockerfile should use 'apk update' before 'apk add' in build stage"

    def test_dockerfile_build_stage_has_workdir_wheels(self):
        """Fixed Dockerfile build stage should have WORKDIR /wheels"""
        content = read_file(DOCKERFILE_PATH)
        assert 'WORKDIR /wheels' in content, \
            "Dockerfile build stage should set WORKDIR to /wheels"


class TestReadme:
    """Tests for README.md docker documentation improvements (Issue #238)"""

    def test_readme_docker_run_includes_tty_flag(self):
        """Fixed README should include -t flag for colored output in docker run command"""
        content = read_file(README_PATH)
        # Check that docker run command includes -t flag
        assert 'docker run --rm -t mysherlock-image' in content, \
            "README should include '-t' flag in docker run command for colored output"

    def test_readme_mentions_tty_flag_explanation(self):
        """Fixed README should explain the -t flag for TTY/colored output"""
        content = read_file(README_PATH)
        assert '-t' in content and ('TTY' in content or 'tty' in content or 'pseudo-TTY' in content or 'colou' in content or 'color' in content), \
            "README should explain the -t flag for colored output"

    def test_readme_includes_volume_mount_example(self):
        """Fixed README should include volume mount example for extracting results"""
        content = read_file(README_PATH)
        assert '-v ' in content and 'results' in content, \
            "README should include volume mount (-v) example for accessing result files"

    def test_readme_no_longer_says_cannot_access_text_file(self):
        """Fixed README should not say text file can only exist in container"""
        content = read_file(README_PATH)
        assert 'One caveat is the text file that is created will only exist in the container' not in content, \
            "README should not contain the old caveat about text files only existing in the container"

    def test_readme_includes_output_flag_in_docker_example(self):
        """Fixed README should include -o output flag example in docker command"""
        content = read_file(README_PATH)
        assert '-o /opt/sherlock/results' in content, \
            "README should include -o flag example showing how to save results in docker"
