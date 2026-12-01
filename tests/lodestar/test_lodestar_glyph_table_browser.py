"""The committed advance tables, measured against the browser that paints the slide (ADR-0545).

Every width the One-Pager's layout reserves comes from ``reports/onepager_metrics.py``: one
advance per key for IBM Plex Sans 400 / 600 and Space Grotesk 600, the ordered pairs each face's
kerning WIDENS, and 0.6 em for IBM Plex Mono. The module's docstring says those numbers were
checked against Chromium in a scratch session; a scratch session is testimony. This module is
the measurement, committed: LODESTAR itself serves its vendored faces, Chromium sets every
string as SVG ``<text>`` at 1000 px — one pixel per font unit, so a length reads directly in
the table's units — and the tables are held to what was painted:

* **every key** of every face is its table advance (to a fifth of a unit);
* **every ordered pair** (11,025 per face): what the browser adds between the two glyphs, when
  it adds anything, is the table's widening for that pair — and the table widens no pair the
  browser does not (437, 434 and 40 pairs: the counts the tables were derived with);
* **the bound**: no string — 3,000 seeded strings of keys per face, and every swimlane name,
  item label and title of the seeded page-space population — is painted wider than
  ``text_width`` says;
* **IBM Plex Mono** is 600 on every key at the three weights the slide sets;
* a character the table does NOT carry but the vendored face does (an accented letter) is
  charged at least what it paints: over, never under.

Mutation twins (the table changed in memory, the same comparison red BY NAME): one advance nine
units short; one widening row dropped; the flat 0.52 em of LODESTAR 2.1; mono at 520 — and the
instrument itself: a face that never loaded is refused, not measured as its fallback.

The only skip is the suite's own module gate (no Python ``playwright``: the non-browser test
matrix); CI's browser job installs it and fails on any skip.
"""

from __future__ import annotations

import datetime as dt
import random
import socketserver
import threading
from collections.abc import Iterator
from functools import cache
from typing import Any

import pytest

from reports import page_space_population as pop
from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import onepager_metrics as om
from web.browser_chrome import chrome_kwargs

#: One pixel per font unit: a length in px IS a length in the tables' 1/1000 em.
PX = om.UNITS_PER_EM
#: The CSS font each table face is, on LODESTAR's own sheet.
FONTS = {
    om.SANS_400: f"400 {PX}px 'IBM Plex Sans'",
    om.SANS_600: f"600 {PX}px 'IBM Plex Sans'",
    om.DISPLAY_600: f"600 {PX}px 'Space Grotesk'",
}
#: The three weights the slide sets IBM Plex Mono in.
MONO_FONTS = tuple(f"{w} {PX}px 'IBM Plex Mono'" for w in (400, 600, 700))
#: How far a measured length may sit from an integer table value: Chromium lays text out in
#: 1/64-px steps (at 1000 px every key measured here is exact; the tolerance is for the step).
TOL = 0.2
#: The widening pairs each table was derived with (the module's docstring) — recounted below
#: from what the browser paints.
WIDENED = {om.SANS_400: 437, om.SANS_600: 434, om.DISPLAY_600: 40}
#: Characters outside :data:`om.KEYS` that the vendored Latin files DO carry.
ACCENTED = "éÉñüçÅØßœŒæÆ"

#: Load ``font``, then the advance of each string set as ONE SVG text run in it, in px. The
#: first element says whether the face is really the SHEET's: one of the document's own
#: ``@font-face`` faces of that family and weight, in status ``loaded``. (``document.fonts
#: .check`` alone will not do: it answers true for a family no rule declares — "nothing to
#: load" — and the text is then painted, and measured, in a fallback face.)
_MEASURE = """([font, strings]) => document.fonts.load(font).then(() => {
  const m = /^(\\d+) [\\d.]+px '([^']+)'$/.exec(font);
  const loaded = !!m && [...document.fonts].some(f =>
    f.family.replace(/['"]/g, '') === m[2] && String(f.weight) === m[1] && f.status === 'loaded');
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  const text = document.createElementNS(ns, 'text');
  text.setAttribute('style', 'font:' + font + ';white-space:pre');
  svg.appendChild(text); document.body.appendChild(svg);
  const out = strings.map(s => { text.textContent = s; return text.getComputedTextLength(); });
  svg.remove();
  return [loaded, out];
})"""


