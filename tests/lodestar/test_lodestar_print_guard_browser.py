"""LODESTAR's print guard: a print that cannot be marked on every sheet is ONE marked sheet, a
print with nothing to print is marked too, and a selection never prints alone (LODESTAR 2.5,
lane P, P2 — the operator's answer 1 of 2026-12-10, R-77; R-100 Q3-Q5; R-168; R-169).

LODESTAR marks every sheet IN THE FLOW (its deck's strips, the one-slide zone's): a browser that
paginates differently would print sheets the flow does not mark. So LODESTAR loads POLARIS's
``printguard.js`` (ADR-0566's rule, served UNCHANGED — the one file of POLARIS's it serves): only a
browser that shows it is Chromium 131 or later gets ``html.sf-print-marks``; every other print —
another browser, scripting off, the file not loaded — is the guard's ONE sheet: the session's
marking, a notice to print from Edge or Chrome, the marking. Its file also clears any text
selection on ``beforeprint``, so the print dialog does not offer "Selection only" (which printed a
sheet with no marking — R-168, ATTACK-P2 N4). Its "print from the top" block is a no-op here:
LODESTAR's document never scrolls (R-169 Q-a). What is held, on the printed PDF (``_Paper``):

* **W6** — a browser with no Chromium brand (simulated: ``navigator.userAgentData`` deleted before
  any script) prints ONE sheet for a deck of three, one slide, a Compare deck, an empty studio and
  the launch page: the marking, the notice, the marking and NOTHING else — CUI and Unclassified;
  after the page's own marking switch, the NEW marking. A page print rule that forces a body child
  displayed cannot show what the guard hides (the hide rule is held three ways: unlayered,
  id-boosted, and in a cascade layer — R-71's shape for POLARIS).
* **W7** — scripting off (no script runs, so no class): the studio and the launch page print the
  guard's sheet — CUI, and (R-173, P-FIX1) an UNCLASSIFIED session's own marking.
* **R-70's class** (P-FIX1, R-173) — a page print rule that HIDES the guard (``body>*``, a body
  class, and the two shapes that out-rank the guard's force rules) cannot hide it: the guard's FORCE
  copies (plain, id-boosted, in a cascade layer) are held as POLARIS holds its own
  (``test_print_guard_non_chromium_browser.py``).
* **R-70's class, position** (P-FIX2, R-181) — a page print rule that MOVES the guard (``body>*``
  absolute or fixed 300 inches up, and a body-class version) cannot move it off the sheet: the plain
  FORCE copy holds the guard ELEMENT's only ``position:static!important``.
* **R-70's class, the guard's children** (P-FIX3, R-182 PRODUCT-1) — a page print rule on the
  body's DESCENDANTS (``body *`` hiding or moving them, and its body-class, five-class and two-id
  versions) reaches the guard's bars and notice, which the element's force rules do not: the guard
  forces its children too, in the same three copies, without showing "Nothing on this page
  prints…" where the notice belongs; and the nothing-to-print sheet (W8) holds them as well.
* **W8** — lifted, and nothing to print (the launch page, an empty studio, an empty Compare): ONE
  sheet, the marking twice and "Nothing on this page prints…" — before lane P, ONE sheet with
  nothing on it at all, unmarked.
* **W9** — the notice and that sentence legible: at least 4.5 : 1 as printed with background
  graphics off, in the four views.
* **W10** — LODESTAR's notice is POLARIS's word for word.
* **W11** — ``/static/printguard.js`` is served, byte for byte the package's file.
* **W12** (N4, R-168) — the EVENT CI can run: after a real Ctrl+A (and in the slide-title box),
  the selection read INSIDE the same evaluate that dispatches ``beforeprint`` is empty. CI cannot
  open the dialog's "Selection only"; lane P's verifiers run that headed.
* **W13** (P-FIX4, R-187 TEETH-2) — the guard block is PRINT-ONLY: on SCREEN, in Chromium, in a
  browser with no Chromium brand and with scripting off, the guard is ``display:none`` with no box
  and the app is shown, has its box and is reachable (a read of the page, no click — a failure
  names what is wrong). Red by name, as behaviour, on the block's ``@media print`` turned into
  ``@media all`` and on the guard's base ``display:none`` removed.

* **No behaviour witness, recorded (P-5, WP-3)** — declarations of the guard block that no check
  here can tell apart from their absence, each with its reason. MEASURED here by removing one at a
  time in a copy and running this module whole (188 tests): the plain hide copy (``g5``), the plain
  force's ``display`` (``g6a``) and its ``visibility`` (``g6b``), the plain child force's
  ``display`` (``g8b``) — the only reds are "the mutation's anchor moved" (the twins patch the
  stylesheet by those very lines) and the anchor-count pins, never a printed sheet: the id-boosted
  and the layered copies carry the same ``display`` at higher specificity, and the children's own
  ``visibility`` force shows them under a hidden guard element (P-V2's probe; P-RV4 accepted
  ``g6a`` / ``g6b`` / ``g8b``). NOT re-measured here, P-V2's alone (UNVERIFIED by a run): ``s1`` /
  ``s2`` / ``s5`` (the deck sheet's ``box-sizing``, ``overflow:hidden`` and ``99vh`` for ``100vh``:
  173 passed, every sheet still marked on the matrix) and ``g4a`` - ``g4d`` (the notice's colour,
  ground, ``print-color-adjust`` and whole style rule: the ink is the body's, 176 of 176 passed);
  the palette label has no pin.

Each load-bearing check has a ``test_mutation_*`` twin (a served asset rewritten in memory, the
same check red by name). The words are TYPED here, never read from the module under test.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
import test_lodestar_print_sheets_browser as ps
from lodestar_menus_kit import reveal
from lodestar_probe import request

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING
from web.browser_chrome import chrome_kwargs
from web.test_cui_marking_every_sheet_browser import _composite, _contrast, _norm, _Paper

ROOT = Path(__file__).resolve().parents[2]
PRINTGUARD = ROOT / "src" / "schedule_forensics" / "web" / "static" / "printguard.js"
#: The guard's two sentences — TYPED (R-100 Q4: POLARIS's notice; Q5: the operator's words).
NOTICE = (
    "This browser cannot mark every printed sheet. Print this page from Microsoft Edge or "
    "Google Chrome."
)
NOTHING = "Nothing on this page prints. Load a list or a schedule, then print its slides."
#: A browser with no ``navigator.userAgentData`` (Firefox, Safari): run before any page script.
NOT_CHROMIUM = "delete Navigator.prototype.userAgentData;"
CSS = "lodestar_studio.css"


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


#: The pages a print can start from: ``name -> (held session, path, load the example)``.
def _page_case(name: str, unclassified: bool = False) -> tuple[LodestarState, str, bool]:
    if name == "deck":
        st, path, _k = ps._deck_state("k3")
    elif name == "pair":
        st, path, _k = ps._deck_state("pair")
    else:
        st = LodestarState()
        path = {"one": "/onepager", "empty": "/onepager", "compare-empty": "/onepager-compare"}.get(
            name, "/launch"
        )
    st.unclassified = unclassified
    return st, path, name == "one"


def _lifted(page: Any) -> bool:
    return bool(page.evaluate("document.documentElement.classList.contains('sf-print-marks')"))


def guard_faults(pdf: bytes, marking: str, middle: str) -> list[str]:
    """The guard's sheet, read: ONE sheet whose whole text is the marking, ``middle``, the
    marking — nothing of the page — and whose two strips each read the marking (joined)."""
    sheets = _Paper(pdf).sheets
    faults = [] if len(sheets) == 1 else [f"prints {len(sheets)} sheets, not one"]
    sheet = sheets[0]
    want = _norm(marking + middle + marking)
    if ps.sheet_text(sheet) != want:
        faults.append(f"the sheet reads {ps.sheet_text(sheet)[:120]!r}")
    whole = [t for _a, _b, t in ps.strips(sheet, marking) if _norm(t) == _norm(marking)]
    if len(whole) != 2:
        faults.append(f"{len(whole)} strips read the marking, not 2")
    return faults


def _opened(
    browser: Any, base: str, path: str, *, example: bool, init: str = "", view: str = "dark"
) -> Any:
    page = ps.open_page(browser, base + path, init=init, example=example, view=view)
    if path != "/launch" and not example:
        page.wait_for_timeout(200)
    return page


# ── W6: a browser that cannot mark every sheet prints ONE marked sheet ──────────────────────


@pytest.mark.parametrize("unclassified", [False, True], ids=["cui", "unclassified"])
@pytest.mark.parametrize("name", ["deck", "one", "pair", "empty", "launch"])
def test_a_browser_that_cannot_mark_every_sheet_prints_one_marked_sheet(
    browser: Any, name: str, unclassified: bool
) -> None:
    """W6: no Chromium brand — the guard stays: ONE sheet, the marking, the notice, the marking,
    and nothing of the page (no slide, no task word, no source line). Red before lane P: the
    deck printed its three sheets and no notice; the launch page one sheet with nothing on it."""
    marking = UNCLASSIFIED_MARKING if unclassified else CUI_MARKING
    st, path, example = _page_case(name, unclassified)
    with ps.serving(st) as base:
        page = _opened(browser, base, path, example=example, init=NOT_CHROMIUM)
        assert not _lifted(page), "the simulation left the guard lifted"
        faults = guard_faults(ps.printed(page, "Letter"), marking, NOTICE)
        page.context.close()
    assert faults == []


def test_the_guard_follows_the_pages_own_marking_switch(browser: Any) -> None:
    """W6: the guard's bars are repainted by the in-page switch with the frame's (``data-ls-mark``)
    — after "Mark Unclassified" the guard's sheet reads Unclassified twice, never a stale CUI."""
    st, path, _example = _page_case("deck")
    with ps.serving(st) as base:
        page = _opened(browser, base, path, example=False, init=NOT_CHROMIUM)
        page.click("#lsMarking")
        page.wait_for_function("() => LSStudio.state().marking.cls === 'unclassified'")
        faults = guard_faults(ps.printed(page, "Letter"), UNCLASSIFIED_MARKING, NOTICE)
        page.context.close()
    assert faults == []


