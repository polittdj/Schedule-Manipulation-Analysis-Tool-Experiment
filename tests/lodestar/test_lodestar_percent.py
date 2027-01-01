"""LODESTAR 2.10: the switch of the % complete (lead A195's rulings R-A195-17, -19, -21 and -26),
as the session, the page and the record hold it. What a slide draws of the % complete is
``test_lodestar_percent_exports.py``'s and ``..._percent_browser.py``'s.

* **One switch per slide, on until it is hidden.** Undone and redone; Clear and Swap keep it.
* **Off takes away** the number after a name, the finished part with its end mark, the shaded
  pieces of a split bar and their two legend entries, on the page and in both exports; and the
  notices that only explain a missing shading. It KEEPS the check, the dotted line over a stop and
  the notice of work records that could not be read.
* **The Format menu** offers it where the bars drawn have a percent, and nowhere else.
* **The record.** Shown is no choice: 2.9.0's record, byte for byte. Hidden is a format 9, which
  2.9.0 refuses by name. In Excel every format 9 carries five lines, and one deleted is refused.

THE ORACLES are typed here. What 2.9.0 says of a hidden slide's exports was MEASURED on the released
archive (``git show bee6f306:lodestar/LODESTAR.pyz``, sha256 ecfeb12dce8cb0ae…, run with ``python
-I`` on 2026-12-24): :data:`REFUSED_BY_2_9_0`, 56 of 56 files (:data:`TRIPS` on every carrier,
with rows of their own and without); it opens all 28 of the same sessions while it is shown.
"""

from __future__ import annotations

import dataclasses
import io
import json
import re
import zipfile
from typing import Any

import percent_kit as pk
import pytest
import test_lodestar_hand_items as hand
import test_lodestar_record_pieces as rp
import test_lodestar_timescale as ts
from lodestar_probe import form, request
from schedule_page import NoScriptReader, PageView, Server, text_of
from test_lodestar_lane_colours import _restore
from test_lodestar_lane_grounds import _title, carried
from test_lodestar_no_stop import EVM1, MAP, TP1

from reports import percent_oracle as po
from reports import split_paint
from schedule_forensics.lodestar import server as server_mod
from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.tableset import TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import lodestar_actions as la
from schedule_forensics.web import lodestar_desk as desk_mod
from schedule_forensics.web import lodestar_studio
from schedule_forensics.web import onepager_actions as oa
from schedule_forensics.web.lodestar_history import capture
from schedule_forensics.web.onepager import onepager_deck, onepager_layout
from schedule_forensics.web.onepager_compare import onepager_compare_deck, onepager_compare_layout

PAGES = ("timeline", "compare")
KINDS = ("pptx", "pdf", "xlsx", "stripped")
ATTR = {"timeline": "onepager_percent", "compare": "onepager_compare_percent"}
TODAY = ts.TODAY
act = hand.act


def _schedules() -> LodestarState:
    """The operator's 18 tasks on the Timeline, his pair on Compare."""
    st = pk.DECKS["his 18 tasks"].make()
    pair = pk.DECKS["his pair"].make()
    st.onepager_prior, st.onepager_current = pair.onepager_prior, pair.onepager_current
    return st


def _hide(st: LodestarState, page: str) -> LodestarState:
    got = act(st, "percent", page, percent="off")
    assert got.label == "% complete hidden", got.toast
    return st


def _shows(st: Any) -> tuple[bool, bool]:
    return st.onepager_percent, st.onepager_compare_percent


def _view(st: LodestarState, page: str) -> PageView:
    text = lodestar_studio.studio_page(st, st.history, page, TODAY, TODAY)
    reader = NoScriptReader()
    reader.feed(text)
    reader.close()
    return PageView(text, reader)


# ── the switch ────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("page", PAGES)
def test_each_slide_has_its_own_switch_and_each_press_is_one_step(page: str) -> None:
    st, mine = _schedules(), PAGES.index(page)
    assert _shows(st) == (True, True)
    slide = page.capitalize()
    got = act(st, "percent", page, percent="off")
    assert (got.label, got.toast) == (
        "% complete hidden",
        # lead note: R-A195-35 (LAW 1): the message said only what the slide shows by itself (no
        # number, no shading, the check stays); a person may hide the numbers because of who will
        # read the file, and must know that it still holds them
        f"The % complete is off the {slide} slide. An exported file still holds the numbers, so "
        "that Marco can show them again.",
    )
    assert _shows(st) == (mine != 0, mine != 1)
    assert act(st, "percent", page, percent="off").label is None  # a no-op is no step
    got = act(st, "percent", page, percent="on")
    assert (got.label, got.toast) == (
        "% complete shown",
        f"The {slide} slide shows the % complete: the number after a bar's name, and the shading.",
    )
    assert _shows(st) == (True, True)
    st.history.undo(st)
    assert _shows(st) == (mine != 0, mine != 1)
    st.history.undo(st)
    st.history.redo(st)
    assert _shows(st) == (mine != 0, mine != 1)


