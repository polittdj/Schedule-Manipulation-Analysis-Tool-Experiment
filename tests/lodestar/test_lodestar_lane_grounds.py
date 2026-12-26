"""LODESTAR 2.8.1: a swimlane on a White or a Grey background, and record format 7.

The operator's request of 2026-12-21 (White and Grey BACKGROUNDS for a swimlane, never bar
colours), their choice of the light grey from the pictures (2026-12-22), and lead A192's rulings
R-A192-1 to -10 and -14:

* **One choice per swimlane**, White or Grey, or none: the tint of its own colour. ONE setting for
  both pages, keyed by the swimlane's NAME as its colour is, so it follows a merged, a continued, a
  risk-only and a hand-made swimlane. Chosen in a pane of its own, beside the pane of
  the bars' and milestones' colour (R-A192-14, after the operator's test 1); one change is one step.
* **The layout carries it** in ``Lane.ground``, written to the page's JSON only where one is chosen.
* **The record**: format 7 — a format-6 record that may also hold ``backgrounds`` and Compare's
  ``push`` switch — written ONLY when one of the two applies to the exported page. Otherwise it is
  what 2.8.0 wrote, byte for byte. The number is decided once, after every key is in, by one
  function the deck's Title shares, and every rule of an extended record holds for 6 and 7 alike.

The pinned digests and sentences of 2.8.0 are DERIVED from the released archive, never from this
tree (:data:`RECORDS_OF_2_8_0`, :data:`REFUSED_BY_2_8_0`).
"""

from __future__ import annotations

import datetime as dt
import hashlib
import html
import io
import json
import re
import zipfile
from dataclasses import asdict
from itertools import product
from pathlib import Path
from typing import Any

import pytest
import test_lodestar_hand_items as hand
import test_lodestar_pushed_by as pushed
from test_lodestar_deck_studio import dx
from test_lodestar_lane_colours import _exports, _restore, _without_record

from schedule_forensics.lodestar import server as server_mod
from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.onepager_compare import compare_layout_json
from schedule_forensics.reports.onepager_risks import OnePagerRisk
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import lodestar_actions as la
from schedule_forensics.web import lodestar_studio
from schedule_forensics.web import onepager_actions as oa
from schedule_forensics.web.lodestar_history import capture
from schedule_forensics.web.onepager import TEMPLATE_ROWS, onepager_deck, onepager_layout
from schedule_forensics.web.onepager_compare import onepager_compare_deck, onepager_compare_layout

TODAY = dt.date(2026, 12, 20)
GEN = "LODESTAR"
#: The generator string LODESTAR 2.8.0 wrote into its records.
GEN_2_8_0 = "LODESTAR 2.8.0"
KINDS = ("pptx", "pdf", "xlsx", "stripped")

act = hand.act
example = hand.example


def grounds(st: LodestarState, page: str = "timeline") -> dict[str, str]:
    """Every swimlane the page's deck draws, by name, with the background it is drawn on — read
    through the page's own seam, whose cache a change of choice must miss."""
    deck = (onepager_deck if page == "timeline" else onepager_compare_deck)(st, TODAY)
    assert deck is not None
    return {ln.name: ln.ground for p in deck.pages for ln in p.lanes}


def compare_exports(st: LodestarState) -> dict[str, bytes]:
    pptx = oa.compare_pptx(st, TODAY, "CUI", GEN, TODAY)
    pdf = oa.compare_pdf(st, TODAY, "CUI", GEN, TODAY)
    wb = oa.compare_workbook(st, TODAY, TODAY, GEN)
    assert not isinstance(pptx, str) and not isinstance(pdf, str) and not isinstance(wb, str)
    return {"pptx": pptx.content, "pdf": pdf.content, "xlsx": render_xlsx(wb)}


def carried(files: dict[str, bytes], kind: str) -> tuple[bytes, str]:
    """An export as it reaches the restore door, and its type — ``stripped``: the PowerPoint
    re-saved without its hidden record."""
    if kind == "stripped":
        return _without_record(files["pptx"]), "pptx"
    return files[kind], kind


def based_on(base: int) -> LodestarState:
    """A Timeline whose record is format ``base``: a list with no Unique ID (1), with them (2), one
    schedule (4), two schedules (5)."""
    if base in (4, 5):
        return hand.schedule_timeline(second=base == 5)
    st = example()
    if base == 1:
        rows = tuple((r[0], *r[2:]) for r in TEMPLATE_ROWS)
        head = ("Swimlane Name", "Task", "Start", "Finish", "Complete")
        book = render_xlsx(TableSet("x", (Table("Sheet1", head, rows),)))
        oa.load_list(st, "legacy.xlsx", book, max_bytes=20 << 20)
    return st


def dress(st: LodestarState, what: str) -> str:
    """2.8.0's own choices on ``st`` — a colour, a hand item, the mark off, both — and its first
    swimlane's name."""
    deck = onepager_deck(st, TODAY)
    assert deck is not None
    lane = deck.pages[0].lanes[0].name
    if what in ("colour", "both"):
        assert act(st, "colours", lane1=lane, colour1="Rose").label
    if what in ("hand", "off", "both"):
        assert hand.add(st).label
    if what == "off":
        assert act(st, "manual", action="mark", mark="off").label
    return lane


# ── choosing a background ─────────────────────────────────────────────────────────────────────


def test_a_chosen_background_is_the_lanes_and_leaves_its_colour_and_the_rest_alone() -> None:
    st = example()
    assert grounds(st) == {"Flight Manifests": "", "Dallas": "", "Crew Life": ""}
    before = [ln.color for ln in onepager_deck(st, TODAY).pages[0].lanes]  # type: ignore[union-attr]
    got = act(st, "grounds", lane1="Dallas", ground1="White", lane2="Crew Life", ground2="Grey")
    assert got.label == "Swimlane background colours changed"
    assert got.toast.startswith("Swimlane background colours applied — on both pages")
    assert st.onepager_lane_grounds == (("crewlife", "Grey"), ("dallas", "White"))
    assert st.onepager_lane_colours == ()
    assert grounds(st) == {"Flight Manifests": "", "Dallas": "White", "Crew Life": "Grey"}
    after = [ln.color for ln in onepager_deck(st, TODAY).pages[0].lanes]  # type: ignore[union-attr]
    assert after == before


def test_a_colour_and_a_background_are_a_step_each_and_undo_and_redo_cover_both() -> None:
    st = example()
    steps = len(st.history.labels())
    said = [
        act(st, "colours", lane1="Dallas", colour1="Rose").label,
        act(st, "grounds", lane1="Dallas", ground1="Grey").label,
    ]
    assert said == ["Bar and milestone colours changed", "Swimlane background colours changed"]
    assert len(st.history.labels()) == steps + 2
    assert st.history.undo(st) == said[1]
    assert (st.onepager_lane_colours, st.onepager_lane_grounds) == ((("dallas", 6),), ())
    assert st.history.undo(st) == said[0]
    assert (st.onepager_lane_colours, st.onepager_lane_grounds) == ((), ())
    assert grounds(st)["Dallas"] == ""
    assert [st.history.redo(st), st.history.redo(st)] == said
    assert st.onepager_lane_colours == (("dallas", 6),)
    assert st.onepager_lane_grounds == (("dallas", "Grey"),) and grounds(st)["Dallas"] == "Grey"
    # the same choice again is no step
    assert act(st, "colours", lane1="Dallas", colour1="Rose").label is None
    assert act(st, "grounds", lane1="Dallas", ground1="Grey").label is None
    assert len(st.history.labels()) == steps + 2


