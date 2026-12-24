"""LODESTAR 2.8, item 12: the title bar and its menus (builder B, stage 2; lead A190's plan,
decision "Item 12: the title bar and menus", premises P8 and P9).

The operator (2026-12-18): "Mirror the way Microsoft uses drop down menus and title bars … If it
is not a required field then put it in a drop down menu in a title bar." Pinned here, on the
served page and the state the studio's script paints from, with no browser:

* **The menu bar** — a third swapped region, ``bar`` (P9 fell: the header was never swapped), in
  the frame right under the header: File · Edit · View · Format · Data · Help, each a
  ``<details>`` (the compliance drawer's no-script pattern) holding real controls. An entry that
  does not apply to the page or its state is not there.
* **The panes** — every control that needs typing or choosing sits in a pane under the bar,
  hidden unless it is the ``:target`` (P8); each pane entry names a pane that holds its controls,
  and every 303 landing fragment lands inside a pane or the side panel.
* **Every id survives** the move (the command palette clicks them by id), and no id is used twice
  in any state.
* **The side panel holds only REQUIRED fields** — a file while nothing is drawn, a schedule's
  swimlane field and include flag while they are not chosen — and is EMPTY (hidden; the slide
  takes the width) once they are satisfied.
* **LAW 1** — the marking switch stays in the header, out of every menu; no form is nested.

The oracle values (menu names, entry labels, the old ids) are TYPED here; the old ids were
measured on the stage-1 tree (028a859c) and are the census every new page must still hold.
"""

from __future__ import annotations

import datetime as dt
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest
import test_lodestar_studio_schedule_controls as cc
from lodestar_probe import ROWS
from test_lodestar_lane_s_restore import RISK_ROWS

from schedule_forensics.lodestar import server as server_mod
from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.web import lodestar_actions as la
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web import lodestar_studio
from schedule_forensics.web.onepager import linkable_items
from web.onepager_twin import twin_xlsx

TODAY = dt.date(2026, 9, 1)
MAX = 50 * 1024 * 1024
STATIC = Path(lodestar_studio.__file__).resolve().parent / "static"
PATHS = {"timeline": "/onepager", "compare": "/onepager-compare"}

#: The six menus, in order (typed: the operator's Microsoft model).
MENUS = ("File", "Edit", "View", "Format", "Data", "Help")


# ── sessions ──────────────────────────────────────────────────────────────────────────────────


def act(st: LodestarState, verb: str, page: str = "timeline", /, **params: str) -> la.Outcome:
    return la.perform(st, st.history, verb, {"page": page, **params}, max_bytes=MAX)


def upload(
    st: LodestarState, name: str, data: bytes, page: str = "timeline", **fields: str
) -> la.Outcome:
    schedule = (sr.read_mspdi(data, name), ls.digest(data)) if name.endswith(".xml") else None
    return la.perform(
        st,
        st.history,
        "upload",
        {"page": page, **fields},
        max_bytes=MAX,
        upload=(name, data),
        schedule=schedule,
    )


#: The sessions every check runs over: ``name -> what it holds``.
STATES = {
    "empty": "nothing loaded",
    "example": "the example list (Timeline) and the example pair (Compare)",
    "rich": "the example list and pair, a logic link on each, a hand item, a colour, risks",
    "waiting": "a schedule whose fields are not chosen, on the Timeline and in PRIOR",
    "mapped": "a mapped schedule (Timeline) and a mapped pair holding a target (Compare)",
    "half": "an Excel list in PRIOR alone; the Timeline holds a hand item alone",
}