@pytest.mark.parametrize("unclassified", [False, True], ids=["cui", "unclassified"])
def test_a_browser_that_cannot_mark_every_sheet_and_a_deck_not_yet_held_print_the_notice_alone(
    browser: Any, unclassified: bool
) -> None:
    """W6 x W15 (PRT-V T2 / T3): a browser with no Chromium brand that prints a deck BEFORE its
    slides arrive prints the guard's NOTICE sheet and nothing else — the not-loaded sentence is
    the sheet of a browser that CAN mark every sheet (``html.sf-print-marks``), and in this one
    the notice already says why nothing is printed. Without the sentence's ``.ls-guard-empty``
    class (``J4``: the notice rule no longer hides the sentence's box) or with its five CSS rules
    not keyed on ``html.sf-print-marks`` (``C6``) the sheet carried BOTH sentences."""
    marking = UNCLASSIFIED_MARKING if unclassified else CUI_MARKING
    st, path, _k = ps._deck_state("k3", unclassified=unclassified)
    with ps.serving(st) as base:
        page, ctl = ps.open_unheld(browser, base + path, "held", init=NOT_CHROMIUM)
        assert not _lifted(page), "the simulation left the guard lifted"
        faults = guard_faults(ps.browser_print(page), marking, NOTICE)
        ctl["kept"][0].continue_()
        page.context.close()
    assert faults == []


#: A page print rule that FORCES a body child displayed (R-71's class, for LODESTAR): one made of
#: classes that out-ranks the unlayered hide rule (0,5,1 against 0,2,2) but not its id-boosted copy
#: (1,2,2); and one with two ids (2,2,1), which only the cascade layer out-ranks. Added AFTER every
#: page stylesheet (adopted), under print media.
FORCE_SHOW = {
    "classes": ":root:not(.ls-a):not(.ls-b):not(.ls-c) body>:not(.ls-print-guard)"
    "{display:block!important}",
    "two-ids": ":root:not(#ls-a):not(#ls-b) body>:not(.ls-print-guard){display:block!important}",
}
_ADD_RULE = """(rule) => {
  const s = new CSSStyleSheet();
  s.replaceSync('@media print{' + rule + '}');
  document.adoptedStyleSheets = [...document.adoptedStyleSheets, s];
}"""
#: The guard's three copies of its hide rule, as the stylesheet holds them (each a patch anchor).
HIDE_PLAIN = "\n  html:not(.sf-print-marks) body>*:not(.ls-print-guard){display:none!important}"
HIDE_ID = (
    "\n  html:not(.sf-print-marks):not(#ls-print-guard) body>*:not(.ls-print-guard)"
    "{display:none!important}"
)
#: The whole layer block (a pin MOVED by P-FIX3, R-182: the block now also holds the layered copy
#: of the children's force, so a browser without ``@layer`` drops that copy too). It was:
#:   "\n  @layer ls-print-guard{"
#:   "\n    html:not(.sf-print-marks) body>*:not(.ls-print-guard){display:none!important}"
#:   "\n    html:not(.sf-print-marks) body>.ls-print-guard{display:block!important}"
#:   "\n  }"
LAYER = (
    "\n  @layer ls-print-guard{"
    "\n    html:not(.sf-print-marks) body>*:not(.ls-print-guard){display:none!important}"
    "\n    html:not(.sf-print-marks) body>.ls-print-guard{display:block!important}"
    "\n    html:not(.sf-print-marks) body>.ls-print-guard>:not(.ls-guard-empty)"
    "{display:block!important}"
    "\n  }"
)
#: A browser that does not parse ``@layer`` drops the whole block.
NO_LAYER: ps.Patch = ((CSS, LAYER, ""),)


