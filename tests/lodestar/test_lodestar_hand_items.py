"""LODESTAR 2.8, item 8: tasks and milestones ADDED BY HAND on the Timeline.

The operator's request of 2026-12-18 (item 8: "add task(s) or milestone(s) by hand, pick the
swimlane or make a new one, and the One-Pager re-flows"; answer 3: an option to show the
"manually added" mark or hide it) and the lead's plan A190 (decisions for item 8, premises P1-P4):

* **Kept apart** (P2 fell: a re-map re-derives the document and DROPS an item stored inside it):
  ``st.onepager`` stays the derived document; the hand items are ``st.onepager_manual``, drawn
  after its items. They outlive every action but the page's Clear and a new list REPLACING the
  list; undo and redo cover them.
* **Identity**: key ``m{n}`` (a form no list's, schedule's or part's key takes), no Unique ID, the
  Schedule column "Added by hand". Timeline only (P4: a blank-UID row pairs by name on Compare).
* **The mark**: a dashed outline and ONE legend entry, "Added by hand (dashed outline)", in every
  painter while the switch is on; the record marks every hand item whatever the switch says.
* **The record**: format 6 (``manual`` + ``manual_mark``) ONLY when a hand item exists; every
  carrier; a deck that lost its record keeps them from its Title; the released 2.7.0 refuses it
  by name (derived from the released archive, below).

Words are typed here, never read off the module under test.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import io
import json
import re
import zipfile
import zlib
from typing import Any

import pytest
import test_lodestar_studio_schedule_controls as cc
from test_lodestar_lane_colours import _exports, _restore, _without_record

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.web import lodestar_actions as la
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web import lodestar_studio
from schedule_forensics.web import onepager_actions as oa
from schedule_forensics.web import onepager_common as oc
from schedule_forensics.web.onepager import onepager_deck, onepager_view
from schedule_forensics.web.onepager_compare import onepager_compare_deck

TODAY = dt.date(2026, 12, 20)
GEN = "LODESTAR"
MAX = 20 << 20
LEGEND = "Added by hand (dashed outline)"
NOTHING = "Nothing changed."


def timeline_doc(st: LodestarState) -> op.OnePagerDoc | None:
    """The Timeline as drawn — read through the module at call time, so this file imports on a
    tree without item 8 and each test there fails BY NAME (the red-first run)."""
    got: op.OnePagerDoc | None = oc.timeline_doc(st)
    return got


def act(st: LodestarState, verb: str, page: str = "timeline", /, **params: str) -> la.Outcome:
    return la.perform(st, st.history, verb, {"page": page, **params}, max_bytes=MAX)


def upload(
    st: LodestarState, name: str, data: bytes, page: str = "timeline", **fields: str
) -> la.Outcome:
    """A file dropped as the server hands it on: a schedule's XML read by the intake first."""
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


def example() -> LodestarState:
    st = LodestarState()
    act(st, "example")
    return st


def add(st: LodestarState, **params: str) -> la.Outcome:
    base = {"name": "By hand", "kind": "milestone", "start": "2026-05-01", "newlane": "Added lane"}
    return act(st, "manual", **{**base, **params})


def hand_keys(st: LodestarState) -> list[str]:
    doc = timeline_doc(st)
    return [it.key for it in doc.items if it.manual] if doc is not None else []


def drawn(st: LodestarState) -> list[op.Placed]:
    deck = onepager_deck(st, TODAY)
    assert deck is not None
    return [p for page in deck.pages for p in page.items]


def legend(st: LodestarState) -> list[str]:
    deck = onepager_deck(st, TODAY)
    assert deck is not None
    return [e.label for page in deck.pages for e in page.legend if e.kind == "manual"]


def schedule_timeline(*, second: bool = False) -> LodestarState:
    """A Timeline of one schedule, its fields chosen — and, with ``second``, a second one added."""
    st = LodestarState()
    upload(st, "March.xml", cc.PRIOR_XML)
    act(st, "mapping", lane=cc.LANE, include=cc.FLAG)
    if second:
        upload(st, "April.xml", cc.CURRENT_XML, add="1")
        assert ls.holds_parts(st)
    return st


# ── storage: kept apart, so no action but Clear and a new list loses them ───────────────────


def _every_action(st: LodestarState) -> list[tuple[str, bool]]:
    """Every action of :data:`~.lodestar_actions.ACTIONS`, and undo / redo, on a Timeline of two
    schedules holding one hand item — ``(what, whether the hand item must still be drawn)``. The
    clearers are the page's Clear and a list loaded REPLACING the list (the example's)."""
    out: list[tuple[str, bool]] = []
    did: set[str] = set()

    def run(verb: str, keeps: bool, outcome: la.Outcome | str | None) -> None:
        did.add(verb)
        out.append((verb, keeps))
        assert (m := hand_keys(st)) == (["m1"] if keeps else []), (verb, outcome, m)

    keys = [it.key for it in timeline_doc(st).items]
    run("links", True, act(st, "links", action="add", pred=keys[0], succ="m1", kind="FS"))
    run("title", True, act(st, "title", title="Renamed"))
    run("window", True, act(st, "window", start="2026-01-01", end="2027-12-31"))
    run("today", True, act(st, "today", today="2026-03-20"))
    run("marking", True, act(st, "marking", marking="unclassified"))
    run("colours", True, act(st, "colours", lane1="Added lane", colour1="Rose"))
    run("grounds", True, act(st, "grounds", lane1="Added lane", ground1="Grey"))  # 2.8.1
    run("manual", True, act(st, "manual", action="mark", mark="off"))
    # the schedules' own actions: each RE-DERIVES the document — the premise P2 fell on
    run("mapping", True, act(st, "mapping", lane=cc.LANE, include=cc.FLAG, add=cc.PHASE))
    run("target", True, act(st, "target", target="4"))
    run("slack", True, act(st, "slack", show="on"))
    run("push", True, act(st, "push", "compare", push="on"))  # LODESTAR 2.8.1, Compare's switch
    run("timescale", True, act(st, "timescale", row3="quarters:short"))  # LODESTAR 2.10
    run("percent", True, act(st, "percent", percent="off"))  # ...and its other verb
    run("upload", True, upload(st, "May.xml", cc.CURRENT_XML, add="1"))
    run("parts", True, act(st, "parts", action="remove", part="2"))
    run("upload", True, upload(st, "risks.xlsx", cc.PRIOR_XML, kind="risks"))
    run("risks", True, act(st, "risks", action="clear"))
    run("swap", True, act(st, "swap"))
    exported = _exports(st)["pptx"]
    before = (ls.holds_parts(st), len(timeline_doc(st).items))
    assert before[0], "the walk restores a Timeline of SEVERAL schedules"
    run("upload", True, _restore(exported, "pptx", st)[1])  # its record holds the hand item
    # ... and the WHOLE Timeline: both schedules and every item (V-A190-2; MUTANT M16, the raw
    # format read where the base is meant, drops a schedule here — the hand keys alone survive it)
    assert (ls.holds_parts(st), len(timeline_doc(st).items)) == before
    run("undo", True, st.history.undo(st))
    run("redo", True, st.history.redo(st))
    run("clear", False, act(st, "clear"))
    run("undo", True, st.history.undo(st))
    run("example", False, act(st, "example"))  # a list REPLACING the list
    run("undo", True, st.history.undo(st))
    run("redo", False, st.history.redo(st))
    assert did == set(la.ACTIONS) | {"undo", "redo"}, sorted(
        did ^ (set(la.ACTIONS) | {"undo", "redo"})
    )
    return out