def session(name: str) -> LodestarState:
    st = LodestarState()
    if name in ("example", "rich"):
        act(st, "example")
        act(st, "example", "compare")
    if name == "rich":
        keys = [k for k, _label, _row in linkable_items(st)]
        assert act(st, "links", action="add", pred=keys[0], succ=keys[1], kind="FS").label
        from schedule_forensics.web.onepager_compare import linkable_rows

        rows = [k for k, _label, _row in linkable_rows(st)]
        assert act(st, "links", "compare", action="add", pred=rows[0], succ=rows[1]).label
        assert act(st, "manual", name="By hand", kind="milestone", start="2026-05-01",
                   newlane="Added lane").label  # fmt: skip
        assert act(st, "colours", lane1="Dallas", colour1="Teal").label
        risks = la.perform(
            st,
            st.history,
            "upload",
            {"page": "timeline", "kind": "risks"},
            max_bytes=MAX,
            upload=("risks.xlsx", twin_xlsx(RISK_ROWS)),
        )
        assert risks.label, risks
    if name == "waiting":
        upload(st, "March.xml", cc.PRIOR_XML)
        upload(st, "March.xml", cc.PRIOR_XML, "compare", slot="prior")
    if name == "mapped":
        upload(st, "March.xml", cc.PRIOR_XML)
        act(st, "mapping", lane=cc.LANE, include=cc.FLAG)
        upload(st, "March.xml", cc.PRIOR_XML, "compare", slot="prior")
        upload(st, "April.xml", cc.CURRENT_XML, "compare", slot="current")
        for slot in ("prior", "current"):
            act(st, "mapping", "compare", slot=slot, lane=cc.LANE, include=cc.FLAG)
        assert act(st, "target", "compare", target="4").label
    if name == "half":
        upload(st, "Prior.xlsx", twin_xlsx(ROWS), "compare", slot="prior")
        assert act(st, "manual", name="By hand", kind="milestone", start="2026-05-01",
                   newlane="Added lane").label  # fmt: skip
    return st


def served(st: LodestarState, page: str) -> str:
    return lodestar_studio.studio_page(st, st.history, page, TODAY, TODAY)


class _Tree(HTMLParser):
    """Every element as ``(tag, attrs, ancestors' (tag, id, class))`` — and every id, in order."""

    VOID = frozenset({"input", "meta", "link", "br", "img", "hr", "source", "wbr", "use"})

    def __init__(self, text: str) -> None:
        super().__init__(convert_charrefs=True)
        self.els: list[tuple[str, dict[str, str], tuple[tuple[str, str, str], ...]]] = []
        self.ids: list[str] = []
        self.nested: list[str] = []
        #: per element (as ``els``): is it, or an element it is inside, ``hidden``?
        self.hidden: list[bool] = []
        self._stack: list[tuple[str, str, str]] = []
        self._hid: list[bool] = []
        self.feed(text)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: v or "" for k, v in attrs}
        if tag == "form" and any(t == "form" for t, _i, _c in self._stack):
            self.nested.append(a.get("action", ""))
        self.els.append((tag, a, tuple(self._stack)))
        under = "hidden" in a or any(self._hid)
        self.hidden.append(under)
        if "id" in a:
            self.ids.append(a["id"])
        if tag not in self.VOID:
            self._stack.append((tag, a.get("id", ""), a.get("class", "")))
            self._hid.append(under)

    def handle_endtag(self, tag: str) -> None:
        if tag in self.VOID:
            return
        for at in range(len(self._stack) - 1, -1, -1):
            if self._stack[at][0] == tag:
                del self._stack[at:]
                del self._hid[at:]
                return

    def inside(self, ident: str) -> list[tuple[str, dict[str, str]]]:
        return [(t, a) for t, a, up in self.els if any(i == ident for _t, i, _c in up)]

    def ancestors(self, ident: str) -> tuple[tuple[str, str, str], ...]:
        return next(up for _t, a, up in self.els if a.get("id") == ident)


def _block(text: str, ident: str, tag: str) -> str:
    """The element ``<tag … id=ident …>`` whole (``""`` when absent)."""
    m = re.search(rf"<{tag}\b[^>]*\bid={ident}\b", text)
    if m is None:
        return ""
    depth = 0
    for step in re.finditer(rf"<(/?){tag}\b", text[m.start() :]):
        depth += -1 if step.group(1) else 1
        if not depth:
            return text[m.start() : text.index(">", m.start() + step.end()) + 1]
    raise AssertionError(f"<{tag} id={ident}> is not closed")


def _inner(text: str, ident: str, tag: str) -> str:
    whole = _block(text, ident, tag)
    return whole[whole.index(">") + 1 : -len(f"</{tag}>")] if whole else ""


