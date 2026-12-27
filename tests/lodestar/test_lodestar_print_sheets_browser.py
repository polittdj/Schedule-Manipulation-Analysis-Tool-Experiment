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

* **W1** — a deck of three slides (the 130-row list) and a SCHEDULE's of three (the committed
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
* **W15** (R-199) — a deck whose slides are not held yet (its boot answer held back or lost in
  the browser) prints the print guard's ONE marked sheet that says so, never slide 1 alone; a lost
  answer is asked again, bounded, and once more on Print; a deck that holds its slides prints as
  it did (see the section at the end).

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
import itertools
import re
import shutil
import socketserver
import sys
import threading
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from lodestar_menus_kit import reveal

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


def _print_entry(page: Any) -> None:
    """Press Print. PAGE RE-HOMED (LODESTAR 2.8, item 12): File ▸ Print every slide (``#lsPrint``,
    the one ``[data-ls-print]``) — its menu opened first, by its summary (was: the rail's button,
    always shown)."""
    reveal(page, "[data-ls-print]")
    page.click("[data-ls-print]")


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
    form: swimlane Text9, include Flag9 — a schedule's deck of three slides (two until LODESTAR 2.9,
    whose lists are taller)."""
    page.set_input_files("#lsFile", str(TWIN))
    page.wait_for_function("() => !!document.getElementById('lsInclude')", timeout=180_000)
    page.evaluate(
        """([lane, flag]) => { document.getElementById('lsLane').value = lane;
        document.getElementById('lsInclude').value = flag;
        document.getElementById('lsFieldsForm').requestSubmit(); }""",
        [TWIN_LANE, TWIN_INCLUDE],
    )
    page.wait_for_function(
        "() => window.LSStudio && (LSStudio.state().pages || []).length === 3", timeout=60_000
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
    mapped by its fields form to three slides, prints three marked sheets on every case. Red before
    lane P (5 sheets [1, 0, 2, 0, 1] on A5; 4 sheets of one strip at Letter 106 %). Java-gated:
    a skip on CI is a finding."""
    with serving(LodestarState()) as base:
        page = open_page(browser, base + "/onepager")
        load_twin(page)
        assert _deck_faults(page, CUI_MARKING, 3, CASES) == []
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


# ── W15 (R-199): a deck whose slides are not held prints ONE marked sheet that says so ──────
#
# A deck's page carries no ``pages``: it asks ``/api/state`` for them after boot. A print started
# by the BROWSER (Ctrl+P / its menu: Chromium's own ``beforeprint``) before that answer lands
# printed ONE sheet, slide 1 of K — marked, the other slides silently missing; with the answer
# LOST every print from the page (the Print button too) was that sheet. Now, while the page knows
# its deck has 2 or more slides and does not hold them, a print is the print guard's ONE marked
# sheet with :data:`NOT_LOADED` between its bars; a lost answer is asked again (a bounded retry,
# and once more on every press of Print); once the slides are held the print is what it was.
# The answer is held or lost IN THE BROWSER (``page.route``), the print is the browser's own
# (``page.pdf`` alone — Chromium fires ``beforeprint`` itself, trusted: no harness dispatch).

#: The not-loaded sentence — TYPED (R-199's default words, the operator's to change).
NOT_LOADED = (
    "LODESTAR has not finished loading this deck's slides. Nothing of the deck was printed. "
    "Wait a moment, or reload the page, and print again."
)
#: Records each ``window.print()`` the Print button makes (the dialog cannot open headless):
#: what the page holds and has built for the print at that moment.
_PRINT_CALLS = """window.__printed = [];
window.print = function () { __printed.push({
  held: ((window.LSStudio && LSStudio.state().pages) || []).length,
  sheets: document.querySelectorAll('.ls-print-page').length,
  unloaded: !!document.querySelector('.ls-print-guard .ls-guard-unloaded')}); };"""


#: The server's own error shape, as a refused ``/api/state`` answers it (HTTP 503, a JSON body).
_BUSY = '{"error": "LODESTAR is busy."}'