@pytest.fixture(scope="module")
def page() -> Iterator[Any]:
    """A page of LODESTAR's own studio (its sheet declares the vendored faces) in Chromium."""
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    srv = LodestarServer(0, LodestarState(), dt.date(2026, 11, 30))
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    pw = sync_playwright().start()
    browser = pw.chromium.launch(**chrome_kwargs())
    one = browser.new_page()
    one.goto(f"http://127.0.0.1:{srv.server_port}/onepager")
    try:
        yield one
    finally:
        browser.close()
        pw.stop()
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def measure(page: Any, font: str, strings: list[str]) -> list[float]:
    """The painted advance of each string in ``font`` — refused when the face did not load."""
    loaded, widths = page.evaluate(_MEASURE, [font, strings])
    assert loaded, f"{font} did not load: nothing here may be compared with a table"
    assert len(widths) == len(strings)
    return [float(w) for w in widths]


_CACHE: dict[str, tuple[dict[str, float], dict[str, float]]] = {}


def painted(page: Any, face: str) -> tuple[dict[str, float], dict[str, float]]:
    """``(key -> advance, ordered pair -> advance)`` as Chromium paints ``face`` — measured
    once per face for the whole module."""
    if face not in _CACHE:
        keys = list(om.KEYS)
        pairs = [a + b for a in om.KEYS for b in om.KEYS]
        singles = dict(zip(keys, measure(page, FONTS[face], keys), strict=True))
        doubles = dict(zip(pairs, measure(page, FONTS[face], pairs), strict=True))
        _CACHE[face] = (singles, doubles)
    return _CACHE[face]


# ── the comparisons (pure: a mutated table is judged by the same functions) ───────────────────


def key_problems(face: str, singles: dict[str, float]) -> list[str]:
    """Every key whose table advance is not what was painted."""
    return [
        f"{face} {key!r} (U+{ord(key):04X}): painted {got:g}, "
        f"the table says {om.advance_units(key, face)}"
        for key, got in singles.items()
        if abs(got - om.advance_units(key, face)) > TOL
    ]


def pair_problems(face: str, singles: dict[str, float], doubles: dict[str, float]) -> list[str]:
    """Every ordered pair whose painted widening is not the table's (none painted = 0)."""
    out = []
    for pair, got in doubles.items():
        added = max(0.0, got - singles[pair[0]] - singles[pair[1]])
        table = om.widening_units(pair[0], pair[1], face)
        if abs(added - table) > 2 * TOL:
            out.append(f"{face} {pair!r}: painted +{added:g}, the table says +{table}")
    return out


def bound_problems(face: str, strings: list[str], widths: list[float]) -> list[str]:
    """Every string painted WIDER than ``width_units`` says it can be."""
    return [
        f"{face} {s!r}: painted {got:g}, the bound is {om.width_units(s, face)}"
        for s, got in zip(strings, widths, strict=True)
        if got > om.width_units(s, face) + TOL
    ]


def _random_strings(face: str, n: int = 3000) -> list[str]:
    rng = random.Random(f"ADR-0545 glyph table {face}")
    return ["".join(rng.choice(om.KEYS) for _ in range(rng.randrange(3, 41))) for _ in range(n)]


@cache
def _population_strings() -> dict[str, list[str]]:
    """What the seeded page-space population actually sets in each face: every swimlane name
    (sans-600), every item label (sans-400) and every title line (display-600)."""
    names: set[str] = set()
    labels: set[str] = set()
    titles: set[str] = set()
    for case in (*pop.timeline_cases(), *pop.compare_cases()):
        lay, _expect = pop.build(case)
        names.update(line for lane in lay.lanes for line in lane.lines)
        labels.update(line for p in lay.items for line in (p.lines or [p.label]))
        titles.update(lay.title_lines)
    return {om.SANS_600: sorted(names), om.SANS_400: sorted(labels), om.DISPLAY_600: sorted(titles)}


# ── the tables are what Chromium paints ───────────────────────────────────────────────────────


@pytest.mark.parametrize("face", list(FONTS))
def test_every_key_of_the_table_is_the_advance_chromium_paints(page: Any, face: str) -> None:
    singles, _doubles = painted(page, face)
    assert len(singles) == len(om.KEYS) == 105
    assert key_problems(face, singles) == []
    # the three faces are three faces (a fallback would give them one width)
    assert singles["W"] == pytest.approx(om.advance_units("W", face), abs=TOL)


def test_the_three_faces_were_measured_as_three_different_faces(page: Any) -> None:
    w = {face: painted(page, face)[0]["W"] for face in FONTS}
    assert w == {om.SANS_400: 891.0, om.SANS_600: 949.0, om.DISPLAY_600: 892.0}