def _menu(text: str, name: str) -> str:
    """The ``<details class=ls-menu>`` whose summary reads ``name``."""
    for m in re.finditer(r"<details class=ls-menu\b", text):
        depth = 0
        for step in re.finditer(r"<(/?)details\b", text[m.start() :]):
            depth += -1 if step.group(1) else 1
            if not depth:
                whole = text[m.start() : m.start() + step.end()]
                summary = re.search(r"<summary[^>]*>(.*?)</summary>", whole, re.S)
                if summary and _words(summary.group(1)) == name:
                    return whole
                break
    return ""


def _words(markup: str) -> str:
    import html as _html

    return " ".join(_html.unescape(re.sub(r"<[^>]*>", " ", markup)).split())


def _entries(menu: str) -> list[str]:
    """A menu's entries, in order: each ``.ls-menu-item`` by its words."""
    out = []
    for m in re.finditer(r"<(a|button|label)\b[^>]*\bclass=\"?[^\">]*ls-menu-item[^>]*>(.*?)</\1>",
                         menu, re.S):  # fmt: skip
        out.append(_words(m.group(2)))
    return out


# ── 1. the menu bar: a swapped region, six menus, in the frame under the header ──────────────


@pytest.mark.parametrize("page", ["timeline", "compare"])
@pytest.mark.parametrize("state", ["empty", "example", "mapped"])
def test_both_pages_carry_the_menu_bar_with_its_six_menus(page: str, state: str) -> None:
    text = served(session(state), page)
    order = [m.start() for m in re.finditer(r"<header class=ls-header|<div class=ls-bar id=lsBar>|"
                                            r"<div class=ls-credit>", text)]  # fmt: skip
    assert len(order) == 3 and text.index("<header class=ls-header") == order[0], order
    assert text.index("<div class=ls-bar id=lsBar>") == order[1], "the bar is not under the header"
    bar = _inner(text, "lsBar", "div")
    names = [_words(s) for s in re.findall(r"<details class=ls-menu\b[^>]*><summary[^>]*>(.*?)"
                                           r"</summary>", bar, re.S)]  # fmt: skip
    assert names == list(MENUS), names
    assert "<nav class=ls-menubar" in bar


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_bar_is_a_region_the_script_swaps(page: str) -> None:
    """P9: the state carries ``regions.bar`` — the SAME HTML the page serves in ``#lsBar`` —
    and the script swaps it as it swaps ``main`` and ``rail``."""
    st = session("rich")
    lodestar_studio.studio_state(st, st.history, page, TODAY, TODAY)  # its one-shot messages
    text = served(st, page)
    state = lodestar_studio.studio_state(st, st.history, page, TODAY, TODAY)
    assert set(state["regions"]) == {"main", "rail", "bar"}
    assert state["regions"]["bar"] == _inner(text, "lsBar", "div")
    script = (STATIC / "lodestar_studio.js").read_text(encoding="utf-8")
    assert 'swap("lsBar", st.regions.bar)' in script


