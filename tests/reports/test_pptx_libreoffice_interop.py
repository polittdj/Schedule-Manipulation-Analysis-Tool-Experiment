"""The exported ``.pptx`` is READ BACK by an independent implementation — LibreOffice Impress.

Every other ``.pptx`` test in this tree reads the package with the standard library and checks
the XML *we* wrote. That proves the writer is self-consistent; it cannot prove another program
can open the file. This module closes that gap: it hands both decks to LibreOffice headless and
asserts the slide comes back with its shapes and its words intact.

**The trap this module exists to refuse (R-52, ADR-0498).** The audit register carried, from
2026-09-07, "the exported ``.pptx`` — the one-pager AND the compare deck — does not load in
LibreOffice 7 headless (*source file could not be loaded*)". Re-measured 2026-09-15: that same
error is what a LibreOffice install with **no presentation import filter** says about *any*
presentation — a PowerPoint-authored deck and a Microsoft-authored ``.xlsx`` are refused with
the identical sentence. ``libreoffice-core`` + ``libreoffice-common`` without
``libreoffice-impress`` is such an install, and it is what the container had. The finding was an
instrument reading, not a defect in the package.

So this module never decides our deck is broken until it has watched the instrument load a deck
**PowerPoint itself wrote** (``00_REFERENCE_INTAKE/mpp/Politte Schedule Tool.pptx``, committed and
non-CUI per ADR-0152). Three outcomes, on purpose:

* no ``soffice`` on PATH, or no reference deck on disk -> ``skip`` naming what is missing;
* ``soffice`` present but the **control** deck does not load -> ``skip`` saying the filter is
  absent — a red here would accuse the writer of the environment's fault;
* control loads and ours does not -> **fail**, and that is the only configuration in which this
  module accuses the writer.

CI turns the skips back into failures: the ``browser`` job installs ``libreoffice-impress`` and
runs this module with a skip treated as a failure, so the environment can never silently stop
measuring (the same discipline the parity gate and the browser census use).

``soffice`` **exits 0 when it refuses a file** — measured: ``Error: source file could not be
loaded`` on stderr, ``rc=0``. Nothing here reads the return code; the question is always whether
the converted artifact exists.

**A deck LibreOffice re-saved, and the slide that comes back from it (2026-12-01).** The rest of
this module is the other direction: a deck that carries its session is re-saved by Impress AS A
DECK and handed to the program's own restore. Two things were open until then — the Title
shape's alt text was pinned on no version, and "a deck LibreOffice 26.2 re-saved restores the
same slide" was a deduction (its record's bytes are equal, and the restore reads the record
first). Both are measurements here, each on the two versions that have been run:

* **24.2.7.2**, the build container's own LibreOffice;
* **26.2.7.3**, Ubuntu 26.04's package (``4:26.2.7.3-0ubuntu0.26.04.1``, the one CI's ``browser``
  job installed on 2026-12-01), run in the build session from a scratch chroot of that release.
  CI's ``browser`` job runs this module on whatever LibreOffice its runner has, and a skip there
  is a failure — so that job, not this sentence, is what says which version was last measured.

What each does to the record, to the two kinds of alt text and to a restore is written beside the
pins (:data:`_ALT_TEXT_DROPPED_UP_TO`). Every check that judges a re-saved deck has a
``test_mutation_*`` twin, and the twins that need no LibreOffice run on every CI leg.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import io
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
import zlib
from collections.abc import Callable
from pathlib import Path

import pytest

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import pptx as painter
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports.onepager import OnePagerDoc, OnePagerItem, build_layout
from schedule_forensics.reports.onepager_compare import build_compare_layout, compare_onepager_docs
from schedule_forensics.reports.onepager_links import Link
from schedule_forensics.reports.pptx import (
    ITEM_DESCR,
    SETTINGS_DESCR,
    render_onepager_compare_pptx,
    render_onepager_pptx,
)
from schedule_forensics.reports.pptx_read import PptxRead, read_pptx
from schedule_forensics.reports.session_payload import Restored, build_payload, payload_bytes
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web.lodestar_desk import MAX_UPLOAD_BYTES
from schedule_forensics.web.lodestar_shell import NAME, marking
from schedule_forensics.web.onepager import linkable_items
from schedule_forensics.web.onepager_compare import linkable_rows
from web.onepager_twin import twin_xlsx

_REPO_ROOT = Path(__file__).resolve().parents[2]
#: A deck PowerPoint wrote — the control. Independent of everything this repo generates.
_CONTROL = _REPO_ROOT / "00_REFERENCE_INTAKE" / "mpp" / "Politte Schedule Tool.pptx"
_TODAY = dt.date(2026, 6, 15)
_MARKING = "Controlled Unclassified Information • CUI"
#: LibreOffice's cold start plus an import is seconds; a minute is a hang, not a slow box.
_TIMEOUT = 300


#: ``(lane, name, start, finish, sheet row)`` — two lanes of activities and two milestones.
_ROWS: tuple[tuple[str, str, dt.date, dt.date, int], ...] = (
    ("Design", "Preliminary design review", dt.date(2026, 1, 5), dt.date(2026, 3, 20), 2),
    ("Design", "Critical design review", dt.date(2026, 4, 1), dt.date(2026, 4, 1), 3),
    ("Build", "Structure fabrication", dt.date(2026, 4, 6), dt.date(2026, 8, 14), 4),
    ("Test", "Environmental test campaign", dt.date(2026, 8, 17), dt.date(2026, 11, 27), 5),
    ("Test", "Ready to Ship", dt.date(2026, 12, 4), dt.date(2026, 12, 4), 6),
)


def _items(shift_days: int) -> tuple[OnePagerItem, ...]:
    """The rows above, shifted whole calendar days — the compare deck needs a moved twin."""
    d = dt.timedelta(days=shift_days)
    return tuple(
        OnePagerItem(lane, name, start + d, finish + d, row)
        for lane, name, start, finish, row in _ROWS
    )


def _onepager_bytes() -> bytes:
    lay = build_layout(list(_items(0)), _TODAY, "Program One-Pager", "Prepared 2026-06-15")
    return render_onepager_pptx(lay, marking=_MARKING, source="Source: probe.xlsx · 5 items")


def _compare_bytes() -> bytes:
    prior = OnePagerDoc("prior.xlsx", "Sheet1", _items(0), (), ())
    current = OnePagerDoc("current.xlsx", "Sheet1", _items(12), (), ())
    lay = build_compare_layout(
        compare_onepager_docs(prior, current), _TODAY, "Program Compare", "Prior vs Current"
    )
    return render_onepager_compare_pptx(lay, marking=_MARKING, source="Prior: prior.xlsx")


def _convert(soffice: str, src: Path, outdir: Path) -> tuple[Path | None, str]:
    """``src`` -> flat ODF in ``outdir``: ``(path, "")``, or ``(None, what it said)`` if refused.

    Flat ODF (``.fodp``) rather than PDF on purpose: it is LibreOffice's own object model written
    out as plain XML, so a passing assertion here says *Impress parsed these shapes and this
    text*, not merely *a file opened*. A PDF would need a text-extraction dependency and would
    read glyphs out of a subset font.

    The expected output is UNLINKED first. The artifact is the verdict, so a leftover from an
    earlier run in a reused directory would read a refusal as a success — the exact class of
    mistake this module exists to catch.
    """
    outdir.mkdir(parents=True, exist_ok=True)
    produced = outdir / (src.stem + ".fodp")
    produced.unlink(missing_ok=True)
    done = subprocess.run(
        [
            soffice,
            f"-env:UserInstallation=file://{outdir / '_lo_profile'}",
            "--headless",
            "--norestore",
            "--convert-to",
            "fodp",
            "--outdir",
            str(outdir),
            str(src),
        ],
        capture_output=True,
        timeout=_TIMEOUT,
        check=False,  # a refusal EXITS 0; the artifact is the verdict, never the code
    )
    if produced.exists():
        return produced, ""
    said = (done.stderr or done.stdout or b"").decode("utf-8", "replace").strip()
    return None, said or f"(nothing on stderr; rc={done.returncode})"


@pytest.fixture(scope="module")
def soffice(tmp_path_factory: pytest.TempPathFactory) -> str:
    """LibreOffice, PROVEN able to import a PowerPoint-authored deck before anything else runs."""
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if exe is None:
        pytest.skip("LibreOffice (soffice) is not on PATH — nothing to read the deck back with")
    if not _CONTROL.exists():
        pytest.skip(f"the PowerPoint-authored control deck is absent: {_CONTROL}")
    control, said = _convert(exe, _CONTROL, tmp_path_factory.mktemp("control"))
    if control is None:
        pytest.skip(
            "this LibreOffice cannot import a PowerPoint-authored .pptx either — it has no "
            "PresentationML filter (install libreoffice-impress). The instrument is unusable; "
            f"a failure here would be the environment's, not the writer's. It said: {said}"
        )
    return exe


def _loaded(soffice: str, data: bytes, tmp_path: Path, name: str) -> ET.Element:
    src = tmp_path / f"{name}.pptx"
    src.write_bytes(data)
    produced, said = _convert(soffice, src, tmp_path / "out")
    assert produced is not None, (
        f"LibreOffice refused {name}.pptx while loading the PowerPoint-authored control deck "
        f"in the same run — the package is the problem, not the instrument. It said: {said}"
    )
    return ET.parse(produced).getroot()


def _pages(root: ET.Element) -> list[ET.Element]:
    return [el for el in root.iter() if el.tag.endswith("}page")]


def _words(root: ET.Element) -> str:
    return " ".join(t.strip() for t in root.itertext() if t and t.strip())


def _shape_names(root: ET.Element) -> set[str]:
    out = set()
    for el in root.iter():
        for key, value in el.attrib.items():
            if key.endswith("}name") and value:
                out.add(value)
    return out


def test_libreoffice_loads_the_one_pager_deck(soffice: str, tmp_path: Path) -> None:
    root = _loaded(soffice, _onepager_bytes(), tmp_path, "onepager")
    assert len(_pages(root)) == 1, "the one-pager is ONE slide"
    words = _words(root)
    for probe in (
        _MARKING,  # the CUI banner — Law 1 travels with the artifact
        "Program One-Pager",
        "Preliminary design review",
        "Critical design review",  # a milestone
        "Structure fabrication",
        "Ready to Ship",
        "Design",  # the swimlane label
        "2026",  # the year band
    ):
        assert probe in words, f"LibreOffice loaded the deck but lost {probe!r}"
    # Every shape is a named, selectable object (the module's promise to the operator) — the
    # names survive the round trip into another program's object model.
    names = _shape_names(root)
    assert "CUI marking (top)" in names and "CUI marking (bottom)" in names


def test_libreoffice_loads_the_compare_deck(soffice: str, tmp_path: Path) -> None:
    root = _loaded(soffice, _compare_bytes(), tmp_path, "compare")
    assert len(_pages(root)) == 1, "the compare deck is ONE slide"
    words = _words(root)
    for probe in (_MARKING, "Program Compare", "Structure fabrication", "+12 cal d"):
        assert probe in words, f"LibreOffice loaded the compare deck but lost {probe!r}"


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _attr(el: ET.Element, name: str) -> str | None:
    return next((v for k, v in el.attrib.items() if _local(k) == name), None)


def _cm(value: str | None) -> float:
    assert value is not None and value.endswith("cm"), value
    return float(value[:-2])


def test_libreoffice_keeps_column_ds_check_a_check(soffice: str, tmp_path: Path) -> None:
    """ADR-0524: column D's check is a disc and TWO strokes — a short one falling to the vertex
    and a long one RISING from it, the rising one written as DrawingML's ``line`` preset flipped
    vertically. An independent reader must come back with exactly that geometry: a writer that
    lost the flip would draw a double backslash, and only the reader can say so."""
    prior = OnePagerDoc(
        "prior.xlsx",
        "Sheet1",
        tuple(OnePagerItem(*row, False) for row in _ROWS),
        (),
        (),
    )
    current = OnePagerDoc(
        "current.xlsx",
        "Sheet1",
        tuple(
            OnePagerItem(lane, name, start, finish, row, row % 2 == 0)
            for lane, name, start, finish, row in _ROWS
        ),
        (),
        (),
    )
    lay = build_compare_layout(compare_onepager_docs(prior, current), _TODAY, "Checks", "")
    done = sorted(p.name for p in lay.items if p.done)
    assert done, "the fixture must draw at least one check"
    root = _loaded(
        soffice,
        render_onepager_compare_pptx(lay, marking=_MARKING, source="Prior: prior.xlsx"),
        tmp_path,
        "checks",
    )
    names = _shape_names(root)
    assert {f"Done: {n}" for n in done} <= names and "Legend: complete" in names
    strokes: dict[str, list[str]] = {}
    for el in root.iter():
        name = _attr(el, "name") or ""
        if _local(el.tag) != "connector" or not name.startswith("Done tick: "):
            continue
        x1, y1, x2, y2 = (_cm(_attr(el, k)) for k in ("x1", "y1", "x2", "y2"))
        if x2 < x1:
            x1, y1, x2, y2 = x2, y2, x1, y1
        strokes.setdefault(name, []).append("rising" if y2 < y1 else "falling")
    assert set(strokes) == {f"Done tick: {n}" for n in done} | {"Done tick: legend"}, strokes
    for name, kinds in strokes.items():
        assert sorted(kinds) == ["falling", "rising"], (name, kinds)


#: What LibreOffice's PresentationML export does with the item shapes' alt text, AS MEASURED — the
#: instrument's behaviour, not the writer's. Up to 24.2 it DROPS it: CI run 36895548857
#: (2026-10-01, Ubuntu 24.04's 24.2.7) and the build container's 24.2.7.2 both read back 0 of 5
#: records. From 26.2 it KEEPS it: CI run 46635517998 (2026-12-01 — the runner image had moved to
#: Ubuntu 26.04 and LibreOffice 26.2.7.3) read back 5 of 5, each equal to the record as written.
#: RE-DERIVED 2026-12-01 (ADR-0545): the pin was "drops", true of the one version then measured.
#: Nothing between the two has been measured, so a version between them is REFUSED, not guessed.
#:
#: THE TITLE SHAPE'S alt text — the settings, the logic links among them — goes the way the item
#: shapes' does. It was pinned on neither version (ADR-0546 recorded it open: 24.2 was measured
#: dropping it, and CI's first 26.2 run had only LOGGED ``'settings': True``). MEASURED 2026-12-01
#: on this module's hand-built carrier and on the program's own Timeline and Compare exports:
#: 24.2.7.2 leaves no ``descr`` attribute anywhere in the slide part — the Title's record is gone
#: with the items' — and 26.2.7.3 (Ubuntu 26.04's package, run from a scratch chroot of that
#: release) hands the Title's settings back EQUAL to the settings as written. So the one rule
#: (:func:`_resave_keeps_alt_text`) answers for both kinds of record, and :func:`_check_alt_text`
#: holds each of them to it.
#:
#: What the difference MEANS for a restore, measured the same day on the same two versions: the
#: record survives both, byte for byte (the part that carries it is rewritten by both; what it
#: says is not), and a restore of the re-saved deck is the slide that was exported. Take the
#: record part away and a deck 24.2 re-saved cannot be restored at all — nothing else in it
#: carries the slide — while one 26.2 re-saved is rebuilt from its shapes, and the restore says so.
_ALT_TEXT_DROPPED_UP_TO: tuple[int, int] = (24, 2)
_ALT_TEXT_KEPT_FROM: tuple[int, int] = (26, 2)


def _parse_lo_version(said: str) -> tuple[int, int]:
    """``(major, minor)`` out of what ``soffice --version`` prints (``LibreOffice 24.2.7.2 …``)."""
    found = re.search(r"\b(\d+)\.(\d+)(?:\.\d+)*\b", said)
    assert found is not None, f"no version in what LibreOffice printed: {said!r}"
    return int(found[1]), int(found[2])


def _resave_keeps_alt_text(version: tuple[int, int]) -> bool:
    """Whether a deck re-saved by this LibreOffice is expected to come back WITH its item shapes'
    alt text — and its Title's, which was measured going the same way — read off the two measured
    versions, and a failure for any version between them."""
    if version <= _ALT_TEXT_DROPPED_UP_TO:
        return False
    if version >= _ALT_TEXT_KEPT_FROM:
        return True
    pytest.fail(
        f"LibreOffice {version[0]}.{version[1]} lies between the two versions whose export was "
        f"measured ({_ALT_TEXT_DROPPED_UP_TO} drops the alt text, {_ALT_TEXT_KEPT_FROM} keeps "
        "it): measure this one and move the bound it belongs to"
    )


def test_the_alt_text_pin_is_read_off_the_measured_versions_and_refuses_the_rest() -> None:
    """The version rule itself, with no LibreOffice needed: a version line parses (the first is
    the build container's own ``soffice --version``; of CI's 26.2 only the package version was
    captured, and the third is what that package printed in the build session's chroot of Ubuntu
    26.04), each side of the gap gives its measured answer, and the gap is a failure."""
    assert _parse_lo_version("LibreOffice 24.2.7.2 420(Build:2)") == (24, 2)
    assert _parse_lo_version("LibreOffice 26.2.7.3\n") == (26, 2)
    assert _parse_lo_version("LibreOffice 26.2.7.3 620(Build:3)") == (26, 2)
    assert _resave_keeps_alt_text((7, 6)) is False and _resave_keeps_alt_text((24, 2)) is False
    assert _resave_keeps_alt_text((26, 2)) is True and _resave_keeps_alt_text((26, 8)) is True
    for unmeasured in ((24, 8), (25, 2), (25, 8)):
        with pytest.raises(pytest.fail.Exception, match="between the two versions"):
            _resave_keeps_alt_text(unmeasured)
    with pytest.raises(AssertionError, match="no version"):
        _parse_lo_version("soffice: command not found")


def _lo_version(soffice: str) -> tuple[int, int]:
    """``(major, minor)`` of THIS run's LibreOffice, asked of it — never assumed from an image."""
    said = subprocess.run(
        [soffice, "--version"], capture_output=True, timeout=_TIMEOUT, check=False
    ).stdout.decode("utf-8", "replace")
    return _parse_lo_version(said)