def test_a_hand_item_survives_every_action_but_clear_and_a_new_list() -> None:
    """One hand item on a Timeline of two schedules, then EVERY action and undo / redo: it is
    drawn after each, but after the page's Clear and a new list replacing the list — and undo
    brings it back from those. (Red-first: on the version that stores the item INSIDE
    ``st.onepager`` — the design P2 refuted — the re-map drops it, and this is red at
    ``mapping``.)"""
    st = schedule_timeline(second=True)
    assert add(st, start="2026-03-04").label == "Item added by hand"
    assert hand_keys(st) == ["m1"]
    walked = _every_action(st)
    assert [w for w, keeps in walked if not keeps] == ["clear", "example", "redo"]


def test_a_new_list_on_an_empty_slot_keeps_a_timeline_of_hand_items_alone() -> None:
    """A Timeline of hand items alone draws them (its own document, ``hand``); a list dropped on
    its EMPTY slot replaces no list, so they stay — drawn after the list's items."""
    st = LodestarState()
    add(st, name="Alone", newlane="Only lane")
    doc = timeline_doc(st)
    assert st.onepager is None and doc is not None and doc.derived == "hand"
    assert [p.name for p in drawn(st)] == ["Alone"]
    act(st, "example")
    assert hand_keys(st) == ["m1"]
    lanes = [ln.name for ln in onepager_deck(st, TODAY).pages[0].lanes]
    assert lanes == ["Flight Manifests", "Dallas", "Crew Life", "Only lane"]


# ── identity ──────────────────────────────────────────────────────────────────────────────────


def test_hand_keys_are_a_namespace_no_list_schedule_or_part_key_takes() -> None:
    """``m{n}``: a list's and a schedule's keys are 16 lowercase hex digits and a part's
    ``s{n}.`` and such a key — ``m`` is no hex digit, so no key of a file is ever ``m{n}``.
    Shown on the population: the example list, a schedule, and a Timeline of two."""
    hexkey = re.compile(r"(?:s[1-9][0-9]*\.)?[0-9a-f]{16}")
    for st in (example(), schedule_timeline(), schedule_timeline(second=True)):
        keys = [it.key for it in st.onepager.items]
        assert keys and all(hexkey.fullmatch(k) for k in keys), keys
        assert not any(op.HAND_KEY_RE.fullmatch(k) for k in keys)
        for n in (1, 2, 3):
            add(st, name=f"Hand {n}")
        assert hand_keys(st) == ["m1", "m2", "m3"]
        assert set(hand_keys(st)).isdisjoint(keys)
    # a removed item's key is never taken while a higher one is held; its links go with it
    st = example()
    add(st, name="One")
    add(st, name="Two")
    act(st, "links", action="add", pred=st.onepager.items[0].key, succ="m1", kind="FS")
    act(st, "manual", action="remove", key="m1")
    assert hand_keys(st) == ["m2"] and st.onepager_links == ()
    add(st, name="Three")
    assert hand_keys(st) == ["m2", "m3"]


def test_a_link_to_a_schedule_task_is_never_re_bound_onto_a_hand_item() -> None:
    """A link made to a task of the SECOND schedule; a hand item with that task's very swimlane,
    name and dates; the second schedule removed. The task is gone, so the link's end is named as
    gone — it is NOT re-bound by identity onto the hand item (V-A190-7, lead ruling R-A190-2: an
    identity re-bind never targets a hand item; the plan: a hand item is never paired with a
    schedule task). Measured on the frozen tree: the end moved to ``m1``."""
    st = schedule_timeline(second=True)
    doc = timeline_doc(st)
    idents = [(it.lane, it.name, it.start, it.finish) for it in doc.items]
    task = next(
        it
        for it in doc.items
        if it.key.startswith("s2.") and idents.count((it.lane, it.name, it.start, it.finish)) == 1
    )
    pred = next(it.key for it in doc.items if not it.key.startswith("s2."))
    act(st, "links", action="add", pred=pred, succ=task.key, kind="FS")
    assert [(ln.pred, ln.succ) for ln in st.onepager_links] == [(pred, task.key)]
    shape = {"kind": "milestone"} if task.start == task.finish else {"kind": "task"}
    got = add(
        st,
        name=task.name,
        lane=task.lane,
        newlane="",
        start=task.start.isoformat(),
        finish="" if task.start == task.finish else task.finish.isoformat(),
        **shape,
    )
    assert got.label == "Item added by hand", got.toast
    hand = st.onepager_manual[0]
    assert (hand.lane, hand.name, hand.start, hand.finish) == (
        task.lane,
        task.name,
        task.start,
        task.finish,
    )
    act(st, "parts", action="remove", part="2")
    assert not ls.holds_parts(st)
    assert [ln.succ for ln in st.onepager_links if ln.succ == "m1"] == []
    assert all(ln.succ == task.key for ln in st.onepager_links), st.onepager_links
    names, absent = oc_links_context(st)
    assert "m1" in names and task.key not in names
    # ... named as gone TRULY: the hand item is never paired by identity, so the reason counts
    # the schedule's items alone — "none with its dates" was false while it counted the hand
    # item, which HAS the task's dates (seen red: "now match 2 item(s), none with its dates")
    same = [
        it
        for it in timeline_doc(st).items
        if not it.manual and (it.lane, it.name.casefold()) == (task.lane, task.name.casefold())
    ]
    assert len(same) == 1 and all(it.start != task.start for it in same), same
    assert absent[task.key] == (
        "no longer matches one item — its swimlane and name now match 1 item(s), none with its "
        "dates; pick it again"
    )