#: Each menu's entries, by page and state (typed; an entry that does not apply is absent).
_FILE_SLIDE_T = [
    "Open a list or a schedule…",
    "Load the example list",
    "Restore a slide…",
    "Clear",
    "Export PowerPoint",
    "Export Excel",
    "Export PDF",
    "Print every slide",
    "Quit",
]
ENTRIES: dict[tuple[str, str], dict[str, list[str]]] = {
    ("timeline", "empty"): {
        "File": ["Open a list or a schedule…", "Load the example list", "Restore a slide…", "Quit"],
        "Edit": ["Undo", "Redo", "Add a task or milestone…"],
        "View": ["Dark", "Bright", "High contrast", "Console", "Change history", "Session log…"],
        "Format": ['Hide the "added by hand" mark'],
        "Data": ["Risks…"],
        "Help": [
            "Tour",
            "Show me: Draw a logic link",
            "Show me: Drag to link",
            "Show me: Move the data date",
            "Show me: Narrow the date window",
            "Show me: Compare two lists",
            "Keyboard shortcuts…",
            "Handling & export control",
        ],
    },
    ("timeline", "rich"): {
        "File": _FILE_SLIDE_T,
        "Edit": [
            "Undo",
            "Redo",
            "Add a task or milestone…",
            "Remove the items added by hand",
            "Logic links…",
            "Remove all links",
        ],
        "View": [
            "Dark",
            "Bright",
            "High contrast",
            "Console",
            "Full screen",
            "DATA table",
            "Change history",
            "Session log…",
        ],
        # MOVED BY NAME (LODESTAR 2.8.1, R-A192-14): WAS "Swimlane colours…" — two entries, each
        # named for what it colours (on both pages). ADDED (LODESTAR 2.10): "Timescale…", on both
        "Format": [
            "Title…",
            "Date window…",
            "Timescale…",
            "Swimlane background colour…",
            "Bar and milestone colour…",
            'Hide the "added by hand" mark',
        ],
        "Data": ["Excel columns…", "Risks…"],
    },
    ("compare", "rich"): {
        "File": [
            "Open the PRIOR and CURRENT…",
            "Load the example pair",
            "Restore a slide…",
            "Clear both",
            "Export PowerPoint",
            "Export Excel",
            "Export PDF",
            "Print every slide",
            "Quit",
        ],
        "Edit": ["Undo", "Redo", "Logic links…", "Remove all links"],
        # ADDED (LODESTAR 2.8.1): Compare's "Pushed by / Why" — on a pair of Excel lists the entry
        # itself says what it needs
        "Format": [
            "Title…",
            "Date window…",
            "Timescale…",
            "Swimlane background colour…",
            "Bar and milestone colour…",
            'Show "Pushed by / Why" (needs two schedules)',
        ],
        "Data": ["Excel columns…", "Risks…", "Swap PRIOR and CURRENT"],
    },
    ("timeline", "mapped"): {
        "File": [
            "Open a list or a schedule…",
            "Add another schedule…",
            *_FILE_SLIDE_T[1:],
        ],
    },
    ("compare", "mapped"): {
        "Format": [
            "Title…",
            "Date window…",
            "Timescale…",
            "Hide % complete",  # ADDED (LODESTAR 2.10): only where the bars drawn have a percent
            "Swimlane background colour…",
            "Bar and milestone colour…",
            'Show "Pushed by / Why"',
        ],
        "Data": ["Excel columns…", "Risks…", "Swap PRIOR and CURRENT", "Driving slack…"],
    },
}


@pytest.mark.parametrize("page,state", sorted(ENTRIES))
def test_each_menu_holds_its_entries_and_none_that_does_not_apply(page: str, state: str) -> None:
    text = served(session(state), page)
    bar = _inner(text, "lsBar", "div")
    got = {name: _entries(_menu(bar, name)) for name in ENTRIES[(page, state)]}
    assert got == ENTRIES[(page, state)]


#: A pane entry's pane, and a control each must hold: ``pane id -> (entry, a control's id)``.
PANES = {
    "lsPaneOpen": "lsDropAdd",
    "lsPaneRestore": "lsFileRestore",
    "lsPaneTitle": "lsTitle",
    "lsPaneWindow": "lsWinFrom",
    "lsPaneTimescale": "lsTimescale",
    "lsPaneGrounds": "lsGrounds",
    "lsPaneColours": "lsColours",
    "lsPaneHand": "lsManual",
    "lsPaneLinks": "lsLinkForm",
    "lsPaneColumns": "lsFields",
    "lsPaneRisks": "lsFileRisks",
    "lsPaneLog": "lsLog",
    "lsPaneKeys": "",
}