def _resaved(soffice: str, data: bytes, workdir: Path) -> bytes:
    """``data`` re-saved by Impress AS A DECK (``--convert-to pptx``): the bytes LibreOffice
    wrote. The output lands in a directory of its own, made here (``mkdir`` refuses one that is
    already there), so the input is never overwritten and nothing an earlier run left can stand
    in for this one — the artifact is the verdict (``soffice`` exits 0 on a refusal; see the
    module doc)."""
    src = workdir / "carrier.pptx"
    src.write_bytes(data)
    outdir = workdir / "resaved"
    outdir.mkdir()
    produced = outdir / src.name
    done = subprocess.run(
        [
            soffice,
            f"-env:UserInstallation=file://{outdir / '_lo_profile'}",
            "--headless",
            "--norestore",
            "--convert-to",
            "pptx",
            "--outdir",
            str(outdir),
            str(src),
        ],
        capture_output=True,
        timeout=_TIMEOUT,
        check=False,
    )
    said = (done.stderr or done.stdout or b"").decode("utf-8", "replace").strip()
    assert produced.exists(), f"LibreOffice did not re-save the carrier deck as .pptx: {said}"
    return produced.read_bytes()


def _check_alt_text(deck: PptxRead, written: PptxRead, version: tuple[int, int]) -> None:
    """THE ALT-TEXT PIN, for one re-saved deck against the same deck as written: BOTH kinds of
    record — every item shape's, and the Title's — did what LibreOffice ``version`` was measured
    doing (:data:`_ALT_TEXT_DROPPED_UP_TO` / :data:`_ALT_TEXT_KEPT_FROM`); a version between the
    two measured ones is a failure. The deck as written is the yardstick and is looked at first:
    a deck that had no record to lose would pass "dropped" by never having carried one."""
    found = {
        "libreoffice": version,
        "items": f"{len(deck.items)} of {len(written.items)}",
        "title": deck.settings is not None,
        "notes": deck.notes,
    }
    assert written.items and written.settings is not None, (
        f"the deck as written carries no alt text to judge a re-save by: {found}"
    )
    if _resave_keeps_alt_text(version):
        # measured from 26.2: every item shape comes back with its record, unchanged ...
        assert deck.items == written.items, f"the item shapes' alt text: {found}"
        # ... and the Title with the settings: PRESENT (CI's first 26.2 run logged that much) and
        # EQUAL to the settings as written (measured 2026-12-01)
        assert deck.settings is not None, f"the Title's alt text is gone: {found}"
        assert deck.settings == written.settings, f"the Title's alt text came back changed: {found}"
    else:
        # measured up to 24.2: the item shapes come back with no LODESTAR alt text ...
        assert deck.items == [], f"the item shapes' alt text: {found}"
        # ... and neither does the Title: no ``descr`` attribute is left in the slide part
        assert deck.settings is None, f"the Title's alt text was kept: {found}"