def oc_links_context(st: LodestarState) -> tuple[dict[str, str], dict[str, str]]:
    from schedule_forensics.web import onepager as web_onepager

    got: tuple[dict[str, str], dict[str, str]] = web_onepager._link_context(st)
    return got


def test_rebind_never_targets_a_hand_key_and_never_re_binds_one_by_identity() -> None:
    """The rule itself, on :func:`~.onepager_links.rebind` (lead ruling R-A190-2 on V-A190-7):
    a schedule end whose key is gone is never re-bound onto a hand item (``m{n}``) carrying its
    identity, and a hand end whose key is gone is never re-bound by identity onto a list's item —
    each stays as it was, for the slide to name. A list's end still re-binds as it always did."""
    from schedule_forensics.reports.onepager_links import Link, rebind

    ident = ("engineering", "build", "2026-03-04", "2026-03-04")
    other = ("engineering", "design", "2026-03-02", "2026-03-02")
    onto_hand = rebind(
        [Link("aaaa", "gone", "FS", "", "", other, ident)], {"aaaa": other, "m1": ident}
    )
    assert [(ln.pred, ln.succ) for ln in onto_hand] == [("aaaa", "gone")]
    from_hand = rebind(
        [Link("aaaa", "m7", "FS", "", "", other, ident)], {"aaaa": other, "bbbb": ident}
    )
    assert [(ln.pred, ln.succ) for ln in from_hand] == [("aaaa", "m7")]
    plain = rebind(
        [Link("aaaa", "gone", "FS", "", "", other, ident)], {"aaaa": other, "bbbb": ident}
    )
    assert [(ln.pred, ln.succ) for ln in plain] == [("aaaa", "bbbb")]


def test_a_hand_item_has_no_unique_id_no_row_and_its_file_is_added_by_hand() -> None:
    """The Excel item table and the DATA drawer: its Unique-ID and row cells empty, its Schedule
    column "Added by hand"; every row of the list says what it said."""
    st = example()
    add(st, name="By hand", lane="Dallas", kind="task", start="2026-05-01", finish="2026-06-01")
    wb = oa.onepager_workbook(st, TODAY, TODAY, GEN)
    assert not isinstance(wb, str)
    items = wb.tables[0]
    head = list(items.headers)
    row = next(r for r in items.rows if r[1] == "By hand")
    assert row[head.index("Schedule")] == "Added by hand"
    assert row[head.index("Unique ID")] is None
    assert [r[head.index("Schedule")] for r in items.rows if r[1] != "By hand"] == [
        "example-list.xlsx"
    ] * 6
    drawer = lodestar_studio._data_drawer(
        st, lodestar_studio.page_model(st, "timeline", TODAY, TODAY)
    )
    tr = next(t for t in drawer.split("<tr>") if "By hand" in t)
    assert "<td>Added by hand</td>" in tr


def test_compare_draws_no_hand_item_and_refuses_one() -> None:
    """Timeline only (P4): the action refuses on Compare, and the Compare slide never draws one."""
    st = example()
    add(st)
    act(st, "example", "compare")
    got = act(st, "manual", "compare", name="X", kind="milestone", start="2026-05-01", newlane="L")
    assert got.label is None and got.toast.endswith(NOTHING) and "Timeline only" in got.toast
    deck = onepager_compare_deck(st, TODAY)
    assert deck is not None and all(p.name != "By hand" for pg in deck.pages for p in pg.items)
    rec = sp.build_payload(st, "compare", program=GEN)["lodestar"]
    assert "manual" not in rec and rec["format"] != 6


# ── the action ────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("params", "said"),
    [
        ({"name": "  "}, "Name the item."),
        ({"name": "x" * 121}, "An item's name is at most 120 characters."),
        ({"kind": "summary"}, "Say whether the item is a task or a milestone."),
        ({"start": ""}, "Give the start date."),
        ({"kind": "task", "finish": ""}, "Give the finish date"),
        ({"kind": "task", "finish": "2026-04-01"}, "The finish date is before the start date."),
        ({"finish": "2026-06-01"}, "A milestone falls on one date"),
        ({"start": "soon"}, "Start date “soon” not read."),
        (
            {"start": "9999-01-01"},
            "Not added: a slide draws dates from 0002-01-01 to 9998-12-31 only.",
        ),
        ({"newlane": "", "lane": ""}, "Choose a swimlane, or name a new one."),
        ({"newlane": "", "lane": "Nowhere"}, "The swimlane “Nowhere” is not on this slide."),
        ({"newlane": "y" * 121}, "A swimlane's name is at most 120 characters."),
        # a character outside XML 1.0's Char production — no slide, workbook or record can carry
        # it (V-A190-6, lead ruling R-A190-2): the PowerPoint and Excel parts were not well-formed
        # and U+FFFE raised in the PowerPoint writer (HTTP 500). Refused by name, typed here
        ({"name": "A\x01B"}, "An item's name holds a character no export can carry (U+0001)."),
        ({"name": "A\x0bB"}, "An item's name holds a character no export can carry (U+000B)."),
        ({"name": "A\x1fB"}, "An item's name holds a character no export can carry (U+001F)."),
        ({"name": "A\ufffeB"}, "An item's name holds a character no export can carry (U+FFFE)."),
        ({"name": "A\uffffB"}, "An item's name holds a character no export can carry (U+FFFF)."),
        ({"name": "A\ud800B"}, "An item's name holds a character no export can carry (U+D800)."),
        (
            {"newlane": "L\x01"},
            "A swimlane's name holds a character no export can carry (U+0001).",
        ),
        (
            {"newlane": "L\ufffe"},
            "A swimlane's name holds a character no export can carry (U+FFFE).",
        ),
        ({"action": "rename"}, "Say whether to add, remove or clear items added by hand"),
        ({"action": "remove", "key": "m9"}, "That item added by hand is not on the Timeline."),
        ({"action": "mark", "mark": "maybe"}, "Say whether to show the added-by-hand mark"),
    ],
)
def test_a_refused_hand_item_changes_nothing_and_says_why(
    params: dict[str, str], said: str
) -> None:
    st = example()
    add(st)
    before = (st.onepager_manual, st.onepager_manual_mark, st.history.labels())
    got = add(st, **params)
    assert got.label is None and got.toast.startswith(said) and got.toast.endswith(NOTHING)
    assert (st.onepager_manual, st.onepager_manual_mark, st.history.labels()) == before