@pytest.mark.parametrize("state", ["rich", "mapped"])
def test_each_pane_entry_names_a_pane_under_the_bar_that_holds_its_controls(state: str) -> None:
    st = session(state)
    seen = set()
    for page in ("timeline", "compare"):
        text = served(st, page)
        tree = _Tree(_inner(text, "lsBar", "div"))
        panes = {a["id"] for t, a, _up in tree.els if "ls-pane" in a.get("class", "").split()}
        hrefs = [a["href"][1:] for t, a, _up in tree.els if "data-ls-pane" in a]
        assert hrefs and set(hrefs) <= panes, (page, set(hrefs) - panes)
        for pane in panes:
            assert pane in hrefs, (page, pane, "no entry opens it")
            held = PANES.get(pane, "")
            if held and any(a.get("id") == held for _t, a in tree.inside(pane)):
                seen.add(pane)
    if state == "rich":
        assert {"lsPaneTitle", "lsPaneWindow", "lsPaneTimescale", "lsPaneGrounds", "lsPaneColours",
                "lsPaneHand", "lsPaneLinks", "lsPaneRisks",
                "lsPaneRestore", "lsPaneLog"} <= seen, seen  # fmt: skip
    else:
        assert {"lsPaneOpen", "lsPaneColumns"} <= seen, seen


#: Each landing fragment, the action that lands there, and the session it is pressed in.
LANDINGS = [
    # a link change lands on the pane's own form, there whether or not a link is held
    # (V-A190-4: ``#lsLinks``, the list, is on no page holding no link — seen red there)
    ("rich", "timeline", "links", "#lsLinkForm"),
    ("example", "timeline", "links", "#lsLinkForm"),
    ("example", "compare", "links", "#lsLinkForm"),
    ("rich", "timeline", "colours", "#lsColours"),
    ("rich", "timeline", "grounds", "#lsGrounds"),
    ("rich", "timeline", "timescale", "#lsTimescale"),
    ("rich", "timeline", "manual", "#lsManual"),
    ("rich", "compare", "colours", "#lsColours"),
    ("rich", "compare", "grounds", "#lsGrounds"),
    ("rich", "compare", "timescale", "#lsTimescale"),
    ("mapped", "compare", "target", "#lsSlack"),
    ("mapped", "compare", "slack", "#lsSlack"),
    ("mapped", "timeline", "mapping", "#lsFields"),
    ("mapped", "compare", "mapping", "#lsFieldsPrior"),
    ("waiting", "timeline", "mapping", "#lsFields"),
    ("waiting", "compare", "mapping", "#lsFieldsPrior"),
]


@pytest.mark.parametrize("state,page,action,fragment", LANDINGS)
def test_every_landing_fragment_lands_in_a_pane_or_the_side_panel(
    state: str, page: str, action: str, fragment: str
) -> None:
    """A 303 with scripting off lands on ``fragment`` (``server._LANDING`` /
    ``_FIELDS_LANDING``): the element is on the page, and inside a pane — which ``:target``
    shows — or in the side panel, which is shown."""
    form = {"slot": "prior"} if page == "compare" and action == "mapping" else {}
    assert server_mod._landing(action, page, form) == fragment
    tree = _Tree(served(session(state), page))
    ident = fragment[1:]
    assert ident in tree.ids, (fragment, "the landing is on no element of the page")
    up = tree.ancestors(ident)
    in_pane = any("ls-pane" in c.split() for _t, _i, c in up)
    in_rail = any(i == "lsRail" for _t, i, _c in up)
    assert in_pane or in_rail, (fragment, up)


# ── ids: every old one survives, none is used twice ──────────────────────────────────────────

