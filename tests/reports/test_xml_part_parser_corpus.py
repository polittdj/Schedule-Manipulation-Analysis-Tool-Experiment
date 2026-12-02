"""Both readers' XML parser builds the tree ``ET.fromstring`` builds, on every real Office part
committed under ``00_REFERENCE_INTAKE`` (ADR-0552).

ADR-0552 replaced the readers' byte test for ``<!DOCTYPE`` with expat's own document-type
callback, and with it replaced ``ET.fromstring`` itself: expat now drives ElementTree's C
``TreeBuilder`` and a pass respells the names it reports. That is a new parser under every
workbook and deck ``reports/xlsx_read`` and ``reports/pptx_read`` are handed, so the claim it has
to survive is not "it refuses the attacks" (each reader's own test module proves that) but "it
reads every real part exactly as before". The oracle is ``ET.fromstring`` on the same bytes —
the parser the readers ran until ADR-0552, and not the code under test.

**The population is derived when the test runs, never typed:** every ``.xlsx`` / ``.pptx`` under
``00_REFERENCE_INTAKE`` whose bytes are a zip (the operator's committed intake, non-CUI per
ADR-0152); every ``.xml`` / ``.rels`` member; each distinct part once, by content; up to
:data:`_CAP` bytes a part. The cap is the suite's time budget and the population is therefore a
SAMPLE, said so: the parts past it are worksheets — the same element kinds as the sheets under
it, repeated — and ADR-0552 records the comparison of every part at every size, run outside the
suite. Every package must reach the comparison with at least one part, so a package this test
cannot read fails it instead of dropping out unseen.

**The comparison is the whole tree:** a pre-order walk compares every element's tag, its
attributes IN ORDER, its text, its tail and its number of children; two walks that agree at
every step describe the same tree.

**UTF-16 too.** No committed part is UTF-16, so every part of every deck and the
``workbook.xml`` / ``sharedStrings.xml`` of every workbook are also rewritten in each UTF-16 form
of ``reports/xml_part_attacks.FORMS`` and must parse to the tree ``ET.fromstring`` builds from
those bytes — and from the part as committed.
"""

from __future__ import annotations

import hashlib
import itertools
import re
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Iterator
from functools import cache
from pathlib import Path
from types import ModuleType

import pytest

from reports.xml_part_attacks import FORMS
from schedule_forensics.reports import pptx_read, xlsx_read

_INTAKE = Path(__file__).resolve().parents[2] / "00_REFERENCE_INTAKE"
#: The largest part compared, in bytes — the suite's budget (see the module doc).
_CAP = 32 * 1024
_READERS: tuple[ModuleType, ...] = (xlsx_read, pptx_read)
_SUFFIXES = (".xlsx", ".pptx")
_DECLARATION_RE = re.compile(rb"^(?:\xef\xbb\xbf)?<\?xml[^>]*\?>\s*")
_UTF16_FORMS = [form for form in FORMS if form.startswith("utf-16")]


@cache
def _corpus() -> tuple[tuple[tuple[str, str, bytes], ...], tuple[str, ...]]:
    """``((package, member, bytes), ...)`` for each distinct part up to the cap, and the zip
    packages that had none — both derived from the intake as it stands on disk."""
    assert _INTAKE.is_dir(), f"{_INTAKE} is missing: the committed intake is this test's corpus"
    packages = sorted(
        p for p in _INTAKE.rglob("*") if p.is_file() and p.suffix.lower() in _SUFFIXES
    )
    seen: set[str] = set()
    parts: list[tuple[str, str, bytes]] = []
    without: list[str] = []
    for package in packages:
        if not zipfile.is_zipfile(package):
            continue  # a mislabelled upload (docs/INTAKE-MANIFEST.md) is no reader's input
        where = str(package.relative_to(_INTAKE))
        within = 0
        with zipfile.ZipFile(package) as zf:
            for info in zf.infolist():
                if not info.filename.endswith((".xml", ".rels")) or info.file_size > _CAP:
                    continue
                within += 1
                data = zf.read(info.filename)
                digest = hashlib.sha256(data).hexdigest()
                if digest not in seen:
                    seen.add(digest)
                    parts.append((where, info.filename, data))
        if within == 0:
            without.append(where)
    return tuple(parts), tuple(without)


def _walk(root: ET.Element) -> Iterator[tuple[object, ...]]:
    for el in root.iter():
        yield el.tag, list(el.attrib.items()), el.text, el.tail, len(el)


def _difference(want: ET.Element, got: ET.Element) -> str | None:
    """The first element (pre-order) at which the two trees differ, or ``None``."""
    for i, (a, b) in enumerate(itertools.zip_longest(_walk(want), _walk(got))):
        if a != b:
            return f"element {i}: ElementTree {a!r} != reader {b!r}"
    return None


def test_the_corpus_reaches_every_package_and_both_formats() -> None:
    parts, without = _corpus()
    assert without == ()  # every zip package reaches the comparison with a part
    assert {Path(where).suffix.lower() for where, _m, _d in parts} == set(_SUFFIXES)


def test_every_real_part_parses_to_the_tree_elementtree_built() -> None:
    parts, _without = _corpus()
    wrong = []
    for where, member, data in parts:
        want = ET.fromstring(data)
        for reader in _READERS:
            diff = _difference(want, reader._parse_xml(data))
            if diff:
                wrong.append(f"{reader.__name__}: {where} {member}: {diff}")
    assert wrong == []


@pytest.mark.parametrize("form", _UTF16_FORMS)
def test_real_parts_rewritten_in_utf16_parse_to_the_tree_elementtree_builds(form: str) -> None:
    """The real-content twin of the readers' refusals: a UTF-16 part with no document type is
    read, and reads as the part as committed does."""
    parts, _without = _corpus()
    chosen = [
        (where, member, data)
        for where, member, data in parts
        if where.lower().endswith(".pptx") or member in ("xl/workbook.xml", "xl/sharedStrings.xml")
    ]
    assert {Path(where).suffix.lower() for where, _m, _d in chosen} == set(_SUFFIXES)
    wrong = []
    for where, member, data in chosen:
        as_committed = ET.fromstring(data)
        rewritten = FORMS[form](_DECLARATION_RE.sub(b"", data).decode("utf-8"))
        want = ET.fromstring(rewritten)
        for reader in _READERS:
            got = reader._parse_xml(rewritten)
            for oracle, tree in (("the same bytes", want), ("the part as committed", as_committed)):
                diff = _difference(tree, got)
                if diff:
                    wrong.append(f"{reader.__name__}: {where} {member} vs {oracle}: {diff}")
    assert wrong == []