@pytest.mark.parametrize("params", [{}, {"percent": ""}, {"percent": "yes"}, {"action": "off"}])
def test_a_word_that_is_neither_changes_nothing(params: dict[str, str]) -> None:
    st = _schedules()
    before = capture(st)
    got = act(st, "percent", **params)
    assert (got.label, got.toast, got.status) == (
        None, "Say whether to show the % complete: on or off. Nothing changed.", "warn",
    )  # fmt: skip
    assert capture(st) == before


def test_clear_swap_and_a_new_list_keep_it() -> None:
    st = _hide(_hide(_schedules(), "timeline"), "compare")
    for verb, page in (("swap", "compare"), ("clear", "compare"), ("clear", "timeline")):
        act(st, verb, page)
        assert _shows(st) == (False, False), (verb, page)
    act(st, "example")
    assert _shows(st) == (False, False)


@pytest.mark.parametrize("page", PAGES)
def test_each_cached_layout_is_laid_out_again_for_the_switch(page: str) -> None:
    """The four layouts a slide is served from, each by its own cache key."""
    readers: tuple[Any, ...] = (
        (onepager_layout, onepager_deck)
        if page == "timeline"
        else (onepager_compare_layout, onepager_compare_deck)
    )
    st = _schedules()

    def numbers(read: Any) -> int:
        got = read(st, TODAY)
        return sum(bool(i.percent_label) for i in getattr(got, "pages", (got,))[0].items)

    assert [numbers(r) for r in readers] == [9, 9]
    _hide(st, PAGES[page == "timeline"])
    assert [numbers(r) for r in readers] == [9, 9], "the other slide's switch is not this slide's"
    _hide(st, page)
    assert [numbers(r) for r in readers] == [0, 0]
    act(st, "percent", page, percent="on")
    assert [numbers(r) for r in readers] == [9, 9]


# ── the doors ─────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("page", PAGES)
def test_the_form_door_and_the_studio_door_are_one_action(page: str) -> None:
    route = "/onepager" if page == "timeline" else "/onepager-compare"
    s = Server.start()
    try:
        assert desk_mod._FORM_ROUTES[f"{route}/percent"] == ("percent", page)
        got = form(s.port, f"{route}/percent", {"percent": "off"})
        assert (got.status, got.headers.get("location")) == (303, route)
        assert getattr(s.state, ATTR[page]) is False and sum(_shows(s.state)) == 1
        body = json.dumps({"page": page, "percent": "on"}).encode()
        kind = [("Content-Type", "application/json")]
        answer = request(s.port, "POST", "/api/percent", body=body, headers=kind)
        assert answer.status == 200 and json.loads(answer.text)["label"] == "% complete shown"
        assert _shows(s.state) == (True, True)
    finally:
        s.close()
    script = server_mod.load_assets()["lodestar_studio.js"][0].decode("utf-8")
    assert "percent: 1 };" in script  # the live verb


@pytest.mark.parametrize("page", PAGES)
def test_with_scripting_off_the_page_says_that_a_file_still_holds_the_numbers(page: str) -> None:
    """R-A195-35 (LAW 1) said it in a message that only the script can show. Without scripting it is
    the page's banner, once, on the slide it is about."""
    s = Server.start()
    try:
        s.server.state = _schedules()
        route = "/onepager" if page == "timeline" else "/onepager-compare"
        said = (
            f"The % complete is off the {page.capitalize()} slide. An exported file still holds "
            "the numbers, so that Marco can show them again."
        )

        def told(which: str) -> str:
            got = s.page(which)
            return got.banner() if "id=lsBanner" in got.text else ""

        for one in PAGES:  # what the making of the session left to be said
            told(one)
        s.press(f"{route}/percent", {"percent": "off"})
        assert told(PAGES[page == "timeline"]) == ""
        assert told(page) == said
        assert told(page) == ""
        s.press(f"{route}/percent", {"percent": "off"})  # hidden already: nothing happened
        assert told(page) == ""
        s.press(f"{route}/percent", {"percent": "on"})
        assert told(page) == ""
    finally:
        s.close()