def test_a_list_not_sent_is_left_as_it_is_and_an_empty_one_is_no_choice() -> None:
    st = example()
    act(st, "colours", lane1="Dallas", colour1="Rose")
    act(st, "grounds", lane1="Dallas", ground1="Grey")
    act(st, "colours", lane1="Dallas", colour1="Teal")  # 2.8.0's own call
    assert st.onepager_lane_grounds == (("dallas", "Grey"),)
    act(st, "grounds", lane1="Dallas", ground1="White")
    assert st.onepager_lane_colours == (("dallas", 5),)
    assert act(st, "grounds", lane1="Dallas").label is None  # no ground sent
    assert st.onepager_lane_grounds == (("dallas", "White"),)
    got = act(st, "grounds", lane1="Dallas", ground1="")
    assert got.label == "Swimlane background colours changed" and st.onepager_lane_grounds == ()
    assert st.onepager_lane_colours == (("dallas", 5),)


def test_neither_action_takes_the_others_field() -> None:
    """R-A192-14: a background sent to ``colours``, or a colour sent to ``grounds``, is not read —
    not taken, and not judged either."""
    st = example()
    act(st, "grounds", lane1="Dallas", ground1="Grey")
    for ground in ("White", "", "Black"):
        got = act(st, "colours", lane1="Dallas", colour1="Rose", ground1=ground)
        assert st.onepager_lane_grounds == (("dallas", "Grey"),), (ground, got)
    for colour in ("Teal", "", "Pink"):
        got = act(st, "grounds", lane1="Dallas", ground1="White", colour1=colour)
        assert st.onepager_lane_colours == (("dallas", 6),), (colour, got)
    assert st.onepager_lane_grounds == (("dallas", "White"),)
    # a colour NOT sent is no choice, as in 2.8.0 (V4-3; the page always sends it)
    act(st, "colours", lane1="Dallas")
    assert st.onepager_lane_colours == () and st.onepager_lane_grounds == (("dallas", "White"),)


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_each_default_clears_only_its_own_in_one_step_and_clear_keeps_both(page: str) -> None:
    """R-A192-14 (it replaces R-A192-8's one Default for both): the backgrounds' reset leaves every
    bar's colour, the colours' reset every background, from either page; File ▸ Clear keeps both."""
    st = example()
    act(st, "example", "compare")
    act(st, "colours", lane1="Dallas", colour1="Rose")
    act(st, "grounds", lane1="Dallas", ground1="Grey")
    act(st, "clear")
    assert st.onepager is None and st.onepager_lane_grounds == (("dallas", "Grey"),)
    act(st, "example")
    assert grounds(st)["Dallas"] == "Grey"
    both = ((("dallas", 6),), (("dallas", "Grey"),))
    for action, label, left, said in (  # each toast typed out (verifier A192, V4-1)
        (
            "grounds",
            "Swimlane background colours back to default",
            (both[0], ()),
            "Every swimlane's background is back to the light tint of its bar colour, on both "
            "pages.",
        ),
        (
            "colours",
            "Bar and milestone colours back to default",
            ((), both[1]),
            "Every swimlane's bars and milestones are back to their default colour, on both pages.",
        ),
    ):
        assert (st.onepager_lane_colours, st.onepager_lane_grounds) == both
        steps = len(st.history.labels())
        got = act(st, action, page, action="default")
        assert (got.label, got.toast) == (label, said)
        assert (st.onepager_lane_colours, st.onepager_lane_grounds) == left
        assert len(st.history.labels()) == steps + 1
        assert act(st, action, page, action="default").label is None  # nothing left: no step
        assert st.history.undo(st) == got.label


@pytest.mark.parametrize(
    ("params", "said"),
    [
        (
            {"lane1": "Dallas", "ground1": "Black"},
            "“Black” is not one of the swimlane background colours: White, Grey. Nothing changed.",
        ),
        # the first swimlane is good, the second is not: NOTHING is taken
        (
            {"lane1": "Dallas", "ground1": "White", "lane2": "Crew Life", "ground2": "grey"},
            "“grey” is not one of the swimlane background colours: White, Grey. Nothing changed.",
        ),
        (
            {"lane1": "Nowhere", "ground1": "White"},
            "The swimlane “Nowhere” is not on this slide. Nothing changed.",
        ),
        ({}, "Choose a background colour for a swimlane. Nothing changed."),
        (
            {"action": "paint", "lane1": "Dallas", "ground1": "White"},
            "Say whether to apply the swimlane background colours or go back to the defaults. "
            "Nothing changed.",
        ),
    ],
)  # fmt: skip
def test_a_refused_background_changes_nothing_and_says_why(
    params: dict[str, str], said: str
) -> None:
    st = example()
    act(st, "grounds", lane1="Flight Manifests", ground1="Grey")
    steps = len(st.history.labels())
    got = act(st, "grounds", **params)
    assert (got.label, got.toast, got.status) == (None, said, "warn")
    assert st.onepager_lane_grounds == (("flightmanifests", "Grey"),)
    assert st.onepager_lane_colours == () and len(st.history.labels()) == steps


# ── it follows the swimlane by name: the other page, merged, continued, risk-only, hand-made ───


def test_a_background_follows_its_swimlane_by_name_onto_a_reordered_list_and_the_other_page() -> (
    None
):
    st = example()
    act(st, "grounds", lane1="crew  LIFE", ground1="White")
    first = tuple(r for r in TEMPLATE_ROWS if r[0] == "Crew Life")
    rest = tuple(r for r in TEMPLATE_ROWS if r[0] != "Crew Life")
    oa.load_list(st, "reordered.xlsx", la._workbook(first + rest), max_bytes=20 << 20)
    assert grounds(st) == {"Crew Life": "White", "Flight Manifests": "", "Dallas": ""}
    act(st, "example", "compare")
    assert grounds(st, "compare")["Crew Life"] == "White"
    # ...and a change of it is drawn: a deck is never served from the cache for another choice
    act(st, "grounds", "compare", lane1="Crew Life", ground1="Grey")
    assert grounds(st, "compare")["Crew Life"] == "Grey"
    act(st, "grounds", "compare", lane1="Crew Life", ground1="White")
    # the old one-page seams of both pages read the same choice
    lay, cmp_lay = onepager_layout(st, TODAY), onepager_compare_layout(st, TODAY)
    assert lay is not None and cmp_lay is not None
    for lanes in (lay.lanes, cmp_lay.lanes):
        assert {ln.name: ln.ground for ln in lanes}["Crew Life"] == "White"


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_continued_swimlane_keeps_its_background_on_every_slide(page: str) -> None:
    """One swimlane over three slides: named "Flight", then "Flight (continued)" — Grey on all."""
    st = dx._cap() if page == "timeline" else dx._cap_pair()
    act(st, "grounds", page, lane1="Flight", ground1="Grey")
    deck = (onepager_deck if page == "timeline" else onepager_compare_deck)(st, TODAY)
    assert deck is not None and len(deck.pages) == 3
    seen = [(ln.name, ln.ground) for p in deck.pages for ln in p.lanes]
    assert seen == [("Flight", "Grey"), *[(f"Flight{op.CONTINUED}", "Grey")] * 2]