XML_EDGES = (
    "A\tB",
    "A\nB",
    "A\rB",
    "A\ud7ffB",
    "A\ue000B",
    "A\ufffdB",
    "A\U0001f600B",
)


def test_with_the_mark_off_the_line_of_several_schedules_says_nothing_either() -> None:
    """The several-schedules line ("Sources: a + b") follows the switch as the one-file line does
    (R-A191-3; MUTANT RV5e: the switch ignored when two or more files are named)."""
    st = schedule_timeline(second=True)
    add(st, name="HANDZ", start="2026-03-04")
    assert "(1 added by hand)" in _slide_text(_exports(st)["pptx"])
    act(st, "manual", action="mark", mark="off")
    exports = _exports(st)
    line = lodestar_studio.source_line(st, "timeline", onepager_deck(st, TODAY), TODAY) or ""
    assert line.startswith("Sources: ") and "added by hand" not in line.lower()
    assert line in _slide_text(exports["pptx"])
    assert "added by hand" not in _slide_text(exports["pptx"]).lower()
    assert "added by hand" not in _pdf_ops(exports["pdf"]).lower()


def test_every_character_xml_carries_is_taken_and_every_export_stays_well_formed() -> None:
    """The edge of the Char production, from inside (V-A190-6): a tab, a line feed, a carriage
    return (R-A191-8: the JSON api can send them), the last character before
    the surrogates, the first after them, U+FFFD and a character past the BMP are each taken in
    a name and a new swimlane's name — and every XML part of the PowerPoint and the Excel export
    parses."""
    from xml.etree import ElementTree as ET

    st = example()
    for n, text in enumerate(XML_EDGES):
        got = add(st, name=text, newlane=f"Lane {n} {text}")
        assert got.label == "Item added by hand", (text, got.toast)
    exports = _exports(st)
    for kind in ("pptx", "xlsx"):
        with zipfile.ZipFile(io.BytesIO(exports[kind])) as z:
            for part in z.namelist():
                if part.endswith((".xml", ".rels")):
                    ET.fromstring(z.read(part))


def test_the_fifty_first_is_refused_and_clear_with_none_is_refused() -> None:
    st = example()
    for n in range(50):
        assert add(st, name=f"H{n}").label == "Item added by hand"
    got = add(st, name="One too many")
    assert got.label is None
    assert got.toast == "A Timeline holds at most 50 items added by hand. Nothing changed."
    assert len(st.onepager_manual) == 50
    assert act(st, "manual", action="clear").label == "Items added by hand cleared"
    none = act(st, "manual", action="clear")
    assert none.label is None and none.toast == "There is no item added by hand. Nothing changed."


def test_a_new_swimlane_lands_last_named_whole_and_a_drawn_one_is_joined_by_name() -> None:
    """A new swimlane is drawn after the list's (first-seen order), its name whole on the slide
    (DESIGN-SYSTEM §7c rule 1: never cut); a drawn swimlane chosen by name — any case — is joined,
    under the spelling the slide draws."""
    st = example()
    long = "A new swimlane whose name is long enough to need more than one line to stand whole"
    add(st, name="Far", newlane=long)
    add(st, name="Joined", lane="dallas", newlane="")
    lanes = onepager_deck(st, TODAY).pages[0].lanes
    assert [ln.name for ln in lanes][-1] == long
    assert " ".join(lanes[-1].lines).replace("- ", "-") == long or "".join(lanes[-1].lines).replace(
        " ", ""
    ) == long.replace(" ", "")
    assert st.onepager_manual[1].lane == "Dallas"
    assert len(lanes) == 4


def test_undo_and_redo_cover_the_hand_items_and_their_mark() -> None:
    st = example()
    add(st)
    act(st, "manual", action="mark", mark="off")
    assert st.history.labels()[:2] == ["Added-by-hand mark hidden", "Item added by hand"]
    st.history.undo(st)
    assert st.onepager_manual_mark is True and hand_keys(st) == ["m1"]
    st.history.undo(st)
    assert hand_keys(st) == []
    st.history.redo(st)
    st.history.redo(st)
    assert hand_keys(st) == ["m1"] and st.onepager_manual_mark is False


# ── the mark ──────────────────────────────────────────────────────────────────────────────────