def _entry(st: LodestarState, page: str) -> list[tuple[str, str]]:
    """``(what the Format menu's entry says, what it posts)``."""
    route = "/onepager" if page == "timeline" else "/onepager-compare"
    return [
        (f.buttons[0].label, dict(f.body(f.buttons[0]))["percent"])  # type: ignore[arg-type]
        for f in _view(st, page).forms
        if f.action == f"{route}/percent"
    ]


@pytest.mark.parametrize("page", PAGES)
def test_the_format_menu_says_what_the_press_will_do(page: str) -> None:
    st = _schedules()
    assert _entry(st, page) == [("Hide % complete", "off")]
    _hide(st, page)
    assert _entry(st, page) == [("Show % complete", "on")]
    assert _entry(st, PAGES[page == "timeline"]) == [("Hide % complete", "off")]
    menu = _view(st, page).block("lsMenuFormat", "details")
    said = [text_of(x) for x in re.findall(r"<(?:a|button)\b[^>]*>.*?</(?:a|button)>", menu)]
    assert said.index("Show % complete") == said.index("Timescale…") + 1


def test_there_is_no_entry_where_no_bar_has_a_percent() -> None:
    """Excel lists; nothing loaded; a window that holds nothing; Compare of a PRIOR schedule and a
    CURRENT list, whose current bars have none. The other way round it is there."""
    lists = ts.both()
    empty = _schedules()
    act(empty, "window", start="2001-01-01", end="2001-02-01")
    mixed = _schedules()
    mixed.onepager_current = lists.onepager_current
    for st, page in (
        (lists, "timeline"),
        (lists, "compare"),
        (LodestarState(), "timeline"),
        (LodestarState(), "compare"),
        (empty, "timeline"),
        (mixed, "compare"),
    ):
        assert _entry(st, page) == [], page
        assert "% complete</button>" not in _view(st, page).text
    act(mixed, "swap", "compare")
    assert _entry(mixed, "compare") == [("Hide % complete", "off")]


# ── what is drawn with it off ─────────────────────────────────────────────────────────────────


def _files(st: LodestarState, page: str) -> dict[str, bytes]:
    return ts.exports(st, page)


def _slides(data: bytes, kind: str) -> tuple[list[po.Slide], list[str]]:
    """The slides' labels and legends, and the name of every shape."""
    if kind == "pptx":
        found = split_paint.slides(data)
        names = [e.get("name", "") for s in found for e in s.iter(f"{split_paint.P}cNvPr")]
        return [po.from_pptx(s) for s in found], names
    pages = split_paint.pages(data)
    return [po.from_pdf(p) for p in pages], [name for page in pages for name, _ops in page]


SHADED = op.PROGRESS_LEGEND


@pytest.mark.parametrize("kind", ["pptx", "pdf"])
@pytest.mark.parametrize("name", list(pk.DECKS))
def test_off_takes_the_number_and_the_shading_and_nothing_else(name: str, kind: str) -> None:
    deck = pk.DECKS[name]
    on, off = deck.make(), _hide(deck.make(), deck.page)
    (shown, names), (bare, left) = (_slides(_files(st, deck.page)[kind], kind) for st in (on, off))
    assert pk.problems(name, shown) == [] and pk.problems(name, bare, numbers=False) == []
    parts = ("Done part: ", "Done mark: ")
    assert any(n.startswith(parts) for n in names) and not any(n.startswith(parts) for n in left)
    for slide in bare:
        assert not {SHADED, po.LEGEND} & set(slide.legend)
    assert any(SHADED in slide.legend for slide in shown)
    # kept: every bar, outline and check, and every dotted line over a stop
    for kept in ("Activity: ", "Milestone: ", "Prior activity: ", "Done: ", "Work stopped: "):
        assert sorted(n for n in names if n.startswith(kept)) == sorted(
            n for n in left if n.startswith(kept)
        )
    for entry in ("Complete", "Dotted: work stopped"):
        assert any(entry in s.legend for s in shown) == any(entry in s.legend for s in bare)