def _item(lane: str, name: str, day: int) -> op.OnePagerItem:
    return op.OnePagerItem(
        lane, name, dt.date(2027, 3, day), dt.date(2027, 4, day), day, None, f"r{day}"
    )


def test_a_merged_a_risk_only_and_a_hand_made_swimlane_take_their_background() -> None:
    """A swimlane two spellings share ("Crew Life", "crew life") is one band and one choice; one
    named only in the risk register is an ordinary band; one a hand item made is chosen by name."""
    risk = OnePagerRisk("Vendors", "Late part", dt.date(2027, 3, 10), "", None, "high", 2, "r2")
    lay = op.build_layout(
        [_item("Crew Life", "A", 1), _item("crew life", "B", 2)],
        TODAY,
        "T",
        risks=[risk],
        lane_grounds={"crewlife": "White", "vendors": "Grey"},
    )
    assert [(ln.name, ln.ground) for ln in lay.lanes] == [
        ("Crew Life", "White"),
        ("Vendors", "Grey"),
    ]
    st = example()
    hand.add(st, newlane="Extra")
    assert act(st, "grounds", lane1="Extra", ground1="Grey").label
    assert grounds(st)["Extra"] == "Grey"


def test_a_choice_no_background_names_is_no_background() -> None:
    """The layout's own guard: a value that is not one of the two draws the swimlane's tint."""
    for bad in ("Black", "", "white"):
        lay = op.build_layout([_item("A", "x", 1)], TODAY, "T", lane_grounds={"a": bad})
        assert [ln.ground for ln in lay.lanes] == [""], bad


def test_a_slide_with_no_background_chosen_writes_no_new_key() -> None:
    """R-A192-10: ``ground`` is in a page's JSON only where one is chosen, on both pages."""
    assert op.ADDED_2_8_1_LANES == ("ground",)
    st = example()
    act(st, "example", "compare")
    for seam, as_json in (
        (onepager_layout, op.layout_json),
        (onepager_compare_layout, compare_layout_json),
    ):
        lay = seam(st, TODAY)
        assert lay is not None and all("ground" in ln for ln in asdict(lay)["lanes"])
        assert not any("ground" in ln for ln in as_json(lay)["lanes"])  # type: ignore[arg-type]
    act(st, "grounds", lane1="Dallas", ground1="Grey")
    for seam, as_json in (
        (onepager_layout, op.layout_json),
        (onepager_compare_layout, compare_layout_json),
    ):
        lay = seam(st, TODAY)
        assert lay is not None
        said = {ln["name"]: ln.get("ground") for ln in as_json(lay)["lanes"]}  # type: ignore[arg-type]
        assert said == {"Flight Manifests": None, "Dallas": "Grey", "Crew Life": None}


# ── the plain form ────────────────────────────────────────────────────────────────────────────


#: The two panes (typed, R-A192-14): the pane, the form, the action and its field; the title — its
#: Format entry and its aria-label too —, the line under it, the heading row, the reset, and the
#: choices after which "no choice" stands first.
LINES = {
    "grounds": (
        "The colour behind each swimlane, on both pages and in every export. Its bars and "
        "milestones do not change."
    ),
    "colours": (
        "The colour of each swimlane&#x27;s bars and milestones, and of its left edge, on both "
        "pages and in every export. A swimlane&#x27;s light tint follows it."
    ),
}
TWO_PANES = {
    "grounds": ("lsPaneGrounds", "lsGrounds", "ground", "Swimlane background colour",
                ("Swimlane", "Background colour"), "Default background colours",
                ("White", "Grey")),
    "colours": ("lsPaneColours", "lsColours", "colour", "Bar and milestone colour",
                ("Swimlane", "Bar and milestone colour"), "Default bar and milestone colours",
                ("Blue", "Orange", "Green", "Purple", "Gold", "Teal", "Rose", "Olive", "Steel",
                 "Brown")),
}  # fmt: skip
#: ...and what each list says where nothing is chosen, swimlane by swimlane.
NO_CHOICE = {
    "grounds": ("Light tint of its bar colour",) * 3,
    "colours": ("Default (Blue)", "Default (Orange)", "Default (Green)"),
}
LANES = ("Flight Manifests", "Dallas", "Crew Life")


@pytest.mark.parametrize("page", ["timeline", "compare"])
@pytest.mark.parametrize("action", ["grounds", "colours"])
def test_each_pane_is_one_heading_row_and_one_named_list_per_swimlane(
    page: str, action: str
) -> None:
    """The operator's test 1, line 2: "Just list the Swimlane name and Background color … Its
    repetitive." So each of the two things has a pane of its own, named for what it colours: its
    title, one line, ONE heading row, then a row per swimlane — its name, the REAL label of its one
    list (``for`` / ``id``: what a screen reader says) — and no other label, nothing repeated on a
    row; its own Apply and its own reset."""
    pane, ident, field, title, heads, reset, names = TWO_PANES[action]
    st = example()
    act(st, "example", "compare")
    act(st, "grounds", lane1="Dallas", ground1="Grey")
    act(st, "colours", lane1="Dallas", colour1="Rose")
    model = getattr(lodestar_studio, f"{page}_model")(st, TODAY, TODAY)
    bar = lodestar_studio.bar_region(st, model, st.history)
    entry = f'<a class=ls-menu-item href="#{pane}" data-ls-pane={pane}>{title}…</a>'
    assert bar.count(entry) == 1
    assert bar.count(f'<div class=ls-pane id={pane} role=region aria-label="{title}">') == 1
    whole = bar[bar.index(f"id={pane} ") :]
    whole = whole[: whole.index("</form></section></div>")]
    assert whole.count("<form ") == 1 and f"<div class=ls-kicker>{title}</div>" in whole
    base = "/onepager" if page == "timeline" else "/onepager-compare"
    form = whole[whole.index("<form ") :]
    assert (
        form.startswith(f'<form action="{base}/{action}" method=post ') and f"id={ident}>" in form
    )
    assert f"<div class=ls-fine>{LINES[action]}</div>" in form
    # ONE heading row, before every swimlane, its words nowhere else in the form
    head = f"<div class=ls-lanes-head><span>{heads[0]}</span><span>{heads[1]}</span></div>"
    assert form.count("ls-lanes-head") == form.count(head) == 1
    assert form.index(head) < form.index("<input type=hidden name=lane1 ")
    assert form.count(f">{heads[1]}<") == 1
    # a row per swimlane: its name whole in a hidden field, ONE label — the name — and ONE list
    labels = re.findall(r"<label [^>]*for=(\w+)>(.*?)</label>", form)
    assert labels == [(f"ls{field.capitalize()}{n}", x) for n, x in enumerate(LANES, start=1)]
    assert form.count("<label") == form.count("<select") == len(LANES)
    assert "aria-label" not in form
    for n, name in enumerate(LANES, start=1):
        assert f'<input type=hidden name=lane{n} value="{name}">' in form
        start = form.index(f'<select name="{field}{n}" id=ls{field.capitalize()}{n} ')
        select = form[start : form.index("</select>", start)]
        assert "data-ls-auto" in select
        chosen = {"grounds": "Grey", "colours": "Rose"}[action] if name == "Dallas" else ""
        want = [("", NO_CHOICE[action][n - 1]), *((x, x) for x in names)]
        assert re.findall(r'<option value="([^"]*)"(?: selected)?>([^<]*)<', select) == want
        assert re.findall(r'<option value="([^"]*)" selected>', select) == [chosen]
    # its own buttons: Apply (no script) and the reset that names what it clears
    assert "name=action value=apply data-ls-nojs" in form and form.count("value=default") == 1
    assert form.count(f">{reset}<") == 1 and form.count("<button") == 2
    # the 303 lands on the form that was used
    assert server_mod._FORM_ROUTES[f"{base}/{action}"] == (action, page)
    assert server_mod._landing(action, page, {}) == f"#{ident}"