def _forced_guard_faults(browser: Any, shape: str, patch: ps.Patch) -> list[str]:
    st, path, _example = _page_case("deck")
    with ps.serving(st, patch) as base:
        page = _opened(browser, base, path, example=False, init=NOT_CHROMIUM)
        page.evaluate(_ADD_RULE, FORCE_SHOW[shape])
        faults = guard_faults(ps.printed(page, "Letter"), CUI_MARKING, NOTICE)
        page.context.close()
    return faults


@pytest.mark.parametrize("shape", list(FORCE_SHOW))
def test_a_page_print_rule_cannot_show_what_the_guard_hides(browser: Any, shape: str) -> None:
    """W6 (R-71's class): under a page rule that forces every body child displayed, the guarded
    deck still prints the guard's one sheet."""
    assert _forced_guard_faults(browser, shape, ()) == []


def test_without_the_layer_the_id_boosted_hide_copy_still_holds(browser: Any) -> None:
    """A browser that does not parse ``@layer``: the id-boosted copy out-ranks every class-only
    force-show (an id beats any number of classes)."""
    assert _forced_guard_faults(browser, "classes", NO_LAYER) == []


@pytest.mark.parametrize("shape", list(FORCE_SHOW))
def test_the_layered_hide_alone_holds_against_every_force_show(browser: Any, shape: str) -> None:
    """The cascade layer out-ranks a force-show of ANY specificity: with both unlayered copies
    taken out, every shape still prints the one sheet."""
    patch = ((CSS, HIDE_PLAIN, ""), (CSS, HIDE_ID, ""))
    assert _forced_guard_faults(browser, shape, patch) == []


# ── R-70's class: a page print rule cannot HIDE the guard (P-FIX1, R-173) ──────────────────

#: A page print rule that hides the body's children, the guard included — POLARIS's four shapes
#: (``test_print_guard_non_chromium_browser.py``'s ``HOSTILE``), each added AFTER every page
#: stylesheet (adopted), the page's worst case for a tie. Against LODESTAR's guard the force rules
#: stand at (0,2,2) plain and (1,2,2) id-boosted; the layer out-ranks every unlayered rule. The
#: shapes: every body child (0,0,1); a body class keeping one child (0,2,1, #738's own shape); one
#: that out-ranks every unlayered selector of the guard's (two ids, 2,3,1), which only the layer
#: can beat; and one made of classes that out-ranks the PLAIN force (0,5,1 against 0,2,2) but not
#: the id-boosted (1,2,2) — the shape that measures the id.
HOSTILE = {
    "body-children": "body>*{display:none!important}",
    "body-class-keeps-one": "body.sf-hostile>:not(.sf-hostile-keep){display:none!important}",
    "out-ranks-the-guard": (
        ":root:not(#sf-a):not(#sf-b) body.sf-hostile>:not(.sf-hostile-keep){display:none!important}"
    ),
    "classes-out-rank-the-force": (
        ":root:not(.sf-a):not(.sf-b) body.sf-hostile>:not(.sf-hostile-keep){display:none!important}"
    ),
}
#: Adds the rule as a page print stylesheet through the CSSOM and gives the body the class it keys
#: on; returns whether the rule's selector matches the guard (the shape is MEASURED to target it).
_ADD_HOSTILE = """(rule) => {
  const s = new CSSStyleSheet();
  s.replaceSync('@media print{' + rule + '}');
  document.adoptedStyleSheets = [...document.adoptedStyleSheets, s];
  document.body.classList.add('sf-hostile');
  return document.querySelector('.ls-print-guard').matches(rule.split('{')[0]);
}"""
#: The guard's three FORCE copies, each a patch anchor (each must be in the stylesheet ONCE: a
#: patch replaces every occurrence).
FORCE_PLAIN = (
    "\n  html:not(.sf-print-marks) body>.ls-print-guard{display:block!important;"
    "visibility:visible!important;\n    position:static!important}"
)
FORCE_ID = (
    "\n  html:not(.sf-print-marks):not(#ls-print-guard) "
    "body>.ls-print-guard{display:block!important}"
)
FORCE_LAYER = "\n    html:not(.sf-print-marks) body>.ls-print-guard{display:block!important}"


def test_the_force_anchors_are_each_in_the_stylesheet_once() -> None:
    """The mutation twins below rewrite a served stylesheet by anchor; an anchor present twice
    would be removed twice (a mutant of a different size than the one the twin names)."""
    css = (ROOT / "src" / "schedule_forensics" / "web" / "static" / CSS).read_text("utf-8")
    assert [css.count(a) for a in (FORCE_PLAIN, FORCE_ID, FORCE_LAYER)] == [1, 1, 1]


def _hostile_faults(
    browser: Any, name: str, shape: str, patch: ps.Patch = (), unclassified: bool = False
) -> list[str]:
    """The guard's one sheet read after the hostile rule ``shape`` was added to a non-Chromium
    page ``name`` (the rule is first measured to match the guard)."""
    marking = UNCLASSIFIED_MARKING if unclassified else CUI_MARKING
    st, path, example = _page_case(name, unclassified)
    with ps.serving(st, patch) as base:
        page = _opened(browser, base, path, example=example, init=NOT_CHROMIUM)
        assert page.evaluate(_ADD_HOSTILE, HOSTILE[shape]), (shape, "the rule does not match")
        faults = guard_faults(ps.printed(page, "Letter"), marking, NOTICE)
        page.context.close()
    return faults


@pytest.mark.parametrize("shape", list(HOSTILE))
@pytest.mark.parametrize("name", ["deck", "one", "launch"])
def test_a_page_print_rule_cannot_hide_the_guard(browser: Any, name: str, shape: str) -> None:
    """R-70's class: in guard mode the sheet reads the marking, the notice and the marking
    whatever the page's own print CSS says — the guard FORCES itself displayed, it does not merely
    leave itself out of its own hide rule. Red by name on ``vForceLayer`` (shape
    ``out-ranks-the-guard``); ``vForceId`` goes red in the no-layer twin below."""
    assert _hostile_faults(browser, name, shape) == []


@pytest.mark.parametrize(
    "shape", ["body-children", "body-class-keeps-one", "classes-out-rank-the-force"]
)
def test_without_the_layer_the_forced_guard_still_holds(browser: Any, shape: str) -> None:
    """A browser that does not parse ``@layer``: the plain and the id-boosted force rules hold the
    guard against every class-only page rule (an id beats any number of classes)."""
    assert _hostile_faults(browser, "deck", shape, NO_LAYER) == []