def open_unheld(
    browser: Any, url: str, answer: str, *, view: str = "dark", init: str = ""
) -> tuple[Any, dict[str, Any]]:
    """The deck's page with its boot ``/api/state`` answer ``"held"`` back (kept unanswered until
    the test releases it), ``"lost"`` (aborted while ``ctl["lost"]``) or ``"refused"`` (HTTP 503
    with the server's JSON error body while ``ctl["refused"]``); every ask is counted in
    ``ctl["asks"]`` and timed in ``ctl["times"]`` (seconds); ``init`` runs before the page's own
    scripts. Returns once the studio has booted — NOT once the deck is held."""
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    ctx.add_init_script(
        init + "\n" + _PRINT_CALLS + f"\ntry {{ localStorage.setItem('lodestar-view', '{view}');"
        " sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
    )
    page = ctx.new_page()
    ctl: dict[str, Any] = {
        "lost": answer == "lost",
        "refused": answer == "refused",
        "kept": [],
        "asks": 0,
        "times": [],
    }

    def on_state(route: Any) -> None:
        ctl["asks"] += 1
        ctl["times"].append(time.monotonic())
        if answer == "held":
            ctl["kept"].append(route)
        elif ctl["lost"]:
            route.abort()
        elif ctl["refused"]:
            route.fulfill(status=503, content_type="application/json", body=_BUSY)
        else:
            route.continue_()

    page.route("**/api/state*", on_state)
    page.goto(url)
    page.wait_for_function("() => !!window.LSStudio")
    got = page.evaluate(
        "() => [(LSStudio.state().continued || []).length, LSStudio.state().pages || null]"
    )
    assert got[0] >= 2 and got[1] is None, ("the page is not a deck that does not hold it", got)
    return page, ctl


def browser_print(page: Any, paper: str = "Letter") -> bytes:
    """The BROWSER's own print: print media and ``page.pdf`` alone (Chromium fires a trusted
    ``beforeprint``, so the studio builds the print itself), background graphics off."""
    width, height = PAPERS[paper]
    page.emulate_media(media="print")
    pdf = page.pdf(width=f"{width}in", height=f"{height}in", print_background=False)
    page.emulate_media(media="null")
    return bytes(pdf)


def not_loaded_faults(pdf: bytes, marking: str) -> list[str]:
    """The not-loaded sheet, read: ONE sheet whose whole text is the marking, :data:`NOT_LOADED`,
    the marking — no slide, no source line — two strips that read the marking, and every line at
    least :data:`AA` as printed — each fault by name."""
    sheets = _Paper(pdf).sheets
    faults = [] if len(sheets) == 1 else [f"prints {len(sheets)} sheets, not one"]
    sheet = sheets[0]
    if sheet_text(sheet) != _norm(marking + NOT_LOADED + marking):
        faults.append(f"the sheet reads {sheet_text(sheet)[:120]!r}")
    whole = [t for _a, _b, t in strips(sheet, marking) if _norm(t) == _norm(marking)]
    if len(whole) != 2:
        faults.append(f"{len(whole)} strips read the marking, not 2")
    for y, (text, ink) in sorted(sheet.lines.items()):
        grounds = [rgb for top, bottom, rgb in sheet.fills if top <= y <= bottom]
        ground = grounds[-1] if grounds else (1.0, 1.0, 1.0)
        ratio = _contrast(_composite(ink, sheet.alphas[y], ground), ground)
        if ratio < AA:
            faults.append(f"{text[:30]!r} prints at {ratio:.2f} : 1")
    return faults


#: W15 (a)'s cases: both decks, both markings, one view each (all four views covered).
_UNHELD = {
    "k3-cui": ("k3", False, "dark"),
    "k3-unclassified": ("k3", True, "bright"),
    "pair-cui": ("pair", False, "contrast"),
    "pair-unclassified": ("pair", True, "console"),
}