def test_the_two_entries_stand_in_the_ruled_order_and_neither_shows_with_no_swimlane() -> None:
    for page in ("timeline", "compare"):
        for st, want in ((example(), True), (LodestarState(), False)):
            if want:
                act(st, "example", "compare")
            model = getattr(lodestar_studio, f"{page}_model")(st, TODAY, TODAY)
            bar = lodestar_studio.bar_region(st, model, st.history)
            seen = re.findall(r'href="#(lsPane(?:Grounds|Colours))"', bar)
            assert seen == (["lsPaneGrounds", "lsPaneColours"] if want else []), page
            assert re.findall(r"<div class=ls-pane id=(lsPane(?:Grounds|Colours)) ", bar) == seen


def test_the_two_names_are_the_same_wherever_a_user_reads_them() -> None:
    """R-A192-14: the menu, the pane, the command palette, the toast, the log and the restore say
    "Swimlane background colour" of the one and "Bar and milestone colour" of the other — and
    nothing of LODESTAR says "Swimlane colours" or "own tint" of either any more."""
    st = example()
    said = [
        act(st, "grounds", lane1="Dallas", ground1="Grey"),
        act(st, "colours", lane1="Dallas", colour1="Rose"),
    ]
    whats = ("Swimlane background colours", "Bar and milestone colours")
    assert [s.toast for s in said] == [
        f"{what} applied — on both pages, and in every PowerPoint and PDF." for what in whats
    ]
    assert list(st.history.labels()[:2]) == [f"{what} changed" for what in reversed(whats)]
    _back, got = _restore(_exports(st)["pdf"], "pdf")
    for what in whats:
        assert f" The file's {what[0].lower()}{what[1:]} were applied (1)." in got.toast
    _back, got = _restore(_exports(example())["pdf"], "pdf", st)
    assert got.toast.endswith(  # typed out, never the module's own constants (verifier A192, V4-2)
        " This slide's bars and milestones are back to their default colours: the file chose none"
        " for them. This slide's swimlane backgrounds are back to the light tint of their bar"
        " colour: the file chose no background colour for them."
    )
    root = Path(lodestar_studio.__file__).parents[1]
    script = (root / "web/static/lodestar_studio.js").read_text(encoding="utf-8")
    for label in (
        *(f"{TWO_PANES[a][3]}…" for a in TWO_PANES),
        *(TWO_PANES[a][5] for a in TWO_PANES),
    ):
        assert script.count(f'{{ label: "{label}", hint: "Format"') == 1, label
    # the page and the script a browser is served, whole: neither old name is in them
    page = lodestar_studio.bar_region(
        st, lodestar_studio.timeline_model(st, TODAY, TODAY), st.history
    )
    old = re.compile(r"swimlane colours|own tint|colours and backgrounds", re.I)
    sentences = (sp.COLOURS_RESTORED, sp.COLOURS_DEFAULT, sp.GROUNDS_RESTORED, sp.GROUNDS_DEFAULT)
    for text in (page, script, *sentences):
        assert old.search(text) is None, old.search(text)
    words = [v for k, v in vars(la).items() if isinstance(v, str) and k.startswith("_")]
    assert len(words) > 20 and not [w for w in words if old.search(w)]


# ── the record: format 7 only when used ───────────────────────────────────────────────────────


def _rec(st: LodestarState, page: str = "timeline", program: str = GEN) -> dict[str, Any]:
    rec: dict[str, Any] = sp.build_payload(st, page, program=program)["lodestar"]
    return rec


#: The record LODESTAR 2.8.0 writes for each of these sessions (sha256, 16 hex). DERIVED
#: 2026-12-22 (builder 1 of 2.8.1) from the RELEASED archive, never from this tree:
#: ``git show 932d0e8e:lodestar/LODESTAR.pyz`` (sha256 7d5026bfaa77cb4c…; VERSION 2.8.0, FORMATS
#: (1, 2, 4, 5, 6)) first on ``sys.path``, :func:`based_on` and :func:`dress` run on it,
#: ``payload_bytes(build_payload(…, program="LODESTAR 2.8.0"))``. The 80 files that archive wrote
#: (a PowerPoint, the same without its record, a PDF, a workbook, for each of the twenty) were
#: restored by this tree the same day: 80 of 80, each colour, hand item and mark as it was.
RECORDS_OF_2_8_0 = {
    (1, "plain"): "cd9273803525036a",
    (1, "colour"): "f18d97a5ccade4ae",
    (1, "hand"): "fd811b3a02e352cf",
    (1, "off"): "f8c5c75074f3896b",
    (1, "both"): "7f1a2357cb5f6c98",
    (2, "plain"): "edd9e3ddf4623c28",
    (2, "colour"): "de34c54a08ad68b3",
    (2, "hand"): "a5dbcaa06567c8a5",
    (2, "off"): "a4a7fe75507f8db1",
    (2, "both"): "4ef56cec0662e7a7",
    (4, "plain"): "9f462cb17fceafcf",
    (4, "colour"): "53d717ce7cb56a2c",
    (4, "hand"): "108c091bc6f8e593",
    (4, "off"): "471853e05e8b0842",
    (4, "both"): "2078c90a6037aab7",
    (5, "plain"): "493d951711ab5bf2",
    (5, "colour"): "af1cac757483a33a",
    (5, "hand"): "d23fdfefab48d85c",
    (5, "off"): "81880f2ec6f3a3da",
    (5, "both"): "e9f906aa400ccd93",
}