@pytest.mark.parametrize("shape", list(HOSTILE))
def test_the_layer_alone_holds_the_guard_against_every_shape(browser: Any, shape: str) -> None:
    """The cascade layer out-ranks a page rule of ANY specificity: with the plain and the
    id-boosted force rules taken out, every shape still prints the guard's one sheet."""
    patch = ((CSS, FORCE_PLAIN, ""), (CSS, FORCE_ID, ""))
    assert _hostile_faults(browser, "deck", shape, patch) == []


#: What a hidden guard prints: ONE sheet with no text and no marking strip.
HIDDEN_GUARD = ["the sheet reads ''", "0 strips read the marking, not 2"]


# ── R-70's class, the POSITION force (P-FIX2, R-181 TEETH-A) ───────────────────────────────

#: A page print rule that does not hide the guard but MOVES it: absolutely or fixed-positioned
#: 300 inches above the sheet, it prints nothing on the sheet — one blank, unmarked page. Of the
#: guard ELEMENT's three force copies only the plain one carries ``position:static!important``, so
#: the display shapes above cannot see it (P-RV1 measured ``vForcePlain`` and ``vPos`` surviving
#: every display shape; P-FIX1 called the plain copy equivalent on that matrix only). Shapes: every
#: body child (0,0,1), its fixed twin, and a body class keeping one child (0,2,1) — each below the
#: plain copy's (0,2,2), so each is held (and their ``body *`` versions: the section below).
#: NOT held — named limits, each measured by P-FIX3 (R-182) on the fixed tree: a page rule that
#: forces ``position`` on the guard at or above (0,2,2) (a tie loses to the later page rule; one
#: id is enough: ``:root:not(#x) body>*``) moves it off the sheet; one at or above (0,2,2) that
#: forces ``visibility:hidden`` on the guard's CHILDREN blanks it (R-181 NOTE-B) — on the guard
#: element alone it is held, even at (0,4,2), because the children's own force shows them
#: (P-FIX4's TEXT-1: P-V2 measured it); and the nothing-to-print sheet (W8) is held by ONE
#: unlayered copy — (0,5,2) on the guard element and on its children's visibility, (0,6,2) on
#: their display and position — so a page rule above (0,5,2) hides it: six classes are enough, no
#: id needed (P-FIX4's TEXT-B, measured: ``:root`` and five ``:not(.x)``, (0,6,1), blank it for
#: display and for visibility; four, (0,5,1), is held); one id moves it, as P-FIX3 measured.
#: POLARIS holds less, not the same: its guard has no position force at all (P-RV2 NOTE-1, R-182:
#: the POLARIS backlog).
POSITIONING = {
    "absolute-off-the-sheet": "body>*{position:absolute!important;top:-300in!important}",
    "fixed-off-the-sheet": "body>*{position:fixed!important;top:-300in!important}",
    "body-class-absolute": (
        "body.sf-hostile>:not(.sf-hostile-keep){position:absolute!important;top:-300in!important}"
    ),
}
#: The plain force copy without its ``position`` declaration (``vPos``).
FORCE_PLAIN_NO_POSITION = (
    "\n  html:not(.sf-print-marks) body>.ls-print-guard{display:block!important;"
    "visibility:visible!important}"
)


def _positioned_faults(browser: Any, name: str, shape: str, patch: ps.Patch = ()) -> list[str]:
    """The guard's one sheet read after the positioning rule ``shape`` was added to a non-Chromium
    page ``name`` (the rule is first measured to match the guard)."""
    st, path, example = _page_case(name)
    with ps.serving(st, patch) as base:
        page = _opened(browser, base, path, example=example, init=NOT_CHROMIUM)
        assert page.evaluate(_ADD_HOSTILE, POSITIONING[shape]), (shape, "the rule does not match")
        faults = guard_faults(ps.printed(page, "Letter"), CUI_MARKING, NOTICE)
        page.context.close()
    return faults


@pytest.mark.parametrize("shape", list(POSITIONING))
@pytest.mark.parametrize("name", ["deck", "one", "launch"])
def test_a_page_print_rule_cannot_move_the_guard_off_the_sheet(
    browser: Any, name: str, shape: str
) -> None:
    """R-70's class, position: in guard mode the sheet reads the marking, the notice and the
    marking whatever positioning the page's own print CSS asks for — the guard FORCES itself back
    into the flow (``position:static``). Red by name on ``vForcePlain`` and ``vPos``."""
    assert _positioned_faults(browser, name, shape) == []


@pytest.mark.parametrize("shape", list(POSITIONING))
def test_without_the_layer_the_position_force_still_holds(browser: Any, shape: str) -> None:
    """A browser that does not parse ``@layer``: the plain force rule alone holds the guard in the
    flow (the layer carries no ``position`` — only the plain copy does)."""
    assert _positioned_faults(browser, "deck", shape, NO_LAYER) == []


@pytest.mark.parametrize("shape", list(POSITIONING))
@pytest.mark.parametrize(
    "patch",
    [((CSS, FORCE_PLAIN, ""),), ((CSS, FORCE_PLAIN, FORCE_PLAIN_NO_POSITION),)],
    ids=["plain-force-removed", "position-declaration-removed"],
)
def test_mutation_the_position_force_removed_prints_a_blank_unmarked_sheet_by_name(
    browser: Any, shape: str, patch: ps.Patch
) -> None:
    """The position force has teeth: without the plain copy (``vForcePlain``), or without just its
    ``position:static!important`` (``vPos``), a page rule that moves every body child off the sheet
    moves the guard too — ONE blank, unmarked sheet, named."""
    assert _positioned_faults(browser, "deck", shape, patch) == HIDDEN_GUARD


@pytest.mark.parametrize(
    ("shape", "patch"),
    [
        ("out-ranks-the-guard", ((CSS, FORCE_LAYER, ""),)),
        ("classes-out-rank-the-force", ((CSS, LAYER, ""), (CSS, FORCE_ID, ""))),
    ],
    ids=["layered-force-removed/out-ranks", "no-layer-and-id-force-removed/classes"],
)
def test_mutation_a_force_copy_removed_prints_a_blank_unmarked_sheet_by_name(
    browser: Any, shape: str, patch: ps.Patch
) -> None:
    """The force copies have teeth (R-70 for LODESTAR): without the layered one a two-id page rule
    out-ranks the id-boosted copy, and without the layer AND the id-boosted copy a five-class one
    out-ranks the plain copy — the guard's sheet prints BLANK and UNMARKED, named. (On every
    DISPLAY shape the PLAIN copy is equivalent to the other two, with and without the layer:
    removed, the same sheets print. It is NOT equivalent on a POSITIONING shape: it holds the
    guard ELEMENT's only ``position:static`` — witnessed by the position section above.)"""
    assert _hostile_faults(browser, "deck", shape, patch) == HIDDEN_GUARD