@pytest.mark.parametrize("case", list(_UNHELD))
def test_a_print_before_the_decks_slides_arrive_is_one_marked_sheet_that_says_so(
    browser: Any, case: str
) -> None:
    """W15 (a), R-199: with the boot answer held back, the BROWSER's own print (Letter and A4,
    background graphics off) is ONE sheet — the marking, "LODESTAR has not finished loading this
    deck's slides…", the marking — never slide 1 alone; the Print button pressed meanwhile prints
    NOTHING until the answer is in (it waits, as it did), then the K sheets; and once the answer
    has landed the browser's print is K sheets, each marked and sourced. Red on 96097ce: ONE
    sheet, slide 1 of 3."""
    which, unclassified, view = _UNHELD[case]
    marking = UNCLASSIFIED_MARKING if unclassified else CUI_MARKING
    st, path, k = _deck_state(which, unclassified=unclassified)
    with serving(st) as base:
        page, ctl = open_unheld(browser, base + path, "held", view=view)
        faults = {p: not_loaded_faults(browser_print(page, p), marking) for p in ("Letter", "A4")}
        assert faults == {"Letter": [], "A4": []}
        _print_entry(page)
        page.wait_for_timeout(400)
        assert page.evaluate("() => __printed") == [], "the button printed with the answer out"
        assert ctl["asks"] == 1, ("a slow answer was asked again", ctl["asks"])
        ctl["kept"][0].continue_()
        page.wait_for_function("() => __printed.length > 0")
        assert page.evaluate("() => __printed") == [{"held": k, "sheets": k, "unloaded": False}]
        source = str(_state(page)["source"])
        assert sheet_faults(browser_print(page), marking, source, k) == []
        assert sheet_faults(browser_print(page, "A4"), marking, source, k) == []
        page.context.close()


@pytest.mark.parametrize("which", ["k3", "pair"])
def test_a_lost_answer_prints_the_not_loaded_sheet_until_the_deck_is_asked_again(
    browser: Any, which: str
) -> None:
    """W15 (b), R-199: with the boot answer LOST, the browser's print AND the Print button print
    the not-loaded sheet; the page asks again (a bounded retry): the route healed, the next ask
    loads the deck by itself and K marked sheets print. Red on 96097ce: slide 1 of 3 by both
    paths, and nothing ever asked again."""
    st, path, k = _deck_state(which)
    with serving(st) as base:
        page, ctl = open_unheld(browser, base + path, "lost")
        assert not_loaded_faults(browser_print(page), CUI_MARKING) == []
        _print_entry(page)
        page.wait_for_function("() => __printed.length > 0")
        assert page.evaluate("() => __printed")[0]["unloaded"], page.evaluate("() => __printed")
        assert not_loaded_faults(browser_print(page), CUI_MARKING) == []
        ctl["lost"] = False
        try:
            page.wait_for_function("() => !!LSStudio.state().pages", timeout=8_000)
        except Exception:  # a timeout, named below rather than raised bare
            pytest.fail(f"the deck never arrived after the answer healed ({ctl['asks']} asks)")
        source = str(_state(page)["source"])
        assert sheet_faults(browser_print(page), CUI_MARKING, source, k) == []
        page.context.close()


@pytest.mark.parametrize("which", ["k3", "pair"])
def test_after_the_retries_a_press_of_print_asks_again_and_prints_the_deck(
    browser: Any, which: str
) -> None:
    """W15 (b), R-199: the retry is BOUNDED — the boot ask and three more, then none — and a press
    of Print asks once more: the route healed after the last retry, the button loads the deck and
    the print is K marked sheets. Red on 96097ce: one ask, and the button prints slide 1 of 3."""
    st, path, k = _deck_state(which)
    with serving(st) as base:
        page, ctl = open_unheld(browser, base + path, "lost")
        try:
            for _ in range(80):
                if ctl["asks"] >= 4:
                    break
                page.wait_for_timeout(100)
            page.wait_for_timeout(4_500)  # past the next retry's delay, were there a fifth
            assert ctl["asks"] == 4, f"{ctl['asks']} asks, not the boot ask and three retries"
            ctl["lost"] = False
            _print_entry(page)
            page.wait_for_function("() => __printed.length > 0")
            assert ctl["asks"] == 5, f"Print made {ctl['asks'] - 4} asks, not one"
            assert page.evaluate("() => __printed") == [{"held": k, "sheets": k, "unloaded": False}]
            source = str(_state(page)["source"])
            assert sheet_faults(browser_print(page), CUI_MARKING, source, k) == []
        finally:
            page.context.close()


