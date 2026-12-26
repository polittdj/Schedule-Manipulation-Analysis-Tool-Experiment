"""The decks a chosen timeline (LODESTAR 2.10) is read back from: real sessions, each a slide or a
deck with a choice laid on it. Shared by the exports' tests and the painted page's."""

from __future__ import annotations

import datetime as dt
import gzip
import re
from collections.abc import Callable
from functools import cache
from pathlib import Path
from typing import Any

import test_lodestar_hand_items as hand
import test_lodestar_record_pieces as rp

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.web import lodestar_actions as la
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web.onepager import onepager_deck
from schedule_forensics.web.onepager_compare import onepager_compare_deck

GOLDEN = Path(__file__).resolve().parents[1] / "fixtures" / "golden"
TODAY = dt.date(2026, 12, 20)
#: The operator's own first list of 2026-12-22, by Unique ID: 18 tasks of the Large Test File, in a
#: swimlane field Text4 and an include flag Flag13 that the committed conversion does not carry.
OPERATORS_18 = (6997, 6533, 6532, 6534, 6535, 6530, 6531, 5542, 5541, 5540, 5543, 6998, 5571)
OPERATORS_18 += (5738, 5739, 6446, 6528, 5570)
TEXT4, FLAG13 = "188743740", "188743974"


@cache
def _operators(name: str) -> bytes:
    """A committed conversion with the operator's two fields on those 18 tasks."""
    xml = gzip.decompress((GOLDEN / f"{name}.mspdi.xml.gz").read_bytes()).decode("utf-8")
    assert TEXT4 not in xml and FLAG13 not in xml
    named = "".join(
        f"<ExtendedAttribute><FieldID>{fid}</FieldID><FieldName>{word}</FieldName>"
        "</ExtendedAttribute>"
        for fid, word in ((TEXT4, "Text4"), (FLAG13, "Flag13"))
    )
    xml = xml.replace("</ExtendedAttributes>", f"{named}</ExtendedAttributes>", 1)

    def mark(m: re.Match[str]) -> str:
        task = m.group(0)
        uid = re.search(r"<UID>(\d+)</UID>", task)
        if uid is None or int(uid.group(1)) not in OPERATORS_18:
            return task
        add = "".join(
            f"<ExtendedAttribute><FieldID>{fid}</FieldID><Value>{v}</Value></ExtendedAttribute>"
            for fid, v in ((TEXT4, "TEST"), (FLAG13, "1"))
        )
        end = task.rfind("</ExtendedAttribute>")
        at = end + len("</ExtendedAttribute>") if end > 0 else task.find("<Baseline>")
        return task[:at] + add + task[at:] if at > 0 else task

    return re.sub(r"<Task>.*?</Task>", mark, xml, flags=re.S).encode("utf-8")


@cache
def _read(name: str) -> tuple[sr.Schedule, str]:
    data = _operators(name)
    return sr.read_mspdi(data, f"{name.split('/')[1]}.xml"), ls.digest(data)


def _drop(st: LodestarState, name: str, page: str = "timeline", **slot: str) -> None:
    """The file dropped on ``page`` as the server hands it on."""
    got = la.perform(
        st,
        st.history,
        "upload",
        {"page": page, "kind": "list", **slot},
        max_bytes=hand.MAX,
        upload=(f"{name.split('/')[1]}.xml", b""),
        schedule=_read(name),
    )
    assert got.label, got.toast


def operators_list() -> LodestarState:
    st = LodestarState()
    _drop(st, "ssi_uid152/Large_Test_File")
    hand.act(st, "mapping", lane=f"ext:{TEXT4}", include=f"ext:{FLAG13}")
    return st


def operators_pair() -> LodestarState:
    st = LodestarState()
    for slot, name in (
        ("prior", "ssi_uid152/Large_Test_File"),
        ("current", "fuse_ltf/Large_Test_File2"),
    ):
        _drop(st, name, "compare", slot=slot)
        fields = {"lane": f"ext:{TEXT4}", "include": f"ext:{FLAG13}"}
        hand.act(st, "mapping", "compare", slot=slot, **fields)
    return st


#: The operator's long list: Large Test File 2's "Handoff" tasks, in the "Event" swimlanes.
EVENT = "Event"


def long_list(st: LodestarState, name: str, page: str = "timeline", /, **slot: str) -> None:
    rp.drop(st, name, page, **slot)
    (lane,) = [f.key for f in rp._schedule(name).fields if f.alias == EVENT]
    got = hand.act(st, "mapping", page, lane=lane, include=rp.HANDOFF, **slot)
    assert got.status != "warn", got.toast


def _long_one() -> LodestarState:
    st = LodestarState()
    long_list(st, "ltf2")
    return st