def test_libreoffice_resave_keeps_the_record_and_the_alt_text_as_its_version_was_measured(
    soffice: str, tmp_path: Path
) -> None:
    """ADR-0544: a deck that carries the session is re-saved by Impress AS A DECK
    (``--convert-to pptx``) and read back. The custom XML part is what carries a slide through a
    LibreOffice re-save — it survives on every version measured, and the restore reads IT. The
    alt text is the fallback, and what LibreOffice's export does with it depends on the version
    (:data:`_ALT_TEXT_DROPPED_UP_TO` / :data:`_ALT_TEXT_KEPT_FROM`): 24.2 DROPS it on every item
    shape (0 of 5 records came back) and on the Title, 26.2 KEEPS it (5 of 5, each equal to the
    record as written, and the Title's settings equal too). Each fact is pinned to the version
    this run's LibreOffice says it is (:func:`_check_alt_text`), so a LibreOffice that changes
    one of them, or stops keeping the part, moves this test on purpose. (PowerPoint: the
    operator's own verification of 2026-10-02, on a 2.1 deck.)"""
    lay = build_layout(list(_items(0)), _TODAY, "Program One-Pager", "Prepared 2026-06-15")
    settings = {"page": "timeline", "title": "Program One-Pager", "links": [], "sources": {}}
    carrier = render_onepager_pptx(
        lay,
        marking=_MARKING,
        source="Source: probe.xlsx · 5 items",
        payload=b'{"lodestar":{"format":1,"page":"timeline"}}',
        settings=settings,
    )
    deck = read_pptx(_resaved(soffice, carrier, tmp_path))
    found = {
        "payload": deck.payload is not None,
        "settings": deck.settings is not None,
        "items": len(deck.items),
        "notes": deck.notes,
    }
    assert deck.problem == "", (deck.problem, found)
    # the record survives the re-save: the restore reads THIS, never the alt text
    assert deck.payload == b'{"lodestar":{"format":1,"page":"timeline"}}', found
    # the deck AS WRITTEN carries one alt-text record per row, and the settings on its Title —
    # the yardstick for what came back
    written = read_pptx(carrier)
    assert [item["name"] for item in written.items] == [name for _lane, name, *_rest in _ROWS]
    assert written.settings == settings
    _check_alt_text(deck, written, _lo_version(soffice))


# ── a slide the program exported, LibreOffice re-saved, and the program restored ──────────────