@pytest.mark.parametrize("face", list(FONTS))
def test_every_pair_chromium_widens_is_in_the_table_by_the_same_amount(
    page: Any, face: str
) -> None:
    singles, doubles = painted(page, face)
    assert len(doubles) == 105 * 105
    assert pair_problems(face, singles, doubles) == []
    # recounted from the paint: the pairs the browser widens are the pairs the table widens
    widened = [p for p, got in doubles.items() if got - singles[p[0]] - singles[p[1]] > 2 * TOL]
    assert len(widened) == WIDENED[face]
    assert sum(1 for p in doubles if om.widening_units(p[0], p[1], face) > 0) == WIDENED[face]
    # ... and the pairs it TIGHTENS — more of them than it widens — are simply not credited
    # (a bound, not a fit): the table charges those pairs nothing less than their two advances
    tightened = [p for p, got in doubles.items() if got - singles[p[0]] - singles[p[1]] < -2 * TOL]
    assert len(tightened) > len(widened), (len(tightened), len(widened))
    assert all(om.widening_units(p[0], p[1], face) == 0 for p in tightened)


@pytest.mark.parametrize("face", list(FONTS))
def test_no_string_is_painted_wider_than_text_width_says(page: Any, face: str) -> None:
    strings = _random_strings(face) + _population_strings()[face]
    assert len(strings) > 3200, len(strings)
    widths = measure(page, FONTS[face], strings)
    assert bound_problems(face, strings, widths) == []
    # the bound is tight where it should be: a run the face does not kern (a key it leaves
    # alone beside itself — found in the paint, not assumed) is painted EXACTLY its bound
    singles, doubles = painted(page, face)
    key = next(k for k in "Hno0x" if doubles[k + k] == pytest.approx(2 * singles[k], abs=TOL))
    plain = key * 12
    (got,) = measure(page, FONTS[face], [plain])
    assert got == pytest.approx(om.width_units(plain, face), abs=TOL)
    # ... and text_width is that bound in points
    assert om.text_width(plain, 10.0, face) == pytest.approx(got / PX * 10.0, abs=0.01)


def test_plex_mono_is_six_tenths_of_an_em_on_every_key_at_every_weight(page: Any) -> None:
    for font in MONO_FONTS:
        widths = measure(page, font, list(om.KEYS))
        off = [(k, w) for k, w in zip(om.KEYS, widths, strict=True) if abs(w - om.MONO_UNITS) > TOL]
        assert off == [], (font, off[:5])
    assert om.width_units("W", om.MONO) == om.width_units("i", om.MONO) == om.MONO_UNITS == 600
    # a string in the mono face: no kerning at all, so the model is exact
    text = "finish +48 cal d (3/28/28 to 5/15/28)"
    (got,) = measure(page, MONO_FONTS[0], [text])
    assert got == pytest.approx(om.width_units(text, om.MONO), abs=TOL)


@pytest.mark.parametrize("face", list(FONTS))
def test_a_character_outside_the_table_is_charged_at_least_what_it_paints(
    page: Any, face: str
) -> None:
    """An accented letter the vendored file carries is over-charged, never under — alone and
    between two widening neighbours."""
    assert not set(ACCENTED) & set(om.KEYS)
    alone = measure(page, FONTS[face], list(ACCENTED))
    assert all(om.advance_units(ch, face) == om.UNKNOWN_UNITS[face] for ch in ACCENTED)
    assert max(alone) <= om.UNKNOWN_UNITS[face], dict(zip(ACCENTED, alone, strict=True))
    assert min(alone) > 200  # they were painted as glyphs, not as nothing
    words = [f"({ch}j" for ch in ACCENTED] + [f"r{ch}\u2019" for ch in ACCENTED]
    assert bound_problems(face, words, measure(page, FONTS[face], words)) == []


# ── mutation twins: the table broken in memory, the same comparisons red by name ──────────────


