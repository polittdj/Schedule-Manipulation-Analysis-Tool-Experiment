"""The page's hygiene (LODESTAR 2.5, sub-stage P1; CONTRACT R-L1 (5), D5, DESIGN-SYSTEM §7).

What every page LODESTAR serves must hold, read as TEXT from a live in-process server — no
browser, so each claim here blocks a merge (CI's browser job is not among ``check``'s needs):

* **the browser is asked not to send the page anywhere** — ``translate="no"`` on ``<html>`` and
  ``<meta name="google" content="notranslate">`` in ``<head>``, on both studio pages, a refusal
  page, the launch page and the stopped page (R-L1 (5); attack SKC1-01). Whether Microsoft Edge
  honours either on a loopback page is UNVERIFIED here: no Edge;
* **every text box** of both studio pages turns off autocomplete, spell-check and writing
  suggestions, in each state a page can be in (nothing loaded, Excel lists, schedules);
* **with scripting off no control is dead** — the five controls only the studio's script can
  work are marked ``data-ls-jsonly``, and the stylesheet hides what is so marked, while the DATA
  drawer, which only the script can open, is SHOWN (attacks SKC3-06, SK8A-02);
* **the upload forms' layout picker** says it is Excel's: a schedule never reads it;
* **the studio's stylesheet holds no colour literal** but the three shadows named below.

Every id, attribute and sentence below is TYPED here, never read out of the modules under test.
The browser's half of the no-script claims is ``test_lodestar_page_hygiene_browser.py``.
"""

from __future__ import annotations

import re
import socketserver
import threading
from collections.abc import Iterator
from html.parser import HTMLParser
from pathlib import Path

import pytest
import test_lodestar_studio_schedule_controls as cc
from lodestar_probe import ROWS, raw_exchange, request, upload

from schedule_forensics.lodestar.server import LodestarServer, LodestarState

CSS = Path(cc.STATIC) / "lodestar_studio.css"

#: The text boxes of both pages, by state: what the census must see (so it cannot pass by
#: seeing none). The palette is on every page; the title box once a slide can be titled; the
#: driving-slack target on Compare once both slots hold a mapped schedule.
#: MOVED BY NAME (LODESTAR 2.8, build 3, item 8): every Timeline gained the two text boxes of the
#: "Added by hand" form — the item's name and a new swimlane's (``lsHandName``,
#: ``lsHandNewLane``), each opting out like every other box. Was: the Timeline's three sets without
#: them.
_HAND_BOXES = {"lsHandName", "lsHandNewLane"}
BOXES = {
    ("empty", "timeline"): {"lsPaletteQ", *_HAND_BOXES},
    ("empty", "compare"): {"lsPaletteQ"},
    ("excel", "timeline"): {"lsTitle", "lsPaletteQ", *_HAND_BOXES},
    ("excel", "compare"): {"lsTitle", "lsPaletteQ"},
    ("schedule", "timeline"): {"lsTitle", "lsPaletteQ", *_HAND_BOXES},
    ("schedule", "compare"): {"lsTarget", "lsTitle", "lsPaletteQ"},
}
#: What a text box must say, attribute by attribute.
OPT_OUTS = {"autocomplete": "off", "spellcheck": "false", "writingsuggestions": "false"}
#: The five visible controls no form owns — each works only by the studio's script.
SCRIPT_ONLY = {
    "Dismiss": ("button", "data-ls-dismiss"),
    "How to read this — run the demo": ("button", "data-ls-explain"),
    "Data grid": ("button", "data-ls-data"),
    "Full-screen slide": ("button", "data-ls-full"),
    "Print": ("button", "data-ls-print"),
}
#: The stylesheet's two no-script rules, as written.
HIDE_RULE = ".no-js .ls-js-only,.no-js [data-ls-jsonly]{display:none!important}"
SHOW_RULE = ".no-js #lsData[hidden]{display:block!important}"
#: The only colour literals the studio's stylesheet may hold: three shadows, by selector.
COLOUR_LITERALS = sorted(
    [
        (".ls-palette-box", "rgba(0,0,0,.5)"),
        (".ls-full-box", "rgba(0,0,0,.5)"),
        (".ls-tour-in", "rgba(0,0,0,.45)"),
    ]
)
LAYOUT_LABEL = "Excel layout"