@pytest.mark.parametrize(("base", "what"), list(RECORDS_OF_2_8_0))
def test_a_session_of_2_8_0_writes_the_record_2_8_0_wrote(base: int, what: str) -> None:
    """No background and no push — and even with one chosen for a swimlane this page does not draw,
    or Compare's switch on — the record is 2.8.0's, byte for byte."""
    st = based_on(base)
    dress(st, what)
    want = RECORDS_OF_2_8_0[(base, what)]
    for _ in range(2):
        raw = sp.payload_bytes(sp.build_payload(st, "timeline", program=GEN_2_8_0))
        assert hashlib.sha256(raw).hexdigest()[:16] == want
        st.onepager_lane_grounds = (("notonthisslide", "Grey"),)
        st.onepager_compare_push = True


@pytest.mark.parametrize("base", [1, 2, 4, 5])
@pytest.mark.parametrize("what", ["plain", "colour", "hand", "off", "both"])
def test_format_7_is_a_background_beside_what_the_record_was(base: int, what: str) -> None:
    """A background on the page makes the record format 7, its ``base`` the lists' own, the pair
    ``[name, background]`` — and nothing else of it moves. In BOTH writers: the deck's Title says
    the same keys and names the format (R-A192-7)."""
    st = based_on(base)
    lane = dress(st, what)
    was = _rec(st)
    act(st, "grounds", lane1=lane, ground1="White")
    rec = _rec(st)
    assert (rec["format"], rec["base"]) == (7, base)
    assert rec["backgrounds"] == [[lane, "White"]] and "push" not in rec
    skip = ("format", "base", "backgrounds")
    assert {k: v for k, v in rec.items() if k not in skip} == {
        k: v for k, v in was.items() if k not in skip
    }
    title = oa._record(st, "onepager", GEN)
    assert not isinstance(title, str)
    settings = title[1]
    assert settings["format"] == 7 and settings["backgrounds"] == [[lane, "White"]]
    for key in ("colours", "manual", "manual_mark"):
        assert settings.get(key) == rec.get(key), key


def test_no_title_below_format_7_names_a_format() -> None:
    """2.8.0's Title bytes hold: the format is named from 7 on."""
    st = example()
    dress(st, "both")
    title = oa._record(st, "onepager", GEN)
    assert not isinstance(title, str)
    assert {"format", "backgrounds", "push"}.isdisjoint(title[1])


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("base", [1, 2, 4, 5])
@pytest.mark.parametrize("what", ["plain", "colour", "off", "both"])
def test_format_7_round_trips_on_every_carrier(base: int, what: str, kind: str) -> None:
    """The plan attacker's crossed set: format 7 over every base, with and without 2.8.0's own
    keys, through the three carriers and a deck that lost its record. Every rule of format 6 holds
    in a 7 — a place that tested for 6 alone restored such a record with its colours and hand items
    gone and no word of it. (RED, one at a time, with ``is_extended`` answering 6 alone.)"""
    st = based_on(base)
    lane = dress(st, what)
    act(st, "grounds", lane1=lane, ground1="Grey")
    data, ctype = carried(_exports(st), kind)
    back, got = _restore(data, ctype)
    assert got.label == f"Restored from export.{ctype}", got.toast
    assert back.onepager_lane_grounds == st.onepager_lane_grounds != ()
    assert back.onepager_lane_colours == st.onepager_lane_colours
    assert back.onepager_manual == st.onepager_manual
    assert back.onepager_manual_mark == st.onepager_manual_mark
    assert " The file's swimlane background colours were applied (1)." in got.toast
    assert grounds(back)[lane] == "Grey"
    assert back.onepager is not None and st.onepager is not None
    names = sorted(it.name for it in back.onepager.items)
    assert names == sorted(it.name for it in st.onepager.items)
    if kind != "stripped":  # the lists' own rules are the base's: both schedules are parts again
        assert len(back.onepager_parts) == len(st.onepager_parts) == (2 if base == 5 else 0)


@pytest.mark.parametrize("kind", KINDS)
def test_a_compare_of_two_lists_carries_its_backgrounds(kind: str) -> None:
    st = LodestarState()
    act(st, "example", "compare")
    act(st, "colours", "compare", lane1="Dallas", colour1="Teal")
    act(st, "grounds", "compare", lane1="Dallas", ground1="White")
    rec = _rec(st, "compare")
    assert (rec["format"], rec["base"]) == (7, 2)
    data, ctype = carried(compare_exports(st), kind)
    back, got = _restore(data, ctype)
    assert got.label == f"Restored from export.{ctype}", got.toast
    assert back.onepager_lane_grounds == (("dallas", "White"),)
    assert back.onepager_lane_colours == (("dallas", 5),)
    assert grounds(back, "compare")["Dallas"] == "White"


@pytest.mark.parametrize("kind", KINDS)
def test_a_long_swimlane_name_keeps_its_background_and_its_colour(kind: str) -> None:
    """Verifier A192, F4: every name in the round trips above is short, so a workbook row that cut
    the name at 40 characters lost the choice unseen (its mutant R16). The name is 90 long, and a
    second one is the same for its first 60."""
    long = "Integration, verification and validation of the flight vehicle and its ground systems"
    long += " (A)"
    other = long[:60] + " elsewhere"
    head = ("Swimlane Name", "Task", "Start", "Finish", "Complete")
    rows = ((long, "Test", "5/1/2026", "6/1/2026", ""), (other, "Ship", "6/1/2026", "7/1/2026", ""))
    book = render_xlsx(TableSet("x", (Table("Sheet1", head, rows),)))
    st = LodestarState()
    oa.load_list(st, "long.xlsx", book, max_bytes=1 << 20)
    act(st, "colours", lane1=long, colour1="Rose")
    act(st, "grounds", lane1=long, ground1="Grey", lane2=other, ground2="White")
    data, ctype = carried(_exports(st), kind)
    back, got = _restore(data, ctype)
    assert got.label == f"Restored from export.{ctype}", got.toast
    assert back.onepager_lane_grounds == st.onepager_lane_grounds
    assert back.onepager_lane_colours == st.onepager_lane_colours
    assert grounds(back) == {long: "Grey", other: "White"}


# ── Compare's "Pushed by / Why" switch in the record ──────────────────────────────────────────


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("ground", ["", "Grey"])
def test_the_push_switch_round_trips_on_every_carrier(kind: str, ground: str) -> None:
    """A comparison of two schedules with the switch on: ``push`` is ``true`` — the switch alone,
    never the traced answer — format 7, on every carrier; the restore turns it on again and says
    both schedules are needed to see it."""
    st = pushed._pair()
    st.onepager_compare_push = True
    if ground:
        lane = onepager_compare_deck(st, TODAY).pages[0].lanes[0].name  # type: ignore[union-attr]
        act(st, "grounds", "compare", lane1=lane, ground1=ground)
    rec = _rec(st, "compare")
    assert (rec["format"], rec["base"], rec["push"]) == (7, 4, True)
    assert ("backgrounds" in rec) == bool(ground)
    assert "Its own duration" not in json.dumps(rec)
    data, ctype = carried(compare_exports(st), kind)
    back, got = _restore(data, ctype)
    assert got.label == f"Restored from export.{ctype}", got.toast
    assert back.onepager_compare_push is True and sp.PUSH_ON in got.toast
    assert back.onepager_lane_grounds == st.onepager_lane_grounds
    assert _rec(back, "compare")["push"] is True  # ...and exported again it still says so