def _long_pair() -> LodestarState:
    st = LodestarState()
    for slot, name in (("prior", "ltf"), ("current", "ltf2")):
        long_list(st, name, "compare", slot=slot)
    return st


def _window(make: Callable[[], LodestarState], page: str, start: str, end: str) -> LodestarState:
    st = make()
    assert hand.act(st, "window", page, start=start, end=end).label
    return st


def _example_pair() -> LodestarState:
    st = LodestarState()
    hand.act(st, "example", "compare")
    return st


def _at_the_middle_of_a_half() -> LodestarState:
    """The long list with the data date of :data:`TODAY`, which stands in the middle of a fiscal
    half year: "H1 FY27" has no room beside the line, "H1" has (R-A195-27)."""
    st = _long_one()
    assert hand.act(st, "today", today=TODAY.isoformat()).label
    return st


HQ = {"row1": "halves:short", "row2": "quarters:short", "row3": "", "years": "fiscal"}
FYQM = {"row1": "years:long", "row2": "quarters:short", "row3": "months:short", "years": "fiscal"}
MWD = {"row1": "months:long", "row2": "weeks:long", "row3": "days:short"}
FQ = {"row1": "years:short", "row2": "quarters:long", "row3": "", "years": "fiscal"}
ONE = {"row1": "halves:short", "row2": "", "row3": "", "years": "fiscal"}
YM = {"row1": "years:long", "row2": "months:letter", "row3": "", "years": "fiscal"}
WD = {"row1": "weeks:long", "row2": "days:long", "row3": ""}
SPRING = ("2025-01-15", "2025-04-15")

#: ``name -> (page, the session, the choice as the box posts it, the units drawn)``.
DECKS: dict[str, tuple[str, Callable[[], LodestarState], dict[str, str], tuple[str, ...]]] = {
    "operator's 18 tasks": ("timeline", operators_list, FYQM, ("years", "quarters", "months")),
    "operator's 18, three months by day": (
        "timeline",
        lambda: _window(operators_list, "timeline", *SPRING),
        MWD,
        ("months", "weeks", "days"),
    ),
    "the long list": (
        "timeline",
        _long_one,
        FYQM,
        ("years", "quarters"),
    ),
    "the long list, half years at the data date": (
        "timeline",
        _at_the_middle_of_a_half,
        HQ,
        ("halves", "quarters"),
    ),
    "the long list, one row": (
        "timeline",
        lambda: rp.timeline("ltf2", include=rp.HANDOFF),
        ONE,
        ("halves",),
    ),
    "the example list": ("timeline", hand.example, FQ, ("years", "quarters")),
    "several schedules": (
        "timeline",
        rp._dressed_timeline,
        YM,
        ("years", "months"),
    ),
    "two weeks by day": (
        "timeline",
        lambda: _window(operators_list, "timeline", "2025-01-05", "2025-01-18"),
        WD,
        ("weeks", "days"),
    ),
    "operator's pair": ("compare", operators_pair, FYQM, ("years", "quarters", "months")),
    "operator's pair, three months by week": (
        "compare",
        lambda: _window(operators_pair, "compare", *SPRING),
        MWD,
        ("months", "weeks"),
    ),
    "operator's pair, two months by day": (
        "compare",
        lambda: _window(operators_pair, "compare", "2025-01-15", "2025-03-15"),
        MWD,
        ("months", "weeks", "days"),
    ),
    "the example pair": ("compare", _example_pair, FQ, ("years", "quarters")),
    "a dressed pair": ("compare", rp._dressed_pair, YM, ("years", "months")),
    "the long pair": (
        "compare",
        _long_pair,
        FYQM,
        ("years", "quarters"),
    ),
    "the long pair, one row": (
        "compare",
        lambda: rp.pair("ltf", "ltf2", include=rp.HANDOFF),
        ONE,
        ("halves",),
    ),
}


def deck_of(st: LodestarState, page: str) -> Any:
    deck = (onepager_deck if page == "timeline" else onepager_compare_deck)(st, TODAY)
    assert deck is not None
    return deck


@cache
def usual(name: str) -> LodestarState:
    """The same session with nothing chosen."""
    return DECKS[name][1]()


@cache
def built(name: str) -> tuple[LodestarState, Any, Any]:
    """``(the session with the choice made, its deck without the choice, its deck with it)``."""
    page, make, form, units = DECKS[name]
    st, plain = make(), deck_of(usual(name), page)
    got = hand.act(st, "timescale", page, **form)
    assert got.label, got.toast
    chosen = deck_of(st, page)
    assert tuple(t.unit for t in chosen.pages[0].tiers) == units, (name, chosen.pages[0].notes)
    return st, plain, chosen
