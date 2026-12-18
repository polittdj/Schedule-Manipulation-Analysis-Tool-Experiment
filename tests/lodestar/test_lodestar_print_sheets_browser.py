"""Every sheet a LODESTAR deck prints carries the session's marking — on any paper, at any scale
(LODESTAR 2.5, lane P, P1: E-04-F1 and E-02-F1; LEAD-RULINGS R-79, R-89, R-100 Q2, R-169).

Before lane P a deck of K slides (K >= 2) printed each slide on a sheet 7.3 in high whatever the
paper — one landscape sheet on Letter and on A4 at 100 %, and on anything shorter or larger in
scale the slide ran over two sheets: A5, Executive, B5, Statement, Letter at 120 / 130 % and A4 at
110 % printed 7 sheets for 3 slides, two of them with NO marking strip; Letter at 106 / 110 % and
A4 at 103 % printed 6, each with ONE strip; A6 at 200 % printed 14 (E-04-F1, confirmed by two
verifiers; measured again here, red on the tree before the change). Now a deck's sheet is the
page area's height after the paper, the margins and the scale (``100vh`` in print), so ONE slide
is ONE sheet. What is held, on the PRINTED PDF read by the repo's std-lib reader (``_Paper``; CI
has no poppler):

* **W1** — a deck of three slides (the 130-row list) and a SCHEDULE's deck of two (the committed
  twin ``00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp`` through the page's own upload door and
  fields form; Java-gated like ``test_lodestar_server.py``'s ``_needs_java``: a skip of it on CI
  is a finding, R-85's rule) print EXACTLY K sheets on every paper and scale of :data:`CASES`, and
  every sheet carries two strips that READ the marking and ONE source line — the page's own line
  (``LSStudio.state().source``), not a prefix.
* **W2** — the same on an UNCLASSIFIED session, on a Compare deck of three, and in the four views.
* **W3** — ONE slide (the fixed print zone, untouched by lane P) prints one marked sheet on every
  case of W1 (a regression guard: green before the change and after).
* **W4** — on Letter and A4 at 100 % (where the old 7.3 in sheet fitted) the deck prints the same
  words, in the same order, on the same K sheets as the old rule — served IN MEMORY as the oracle
  (not the geometry: every line of a deck sheet moves by design, R-169 Q-d).
* **W5** (E-02-F1) — each strip's ink is READ on the paper against its own ground AS PRINTED with
  "Background graphics" OFF (``print_background=False``): at least 4.5 : 1, on a deck and on one
  slide, CUI and Unclassified. Before this module no test read it: a deck strip that lost its
  ``print-color-adjust`` passed every print test.

A strip is read by JOINING the lines that lie inside its own colour band: at A6 150 / 200 % and
A5 200 % a strip's text wraps onto two lines and is whole on the sheet (a one-line reader reads
it as unmarked there; R-169 Q-e keeps A6 200 % in the matrix). The marking strings come from
``htmlkit``; the strip colours (the design handoff's purple and green) are TYPED here.

The print route is CI's: the headless shell (``chrome_kwargs()``), ``beforeprint`` dispatched
under print media, ``page.pdf()`` at an explicit landscape size and scale. The real print dialog
(Margins None / Minimum, "Selection only") cannot run on CI; lane P's verifiers run it headed.
Each load-bearing check has a ``test_mutation_*`` twin: the served stylesheet rewritten IN MEMORY
(the server's asset table, never the file on disk) and the same check red by name.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import re
import shutil
import socketserver
import sys
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reports"))
import test_onepager_deck_exports as dx

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING
from web.browser_chrome import chrome_kwargs
from web.test_cui_marking_every_sheet_browser import _composite, _contrast, _norm, _Paper

TODAY = dt.date(2026, 9, 30)
VIEWS = ("dark", "bright", "contrast", "console")
ROOT = Path(__file__).resolve().parents[2]
#: The committed twin of the operator's reference schedule (non-CUI, ADR-0152).
TWIN = ROOT / "00_REFERENCE_INTAKE" / "mpp" / "Large_Test_File.mpp"
#: The twin's fields the page's form maps (read off its own lists): swimlane Text9 ("IPT/ SUB"),
#: include Flag9 ("Handoff") — two slides.
TWIN_LANE, TWIN_INCLUDE = "ext:188743749", "ext:188743760"

#: Landscape papers, (width, height) in inches.
PAPERS = {
    "Letter": (11.0, 8.5),
    "A4": (11.69, 8.27),
    "A5": (8.27, 5.83),
    "Executive": (10.5, 7.25),
    "B5": (9.84, 6.93),
    "Statement": (8.5, 5.5),
    "A6": (5.83, 4.13),
}
#: E-04-F1's matrix: every paper and scale its verifiers printed (and A6 at 100 / 200 %).
CASES = (
    ("Letter", 1.0),
    ("A4", 1.0),
    ("A5", 1.0),
    ("Executive", 1.0),
    ("B5", 1.0),
    ("Statement", 1.0),
    ("Letter", 1.2),
    ("Letter", 1.3),
    ("A4", 1.1),
    ("Letter", 1.06),
    ("Letter", 1.1),
    ("A4", 1.03),
    ("A6", 1.0),
    ("A6", 2.0),
)
#: The strips' grounds — TYPED (``lodestar_shell._MARKING_COLOURS``: #502b85 / #007a33).
GROUND = {
    CUI_MARKING: (0x50 / 255, 0x2B / 255, 0x85 / 255),
    UNCLASSIFIED_MARKING: (0x00 / 255, 0x7A / 255, 0x33 / 255),
}
#: WCAG AA for the strip's text (9 pt bold is not "large").
AA = 4.5
CSS = "lodestar_studio.css"
#: The deck sheet's rule before lane P — the oracle of W4 and the ``m7in`` twin.
NEW_SHEET = ".ls-print-page{height:100vh;box-sizing:border-box;overflow:hidden;"
OLD_SHEET = ".ls-print-page{height:7.3in;"


# ── the server, the page, the print ─────────────────────────────────────────────────────────


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


Patch = tuple[tuple[str, str, str], ...]


@contextlib.contextmanager
def serving(state: LodestarState, patch: Patch = ()) -> Iterator[str]:
    """A LODESTAR server holding ``state``; ``patch`` rewrites a served asset IN MEMORY
    (``(name, old, new)``, each anchor asserted present) — a mutation of what the browser runs,
    never of the file on disk."""
    srv = LodestarServer(0, state, TODAY)
    for name, old, new in patch:
        data, ct = srv.assets[name]
        assert old.encode() in data, f"the mutation's anchor moved in {name}: {old!r}"
        srv.assets[name] = (data.replace(old.encode(), new.encode()), ct)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{srv.server_port}"
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def open_page(
    browser: Any,
    url: str,
    *,
    view: str = "dark",
    init: str = "",
    scripts: bool = True,
    example: bool = False,
) -> Any:
    """A fresh context and page on ``url`` in ``view`` (the tour marked seen); ``init`` runs
    before any of the page's scripts; ``example`` loads the page's own example by its button."""
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, java_script_enabled=scripts)
    seed = (
        f"try {{ localStorage.setItem('lodestar-view', '{view}');"
        " sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
    )
    ctx.add_init_script(init + "\n" + seed)
    page = ctx.new_page()
    page.goto(url)
    if example:
        page.click("main [data-ls-example]")
        page.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
    elif scripts and "/launch" not in url:
        page.wait_for_function("() => !!window.LSStudio")
        # A deck's page carries no ``pages``: it asks ``/api/state`` for them once, AFTER boot,
        # and until that answer lands a print is the one-slide zone — ONE sheet, slide 1 of K
        # (CI 2026-12-18, [pair]: "Letter: prints 1 sheets, not 3"; reproduced by delaying that
        # answer). Every print here is of the page that HOLDS its deck.
        page.wait_for_function(
            "() => { const S = LSStudio.state();"
            " return !!S.pages || (S.continued || []).length < 2; }"
        )
    return page


def load_twin(page: Any) -> None:
    """The committed twin through the REAL upload door (``#lsFile``), then the page's own fields
    form: swimlane Text9, include Flag9 — a schedule's deck of two slides."""
    page.set_input_files("#lsFile", str(TWIN))
    page.wait_for_function("() => !!document.getElementById('lsInclude')", timeout=180_000)
    page.evaluate(
        """([lane, flag]) => { document.getElementById('lsLane').value = lane;
        document.getElementById('lsInclude').value = flag;
        document.getElementById('lsFieldsForm').requestSubmit(); }""",
        [TWIN_LANE, TWIN_INCLUDE],
    )
    page.wait_for_function(
        "() => window.LSStudio && (LSStudio.state().pages || []).length === 2", timeout=60_000
    )


def printed(page: Any, paper: str, scale: float = 1.0, *, background: bool = False) -> bytes:
    """The page printed as CI can print it: ``beforeprint`` under print media (the studio builds
    its sheets on it), ``page.pdf()`` at the landscape ``paper`` and ``scale``, ``afterprint``."""
    width, height = PAPERS[paper]
    page.emulate_media(media="print")
    page.evaluate("() => dispatchEvent(new Event('beforeprint'))")
    pdf = page.pdf(
        width=f"{width}in", height=f"{height}in", scale=scale, print_background=background
    )
    page.evaluate("() => dispatchEvent(new Event('afterprint'))")
    page.emulate_media(media="null")  # the emulation OFF: ``None`` would leave print media on (P-6)
    return bytes(pdf)


# ── the reader ──────────────────────────────────────────────────────────────────────────────


def _near(a: tuple[float, ...], b: tuple[float, ...], tol: float = 0.03) -> bool:
    return all(abs(x - y) <= tol for x, y in zip(a, b, strict=True))


def strips(sheet: Any, marking: str) -> list[tuple[float, float, str]]:
    """Each band of the marking's ground on ``sheet``, top first, with the text of every line
    whose baseline lies inside it JOINED (a strip wrapped onto two lines reads whole)."""
    bands = sorted(
        {(round(a, 1), round(b, 1)) for a, b, rgb in sheet.fills if _near(rgb, GROUND[marking])}
    )
    lines = sorted(sheet.lines.items())
    return [
        (a, b, "".join(text for y, (text, _ink) in lines if a - 0.5 <= y <= b + 0.5))
        for a, b in bands
    ]


def sheet_text(sheet: Any) -> str:
    """Every line of ``sheet``, top to bottom, joined and normalised (``_norm``)."""
    return _norm("".join(text for _y, (text, _ink) in sorted(sheet.lines.items())))


def sheet_faults(pdf: bytes, marking: str, source: str, k: int) -> list[str]:
    """What is wrong with a deck's print of K slides: the sheet count, and on every sheet two
    strips that read ``marking`` (joined) and ONE ``source`` line — each fault by name."""
    sheets = _Paper(pdf).sheets
    faults = [] if len(sheets) == k else [f"prints {len(sheets)} sheets, not {k}"]
    for n, sheet in enumerate(sheets, 1):
        read = strips(sheet, marking)
        whole = [text for _a, _b, text in read if _norm(text) == _norm(marking)]
        if len(whole) != 2:
            faults.append(f"sheet {n}: {len(whole)} strips read the marking, not 2")
        found = sheet_text(sheet).count(_norm(source))
        if found != 1:
            faults.append(f"sheet {n}: {found} source lines, not 1")
    return faults


def strip_inks(pdf: bytes, marking: str) -> list[tuple[int, float]]:
    """``(sheet, contrast)`` of every line inside a strip band: its ink as printed (its fill
    alpha laid over the ground) against the LAST fill under its baseline — the ground the sheet
    shows there, or white where nothing is filled."""
    out: list[tuple[int, float]] = []
    for n, sheet in enumerate(_Paper(pdf).sheets, 1):
        for a, b, _text in strips(sheet, marking):
            for y, (_line, ink) in sorted(sheet.lines.items()):
                if not a - 0.5 <= y <= b + 0.5:
                    continue
                grounds = [rgb for top, bottom, rgb in sheet.fills if top <= y <= bottom]
                ground = grounds[-1] if grounds else (1.0, 1.0, 1.0)
                printed_ink = _composite(ink, sheet.alphas[y], ground)
                out.append((n, round(_contrast(printed_ink, ground), 2)))
    return out


def ink_faults(pdf: bytes, marking: str, k: int) -> list[str]:
    """Every sheet's two strips READ on the paper, their ink at least :data:`AA` on its own
    ground as printed — each fault by name."""
    faults = []
    inks = strip_inks(pdf, marking)
    for n in range(1, k + 1):
        mine = [ratio for sheet, ratio in inks if sheet == n]
        if not mine:
            faults.append(f"sheet {n}: no strip line on the paper")
        faults += [f"sheet {n}: strip ink {r} : 1" for r in mine if r < AA]
    return faults


def _state(page: Any) -> dict[str, Any]:
    return dict(page.evaluate("() => LSStudio.state()"))


def _deck_state(which: str, unclassified: bool = False) -> tuple[LodestarState, str, int]:
    """A held session, the page that shows it and the K it must print (TYPED: the 130-row list
    lays out on three slides, its pair too — E-12, ZF-09)."""
    st, path = (dx._cap(), "/onepager") if which == "k3" else (dx._cap_pair(), "/onepager-compare")
    st.unclassified = unclassified
    return st, path, 3


def _deck_faults(page: Any, marking: str, k: int, cases: tuple[tuple[str, float], ...]) -> list:
    got = _state(page)
    assert len(got.get("pages") or []) == k, ("the deck is not the one measured", got.get("pages"))
    source = str(got["source"])
    assert source, "the studio has no source line to print"
    faults = []
    for paper, scale in cases:
        for fault in sheet_faults(printed(page, paper, scale), marking, source, k):
            faults.append(f"{paper} {round(scale * 100)} %: {fault}")
    return faults


# ── W1: a deck prints K sheets, each marked twice and sourced once ─────────────────────────


def test_a_deck_of_three_prints_three_marked_sheets_on_every_paper_and_scale(
    browser: Any,
) -> None:
    """W1 (E-04-F1): the 130-row list's three slides print EXACTLY three sheets on every paper
    and scale of :data:`CASES`, each with its two strips and its one source line. Red on the
    tree before lane P: 7, 6, 8 and 14 sheets, half of them unmarked."""
    st, path, k = _deck_state("k3")
    with serving(st) as base:
        page = open_page(browser, base + path)
        page.wait_for_selector("#lsPager", state="attached")
        assert _deck_faults(page, CUI_MARKING, k, CASES) == []
        page.context.close()


_needs_java = pytest.mark.skipif(shutil.which("java") is None, reason="no Java runtime here")


@_needs_java
def test_a_schedules_deck_prints_one_marked_sheet_a_slide_on_every_paper_and_scale(
    browser: Any,
) -> None:
    """W1, a SCHEDULE (R-169 Q-f): the committed twin, read through the page's upload door and
    mapped by its fields form to two slides, prints two marked sheets on every case. Red before
    lane P (5 sheets [1, 0, 2, 0, 1] on A5; 4 sheets of one strip at Letter 106 %). Java-gated:
    a skip on CI is a finding."""
    with serving(LodestarState()) as base:
        page = open_page(browser, base + "/onepager")
        load_twin(page)
        assert _deck_faults(page, CUI_MARKING, 2, CASES) == []
        page.context.close()


# ── W2: the same, Unclassified, on Compare, in the four views ──────────────────────────────


@pytest.mark.parametrize("which", ["k3", "pair"])
def test_an_unclassified_deck_and_a_compare_deck_print_k_marked_sheets(
    browser: Any, which: str
) -> None:
    """W2: an UNCLASSIFIED session's deck (its strips read "Unclassified") and a Compare deck of
    three (its line starts "Prior:" — the page's own line is what is counted) print K sheets on
    every case."""
    unclassified = which == "k3"
    st, path, k = _deck_state(which, unclassified=unclassified)
    marking = UNCLASSIFIED_MARKING if unclassified else CUI_MARKING
    with serving(st) as base:
        page = open_page(browser, base + path)
        page.wait_for_selector("#lsPager", state="attached")
        assert _deck_faults(page, marking, k, CASES) == []
        page.context.close()


@pytest.mark.parametrize("view", VIEWS)
def test_the_deck_prints_k_marked_sheets_in_every_view(browser: Any, view: str) -> None:
    """W2: the view on screen does not move the paper — every view prints the deck of three on
    three marked sheets on the papers that broke it (A5, Letter 106 %, A6 200 %)."""
    st, path, k = _deck_state("k3")
    cases = (("A5", 1.0), ("Letter", 1.06), ("A6", 2.0))
    with serving(st) as base:
        page = open_page(browser, base + path, view=view)
        page.wait_for_selector("#lsPager", state="attached")
        assert _deck_faults(page, CUI_MARKING, k, cases) == []
        page.context.close()


# ── W3: one slide (the fixed zone) is still one marked sheet everywhere ─────────────────────


def test_one_slide_prints_one_marked_sheet_on_every_paper_and_scale(browser: Any) -> None:
    """W3: ONE slide prints in the fixed print zone (lane P does not touch it): one sheet, two
    strips, one source line, on every case of W1 — green before lane P and after."""
    with serving(LodestarState()) as base:
        page = open_page(browser, base + "/onepager", example=True)
        source = str(_state(page)["source"])
        assert not _state(page).get("pages") and source
        faults = []
        for paper, scale in CASES:
            for fault in sheet_faults(printed(page, paper, scale), CUI_MARKING, source, 1):
                faults.append(f"{paper} {round(scale * 100)} %: {fault}")
        assert faults == []
        page.context.close()


# ── W4: where the old sheet fitted, the same words in the same order ───────────────────────


def _words(pdf: bytes) -> list[list[str]]:
    return [
        [w for _y, (text, _ink) in sorted(sheet.lines.items()) for w in text.split()]
        for sheet in _Paper(pdf).sheets
    ]


@pytest.mark.parametrize("paper", ["Letter", "A4"])
def test_where_the_old_sheet_fitted_the_deck_prints_the_same_words_in_the_same_order(
    browser: Any, paper: str
) -> None:
    """W4 (R-169 Q-d): at 100 % on Letter and A4 — where the 7.3 in sheet fitted — the deck
    prints the same words, in the same order, on the same three sheets as the OLD rule, served
    in memory as the oracle. Not the geometry: every line of a deck sheet moves by design."""
    st, path, _k = _deck_state("k3")
    got: dict[str, list[list[str]]] = {}
    for rule, patch in (("new", ()), ("old", ((CSS, NEW_SHEET, OLD_SHEET),))):
        with serving(st, patch) as base:
            page = open_page(browser, base + path)
            page.wait_for_selector("#lsPager", state="attached")
            got[rule] = _words(printed(page, paper))
            page.context.close()
    assert len(got["old"]) == 3, "the oracle is not the three sheets the old rule printed"
    assert got["new"] == got["old"]


# ── W5 (E-02-F1): each strip READ on the paper, its ink legible as printed ──────────────────


@pytest.mark.parametrize("unclassified", [False, True], ids=["cui", "unclassified"])
@pytest.mark.parametrize("slides", ["deck", "one"])
def test_every_strip_is_legible_on_the_paper_with_background_graphics_off(
    browser: Any, slides: str, unclassified: bool
) -> None:
    """W5 (E-02-F1): with "Background graphics" off every strip of a deck (three sheets) and of
    one slide still prints its ground and its marking, the ink at least 4.5 : 1 on it as
    printed. Measured: 10.37 : 1 (CUI), 5.48 : 1 (Unclassified)."""
    marking = UNCLASSIFIED_MARKING if unclassified else CUI_MARKING
    if slides == "deck":
        st, path, k = _deck_state("k3", unclassified=unclassified)
    else:
        st, path, k = LodestarState(unclassified=unclassified), "/onepager", 1
    with serving(st) as base:
        page = open_page(browser, base + path, example=slides == "one")
        assert ink_faults(printed(page, "Letter"), marking, k) == []
        page.context.close()


# ── the mutation twins: the served stylesheet rewritten in memory, the same check red ───────


def test_mutation_the_old_7_3_in_sheet_prints_unmarked_sheets_by_name(browser: Any) -> None:
    """``m7in``: the deck's sheet put back at 7.3 in — A5 prints seven sheets, the second,
    fourth and sixth without a strip, named by W1's reader."""
    st, path, k = _deck_state("k3")
    with serving(st, ((CSS, NEW_SHEET, OLD_SHEET),)) as base:
        page = open_page(browser, base + path)
        page.wait_for_selector("#lsPager", state="attached")
        faults = _deck_faults(page, CUI_MARKING, k, (("A5", 1.0),))
        page.context.close()
    assert faults[0] == "A5 100 %: prints 7 sheets, not 3", faults
    assert "A5 100 %: sheet 2: 0 strips read the marking, not 2" in faults, faults


#: The two print rules that keep a strip's ground on the paper with background graphics off:
#: the deck's sheets' (``mInk``) and the one-slide zone's (``mInkZone``).
_INK_RULES = {
    "deck": ".ls-print-page .ls-print-mark{display:block;"
    "-webkit-print-color-adjust:exact;print-color-adjust:exact}",
    "one": ".ls-print-zone .ls-print-mark{display:block;"
    "-webkit-print-color-adjust:exact;print-color-adjust:exact}",
}


@pytest.mark.parametrize("slides", ["deck", "one"])
def test_mutation_a_strip_without_its_print_colour_rule_is_named(browser: Any, slides: str) -> None:
    """``mInk`` / ``mInkZone``: a strip without ``print-color-adjust`` loses its ground with
    background graphics off — its white text is then unreadable on the white sheet, named by
    W5's reader on every sheet."""
    rule = _INK_RULES[slides]
    patch = ((CSS, rule, re.sub(r"-webkit-print.*\}", "}", rule)),)
    if slides == "deck":
        st, path, k = _deck_state("k3")
    else:
        st, path, k = LodestarState(), "/onepager", 1
    with serving(st, patch) as base:
        page = open_page(browser, base + path, example=slides == "one")
        faults = ink_faults(printed(page, "Letter"), CUI_MARKING, k)
        page.context.close()
    assert [f.split(":")[0] for f in faults] == [f"sheet {n}" for n in range(1, k + 1)], faults


@pytest.mark.parametrize("path", ["/launch", "/onepager"])
def test_the_print_harness_hands_the_page_back_on_screen_media(browser: Any, path: str) -> None:
    """The harness (``printed``) puts a page under print media to build and print its sheets and
    must hand it back on SCREEN media (P-6): Playwright's ``emulate_media(media=None)`` means
    "leave unchanged", so a harness that ends with it leaves the page in print media, where a
    later read of the screen layout, or a click, is made on the wrong layout. The page reads
    ``matchMedia`` before and after the print: screen, and screen again."""
    with serving(LodestarState()) as base:
        page = open_page(browser, base + path)
        probe = "() => [matchMedia('print').matches, matchMedia('screen').matches]"
        assert page.evaluate(probe) == [False, True]
        printed(page, "Letter")
        assert page.evaluate(probe) == [False, True], "the page was left in print media"
        page.context.close()


# ── W14 (E-12-F3): LODESTAR's own sheets are LANDSCAPE, read from the page's own @page rule ──

#: Landscape sheets in points, TYPED from the papers' sizes (Letter 11 x 8.5 in, A4 297 x 210 mm).
LANDSCAPE_PT = {"Letter": (792.0, 612.0), "A4": (841.89, 595.28)}


def sheets_by_the_pages_own_rule(page: Any, fmt: str) -> list[tuple[float, float]]:
    """``(width, height)`` in points of every sheet the page prints when the PAGE chooses its
    orientation: ``prefer_css_page_size`` with no ``landscape`` argument and no explicit size, so
    the stylesheet's ``@page`` rule alone decides (``printed`` hands Chromium the size itself
    and never reads the rule; the other print tests pass ``landscape=True`` themselves)."""
    page.emulate_media(media="print")
    page.evaluate("() => dispatchEvent(new Event('beforeprint'))")
    pdf = page.pdf(format=fmt, print_background=True, prefer_css_page_size=True)
    page.evaluate("() => dispatchEvent(new Event('afterprint'))")
    page.emulate_media(media="null")
    return [(sheet.width, sheet.height) for sheet in _Paper(bytes(pdf)).sheets]


def landscape_faults(page: Any, k: int) -> list[str]:
    faults = []
    for fmt, (width, height) in LANDSCAPE_PT.items():
        sizes = sheets_by_the_pages_own_rule(page, fmt)
        if len(sizes) != k:
            faults.append(f"{fmt}: prints {len(sizes)} sheets, not {k}")
        for n, (w, h) in enumerate(sizes, 1):
            if abs(w - width) > 1.0 or abs(h - height) > 1.0:
                faults.append(f"{fmt}: sheet {n} is {w:.1f} x {h:.1f} pt, not {width} x {height}")
    return faults


@pytest.mark.parametrize("slides", ["k3", "pair", "one"])
def test_the_sheets_the_page_prints_are_landscape_by_its_own_rule(
    browser: Any, slides: str
) -> None:
    """LAW 1, print (E-12-F3): a deck of three, a Compare deck of three and the one-slide zone
    print LANDSCAPE sheets on Letter and on A4 when the page's own ``@page`` rule chooses (see
    :func:`sheets_by_the_pages_own_rule`). Every other print test hands Chromium a landscape size
    itself, so a stylesheet that said ``portrait`` was invisible to them (it printed 612 x 792 pt
    sheets with the strips and the source line still on each, and 351 tests passed)."""
    if slides == "one":
        st, path, k = LodestarState(), "/onepager", 1
    else:
        st, path, k = _deck_state(slides)
    with serving(st) as base:
        page = open_page(browser, base + path, example=slides == "one")
        assert landscape_faults(page, k) == []
        page.context.close()


#: Two ways a stylesheet turns the sheets portrait: a LATER ``@page`` rule (the two rules merge
#: and the later ``size`` wins), and the rule's own word changed.
_PORTRAIT = {
    "later-rule": (
        CSS,
        "@page{size:landscape;margin:.4in}",
        "@page{size:landscape;margin:.4in}\n@page{size:portrait}",
    ),
    "own-word": (CSS, "@page{size:landscape;margin:.4in}", "@page{size:portrait;margin:.4in}"),
}


@pytest.mark.parametrize("how", list(_PORTRAIT))
@pytest.mark.parametrize("slides", ["k3", "one"])
def test_mutation_portrait_sheets_are_named_by_size(browser: Any, slides: str, how: str) -> None:
    """Each way of turning the sheets portrait is red BY NAME, on the sheet's size."""
    if slides == "one":
        st, path, k = LodestarState(), "/onepager", 1
    else:
        st, path, k = _deck_state(slides)
    with serving(st, (_PORTRAIT[how],)) as base:
        page = open_page(browser, base + path, example=slides == "one")
        faults = landscape_faults(page, k)
        page.context.close()
    assert faults, "portrait sheets passed the landscape check"
    assert all("pt, not" in f and ": sheet " in f for f in faults), faults
    assert any(" is 612.0 x 792.0 pt, not 792.0 x 612.0" in f for f in faults), faults
