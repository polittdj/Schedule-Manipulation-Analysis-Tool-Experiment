"""Who changed the instruments of the LODESTAR 2.3 build? (ADR-0546 — written by stage S0b.)

The contract's rule ("The lead's changes to the stage plan"): the five INSTRUMENT files are
written by role O — the stages S0a, S0b, S0c, S0-fix and S5b1, and any arbiter. A BUILDER
deletes a skip line in them and NOTHING else. This script reads the commit history and names
every commit that broke that:

    a commit in ``<from>..<to>`` (default ``d70eb7d8..HEAD``) that changes an instrument file
    and is not an O stage's — its subject does not begin ``LODESTAR 2.3 S0a:``, ``S0b:``,
    ``S0c:``, ``S0-fix:``, ``S5b1:`` or ``<anything>-arbiter:``, nor
    ``LODESTAR 2.3 LEAD-checkpoint(<one of those>):`` — UNLESS all it does to those files is
    DELETE lines that contain the word ``skip``.

It judges COMMITS, never the working tree (the lead may commit a running stage's edits as a
LEAD-checkpoint, so "who changed what" is a fact of the commit range). A merge commit is
judged by what it changes against EVERY parent: taking one side whole is not a change of its
own; anything else in an instrument file is.

Usage:  python docs/STATE/lodestar-2.3-build/check_instruments.py [--from REV] [--to REV]
Exit:   0 nothing broken · 1 at least one commit named · 2 the range cannot be read
Standard library and ``git`` only. Deleted at close-out with this directory.
"""

from __future__ import annotations

import argparse
import re
import subprocess  # nosec B404 - git, with a fixed argument list
import sys
from pathlib import Path

INSTRUMENTS: tuple[str, ...] = (
    "tests/reports/page_space_oracle.py",
    "tests/reports/deck_oracle.py",
    "tests/reports/test_onepager_page_space.py",
    "tests/reports/test_onepager_deck.py",
    "tests/reports/page_space_population.py",
)
BASE = "d70eb7d8"
#: The O stages by name, and any arbiter.
_O = r"(?:S0a|S0b|S0c|S0-fix|S5b1|[\w.+-]*-arbiter)"
O_SUBJECT = re.compile(rf"^LODESTAR 2\.3 (?:{_O}:|LEAD-checkpoint\({_O}\):)")


def git(repo: Path, *args: str) -> str:
    done = subprocess.run(  # nosec B603 B607 - git, no shell, arguments built here
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=False
    )
    if done.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {done.stderr.strip()}")
    return done.stdout


def is_o_stage(subject: str) -> bool:
    """Whether a commit subject is an O stage's, an arbiter's, or the lead's checkpoint of one."""
    return O_SUBJECT.match(subject) is not None


def blob(repo: Path, rev: str, path: str) -> str | None:
    """The blob id of ``path`` in the commit or tree ``rev`` (``None``: it is not there)."""
    out = git(repo, "ls-tree", rev, "--", path).split()
    return out[2] if len(out) >= 3 else None


def auto_merge(repo: Path, parents: list[str]) -> str | None:
    """The tree git's own merge of two parents gives (conflicts left marked) — what a merge
    commit holds when the merger added nothing. ``None``: not a two-parent merge git can redo."""
    if len(parents) != 2:
        return None
    done = subprocess.run(  # nosec B603 B607 - git, no shell, arguments built here
        ["git", "-C", str(repo), "merge-tree", "--write-tree", *parents],
        capture_output=True,
        text=True,
        check=False,
    )
    lines = done.stdout.split()
    return lines[0] if done.returncode in (0, 1) and lines else None


def offences(repo: Path, before: str | None, after: str | None) -> list[str]:
    """What turns the blob ``before`` into the blob ``after`` that is NOT the deletion of a
    line containing ``skip`` — ``[]`` when that is all there is."""
    if before == after:
        return []
    if before is None:
        return ["the file is ADDED"]
    if after is None:
        return ["the file is DELETED"]
    diff = git(repo, "diff", "--no-color", "--no-ext-diff", "-U0", before, after)
    out = []
    in_hunk = False  # a header line is one BEFORE the first hunk: "--- a/x" is not a deletion
    for line in diff.splitlines():
        if line.startswith("diff "):
            in_hunk = False
        elif line.startswith("@@"):
            in_hunk = True
        elif not in_hunk:
            continue
        elif line.startswith("+"):
            out.append(f"adds      {line[1:].strip()[:100]!r}")
        elif line.startswith("-") and "skip" not in line[1:]:
            out.append(f"deletes   {line[1:].strip()[:100]!r} (no skip line)")
    return out


def check(repo: Path, start: str, end: str) -> tuple[list[str], int, int]:
    """``(violations, commits read, commits that change an instrument)`` for ``start..end``."""
    git(repo, "merge-base", "--is-ancestor", start, end)
    violations: list[str] = []
    touching = 0
    commits = git(repo, "rev-list", "--reverse", f"{start}..{end}").split()
    for commit in commits:
        subject = git(repo, "show", "-s", "--format=%s", commit).strip()
        parents = git(repo, "show", "-s", "--format=%P", commit).split()
        merged = auto_merge(repo, parents)
        found: dict[str, list[str]] = {}
        for path in INSTRUMENTS:
            here = blob(repo, commit, path)
            sides = [blob(repo, parent, path) for parent in parents]
            if here in sides and parents:
                continue  # unchanged — or, on a merge, one parent's side taken whole
            base = sides[0] if parents else None
            if merged is not None:  # a merge: only what the merger added to git's own merge
                base = blob(repo, merged, path)
            if parents and here == base:
                continue
            found[path] = offences(repo, base, here)
        if not found:
            continue
        touching += 1
        if is_o_stage(subject):
            continue
        for path, lines in found.items():
            if not lines:
                continue  # skip lines deleted, nothing else: what a builder may do
            head = f"{commit[:8]}  {subject!r}\n    changes {path} and is not an O stage:"
            more = [] if len(lines) <= 6 else [f"... and {len(lines) - 6} more line(s)"]
            violations.append("\n      ".join([head, *lines[:6], *more]))
    return violations, len(commits), touching


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument(
        "--from", dest="start", default=BASE, help="the commit BEFORE the first one read"
    )
    ap.add_argument("--to", dest="end", default="HEAD")
    ap.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent)
    args = ap.parse_args(argv)
    try:
        repo = Path(git(args.repo, "rev-parse", "--show-toplevel").strip())
        violations, read, touching = check(repo, args.start, args.end)
    except RuntimeError as failed:
        print(f"check_instruments: {failed}", file=sys.stderr)
        return 2
    span = f"{args.start}..{args.end}"
    if violations:
        print(
            f"check_instruments: {len(violations)} violation(s) in {span} ({read} commit(s) read)"
        )
        for text in violations:
            print(text)
        print("An instrument is changed by role O (S0a, S0b, S0c, S0-fix, S5b1, an arbiter).")
        print(
            "A builder deletes a skip line and nothing else; a rule it believes wrong is a DISPUTE."
        )
        return 1
    print(
        f"check_instruments: OK - {read} commit(s) in {span}, {touching} change an instrument:"
        " each an O stage's, or skip lines deleted and nothing else"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