@pytest.mark.parametrize("page", PAGES)
def test_the_page_lays_out_what_the_exports_do(page: str) -> None:
    st = _hide(_schedules(), page)
    model = getattr(lodestar_studio, f"{page}_model")(st, TODAY, TODAY)
    items = [i for lay in model.deck.pages for i in lay.items]
    assert not [i for i in items if i.percent_label or i.shaded or i.mark]
    assert not [i for i in items if i.progress is not None or i.progress_x is not None]
    assert any(i.done for i in items)
    kinds = {e.kind for lay in model.deck.pages for e in lay.legend}
    assert "done" in kinds and not {"progress", "percent"} & kinds


def test_each_pages_legend_speaks_of_that_pages_bars() -> None:
    """The first update of the Hard File: its first page has the numbers, its second and third have
    none, and no key for one."""
    st = LodestarState()
    rp.drop(st, "hard1")
    act(st, "mapping", lane="std:Critical", include="std:Active")
    deck = onepager_deck(st, TODAY)
    assert deck is not None
    numbers = [any(i.percent_label for i in p.items) for p in deck.pages]
    assert numbers == [True, False, False]
    assert ["percent" in [e.kind for e in p.legend] for p in deck.pages] == numbers


# ── the notices ───────────────────────────────────────────────────────────────────────────────


def _one(data: bytes, name: str, **fields: str) -> LodestarState:
    s = Server.start()
    try:
        s.drop(name, data)
        s.press("/onepager/mapping", {"slot": "list", **fields})
        return s.state
    finally:
        s.close()


def _notices(st: LodestarState) -> dict[str, str]:
    model = lodestar_studio.page_model(st, "timeline", TODAY, TODAY)
    return {n.key: n.text for n in model.notices if n.key in ("unshaded", "stops-unread")}


def test_hidden_the_page_no_longer_explains_a_shading_that_is_not_there() -> None:
    fields = {"lane": MAP.lane, "include": MAP.include}
    for path in (TP1, EVM1):
        st = _one(path.read_bytes(), "a.xml", **fields)
        assert list(_notices(st)) == ["unshaded"]
        _hide(st, "timeline")
        assert _notices(st) == {}


def test_compares_notice_asks_compares_own_switch() -> None:
    """ "The number after its name is the file's own % complete": not while Compare hides it, and
    still while only the Timeline does."""
    st = _schedules()
    fields = {"lane": MAP.lane, "include": MAP.include}
    st.onepager_current = _one(EVM1.read_bytes(), "a.xml", **fields).onepager

    def told() -> list[str]:
        model = lodestar_studio.page_model(st, "compare", TODAY, TODAY)
        return [n.text for n in model.notices if n.key == "unshaded"]

    (shown,) = told()
    assert "drawn without shading" in shown and "The number after its name is" in shown
    _hide(st, "timeline")
    assert told() == [shown]
    act(st, "percent", "timeline", percent="on")
    _hide(st, "compare")
    assert told() == []


def test_hidden_the_page_still_names_a_bar_whose_work_could_not_be_read() -> None:
    """...in the words of a bar not begun, which say nothing of shading. The Hard File's second
    update holds one, complete: Unique ID 210."""
    st = rp.hard()
    (said,) = _notices(st).values()
    assert "drawn without shading" in said
    _hide(st, "timeline")
    assert _notices(st) == {"stops-unread": "Marco could not read where work stops on this bar."}
    model = lodestar_studio.page_model(st, "timeline", TODAY, TODAY)
    (notice,) = [n for n in model.notices if n.key == "stops-unread"]
    assert [line.split(" — ")[0] for line in notice.items] == ["Unique ID 210"]


# ── the record ────────────────────────────────────────────────────────────────────────────────

record = ts.record


@pytest.mark.parametrize("name", list(ts.RECORDS_OF_2_9_0))
def test_shown_is_2_9_0s_record_and_hidden_is_a_9_where_there_is_a_percent(name: str) -> None:
    """Hidden on THE OTHER slide, or on a page of Excel lists, it is no key and no 9."""
    st, page = ts._session(name)
    was = record(st, page, "LODESTAR 2.9.0")
    _hide(st, PAGES[page == "timeline"])
    assert record(st, page, "LODESTAR 2.9.0") == was
    _hide(st, page)
    now = record(st, page, "LODESTAR 2.9.0")
    if was.get("base", was["format"]) not in sp.SCHEDULE_FORMATS:
        assert now == was
        return
    assert (now["format"], now["base"], now["percent"]) == (
        9, was.get("base", was["format"]), False,
    )  # fmt: skip
    skip = ("format", "base", "percent")
    assert {k: v for k, v in now.items() if k not in skip} == {
        k: v for k, v in was.items() if k not in skip
    }