#: The R-199 print branch taken OUT in memory — the oracle of W15 (c): the print builder never
#: takes the not-loaded branch (the page still asks for its deck, so it holds it).
_WITHOUT_R199: Patch = (
    ("lodestar_studio.js", "    if (unloaded() && bars.length === 2) {", "    if (false) {"),
)


@pytest.mark.parametrize("which", ["k3", "pair"])
def test_a_deck_whose_slides_are_held_prints_as_it_did(browser: Any, which: str) -> None:
    """W15 (c), R-199 (3): a deck that HOLDS its slides prints exactly what it printed before —
    the same K sheets, the same strips, the same source line, the same words, by the browser's
    print and by the harness's, Letter and A4 — against the same page with the R-199 branch taken
    out in memory; and no sheet says :data:`NOT_LOADED`."""
    st, path, k = _deck_state(which)
    got: dict[str, list[Any]] = {}
    for tag, patch in (("r199", ()), ("oracle", _WITHOUT_R199)):
        with serving(st, patch) as base:
            page = open_page(browser, base + path)
            source = str(_state(page)["source"])
            got[tag] = []
            for paper in ("Letter", "A4"):
                for pdf in (browser_print(page, paper), printed(page, paper)):
                    assert sheet_faults(pdf, CUI_MARKING, source, k) == []
                    assert all(
                        _norm(NOT_LOADED) not in sheet_text(s) for s in _Paper(pdf).sheets
                    ), "a held deck printed the not-loaded sentence"
                    got[tag].append(
                        (_words(pdf), [strips(s, CUI_MARKING) for s in _Paper(pdf).sheets])
                    )
            page.context.close()
    assert got["r199"] == got["oracle"]


def test_a_descendant_print_rule_cannot_unmark_the_not_loaded_sheet(browser: Any) -> None:
    """W15, R-70's class (as the guard module holds the nothing-to-print sheet): a page print
    rule hiding every descendant of the body, ``body *{display:none!important}`` (0,0,1), cannot
    take the bars off the not-loaded sheet — they are forced displayed with the sentence. Without
    that force (``m2b``) the sheet prints the sentence and NO marking."""
    st, path, _k = _deck_state("k3")
    with serving(st) as base:
        page, ctl = open_unheld(browser, base + path, "held")
        page.evaluate(
            """(rule) => { const s = new CSSStyleSheet();
            s.replaceSync('@media print{' + rule + '}');
            document.adoptedStyleSheets = [...document.adoptedStyleSheets, s]; }""",
            "body *{display:none!important}",
        )
        faults = not_loaded_faults(browser_print(page), CUI_MARKING)
        ctl["kept"][0].continue_()
        page.context.close()
    assert faults == []


# ── W15's teeth (PRT-V T1-T8, R-201): each branch of the R-199 code, red BY NAME when broken ──
#
# PRT-V (R-201) built nine mutants of the new branches that W15 (a)-(c) above would not notice;
# each test below is red on its own mutant (the served ``lodestar_studio.js`` / ``.css`` rewritten
# IN MEMORY, or the file edited in a copy) and green on the tree. They hold: a deck of TWO
# slides (T1), the force on the not-loaded sheet's position and visibility (T4-T6), a refused
# answer asked again and its spacing (T7), and the quiet of a held deck and of a one-slide page
# (T8). T2 / T3 (a browser that cannot mark every sheet) live in the guard module (W6).


def _two_state() -> LodestarState:
    """A held list of 70 rows: a deck of TWO slides (the committed twin is two too), where every
    other fixture of W15 is three."""
    st = LodestarState()
    dx.act.load_list(st, "two.xlsx", dx._book(dx._rows(70)), max_bytes=dx.CAP)
    st.onepager_today = dx.TODAY
    return st