#: The ids the stage-1 page held in its HEADER and its RAIL (the controls item 12 re-homes),
#: by session and page — MEASURED on 028a859c (this module's ``_old_ids`` run there).
OLD_IDS: dict[tuple[str, str], str] = {
    ("empty", "timeline"): (
        "lsDrop lsDropRestore lsDropRisks lsFile lsFileRestore lsFileRisks lsHand lsHandFinish "
        "lsHandKind lsHandMark lsHandName lsHandNewLane lsHandStart lsLayout lsLog lsManual "
        "lsMarking lsRail lsRedo lsUndo"
    ),
    ("empty", "compare"): (
        "lsDropHint lsDropRestore lsDropRisks lsFileCurrent lsFilePrior lsFileRestore lsFileRisks "
        "lsLayoutCurrent lsLayoutPrior lsLog lsMarking lsRail lsRedo lsSlotCurrent lsSlotPrior "
        "lsUndo"
    ),
    ("example", "timeline"): (
        "lsAddLink lsColour1 lsColour2 lsColour3 lsColours lsDrop lsDropRestore lsDropRisks "
        "lsFile lsFileRestore lsFileRisks lsFrom lsHand lsHandFinish lsHandKind lsHandLane "
        "lsHandMark lsHandName lsHandNewLane lsHandStart lsHintText lsKind lsKindName lsLayout "
        "lsLinkForm lsLinkHint lsLog lsManual lsMarking lsPdf lsPptx lsPrint lsRail lsRedo "
        "lsTitle lsTitleForm lsTo lsUndo lsWinFrom lsWinTo lsWindowForm lsXlsx"
    ),
    ("example", "compare"): (
        "lsAddLink lsColour1 lsColour2 lsColour3 lsColours lsDropHint lsDropRestore lsDropRisks "
        "lsFileCurrent lsFilePrior lsFileRestore lsFileRisks lsFrom lsHintText lsKind lsKindName "
        "lsLayoutCurrent lsLayoutPrior lsLinkForm lsLinkHint lsLog lsMarking lsPdf lsPptx lsPrint "
        "lsRail lsRedo lsSlotCurrent lsSlotPrior lsTitle lsTitleForm lsTo lsUndo lsWinFrom "
        "lsWinTo lsWindowForm lsXlsx"
    ),
    ("half", "timeline"): (
        "lsAddLink lsColour1 lsColours lsDrop lsDropRestore lsDropRisks lsFile lsFileRestore "
        "lsFileRisks lsFrom lsHand lsHandFinish lsHandKind lsHandLane lsHandMark lsHandName "
        "lsHandNewLane lsHandStart lsHintText lsKind lsKindName lsLayout lsLinkForm lsLinkHint "
        "lsLog lsManual lsMarking lsPdf lsPptx lsPrint lsRail lsRedo lsTitle lsTitleForm lsTo "
        "lsUndo lsWinFrom lsWinTo lsWindowForm lsXlsx"
    ),
    ("half", "compare"): (
        "lsDropHint lsDropRestore lsDropRisks lsFileCurrent lsFilePrior lsFileRestore lsFileRisks "
        "lsLayoutCurrent lsLayoutPrior lsLog lsMarking lsRail lsRedo lsSlotCurrent lsSlotPrior "
        "lsUndo"
    ),
    ("mapped", "timeline"): (
        "lsAdd lsAddForm lsAddGo lsAddLink lsApply lsColour1 lsColour2 lsColours lsDrop lsDropAdd "
        "lsDropRestore lsDropRisks lsFields lsFieldsForm lsFile lsFileAdd lsFileRestore "
        "lsFileRisks lsFrom lsHand lsHandFinish lsHandKind lsHandLane lsHandMark lsHandName "
        "lsHandNewLane lsHandStart lsHintText lsInclude lsKind lsKindName lsLane lsLayout "
        "lsLeftOut lsLinkForm lsLinkHint lsLog lsManual lsMarking lsPdf lsPptx lsPrint lsRail "
        "lsRedo lsTitle lsTitleForm lsTo lsUndo lsWinFrom lsWinTo lsWindowForm lsXlsx"
    ),
    ("mapped", "compare"): (
        "lsAddCurrent lsAddFormCurrent lsAddFormPrior lsAddGoCurrent lsAddGoPrior lsAddLink "
        "lsAddPrior lsApplyCurrent lsApplyPrior lsChangeForm lsChangeSwitch lsColour1 lsColour2 "
        "lsColours lsDropHint lsDropRestore lsDropRisks lsFieldsCurrent lsFieldsFormCurrent "
        "lsFieldsFormPrior lsFieldsPrior lsFileCurrent lsFilePrior lsFileRestore lsFileRisks "
        "lsFrom lsHintText lsIncludeCurrent lsIncludePrior lsKind lsKindName lsLaneCurrent "
        "lsLanePrior lsLayoutCurrent lsLayoutPrior lsLeftOutCurrent lsLeftOutPrior lsLinkForm "
        "lsLinkHint lsLog lsMarking lsPdf lsPptx lsPrint lsRail lsRedo lsShowForm lsShowSwitch "
        "lsSlack lsSlotCurrent lsSlotPrior lsTarget lsTargetClear lsTargetClearForm lsTargetForm "
        "lsTargetPick lsTargetPickForm lsTargetSet lsTargetUse lsTitle lsTitleForm lsTo lsUndo "
        "lsWinFrom lsWinTo lsWindowForm lsXlsx"
    ),
    ("rich", "timeline"): (
        "lsAddLink lsColour1 lsColour2 lsColour3 lsColour4 lsColour5 lsColours lsDrop "
        "lsDropRestore lsDropRisks lsFile lsFileRestore lsFileRisks lsFrom lsHand lsHandFinish "
        "lsHandKind lsHandLane lsHandMark lsHandName lsHandNewLane lsHandStart lsHintText lsKind "
        "lsKindName lsLayout lsLinkForm lsLinkHint lsLinks lsLinksMsg lsLog lsManual lsMarking "
        "lsPdf lsPptx lsPrint lsRail lsRedo lsTitle lsTitleForm lsTo lsUndo lsWinFrom lsWinTo "
        "lsWindowForm lsXlsx"
    ),
    ("rich", "compare"): (
        "lsAddLink lsColour1 lsColour2 lsColour3 lsColour4 lsColours lsDropHint lsDropRestore "
        "lsDropRisks lsFileCurrent lsFilePrior lsFileRestore lsFileRisks lsFrom lsHintText lsKind "
        "lsKindName lsLayoutCurrent lsLayoutPrior lsLinkForm lsLinkHint lsLinks lsLinksMsg lsLog "
        "lsMarking lsPdf lsPptx lsPrint lsRail lsRedo lsSlotCurrent lsSlotPrior lsTitle "
        "lsTitleForm lsTo lsUndo lsWinFrom lsWinTo lsWindowForm lsXlsx"
    ),
    ("waiting", "timeline"): (
        "lsAdd lsAddForm lsAddGo lsApply lsDrop lsDropRestore lsDropRisks lsFields lsFieldsForm "
        "lsFile lsFileRestore lsFileRisks lsHand lsHandFinish lsHandKind lsHandMark lsHandName "
        "lsHandNewLane lsHandStart lsInclude lsLane lsLayout lsLog lsManual lsMarking lsRail "
        "lsRedo lsUndo"
    ),
    ("waiting", "compare"): (
        "lsAddFormPrior lsAddGoPrior lsAddPrior lsApplyPrior lsDropHint lsDropRestore lsDropRisks "
        "lsFieldsFormPrior lsFieldsPrior lsFileCurrent lsFilePrior lsFileRestore lsFileRisks "
        "lsIncludePrior lsLanePrior lsLayoutCurrent lsLayoutPrior lsLog lsMarking lsRail lsRedo "
        "lsSlack lsSlotCurrent lsSlotPrior lsUndo"
    ),
}