def test_the_push_switch_is_written_only_for_a_comparison_of_two_schedules() -> None:
    """R-A192-7: not on a Timeline, not for a pair with a list in it, not when it is off — each
    record is then what it was without the switch."""
    st = pushed._pair()
    off = _rec(st, "compare")
    assert off["format"] == 4 and "push" not in off
    st.onepager = st.onepager_current
    timeline = _rec(st)
    st.onepager_compare_push = True
    assert _rec(st) == timeline
    assert _rec(st, "compare")["push"] is True
    lists = LodestarState(onepager_compare_push=True)
    act(lists, "example", "compare")
    assert "push" not in _rec(lists, "compare") and _rec(lists, "compare")["format"] == 2
    st.onepager_prior = lists.onepager_prior  # a list beside a schedule
    assert "push" not in _rec(st, "compare") and _rec(st, "compare")["format"] == 4
    st.onepager_prior = None
    assert "push" not in _rec(st, "compare")


# ── restoring: the restored page takes its own file's choices ─────────────────────────────────


def test_a_restore_puts_the_files_backgrounds_on_its_own_swimlanes_only() -> None:
    """R-A192-8, the colours' own rule: a swimlane of the restored page takes the file's choice or
    none; a choice for a swimlane of the other page is kept; the sentence says what was done."""
    st = example()
    act(st, "grounds", lane1="Dallas", ground1="White")
    into = LodestarState(
        onepager_lane_grounds=(("crewlife", "Grey"), ("dallas", "Grey"), ("elsewhere", "White"))
    )
    back, got = _restore(_exports(st)["xlsx"], "xlsx", into)
    assert back.onepager_lane_grounds == (("dallas", "White"), ("elsewhere", "White"))
    assert got.toast.endswith(" The file's swimlane background colours were applied (1).")
    # a file with none — every file of 2.8.0 — puts this slide's swimlanes back to their tint
    plain = _exports(example())["xlsx"]
    into = LodestarState(onepager_lane_grounds=(("dallas", "Grey"), ("elsewhere", "White")))
    back, got = _restore(plain, "xlsx", into)
    assert back.onepager_lane_grounds == (("elsewhere", "White"),)
    assert got.toast.endswith(sp.GROUNDS_DEFAULT)
    # ...and into a session that chose none it says nothing new
    _back, quiet = _restore(plain, "xlsx")
    assert "background" not in quiet.toast and "Pushed by" not in quiet.toast


def test_a_restored_compare_sets_the_push_switch_and_a_restored_timeline_leaves_it() -> None:
    pair, line = LodestarState(), example()
    act(pair, "example", "compare")
    into = LodestarState(onepager_compare_push=True)
    back, got = _restore(compare_exports(pair)["xlsx"], "xlsx", into)
    assert back.onepager_compare_push is False and got.toast.endswith(sp.PUSH_OFF)
    into = LodestarState(onepager_compare_push=True)
    back, got = _restore(_exports(line)["xlsx"], "xlsx", into)
    assert back.onepager_compare_push is True and "Pushed by" not in got.toast
    # ...and undo gives the switch back
    into = LodestarState(onepager_compare_push=True)
    back, _got = _restore(compare_exports(pair)["xlsx"], "xlsx", into)
    back.history.undo(back)
    assert back.onepager_compare_push is True


# ── refused ───────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("base", [4, 5])
def test_a_format_7_record_over_the_cap_is_refused_at_export(
    base: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A schedule's record is held to the cap by its BASE, in a 7 as in a 6. (The attacker's run:
    with ``base_format`` knowing 6 alone the guard was off for a format-7 record.)"""
    st = based_on(base)
    lane = dress(st, "both")
    act(st, "grounds", lane1=lane, ground1="White")
    payload = sp.build_payload(st, "timeline", program=GEN)
    assert payload["lodestar"]["format"] == 7 and sp.export_refusal(payload) == ""
    monkeypatch.setattr(sp, "MAX_PAYLOAD_BYTES", len(sp.payload_bytes(payload)) - 1)
    assert sp.export_refusal(payload).startswith("the slide's record is ")
    refused = oa.onepager_pptx(st, TODAY, "CUI", GEN, TODAY)
    assert isinstance(refused, str) and "the slide's record is " in refused


#: What the RELEASED LODESTAR 2.8.0 says of a format-7 export. DERIVED 2026-12-22 (builder 1) from
#: the archive named at :data:`RECORDS_OF_2_8_0`, handed this tree's exports of the twenty sessions
#: there, each with a White swimlane: 60 of 60 whole files refused, by this sentence. The twenty
#: PowerPoints WITHOUT their record it restored, the background gone and not a word of it — its own
#: reader names no format in a Title, so no file can make it refuse: a disclosed limit (ADR-0581).
REFUSED_BY_2_8_0 = {
    kind: (
        f"Nothing restored from export.{kind}: the record is format 7; this program reads "
        "formats 1, 2, 4, 5 and 6."
    )
    for kind in ("pptx", "pdf", "xlsx")
}


@pytest.mark.parametrize("kind", list(REFUSED_BY_2_8_0))
def test_lodestar_2_8_0_refuses_a_format_7_record_by_name(
    kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A SIMULATION of 2.8.0's reader — this tree's with 2.8.0's formats — says the sentence the
    released archive was measured to say (above)."""
    st = example()
    act(st, "grounds", lane1="Dallas", ground1="White")
    data = _exports(st)[kind]
    monkeypatch.setattr(sp, "FORMATS", (1, 2, 4, 5, 6))
    back, got = _restore(data, kind)
    assert got.label is None and got.toast == REFUSED_BY_2_8_0[kind]
    assert back.onepager is None


def _stripped_with(change: dict[str, Any]) -> bytes:
    """A format-7 deck without its record, its Title's settings changed."""
    st = example()
    act(st, "grounds", lane1="Dallas", ground1="White")
    raw = oa._record(st, "onepager", GEN)
    assert not isinstance(raw, str)
    settings = {**raw[1], **change}
    real = oa._record

    def patched(*_a: Any, **_k: Any) -> tuple[bytes, dict[str, Any]]:
        return raw[0], settings

    oa._record = patched  # type: ignore[assignment]
    try:
        return _without_record(_exports(st)["pptx"])
    finally:
        oa._record = real