def test_a_deck_of_two_slides_before_its_slides_arrive_prints_the_not_loaded_sheet(
    browser: Any,
) -> None:
    """W15 (a), K = 2 (PRT-V T1): every other W15 fixture is a deck of three, so a print branch
    taken only for K >= 3 (``J1d``) left a deck of TWO printing slide 1 of 2 alone — R-199's own
    defect, back for the committed twin's size. The deck of two, its answer held back: the
    browser's print is the not-loaded sheet; once the answer lands the print is TWO sheets, each
    marked and sourced. (``J1a``, the same bound inside ``unloaded()``, is red at the SAME check,
    the first print: a deck of two is then never "not loaded", so it prints slide 1 alone —
    measured, WP3-RV; this said "the wait below times out", a line J1a never reaches.)"""
    st = _two_state()
    with serving(st) as base:
        page, ctl = open_unheld(browser, base + "/onepager", "held")
        got = page.evaluate("() => (LSStudio.state().continued || []).length")
        assert got == 2, ("the fixture is not a deck of two", got)
        assert not_loaded_faults(browser_print(page), CUI_MARKING) == []
        ctl["kept"][0].continue_()
        try:
            page.wait_for_function("() => !!LSStudio.state().pages", timeout=8_000)
        except Exception:  # a timeout, named below rather than raised bare
            pytest.fail("a deck of two never held its slides after the answer landed")
        source = str(_state(page)["source"])
        assert sheet_faults(browser_print(page), CUI_MARKING, source, 2) == []
        page.context.close()


#: Page print rules (0,0,1) that MOVE or HIDE what the not-loaded sheet needs, by selector.
_HOSTILE_PRINT_RULES = {
    "body-descendants-moved": "body *{position:absolute!important;top:-300in!important}",
    "body-children-moved": "body>*{position:absolute!important;top:-300in!important}",
    "body-descendants-invisible": "body *{visibility:hidden!important}",
}


@pytest.mark.parametrize("rule", list(_HOSTILE_PRINT_RULES))
def test_a_page_rule_that_moves_or_hides_cannot_unmark_the_not_loaded_sheet(
    browser: Any, rule: str
) -> None:
    """W15, R-70's class by POSITION and VISIBILITY (PRT-V T4-T6): the descendant test above
    holds the not-loaded sheet's DISPLAY force only. A print rule on the body's descendants that
    moves them 300 inches up (``body *``, and ``body>*``) or hides them ``visibility:hidden`` must
    leave the sheet whole too: the guard and its children are forced ``position:static`` and
    ``visibility:visible``, each ``!important``. Without the guard's own ``position`` (``C2c``),
    the children's (``C5d``) or the children's ``visibility`` (``C3b``) the sheet prints BLANK and
    UNMARKED. Not reachable on LODESTAR's own stylesheets today (no ``!important`` position or
    visibility besides the guard's own forces — grep, PRT-V), which is why they are held HERE: the
    force is the LAW 1 line when someone adds one."""
    st, path, _k = _deck_state("k3")
    with serving(st) as base:
        page, ctl = open_unheld(browser, base + path, "held")
        page.evaluate(
            """(rule) => { const s = new CSSStyleSheet();
            s.replaceSync('@media print{' + rule + '}');
            document.adoptedStyleSheets = [...document.adoptedStyleSheets, s]; }""",
            _HOSTILE_PRINT_RULES[rule],
        )
        faults = not_loaded_faults(browser_print(page), CUI_MARKING)
        ctl["kept"][0].continue_()
        page.context.close()
    assert faults == []