def _old_ids(text: str) -> list[str]:
    """The ids of the header and the rail — on the stage-1 page, where the controls were."""
    header = re.search(r"<header.*?</header>", text, re.S)
    assert header is not None
    rail = _block(text, "lsRail", "aside")
    return sorted(set(_Tree(header.group(0) + rail).ids))


@pytest.mark.parametrize("state", sorted(STATES))
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_every_id_of_the_old_header_and_rail_survives_once(state: str, page: str) -> None:
    text = served(session(state), page)
    tree = _Tree(text)
    twice = sorted({i for i in tree.ids if tree.ids.count(i) > 1})
    assert twice == [], twice
    old = OLD_IDS[(state, page)].split()
    assert [i for i in old if i not in tree.ids] == []


# ── 4. the side panel: required fields only ──────────────────────────────────────────────────

#: What the side panel holds, by session and page: the ids of its forms (typed). ``[]`` = it is
#: EMPTY, and so hidden; the slide takes the width.
RAIL_FORMS: dict[tuple[str, str], list[str]] = {
    ("empty", "timeline"): ["lsDrop"],
    ("empty", "compare"): ["lsSlotPrior", "lsSlotCurrent"],
    ("example", "timeline"): [],
    ("example", "compare"): [],
    ("rich", "timeline"): [],
    ("rich", "compare"): [],
    # the waiting schedule's card WHOLE (``#lsFields*``, as the brief names it): its swimlane and
    # flag form, and its own "Add an Excel column" form (the card is one element; not split)
    ("waiting", "timeline"): ["lsFieldsForm", "lsAddForm"],
    ("waiting", "compare"): ["lsSlotPrior", "lsFieldsFormPrior", "lsAddFormPrior", "lsSlotCurrent"],
    ("mapped", "timeline"): [],
    ("mapped", "compare"): [],
    ("half", "timeline"): [],
    ("half", "compare"): ["lsSlotPrior", "lsSlotCurrent"],
}


