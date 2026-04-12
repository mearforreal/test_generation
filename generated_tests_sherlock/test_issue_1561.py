# tests/test_code_of_conduct.py

import os
import pytest


def get_code_of_conduct_path():
    """Find the CODE_OF_CONDUCT.md file relative to this test file."""
    # Try to find it from the repo root
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # Go up directories to find the file
    search_dir = current_dir
    for _ in range(5):
        candidate = os.path.join(search_dir, 'CODE_OF_CONDUCT.md')
        if os.path.exists(candidate):
            return candidate
        search_dir = os.path.dirname(search_dir)
    # Fallback: look relative to cwd
    candidate = os.path.join(os.getcwd(), 'CODE_OF_CONDUCT.md')
    if os.path.exists(candidate):
        return candidate
    return None


def read_code_of_conduct():
    path = get_code_of_conduct_path()
    if path is None:
        pytest.skip("CODE_OF_CONDUCT.md not found")
    with open(path, 'rb') as f:
        return f.read()


def test_code_of_conduct_ends_with_newline():
    """
    Regression test for issue #1561 / PR #1562:
    CODE_OF_CONDUCT.md was missing a trailing newline at the end of file.
    The fixed version adds a newline after the last line.
    This test FAILS on the buggy version (no trailing newline)
    and PASSES on the fixed version (has trailing newline).
    """
    content = read_code_of_conduct()
    assert content.endswith(b'\n'), (
        "CODE_OF_CONDUCT.md must end with a newline character. "
        "The file appears to be missing the trailing newline (fix from PR #1562)."
    )


def test_code_of_conduct_translations_link_followed_by_newline():
    """
    Regression test for issue #1561 / PR #1562:
    The [translations] link line at the end of CODE_OF_CONDUCT.md
    should be followed by a newline (i.e., the file should not end
    abruptly after the translations URL).
    """
    content = read_code_of_conduct().decode('utf-8', errors='replace')
    translations_line = '[translations]: https://www.contributor-covenant.org/translations'
    
    assert translations_line in content, (
        "Expected to find the translations link in CODE_OF_CONDUCT.md"
    )
    
    # Find the position of the translations line
    idx = content.find(translations_line)
    after_translations = content[idx + len(translations_line):]
    
    # After the translations line, there should be a newline
    assert after_translations.startswith('\n'), (
        "The translations link line in CODE_OF_CONDUCT.md should be followed "
        "by a newline character. The buggy version was missing 'No newline at end of file'."
    )


def test_code_of_conduct_not_missing_eof_newline():
    """
    Regression test for issue #1561 / PR #1562:
    Verifies that CODE_OF_CONDUCT.md does not have the 'No newline at end of file'
    condition ¡ª i.e., the raw bytes end with 0x0A (newline).
    """
    content = read_code_of_conduct()
    last_byte = content[-1:]
    assert last_byte == b'\n', (
        f"CODE_OF_CONDUCT.md last byte should be newline (0x0A), "
        f"but got {last_byte!r}. This indicates the missing newline bug from issue #1561."
    )