def test_mutation_an_advance_nine_units_short_is_named(
    page: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: IBM Plex Sans 600's ``W`` 949 -> 940 — the key comparison names the key, and
    the bound names a swimlane name the layout would then under-reserve."""
    singles, _doubles = painted(page, om.SANS_600)
    assert key_problems(om.SANS_600, singles) == []
    short = dict(om._ADVANCE[om.SANS_600], W=940)
    monkeypatch.setitem(om._ADVANCE, om.SANS_600, short)
    assert key_problems(om.SANS_600, singles) == [
        "sans-600 'W' (U+0057): painted 949, the table says 940"
    ]
    # ... and the bound a layout reserves by: a run of that key is painted past it
    (got,) = measure(page, FONTS[om.SANS_600], ["WWWW"])
    assert bound_problems(om.SANS_600, ["WWWW"], [got]) == [
        f"sans-600 'WWWW': painted {got:g}, the bound is {om.width_units('WWWW', om.SANS_600)}"
    ]
    assert got - om.width_units("WWWW", om.SANS_600) == pytest.approx(36, abs=TOL)


def test_mutation_a_dropped_widening_row_is_named(
    page: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: the ``(j`` widening (64 units in IBM Plex Sans 600 — "(joint)") dropped: the
    pair comparison names the pair, and a label with it is painted past its bound."""
    singles, doubles = painted(page, om.SANS_600)
    assert om.widening_units("(", "j", om.SANS_600) == 64
    fewer = {k: v for k, v in om._WIDEN[om.SANS_600].items() if k != "(j"}
    monkeypatch.setitem(om._WIDEN, om.SANS_600, fewer)
    assert pair_problems(om.SANS_600, singles, doubles) == [
        "sans-600 '(j': painted +64, the table says +0"
    ]
    # ... and the pair is then painted 64 units past what the table reserves for it
    (got,) = measure(page, FONTS[om.SANS_600], ["(j"])
    assert bound_problems(om.SANS_600, ["(j"], [got]) == [
        f"sans-600 '(j': painted {got:g}, the bound is {om.width_units('(j', om.SANS_600)}"
    ]
    assert got - om.width_units("(j", om.SANS_600) == pytest.approx(64, abs=TOL)


def test_mutation_the_flat_half_em_of_lodestar_2_1_is_under_on_real_names(
    page: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: every glyph charged 520 units (``chars x size x 0.52``, the model the tables
    replaced) — the bound fails on the population's own swimlane names, by name."""
    flat = dict.fromkeys(om.KEYS, 520)
    monkeypatch.setitem(om._ADVANCE, om.SANS_600, flat)
    monkeypatch.setitem(om._WIDEN, om.SANS_600, {})
    caps = "INTEGRATED PROPULSION AND CRYOGENIC FLUID MANAGEMENT"
    names = [*pop.WORD_40, caps, pop.LANE_90]
    widths = measure(page, FONTS[om.SANS_600], names)
    under = bound_problems(om.SANS_600, names, widths)
    # both 40-character words and the all-capitals name are painted wider than 0.52 em a
    # glyph (the capitals by 15 %); the mixed-case 90-character name happens not to be
    assert [u.split(":")[0] for u in under] == [f"sans-600 {n!r}" for n in names[:3]], under
    assert widths[2] / om.width_units(caps, om.SANS_600) > 1.15


def test_mutation_a_narrower_mono_is_named(page: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    """MUTATION: the mono face modelled at 520 units a glyph (the 0.52 of LODESTAR 2.1): the
    summary line the model then calls 19.2 em is painted 22.2 em wide."""
    text = "finish +48 cal d (3/28/28 to 5/15/28)"
    (got,) = measure(page, MONO_FONTS[0], [text])
    assert bound_problems(om.MONO, [text], [got]) == []
    monkeypatch.setattr(om, "MONO_UNITS", 520)
    assert bound_problems(om.MONO, [text], [got]) == [
        f"mono {text!r}: painted {len(text) * 600}, the bound is {len(text) * 520}"
    ]


def test_mutation_a_face_the_sheet_does_not_carry_is_refused_not_measured(page: Any) -> None:
    """MUTATION of the instrument: a face the sheet does not declare, and a weight it does not
    declare for a family it does. Chromium paints either in a fallback and returns plausible
    numbers — and ``document.fonts.check`` calls both loaded; ``measure`` refuses, by name."""
    for font in (f"400 {PX}px 'No Such Face 0545'", f"900 {PX}px 'IBM Plex Sans'"):
        with pytest.raises(AssertionError, match=r"did not load"):
            measure(page, font, ["W"])
        # ... which is not vacuous: the page really would have measured it — as something else
        loaded, widths = page.evaluate(_MEASURE, [font, ["W"]])
        assert loaded is False and widths[0] > 0
        assert page.evaluate("f => document.fonts.check(f)", font) is True
    undeclared = page.evaluate(_MEASURE, [f"400 {PX}px 'No Such Face 0545'", ["W"]])[1][0]
    assert abs(undeclared - om.advance_units("W", om.SANS_400)) > TOL  # a fallback's W, not ours