#: A list as an operator types it into the template (ADR-0545's six columns): an inherited
#: swimlane, a spacer row, a row the reader skips (no date it can read) and a milestone beyond the
#: date window the Timeline session sets. The SLIDE draws neither of those last two, so only the
#: record can bring them back. The names carry XML's own special characters and text outside
#: ASCII — what a re-save has to carry through the record part unchanged.
_HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
_SHEET: tuple[tuple[object, ...], ...] = (
    _HEAD,
    ("Design", 101, "Preliminary design review", "1/5/2026", "3/20/2026", "Complete"),
    ("", "0102", "Critical design review", "4/1/2026", "4/1/2026", ""),
    (),
    ("Build", "WP-7", "Structure & <harness> fabrication", "4/6/2026", "8/14/2026", "In work"),
    ("Test", 104, "Environmental test — “hot” campaign", "8/17/2026", "11/27/2026", ""),
    ("Test", 105, "Readiness review", "soon", "", ""),
    ("Test", 106, "Ready to Ship", "12/4/2026", "12/4/2026", ""),
)
#: The same program a month earlier — the Compare slide's PRIOR list. Two tasks have moved since,
#: one was renamed (the pair is matched by its Unique ID), one is gone; and its Complete column
#: says what no ghost on the slide can.
_SHEET_PRIOR: tuple[tuple[object, ...], ...] = (
    _HEAD,
    ("Design", 101, "Preliminary design review", "1/5/2026", "3/20/2026", "Complete"),
    ("Design", "0102", "Critical design review", "3/18/2026", "3/18/2026", ""),
    ("Build", "WP-7", "Structure fabrication", "4/6/2026", "7/31/2026", ""),
    ("Test", 199, "Vibration dry run", "8/3/2026", "8/14/2026", "Complete"),
)
_SHEET_RISKS: tuple[tuple[object, ...], ...] = (
    ("Swimlane", "Risk", "Potential impact", "Probability", "Date of occurrence"),
    ("Build", "Vendor part late", "30 d", "High", "5/10/2026"),
    ("Test", "Chamber unavailable", "2 wk", "Medium", "9/1/2026"),
)


def _timeline_session() -> LodestarState:
    """LODESTAR's own state, filled the way the program fills it: the list through the upload's
    reader, two logic links through the link editor, the operator's title, a date window, a data
    date, a risk register, the Unclassified marking."""
    st = LodestarState()
    workbook = twin_xlsx(_SHEET, omit_blank=True)
    actions.load_list(st, "Program list.xlsx", workbook, max_bytes=MAX_UPLOAD_BYTES)
    keys = [key for key, _label, _row in linkable_items(st)]
    actions.edit_links(st, "onepager", "add", keys[0], keys[1], "FS")
    actions.edit_links(st, "onepager", "add", keys[1], keys[2], "SS")
    actions.set_title(st, "Program — Q2 “draft” <A&B>")
    actions.set_window(st, "2026-01-01", "2026-11-30", "set")
    actions.set_today(st, "onepager", _TODAY.isoformat(), "set")
    risks = twin_xlsx(_SHEET_RISKS)
    actions.load_risks(st, "onepager", "Risks.xlsx", risks, max_bytes=MAX_UPLOAD_BYTES)
    st.unclassified = True
    return st


def _compare_session() -> LodestarState:
    """The Compare page's: a PRIOR and a CURRENT list each dropped on its slot, a logic link, a
    title, a date window, a data date and the register — under the CUI marking."""
    st = LodestarState()
    for slot, name, rows in (
        ("prior", "March.xlsx", _SHEET_PRIOR),
        ("current", "April.xlsx", _SHEET),
    ):
        workbook = twin_xlsx(rows, omit_blank=True)
        actions.load_compare(st, slot, name, workbook, max_bytes=MAX_UPLOAD_BYTES)
    keys = [key for key, _label, _row in linkable_rows(st)]
    actions.edit_links(st, "compare", "add", keys[0], keys[1], "FS")
    actions.set_compare_title(st, "Compare — March vs April")
    actions.set_compare_window(st, "2026-01-01", "2026-11-30", "set")
    actions.set_today(st, "compare", _TODAY.isoformat(), "set")
    risks = twin_xlsx(_SHEET_RISKS)
    actions.load_risks(st, "compare", "Risks.xlsx", risks, max_bytes=MAX_UPLOAD_BYTES)
    return st


_SESSIONS: dict[str, Callable[[], LodestarState]] = {
    "timeline": _timeline_session,
    "compare": _compare_session,
}
#: The attributes each session above sets away from a fresh state's — every one a restore of its
#: page writes (``session_payload.restore_payload``), so none is compared default against default.
#: Compare's marking is the one exception: CUI is what a fresh state already has.
_SET_BY: dict[str, set[str]] = {
    "timeline": {
        "onepager",
        "onepager_title",
        "onepager_window",
        "onepager_links",
        "onepager_today",
        "onepager_risks",
        "unclassified",
    },
    "compare": {
        "onepager_prior",
        "onepager_current",
        "onepager_compare_title",
        "onepager_compare_window",
        "onepager_compare_links",
        "onepager_today",
        "onepager_risks",
    },
}
#: What is NOT the slide on LODESTAR's state, by name: the one-shot messages (said once, never
#: part of a slide), the layout cache, the undo log and the lock. Everything else IS — read off
#: the class, so an attribute the program gains joins the comparison the day it lands.
#: Attributes of the slide these two EXCEL-LIST sessions cannot set, each with the test that
#: restores it through every carrier. NAMED BY LODESTAR 2.7 (build 2, item 9; a lead note): a
#: Timeline drawn from several schedules — its parts — is a schedule's, never an Excel list's;
#: its format-5 record round-trips on the PowerPoint, the PDF and the workbook there.
_ELSEWHERE = {
    "onepager_parts": (
        "tests/lodestar/test_lodestar_several_schedules.py::"
        "test_format_5_round_trips_on_every_carrier"
    ),
    # LODESTAR 2.8 (build 3): each a format-6 key, round-tripped on every carrier by its item's
    # own tests (the swimlane colours were missing here since item 11 landed — found red, named)
    "onepager_lane_colours": (
        "tests/lodestar/test_lodestar_lane_colours.py::test_format_6_round_trips_on_every_carrier"
    ),
    "onepager_manual": (
        "tests/lodestar/test_lodestar_hand_items.py::test_hand_items_round_trip_on_every_carrier"
    ),
    "onepager_manual_mark": (
        "tests/lodestar/test_lodestar_hand_items.py::test_hand_items_round_trip_on_every_carrier"
    ),
    # LODESTAR 2.8.1: each a format-7 key, round-tripped on every carrier by its own tests
    "onepager_lane_grounds": (
        "tests/lodestar/test_lodestar_lane_grounds.py::test_format_7_round_trips_on_every_carrier"
    ),
    "onepager_compare_push": (
        "tests/lodestar/test_lodestar_lane_grounds.py::"
        "test_the_push_switch_round_trips_on_every_carrier"
    ),
    # LODESTAR 2.10: each slide's timeline rows, a format-9 key, on every carrier there
    "onepager_timescale": (
        "tests/lodestar/test_lodestar_timescale.py::test_a_choice_comes_back_through_every_door"
    ),
    "onepager_compare_timescale": (
        "tests/lodestar/test_lodestar_timescale.py::test_a_choice_comes_back_through_every_door"
    ),
    # ...and whether each shows its % complete, the other
    "onepager_percent": (
        "tests/lodestar/test_lodestar_percent.py::test_hidden_comes_back_through_every_door"
    ),
    "onepager_compare_percent": (
        "tests/lodestar/test_lodestar_percent.py::test_hidden_comes_back_through_every_door"
    ),
}
_NOT_THE_SLIDE = frozenset(
    {
        "onepager_msg",
        "onepager_is_error",
        "onepager_compare_msg",
        "onepager_compare_is_error",
        "onepager_links_msg",
        "onepager_links_is_error",
        "onepager_compare_links_msg",
        "onepager_compare_links_is_error",
        "onepager_timescale_refused",  # LODESTAR 2.10: the box's last refusal, a message too
        "onepager_cache",
        "history",
        "lock",
    }
)


def _slide_of(st: LodestarState) -> dict[str, object]:
    """Every attribute of the slide by name, each one WHOLE. A logic link is opened to all its
    fields: :class:`Link` compares on its keys and its type alone, so ``==`` on two links passes
    a label or an identity that came back changed.

    A list derived from a schedule (LODESTAR 2.5) holds two fields no record carries — the
    schedule itself and its digest, ``None`` and ``""`` after any restore (CONTRACT G24, G36) — and
    they are blanked here, on every such document — and its status date (DD, lead ruling R-88 L1)
    exactly where the record is ruled NOT to carry it: on the PRIOR, and on every document of a
    session that TYPED its data date; nothing else is."""
    out: dict[str, object] = {}
    typed = st.onepager_today is not None
    for f in dataclasses.fields(LodestarState):
        if f.name in _NOT_THE_SLIDE:
            continue
        value = getattr(st, f.name)
        if isinstance(value, tuple):
            value = tuple(dataclasses.astuple(v) if isinstance(v, Link) else v for v in value)
        if isinstance(value, OnePagerDoc):
            # RE-PINNED BY NAME (DD-v3 §8 P4, ruled R-180 Q5b); the old line was:
            #     value = dataclasses.replace(value, schedule=None, schedule_digest="")
            unrecorded = typed or f.name == "onepager_prior"
            gone: dict[str, object] = {"status_date": None} if unrecorded else {}
            value = dataclasses.replace(value, schedule=None, schedule_digest="", **gone)
        out[f.name] = value
    return out