# --- the page, as markup ----------------------------------------------------------------------


class _Tags(HTMLParser):
    """Every start tag of a page — ``(tag, attributes)`` — and the text of each ``<label for>``."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tags: list[tuple[str, dict[str, str]]] = []
        self.labels: dict[str, str] = {}
        self._label: tuple[str, list[str]] | None = None
        self.in_head = False
        self.head: list[tuple[str, dict[str, str]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: (v if v is not None else "") for k, v in attrs}
        self.tags.append((tag, a))
        if tag == "head":
            self.in_head = True
        elif self.in_head:
            self.head.append((tag, a))
        if tag == "label" and "for" in a:
            self._label = (a["for"], [])

    def handle_data(self, data: str) -> None:
        if self._label is not None:
            self._label[1].append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "head":
            self.in_head = False
        if tag == "label" and self._label is not None:
            self.labels[self._label[0]] = " ".join("".join(self._label[1]).split())
            self._label = None


def tags(page: str) -> _Tags:
    reader = _Tags()
    reader.feed(page)
    return reader


def text_boxes(page: str) -> dict[str, dict[str, str]]:
    """``id -> attributes`` of every text box: an ``input`` of type text, search or none, and
    every ``textarea``. A box with no id is a box all the same: it is listed under ``?n``."""
    found: dict[str, dict[str, str]] = {}
    for tag, a in tags(page).tags:
        if tag == "textarea" or (
            tag == "input" and a.get("type", "text").lower() in ("text", "search")
        ):
            found[a.get("id") or f"?{len(found)}"] = a
    return found


# --- the live server --------------------------------------------------------------------------


@pytest.fixture
def live() -> Iterator[cc.Live]:
    st = LodestarState(onepager_today=None)
    srv = LodestarServer(0, st, cc.TODAY)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield cc.Live(srv, st, thread)
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def load(live: cc.Live, state: str) -> None:
    """Put the session in ``state``: ``empty``; ``excel`` (a list on the Timeline, a pair on
    Compare); ``schedule`` (a mapped schedule on the Timeline, a mapped pair holding a target)."""
    if state == "excel":
        for path, name, slot in (
            ("/onepager/upload", "list.xlsx", ""),
            ("/onepager-compare/upload", "a.xlsx", "prior"),
            ("/onepager-compare/upload", "b.xlsx", "current"),
        ):
            got = upload(live.port, path, ROWS, name, **({"slot": slot} if slot else {}))
            assert got.status == 303, (name, got.status)
    elif state == "schedule":
        cc._drop(live, "March.xml", cc.PRIOR_XML)
        cc._choose(live, "list")
        cc._mapped_pair(live)
        assert (
            live.press("/onepager-compare/target", {"target": "4"}) == "/onepager-compare#lsSlack"
        )


def served(live: cc.Live, which: str) -> str:
    """The page ``which`` as the server writes it."""
    if which in ("timeline", "compare"):
        return live.page(which).text
    if which == "launch":
        got = request(live.port, "GET", "/launch")
        assert got.status == 200, got.status
        return got.text
    if which == "refusal":
        # a body declared over the risk register's cap, none of it sent: the frame's refusal page
        head = (
            f"POST /onepager/risks/upload HTTP/1.1\r\nHost: 127.0.0.1:{live.port}\r\n"
            "Content-Type: multipart/form-data; boundary=x\r\n"
            f"Content-Length: {30 * 1024 * 1024}\r\n\r\n"
        )
        got = raw_exchange(live.port, head.encode(), timeout=5)
        assert got is not None and got.startswith(b"HTTP/1.0 413"), (got or b"")[:60]
        page = got.decode("utf-8")
        return page[page.index("<!doctype") :]
    assert which == "stopped"
    got = request(
        live.port,
        "POST",
        "/quit",
        body=b"",
        headers=[("Content-Type", "application/x-www-form-urlencoded")],
    )
    assert got.status == 200 and "has stopped." in got.text, got.status
    return got.text


# --- the browser's own features ---------------------------------------------------------------


@pytest.mark.parametrize("which", ["timeline", "compare", "refusal", "launch", "stopped"])
def test_every_page_opts_out_of_the_browsers_translation(live: cc.Live, which: str) -> None:
    """R-L1 (5): a browser's translation sends what a page shows to a service of its own. Every
    page LODESTAR serves asks it not to — ``translate="no"`` on ``<html>`` (the web's standard
    opt-out) and Google's ``notranslate`` meta in ``<head>`` (Chrome's and Edge's own: the one
    Chromium 158 honours for its offer — ``translate="no"`` alone did NOT stop it, measured in a
    headed Chromium by lane P's attack, ATTACK-P P8). Seen red on the tree before P1: no page
    carried either."""
    page = served(live, which)
    read = tags(page)
    (root,) = [a for tag, a in read.tags if tag == "html"]
    assert root.get("translate") == "no", (which, root)
    assert ("meta", {"name": "google", "content": "notranslate"}) in read.head, which


@pytest.mark.parametrize("state", ["empty", "excel", "schedule"])
def test_every_text_box_of_both_pages_turns_off_autocomplete_spellcheck_and_writing_suggestions(
    live: cc.Live, state: str
) -> None:
    """R-L1 (5): what is typed into a page can leave by the browser's own helpers — its form
    history, its spell-checker, its writing assistant. Every text box of both pages says no to
    each, in every state: the census sees the boxes named in ``BOXES`` (and no other), so it
    cannot pass by seeing none. Seen red on the tree before P1: the title box and the palette's
    carried ``autocomplete=off`` alone."""
    load(live, state)
    for page in ("timeline", "compare"):
        boxes = text_boxes(live.page(page).text)
        assert set(boxes) == BOXES[state, page], (state, page, sorted(boxes))
        for ident, attrs in boxes.items():
            said = {k: attrs.get(k) for k in OPT_OUTS}
            assert said == OPT_OUTS, (state, page, ident, said)


# --- with scripting off -----------------------------------------------------------------------


def test_the_five_script_only_controls_are_marked_so(live: cc.Live) -> None:
    """Attack SKC3-06 / SK8A-02: with scripting off a button no form owns does nothing. Five
    such controls are visible — the notice's Dismiss, "How to read this", the data grid, the
    full-screen slide and Print — and each is marked ``data-ls-jsonly`` (the page's convention:
    the stylesheet hides it without scripting). The notice the Dismiss belongs to is NOT so
    marked: its sentence stays. Seen red on the tree before P1: none of the five was marked."""
    load(live, "excel")
    for page in ("timeline", "compare"):
        read = tags(live.page(page).text)
        for label, (tag, marker) in SCRIPT_ONLY.items():
            found = [a for t, a in read.tags if t == tag and marker in a]
            assert len(found) == 1, (page, label, len(found))
            assert "data-ls-jsonly" in found[0], (page, label, found[0])
            name = found[0].get("aria-label") or label
            assert name.startswith(label), (page, label, name)
        (toast,) = [a for t, a in read.tags if "aismat-toast" in a.get("class", "").split()]
        assert "data-ls-jsonly" not in toast and "ls-js-only" not in toast["class"], toast


def _rules(css: str) -> list[tuple[str, str]]:
    """``(selector list, declarations)`` of every innermost rule, comments taken out."""
    bare = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return [
        (m.group(1).strip(), m.group(2).strip()) for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", bare)
    ]


def test_the_stylesheet_hides_script_only_controls_and_shows_the_tables_without_scripting() -> None:
    """The two no-script rules, as written: what is script-only is hidden; the DATA drawer —
    whose button only the script can work — is SHOWN, so its tables (the driving-slack values
    among them) stand on the page. And no OTHER rule lifts the drawer's ``hidden``: with
    scripting on it stays closed until asked. Seen red on the tree before P1: no drawer rule."""
    css = CSS.read_text(encoding="utf-8")
    rules = [f"{sel}{{{body}}}" for sel, body in _rules(css)]
    assert HIDE_RULE in rules
    assert SHOW_RULE in rules
    lifts = [
        r
        for r in rules
        if ("lsData" in r or ".ls-data" in r) and "[hidden]" in r and "none" not in r
    ]
    assert lifts == [SHOW_RULE], lifts


def test_the_upload_forms_layout_picker_says_it_is_excels(live: cc.Live) -> None:
    """The layout select of every upload form (the Timeline's slot, PRIOR's, CURRENT's) is read
    for a WORKBOOK only — a schedule is laid out by its fields — so its label says so. Seen red
    on the tree before P1: it said "Layout"."""
    for page, ids in (
        ("timeline", ["lsLayout"]),
        ("compare", ["lsLayoutPrior", "lsLayoutCurrent"]),
    ):
        read = tags(live.page(page).text)
        pickers = [a["id"] for t, a in read.tags if t == "select" and a.get("name") == "layout"]
        assert pickers == ids, (page, pickers)
        assert {i: read.labels.get(i) for i in ids} == dict.fromkeys(ids, LAYOUT_LABEL), page


# --- colours only from tokens -------------------------------------------------------------------

_LITERAL = re.compile(
    r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\([^)]*\)"
    r"|(?<![-\w])(?:black|white|red|green|blue|yellow|orange|purple|gray|grey|silver|maroon|navy"
    r"|teal|olive|lime|aqua|fuchsia|pink|brown|gold)(?![-\w])"
)


def colour_literals(css: str) -> list[tuple[str, str]]:
    """``(selector list, literal)`` for every colour written as a literal in a declaration's
    VALUE — a hex, a colour function, a named colour; ``var(--…)`` is a token, not a literal."""
    found = []
    for selector, body in _rules(css):
        for declaration in body.split(";"):
            value = declaration.partition(":")[2]
            value = re.sub(r"var\([^)]*\)", "", value)
            found += [(selector, m.group(0)) for m in _LITERAL.finditer(value)]
    return sorted(found)


def test_the_studios_stylesheet_holds_no_colour_literal_but_the_three_named() -> None:
    """DESIGN-SYSTEM §7: colours come from the tokens. The studio's stylesheet holds three
    literal shadows (black at half or 45 % alpha, which reads the same on every view) and
    nothing else; a fourth literal is named by its selector — proved here on the file with one
    appended in memory."""
    css = CSS.read_text(encoding="utf-8")
    assert colour_literals(css) == COLOUR_LITERALS
    mutated = colour_literals(css + "\n.ls-new{color:#fff;border-color:red}\n")
    assert sorted(set(mutated) - set(COLOUR_LITERALS)) == [
        (".ls-new", "#fff"),
        (".ls-new", "red"),
    ]


def test_every_variable_the_studios_stylesheet_reads_is_defined_somewhere() -> None:
    """The lead's, group 5: a ``var(--name)`` that no stylesheet, script or page module defines
    makes its declaration say nothing (a colour silently inherits) — the design system's "tokens
    only" rule kept in name and broken in fact. Seen red on the tree: ``var(--text)`` read by
    three rules (two of stage C's core, one of group 5's line) while the token is
    ``--text-primary``."""
    static = Path(cc.STATIC)
    read = set(re.findall(r"var\((--[a-z0-9-]+)", CSS.read_text(encoding="utf-8")))
    defined: set[str] = set()
    for src in (*static.glob("*.css"), *static.glob("*.js"), *static.parent.glob("lodestar*.py")):
        text = src.read_text(encoding="utf-8")
        defined |= set(re.findall(r"(--[a-z0-9-]+)\s*:", text))
        defined |= set(re.findall(r"setProperty\(\s*[\"'](--[a-z0-9-]+)", text))
    assert len(read) > 50, "the stylesheet reads too few variables: the check proves nothing"
    assert "--text-primary" in defined and "--ls-no-such-token" not in defined
    assert sorted(read - defined) == []