#: Sessions with the % complete hidden, each through every carrier: one schedule, a dressed one,
#: several on one Timeline, split tasks on both sides of Compare; the last with rows of its own too.
TRIPS = ("4 plain", "4 ground", "5 plain", "timeline", "several", "compare", "dressed-pair")


def _hidden(name: str, *, rows: bool = False) -> tuple[LodestarState, str]:
    st, page = ts._session(name)
    _hide(st, page)
    if rows:
        assert act(st, "timescale", page, **ts.FYQM_FORM).label
    return st, page


SAID = " The {} slide hides the % complete, as in the file."


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("name", TRIPS)
def test_hidden_comes_back_through_every_door(name: str, kind: str) -> None:
    for rows in (False, True):
        st, page = _hidden(name, rows=rows)
        data, ctype = carried(_files(st, page), kind)
        back, got = _restore(data, ctype)
        assert got.label == f"Restored from export.{ctype}", got.toast
        assert getattr(back, ATTR[page]) is False and sum(_shows(back)) == 1
        assert got.toast.count(SAID.format(page.capitalize())) == 1
        assert ts.held(back, page) == (ts.FYQM if rows else None)
        if kind == "stripped":
            assert got.toast.count(rp.LOST) == (name in rp.SESSIONS)
        else:
            assert record(back, page) == record(st, page)


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("schedule", ["current", "prior"])
def test_a_pair_of_one_list_and_one_schedule_keeps_it_hidden(schedule: str, kind: str) -> None:
    """One side with a % complete is enough: PRIOR an Excel list and CURRENT a schedule, whose
    numbers are on the slide; and the other way round, whose are not, until they are swapped."""
    st, lists = _schedules(), ts.both()
    other = "prior" if schedule == "current" else "current"
    setattr(st, f"onepager_{other}", getattr(lists, f"onepager_{other}"))

    def numbers(held: LodestarState) -> int:
        deck = onepager_compare_deck(held, TODAY)
        assert deck is not None
        return sum(bool(i.percent_label) for p in deck.pages for i in p.items)

    assert (numbers(st) > 0) == (schedule == "current")
    _hide(st, "compare")
    rec = record(st, "compare")
    assert (rec["format"], rec["percent"]) == (9, False)
    back, got = _restore(*carried(_files(st, "compare"), kind))
    assert got.label and _shows(back) == (True, False), got.toast
    assert numbers(back) == 0


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("page", PAGES)
def test_a_file_exported_while_it_is_hidden_still_holds_every_number(page: str, kind: str) -> None:
    """LAW 1: what the README and the USER-GUIDE tell the person who hides it. Show after a restore
    gives every number back, from each file; in the PowerPoint each bar's alt text says it too."""

    def numbers(st: LodestarState) -> list[str]:
        read = onepager_deck if page == "timeline" else onepager_compare_deck
        deck = read(st, TODAY)
        assert deck is not None
        return sorted(i.percent_label for p in deck.pages for i in p.items if i.percent_label)

    st = _schedules()
    want = numbers(st)
    assert len(want) == 9 and not numbers(_hide(st, page))
    files = _files(st, page)
    back, _got = _restore(*carried(files, kind))
    assert not numbers(back)
    act(back, "percent", page, percent="on")
    # a stripped PowerPoint keeps what its alt texts say; the others their hidden record's
    assert numbers(back) == want
    if kind == "pptx":
        with zipfile.ZipFile(io.BytesIO(files["pptx"])) as z:
            slide = z.read("ppt/slides/slide1.xml").decode("utf-8")
        bars = re.findall(r'<p:cNvPr id="\d+" name="(?!LODESTAR)[^"]*" descr="([^"]*)"', slide)
        held = [m for d in bars for m in re.findall(r"&quot;percent&quot;: &quot;(\d+)", d)]
        for number in want:
            assert number.rstrip("%") in held
        assert not re.findall(r"<a:t>[^<]*\d %?%</a:t>", slide)


