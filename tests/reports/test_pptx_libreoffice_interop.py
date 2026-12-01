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
"""

from __future__ import annotations

import datetime as dt
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from schedule_forensics.reports.onepager import OnePagerDoc, OnePagerItem, build_layout
from schedule_forensics.reports.onepager_compare import build_compare_layout, compare_onepager_docs
from schedule_forensics.reports.pptx import render_onepager_compare_pptx, render_onepager_pptx
from schedule_forensics.reports.pptx_read import read_pptx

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
_ALT_TEXT_DROPPED_UP_TO: tuple[int, int] = (24, 2)
_ALT_TEXT_KEPT_FROM: tuple[int, int] = (26, 2)


def _parse_lo_version(said: str) -> tuple[int, int]:
    """``(major, minor)`` out of what ``soffice --version`` prints (``LibreOffice 24.2.7.2 …``)."""
    found = re.search(r"\b(\d+)\.(\d+)(?:\.\d+)*\b", said)
    assert found is not None, f"no version in what LibreOffice printed: {said!r}"
    return int(found[1]), int(found[2])


def _resave_keeps_alt_text(version: tuple[int, int]) -> bool:
    """Whether a deck re-saved by this LibreOffice is expected to come back WITH its item shapes'
    alt text — read off the two measured versions, and a failure for any version between them."""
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
    captured), each side of the gap gives its measured answer, and the gap is a failure."""
    assert _parse_lo_version("LibreOffice 24.2.7.2 420(Build:2)") == (24, 2)
    assert _parse_lo_version("LibreOffice 26.2.7.3\n") == (26, 2)
    assert _resave_keeps_alt_text((7, 6)) is False and _resave_keeps_alt_text((24, 2)) is False
    assert _resave_keeps_alt_text((26, 2)) is True and _resave_keeps_alt_text((26, 8)) is True
    for unmeasured in ((24, 8), (25, 2), (25, 8)):
        with pytest.raises(pytest.fail.Exception, match="between the two versions"):
            _resave_keeps_alt_text(unmeasured)
    with pytest.raises(AssertionError, match="no version"):
        _parse_lo_version("soffice: command not found")


def test_libreoffice_resave_keeps_the_record_and_the_alt_text_as_its_version_was_measured(
    soffice: str, tmp_path: Path
) -> None:
    """ADR-0544: a deck that carries the session is re-saved by Impress AS A DECK
    (``--convert-to pptx``) and read back. The custom XML part is what carries a slide through a
    LibreOffice re-save — it survives on every version measured, and the restore reads IT. The
    alt text on the item shapes is the fallback, and what LibreOffice's export does with it
    depends on the version (:data:`_ALT_TEXT_DROPPED_UP_TO` / :data:`_ALT_TEXT_KEPT_FROM`): 24.2
    DROPS it on every item shape (0 of 5 records came back), 26.2 KEEPS it (5 of 5, each equal to
    the record as written). Both facts are pinned to the version this run's LibreOffice says it
    is, so a LibreOffice that changes either, or stops keeping the part, moves this test on
    purpose. (PowerPoint: the operator's own verification of 2026-10-02, on a 2.1 deck.) The
    output lands in a directory of its own so the input is never overwritten, and the artifact is
    the verdict (``soffice`` exits 0 on a refusal — see the module doc)."""
    lay = build_layout(list(_items(0)), _TODAY, "Program One-Pager", "Prepared 2026-06-15")
    settings = {"page": "timeline", "title": "Program One-Pager", "links": [], "sources": {}}
    src = tmp_path / "carrier.pptx"
    src.write_bytes(
        render_onepager_pptx(
            lay,
            marking=_MARKING,
            source="Source: probe.xlsx · 5 items",
            payload=b'{"lodestar":{"format":1,"page":"timeline"}}',
            settings=settings,
        )
    )
    outdir = tmp_path / "resaved"
    outdir.mkdir()
    produced = outdir / "carrier.pptx"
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
    deck = read_pptx(produced.read_bytes())
    found = {
        "payload": deck.payload is not None,
        "settings": deck.settings is not None,
        "items": len(deck.items),
        "notes": deck.notes,
    }
    assert deck.problem == "", (deck.problem, found)
    # the record survives the re-save: the restore reads THIS, never the alt text
    assert deck.payload == b'{"lodestar":{"format":1,"page":"timeline"}}', found
    # the deck AS WRITTEN carries one alt-text record per row — the yardstick for what came back
    written = read_pptx(src.read_bytes()).items
    assert [item["name"] for item in written] == [name for _lane, name, *_rest in _ROWS]
    said_version = subprocess.run(
        [soffice, "--version"], capture_output=True, timeout=_TIMEOUT, check=False
    ).stdout.decode("utf-8", "replace")
    version = _parse_lo_version(said_version)
    found["libreoffice"] = version
    if _resave_keeps_alt_text(version):
        # measured from 26.2: every item shape comes back with its record, unchanged
        assert deck.items == written, found
    else:
        # measured up to 24.2: the item shapes come back with no LODESTAR alt text
        assert deck.items == [], found