# ── R-70's class, the guard's CHILDREN (P-FIX3, R-182 PRODUCT-1) ────────────────────────────

#: A page print rule on the body's DESCENDANTS reaches the guard's own children — its two bars
#: and its notice — which the guard ELEMENT's force rules do not: before P-FIX3 only their
#: ``visibility`` was forced, and ``body *{display:none!important}`` (0,0,1) printed ONE blank,
#: unmarked sheet (P-RV2 measured it; POLARIS's bars and notice are text in body children, held
#: by its element force). The guard now forces every child but ``.ls-guard-empty`` displayed, in
#: the element's three copies — plain (0,3,2, the one with ``position:static``), id-boosted
#: (1,3,2), and in the layer — so these shapes stand where the body-child shapes do: every
#: descendant (0,0,1); a body class keeping one (0,2,1); five classes that out-rank the plain copy
#: (0,5,1) but not the id-boosted one; two ids (2,3,1), which only the layer beats; and every
#: descendant moved 300 inches up, absolutely or fixed, and its body-class version (0,2,1).
DESCENDANTS = {
    "descendants": "body *{display:none!important}",
    "body-class-descendants": "body.sf-hostile :not(.sf-hostile-keep){display:none!important}",
    "classes-out-rank-the-child-force": (
        ":root:not(.sf-a):not(.sf-b) body.sf-hostile :not(.sf-hostile-keep){display:none!important}"
    ),
    "descendants-out-rank-the-guard": (
        ":root:not(#sf-a):not(#sf-b) body.sf-hostile :not(.sf-hostile-keep){display:none!important}"
    ),
    "descendants-absolute-off-the-sheet": (
        "body *{position:absolute!important;top:-300in!important}"
    ),
    "descendants-fixed-off-the-sheet": "body *{position:fixed!important;top:-300in!important}",
    "body-class-descendants-absolute": (
        "body.sf-hostile :not(.sf-hostile-keep){position:absolute!important;top:-300in!important}"
    ),
}
#: The shapes a browser without ``@layer`` must still hold (every shape but the two-id one).
CLASS_ONLY_DESCENDANTS = [s for s in DESCENDANTS if s != "descendants-out-rank-the-guard"]
#: Adds the rule as a page print stylesheet (adopted, after every page sheet) with the body class
#: it keys on; returns whether it matches the guard and whether it matches each of its children
#: (a bar, the notice, the sentence) — the shape is MEASURED to reach what it names.
_ADD_DESCENDANT_RULE = """(rule) => {
  const s = new CSSStyleSheet();
  s.replaceSync('@media print{' + rule + '}');
  document.adoptedStyleSheets = [...document.adoptedStyleSheets, s];
  document.body.classList.add('sf-hostile');
  const sel = rule.split('{')[0];
  return [document.querySelector('.ls-print-guard').matches(sel),
    ['.ls-guard-mark', '.ls-guard-notice', '.ls-guard-empty'].every(
      (c) => document.querySelector('.ls-print-guard>' + c).matches(sel))];
}"""
#: The children's three FORCE copies (guard mode), each a patch anchor in the stylesheet ONCE.
CHILD_PLAIN = (
    "\n  html:not(.sf-print-marks) body>.ls-print-guard>:not(.ls-guard-empty)"
    "{display:block!important;position:static!important}"
)
CHILD_ID = (
    "\n  html:not(.sf-print-marks):not(#ls-print-guard) body>.ls-print-guard>:not(.ls-guard-empty)"
    "{display:block!important}"
)
CHILD_LAYER = (
    "\n    html:not(.sf-print-marks) body>.ls-print-guard>:not(.ls-guard-empty)"
    "{display:block!important}"
)
#: The nothing-to-print sheet's force (lifted): the guard's position and its children's.
_EMPTY_PAGE = "html.sf-print-marks body.ls-app:not(.ls-paged):not(:has(.ls-print-zone))"
LIFTED_POSITION = (
    f"\n  {_EMPTY_PAGE}>.ls-print-guard{{"
    "\n    display:block!important;visibility:visible!important;position:static!important}"
)
LIFTED_CHILDREN = (
    f"\n  {_EMPTY_PAGE}>.ls-print-guard>:not(.ls-guard-notice){{"
    "\n    display:block!important;position:static!important}"
)


def test_the_child_force_anchors_are_each_in_the_stylesheet_once() -> None:
    """The twins below rewrite the served stylesheet by these anchors (as the force anchors')."""
    css = (ROOT / "src" / "schedule_forensics" / "web" / "static" / CSS).read_text("utf-8")
    anchors = (CHILD_PLAIN, CHILD_ID, CHILD_LAYER, LIFTED_POSITION, LIFTED_CHILDREN)
    assert [css.count(a) for a in anchors] == [1, 1, 1, 1, 1]


def _descendant_faults(
    browser: Any, name: str, shape: str, patch: ps.Patch = (), *, lifted: bool = False
) -> list[str]:
    """The guard's one sheet read after the descendant rule ``shape`` was added: on a non-Chromium
    page (the notice between the bars) or, ``lifted``, on a page with nothing to print in Chromium
    (the "Nothing on this page prints…" sentence between them)."""
    st, path, example = _page_case(name)
    with ps.serving(st, patch) as base:
        page = _opened(browser, base, path, example=example, init="" if lifted else NOT_CHROMIUM)
        assert _lifted(page) is lifted, "the page is not in the mode the case names"
        rule = DESCENDANTS[shape] if shape in DESCENDANTS else POSITIONING[shape]
        guard, children = page.evaluate(_ADD_DESCENDANT_RULE, rule)
        assert guard and (children or shape in POSITIONING), (shape, guard, children)
        middle = NOTHING if lifted else NOTICE
        faults = guard_faults(ps.printed(page, "Letter"), CUI_MARKING, middle)
        page.context.close()
    return faults


@pytest.mark.parametrize("shape", list(DESCENDANTS))
@pytest.mark.parametrize("name", ["deck", "one", "launch", "empty"])
def test_a_descendant_print_rule_cannot_hide_or_move_the_guards_bars_and_notice(
    browser: Any, name: str, shape: str
) -> None:
    """R-70's class, descendants (PRODUCT-1): in guard mode the sheet reads the marking, the
    notice and the marking — the bars and the notice FORCED displayed and in the flow — and never
    "Nothing on this page prints…", not even on a page with nothing to print (the guard's toggle:
    that sentence belongs to the lifted sheet only). Red on P-FIX2's tree: one blank sheet."""
    assert _descendant_faults(browser, name, shape) == []