def test_a_refused_answer_is_asked_again_with_a_growing_wait_and_then_no_more(
    browser: Any,
) -> None:
    """W15 (b), a NOT-OK answer (PRT-V T7): the retry's failure is a refusal too — HTTP 503 with
    the server's own JSON error body, which parses as JSON. The boot ask and THREE more, each
    wait longer than the one before (>= 0.8 s, >= 1.8 s, >= 2.8 s: 1, 2 and 3 s), then none; the
    page prints the not-loaded sheet in the meantime, and once the route is healed a press of
    Print asks once more and prints the deck. Without the ``!r.ok`` check (``J14``) the refusal
    is taken for an answer and nothing is asked again (1 ask); with no wait (``J18``) the four
    asks come in one breath."""
    st, path, k = _deck_state("k3")
    with serving(st) as base:
        page, ctl = open_unheld(browser, base + path, "refused")
        try:
            for _ in range(120):
                if ctl["asks"] >= 4:
                    break
                page.wait_for_timeout(100)
            page.wait_for_timeout(4_500)  # past the next retry's delay, were there a fifth
            assert ctl["asks"] == 4, f"{ctl['asks']} asks, not the boot ask and three retries"
            t = ctl["times"]
            gaps = [round(b - a, 2) for a, b in itertools.pairwise(t)]
            assert all(g >= floor for g, floor in zip(gaps, (0.8, 1.8, 2.8), strict=True)), (
                f"the retries came {gaps} s apart, not 1, 2 and 3 s"
            )
            assert not_loaded_faults(browser_print(page), CUI_MARKING) == []
            ctl["refused"] = False
            _print_entry(page)
            page.wait_for_function("() => __printed.length > 0")
            assert ctl["asks"] == 5, f"Print made {ctl['asks'] - 4} asks, not one"
            source = str(_state(page)["source"])
            assert sheet_faults(browser_print(page), CUI_MARKING, source, k) == []
        finally:
            page.context.close()


def test_a_held_deck_asks_once_and_its_print_makes_no_request(browser: Any) -> None:
    """W15 (c), QUIET (PRT-V T8): a deck that HOLDS its slides asked ``/api/state`` once, at boot,
    and the Print button asks nothing again — it prints at once. Without ``!unloaded()`` in
    ``askPages`` (``J20b``) every press of Print on a held deck makes a request and WAITS for it
    (a Print button that hangs when the server is slow)."""
    st, path, k = _deck_state("k3")
    with serving(st) as base:
        page, ctl = open_unheld(browser, base + path, "held")
        ctl["kept"][0].continue_()
        page.wait_for_function("() => !!LSStudio.state().pages")
        assert ctl["asks"] == 1, ("the deck asked more than once at boot", ctl["asks"])
        _print_entry(page)
        page.wait_for_function("() => __printed.length > 0")
        page.wait_for_timeout(400)
        assert ctl["asks"] == 1, f"Print made {ctl['asks'] - 1} requests on a held deck"
        assert page.evaluate("() => __printed") == [{"held": k, "sheets": k, "unloaded": False}]
        page.context.close()


def test_a_one_slide_page_never_asks_for_its_slides(browser: Any) -> None:
    """W15 (c), QUIET (PRT-V T8): a page of ONE slide has no deck to ask for — it never asks
    ``/api/state`` (not at boot, not on Print) and prints as it did. Without ``!unloaded()``
    (``J20b``) every page asks at boot."""
    st = LodestarState()
    dx.act.load_list(st, "short.xlsx", dx._book(dx._rows(8)), max_bytes=dx.CAP)
    st.onepager_today = dx.TODAY
    with serving(st) as base:
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        ctx.add_init_script(
            _PRINT_CALLS + "\ntry { localStorage.setItem('lodestar-view', 'dark');"
            " sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
        )
        page = ctx.new_page()
        asks: list[str] = []

        def on_state(route: Any) -> None:
            asks.append(route.request.url)
            route.continue_()

        page.route("**/api/state*", on_state)
        page.goto(base + "/onepager")
        page.wait_for_function("() => !!window.LSStudio")
        assert page.evaluate("() => (LSStudio.state().continued || []).length") < 2, "a deck"
        page.wait_for_timeout(400)
        _print_entry(page)
        page.wait_for_function("() => __printed.length > 0")
        page.wait_for_timeout(400)
        assert asks == [], f"a one-slide page asked for its slides: {asks}"
        ctx.close()