def _differing(got: dict[str, object], want: dict[str, object]) -> list[str]:
    return [name for name in want if got[name] != want[name]]


def _exported(st: LodestarState, page: str) -> bytes:
    """``page``'s PowerPoint as LODESTAR's own download route makes it (``lodestar.server``: the
    data date, the marking's sentence, the program's name, the computer's date)."""
    _cls, text = marking(st.unclassified)
    make = actions.compare_pptx if page == "compare" else actions.onepager_pptx
    got = make(st, st.onepager_today or _TODAY, text, NAME, _TODAY)
    assert not isinstance(got, str), got
    return got.content


#: How the restore says it fell back to the shapes (``onepager_actions._from_shapes``). The
#: mutation twins hold these words to the program — a deck without its record must be SAID to be
#: rebuilt, in them — because a reworded sentence would leave the check below unable to fail.
_REBUILT = "Rebuilt from the deck's shapes"


def _restored(data: bytes, page: str) -> tuple[LodestarState, Restored | str]:
    """``data`` dropped on "Restore a slide" of a FRESH session marked Unclassified, the way the
    program calls it — from ``page``, the page the operator happens to be on — handing in, as
    LODESTAR's own door does (``lodestar_actions``), the ONE function that writes a schedule's
    sentences (CONTRACT G35; an Excel list's restore never calls it)."""
    # PIN MOVED BY NAME (lane S fixer 2, lead ruling R-113; the operator's ruling R-105: a restored
    # file may RAISE the session's marking, NEVER lower it). Was:
    #     st = LodestarState()
    # — a fresh state is CUI, so the Timeline session's Unclassified deck came back Unclassified
    # only by LOWERING the receiving session, the restore R-105 forbids (it now keeps CUI and says
    # so). The receiving session is made Unclassified first instead: the Timeline deck still
    # round-trips its marking, and the Compare deck (CUI) must RAISE it — so the marking stays a
    # value every restore here writes and :func:`_slide_of` compares (``_SET_BY`` keeps it). The
    # refused lowering and its sentence are held by
    # ``tests/lodestar/test_lodestar_lane_s_marking_doors.py`` (KEPT_CUI).
    st = LodestarState()
    st.unclassified = True
    return st, actions.restore_export(
        st,
        page,
        "deck.pptx",
        data,
        max_bytes=MAX_UPLOAD_BYTES,
        schedule_sentences=ls.schedule_sentences,
    )


def _check_restore(resaved: bytes, written: bytes, exported: LodestarState, page: str) -> None:
    """THE RESTORE CHECK: ``resaved`` — the deck ``written`` after another program re-saved it —
    restores the slide that was exported. Three sessions are compared attribute by attribute
    (:func:`_slide_of`): the one the deck was exported from, a fresh one restored from the deck as
    written (the yardstick, checked first), and a fresh one restored from the re-saved deck (each
    fresh one marked Unclassified first, :func:`_restored` — R-105, R-113). Both
    decks are dropped on the OTHER page, so a slide that comes back at all has landed where its
    record says. The restore must not say it rebuilt the slide from its shapes — on a LibreOffice
    that keeps the alt text, a lost record would otherwise come back as a slide that looks right
    and is not the one that was exported — and must say of the re-saved deck exactly what it says
    of the deck as written, which holds whatever words the program uses for a rebuild."""
    want = _slide_of(exported)
    elsewhere = "compare" if page == "timeline" else "timeline"
    as_written, said_of_written = _restored(written, elsewhere)
    assert not isinstance(said_of_written, str), (
        f"the deck as written was refused: {said_of_written}"
    )
    lost = _differing(_slide_of(as_written), want)
    assert not lost, (
        f"the deck AS WRITTEN does not restore the session it was exported from: {lost}"
    )
    back, said = _restored(resaved, elsewhere)
    assert not isinstance(said, str), f"the re-saved deck was not restored at all: {said}"
    assert _REBUILT not in said.message, f"the restore fell back to the shapes: {said.message}"
    assert said == said_of_written, f"the restore says something else of the re-saved deck: {said}"
    changed = _differing(_slide_of(back), _slide_of(as_written))
    assert not changed, f"the re-saved deck restores a different slide: {changed}"


@dataclasses.dataclass(frozen=True)
class _Carried:
    """One page's slide taken through LibreOffice: the session it was exported from, the deck as
    the program wrote it, and that deck as this run's LibreOffice re-saved it."""

    page: str
    session: LodestarState
    written: bytes
    resaved: bytes


@pytest.fixture(scope="module", params=["timeline", "compare"])
def carried(
    request: pytest.FixtureRequest, soffice: str, tmp_path_factory: pytest.TempPathFactory
) -> _Carried:
    page = str(request.param)
    st = _SESSIONS[page]()
    written = _exported(st, page)
    return _Carried(page, st, written, _resaved(soffice, written, tmp_path_factory.mktemp(page)))


def test_a_deck_libreoffice_resaved_restores_the_slide_that_was_exported(
    carried: _Carried,
) -> None:
    """The program's own export, re-saved by Impress, dropped on the program's own restore — a
    RUN on whichever LibreOffice this is, where "a re-saved deck restores the same slide" had been
    a deduction for 26.2 (its record's bytes were asserted equal, and the restore reads the record
    first; ADR-0546 recorded the run as open). The restore of the re-saved deck is the session
    that was exported, in every attribute of the slide, and says nothing of rebuilding it
    (:func:`_check_restore`). Measured 2026-12-01 on 24.2.7.2 and on 26.2.7.3, Timeline and
    Compare.

    And the RECORD came through byte for byte — a real one here (the lists as read, the logic
    links, the risk register, the settings), where the carrier above holds a stand-in. The record
    is the text the custom XML part carries, which is what the reader hands the restore; the
    PART's own bytes do not survive, and are not asserted: both versions rewrite the part (every
    quotation mark in its text comes back as an entity; measured 2026-12-01) and the text reads
    back identical. Equal bytes are a STRICTER fact than an equal restore, so they are asserted
    after it: a re-save that changed the record's text without changing what it says would still
    restore the slide."""
    _check_restore(carried.resaved, carried.written, carried.session, carried.page)
    st = carried.session
    record = payload_bytes(build_payload(st, carried.page, program=NAME, today=st.onepager_today))
    assert read_pptx(carried.written).payload == record, "the deck as written lacks the record"
    assert read_pptx(carried.resaved).payload == record, "the record came back changed"


def test_libreoffice_resave_of_an_exported_deck_treats_its_alt_text_as_its_version_was_measured(
    carried: _Carried, soffice: str
) -> None:
    """The alt-text pin on the program's own decks, whose Title carries what the hand-built
    carrier's does not — the logic links, the sources, the window, the marking, with their
    escapes — and whose item shapes include the risks and, on the Compare slide, the ghosts."""
    _check_alt_text(read_pptx(carried.resaved), read_pptx(carried.written), _lo_version(soffice))


def test_mutation_a_resaved_deck_that_lost_its_record_is_caught_as_its_version_shows_it(
    carried: _Carried, soffice: str
) -> None:
    """MUTATION, on the very deck LibreOffice wrote: the record part taken out of the re-saved
    package. What is left is what THIS version's export left — and the restore check goes red the
    way that version shows it. Where the alt text was kept (26.2) the slide is rebuilt from its
    shapes, SAID to be, and is not the session that was exported; where it was dropped (24.2)
    nothing in the deck carries the slide any more and the restore refuses it."""
    stripped = _without_record(carried.resaved)
    assert read_pptx(carried.resaved).payload is not None, "the re-save left no record to take out"
    assert read_pptx(stripped).payload is None, "the mutation did not take the record out"
    if _resave_keeps_alt_text(_lo_version(soffice)):
        how = f"fell back to the shapes: .*{_REBUILT}"
    else:
        how = "not restored at all: Nothing restored from deck.pptx: the deck carries no Marco"
    with pytest.raises(AssertionError, match=how):
        _check_restore(stripped, carried.written, carried.session, carried.page)