@pytest.mark.parametrize(
    ("change", "said"),
    [
        # a LATER program's deck, its record gone: refused by name, as its record would be
        # lead note: WAS 8, which LODESTAR 2.9 reads: the next number is 9 (a Title's own 8 is
        # ``test_lodestar_record_pieces``'s)
        (
            # lead note: and WAS 9 until LODESTAR 2.10 read it: the next number is 10
            {"format": 10},
            "the record is format 10; this program reads formats 1, 2, 4, 5, 6, 7, 8 and 9.",
        ),
        ({"format": 6}, "the deck's Title names a format its settings are not in."),
        ({"backgrounds": [["Dallas", "Black"]]}, "the record names a swimlane background this"),
        ({"push": True}, "the record switches “Pushed by / Why” on for a Timeline, which has none"),
    ],
)
def test_a_title_no_export_writes_is_refused_by_name(change: dict[str, Any], said: str) -> None:
    """R-A192-7: the Title names format 7, so a deck that lost its record is still refused by a
    program that does not know its format — from this one on."""
    back, got = _restore(_stripped_with(change), "pptx")
    assert got.label is None and got.toast.startswith(f"Nothing restored from export.pptx: {said}")
    assert back.onepager is None and back.onepager_lane_grounds == ()
    whole, fine = _restore(_stripped_with({}), "pptx")  # the control: the same deck, unchanged
    assert fine.label and whole.onepager_lane_grounds == (("dallas", "White"),)


def _title(deck: bytes, change: dict[str, Any], drop: tuple[str, ...] = ()) -> bytes:
    """``deck`` without its record, the settings its own Title carries changed in every slide."""
    out = io.BytesIO()
    head, hits = "LODESTAR slide: ", 0
    with (
        zipfile.ZipFile(io.BytesIO(_without_record(deck))) as src,
        zipfile.ZipFile(out, "w") as dst,
    ):
        for info in src.infolist():
            blob = src.read(info.filename)
            if re.fullmatch(r"ppt/slides/slide\d+\.xml", info.filename):
                text = blob.decode("utf-8")
                was = re.search(rf'descr="{head}([^"]*)"', text)
                assert was is not None
                settings = {**json.loads(html.unescape(was.group(1))), **change}
                bent = json.dumps({k: v for k, v in settings.items() if k not in drop})
                text = text.replace(was.group(1), html.escape(bent, quote=True))
                blob, hits = text.encode("utf-8"), hits + 1
            dst.writestr(info, blob)
    assert hits
    return out.getvalue()


def _two_lists() -> LodestarState:
    st = LodestarState()
    act(st, "example", "compare")
    act(st, "grounds", "compare", lane1="Dallas", ground1="Grey")
    return st


def _two_schedules() -> LodestarState:
    st = pushed._pair()
    st.onepager_compare_push = True
    lane = onepager_compare_deck(st, TODAY).pages[0].lanes[0].name  # type: ignore[union-attr]
    act(st, "grounds", "compare", lane1=lane, ground1="Grey")
    return st


NOT_BOTH = "the record switches “Pushed by / Why” on, but its two lists are not both schedules."


@pytest.mark.parametrize(
    ("made", "change", "drop", "said"),
    [
        (_two_lists, {"push": True}, (), NOT_BOTH),
        (_two_schedules, {"derived": {"current": "schedule"}}, (), NOT_BOTH),
        (_two_schedules, {"derived": {"prior": "schedule"}}, (), NOT_BOTH),
        (
            _two_schedules,
            {"backgrounds": []},
            ("push",),
            "the record is format 7 but carries nothing only format 7 carries.",
        ),
    ],
    ids=["push-on-two-lists", "push-current-alone", "push-prior-alone", "an-empty-7"],
)
def test_a_title_is_held_to_the_records_own_two_rules(
    made: Any, change: dict[str, Any], drop: tuple[str, ...], said: str
) -> None:
    """Verifier A192, F6: a deck that lost its record reaches the session by its Title alone, and
    these four were restored where the same record is refused — the switch went on for two Excel
    lists, whose toast asked for "both schedules" there never were. Refused by the record's own
    sentence now, nothing of the session touched; the control is the same deck, its Title as
    LODESTAR wrote it."""
    deck = compare_exports(made())["pptx"]
    into = example()
    before = capture(into)
    back, got = _restore(_title(deck, change, drop), "pptx", into)
    assert got.label is None and got.toast == f"Nothing restored from export.pptx: {said}"
    assert capture(back) == before
    whole, fine = _restore(_title(deck, {}), "pptx")
    assert fine.label and "Grey" in dict(whole.onepager_lane_grounds).values()
    assert whole.onepager_compare_push is made().onepager_compare_push


def test_a_timeline_decks_title_is_held_to_them_too() -> None:
    """Re-verifier A192, N4: the four above are Compare decks; an empty 7 is no better on a
    Timeline."""
    st = example()
    lane = onepager_deck(st, TODAY).pages[0].lanes[0].name  # type: ignore[union-attr]
    act(st, "grounds", lane1=lane, ground1="Grey")
    deck = _exports(st)["pptx"]
    back, got = _restore(_title(deck, {"backgrounds": []}), "pptx", example())
    assert got.label is None and "carries nothing only format 7 carries" in got.toast
    assert back.onepager_lane_grounds == ()
    whole, fine = _restore(_title(deck, {}), "pptx")
    assert fine.label and "Grey" in dict(whole.onepager_lane_grounds).values()


def _compare_rec(change: dict[str, Any], drop: tuple[str, ...] = ()) -> dict[str, Any]:
    """A format-7 Compare record of two schedules — a background and the switch — bent."""
    st = pushed._pair()
    st.onepager_compare_push = True
    lane = onepager_compare_deck(st, TODAY).pages[0].lanes[0].name  # type: ignore[union-attr]
    act(st, "colours", "compare", lane1=lane, colour1="Rose")
    act(st, "grounds", "compare", lane1=lane, ground1="Grey")
    rec = {**_rec(st, "compare"), **change}
    return {k: v for k, v in rec.items() if k not in drop}


