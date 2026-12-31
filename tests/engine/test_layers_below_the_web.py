"""The engine reads the model and nothing above it (ADR-0609).

CLAUDE.md draws the flow importer → ``Schedule`` model → engine → ``web``. Two engine modules
imported the importers all the same, for three small readers of dates and numbers: whoever loaded a
saved filter loaded every importer, and a change in one could reach a computed number the long way
round. The readers are in ``model/source_values.py`` now, and this holds the arrow.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[2] / "src" / "schedule_forensics"
#: What each package may import of this one. ``program_lookup`` finds a program on disk (the Java of
#: the ``.mpp`` converter) and is a leaf.
MAY = {
    "model": {"model"},
    "engine": {"engine", "model"},
    "importers": {"importers", "model", "program_lookup"},
}


def imported(source: str) -> set[str]:
    """The packages and modules of ``schedule_forensics`` that a source text imports, anywhere."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        names = [a.name for a in node.names] if isinstance(node, ast.Import) else []
        if isinstance(node, ast.ImportFrom):
            assert not node.level, "this package imports absolutely"
            names = [f"{node.module}.{a.name}" for a in node.names]
        found |= {n.split(".")[1] for n in names if n.startswith("schedule_forensics.")}
    return found


@pytest.mark.parametrize("package", sorted(MAY))
def test_a_package_imports_only_what_is_below_it(package: str) -> None:
    files = sorted((SRC / package).rglob("*.py"))
    assert len(files) >= 7, files
    above = {
        path.relative_to(SRC).as_posix(): sorted(more)
        for path in files
        if (more := imported(path.read_text(encoding="utf-8")) - MAY[package])
    }
    assert not above, f"{package} reaches upward: {above}"


@pytest.mark.parametrize(
    "line",
    [
        "from schedule_forensics.importers._common import parse_float",
        "from schedule_forensics import importers",
        "import schedule_forensics.importers.mspdi as m",
        "def f():\n    from schedule_forensics.importers import parse_mspdi",
    ],
)
def test_the_scan_sees_every_spelling(line: str) -> None:
    assert imported(line) == {"importers"}