def _pptx_xml(data: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return "".join(
            z.read(n).decode("utf-8") for n in z.namelist() if n.startswith("ppt/slides/slide")
        )


def _shape(xml: str, name: str) -> str:
    found = re.findall(
        r"<p:sp>(?:(?!</p:sp>).)*?name=\"" + re.escape(name) + r"\".*?</p:sp>", xml, re.S
    )
    assert len(found) == 1, (name, len(found))
    return found[0]


#: The PDF's dash for the mark: the slide's ``dash`` preset, four on and three off, scaled by the
#: outline's 0.75 pt (typed here).
HAND_PDF_DASH = "[3 2.25] 0 d"


def _pdf_ops(data: bytes) -> str:
    """Every content stream of the PDF, inflated by the test — not by the module under test."""
    out = []
    for m in re.finditer(rb"/Filter /FlateDecode /Length (\d+) >>\nstream\n", data):
        with contextlib.suppress(zlib.error):
            out.append(zlib.decompress(data[m.end() : m.end() + int(m.group(1))]))
    return b"".join(out).decode("latin-1")


def _pdf_shape(ops: str, name: str) -> str:
    """The operators painted under one shape's marker (the writer's ``% name`` comment)."""
    at = ops.index(f"% {name}\n")
    end = ops.find("\n% ", at + 1)
    return ops[at : end if end > 0 else None]


def test_the_mark_is_a_dashed_outline_and_one_legend_entry_in_every_painter() -> None:
    """With the mark on: the layout says ``dashed`` on each hand item and no other, ONE legend
    entry; the PowerPoint outlines each hand shape with the ``dash`` preset (and no other item
    shape), its legend draws the entry; the PDF strokes a dashed outline. Off: no dash, no
    entry — and the record and alt text still mark them. (MUTANT "mark painted when off".)"""
    st = example()
    add(st, name="Hand ms", lane="Dallas")
    add(st, name="Hand bar", kind="task", start="2026-05-01", finish="2026-06-15", newlane="Extra")
    marked = {p.name: (p.manual, p.dashed) for p in drawn(st)}
    assert {n for n, (m, d) in marked.items() if d} == {"Hand ms", "Hand bar"}
    assert {n for n, (m, d) in marked.items() if m} == {"Hand ms", "Hand bar"}
    assert legend(st) == [LEGEND]
    xml = _pptx_xml(_exports(st)["pptx"])
    for shape in ("Milestone: Hand ms", "Activity: Hand bar"):
        assert '<a:prstDash val="dash"/>' in _shape(xml, shape), shape
    for p in drawn(st):
        if not p.manual:
            kind = "Milestone" if p.milestone else "Activity"
            assert "prstDash" not in _shape(xml, f"{kind}: {p.name}"), p.name
    assert '<a:prstDash val="dash"/>' in _shape(xml, "Legend: hand")
    assert LEGEND in xml
    ops = _pdf_ops(_exports(st)["pdf"])
    for shape in ("Milestone: Hand ms", "Activity: Hand bar", "Legend: hand"):
        assert HAND_PDF_DASH in _pdf_shape(ops, shape), shape
    assert ops.count(HAND_PDF_DASH) == 3
    # OFF: drawn as any other item — no dash, no legend entry — the alt text and record still say
    act(st, "manual", action="mark", mark="off")
    assert all(not p.dashed for p in drawn(st)) and legend(st) == []
    assert {p.name for p in drawn(st) if p.manual} == {"Hand ms", "Hand bar"}
    exports = _exports(st)
    xml = _pptx_xml(exports["pptx"])
    assert 'prstDash val="dash"' not in _shape(xml, "Activity: Hand bar")
    assert LEGEND not in xml and "Legend: hand" not in xml
    assert HAND_PDF_DASH not in _pdf_ops(exports["pdf"])
    assert '\\"manual\\": true' in xml or "&quot;manual&quot;: true" in xml
    rec = sp.build_payload(st, "timeline", program=GEN)["lodestar"]
    assert rec["manual_mark"] is False and all(e["manual"] is True for e in rec["manual"])


def _slide_text(data: bytes) -> str:
    return "".join(re.findall(r"<a:t>([^<]*)</a:t>", _pptx_xml(data)))


def test_with_the_mark_off_the_source_line_says_no_added_by_hand() -> None:
    """The SOURCE LINE says "(N added by hand)" while the mark is ON only (lead ruling R-A190-2
    on V-A190-5; operator answer 3: the switch governs what the export SHOWS) — on the studio's
    printed slide, the PowerPoint and the PDF. With it OFF the line counts the item among the
    items and says nothing more; the record, the DATA drawer and Excel still mark it."""
    st = example()
    add(st, name="HANDZ", newlane="Z")
    on = "7 items (1 added by hand)"
    exports = _exports(st)
    assert on in _slide_text(exports["pptx"])
    assert "7 items \\(1 added by hand\\) \\267 generated" in _pdf_ops(exports["pdf"])
    assert on in (
        lodestar_studio.source_line(st, "timeline", onepager_deck(st, TODAY), TODAY) or ""
    )
    act(st, "manual", action="mark", mark="off")
    exports = _exports(st)
    line = lodestar_studio.source_line(st, "timeline", onepager_deck(st, TODAY), TODAY)
    assert (
        line == f"Source: example-list.xlsx · 7 items · generated {TODAY.isoformat()} by LODESTAR"
    )
    assert "added by hand" not in _slide_text(exports["pptx"]).lower()
    assert "7 items · generated" in _slide_text(exports["pptx"])
    assert "added by hand" not in _pdf_ops(exports["pdf"]).lower()
    assert "(Source: example-list.xlsx \\267 7 items \\267 generated" in _pdf_ops(exports["pdf"])
    # what still marks the item with the mark off: the record, the DATA drawer and Excel
    rec = sp.build_payload(st, "timeline", program=GEN)["lodestar"]
    assert rec["manual_mark"] is False and [e["manual"] for e in rec["manual"]] == [True]
    wb = oa.onepager_workbook(st, TODAY, TODAY, GEN)
    assert not isinstance(wb, str)
    head = list(wb.tables[0].headers)
    row = next(r for r in wb.tables[0].rows if r[1] == "HANDZ")
    assert row[head.index("Schedule")] == "Added by hand"
    drawer = lodestar_studio._data_drawer(
        st, lodestar_studio.page_model(st, "timeline", TODAY, TODAY)
    )
    assert "<td>Added by hand</td>" in next(t for t in drawer.split("<tr>") if "HANDZ" in t)
    # the words the switch's pane and toast say stay true of what it does
    toast = act(st, "manual", action="mark", mark="on").toast
    assert toast.startswith("The added-by-hand mark is shown on the slide, the PowerPoint and the")
    toast = act(st, "manual", action="mark", mark="off").toast
    assert toast.startswith("The added-by-hand mark is hidden on the slide, the PowerPoint and")


def test_a_layout_without_a_hand_item_writes_no_new_key() -> None:
    """P11 for the layout: ``manual`` / ``dashed`` are written only where set — a slide without a
    hand item is the JSON it always was; a hand item's carries both."""
    st = example()
    plain = op.layout_json(onepager_deck(st, TODAY).pages[0])
    assert all("manual" not in p and "dashed" not in p for p in plain["items"])
    add(st)
    marked = op.layout_json(onepager_deck(st, TODAY).pages[0])
    hand = [p for p in marked["items"] if p.get("manual")]
    assert len(hand) == 1 and hand[0]["dashed"] is True
    assert all("manual" not in p for p in marked["items"] if p is not hand[0])


# ── the record (format 6) ─────────────────────────────────────────────────────────────────────


def test_format_6_is_written_exactly_when_a_hand_item_exists() -> None:
    st = example()
    plain = sp.build_payload(st, "timeline", program=GEN)["lodestar"]
    assert plain["format"] == 2 and "manual" not in plain and "base" not in plain
    add(st)
    rec = sp.build_payload(st, "timeline", program=GEN)["lodestar"]
    assert (rec["format"], rec["base"], rec["manual_mark"]) == (6, 2, True)
    assert rec["manual"] == [
        {
            "key": "m1",
            "lane": "Added lane",
            "name": "By hand",
            "shape": "milestone",
            "start": "2026-05-01",
            "finish": "2026-05-01",
            "manual": True,
        }
    ]
    # never a row of the list: the list's rows are the file's
    assert len(rec["lists"]["list"]["rows"]) == len(plain["lists"]["list"]["rows"])
    act(st, "manual", action="clear")
    assert sp.build_payload(st, "timeline", program=GEN) == {"lodestar": plain}


@pytest.mark.parametrize("kind", ["pptx", "pdf", "xlsx"])
@pytest.mark.parametrize("which", ["list", "schedule", "alone"])
def test_hand_items_round_trip_on_every_carrier(kind: str, which: str) -> None:
    """Every carrier brings back every hand item with its flag, its key and the mark's switch —
    on a list, on a schedule, and on a Timeline of hand items alone (no list slot at all); the
    links to them come back too."""
    st = {"list": example, "schedule": schedule_timeline, "alone": LodestarState}[which]()
    add(st, name="Hand bar", kind="task", start="2026-03-02", finish="2026-03-20", newlane="Extra")
    add(st, name="Hand ms", start="2026-03-10", newlane="Extra")
    act(st, "links", action="add", pred="m1", succ="m2", kind="FS")
    act(st, "manual", action="mark", mark="off")
    back, got = _restore(_exports(st)[kind], kind)
    assert got.label is not None, got.toast
    assert back.onepager_manual == st.onepager_manual
    assert back.onepager_manual_mark is False
    assert [(ln.pred, ln.succ) for ln in back.onepager_links] == [("m1", "m2")]
    assert (back.onepager is None) == (which == "alone")
    assert "Added by hand: 2 item(s), each marked so." in got.toast


@pytest.mark.parametrize("kind", ["pptx", "pdf", "xlsx"])
@pytest.mark.parametrize("extra", ["colour", "hand"])
def test_a_format_6_record_on_a_timeline_of_several_schedules_round_trips_whole(
    kind: str, extra: str
) -> None:
    """A format-6 record whose BASE is 5 — a Timeline of two schedules with a swimlane colour
    chosen, or with one item added by hand — comes back on every carrier with BOTH schedules held
    and every item drawn (V-A190-2). The lists' rules are decided by the base, never the raw
    format: MUTANT M16 (``restore_payload`` reading ``rec["format"]``) restores one schedule's
    items alone, the label still saying the slide came back."""
    st = schedule_timeline(second=True)
    if extra == "colour":
        lane = onepager_deck(st, TODAY).pages[0].lanes[0].name
        assert act(st, "colours", lane1=lane, colour1="Rose").label is not None
    else:
        assert add(st, start="2026-03-04").label == "Item added by hand"
    rec = sp.build_payload(st, "timeline", program=GEN)["lodestar"]
    assert (rec["format"], rec["base"]) == (6, 5)
    want = [(it.key, it.name) for it in timeline_doc(st).items]
    assert len({k for k, _n in want if not op.HAND_KEY_RE.fullmatch(k)}) > 2
    back, got = _restore(_exports(st)[kind], kind)
    assert got.label is not None, got.toast
    assert ls.holds_parts(back) and len(back.onepager_parts) == 2
    assert [(it.key, it.name) for it in timeline_doc(back).items] == want
    assert back.onepager_manual == st.onepager_manual
    assert back.onepager_lane_colours == st.onepager_lane_colours


@pytest.mark.parametrize("extra", ["colour", "hand"])
def test_a_deck_of_several_schedules_that_lost_its_record_keeps_its_colour_and_hand_item(
    extra: str,
) -> None:
    """The record-stripped twin (R-A191-2): what a deck's TITLE says of a Timeline of two schedules
    is decided by the record's base too. Its shapes rebuild ONE list named by both files, every
    schedule item drawn, and the colour or the hand item comes back from the Title. MUTANT M18
    (``onepager_actions._record`` reading ``rec["format"]``): nothing is restored at all."""
    st = schedule_timeline(second=True)
    if extra == "colour":
        lane = onepager_deck(st, TODAY).pages[0].lanes[0].name
        act(st, "colours", lane1=lane, colour1="Rose")
    else:
        add(st, start="2026-03-04")
    back, got = _restore(_without_record(_exports(st)["pptx"]), "pptx")
    assert got.label is not None, got.toast
    assert back.onepager is not None and back.onepager.source == st.onepager.source
    assert sorted(it.name for it in back.onepager.items) == sorted(
        it.name for it in st.onepager.items
    )
    assert back.onepager_manual == st.onepager_manual
    assert back.onepager_lane_colours == st.onepager_lane_colours


@pytest.mark.parametrize("extra", ["none", "hand"])
def test_a_record_of_several_schedules_over_the_cap_is_refused_at_export(
    extra: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The base-5 twin of the over-cap tests in ``test_session_payload_schedule.py`` (R-A191-7): a
    Timeline of two schedules, plain or with a hand item, is held to the record's cap at export.
    The cap is lowered under this record rather than the record grown over 8 MB. (MUTANT M15b:
    only format 4 held to the cap.)"""
    st = schedule_timeline(second=True)
    if extra == "hand":
        add(st, start="2026-03-04")
    payload = sp.build_payload(st, "timeline", program=GEN)
    rec = payload["lodestar"]
    assert (rec["format"], rec.get("base")) == ((5, None) if extra == "none" else (6, 5))
    assert sp.export_refusal(payload) == ""
    monkeypatch.setattr(sp, "MAX_PAYLOAD_BYTES", len(sp.payload_bytes(payload)) - 1)
    assert sp.export_refusal(payload).startswith("the slide's record is ")


def test_the_excel_carriers_hand_sheet_is_seven_columns_and_the_mark_a_setting() -> None:
    st = example()
    add(st)
    tables = {t.title: t for t in sp.payload_tables(sp.build_payload(st, "timeline", program=GEN))}
    sheet = tables["Hand items (restore)"]
    assert sheet.headers == ("Key", "Swimlane", "Item", "Type", "Start", "Finish", "Added by hand")
    assert sheet.rows == (
        ("m1", "Added lane", "By hand", "milestone", "2026-05-01", "2026-05-01", "yes"),
    )
    assert ("added-by-hand mark", "on") in tables["LODESTAR"].rows


def test_a_deck_that_lost_its_record_keeps_its_hand_items_from_the_title() -> None:
    """Every hand item — one OFF the slide too (outside the date window) — comes back from the
    deck's Title, flagged; no hand shape becomes a row of the list."""
    st = example()
    add(st, name="On slide", lane="Dallas")
    add(st, name="Off slide", start="2031-01-01")
    act(st, "window", start="2026-01-01", end="2027-12-31")
    back, got = _restore(_without_record(_exports(st)["pptx"]), "pptx")
    assert got.label is not None, got.toast
    assert back.onepager_manual == st.onepager_manual
    assert [it.name for it in back.onepager.items if it.name in ("On slide", "Off slide")] == []
    assert all(not it.manual for it in back.onepager.items)


#: What the RELEASED LODESTAR 2.7.0 says to a hand-items export, on each carrier — derived on
#: 2026-12-20 by running the released archive (``git show 027bfdc4:lodestar/LODESTAR.pyz``, sha256
#: 3da391256b24ccef…) under ``python -I``, the archive first on ``sys.path`` (VERSION 2.7.0,
#: FORMATS (1, 2, 4, 5)), on this tree's three exports of the example list with one milestone
#: added by hand: no label, this sentence, nothing put on the Timeline. And on the same deck with
#: its record stripped, 2.7.0 restores the six rows of the list and NOT the hand item (its shape's
#: alt text is kind ``manual``, never ``item``): lost, never laundered into a row of the list.
REFUSED_BY_2_7_0 = {
    kind: (
        f"Nothing restored from export.{kind}: the record is format 6; this program reads "
        "formats 1, 2, 4 and 5."
    )
    for kind in ("pptx", "pdf", "xlsx")
}


@pytest.mark.parametrize("kind", ["pptx", "pdf", "xlsx"])
def test_lodestar_2_7_refuses_a_hand_items_record_by_name(
    kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A SIMULATION of 2.7's reader: THIS tree's reader with 2.7's :data:`~.session_payload.
    FORMATS` (1, 2, 4, 5) set in their place — it cannot see any behaviour of the released 2.7.0
    itself. The witness of what 2.7.0 says is the recorded run of the released archive (the
    comment on :data:`REFUSED_BY_2_7_0`, re-run by the verifier V-A190-8 on the 2.7.0 tree: the
    same sentence on all three carriers); this pins that 2.8 still speaks the sentence 2.7.0
    was measured to speak."""
    st = example()
    add(st, lane="Dallas")
    data = _exports(st)[kind]
    monkeypatch.setattr(sp, "FORMATS", (1, 2, 4, 5))
    back, got = _restore(data, kind)
    assert got.label is None and got.toast == REFUSED_BY_2_7_0[kind]
    assert back.onepager is None and back.onepager_manual == ()


def test_a_hand_shapes_alt_text_is_never_an_item_shape() -> None:
    """The alt text of a hand shape says ``kind: manual`` and ``manual: true`` — so the deck
    fallback, this program's and 2.7.0's, never rebuilds it as a row of the list."""
    st = example()
    add(st, name="Hand ms", lane="Dallas")
    xml = _pptx_xml(_exports(st)["pptx"])
    descr = re.search(r'name="Milestone: Hand ms" descr="LODESTAR item: ([^"]*)"', xml)
    assert descr is not None
    facts = json.loads(descr.group(1).replace("&quot;", '"'))
    assert facts["kind"] == "manual" and facts["manual"] is True
    others = re.findall(r'descr="LODESTAR item: ([^"]*)"', xml)
    assert sum("manual" in o for o in others) == 1


def test_with_the_mark_off_a_hand_shapes_alt_text_still_says_manual_and_never_becomes_a_row() -> (
    None
):
    """The mark-OFF twin of the two tests above (verifier V-A190-1): the mark governs what the
    slide SHOWS, never what a hand shape's alt text says. With the mark off the shape is drawn
    without its dash, yet its alt text still says ``kind: manual`` and ``manual: true`` — the one
    field the deck fallback's filter reads — so a deck that lost its record gives the hand item
    back as a hand item, from the Title, and NEVER as a row of the list. (MUTANT M1: ``kind`` /
    ``manual`` written only when the shape is dashed — the list then restores 7 rows.)"""
    st = example()
    add(st, name="HANDX", lane="Dallas", newlane="")
    act(st, "manual", action="mark", mark="off")
    assert [p.dashed for p in drawn(st) if p.manual] == [False]
    deck = _exports(st)["pptx"]
    xml = _pptx_xml(deck)
    descr = re.search(r'name="Milestone: HANDX" descr="LODESTAR item: ([^"]*)"', xml)
    assert descr is not None
    facts = json.loads(descr.group(1).replace("&quot;", '"'))
    assert facts["kind"] == "manual" and facts["manual"] is True, facts
    back, got = _restore(_without_record(deck), "pptx")
    assert got.label is not None, got.toast
    assert back.onepager is not None
    assert [it.name for it in back.onepager.items if it.name == "HANDX"] == []
    assert len(back.onepager.items) == len(st.onepager.items) == 6
    assert all(not it.manual for it in back.onepager.items)
    assert [(h.key, h.name, h.lane) for h in back.onepager_manual] == [("m1", "HANDX", "Dallas")]
    assert back.onepager_manual_mark is False


def _hand_rec(change: str) -> dict[str, Any]:
    st = example()
    add(st)
    rec = sp.build_payload(st, "timeline", program=GEN)["lodestar"]
    entry = rec["manual"][0]
    if change == "on format 2":
        rec["format"] = 2
        del rec["base"]
    elif change == "not flagged":
        entry["manual"] = False
    elif change == "bad key":
        entry["key"] = "x1"
    elif change == "key twice":
        rec["manual"].append(dict(entry))
    elif change == "blank name":
        entry["name"] = " "
    elif change == "shape":
        entry["shape"] = "summary"
    elif change == "two-day milestone":
        entry["finish"] = "2026-05-02"
    elif change == "no mark":
        del rec["manual_mark"]
    elif change == "fifty-one":
        rec["manual"] = [{**entry, "key": f"m{n}"} for n in range(1, 52)]
    elif change == "extra field":
        entry["uid"] = "7"
    elif change == "on compare":
        rec["page"] = "compare"
    elif change == "empty":
        rec["manual"] = []
    elif change == "date not text":
        entry["start"] = 20260501
    elif change.startswith("name U+"):
        entry["name"] = f"A{chr(int(change[7:], 16))}B"
    elif change.startswith("lane U+"):
        entry["lane"] = f"A{chr(int(change[7:], 16))}B"
    return rec


@pytest.mark.parametrize(
    ("change", "said"),
    [
        ("on format 2", "the record is format 2 but carries items added by hand"),
        ("not flagged", "an item in the record's hand items is not marked as added by hand"),
        ("bad key", "the record's items added by hand are not keyed m1, m2"),
        ("key twice", "the record's items added by hand are not keyed m1, m2"),
        ("blank name", "an item added by hand in the record has no name"),
        ("shape", "an item added by hand in the record is neither task nor milestone"),
        ("two-day milestone", "an item added by hand in the record finishes before it starts"),
        ("no mark", "the record's added-by-hand mark is neither on nor off"),
        ("fifty-one", "the record carries more than 50 items added by hand"),
        ("extra field", "an item added by hand in the record is not one"),
        ("on compare", "the record adds items by hand to a Compare slide"),
        ("empty", "the record's items added by hand are an empty list"),
        ("date not text", "an item added by hand in the record carries a date that is no date"),
        # the restore door's twin of V-A190-6 (lead A191's Fable re-verify): a crafted record's JSON
        # escapes carry what the form refuses — U+D800 left every page and export answering 500
        *(
            (f"{field} U+{code}", f"an item added by hand in the record {said} (U+{code})")
            for code in ("0001", "001F", "FFFE", "D800")
            for field, said in (
                ("name", "has a name no export can carry"),
                ("lane", "has a swimlane name no export can carry"),
            )
        ),
    ],
)
def test_a_hand_items_record_no_export_writes_is_refused_by_name(change: str, said: str) -> None:
    rec = _hand_rec(change)
    with pytest.raises(sp.PayloadError) as err:
        sp.check_format(rec)
    assert str(err.value).startswith(said), str(err.value)


def test_a_hand_item_outside_the_window_is_said_once_to_be_added_by_hand() -> None:
    """The sentence naming a hand item the date window leaves off says "added by hand" ONCE: a hand
    item has no file to name beside it (seen on the example list: "(5/1/31, added by hand, Added by
    hand)" — on the page's notes and the Excel export's Notes)."""
    st = example()
    add(st, name="HANDZ", newlane="Z", start="2031-05-01")
    act(st, "window", start="2026-01-01", end="2027-12-31")
    _doc, omitted = onepager_view(st)
    assert [o for o in omitted if "HANDZ" in o] == ["Z · HANDZ (5/1/31, added by hand)"]


# ── the rail ──────────────────────────────────────────────────────────────────────────────────


def test_the_rail_offers_plain_forms_on_the_timeline_only() -> None:
    """The "Added by hand" section: a plain form posting to ``/onepager/manual`` (name ≤ 120,
    task or milestone, two dates, a drawn swimlane or a new one), each hand item with its own
    remove, "Remove all", and the mark's switch — on the Timeline, even an empty one; none on
    Compare."""
    st = LodestarState()
    empty = lodestar_studio.bar_region(  # PAGE RE-HOMED (item 12): a pane. Was: rail_region
        st, lodestar_studio.page_model(st, "timeline", TODAY, TODAY), st.history
    )
    assert '<form action="/onepager/manual" method=post class=ls-form id=lsManual>' in empty
    st = example()
    add(st, lane="Dallas")
    rail = lodestar_studio.bar_region(  # PAGE RE-HOMED (item 12): a pane. Was: rail_region
        st, lodestar_studio.page_model(st, "timeline", TODAY, TODAY), st.history
    )
    hand = re.search(r"<section class=ls-sec id=lsHand>.*?</section>", rail, re.S)
    assert hand is not None
    body = hand.group(0)
    for needle in (
        'name="name"',
        "maxlength=120",
        '<option value="task" selected>Task</option>',
        '<option value="milestone">Milestone</option>',
        'name="start"',
        'name="finish"',
        '<option value="Dallas">Dallas</option>',
        'name="newlane"',
        "name=action value=remove><input type=hidden name=key value=m1>",
        "name=action value=clear",
        "name=mark value=off",
    ):
        assert needle in body, needle
    act(st, "example", "compare")
    pair = lodestar_studio.bar_region(  # PAGE RE-HOMED (item 12): a pane. Was: rail_region
        st, lodestar_studio.page_model(st, "compare", TODAY, TODAY), st.history
    )
    assert "lsHand" not in pair and "/manual" not in pair