@pytest.mark.parametrize("state,page", sorted(RAIL_FORMS))
def test_the_side_panel_holds_only_required_fields(state: str, page: str) -> None:
    text = served(session(state), page)
    rail = _inner(text, "lsRail", "aside")
    forms = re.findall(r"<form\b[^>]*\bid=\"?([\w-]+)", rail)
    want = RAIL_FORMS[(state, page)]
    assert [f for f in forms if not f.startswith("lsForm")] == want or forms == want, forms
    if not want:
        assert rail == "", rail[:200]
    if state == "empty":  # the example is the other way in
        assert "data-ls-example" in rail


def test_an_empty_side_panel_is_hidden_and_the_bar_is_not_printed() -> None:
    sheet = (STATIC / "lodestar_studio.css").read_text(encoding="utf-8")
    assert ".ls-rail:empty{display:none}" in sheet
    assert ".ls-pane{display:none" in sheet.replace("\n", "")
    for rule in (".ls-pane:target", ".ls-pane:has(:target)", ".ls-pane.is-open"):
        assert rule in sheet, rule
    prints = re.findall(r"@media print\{(.*?)\n\}", sheet, re.S)
    assert any(".ls-bar{display:none" in p.replace("!important", "") for p in prints)


# ── LAW 1, nesting, the palette ───────────────────────────────────────────────────────────────


@pytest.mark.parametrize("state", ["empty", "rich", "mapped"])
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_marking_switch_stays_in_the_header_out_of_every_menu(state: str, page: str) -> None:
    tree = _Tree(served(session(state), page))
    up = tree.ancestors("lsMarking")
    assert [t for t, _i, _c in up].count("header") == 1, up
    assert not any(t == "details" or i == "lsBar" for t, i, _c in up), up
    assert tree.nested == [], tree.nested
    # STRENGTHENED (builder B2: the brief's mutant "the marking switch moved into a menu", made
    # as a header form left in place but ``hidden`` plus a /marking form in the File menu,
    # SURVIVED the three lines above): the page has ONE form that switches the marking — the
    # header's — and neither it nor its button, nor anything they are inside, is hidden
    switches = [
        (i, up, hid)
        for i, ((t, a, up), hid) in enumerate(zip(tree.els, tree.hidden, strict=True))
        if t == "form" and a.get("action") == "/marking"
    ]
    assert len(switches) == 1, [[x for x, _i, _c in up] for _n, up, _h in switches]
    _n, form_up, form_hidden = switches[0]
    assert [t for t, _i, _c in form_up].count("header") == 1, form_up
    assert not form_hidden, "the marking switch's form is hidden"
    button = [
        hid
        for (t, a, _u), hid in zip(tree.els, tree.hidden, strict=True)
        if a.get("id") == "lsMarking"
    ]
    assert button == [False], button


def test_the_palette_offers_the_hand_items_and_the_colours() -> None:
    script = (STATIC / "lodestar_studio.js").read_text(encoding="utf-8")
    for label in (
        "Add a task or milestone by hand",
        "Remove the items added by hand",
        # MOVED BY NAME (R-A192-14): WERE "Swimlane colours", "Default swimlane colours"
        "Swimlane background colour…",
        "Default background colours",
        "Bar and milestone colour…",
        "Default bar and milestone colours",
        # ADDED (LODESTAR 2.10)
        "Timescale…",
        "Back to the usual timeline",
    ):
        assert f'label: "{label}' in script or f"label: '{label}" in script, label
