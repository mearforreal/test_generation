# suggested file path: tests/test_readme_banner_hyperlink.py

"""
Regression test for GitHub Issue #1529 / PR #1528:
The banner image in README.md should be wrapped in a hyperlink
pointing to https://sherlock-project.github.io/
"""

import os
import re
import pytest


README_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "README.md")


def get_readme_content():
    with open(README_PATH, "r", encoding="utf-8") as f:
        return f.read()


def test_banner_image_is_wrapped_in_hyperlink():
    """
    The banner image should be wrapped in an anchor tag linking to
    https://sherlock-project.github.io/ (fix for issue #1529).
    Fails on buggy code where the image is a bare <img> tag without a hyperlink.
    """
    content = get_readme_content()

    # The fixed version wraps the banner image in an anchor tag
    # Pattern: <a href="https://sherlock-project.github.io/" ...><img src="...banner..."/></a>
    banner_img_src = "https://user-images.githubusercontent.com/27065646/53551960-ae4dff80-3b3a-11e9-9075-cef786c69364.png"

    # Check that the banner image exists in the README
    assert banner_img_src in content, "Banner image src not found in README.md"

    # Check that the banner image is wrapped in an anchor tag pointing to the project website
    # The anchor should contain the href to sherlock-project.github.io
    anchor_pattern = re.compile(
        r'<a\s[^>]*href=["\']https://sherlock-project\.github\.io/["\'][^>]*>'
        r'\s*<img\s[^>]*src=["\']' + re.escape(banner_img_src) + r'["\'][^>]*/?\s*>\s*</a>',
        re.DOTALL
    )

    assert anchor_pattern.search(content), (
        "Banner image is not wrapped in a hyperlink to https://sherlock-project.github.io/. "
        "The image should be inside an <a href='https://sherlock-project.github.io/'> tag."
    )


def test_banner_image_not_bare_img_tag():
    """
    The banner image should NOT appear as a bare <img> tag without being
    wrapped in an anchor element (regression for issue #1529).
    """
    content = get_readme_content()

    banner_img_src = "https://user-images.githubusercontent.com/27065646/53551960-ae4dff80-3b3a-11e9-9075-cef786c69364.png"

    # Check that the image is not appearing as a bare img tag (not preceded by closing '>' of an anchor)
    # Look for the image src - check what precedes it in context
    # In buggy code: <img src="...banner..."/>  (bare, not inside <a>)
    # In fixed code: <a href="..."><img src="...banner..."/></a>

    # Find the position of the banner img tag
    img_pos = content.find(banner_img_src)
    assert img_pos != -1, "Banner image not found in README.md"

    # Get surrounding context (500 chars before the img src)
    context_start = max(0, img_pos - 200)
    context = content[context_start:img_pos + len(banner_img_src) + 50]

    # In the fixed version, an anchor href to sherlock-project.github.io should
    # appear before the img tag in the surrounding context
    assert "sherlock-project.github.io" in context, (
        "Banner image is not preceded by a hyperlink to sherlock-project.github.io. "
        "The banner should be a clickable link (issue #1529)."
    )


def test_banner_hyperlink_has_correct_href():
    """
    Verify the hyperlink wrapping the banner image points specifically to
    https://sherlock-project.github.io/ as implemented in the fix.
    """
    content = get_readme_content()

    # The fixed code uses: <a href="https://sherlock-project.github.io/" target="_blank">
    assert 'href="https://sherlock-project.github.io/"' in content or \
           "href='https://sherlock-project.github.io/'" in content, (
        "README.md does not contain a hyperlink with href to https://sherlock-project.github.io/. "
        "This link should wrap the banner image as per PR #1528."
    )