@pytest.mark.parametrize("shape", CLASS_ONLY_DESCENDANTS)
@pytest.mark.parametrize("name", ["deck", "one", "launch"])
def test_without_the_layer_the_guards_children_still_hold(
    browser: Any, name: str, shape: str
) -> None:
    """A browser that does not parse ``@layer``: the plain and id-boosted child forces hold the bars
    and the notice against every class-only descendant rule."""
    assert _descendant_faults(browser, name, shape, NO_LAYER) == []


#: The shapes the nothing-to-print sheet holds (its one copy stands at 0,5,2 / 0,6,2): every shape
#: but the two-id one, and the body-child move (the lifted guard had no position force at all).
LIFTED_SHAPES = [*CLASS_ONLY_DESCENDANTS, "absolute-off-the-sheet"]


@pytest.mark.parametrize("shape", LIFTED_SHAPES)
@pytest.mark.parametrize("name", ["launch", "empty", "compare-empty"])
def test_a_descendant_print_rule_cannot_blank_the_nothing_to_print_sheet(
    browser: Any, name: str, shape: str
) -> None:
    """W8 under R-70's class: in Chromium a page with nothing to print still prints the marking,
    "Nothing on this page prints…" and the marking — ``.ls-guard-empty`` shown there, the notice
    not. Red on P-FIX2's tree: one blank, unmarked sheet (the body-child move included)."""
    assert _descendant_faults(browser, name, shape, lifted=True) == []


@pytest.mark.parametrize(
    ("shape", "patch"),
    [
        ("descendants-out-rank-the-guard", ((CSS, CHILD_LAYER, ""),)),
        ("classes-out-rank-the-child-force", ((CSS, LAYER, ""), (CSS, CHILD_ID, ""))),
        ("descendants-absolute-off-the-sheet", ((CSS, CHILD_PLAIN, ""),)),
        (
            "descendants-absolute-off-the-sheet",
            ((CSS, CHILD_PLAIN, CHILD_PLAIN.replace(";position:static!important", "")),),
        ),
    ],
    ids=[
        "layered-child-force-removed/two-ids",
        "no-layer-and-id-child-force-removed/classes",
        "plain-child-force-removed/absolute",
        "child-position-removed/absolute",
    ],
)
def test_mutation_a_child_force_copy_removed_prints_a_blank_unmarked_sheet_by_name(
    browser: Any, shape: str, patch: ps.Patch
) -> None:
    """Each child force copy has teeth: without the layered one a two-id descendant rule out-ranks
    the id-boosted copy; without the layer AND the id-boosted copy a five-class one out-ranks the
    plain copy; without the plain copy, or only its ``position:static``, every descendant moves
    off the sheet — the guard's sheet prints BLANK and UNMARKED, named."""
    assert _descendant_faults(browser, "deck", shape, patch) == HIDDEN_GUARD


def test_mutation_the_toggle_dropped_prints_the_nothing_sentence_on_a_guarded_deck(
    browser: Any,
) -> None:
    """The children's force keeps the toggle: with ``:not(.ls-guard-empty)`` dropped from the plain
    copy, a guarded DECK (a page with slides) prints "Nothing on this page prints…" under the
    notice — named, by reading the whole sheet."""
    st, path, _example = _page_case("deck")
    patch = ((CSS, CHILD_PLAIN, CHILD_PLAIN.replace(":not(.ls-guard-empty)", "*")),)
    with ps.serving(st, patch) as base:
        page = _opened(browser, base, path, example=False, init=NOT_CHROMIUM)
        pdf = ps.printed(page, "Letter")
        page.context.close()
    assert guard_faults(pdf, CUI_MARKING, NOTICE + NOTHING) == []


@pytest.mark.parametrize(
    ("shape", "patch"),
    [
        (
            "descendants",
            (
                (
                    CSS,
                    LIFTED_CHILDREN,
                    f"\n  {_EMPTY_PAGE}>.ls-print-guard .ls-guard-empty{{display:block}}",
                ),
            ),
        ),
        (
            "descendants-absolute-off-the-sheet",
            (
                (
                    CSS,
                    LIFTED_POSITION,
                    LIFTED_POSITION.replace(";position:static!important", ""),
                ),
            ),
        ),
    ],
    ids=["children-force-reverted/descendants", "guard-position-removed/absolute"],
)
def test_mutation_the_nothing_to_print_force_removed_blanks_its_sheet_by_name(
    browser: Any, shape: str, patch: ps.Patch
) -> None:
    """The lifted force has teeth: with the children's force put back as it was (``.ls-guard-empty``
    shown without ``!important``, the bars not forced), or without the guard's own
    ``position:static``, the nothing-to-print sheet prints BLANK and UNMARKED, named."""
    assert _descendant_faults(browser, "empty", shape, patch, lifted=True) == HIDDEN_GUARD


# ── W7: scripting off — no script, no class: the guard's sheet ──────────────────────────────


@pytest.mark.parametrize("name", ["deck", "launch"])
def test_with_scripting_off_the_print_is_the_guards_one_marked_sheet(
    browser: Any, name: str
) -> None:
    """W7: scripting off, ``printguard.js`` never runs, so the guard stays: the studio holding a
    deck and the launch page each print the guard's one sheet."""
    st, path, _example = _page_case(name)
    with ps.serving(st) as base:
        page = ps.open_page(browser, base + path, scripts=False)
        page.emulate_media(media="print")
        pdf = page.pdf(width="11in", height="8.5in", print_background=False)
        page.context.close()
    assert guard_faults(bytes(pdf), CUI_MARKING, NOTICE) == []


@pytest.mark.parametrize("name", ["deck", "launch"])
def test_with_scripting_off_an_unclassified_session_prints_the_unclassified_marking(
    browser: Any, name: str
) -> None:
    """W7 (P-FIX1, R-173; the safe direction): scripting off, the guard's bars are the server's —
    an UNCLASSIFIED session prints Unclassified twice, never CUI. Red by name on ``vFrameAlwaysCui``
    (the frame renders ``print_guard(False)``) and ``vLaunchAlwaysCui`` (the launch page does)."""
    st, path, _example = _page_case(name, unclassified=True)
    with ps.serving(st) as base:
        page = ps.open_page(browser, base + path, scripts=False)
        page.emulate_media(media="print")
        pdf = page.pdf(width="11in", height="8.5in", print_background=False)
        page.context.close()
    assert guard_faults(bytes(pdf), UNCLASSIFIED_MARKING, NOTICE) == []


# ── W13: on screen the guard is not there — the block is PRINT-ONLY (P-FIX4, R-187 TEETH-2) ─

#: Read on SCREEN (no print media, no click): the guard element's display and box, the app root's
#: display and box, and whether the page's first link is what a pointer at its centre would hit.
_SCREEN = """() => {
  const g = document.querySelector('.ls-print-guard'), r = document.querySelector('.ls-root');
  const box = (el) => { const b = el.getBoundingClientRect(); return [b.width, b.height]; };
  const a = document.querySelector('a[href]'), b = a.getBoundingClientRect();
  const hit = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2);
  return {guard: [getComputedStyle(g).display, ...box(g)], root: [getComputedStyle(r).display,
    ...box(r)], link: !!hit && (hit === a || a.contains(hit))};
}"""