@pytest.mark.parametrize("sides", [("schedule", "schedule"), ("", "schedule")], ids=["two", "one"])
def test_the_explanation_on_compare_names_the_number_only_while_it_is_shown(
    sides: tuple[str, str],
) -> None:
    """Verifier 3: with the numbers hidden it still said "a number after a name is...". Nothing
    else of it changes."""
    st = _schedules()
    if not sides[0]:
        act(st, "example", "compare")
        st.onepager_current = pk.DECKS["his pair"].make().onepager_current
    clause = {
        True: "a number after a name is the CURRENT schedule's own % complete; ",
        False: "a number after a name is the % complete of a CURRENT schedule; ",
    }[bool(sides[0])]

    def told() -> str:
        text = text_of(_view(st, "compare").text)
        got = re.search(r"How to read it\. (.*?)Why it matters\.", text)
        assert got is not None
        return got.group(1)

    shown = told()
    assert shown.count(clause) == 1
    _hide(st, "timeline")  # the other slide's switch
    assert told() == shown
    _hide(st, "compare")
    assert told() == shown.replace(clause, "") and "number after" not in told()


def test_a_restore_touches_its_own_slide_and_says_what_it_did() -> None:
    for page in PAGES:
        other = PAGES[page == "timeline"]
        plain = _files(_schedules(), page)["pdf"]
        into = _hide(_hide(_schedules(), "timeline"), "compare")
        back, got = _restore(plain, "pdf", into)
        assert getattr(back, ATTR[page]) is True and getattr(back, ATTR[other]) is False
        assert got.toast.endswith(
            f" The {page.capitalize()} slide shows the % complete again: the file does not hide it."
        )
        back.history.undo(back)
        assert _shows(back) == (False, False)
        _back, quiet = _restore(plain, "pdf", _schedules())
        assert "% complete" not in quiet.toast


# ── refused ───────────────────────────────────────────────────────────────────────────────────

NOT_ONE = "the record's switch of the % complete is not one an export writes"
NOT_SAID = "the record does not say whether the % complete is shown"
EMPTY = "the record is format 9 but carries nothing only format 9 carries"
#: ``id -> (change to a good record that hides it, keys dropped, the refusal's words)``.
BENT: dict[str, tuple[dict[str, Any], tuple[str, ...], str]] = {
    "on, said": ({"percent": True}, (), NOT_ONE),
    "nought": ({"percent": 0}, (), NOT_ONE),
    "a word": ({"percent": "off"}, (), NOT_ONE),
    "null": ({"percent": None}, (), NOT_SAID),
    "an empty 9": ({}, ("percent",), EMPTY),
    "under 8": (
        {"format": 8},
        (),
        "the record is format 8 but carries the switch of the % complete, which only format 9 "
        "carries",
    ),
    "under 4": (
        {"format": 4},
        ("base",),
        "the record is format 4 but carries the switch of the % complete, which only format 9 "
        "carries",
    ),
}


@pytest.mark.parametrize("bent", list(BENT))
def test_a_record_no_export_writes_is_refused_by_name(bent: str) -> None:
    change, drop, said = BENT[bent]
    good = record(*_hidden("4 plain"))
    assert sp.parse_payload(sp.payload_bytes({"lodestar": good}))["lodestar"] == good
    raw = sp.payload_bytes(
        {"lodestar": {k: v for k, v in {**good, **change}.items() if k not in drop}}
    )
    with pytest.raises(sp.PayloadError) as err:
        sp.parse_payload(raw)
    assert str(err.value).startswith(said), str(err.value)
    into = _schedules()
    before = capture(into)
    back, got = _restore(rp._deck_with(raw), "pptx", into)
    assert got.label is None and got.toast.startswith(f"Nothing restored from export.pptx: {said}")
    assert capture(back) == before


FIVE = {
    "timescale row 1": "not shown",
    "timescale row 2": "not shown",
    "timescale row 3": "not shown",
    "timescale years": "calendar",
    "% complete": "hidden",
}
MISSING = "row 1 of the record's timescale is missing"
#: ``id -> ({settings line: its new text, None for a line deleted}, the refusal's words)``.
BENT_LINES: dict[str, tuple[dict[str, str | None], str]] = {
    **{
        f"row {n} deleted": (
            {f"timescale row {n}": None},
            f"row {n} of the record's timescale is missing",
        )
        for n in (1, 2, 3)
    },
    "years deleted": ({"timescale years": None}, ts.NO_YEARS),
    "% complete deleted": ({"% complete": None}, NOT_SAID),
    "all five deleted": (dict.fromkeys(FIVE), MISSING),
    "the four deleted": ({k: None for k in FIVE if k != "% complete"}, MISSING),
    "shown": ({"% complete": "shown"}, EMPTY),
    "another word": ({"% complete": "off"}, NOT_ONE),
    "blank": ({"% complete": ""}, NOT_ONE),
    "fiscal, and no row": ({"timescale years": "fiscal"}, "the record's timescale has no row"),
    "a smaller format": (
        {"format": "8"},
        "the record is format 8 but carries the switch of the % complete, which only format 9 "
        "carries",
    ),
}