# ── a slide fed by two SCHEDULES, its driving slack set (LODESTAR 2.5, CONTRACT G24) ─────────────

_TP4 = _REPO_ROOT / "tests" / "fixtures" / "test_projects"
#: The driving-slack target: a task both files draw, whose name carries an ampersand.
_TARGET = 17


def _schedule_compare_session() -> LodestarState:
    """The Compare page fed by two REAL schedules, TP4's v1 and v2, as the program feeds it — each
    file read by stage A's reader and derived by stage B2's ``document`` (swimlane: the file's WBS,
    the tasks its Active field marks, two extra fields), the pair's driving-slack state set as the
    actions set it (B9): a target the slide draws, "Raised floor & containment", and BOTH switches
    on. Then what the Excel sessions above set too: a logic link, the title, a date window, a data
    date and the risk register."""
    st = LodestarState()
    mapping = sr.FieldMapping("std:WBS", "std:Active", ("std:Duration", "std:% Complete"))
    docs = []
    for name in ("TP4_DataCenter_v1.xml", "TP4_DataCenter_v2.xml"):
        data = (_TP4 / name).read_bytes()
        schedule = sr.read_mspdi(data, name)
        docs.append(ls.document(schedule, mapping, source=name, digest=ls.digest(data)))
    prior = ls.adopt(docs[0], None)
    current = ls.adopt(docs[1], prior)
    prior, current = ls.retarget(prior, current, _TARGET)
    prior, current = ls.switch(prior, current, show=True, change=True)
    st.onepager_prior, st.onepager_current = prior, current
    keys = [key for key, _label, _row in linkable_rows(st)]
    actions.edit_links(st, "compare", "add", keys[0], keys[1], "FS")
    actions.set_compare_title(st, "Data center — v1 vs v2 “fit-out” <A&B>")
    actions.set_compare_window(st, "2026-01-01", "2026-06-30", "set")
    actions.set_today(st, "compare", "2026-03-16", "set")
    risks = twin_xlsx(_SHEET_RISKS)
    actions.load_risks(st, "compare", "Risks.xlsx", risks, max_bytes=MAX_UPLOAD_BYTES)
    return st


def _check_schedule_session(st: LodestarState) -> None:
    """The session is what its docstring says — so a restore compared with it compares the slack
    state, the extras and the left-out task, never defaults against defaults."""
    fresh = _slide_of(LodestarState())
    assert set(_differing(_slide_of(st), fresh)) == _SET_BY["compare"]
    for doc in (st.onepager_prior, st.onepager_current):
        assert doc is not None and doc.derived == "schedule"
        assert doc.schedule is not None and doc.schedule_digest
        assert doc.slack is not None
        assert (doc.slack.target, doc.slack.show_slack, doc.slack.show_change) == (
            _TARGET,
            True,
            True,
        )
        assert doc.slack.target_name == "Raised floor & containment"
        assert any(it.slack_days is not None for it in doc.items)
        assert len(doc.extra_fields) == 2 and doc.left_out == ((0, "lane"), (0, "project"))
    assert len(st.onepager_compare_links) == 1


def test_a_schedule_fed_compare_with_a_target_and_both_switches_survives_libreoffice(
    soffice: str, tmp_path: Path
) -> None:
    """CONTRACT G24's witness: a Compare slide fed by two schedules, its driving-slack target set
    and both switches on, exported by the program, re-saved by Impress AS A DECK and dropped on the
    program's own restore comes back as the session that was exported — every attribute of the
    slide (:func:`_slide_of`), the schedule documents field for field but the two no record
    carries (the schedule itself and its digest) — and says nothing of rebuilding it from its
    shapes. The record (format 4: the per-row values, the fields' keys and labels, the left-out
    task, the pair's state) came through byte for byte, and the alt text — which now carries each
    task's shape and percent (G27) — did what this LibreOffice was measured doing to an Excel
    list's (:func:`_check_alt_text`).

    Seen red: under a restore that loses the change switch (the twin below, on every CI leg); and
    under a record writer that drops the pair's state (the stage's notes)."""
    st = _schedule_compare_session()
    _check_schedule_session(st)
    written = _exported(st, "compare")
    resaved = _resaved(soffice, written, tmp_path)
    _check_restore(resaved, written, st, "compare")
    record = payload_bytes(build_payload(st, "compare", program=NAME, today=st.onepager_today))
    assert read_pptx(written).payload == record, "the deck as written lacks the record"
    assert read_pptx(resaved).payload == record, "the record came back changed"
    assert b'"derived":"schedule"' in record and b'"target":17' in record
    _check_alt_text(read_pptx(resaved), read_pptx(written), _lo_version(soffice))


def test_mutation_a_schedule_slide_restored_without_its_driving_slack_state_is_caught() -> None:
    """MUTATION, no LibreOffice needed: the restore check holds a schedule's slide to the session
    it was exported from. The deck itself passes; a program whose restore forgets the change
    switch (the pair's state, G23) fails it by name, the two documents named; and the comparison
    blanks only what no record carries — a document that lost a left-out task is seen."""
    st = _schedule_compare_session()
    written = _exported(st, "compare")
    _check_restore(written, written, st, "compare")
    back, said = _restored(written, "timeline")
    assert not isinstance(said, str), said
    for slot in ("onepager_prior", "onepager_current"):
        live, again = getattr(st, slot), getattr(back, slot)
        assert live != again  # the digest: a record never carries it
        # DD (R-88 L1): this session TYPES its data date, so no status date is recorded either.
        # RE-PINNED BY NAME (DD-v3 §8 P4, ruled R-180 Q5b); the old line was:
        #     assert dataclasses.replace(live, schedule=None, schedule_digest="") == again
        assert st.onepager_today is not None and live.status_date is not None
        assert again.status_date is None
        assert (
            dataclasses.replace(live, schedule=None, schedule_digest="", status_date=None) == again
        )
    doc = back.onepager_current
    assert doc is not None
    back.onepager_current = dataclasses.replace(doc, left_out=doc.left_out[1:])
    assert _differing(_slide_of(back), _slide_of(st)) == ["onepager_current"]
    real = actions.restore_payload

    def forgetful(session: LodestarState, payload: dict[str, object], **more: object) -> Restored:
        got: Restored = real(session, payload, **more)
        for name in ("onepager_prior", "onepager_current"):
            kept = getattr(session, name)
            slack = dataclasses.replace(kept.slack, show_change=False)
            setattr(session, name, dataclasses.replace(kept, slack=slack))
        return got

    with pytest.MonkeyPatch.context() as broken:
        broken.setattr(actions, "restore_payload", forgetful)
        with pytest.raises(
            AssertionError,
            match=r"AS WRITTEN does not restore .*\['onepager_prior', 'onepager_current'\]",
        ):
            _check_restore(written, written, st, "compare")
    _check_restore(written, written, st, "compare")  # the program is whole again


# ── the same checks, broken on purpose with no LibreOffice in sight (every CI leg runs these) ──

_RECORD_PART = re.compile(r"^customXml/item\d*\.xml$")
_SLIDE_PART = re.compile(r"^ppt/slides/slide\d+\.xml$")


def _repacked(data: bytes, edit: Callable[[str, bytes], bytes | None]) -> bytes:
    """The package with every member passed through ``edit`` — ``None`` drops the member."""
    out = io.BytesIO()
    with (
        zipfile.ZipFile(io.BytesIO(data)) as src,
        zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst,
    ):
        for info in src.infolist():
            blob = edit(info.filename, src.read(info.filename))
            if blob is not None:
                dst.writestr(info.filename, blob)
    return out.getvalue()