def screen_faults(page: Any) -> list[str]:
    """What the page shows on SCREEN, read from the page itself: the guard is ``display:none``
    with no box, the app has its box and is not hidden, and its first link is the element a
    pointer at its centre reaches. A behaviour read — it clicks nothing, so a failure names what
    is wrong instead of timing out (R-187 TEETH-2)."""
    got = page.evaluate(_SCREEN)
    faults = []
    if got["guard"][0] != "none" or got["guard"][1] or got["guard"][2]:
        faults.append(f"the guard shows on screen ({got['guard']})")
    if got["root"][0] == "none" or not got["root"][1] or not got["root"][2]:
        faults.append(f"the app is hidden on screen ({got['root']})")
    if not got["link"]:
        faults.append("the app's first link is not what a pointer at its centre reaches")
    return faults


#: How a page reaches the screen: Chromium (the guard lifted), a browser with no Chromium brand
#: (``html:not(.sf-print-marks)`` — the guard's own selectors match), scripting off (no class).
SCREEN_MODES = {
    "chromium": {},
    "non-chromium": {"init": NOT_CHROMIUM},
    "scripting-off": {"scripts": False},
}


def _screen(browser: Any, name: str, mode: str, patch: ps.Patch = ()) -> list[str]:
    st, path, _example = _page_case(name)
    with ps.serving(st, patch) as base:
        page = ps.open_page(browser, base + path, example=False, **SCREEN_MODES[mode])
        if mode != "scripting-off" and path != "/launch":
            page.wait_for_timeout(200)
        faults = screen_faults(page)
        page.context.close()
    return faults


@pytest.mark.parametrize("mode", list(SCREEN_MODES))
@pytest.mark.parametrize("name", ["deck", "empty", "compare-empty", "launch"])
def test_on_screen_the_guard_is_not_there_and_the_app_is_visible_and_clickable(
    browser: Any, name: str, mode: str
) -> None:
    """The guard's rules are PRINT-ONLY (R-187 TEETH-2): on screen — in Chromium, in a browser
    with no Chromium brand and with scripting off, the three ways the guard's selectors can match
    — the guard is ``display:none`` with no box and the app is shown and reachable. Without the
    ``@media print`` a non-Chromium browser would hide the whole app ON SCREEN. Red by name, as
    behaviour, on the twins below."""
    assert _screen(browser, name, mode) == []


#: The block's ``@media print`` as ``@media all`` (``g9b``): the hide rules apply on screen.
SCREEN_MEDIA = (
    CSS,
    "@media print{\n  .ls-print-guard .ls-mark-bar{",
    "@media all{\n  .ls-print-guard .ls-mark-bar{",
)
#: The guard's base ``display:none`` gone (``g1``): the guard shows on screen.
SCREEN_BASE = (
    CSS,
    ".ls-print-guard,.ls-print-guard .ls-guard-empty{display:none}",
    ".ls-print-guard .ls-guard-empty{display:none}",
)


@pytest.mark.parametrize("mode", ["non-chromium", "scripting-off"])
@pytest.mark.parametrize("name", ["deck", "launch"])
@pytest.mark.parametrize(
    ("patch", "fault"),
    [
        (SCREEN_MEDIA, "the app is hidden on screen"),
        (SCREEN_MEDIA, "the guard shows on screen"),
        (SCREEN_BASE, "the guard shows on screen"),
    ],
    ids=["media-all/app-hidden", "media-all/guard-shown", "base-display-gone/guard-shown"],
)
def test_mutation_a_guard_that_is_not_print_only_is_named_on_screen(
    browser: Any, name: str, mode: str, patch: tuple[str, str, str], fault: str
) -> None:
    """Each screen check has teeth: with the guard block's ``@media print`` turned into
    ``@media all``, the app is hidden and the guard shown on screen (not a click that times out:
    a sentence); with the guard's base ``display:none`` gone, the guard shows on screen.
    ``media-all`` does not reach Chromium (the lifted class has none of its selectors), so that
    mode is not in the twin."""
    faults = _screen(browser, name, mode, (patch,))
    assert any(f.startswith(fault) for f in faults), (fault, faults)


#: The app's root takes no pointer (``pointer-events:none`` on ``.ls-root``): its first link is no
#: longer what a pointer at its centre reaches, though the app is shown and has its box (P-1).
SCREEN_NO_POINTER = (
    CSS,
    ".ls-print-guard,.ls-print-guard .ls-guard-empty{display:none}",
    ".ls-root{pointer-events:none}\n.ls-print-guard,.ls-print-guard .ls-guard-empty{display:none}",
)


@pytest.mark.parametrize("mode", list(SCREEN_MODES))
@pytest.mark.parametrize("name", ["deck", "launch"])
def test_mutation_an_app_that_takes_no_pointer_is_named_on_screen(
    browser: Any, name: str, mode: str
) -> None:
    """The screen check's THIRD fault has its own twin (P-1; W13's other two have the one above):
    with ``pointer-events:none`` on the app's root the app is shown and has its box, so neither
    of the first two faults fires — only "the app's first link is not what a pointer at its
    centre reaches" says so. Without this twin that check could be deleted and every test here
    would stay green (it was: 24 passed)."""
    faults = _screen(browser, name, mode, (SCREEN_NO_POINTER,))
    assert faults == ["the app's first link is not what a pointer at its centre reaches"], faults


# ── W8: lifted, and nothing to print — the marking and the sentence ─────────────────────────


@pytest.mark.parametrize("unclassified", [False, True], ids=["cui", "unclassified"])
@pytest.mark.parametrize("name", ["launch", "empty", "compare-empty"])
def test_a_page_with_nothing_to_print_prints_its_marking_and_says_so(
    browser: Any, name: str, unclassified: bool
) -> None:
    """W8 (R-100 Q5): in Chromium (lifted) a page with no slide prints ONE sheet — the marking,
    "Nothing on this page prints…", the marking. Red before lane P: one sheet, nothing on it."""
    marking = UNCLASSIFIED_MARKING if unclassified else CUI_MARKING
    st, path, _example = _page_case(name, unclassified)
    with ps.serving(st) as base:
        page = _opened(browser, base, path, example=False)
        assert _lifted(page), "Chromium did not lift the guard"
        faults = guard_faults(ps.printed(page, "Letter"), marking, NOTHING)
        page.context.close()
    assert faults == []


# ── W9: the notice and the sentence legible as printed ──────────────────────────────────────


