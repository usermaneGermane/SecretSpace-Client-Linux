"""Nothing unseen gets into a build (SEC-87): the GitHub Actions of the
workflows are pinned by commit, as the bundled libraries are by hash."""

import os
import re

WORKFLOWS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), ".github", "workflows")


def test_every_action_is_pinned_by_its_commit():
    seen = 0
    for name in os.listdir(WORKFLOWS):
        with open(os.path.join(WORKFLOWS, name), encoding="utf-8") as f:
            for used in re.findall(r"uses:\s*(.*)", f.read()):
                seen += 1
                assert re.fullmatch(
                    r"[\w./-]+@[0-9a-f]{40} # v\d+\.\d+\.\d+", used), \
                    f"{name}: {used}"
    assert seen