def _without_record(data: bytes) -> bytes:
    """What a re-save that does not carry the custom XML part hands back: the part, its
    properties, its relationships, its content-type Override and the relationship that points at
    it, all gone — from this writer's package, which relates the part from the presentation, and
    from LibreOffice's, which relates it from the package root (measured on 24.2 and 26.2)."""

    def edit(name: str, blob: bytes) -> bytes | None:
        if name.startswith("customXml/"):
            return None
        if name == "[Content_Types].xml":
            return re.sub(rb'<Override PartName="/customXml/[^>]*/>', b"", blob)
        if name.endswith(".rels"):
            return re.sub(rb"<Relationship [^>]*customXml[^>]*/>", b"", blob)
        return blob

    return _repacked(data, edit)


def _without_alt_text(data: bytes, *prefixes: str) -> bytes:
    """What a re-save that drops alt text hands back: no ``descr`` attribute left on any shape
    whose record starts with one of ``prefixes`` (:data:`ITEM_DESCR`, :data:`SETTINGS_DESCR`)."""
    kinds = b"|".join(re.escape(p.encode("utf-8")) for p in prefixes)
    descr = re.compile(rb' descr="(?:' + kinds + rb')[^"]*"')
    return _repacked(
        data, lambda name, blob: descr.sub(b"", blob) if _SLIDE_PART.match(name) else blob
    )


def _with_bytes_swapped(data: bytes, member: re.Pattern[str], old: bytes, new: bytes) -> bytes:
    """``old`` -> ``new`` in every member ``member`` matches. A swap that found nothing to swap
    is a mutation that did not happen, and fails here rather than passing for a kill."""
    hits = 0

    def edit(name: str, blob: bytes) -> bytes | None:
        nonlocal hits
        if member.match(name):
            hits += blob.count(old)
            return blob.replace(old, new)
        return blob

    out = _repacked(data, edit)
    assert hits, f"nothing to mutate: {old!r} is in no member matching {member.pattern}"
    return out