def _line_inks(pdf: bytes) -> list[tuple[str, float]]:
    """Every line of the one sheet with its ink's contrast as printed (its alpha over the last
    fill under it, else the white sheet)."""
    sheet = _Paper(pdf).sheets[0]
    out = []
    for y, (text, ink) in sorted(sheet.lines.items()):
        grounds = [rgb for top, bottom, rgb in sheet.fills if top <= y <= bottom]
        ground = grounds[-1] if grounds else (1.0, 1.0, 1.0)
        out.append((text, round(_contrast(_composite(ink, sheet.alphas[y], ground), ground), 2)))
    return out


@pytest.mark.parametrize("view", ps.VIEWS)
@pytest.mark.parametrize("case", ["guarded", "nothing"])
def test_the_guards_words_and_bars_are_legible_with_background_graphics_off(
    browser: Any, case: str, view: str
) -> None:
    """W9: every line of the guard's sheet — both bars and the notice (guarded) or the sentence
    (nothing to print) — at least 4.5 : 1 as printed with background graphics off, in every view
    (the print tokens are Bright in every view). Measured: 18.48 : 1 and 10.37 : 1."""
    st, path, _example = _page_case("deck" if case == "guarded" else "empty")
    init = NOT_CHROMIUM if case == "guarded" else ""
    with ps.serving(st) as base:
        page = _opened(browser, base, path, example=False, init=init, view=view)
        inks = _line_inks(ps.printed(page, "Letter", background=False))
        page.context.close()
    assert len(inks) >= 3, inks
    assert [(t, r) for t, r in inks if r < ps.AA] == []


# ── W10, W11: the words are POLARIS's; the file is POLARIS's, served as it is ───────────────


def test_lodestars_notice_is_polariss_word_for_word() -> None:
    """W10 (R-100 Q4): one notice for both programs, typed here as the oracle."""
    from schedule_forensics.web import lodestar_shell
    from schedule_forensics.web.chrome import _PRINT_GUARD_NOTICE

    assert lodestar_shell.PRINT_GUARD_NOTICE == _PRINT_GUARD_NOTICE == NOTICE
    assert lodestar_shell.PRINT_NOTHING == NOTHING


def test_printguard_is_served_byte_for_byte_the_packages_file() -> None:
    """W11 (R-100 Q3): ``/static/printguard.js`` answers 200 with the package's file, unchanged
    (the archive's member is held to the file by ``test_lodestar_pyz.py``). Red before lane P:
    404 — no LODESTAR page could load it."""
    with ps.serving(LodestarState()) as base:
        port = int(base.rsplit(":", 1)[1])
        reply = request(port, "GET", "/static/printguard.js")
    assert reply.status == 200
    served, packaged = (
        hashlib.sha256(b).hexdigest() for b in (reply.body, PRINTGUARD.read_bytes())
    )
    assert served == packaged
    assert reply.headers["content-type"].startswith("text/javascript")


# ── W12 (N4): the selection is gone before the print is laid out ────────────────────────────

#: Read in ONE evaluate: the selection's length, ``beforeprint`` dispatched, the length again —
#: the print is laid out after the event's listeners, so "inside" is what the print sees.
_SELECTION_AT_PRINT = """() => {
  const before = String(getSelection()).length;
  dispatchEvent(new Event('beforeprint'));
  const inside = String(getSelection()).length, ranges = getSelection().rangeCount;
  dispatchEvent(new Event('afterprint'));
  return [before, inside, ranges];
}"""
_TITLE_AT_PRINT = """() => {
  const n = document.getElementById('lsTitle');
  n.focus(); n.select();
  const before = [n.selectionStart, n.selectionEnd];
  dispatchEvent(new Event('beforeprint'));
  const inside = [n.selectionStart, n.selectionEnd];
  dispatchEvent(new Event('afterprint'));
  return [before, inside];
}"""


def _selection_at_print(browser: Any, name: str, patch: ps.Patch = ()) -> dict[str, Any]:
    st, path, example = _page_case(name)
    with ps.serving(st, patch) as base:
        page = _opened(browser, base, path, example=example)
        page.keyboard.press("Control+A")
        got: dict[str, Any] = {"ctrl_a": page.evaluate(_SELECTION_AT_PRINT)}
        if page.query_selector("#lsTitle"):
            # PAGE RE-HOMED (item 12): Format ▸ Title… (was: the rail's, always shown)
            reveal(page, "#lsTitle")
            page.fill("#lsTitle", "a typed slide title")
            got["title"] = page.evaluate(_TITLE_AT_PRINT)
        page.context.close()
    return got


@pytest.mark.parametrize("name", ["one", "deck", "launch", "pair"])
def test_a_selection_is_cleared_before_the_print_is_laid_out(browser: Any, name: str) -> None:
    """W12 (N4, R-168): after a real Ctrl+A the selection is EMPTY inside ``beforeprint`` (so the
    dialog does not offer "Selection only"); in the slide-title box the selection collapses too.
    Red before lane P on all four pages: the selection kept whole (4297, 4408, 2197, 11392)."""
    got = _selection_at_print(browser, name)
    before, inside, ranges = got["ctrl_a"]
    assert before > 0, "Ctrl+A selected nothing: the check is not measured"
    assert (inside, ranges) == (0, 0), got
    if "title" in got:
        (start, end), (in_start, in_end) = got["title"]
        assert end > start, "the title box's text was not selected: not measured"
        assert in_start == in_end, got


# ── the mutation twins ──────────────────────────────────────────────────────────────────────


def test_mutation_a_guard_file_that_keeps_the_selection_is_named(browser: Any) -> None:
    """``mSel``: ``printguard.js`` without its ``removeAllRanges()`` — W12 reads the selection
    whole inside ``beforeprint``."""
    patch = (("printguard.js", "if (selection) selection.removeAllRanges();", ";"),)
    got = _selection_at_print(browser, "one", patch)
    before, inside, _ranges = got["ctrl_a"]
    assert before > 0 and inside == before, got


@pytest.mark.parametrize(
    ("shape", "patch"),
    [
        ("two-ids", ((CSS, LAYER, LAYER.replace("{display:none!important}", "{}")),)),
        ("classes", ((CSS, LAYER, ""), (CSS, HIDE_ID, ""))),
    ],
    ids=["layered-hide-removed/two-ids", "no-layer-and-id-copy-removed/classes"],
)
def test_mutation_a_hide_copy_removed_prints_the_deck_by_name(
    browser: Any, shape: str, patch: ps.Patch
) -> None:
    """The hide copies have teeth (ADR-0566's twins): without the layered one a two-id force-show
    out-ranks the id-boosted copy, and without the layer AND the id-boosted copy a class-only one
    out-ranks the plain copy — the deck prints beside the guard's sheet, named."""
    faults = _forced_guard_faults(browser, shape, patch)
    assert faults and faults[0].startswith("prints ") and faults[0] != "prints 1 sheets, not one"