def _workbook(rec: dict[str, Any], change: dict[str, str | None]) -> bytes:
    tables = sp.payload_tables({"lodestar": rec})
    assert set(change) <= {row[0] for row in tables[0].rows}, "a line the sheet has"
    lines = tuple((k, change.get(str(k), v)) for k, v in tables[0].rows)
    kept = tuple(line for line in lines if line[1] is not None)
    return render_xlsx(TableSet("x", (dataclasses.replace(tables[0], rows=kept), *tables[1:])))


def test_every_9_holds_five_lines_and_no_other_record_any() -> None:
    """R-A195-17, whichever key made it a 9."""

    def lines(st: LodestarState, page: str) -> dict[Any, Any]:
        rows = dict(sp.payload_tables({"lodestar": record(st, page)})[0].rows)
        return {k: v for k, v in rows.items() if k in FIVE}

    assert lines(*_hidden("4 plain")) == FIVE
    scale = {
        "timescale row 1": "years:long",
        "timescale row 2": "quarters:long",
        "timescale row 3": "months:short",
        "timescale years": "fiscal",
    }
    assert lines(*_hidden("4 plain", rows=True)) == {**scale, "% complete": "hidden"}
    assert lines(*ts._chosen("4 both")) == {**scale, "% complete": "shown"}
    for name in ("1 ground", "4 plain", "timeline"):
        assert lines(*ts._session(name)) == {}


@pytest.mark.parametrize("bent", list(BENT_LINES))
def test_a_workbook_whose_lines_were_edited_is_refused_by_name(bent: str) -> None:
    change, said = BENT_LINES[bent]
    rec = record(*_hidden("4 plain"))
    into = _schedules()
    before = capture(into)
    back, got = _restore(_workbook(rec, change), "xlsx", into)
    assert got.label is None and got.toast.startswith(f"Nothing restored from export.xlsx: {said}")
    assert capture(back) == before
    whole, fine = _restore(_workbook(rec, {}), "xlsx")  # the control
    assert fine.label and _shows(whole) == (False, True)


def test_a_deck_without_its_record_is_held_to_the_same_rules() -> None:
    st, page = _hidden("4 plain")
    deck = _files(st, page)["pptx"]
    title = oa._record(st, "onepager", ts.GEN)
    assert not isinstance(title, str)
    assert (title[1]["format"], title[1]["percent"]) == (9, False)
    for change, drop, said in (
        ({"percent": True}, (), NOT_ONE),
        ({"format": 8}, (), ts.UNFIT),
        ({}, ("percent",), ts.UNFIT),
    ):
        back, got = _restore(_title(deck, change, drop), "pptx")
        assert got.label is None and said in got.toast and back.onepager is None
    whole, fine = _restore(_title(deck, {}), "pptx")
    assert fine.label and _shows(whole) == (False, True)


# ── what the released 2.9.0 does with it ──────────────────────────────────────────────────────

REFUSED_BY_2_9_0 = (
    "Nothing restored from export.{}: the record is format 9; this program reads formats 1, 2, 4, "
    "5, 6, 7 and 8."
)


@pytest.mark.parametrize("kind", KINDS)
def test_2_9_0_refuses_a_slide_that_hides_it(kind: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """A SIMULATION of its reader, saying the sentence the released archive was measured to say."""
    st, page = _hidden("timeline")
    data, ctype = carried(_files(st, page), kind)
    monkeypatch.setattr(sp, "FORMATS", (1, 2, 4, 5, 6, 7, 8))
    back, got = _restore(data, ctype)
    assert got.label is None and back.onepager is None
    assert got.toast == REFUSED_BY_2_9_0.format(ctype)


def test_the_words_an_analyst_reads_are_plain_and_name_no_release() -> None:
    said = (la._PERCENT_WORD, *la._PERCENT_TOAST.values(), sp.PERCENT_HIDDEN, sp.PERCENT_SHOWN)
    for text in said:
        assert not re.search(r"\d\.\d|format|snapshot", text), text