NO_BASE = "the record is format 7 but names no format of its lists this program reads"
NOT_PAIRS = "the record's swimlane backgrounds are not pairs of a swimlane and a background"
NOT_ON = "the record's “Pushed by / Why” switch is not one an export writes"
#: ``id -> (change, keys dropped, the refusal's words)``.
BENT: dict[str, tuple[dict[str, Any], tuple[str, ...], str]] = {
    "no-base": ({}, ("base",), NO_BASE),
    "base-6": ({"base": 6}, (), NO_BASE),
    "base-7": ({"base": 7}, (), NO_BASE),
    "neither-key": (
        {},
        ("backgrounds", "push"),
        "the record is format 7 but carries nothing only format 7 carries",
    ),
    "both-empty": (
        {"backgrounds": []},
        ("push",),
        "the record is format 7 but carries nothing only format 7 carries",
    ),
    "backgrounds-under-6": (
        {"format": 6},
        ("push",),
        "the record is format 6 but carries swimlane backgrounds, which only formats 7, 8 "
        "and 9 carry",  # lead note: 8 too since LODESTAR 2.9, 9 since 2.10
    ),
    "push-under-6": (
        {"format": 6},
        ("backgrounds",),
        "the record is format 6 but carries the “Pushed by / Why” switch, which only formats "
        "7, 8 and 9 carry",  # lead note: 8 too since LODESTAR 2.9, 9 since 2.10
    ),
    "backgrounds-under-4": (
        {"format": 4},
        ("base", "colours", "push"),
        "the record is format 4 but carries swimlane backgrounds, which only formats 7, 8 "
        "and 9 carry",  # lead note: 8 too since LODESTAR 2.9, 9 since 2.10
    ),
    "push-under-4": (
        {"format": 4},
        ("base", "colours", "backgrounds"),
        "the record is format 4 but carries the “Pushed by / Why” switch, which only formats "
        "7, 8 and 9 carry",  # lead note: 8 too since LODESTAR 2.9, 9 since 2.10
    ),
    "not-a-list": (
        {"backgrounds": {"1": "Grey"}},
        (),
        "the record's swimlane backgrounds are not a list",
    ),
    "null": ({"backgrounds": None}, (), "the record's swimlane backgrounds are not a list"),
    "not-pairs": ({"backgrounds": [["1"]]}, (), NOT_PAIRS),
    "blank-lane": ({"backgrounds": [[" ", "Grey"]]}, (), NOT_PAIRS),
    "a-number": ({"backgrounds": [["1", 1]]}, (), NOT_PAIRS),
    "unknown": (
        {"backgrounds": [["1", "grey"]]},
        (),
        "the record names a swimlane background this program does not know; it knows White and "
        "Grey",
    ),
    "twice": (
        {"backgrounds": [["A b", "Grey"], ["ab", "White"]]},
        (),
        "the record names one swimlane's background twice",
    ),
    "too-many": (
        {"backgrounds": [[f"L{n}", "Grey"] for n in range(1001)]},
        (),
        "the record carries more than 1,000 swimlane backgrounds",
    ),
    "push-false": ({"push": False}, (), NOT_ON),
    "push-1": ({"push": 1}, (), NOT_ON),
    "push-null": ({"push": None}, (), NOT_ON),
    "push-text": ({"push": "on"}, (), NOT_ON),
    "a-bent-colour-in-a-7": (
        {"colours": [["1", "Pink"]]},
        (),
        "the record names a swimlane colour this program does not know",
    ),
    "a-hand-item-on-a-7-compare": (
        {"manual": [], "manual_mark": True},
        (),
        "the record adds items by hand to a Compare slide, which has none",
    ),
}


@pytest.mark.parametrize("bent", list(BENT))
def test_a_format_7_record_no_export_writes_is_refused_by_name(bent: str) -> None:
    change, drop, said = BENT[bent]
    data = sp.payload_bytes({"lodestar": _compare_rec(change, drop)})
    with pytest.raises(sp.PayloadError) as err:
        sp.parse_payload(data)
    assert str(err.value).startswith(said), str(err.value)


def test_the_unbent_record_is_read_and_push_needs_two_schedules_and_a_compare() -> None:
    """The control of the test above; and the two rules it cannot bend by one key."""
    rec = _compare_rec({})
    assert sp.parse_payload(sp.payload_bytes({"lodestar": rec}))["lodestar"] == rec
    for page_or_lists, said in (
        ({"page": "timeline"}, "switches “Pushed by / Why” on for a Timeline, which has none"),
        (
            {"lists": {**rec["lists"], "prior": _rec_of_a_list()}},
            "switches “Pushed by / Why” on, but its two lists are not both schedules",
        ),
        (
            {"lists": {"current": rec["lists"]["current"]}},
            "switches “Pushed by / Why” on, but its two lists are not both schedules",
        ),
    ):
        with pytest.raises(sp.PayloadError, match=said):
            sp.parse_payload(sp.payload_bytes({"lodestar": {**rec, **page_or_lists}}))


def _rec_of_a_list() -> dict[str, Any]:
    st = LodestarState()
    act(st, "example", "compare")
    item: dict[str, Any] = _rec(st, "compare")["lists"]["prior"]
    return item


@pytest.mark.parametrize(
    ("label", "value", "said"),
    [
        ("swimlane background 1", "Black", "names a swimlane background this program does not"),
        ("swimlane background 1 lane", None, NOT_PAIRS),
        ("pushed by / why", "off", NOT_ON),
        ("pushed by / why", "ON", NOT_ON),
    ],
)
def test_a_bent_settings_row_of_the_workbook_is_refused_by_name(
    label: str, value: str | None, said: str
) -> None:
    """The Excel carrier's settings sheet: ``swimlane background N lane`` / ``swimlane background
    N`` and ``pushed by / why`` — never read as a colour, never repaired."""
    rec = _compare_rec({})
    tables = sp.payload_tables({"lodestar": rec})
    rows = dict(tables[0].rows)
    assert (rows["swimlane background 1"], rows["pushed by / why"]) == ("Grey", "on")
    assert rows["swimlane background 1 lane"] == rec["backgrounds"][0][0]
    settings = tuple(
        (k, value if k == label else v)
        for k, v in tables[0].rows
        if not (k == label and value is None)
    )
    sheets = {
        t.title: [
            (n, ["" if c is None else str(c) for c in row])
            for n, row in enumerate((t.headers, *(settings if i == 0 else t.rows)), start=1)
        ]
        for i, t in enumerate(tables)
    }
    with pytest.raises(sp.PayloadError, match=said):
        sp.check_format(sp.payload_from_sheets(sheets)["lodestar"])


# ── one predicate, one number ─────────────────────────────────────────────────────────────────


def test_the_number_is_decided_by_the_keys_whatever_order_they_came_in() -> None:
    """``extend_record``: any of format 7's keys makes a 7, else any of 6's a 6, else the base —
    never the last block written (the attacker's replay ended at 6 with ``backgrounds`` in it,
    which 2.8.0 accepts and drops)."""
    values: dict[str, Any] = {
        "colours": [["A", "Rose"]],
        "manual": [{}],
        "backgrounds": [["A", "Grey"]],
        "push": True,
    }
    for picked in product([False, True], repeat=4):
        keys = [k for k, on in zip(values, picked, strict=True) if on]
        want = 7 if {"backgrounds", "push"} & set(keys) else 6 if keys else 4
        for order in (keys, keys[::-1]):
            rec = sp.extend_record({"format": 4, **{k: values[k] for k in order}}, 4)
            assert (rec["format"], rec.get("base")) == (want, None if want == 4 else 4), order
            assert sp.base_format(rec) == 4 and sp.is_extended(rec) == (want != 4)


def test_the_predicate_reads_a_number_only() -> None:
    # lead note: 8 too since LODESTAR 2.9, 9 since 2.10; the next number is 10
    for got in (6, 7, 8, 9):
        assert sp.is_extended({"format": got})
    for other in (1, 2, 4, 5, 10, True, None, "7", [7]):
        assert not sp.is_extended({"format": other}), other
