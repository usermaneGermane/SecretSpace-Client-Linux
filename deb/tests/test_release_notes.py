"""The release workflow publishes release-notes/<version>.md as the release's
text and refuses a tag without it, so the version's pull request must add it."""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "sourceFiles"))

import version  # noqa: E402


def test_the_current_version_has_release_notes():
    path = os.path.join(ROOT, "release-notes", f"{version.__version__}.md")
    assert os.path.isfile(path), f"add {os.path.relpath(path, ROOT)}"
    with open(path, encoding="utf-8") as f:
        assert f.read().strip(), f"{os.path.relpath(path, ROOT)} is empty"


def test_the_release_workflow_tag_pattern_takes_the_version():
    # The workflow's first step; a version.py it refused could never ship.
    with open(os.path.join(ROOT, ".github", "workflows", "release.yml"),
              encoding="utf-8") as f:
        pattern = re.search(r'=~ (\^v\S+\$) \]\]', f.read()).group(1)
    assert re.fullmatch(pattern, f"v{version.__version__}")
    version.file_version()  # and version.py's own check agrees
