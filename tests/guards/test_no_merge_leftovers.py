"""No tracked path is a merge or patch leftover: nothing in ``git ls-files`` ends in ``.orig`` or
``.rej`` (ADR-0564, decision 9).

Why: ``git merge`` / ``patch`` leave ``<file>.orig`` and ``<file>.rej`` beside the file they
touched, and a broad ``git add`` commits them. One did land: a ``tests/web/…py.orig`` copy of a
test module was committed in a lead's own commit on the LODESTAR 2.5 branch and passed every
verify round, because nothing reads a file no one imports (rules audit 2026-12-08). This guard
reads the index, so it sees what was committed, not what happens to be on disk.

The population is ``git ls-files`` (tracked paths only: an untracked leftover in a working tree is
not this guard's business). Outside a git work tree the facts cannot be read, and the test skips,
as the other tracked-file guards in this repo do.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]

#: The suffixes ``git merge`` / ``git apply --reject`` / ``patch`` leave behind.
_LEFTOVER_SUFFIXES = (".orig", ".rej")


def _tracked(repo: Path) -> list[str]:
    """Every path ``git ls-files`` lists in ``repo`` (NUL-separated, so no name is mangled)."""
    if shutil.which("git") is None:
        pytest.skip("git is not available; tracked paths cannot be read")
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    proc = subprocess.run(
        ["git", "ls-files", "-z"], cwd=repo, capture_output=True, check=False, env=env
    )
    if proc.returncode != 0:
        pytest.skip("not a git work tree; tracked paths cannot be read")
    return [p for p in proc.stdout.decode("utf-8").split("\0") if p]


def _leftovers(paths: list[str]) -> list[str]:
    """The paths that end in a leftover suffix."""
    return sorted(p for p in paths if p.endswith(_LEFTOVER_SUFFIXES))


def test_no_tracked_path_is_a_merge_or_patch_leftover() -> None:
    tracked = _tracked(REPO)
    # Positive control: an empty or wrong population would pass vacuously.
    assert "CLAUDE.md" in tracked and len(tracked) > 100, f"implausible population: {len(tracked)}"
    found = _leftovers(tracked)
    assert not found, f"merge/patch leftovers are tracked — delete them with git rm: {found}"


def test_the_suffix_rule_catches_both_leftovers_and_nothing_else() -> None:
    """The rule's own teeth: both suffixes are caught at any depth, and a name that merely
    CONTAINS them (``origin.py``, ``a.orig.py``, ``reject.md``) is not."""
    paths = ["a.py", "origin.py", "a.orig.py", "reject.md", "x/y/z.py.orig", "w.rej", "v.py.rej"]
    assert _leftovers(paths) == ["v.py.rej", "w.rej", "x/y/z.py.orig"]