def test_the_sessions_exported_here_exercise_every_attribute_a_restore_writes() -> None:
    """The yardsticks, checked: each session really sets what its docstring says (an upload the
    reader refused, or a window it did not take, would leave an attribute at its default — and a
    restore compared default against default proves nothing); the comparison's exclusions name
    attributes the program's state actually has; and between them the two sessions set EVERY
    attribute of the slide, so one the program gains later fails here by name until a session
    gives it a value or it is named as not the slide."""
    fields = {f.name for f in dataclasses.fields(LodestarState)}
    assert fields >= _NOT_THE_SLIDE, sorted(_NOT_THE_SLIDE - fields)
    fresh = _slide_of(LodestarState())
    unexercised = set(fresh) - (_SET_BY["timeline"] | _SET_BY["compare"]) - set(_ELSEWHERE)
    assert not unexercised, f"no session here sets {sorted(unexercised)}"
    assert set(_ELSEWHERE) <= set(fresh), sorted(set(_ELSEWHERE) - set(fresh))
    for page, build in _SESSIONS.items():
        st = build()
        assert set(_differing(_slide_of(st), fresh)) == _SET_BY[page], page
        assert st.onepager_risks is not None and len(st.onepager_risks.risks) == 2
    timeline, compare = _timeline_session(), _compare_session()
    doc = timeline.onepager
    assert doc is not None and doc.uid_column == "B"
    # five items read, one row skipped by name, and the last milestone outside the date window
    assert [it.uid for it in doc.items] == ["101", "0102", "WP-7", "104", "106"]
    assert len(doc.problems) == 1 and "Readiness review" in doc.problems[0], doc.problems
    assert (
        timeline.onepager_window is not None and doc.items[-1].start > timeline.onepager_window[1]
    )
    assert len(timeline.onepager_links) == 2 and len(compare.onepager_compare_links) == 1
    assert compare.onepager_prior is not None and len(compare.onepager_prior.items) == 4


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_mutation_a_deck_whose_record_is_gone_or_changed_fails_the_restore_check(
    page: str,
) -> None:
    """MUTATION — the restore check itself, with three decks that must fail it and one that must
    not. They stand in for a re-save (no LibreOffice wrote them): what is proved here is that the
    check can go red, by name, on every CI leg; that a LibreOffice re-save passes it is the run
    above."""
    st = _SESSIONS[page]()
    written = _exported(st, page)
    _check_restore(written, written, st, page)  # the deck itself passes
    as_written = read_pptx(written)
    # 1. the record part gone, the alt text intact: the slide is rebuilt from its shapes
    no_record = _without_record(written)
    assert read_pptx(no_record).payload is None and read_pptx(no_record).items == as_written.items
    with pytest.raises(AssertionError, match=f"fell back to the shapes: .*{_REBUILT}"):
        _check_restore(no_record, written, st, page)
    # 2. the record part AND the alt text gone: nothing in the deck carries the slide
    bare = _without_alt_text(no_record, ITEM_DESCR, SETTINGS_DESCR)
    assert read_pptx(bare).problem != ""
    with pytest.raises(AssertionError, match="not restored at all: Nothing restored"):
        _check_restore(bare, written, st, page)
    # 3. the record itself changed — one task renamed inside the part: no word of the restore's
    #    sentence moves, and the comparison names the list
    renamed = _with_bytes_swapped(
        written, _RECORD_PART, b'"Preliminary design review"', b'"Renamed in the record"'
    )
    whose = "onepager" if page == "timeline" else "onepager_prior"
    with pytest.raises(AssertionError, match=f"restores a different slide: .*'{whose}'"):
        _check_restore(renamed, written, st, page)
    # THE TRUE-POSITIVE TWIN: the same rename inside an item shape's ALT TEXT, the record intact,
    # changes nothing — the restore reads the record first ...
    retold = _with_bytes_swapped(
        written,
        _SLIDE_PART,
        b"&quot;name&quot;: &quot;Preliminary design review&quot;",
        b"&quot;name&quot;: &quot;Renamed in the alt text&quot;",
    )
    assert "Renamed in the alt text" in [item["name"] for item in read_pptx(retold).items]
    _check_restore(retold, written, st, page)
    # ... and with the record gone as well, that rename is what comes back, SAID to be rebuilt
    back, said = _restored(_without_record(retold), page)
    assert not isinstance(said, str) and _REBUILT in said.message, said
    lists = (back.onepager, back.onepager_prior, back.onepager_current)
    names = {it.name for doc in lists if doc is not None for it in doc.items}
    assert "Renamed in the alt text" in names and "Preliminary design review" not in names


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_mutation_a_program_that_restores_wrongly_is_caught_whatever_the_resave_did(
    page: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION — the PROGRAM broken in memory, three ways, each caught by a part of the restore
    check that no re-saved deck alone can make fail:

    * a restore that is wrong the SAME way for every deck (here it forgets the title) leaves the
      re-saved deck and the deck as written agreeing with each other — only the yardstick, the
      session that was exported, says both are wrong;
    * a restore that refuses every deck is named as the program's refusal, not the re-save's;
    * a program that REWORDS its rebuild sentence leaves :data:`_REBUILT` matching nothing. The
      check still fails, because the restore says something else of a deck without its record
      than of the deck as written — and the twin that holds those words to the program goes red
      with it, so the stale words are found rather than trusted."""
    st = _SESSIONS[page]()
    written = _exported(st, page)
    no_record = _without_record(written)
    _check_restore(written, written, st, page)
    real = actions.restore_payload

    def forgetful(session: LodestarState, payload: dict[str, object], **more: object) -> Restored:
        got: Restored = real(session, payload, **more)
        session.onepager_title = session.onepager_compare_title = ""
        return got

    with monkeypatch.context() as broken:
        broken.setattr(actions, "restore_payload", forgetful)
        with pytest.raises(
            AssertionError, match=r"AS WRITTEN does not restore .*\['onepager_\w*title'\]"
        ):
            _check_restore(written, written, st, page)
    with monkeypatch.context() as broken:
        broken.setattr(actions, "sniff_export", lambda data: "")
        with pytest.raises(AssertionError, match="the deck as written was refused"):
            _check_restore(written, written, st, page)
    with monkeypatch.context() as broken:
        broken.setattr(
            actions, "_from_shapes", lambda page, ids=False: " Read back off its shapes."
        )
        _back, said = _restored(no_record, page)
        assert not isinstance(said, str) and _REBUILT not in said.message, said
        with pytest.raises(AssertionError, match="says something else of the re-saved deck"):
            _check_restore(no_record, written, st, page)
        with pytest.raises(AssertionError, match="Regex pattern did not match"):
            test_mutation_a_deck_whose_record_is_gone_or_changed_fails_the_restore_check(page)
    _check_restore(written, written, st, page)  # the program is whole again


def test_mutation_a_logic_link_that_came_back_relabelled_is_seen_by_the_comparison() -> None:
    """MUTATION: one label of one logic link changed, nothing else. :class:`Link`'s own ``==``
    does not see it (two links are the same link when their keys and type are) — so a comparison
    built on it could not fail for a link whose labels or identities came back wrong.
    :func:`_slide_of` opens every link to all its fields, and names the attribute."""
    st, other = _timeline_session(), _timeline_session()
    assert _differing(_slide_of(other), _slide_of(st)) == []
    first, *rest = other.onepager_links
    assert first.pred_label and first.pred_ident
    other.onepager_links = (dataclasses.replace(first, pred_label="another label"), *rest)
    assert other.onepager_links == st.onepager_links  # the blind spot, shown
    assert _differing(_slide_of(other), _slide_of(st)) == ["onepager_links"]
    other.onepager_links = (dataclasses.replace(first, pred_ident=("x",)), *rest)
    assert other.onepager_links == st.onepager_links
    assert _differing(_slide_of(other), _slide_of(st)) == ["onepager_links"]


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_mutation_the_alt_text_pin_fails_when_either_record_does_what_its_version_does_not(
    page: str,
) -> None:
    """MUTATION — the alt-text pin, record by record. Decks cut down by hand stand in for a
    re-save: all the alt text gone (what 24.2 was measured doing), none of it gone (26.2), and the
    two a version that treated the Title unlike the items would hand back. Each side of the gap
    passes only the deck it was measured producing; the Title assertions fail BY NAME on the decks
    that differ in the Title alone — which the pin, before it looked at the Title, let through."""
    data = _exported(_SESSIONS[page](), page)
    written = read_pptx(data)
    assert written.settings is not None and len(written.items) >= 5
    all_gone = read_pptx(_without_alt_text(data, ITEM_DESCR, SETTINGS_DESCR))
    title_gone = read_pptx(_without_alt_text(data, SETTINGS_DESCR))
    items_gone = read_pptx(_without_alt_text(data, ITEM_DESCR))
    assert (all_gone.settings, all_gone.items) == (None, [])
    assert (title_gone.settings, title_gone.items) == (None, written.items)
    assert (items_gone.settings, items_gone.items) == (written.settings, [])
    retitled = read_pptx(
        _with_bytes_swapped(
            data, _SLIDE_PART, b"&quot;page&quot;: &quot;", b"&quot;page&quot;: &quot;x"
        )
    )
    assert retitled.items == written.items and retitled.settings != written.settings
    assert retitled.settings is not None

    dropper, keeper = _ALT_TEXT_DROPPED_UP_TO, _ALT_TEXT_KEPT_FROM
    _check_alt_text(all_gone, written, dropper)  # what 24.2 was measured doing
    _check_alt_text(written, written, keeper)  # what 26.2 was measured doing
    # the Title alone doing the other thing — the two decks the item pin could not tell apart
    with pytest.raises(AssertionError, match="the Title's alt text was kept"):
        _check_alt_text(items_gone, written, dropper)
    with pytest.raises(AssertionError, match="the Title's alt text is gone"):
        _check_alt_text(title_gone, written, keeper)
    with pytest.raises(AssertionError, match="the Title's alt text came back changed"):
        _check_alt_text(retitled, written, keeper)
    # the item pin is as it was: it still fails on the items, on both sides
    for wrong in (title_gone, written):
        with pytest.raises(AssertionError, match="the item shapes' alt text"):
            _check_alt_text(wrong, written, dropper)
    for wrong in (items_gone, all_gone):
        with pytest.raises(AssertionError, match="the item shapes' alt text"):
            _check_alt_text(wrong, written, keeper)
    # a version between the two measured ones is refused whatever the deck did ...
    for deck in (all_gone, written):
        with pytest.raises(pytest.fail.Exception, match="between the two versions"):
            _check_alt_text(deck, written, (25, 2))
    # ... and a deck that carried no alt text to lose is no yardstick at all
    with pytest.raises(AssertionError, match="carries no alt text to judge"):
        _check_alt_text(all_gone, all_gone, dropper)


# ── the % complete after a name written right to left (LODESTAR 2.10, R-A196-8) ───────────────

#: In the PDF that LibreOffice makes of a deck: a white box, and right after it the text it is the
#: highlight of, in the finished part's colour: the glyphs of one run, as hex codes.
_NUM = r"[-\d.]+"
_TAG = re.compile(
    rf"\n1 1 1 rg\s+(?:{_NUM}\s+)+(?:re|[mlh][^A-Za-z]*(?:[lch]\s+[-\d.\s]*)*)\s*f\*?\s+"
    rf"q 0\.10[12]\d* 0\.10[12]\d* 0\.10[12]\d* rg\s+BT\s+(.*?)\bET\b",
    re.S,
)


def _tags_seen(pdf: bytes) -> list[str]:
    """Each number's white box as LibreOffice draws it, by the pattern of its glyphs read from the
    left (``A``: one that is there twice, the "3"): ``"AAB"`` is ``33%``, ``"BAA"`` is ``%33``,
    ``"AA"`` and ``"B"`` its two halves; the legend's bare "%" is a ``"B"`` too."""
    out = []
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", pdf, re.S):
        try:
            ops = zlib.decompress(m[1]).decode("latin-1")
        except zlib.error:
            continue
        for tag in _TAG.finditer(ops):
            codes = re.findall("..", "".join(re.findall(r"<([0-9A-Fa-f]+)>", tag[1])))
            out.append("".join("A" if codes.count(c) == 2 else "B" for c in codes))
    return out


def _right_to_left(soffice: str, tmp_path: Path) -> tuple[list[str], int, int]:
    """The boxes on ``look_kit``'s slides of such names, then how many bars and slides there are.
    The kits are imported here, never above: tests of theirs import THIS module."""
    folder = str(Path(__file__).resolve().parents[1] / "lodestar")
    if folder not in sys.path:
        sys.path.insert(0, folder)
    import look_kit as lk
    import timescale_kit

    deck = timescale_kit.deck_of(lk.timeline(lk.RIGHT_TO_LEFT), "timeline")
    src = tmp_path / "names.pptx"
    src.write_bytes(painter.render_onepager_deck_pptx(deck, marking=_MARKING, source="names.xml"))
    out = tmp_path / "out"
    out.mkdir(exist_ok=True)
    done = subprocess.run(
        [
            soffice,
            f"-env:UserInstallation=file://{tmp_path}/profile",
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            str(out),
            str(src),
        ],
        capture_output=True,
        text=True,
        timeout=_TIMEOUT,
        check=False,
    )
    made = out / "names.pdf"
    assert made.exists(), done.stderr
    return _tags_seen(made.read_bytes()), 10 * len(lk.RIGHT_TO_LEFT), len(deck.pages)


def test_the_number_after_a_name_written_right_to_left_is_one_white_box(
    soffice: str, tmp_path: Path
) -> None:
    """Arabic, Hebrew, both mixed with Latin, an Arabic digit: inside a bar, beside it, before it at
    the slide's edge, and wrapped. Red without the two marks: an Arabic name left the "33" in one
    white box on its left and the "%" in another on its right."""
    seen, bars, slides = _right_to_left(soffice, tmp_path)
    assert bars == 70 and sorted(seen) == ["AAB"] * bars + ["B"] * slides


def test_mutation_a_number_torn_by_its_name_is_named(
    soffice: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Without the two marks; and the Latin name of the same deck is read as one box all the same,
    so the instrument is not what is red."""
    monkeypatch.setattr(painter, "number_set_apart", lambda line, name: list(line))
    seen, _bars, slides = _right_to_left(soffice, tmp_path)
    assert seen.count("AA") >= 10 and seen.count("B") >= slides + 10
    assert seen.count("AAB") >= 10
