"""LODESTAR 2.5, sub-stage D2a: the FINISHED PART of a bar, the extra fields and the driving-slack
run, as the LAYOUT gives them (CONTRACT D6, rulings 22-28; PLAN-R 1.1; the lead's rulings A176).

The finished part is the share of the task's own Start-to-Finish span, in the file's INSTANTS, that
its stored Stop says is done — MS Project's Gantt progress bar ends at Stop (ruling 24: "match how
Microsoft project does it") — ROUNDED TO WHOLE DRAWN DAYS (the operator's "round it to whole days
for now", A176's L-15): ``k`` of the bar's ``days`` calendar days, half up. A complete task is
the whole bar, and so is a complete SUMMARY since 3.1.0 (ADR-0598; to 3.0.0 no summary was shaded at
any percent, ruling L-1 of A176; one in progress:
``tests/lodestar/test_lodestar_summary_black.py``); a task in progress whose file stores no Stop
draws nothing (LAW 2). The legend and the span are ONE
computation, decided in DAYS (:func:`~.onepager.shade_shows`), the x only where the slide is drawn.

Every expected x is the TEST's own arithmetic on the slide's ``t0`` / ``t1`` / ``x0`` / ``x1`` and
the item's dates — ``a = x0 + (start - t0).days / (t1 - t0).days * (x1 - x0)``, ``b = max(<the
same for finish>, a + 3)``, ``x = a + part * (b - a)`` — and every expected done part a LITERAL
worked by hand from the dates the test prints beside it (L-15): ``num`` = Stop - Start and ``den``
= Finish - Start in seconds — in microseconds where an instant carries a fraction of a second
(A176's L-15a: the reader keeps one, so nothing is cut) —, ``days`` = the drawn bar's calendar
days, ``k`` = ``num / den * days`` rounded half up, the part ``k / days`` to six places (``None``
at ``k = 0``, ``1.0`` at ``k = days``; a same-day bar whole at ``num >= den / 2``, else nothing) —
never a call of the code under test.

Each test was seen red first — on the tree before D2a (missing names), or under the mutant its
docstring names; commands and summary lines are in the builder's notes.
"""

from __future__ import annotations

import datetime as dt
import gzip
import hashlib
import json
import math
from dataclasses import fields, replace
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Any

import pytest

from reports import percent_oracle as po
from reports import splits_oracle as so
from reports.page_space_oracle import faults
from reports.test_onepager_schedule_tables import (
    APART,
    EXCEL_ROWS,
    FIXTURES,
    LEFT_OUT,
    MINUS,
    OWNER,
    PHASE,
    SSI_PAIR,
    STAGE,
    TEN,
    TEXT3,
    UNSELECTED,
    _at,
    _chain,
    _chain_tasks,
    _doc,
    _excel,
    _mspdi,
    _pair,
    _ssi,
    _task,
)
from reports.test_session_payload_schedule import Session, _export
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web import onepager as wop
from schedule_forensics.web import onepager_compare as woc

TODAY = dt.date(2026, 3, 1)
H24 = "golden/ssi_hardfile_24h_uid155/Hard_File_updated4_24h.mspdi.xml.gz"
LTF2 = "golden/fuse_ltf/Large_Test_File2.mspdi.xml.gz"


# --- fixtures ------------------------------------------------------------------------------------


def _with(task: str, *, stop: str | None = None, summary: bool = False, ms: bool = False) -> str:
    """One task's XML with a stored ``<Stop>`` (an ISO instant), a ``<Summary>1</Summary>`` or a
    ``<Milestone>1</Milestone>`` inserted after its ``<Finish>``."""
    extra = (
        (f"<Stop>{stop}</Stop>" if stop else "")
        + ("<Summary>1</Summary>" if summary else "")
        + ("<Milestone>1</Milestone>" if ms else "")
    )
    return task.replace("</Finish>", f"</Finish>{extra}", 1)


def _instant(text: str) -> dt.datetime:
    return dt.datetime.fromisoformat(text)


def _seconds(start: str, finish: str, stop: str) -> tuple[int, int, int]:
    """``(num, den, days)`` of the printed instants: whole seconds Stop - Start and Finish - Start,
    and the drawn bar's calendar days — the inputs of the hand arithmetic beside each literal."""
    a, b, s = _instant(start), _instant(finish), _instant(stop)
    return (
        int((s - a).total_seconds()),
        int((b - a).total_seconds()),
        (b.date() - a.date()).days,
    )


def _x(lay: Any, day: dt.date) -> float:
    t0, t1 = dt.date.fromisoformat(lay.t0), dt.date.fromisoformat(lay.t1)
    return float(lay.x0 + (day - t0).days / (t1 - t0).days * (lay.x1 - lay.x0))


def _expected_x(lay: Any, start: dt.date, finish: dt.date, part: float) -> float:
    a = _x(lay, start)
    b = max(_x(lay, finish), a + 3)
    return a + part * (b - a)


def _placed(lay: Any, uid: str) -> Any:
    (found,) = [p for p in lay.items if p.uid == uid]
    return found


def _kinds(lay: Any) -> list[str]:
    return [e.kind for e in lay.legend]


def _one(task: str, today: dt.date = TODAY, window: op.Window | None = None) -> tuple[Any, Any]:
    """``(item, layout)`` of a one-task schedule laid out alone."""
    doc = _doc(_mspdi(task))
    (it,) = doc.items
    return it, op.build_layout([it], today, "t", window=window)


@cache
def _read(rel: str) -> sr.Schedule:
    return sr.read_mspdi(gzip.decompress((FIXTURES / rel).read_bytes()), rel)


@cache
def _committed(rel: str) -> op.OnePagerDoc:
    """A committed fixture's document, built as ``_ssi()`` builds its pair's."""
    mapping = sr.FieldMapping(lane="std:WBS", include="std:Active")
    return ls.adopt(ls.document(_read(rel), mapping, source=Path(rel).name, digest="d"), None)


@cache
def _ssi_docs() -> tuple[op.OnePagerDoc, op.OnePagerDoc]:
    prior, current, _a, _b = _ssi()
    return prior, current


def _reader_dates(rel: str, uid: int) -> tuple[tuple[str, str, str], sr.SchedTask]:
    """The reader's ``(start, finish, stop)`` of ``uid`` as ISO text — what the test prints."""
    (t,) = [t for t in _read(rel).tasks if t.uid == uid]
    stop = sr._parse_datetime(sr.value(t, "std:Stop") or None)
    assert t.start is not None and t.finish is not None and stop is not None
    return (t.start.isoformat(), t.finish.isoformat(), stop.isoformat()), t


# --- where the recorded work STOPS (C': lead rulings R-86, R-90, R-95) ---------------------------

#: The entry of S0's table (``splits_oracle.MPXJ_W``: MPXJ's ``getWorkSplits`` on the committed
#: ``.mpp``, never LODESTAR's output) that each committed document below is the conversion of — the
#: reader's segments of the fixture equal the entry's to the minute on every split task
#: (:func:`test_each_committed_document_is_the_conversion_of_its_table_entry`).
TABLE = {
    SSI_PAIR[0]: so.TWIN,
    SSI_PAIR[1]: "00_REFERENCE_INTAKE/mpp/Large Test File Leveled.mpp",
    LTF2: "00_REFERENCE_INTAKE/mpp/Large Test File2.mpp",
    H24: "00_REFERENCE_INTAKE/mpp/Hard_File_updated4 24 hour calendar.mpp",
}


def _done_point(start: str, seconds: tuple[int, int, int]) -> dt.date | None:
    """The DRAWN done point of a witness (R-90): its printed start DATE plus ``k`` whole days,
    ``k = num / den * days`` half up in exact rationals from the TYPED seconds (the test's own
    arithmetic, never the code's) — the bar's last date at ``k = days`` — or ``None`` where
    nothing is shaded."""
    num, den, days = seconds
    share = Fraction(num, den)
    if share <= 0:
        return None
    half = Fraction(1, 2)
    k = (1 if share >= half else 0) if days == 0 else math.floor(share * days + half)
    if k <= 0:
        return None
    return dt.date.fromisoformat(start[:10]) + dt.timedelta(days=min(k, days))


def _table_stop(rel: str, uid: int, done: dt.date | None) -> str | None:
    """Where S0's table says ``uid``'s recorded work STOPS before the drawn done point ``done``:
    the END date of its first segment other than the last that ends STRICTLY before ``done``, or
    ``"withheld"`` for a task the table withholds — else ``None`` (R-90's rule, read from the
    table: never ``unshaded_why`` or ``_done_part``)."""
    entry = so.MPXJ_W[TABLE[rel]]
    if done is None:
        return None
    if uid in entry.withheld:
        return "withheld"
    ends = [seg.split("/")[1][:10] for seg in entry.segments.get(uid, ())]
    return next((end for end in ends[:-1] if dt.date.fromisoformat(end) < done), None)


def _shading_ends_right(lay: Any, p: Any, it: op.OnePagerItem, part: float, rel: str) -> None:
    """A bar's shading ends at the test's own x of its done point — a SPLIT one's (LODESTAR 2.9) at
    the end of the last segment S0's table begins before that point, or at the point inside it, with
    a mark there and only there; and none of it lies on a stop."""
    x = _expected_x(lay, it.start, it.finish, part)
    segments = so.MPXJ_W[TABLE[rel]].segments.get(int(it.uid))
    if segments is None:
        assert p.pieces is None and p.progress_x is not None and abs(p.progress_x - x) < 1e-9
        return
    ends = [tuple(dt.date.fromisoformat(end[:10]) for end in s.split("/")) for s in segments]
    done = it.start + dt.timedelta(days=round(part * (it.finish - it.start).days))
    begun = [(s, f) for s, f in ends if s < done or f <= done]
    s, f = begun[-1]
    assert p.progress_x is None and [a for a, _b in p.shaded] == [
        a for a, _b in p.pieces[: len(begun)]
    ]
    want = _x(lay, min(f, done))
    left, right = p.pieces[len(begun) - 1]
    short = right - left <= 3 + 1e-9
    # lead note: a finished piece of 3 pt WAS asked to within 3 pt of its date, as one the done
    # point lies in is; it is shaded to its own end, exactly (4593's whole piece is that wide)
    if short and f <= done:
        assert p.shaded[-1][1] == right, (it.uid, p.shaded, right)
    else:
        assert abs(p.shaded[-1][1] - want) < (3 if short else 1e-9), (it.uid, p.shaded, want)
    assert (p.mark is not None) == (s < done < f)


#: The witnesses below whose drawn done point lies PAST a stop the table records -> the END date
#: of the segment the stop follows: each is shaded on more pieces than one, or up to the stop its
#: done point lies in (LODESTAR 2.9; from C' to 2.8.1 each drew NO done part: rulings R-90, R-95).
#: Every other witness: ``None`` here — the table records no stop before its done point.
TABLE_STOPS = {
    (SSI_PAIR[0], 6997): "2024-11-01",
    (SSI_PAIR[0], 4136): "2023-12-01",
    (SSI_PAIR[1], 6997): "2024-11-01",
    (SSI_PAIR[1], 4136): "2023-12-01",
    (LTF2, 6997): "2024-11-01",
    (LTF2, 4136): "2023-12-01",
}


def _segments(rel: str) -> tuple[dict[int, tuple[str, ...]], set[int]]:
    """The reader's split tasks of a committed document as the table writes them
    (``"<start>/<end>"`` to the minute) and the tasks whose segments it withholds."""
    tasks = _read(rel).tasks
    split = {
        t.uid: tuple(f"{a.isoformat()[:16]}/{b.isoformat()[:16]}" for a, b in t.segments)
        for t in tasks
        if t.segments
    }
    return split, {t.uid for t in tasks if t.segments_withheld}


@pytest.mark.parametrize("rel", list(TABLE))
def test_each_committed_document_is_the_conversion_of_its_table_entry(rel: str) -> None:
    """The premise every ``TABLE_STOPS`` row and the census rest on (R-95: the table is the oracle):
    the reader splits the committed fixture exactly where S0's table splits the ``.mpp`` it names,
    to the minute, and withholds exactly the tasks the table withholds."""
    entry = so.MPXJ_W[TABLE[rel]]
    split, held = _segments(rel)
    assert held == set(entry.withheld)
    assert split == {u: s for u, s in entry.segments.items() if u not in entry.withheld}


# --- the names ---------------------------------------------------------------------------------


def test_added_2_5_is_the_four_new_fields_of_both_placed_items_after_2_4s() -> None:
    """ADDED_2_5 is exactly the four fields both placed classes gained, in order, LAST — after
    2.4's ten; the item and the compared row gained theirs last too.

    Seen red on the tree before D2a: ``op.ADDED_2_5_ITEMS`` does not exist."""
    assert op.ADDED_2_5_ITEMS == ("progress", "progress_x", "slack", "done_part")
    assert op.ADDED_2_5 == op.ADDED_2_5_ITEMS
    for cls in (op.Placed, oc.PlacedCompare):
        names = [f.name for f in fields(cls)]
        # MOVED BY NAME (LODESTAR 2.9, R-A193-6): a split bar's four, and on Compare its ghost's
        # one, stand LAST now. lead note: 2.8's two (2.5's four on the compared row) were last
        # lead note: 2.10's one (the % complete after a name) stands after them
        assert names.pop() == op.ADDED_2_10_ITEMS[0] == "percent_label"
        added = [*op.ADDED_2_9_ITEMS, *(op.ADDED_2_9_GHOST if cls is oc.PlacedCompare else ())]
        assert names[-len(added) :] == added, cls
        names = names[: -len(added)]
        if cls is op.Placed:
            # MOVED BY NAME (LODESTAR 2.8, build 3, item 8): the Timeline's item gained its two
            # (``ADDED_2_8_ITEMS``: ``manual``, ``dashed``) LAST, after 2.5's four; the compared
            # row gained none. Was: 2.5's four were the Placed's last.
            assert names[-2:] == list(op.ADDED_2_8_ITEMS) == ["manual", "dashed"]
            names = names[:-2]
        assert names[-4:] == list(op.ADDED_2_5_ITEMS), cls
        assert names[-14:-4] == list(op.ADDED_2_4_ITEMS), cls
    # MOVED BY NAME (LODESTAR 2.7, build 2, item 9): the item's last field is now ``file`` (the
    # task's schedule on a Timeline of several); ``done_part`` stands right before it
    # MOVED BY NAME again (LODESTAR 2.8, build 3, item 8): ``manual`` (an item added by hand) is
    # last now, ``file`` right before it. Was: ``[-2:] == ["done_part", "file"]``
    # MOVED BY NAME again (LODESTAR 2.9, R-A193-22): ``parent`` (the flagged summary a task stands
    # under) is the item's last field, and ``under`` (every such summary) the compared row's
    # lead note: and ``pieces`` (LODESTAR 2.9, R-A193-5: where the task's work stopped) after it
    assert [f.name for f in fields(op.OnePagerItem)][-5:] == [
        *["done_part", "file", "manual"],
        *["parent", "pieces"],
    ]
    # lead note: ... and each side's ``pieces`` after it (LODESTAR 2.9, R-A193-6)
    assert [f.name for f in fields(oc.CompareRow)][-5:] == [
        *["current_percent", "current_done_part"],
        "under",
        *["prior_pieces", "current_pieces"],
    ]


# --- a schedule with nothing new to draw --------------------------------------------------------

#: Made by the D2a builder on a ``git archive`` of the branch head ``cc165f5`` (src equal to
#: stage C's head ``1807d003``) — A175's ``sched_zero.py`` and its constants were lost with its
#: container, so the fixture below is this builder's, and its digests were made on the PRISTINE
#: tree: ``cd <archive of cc165f5> && PYTHONPATH=$PWD/src:$PWD/tests python -u sched_zero.py``
#: (``$B/scratch/D2a/probes/sched_zero.py``; run twice, identical).
#: LODESTAR 2.6 (the CUI marking strips at ``pptx.MARKING_PT`` = 9 pt, the bottom strip 1 pt up)
#: re-pinned the pptx and pdf digests (the layout's are unchanged): each file is the old one but for
#: its two marking strips — every other part, shape, object and content-stream block byte for byte
#: (build 1, builder B's ``diffcheck.py``, old tree against new).
Z_DIGESTS = {
    "Z1": ("37b1018de4cc18e7", "e90fa4b2fcec3689", "2723ec94ceeb32a5"),
    "Z2": ("46e139dce66f7658", "32ac3d64c15bc5b2", "bb19317caae5b490"),
    "Z3": ("46e139dce66f7658", "29a517dfbafce362", "52265957b1ae8432"),
}


def _stripped(obj: Any) -> Any:
    gone = {*op.ADDED_2_4, *op.ADDED_2_5}
    if isinstance(obj, dict):
        return {k: _stripped(v) for k, v in obj.items() if k not in gone}
    if isinstance(obj, list):
        return [_stripped(v) for v in obj]
    return obj


def _h(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


def _zero_plan() -> bytes:
    """Four flagged tasks at 0 % or with no percent, two swimlanes, a chain of links."""
    return _mspdi(
        _task(1, 2, last=6, percent=0)
        + _task(2, 9, last=13, after=1)
        + _task(3, 16, last=16, after=2, percent=0, lane="Lane B")
        + _task(4, 20, last=20, after=3, lane="Lane B")
    )


@pytest.mark.usefixtures("tints_of_2_7", "as_2_8_1")
@pytest.mark.parametrize("case", ["Z1", "Z2", "Z3"])
def test_a_schedule_with_nothing_new_to_draw_is_drawn_as_the_stage_c_head_drew_it(
    case: str,
) -> None:
    """A schedule at 0 % with no extra field and no target (Z1, Z2), or a target with "show"
    off (Z3), is drawn AND exported as the pristine tree drew it: the layout (less the 2.4 and
    2.5 keys), the deck and the PDF, byte for byte — no legend entry, no record cell.

    Red twins (scratch copies, builder's notes): the ``progress`` entry made unconditional moves
    Z1's layout; a blank twelfth values cell on every row moves every pptx and pdf digest."""
    from reports.test_session_payload_schedule import TODAY as PAY_TODAY

    if case == "Z1":
        st = Session(onepager=_doc(_zero_plan()), onepager_title="Z1", onepager_today=PAY_TODAY)
        lay: Any = wop.onepager_layout(st, PAY_TODAY)
        page = "timeline"
        made = op.layout_json(lay)
    else:
        p, c = _pair(_zero_plan(), _zero_plan(), None if case == "Z2" else 4, show=False)
        st = Session(
            onepager_prior=p,
            onepager_current=c,
            onepager_compare_title="Z",
            onepager_today=PAY_TODAY,
        )
        lay = woc.onepager_compare_layout(st, PAY_TODAY)
        page = "compare"
        made = oc.compare_layout_json(lay)
    assert lay is not None
    got = (
        _h(json.dumps(_stripped(made), sort_keys=True).encode()),
        _h(_export(st, page, "pptx")),
        _h(_export(st, page, "pdf")),
    )
    assert got == Z_DIGESTS[case]
    assert "progress" not in _kinds(lay) and "slack" not in _kinds(lay)


# --- the finished part, in whole drawn days (L-15) -------------------------------------------

#: The hand cases: ``(uid, day, last, percent, start time, finish time, stop)`` — JUDGE-D's three
#: (where a DATE rule fails) and L-15's own. Each part is worked by hand beside it (L-15).
HAND = {
    "ten-day-90-stop-1300-last-day": (1, 2, 13, 90, "08:00:00", "17:00:00", _at(13, "13:00:00")),
    "five-day-20-stop-1700-first-day": (2, 2, 6, 20, "08:00:00", "17:00:00", _at(2, "17:00:00")),
    "one-day-50-stop-1200": (3, 2, 2, 50, "08:00:00", "17:00:00", _at(2, "12:00:00")),
    "one-day-50-stop-1300": (4, 2, 2, 50, "08:00:00", "17:00:00", _at(2, "13:00:00")),
    "exact-half-five-days": (5, 2, 7, 50, "08:00:00", "08:00:00", _at(4, "20:00:00")),
    "late-start-dates-not-instants": (6, 2, 5, 40, "17:00:00", "08:00:00", _at(3, "17:00:00")),
    "stop-date-is-not-the-share": (7, 2, 12, 40, "17:00:00", "08:00:00", _at(6, "00:30:00")),
    "one-day-0800-1600-stop-1200-exact-half": (
        8,
        2,
        2,
        50,
        "08:00:00",
        "16:00:00",
        _at(2, "12:00:00"),
    ),
}
#: ``(num, den, days, the done part)``, worked by hand (k = num / den * days, half up).
HAND_PART: dict[str, tuple[int, int, int, float | None]] = {
    # 3/2 08:00 to 3/13 17:00, Stop 3/13 13:00: 968400 / 982800 * 11 = 10.84 -> k 11 of 11.
    "ten-day-90-stop-1300-last-day": (968400, 982800, 11, 1.0),
    # 3/2 08:00 to 3/6 17:00, Stop 3/2 17:00: 32400 / 378000 * 4 = 0.34 -> k 0: nothing.
    "five-day-20-stop-1700-first-day": (32400, 378000, 4, None),
    # one day 08:00 to 17:00, Stop 12:00: 14400 < 32400 / 2 -> nothing.
    "one-day-50-stop-1200": (14400, 32400, 0, None),
    # one day 08:00 to 17:00, Stop 13:00: 18000 >= 32400 / 2 -> the whole 3-pt bar.
    "one-day-50-stop-1300": (18000, 32400, 0, 1.0),
    # 3/2 08:00 to 3/7 08:00, Stop 3/4 20:00: 216000 / 432000 * 5 = 2.5 EXACTLY -> half up k 3:
    # 3 / 5 = 0.6 (a float round() rounds 2.5 to even: 2, 0.4).
    "exact-half-five-days": (216000, 432000, 5, 0.6),
    # 3/2 17:00 to 3/5 08:00, Stop 3/3 17:00: 86400 / 226800 * 3 = 1.14 -> k 1 of the 3 drawn
    # days: 0.333333 (days from the instants, 2 days 15 h, would be 2: 0.5).
    "late-start-dates-not-instants": (86400, 226800, 3, 0.333333),
    # 3/2 17:00 to 3/12 08:00, Stop 3/6 00:30: 286200 / 831600 * 10 = 3.44 -> k 3 of 10: 0.3
    # (the Stop DATE's day share is 4 / 10 = 0.4).
    "stop-date-is-not-the-share": (286200, 831600, 10, 0.3),
    # one day 08:00 to 16:00, Stop 12:00: 14400 == 28800 / 2 EXACTLY -> half up: the whole 3-pt
    # bar (lens B's MJ: a same-day test of ``2 * num > den`` would draw nothing).
    "one-day-0800-1600-stop-1200-exact-half": (14400, 28800, 0, 1.0),
}


def _hand_task(case: str) -> str:
    uid, day, last, pct, begin, fin, stop = HAND[case]
    return _with(_task(uid, day, last=last, percent=pct, start=begin, finish=fin), stop=stop)


@pytest.mark.parametrize("case", list(HAND))
def test_the_finished_part_is_the_share_rounded_to_whole_drawn_days(case: str) -> None:
    """The share of the instants, rounded to whole drawn days (L-15): the ten-day task 90 % done
    with Stop at 13:00 on its LAST day rounds to the WHOLE bar — its span ends exactly at the drawn
    right end, no check (90 % is not complete); the five-day task with Stop at 17:00 on its FIRST
    day rounds to no day — nothing drawn; a one-day bar is whole or nothing (Stop at noon:
    nothing; at 13:00: the whole 3-pt bar); an EXACT half rounds UP; the drawn days are the
    DATES' (a bar from 17:00 to 08:00 three dates on is three days drawn); a Stop just past
    midnight is not its date's day; a one-day bar whose Stop is EXACTLY its middle is whole (half
    up). ``progress`` states the task's percent.

    Red under mutant 1 (the Stop DATE's day share: ``stop-date-is-not-the-share``), the float
    ``round()`` mutant (``exact-half-five-days``), the days-from-the-instants mutant
    (``late-start-dates-not-instants``), lens B's MJ (``2 * num > den`` on a same-day bar:
    ``one-day-0800-1600-stop-1200-exact-half``) and on the tree before D2a."""
    uid, day, last, pct, begin, fin, stop = HAND[case]
    num, den, days, want = HAND_PART[case]
    assert _seconds(_at(day, begin), _at(last, fin), stop) == (num, den, days)  # the printed dates
    it, lay = _one(_hand_task(case))
    assert it.done_part == want
    p = _placed(lay, str(uid))
    assert p.done_part == want
    if want is None:
        assert p.progress_x is None and p.progress is None
        assert "progress" not in _kinds(lay)
        return
    assert p.progress == float(pct) and "progress" in _kinds(lay)
    if want == 1.0:
        assert p.progress_x == p.x1 and p.done is False
        if days == 0:
            assert abs((p.x1 - p.x0) - 3) < 1e-9  # the 3-pt bar
        return
    x = _expected_x(lay, it.start, it.finish, want)
    assert p.progress_x is not None and abs(p.progress_x - x) < 1e-9
    assert p.x0 < p.progress_x < p.x1


#: ``(side, uid, percent, (start, finish, stop) as the reader prints them, (num, den, days), the
#: done part)`` on the committed SSI pair (``_ssi()``: Large Test File as PRIOR, its leveled twin
#: as CURRENT) — each part worked by hand beside it (L-15; the D2a builder's ``l15.py`` lines).
SSI_WITNESSES = [
    # 32400 / 12474000 * 144 = 0.37 -> k 0: 1 % done, nothing drawn.
    (
        "prior",
        4593,
        1.0,
        ("2025-02-07T08:00:00", "2025-07-01T17:00:00", "2025-02-07T17:00:00"),
        (32400, 12474000, 144),
        None,
    ),
    # 8499600 / 11523600 * 133 = 98.10 -> k 98: 98 / 133 = 0.736842 (51 % complete).
    # The drawn done point is 2024-11-01 + 98 d = 2025-02-07; S0's table (Large_Test_File.mpp)
    # ends 6997's first segment 2024-11-01, strictly before it — no work 2024-11-04 .. 2025-01-03
    # (R-80): the share is drawn on both pieces. lead note: None from C' (R-90) to LODESTAR 2.8.1.
    (
        "prior",
        6997,
        51.0,
        ("2024-11-01T08:00:00", "2025-03-14T17:00:00", "2025-02-07T17:00:00"),
        (8499600, 11523600, 133),
        0.736842,
    ),
    # 23274000 / 84618000 * 979 = 269.27 -> k 269: 269 / 979 = 0.27477. The done point
    # 2023-09-05 + 269 d = 2024-05-31 lies IN a stop: the table ends 4136's first segment
    # 2023-12-01 and the next starts 2026-04-20. lead note: None until LODESTAR 2.9.
    (
        "prior",
        4136,
        80.0,
        ("2023-09-05T08:00:00", "2026-05-11T17:00:00", "2024-05-31T17:00:00"),
        (23274000, 84618000, 979),
        0.27477,
    ),
    # R-95's UNSTOPPED witness for 6997, SPLIT: 34246800 / 40899600 * 473 = 396.06 -> k 396:
    # 396 / 473 = 0.837209 (95 % complete); the done point 2023-12-04 + 396 d = 2025-01-03, and
    # the table ends 3951's first segment 2025-01-03 — AT the done point, not before it: the stop
    # begins there, so the shading is as before C'.
    (
        "prior",
        3951,
        95.0,
        ("2023-12-04T08:00:00", "2025-03-21T17:00:00", "2025-01-03T17:00:00"),
        (34246800, 40899600, 473),
        0.837209,
    ),
    # R-95's UNSTOPPED witness for 4136, NOT SPLIT (no entry in the table): 47466000 / 51958800 *
    # 601 = 549.03 -> k 549: 549 / 601 = 0.913478 (92 % complete).
    (
        "prior",
        4074,
        92.0,
        ("2023-08-08T08:00:00", "2025-03-31T17:00:00", "2025-02-07T17:00:00"),
        (47466000, 51958800, 601),
        0.913478,
    ),
    # 32400 / 12465240 * 144 = 0.37 -> k 0: nothing.
    (
        "current",
        4593,
        1.0,
        ("2025-02-07T08:00:00", "2025-07-01T14:34:00", "2025-02-07T17:00:00"),
        (32400, 12465240, 144),
        None,
    ),
    # 8499600 / 11924700 * 138 = 98.36 -> k 98: 98 / 138 = 0.710145. The done point
    # 2024-11-01 + 98 d = 2025-02-07; S0's table (Large Test File Leveled.mpp) ends 6997's first
    # segment 2024-11-01, strictly before it. lead note: None until LODESTAR 2.9.
    (
        "current",
        6997,
        49.0,
        ("2024-11-01T08:00:00", "2025-03-19T08:25:00", "2025-02-07T17:00:00"),
        (8499600, 11924700, 138),
        0.710145,
    ),
    # 23274000 / 84185280 * 974 = 269.27 -> k 269: 269 / 974 = 0.276181. The done point
    # 2023-09-05 + 269 d = 2024-05-31 lies in the stop after 4136's first segment (2023-12-01).
    # lead note: None until LODESTAR 2.9.
    (
        "current",
        4136,
        83.0,
        ("2023-09-05T08:00:00", "2026-05-06T16:48:00", "2024-05-31T17:00:00"),
        (23274000, 84185280, 974),
        0.276181,
    ),
    # R-95's UNSTOPPED witness for 6997, SPLIT: 34246800 / 41137320 * 476 = 396.27 -> k 396:
    # 396 / 476 = 0.831933 (95 %); the done point 2023-12-04 + 396 d = 2025-01-03 = the END of
    # 3951's first segment in the table — the stop begins AT the done point: as before C'.
    (
        "current",
        3951,
        95.0,
        ("2023-12-04T08:00:00", "2025-03-24T11:02:00", "2025-01-03T17:00:00"),
        (34246800, 41137320, 476),
        0.831933,
    ),
    # R-95's UNSTOPPED witness for 4136, NOT SPLIT (no entry in the table): 47466000 / 53334660 *
    # 617 = 549.11 -> k 549: 549 / 617 = 0.889789 (89 %).
    (
        "current",
        4074,
        89.0,
        ("2023-08-08T08:00:00", "2025-04-16T15:11:00", "2025-02-07T17:00:00"),
        (47466000, 53334660, 617),
        0.889789,
    ),
]


@pytest.mark.parametrize("side,uid,pct,dates,seconds,part", SSI_WITNESSES)
def test_the_committed_file_s_witnesses(
    side: str,
    uid: int,
    pct: float,
    dates: tuple[str, str, str],
    seconds: tuple[int, int, int],
    part: float | None,
) -> None:
    """The committed SSI pair's in-suite witnesses, rounded to whole drawn days (L-15): UID 4593
    is 1 % done with its Stop at 17:00 on its START day — 9 hours of a 144-day bar round to no
    day, so nothing is drawn. UID 3951 is 95 % complete and 396 of its 473 days shaded (0.837209;
    6997 was the witness, 51 % and 0.736842, before C'): the shading is not "% complete", which is
    why the legend says what it is
    (:data:`~.onepager.PROGRESS_LEGEND`). The reader's dates are the printed ones; laid out alone
    the span ends at the test's own x.

    A split bar's shading (LODESTAR 2.9) ends where :func:`_shaded_to` reads it off S0's table:
    6997's inside its second piece, 4136's at the end of its first (its done point lies in the
    stop), 3951's at the end of its first (the stop begins there); 4074 is not split. Each row's
    stop is read off the TABLE at the test's own done point. Lead note: 6997 and 4136 had no done
    part from C' (R-90, R-95) to 2.8.1.

    Red on the tree before L-15 (the unrounded share: 0.737582, 0.002597 ...), before D2a, and
    6997's and 4136's rows on 2.8.1's rule."""
    rel = SSI_PAIR[0 if side == "prior" else 1]
    printed, task = _reader_dates(rel, uid)
    assert printed == dates and task.percent == pct
    assert _seconds(*dates) == seconds
    assert _table_stop(rel, uid, _done_point(dates[0], seconds)) == TABLE_STOPS.get((rel, uid))
    prior, current = _ssi_docs()
    doc = prior if side == "prior" else current
    (it,) = [i for i in doc.items if i.uid == str(uid)]
    assert it.done_part == part
    lay = op.build_layout([it], dt.date(2025, 2, 8), "t")
    p = _placed(lay, str(uid))
    assert p.done_part == part
    if part is None:
        assert p.progress_x is None and p.progress is None
        assert "progress" not in _kinds(lay)
        return
    _shading_ends_right(lay, p, it, part, rel)
    assert p.progress == pct


#: ``(file, uid, percent, (start, finish, stop), (num, den, days), the done part)`` — R-fold's
#: ``ra01.py`` witnesses, re-run by the D2a builder and worked by hand beside each (L-15).
COMMITTED = [
    # Stop AT the Start instant: num 0 -> nothing (99 % complete).
    (
        H24,
        267,
        99.0,
        ("2026-10-27T13:00:00", "2026-10-29T11:12:00", "2026-10-27T13:00:00"),
        (0, 166320, 2),
        None,
    ),
    # Stop AT the Finish instant: 158400 / 158400 * 2 = 2 -> k 2 of 2: the whole bar.
    (
        H24,
        302,
        99.0,
        ("2026-10-13T17:00:00", "2026-10-15T13:00:00", "2026-10-15T13:00:00"),
        (158400, 158400, 2),
        1.0,
    ),
    # Stop AT the Finish instant: 451440 / 451440 * 5 = 5 -> k 5 of 5: the whole bar.
    (
        H24,
        385,
        99.0,
        ("2026-10-13T17:00:00", "2026-10-18T22:24:00", "2026-10-18T22:24:00"),
        (451440, 451440, 5),
        1.0,
    ),
    # 86400 / 115200 * 2 = 1.5 EXACTLY -> half up k 2 of 2: the whole bar (67 % complete).
    (
        H24,
        389,
        67.0,
        ("2026-11-11T17:00:00", "2026-11-13T01:00:00", "2026-11-12T17:00:00"),
        (86400, 115200, 2),
        1.0,
    ),
    # 8499600 / 92894280 * 1075 = 98.36 -> k 98: 98 / 1075 = 0.091163 (52 % complete).
    # The done point 2024-11-01 + 98 d = 2025-02-07 ENDS 6997's second of three segments; the first
    # ended 2024-11-01. lead note: None until LODESTAR 2.9.
    (
        LTF2,
        6997,
        52.0,
        ("2024-11-01T08:00:00", "2027-10-12T11:58:00", "2025-02-07T17:00:00"),
        (8499600, 92894280, 1075),
        0.091163,
    ),
    # 32400 / 14171820 * 164 = 0.37 -> k 0: no whole day. But its first segment, 2025-02-07 alone,
    # was over at the Stop: that piece is finished, and nothing after it (the least part a record
    # writes). lead note: WAS None, a finished piece drawn as not begun (V2-2).
    (
        LTF2,
        4593,
        1.0,
        ("2025-02-07T08:00:00", "2025-07-21T08:37:00", "2025-02-07T17:00:00"),
        (32400, 14171820, 164),
        0.000001,
    ),
    # 23274000 / 141186960 * 1634 = 269.36 -> k 269: 269 / 1634 = 0.164627. The done point
    # 2023-09-05 + 269 d = 2024-05-31 lies in the stop after 4136's first segment (2023-12-01).
    # lead note: None until LODESTAR 2.9.
    (
        LTF2,
        4136,
        79.0,
        ("2023-09-05T08:00:00", "2028-02-25T10:36:00", "2024-05-31T17:00:00"),
        (23274000, 141186960, 1634),
        0.164627,
    ),
    # R-95's UNSTOPPED witnesses for 6997 and 4136 — Large Test File 2 has no unsplit task in
    # progress with a done day (C2A's probe: 0), so both are SPLIT, each stop beginning AT its done
    # point. 1468: 7462800 / 10741020 * 124 = 86.15 -> k 86: 86 / 124 = 0.693548 (92 %); the done
    # point 2024-11-13 + 86 d = 2025-02-07 = the END of its first segment in the table.
    (
        LTF2,
        1468,
        92.0,
        ("2024-11-13T08:00:00", "2025-03-17T15:37:00", "2025-02-07T17:00:00"),
        (7462800, 10741020, 124),
        0.693548,
    ),
    # 3981: 23014800 / 33615480 * 389 = 266.33 -> k 266: 266 / 389 = 0.683805 (93 %); the done
    # point 2024-04-19 + 266 d = 2025-01-10 = the END of its first segment in the table.
    (
        LTF2,
        3981,
        93.0,
        ("2024-04-19T08:00:00", "2025-05-13T09:38:00", "2025-01-10T17:00:00"),
        (23014800, 33615480, 389),
        0.683805,
    ),
]


@pytest.mark.parametrize("rel,uid,pct,dates,seconds,part", COMMITTED)
def test_the_committed_24h_file_and_large_test_file_2_witnesses(
    rel: str,
    uid: int,
    pct: float,
    dates: tuple[str, str, str],
    seconds: tuple[int, int, int],
    part: float | None,
) -> None:
    """Two more COMMITTED fixtures carry what the SSI pair lacks [RA-01]. In the 24-hour file UID
    267 is 99 % complete with its Stop AT its Start instant: 99 % complete and NOTHING shaded, as
    MS Project draws a bar whose Stop is its Start — no span, no ``progress``, no legend entry.
    UIDs 302 and 385 are 99 % with their Stop AT the Finish instant: the whole bar, ``progress_x``
    EXACTLY the bar's drawn right end — no done mark (it is ``progress_x < x1``) and no check
    (they are not complete). UID 389 (67 %) is 1.5 of its 2 drawn days — an exact half, rounded
    up to the whole bar (L-15). Large Test File 2's UID 6997 is 52 % complete and 98 of 1075
    days shaded — the other side of the legend's case: S0's table records a stop before its drawn
    done point, and 4136's (``TABLE_STOPS``), so each is shaded on its pieces up to it; 1468 and
    3981 are split with the stop beginning AT the done point. Each row's stop is read off the TABLE
    at the test's own done point. Lead note: 6997 and 4136 drew nothing from C' to 2.8.1.

    Red under the mutant that keeps a ``0.0`` part (267 draws a zero-width span and a legend
    entry), under the float ``round()`` mutant (389: ``round(1.5)`` is 2 too — NOT its teeth;
    the hand case is), and on the tree before L-15 and before D2a; 6997's and 4136's rows on 2.8.1's
    rule."""
    printed, task = _reader_dates(rel, uid)
    assert printed == dates and task.percent == pct
    assert _seconds(*dates) == seconds
    assert _table_stop(rel, uid, _done_point(dates[0], seconds)) == TABLE_STOPS.get((rel, uid))
    (it,) = [i for i in _committed(rel).items if i.uid == str(uid)]
    assert it.done_part == part
    today = dt.date(2026, 10, 20) if rel == H24 else dt.date(2025, 2, 8)
    lay = op.build_layout([it], today, "t")
    p = _placed(lay, str(uid))
    if part is None:
        assert p.progress_x is None and p.progress is None and p.done_part is None
        assert "progress" not in _kinds(lay)
        return
    assert "progress" in _kinds(lay) and p.progress == pct
    if part == 1.0:
        assert p.progress_x == p.x1  # exactly: never re-derived
        assert p.done is False  # no check: 99 % is not complete
    else:
        _shading_ends_right(lay, p, it, part, rel)


def _whole_days(t: sr.SchedTask) -> int | None:
    """The TEST's own count of the done days of an in-progress task (L-15), in exact rationals —
    ``floor(num / den * days + 1/2)``, or for a same-day bar 1 at ``num / den >= 1/2`` — or
    ``None`` where no Stop parses past the Start. Independent of the code's integer formula."""
    stop = sr._parse_datetime(sr.value(t, "std:Stop") or None)
    if stop is None or t.start is None or t.finish is None or t.finish <= t.start:
        return None
    share = Fraction(
        int((stop - t.start).total_seconds()), int((t.finish - t.start).total_seconds())
    )
    if share <= 0:
        return None
    days = (t.finish.date() - t.start.date()).days
    if days <= 0:
        return 1 if share >= Fraction(1, 2) else 0
    return math.floor(share * days + Fraction(1, 2))


def _census_done_point(t: sr.SchedTask) -> dt.date | None:
    """The DRAWN done point of a task the census expects shaded (R-90): the finish date of a
    complete task; else the start date plus the test's own whole done days (:func:`_whole_days`)."""
    if t.percent is not None and t.percent >= 100:
        return None if t.finish is None else t.finish.date()
    assert t.start is not None and t.finish is not None
    days = (t.finish.date() - t.start.date()).days
    return t.start.date() + dt.timedelta(days=min(_whole_days(t) or 0, days))


def test_only_tasks_with_a_done_day_carry_a_done_part() -> None:
    """Over BOTH documents of the SSI pair, the items carrying a done part are exactly the set
    the TEST computes from the reader: not a summary, not a milestone, and either in progress with
    a Stop whose share rounds to at least one whole drawn day (the test's own rationals, L-15) or
    complete — 107 in progress (108 carry a Stop; UID 4593's rounds to no day) and 609 complete in
    each. The summary items that carry one are those the file's own XML gives one
    (``percent_oracle.black``): of the 161 in progress (of 162 in-progress summary TASKS: UID 0, the
    project summary, is left out [RA-06]) and the 117 COMPLETE, all but 2 (1249 and
    6688: UID 7551 under them, 0 %, starts with them) and 12, which are milestones to the file.

    Lead note (2026-12-28, ADR-0598): RENAMED, was ``..._only_non_summary_tasks_...``: to 3.0.0 no
    summary item carried one (0 of 161, 0 of 117: A176's L-1).

    Of those, 23 in each document have a stop before the drawn done point — the start date plus the
    test's own whole days, the finish date for a complete task — by S0's table and each task's own
    dates (``_table_stop``); the table withholds none. They carry their done part like any other
    (LODESTAR 2.9). Lead note: they carried NONE from C' (rulings R-90, R-95) to 2.8.1.

    Red under mutant 2 (summaries not excluded), under A176's mutant (``task.summary`` dropped from
    the complete path: the 117 carry 1.0), on the tree before D2a, and on 2.8.1's rule (the 23)."""
    for rel, doc in zip(SSI_PAIR, _ssi_docs(), strict=True):
        tasks = {str(t.uid): t for t in _read(rel).tasks}
        items = {it.uid: it for it in doc.items}
        assert isinstance(doc, op.OnePagerDoc)
        plain = [u for u in items if not tasks[u].summary and not tasks[u].milestone]
        busy_plain = [u for u in plain if 0 < tasks[u].percent < 100]
        with_stop = [u for u in busy_plain if _whole_days(tasks[u]) is not None]
        want_progress = {u for u in with_stop if (_whole_days(tasks[u]) or 0) >= 1}
        want_complete = {u for u in plain if tasks[u].percent >= 100}
        stopped = {
            u
            for u in want_progress | want_complete
            if _table_stop(rel, int(u), _census_done_point(tasks[u])) is not None
        }
        got = {u for u, it in items.items() if it.done_part is not None and not tasks[u].summary}
        assert got == want_progress | want_complete
        assert not so.MPXJ_W[TABLE[rel]].withheld
        counts = (len(with_stop), len(want_progress), len(want_complete))
        print(Path(rel).name, "with a Stop, done days >= 1, complete:", counts)
        print(Path(rel).name, "stopped before the done point:", sorted(stopped, key=int))
        assert counts == (108, 107, 609)
        assert len(stopped) == 23
        assert all(len(items[u].pieces) > 1 for u in stopped)
        assert all(items[u].done_part == 1.0 for u in want_complete)
        summaries = [u for u in items if tasks[u].summary]
        in_progress = [u for u in summaries if 0 < tasks[u].percent < 100]
        complete = [u for u in summaries if tasks[u].percent >= 100]
        busy = [t for t in tasks.values() if t.summary and 0 < t.percent < 100]
        assert (len(in_progress), len(busy), len(complete)) == (161, 162, 117)
        black = po.black(gzip.decompress((FIXTURES / rel).read_bytes()))
        assert {u for u in summaries if items[u].done_part is not None} == {
            u for u in summaries if black[u] is not None
        }
        without = [[u for u in s if black[u] is None] for s in (in_progress, complete)]
        assert [len(s) for s in without] == [2, 12]
        assert all(tasks[u].milestone for u in without[1])
        assert op.shade_part(False, 100.0, None, True) is None


# --- nothing to shade ----------------------------------------------------------------------------


def _no_stop() -> str:
    return _task(1, 2, last=6, percent=50)


NOTHING = {
    "fifty-no-stop": lambda: _no_stop(),
    "zero-with-stop": lambda: _with(_task(1, 2, last=6, percent=0), stop=_at(4, "12:00:00")),
    "summary-in-progress-with-stop": lambda: _with(
        _task(1, 2, last=6, percent=50), stop=_at(4, "12:00:00"), summary=True
    ),
    # Start == Finish == 3/2 08:00, not marked Milestone, 50 %, Stop 3/2 12:00: no span to share
    # (den = 0) — nothing, never the whole bar (lens B's MU: ``finish < start`` lets it through
    # to the same-day rule, 2 * 14400 >= 0: 1.0).
    "zero-length-in-progress-with-stop": lambda: _with(
        _task(1, 2, percent=50, start="08:00:00", finish="08:00:00"), stop=_at(2, "12:00:00")
    ),
}


@pytest.mark.parametrize("case", [*NOTHING, "excel-item-no-percent"])
def test_no_stop_no_span(case: str) -> None:
    """50 % with no Stop stored: nothing drawn, never a guess (LAW 2); 0 %; an Excel list's item
    (no percent); an in-progress SUMMARY with a Stop, in a file that says nothing of the work under
    it (its Stop is the earliest under it, no measure of it: ADR-0598); a task of no length (Start
    == Finish), not a milestone, in progress with a Stop — each: no done part, no span, no
    ``progress``, no legend entry.

    Red under mutant 3 (the calendar guess ``percent / 100`` where no Stop is stored) and lens B's
    MU (``finish < start`` in the guard: ``zero-length-in-progress-with-stop``)."""
    if case == "excel-item-no-percent":
        it = op.OnePagerItem("Lane A", "Row", dt.date(2026, 3, 2), dt.date(2026, 3, 6), 2)
        lay = op.build_layout([it], TODAY, "t")
    else:
        it, lay = _one(NOTHING[case]())
    if case == "zero-length-in-progress-with-stop":
        assert it.start == it.finish and it.shape == "task" and not it.milestone
        assert it.percent == 50.0
    assert it.done_part is None
    (p,) = lay.items
    assert p.progress_x is None and p.progress is None and p.done_part is None
    assert "progress" not in _kinds(lay)


# --- the whole bar -------------------------------------------------------------------------------


def _complete_slide(case: str) -> tuple[Any, Any, op.Window | None]:
    window: op.Window | None = None
    if case == "complete":
        task = _task(1, 2, last=6, percent=100)
    elif case == "complete-summary":
        task = _with(_task(1, 2, last=6, percent=100), summary=True)
    elif case == "ninety-nine-stop-at-finish":
        task = _with(_task(1, 2, last=6, percent=99), stop=_at(6, "17:00:00"))
    else:  # the bar's right end within 3 pt of a window's LEFT edge: relocated inside it
        task = _task(1, 2, last=16, percent=100)
        window = (dt.date(2026, 3, 16), dt.date(2026, 3, 31))
    it, lay = _one(task, window=window)
    return it, lay, window


COMPLETE = ("complete", "complete-summary", "ninety-nine-stop-at-finish", "complete-relocated")


@pytest.mark.parametrize("case", COMPLETE)
def test_complete_is_the_whole_bar_exactly(case: str) -> None:
    """A complete task is shaded to EXACTLY its drawn right end, its check drawn, and a COMPLETE
    SUMMARY as it (lead note, 2026-12-28, ADR-0598: WAS no done part, no span and no legend entry
    to 3.0.0; its check is unchanged); a task 99 % done whose
    Stop is its Finish instant (the 24 h file's 302 / 385) is the whole bar with no check.

    TEETH: a complete bar whose right end lies within 3 pt of a window's LEFT edge is RELOCATED
    to ``(x0, x0 + 3)``, so ``a + 1.0 * (b - a) = b < p.x1`` — red under the mutant with no
    ``part >= 1.0`` branch in ``progress_x`` (the builder's notes name which cases went red)."""
    it, lay, window = _complete_slide(case)
    (p,) = lay.items
    assert it.done_part == 1.0 and p.done_part == 1.0
    assert p.progress_x == p.x1
    assert p.done is (case != "ninety-nine-stop-at-finish")
    assert "progress" in _kinds(lay)
    if case == "complete-relocated":
        assert window is not None
        assert _x(lay, it.finish) == lay.x0 and p.x0 == lay.x0 and p.x1 == lay.x0 + 3
        assert _x(lay, it.finish) < p.x1


# --- the window --------------------------------------------------------------------------------

WINDOW: op.Window = (dt.date(2026, 3, 16), dt.date(2026, 3, 24))
#: A 30 % bar 3/2 08:00 to 3/27 17:00 (25 drawn days, den 25 d 9 h = 2192400 s) cut at both edges
#: of ``WINDOW``; its Stop at 17:00 on these days, and its done part worked by hand (L-15).
STOPS = {"before-the-window": 10, "inside-the-window": 20, "past-the-window": 26}
STOP_PART = {
    "before-the-window": 0.32,  # 723600 / 2192400 * 25 = 8.25 -> k 8: 8 / 25, done on 3/10
    "inside-the-window": 0.72,  # 1587600 / 2192400 * 25 = 18.10 -> k 18: 18 / 25, done on 3/20
    "past-the-window": 0.96,  # 2106000 / 2192400 * 25 = 24.01 -> k 24: 24 / 25, done on 3/26
}


def _windowed_task(stop_day: int) -> str:
    return _with(_task(1, 2, last=27, percent=30), stop=_at(stop_day, "17:00:00"))


@pytest.mark.parametrize("slide", ["timeline", "compare"])
@pytest.mark.parametrize("case", list(STOPS))
def test_the_window_decides_in_days(case: str, slide: str) -> None:
    """A 30 % bar 3/2 to 3/27 under the window 3/16 to 3/24: its done point BEFORE the window's
    first day draws nothing and no legend entry; inside it, the test's own x; past the window's
    last day, exactly the bar's drawn right end. The same three on the Compare slide's CURRENT bar.

    Red on the tree before D2a; the "decided by points" mutant is the corner test's teeth."""
    task = _windowed_task(STOPS[case])
    part = STOP_PART[case]
    stop = _at(STOPS[case], "17:00:00")
    num = {10: 723600, 20: 1587600, 26: 2106000}[STOPS[case]]
    assert _seconds(_at(2), _at(27, "17:00:00"), stop) == (num, 2192400, 25)  # the printed dates
    if slide == "timeline":
        it, lay = _one(task, window=WINDOW)
        p = _placed(lay, "1")
    else:
        prior, current = _pair(_mspdi(_task(1, 2, last=27, percent=30)), _mspdi(task), None)
        doc, _gone = oc.window_compare(oc.compare_onepager_docs(prior, current), WINDOW)
        lay = oc.build_compare_layout(doc, TODAY, "t", window=WINDOW)
        p = _placed(lay, "1")
        (it,) = current.items
    assert it.done_part == part and p.done_part == part
    if case == "before-the-window":
        assert p.progress_x is None and p.progress is None
        assert "progress" not in _kinds(lay)
        return
    assert "progress" in _kinds(lay) and p.progress == 30.0
    if case == "past-the-window":
        assert p.progress_x == p.x1
        return
    x = _expected_x(lay, it.start, it.finish, part)
    assert p.progress_x is not None and abs(p.progress_x - x) < 1e-9 and p.x0 < x < p.x1


def _corner(x0_day_offset: int = 0) -> tuple[op.OnePagerItem, Any, op.Window]:
    window: op.Window = (dt.date(2026, 3, 2), dt.date(2027, 3, 1))  # 365 days
    it = op.OnePagerItem(
        "Lane A",
        "Corner",
        dt.date(2026, 3, 1),
        dt.date(2026, 3, 2),  # two calendar days, starting the day before the window
        2,
        uid="7",
        percent=50.0,
        shape="task",
        done_part=0.9,
    )
    return it, op.build_layout([it], dt.date(2026, 6, 1), "t", window=window), window


def test_a_floored_bar_cut_at_the_window_s_left_edge_is_decided_in_days() -> None:
    """THE ONE CORNER [RA-07]: a bar floored to 3 pt and cut at the window's LEFT edge. In days its
    done point (0.9 of one day) is not past the window's first day — hidden; in points ``a + 0.9 *
    3`` lies past the drawn left end — a sliver. The DAYS decide: nothing drawn, no legend entry.
    (It never occurs on the SSI pair: 0 floored-and-cut of the pair's windowed bars, re-counted in
    the builder's notes.)

    Red under the mutant deciding by points (``a + part * (b - a) > drawn[0]``)."""
    it, lay, window = _corner()
    (p,) = lay.items
    a, b = _x(lay, it.start), _x(lay, it.finish)
    assert b - a < 3 and it.start < window[0]  # floored, and cut at the left edge
    assert a + 0.9 * 3 > p.x0  # the points would draw a sliver
    assert p.progress_x is None and p.progress is None and p.done_part == 0.9
    assert "progress" not in _kinds(lay)


# --- the legend and the span are one computation -----------------------------------------------


def _every_slide() -> dict[str, Any]:
    out: dict[str, Any] = {}
    for case in HAND:
        out[case] = _one(_hand_task(case))[1]
    for case, make in NOTHING.items():
        out[case] = _one(make())[1]
    for case in (
        "complete",
        "complete-summary",
        "ninety-nine-stop-at-finish",
        "complete-relocated",
    ):
        out[case] = _complete_slide(case)[1]
    for case, day in STOPS.items():
        out[f"window-{case}"] = _one(_windowed_task(day), window=WINDOW)[1]
    out["corner"] = _corner()[1]
    out["compare"] = _shaded_pair()[2]
    return out


def test_the_legend_and_the_span_are_one_computation() -> None:
    """On every slide above and the Compare slide: a ``progress`` legend entry exactly when some
    item has a ``progress_x``. It includes ``fifty-no-stop`` — a slide whose only in-progress item
    is 0 < % < 100 with NO Stop — so the mutant "the legend when any item carries a percent"
    turns it red."""
    slides = _every_slide()
    assert "fifty-no-stop" in slides
    for name, lay in slides.items():
        drawn = any(p.progress_x is not None for p in lay.items)
        assert drawn == ("progress" in _kinds(lay)), name


# --- the Compare slide ---------------------------------------------------------------------------


def _shaded_pair() -> tuple[op.OnePagerDoc, op.OnePagerDoc, Any, oc.CompareDoc]:
    """PRIOR and CURRENT: 1 MATCHED and moved, 2 MATCHED and unchanged — each with a DIFFERENT Stop
    on the two sides — 3 ADDED (in progress, a Stop), 4 REMOVED (in progress, a Stop), 5 a CURRENT
    milestone the file marks, 50 %, 6 a COMPLETE SUMMARY and 7 a complete task, on both sides."""
    complete = _with(_task(6, 23, last=27, percent=100), summary=True) + _task(
        7, 16, last=18, percent=100
    )
    prior = _mspdi(
        _with(_task(1, 2, last=6, percent=40), stop=_at(3, "17:00:00"))
        + _with(_task(2, 9, last=13, percent=40), stop=_at(10, "17:00:00"))
        + _with(_task(4, 16, last=20, percent=40), stop=_at(17, "17:00:00"))
        + _with(_task(5, 23, last=23, percent=50), ms=True)
        + complete
    )
    current = _mspdi(
        _with(_task(1, 2, last=9, percent=60), stop=_at(5, "17:00:00"))
        + _with(_task(2, 9, last=13, percent=70), stop=_at(12, "12:00:00"))
        + _with(_task(3, 16, last=20, percent=20), stop=_at(18, "17:00:00"))
        + _with(_task(5, 23, last=23, percent=50), ms=True)
        + complete
    )
    p, c = _pair(prior, current, None)
    doc = oc.compare_onepager_docs(p, c)
    return p, c, oc.build_compare_layout(doc, TODAY, "t"), doc


#: ``(uid, CURRENT's done part)``, worked by hand (L-15) from ``_shaded_pair``'s CURRENT dates.
COMPARE_CASES: dict[str, tuple[str, float | None]] = {
    # 3/2 08:00 to 3/9 17:00, Stop 3/5 17:00: 291600 / 637200 * 7 = 3.20 -> k 3: 3 / 7.
    "matched-moved": ("1", 0.428571),
    # 3/9 08:00 to 3/13 17:00, Stop 3/12 12:00: 273600 / 378000 * 4 = 2.90 -> k 3: 3 / 4 (PRIOR's
    # Stop 3/10 17:00: 118800 / 378000 * 4 = 1.26 -> k 1: 0.25 — a row built from PRIOR fails).
    "matched-unchanged": ("2", 0.75),
    # 3/16 08:00 to 3/20 17:00, Stop 3/18 17:00: 205200 / 378000 * 4 = 2.17 -> k 2: 2 / 4.
    "added": ("3", 0.5),
    "removed": ("4", None),
    "current-milestone": ("5", None),
    "complete-summary": ("6", 1.0),  # lead note (2026-12-28, ADR-0598): WAS None (A176's L-1)
    "complete": ("7", 1.0),  # the whole bar, exactly
}


@pytest.mark.parametrize("case", list(COMPARE_CASES))
def test_the_compare_slide_shades_the_current_bar_only(case: str) -> None:
    """The Compare slide shades the CURRENT bar only: an ADDED row at its done part; a MATCHED row
    — moved or unchanged — at CURRENT's done part (PRIOR's Stop differs, so a row built from
    PRIOR fails); a REMOVED row (a ghost only) and a current milestone nothing; a complete task, and
    a COMPLETE SUMMARY since 3.1.0 (ADR-0598), exactly its drawn right end. The compared row carries
    CURRENT's percent and done part, the matched rows too (built by keyword).

    Red on the tree before D2a."""
    _p, current, lay, doc = _shaded_pair()
    uid, part = COMPARE_CASES[case]
    p = _placed(lay, uid)
    (row,) = [r for r in doc.rows if r.uid == uid]
    cur = {it.uid: it for it in current.items}
    if case in ("removed", "current-milestone"):
        assert p.progress_x is None and p.progress is None and p.done_part is None
        if case == "removed":
            assert row.current_percent is None and row.current_done_part is None
        else:
            assert row.current_percent == 50.0 and row.current_done_part is None
        return
    assert row.current_done_part == part == cur[uid].done_part
    assert row.current_percent == cur[uid].percent
    assert p.done_part == part and p.progress == cur[uid].percent
    x = _expected_x(lay, cur[uid].start, cur[uid].finish, part)
    assert p.progress_x is not None and abs(p.progress_x - x) < 1e-9
    assert p.x0 is not None and p.x1 is not None and p.x0 <= p.progress_x <= p.x1
    if part == 1.0:
        assert p.progress_x == p.x1  # exactly the drawn right end, never re-derived


def _moved_start_pair() -> tuple[op.OnePagerDoc, Any, oc.CompareDoc]:
    """E-10-F2: a MATCHED pair whose START moved — 1 starts two days LATER in CURRENT (3/2 -> 3/4),
    2 two days EARLIER (3/18 -> 3/16) — each shaded in CURRENT on a Stop of its own and 40 % done
    in PRIOR on another. ``_shaded_pair``'s tasks move their FINISH only, so a slide that works
    the CURRENT span from the PRIOR start cannot be seen in it."""
    prior = _mspdi(
        _with(_task(1, 2, last=9, percent=40), stop=_at(3, "17:00:00"))
        + _with(_task(2, 18, last=26, percent=40), stop=_at(19, "17:00:00"))
    )
    current = _mspdi(
        _with(_task(1, 4, last=12, percent=60), stop=_at(8, "17:00:00"))
        + _with(_task(2, 16, last=24, percent=60), stop=_at(21, "17:00:00"))
    )
    p, c = _pair(prior, current, None)
    doc = oc.compare_onepager_docs(p, c)
    return c, oc.build_compare_layout(doc, TODAY, "t"), doc


def test_a_matched_row_whose_start_moved_is_shaded_from_the_current_start() -> None:
    """The Compare slide shades the CURRENT bar from the CURRENT bar's own start: ``a`` is the x
    of CURRENT's start, never PRIOR's (a bar that moved its start is drawn, and shaded, where
    CURRENT has it). By hand (L-15), in the file's instants:

    * 1: CURRENT 3/4 08:00 to 3/12 17:00, Stop 3/8 17:00 — 4 d 9 h of 8 d 9 h, ``num`` 378000 s,
      ``den`` 723600 s, 8 drawn days: 378000 / 723600 x 8 = 4.18 -> k 4 -> 4 / 8 = 0.5.
    * 2: CURRENT 3/16 08:00 to 3/24 17:00, Stop 3/21 17:00 — ``num`` 464400 s, ``den`` 723600 s,
      8 days: 464400 / 723600 x 8 = 5.13 -> k 5 -> 5 / 8 = 0.625.

    Each expected x is the test's own arithmetic on CURRENT's dates (:func:`_expected_x`), and is
    shown to differ from the same arithmetic on PRIOR's start by more than a point — so a bar
    shaded from the PRIOR start cannot pass it.

    Red under the mutant that works ``a`` from ``prior_start`` on the Compare slide (the E-10
    verifier's m7): 33 population cases, 300 + 173 tests and the SSI pair all passed it."""
    current, lay, doc = _moved_start_pair()
    cur = {it.uid: it for it in current.items}
    assert _seconds(_at(4), _at(12, "17:00:00"), _at(8, "17:00:00")) == (378000, 723600, 8)
    assert _seconds(_at(16), _at(24, "17:00:00"), _at(21, "17:00:00")) == (464400, 723600, 8)
    moved = {r.uid: (r.prior_start, r.current_start) for r in doc.rows}
    assert moved == {
        "1": (dt.date(2026, 3, 2), dt.date(2026, 3, 4)),
        "2": (dt.date(2026, 3, 18), dt.date(2026, 3, 16)),
    }
    for uid, part in (("1", 0.5), ("2", 0.625)):
        (row,) = [r for r in doc.rows if r.uid == uid]
        assert row.current_done_part == part == cur[uid].done_part
        p = _placed(lay, uid)
        x = _expected_x(lay, cur[uid].start, cur[uid].finish, part)
        assert p.progress_x is not None and abs(p.progress_x - x) < 1e-9, (uid, p.progress_x, x)
        assert row.prior_start is not None
        wrong = _expected_x(lay, row.prior_start, cur[uid].finish, part)
        assert abs(x - wrong) > 1.0, (uid, "the start moved by too little to tell the two apart")


def test_the_shading_legend_says_the_operators_words() -> None:
    """E-10-F3: the legend's entry for a shaded bar reads "Shaded: work done" — NOT "% complete":
    the shading ends at a date of the file, so a task 51 % complete can be 74 % shaded. The sentence
    is written HERE, from the ruling, never read from the product; it is pinned on the Timeline
    slide, on the Compare slide and as the constant the exporters and the page read.

    Red under ``PROGRESS_LEGEND = "Shaded: % complete"`` (the wording PLAN-R rejects), which the
    345 tests of the report area all passed.

    Lead note (2026-12-28, ADR-0598): WAS "Shaded: work done through the Stop date", the words the
    operator settled (A176; PLAN-R 1.1); a summary's shading does not end at its Stop."""
    words = "Shaded: work done"
    assert words == op.PROGRESS_LEGEND
    timeline = _one(_hand_task("ten-day-90-stop-1300-last-day"))[1]
    compare = _shaded_pair()[2]
    for name, lay in (("timeline", timeline), ("compare", compare)):
        entries = [e.label for e in lay.legend if e.kind == "progress"]
        assert entries == [words], (name, entries)
        # lead note: LODESTAR 2.10 has an entry of its own for the NUMBER after a name (R-A195-20):
        # the SHADING's still may not say "% complete", and no other entry does
        said = [(e.kind, e.label) for e in lay.legend if "% complete" in e.label]
        assert said == [("percent", "The file's own % complete")], name


def test_the_comparison_as_plain_data_carries_the_current_done_part() -> None:
    """``compare_json`` dumps a MATCHED and an ADDED row with their CURRENT done part as a float.

    Red on the tree before D2a (no such key)."""
    _p, _c, _lay, doc = _shaded_pair()
    back = json.loads(json.dumps(oc.compare_json(doc)))
    rows = {r["uid"]: r for r in back["rows"]}
    assert rows["1"]["status"] != oc.UNCHANGED and rows["1"]["current_done_part"] == 0.428571
    assert rows["2"]["current_done_part"] == 0.75  # by hand: COMPARE_CASES
    assert rows["3"]["status"] == oc.ADDED and isinstance(rows["3"]["current_done_part"], float)
    assert rows["4"]["current_done_part"] is None


# --- the extra fields (LAW 1) ------------------------------------------------------------------

#: Stored text that must reach a label RAW (each painter escapes it as it does a name).
MARKS = "&lt;b&gt;&amp;&quot;&apos;"
RAW = "<b>&\"'"


def test_the_extras_reach_no_label_and_the_items_table_carries_them_in_selection_order() -> None:
    """LODESTAR 2.7 (build 2, item 10 — the operator: added fields go to the Excel export, not to
    the PowerPoint or the PDF): a label is the item's own — a bar's NAME (its dates at its ends),
    a milestone's ``Name (date)`` — and carries no selected field's value, however long. The
    values go to the items table, one column per field in SELECTION order (Stage before Phase
    here), raw; a field the task holds no value for is an empty cell.

    LEAD NOTE (anti-weakening, ADR-0564): this was
    ``test_the_extras_follow_the_whole_label_in_selection_order_and_skip_empty_values`` (2.5: the
    values followed the label as `` · <label> <value>``). The label half is INVERTED by the
    operator's request; the selection order, the raw values and the skipped empty value are now
    asserted on the items table (the Excel export's), where the fields go. Red on the 2.6 tree
    (``abc21c37``): the labels carried the extras."""
    long_tag = "x" * 120
    data = _mspdi(
        _task(1, 2, last=6, tag=MARKS)
        + _with(_task(2, 9, tag=MARKS), ms=True)
        + _task(3, 16, last=20, stores=(TEXT3,))
        + _task(4, 23, last=27, tag=long_tag),
        defs=APART,
    )
    doc = _doc(data, (STAGE, PHASE))
    lay = op.build_layout(doc.items, TODAY, "t", extra_fields=doc.extra_fields)
    labels = dict(doc.extra_fields)
    stage, phase = labels[STAGE], labels[PHASE]
    by = {p.uid: p for p in lay.items}
    assert by["1"].label == "Activity 1"
    assert by["2"].label == f"Activity 2 ({op.mdy(dt.date(2026, 3, 9))})"
    assert by["3"].label == "Activity 3"
    assert by["4"].label == "Activity 4"
    for p in lay.items:
        shown = p.label + "".join(p.lines)
        assert stage not in shown and phase not in shown and RAW not in shown, p.uid
        assert long_tag not in shown, p.uid
    table = op.onepager_tableset(doc).tables[0]
    head = list(table.headers)
    assert head.index(stage) + 1 == head.index(phase)  # selection order: Stage, then Phase
    got = {
        str(r[head.index("Unique ID")]): (r[head.index(stage)], r[head.index(phase)])
        for r in table.rows
    }
    assert got == {
        "1": (f"S1{RAW}", f"P1{RAW}"),
        "2": (f"S2{RAW}", f"P2{RAW}"),
        "3": ("S3", None),  # no Phase value: an empty cell
        "4": (f"S4{long_tag}", f"P4{long_tag}"),
    }


def test_a_field_not_selected_never_reaches_a_label() -> None:
    """LAW 1: a task's value in a field NOT selected (Owner, and Stage while only Phase is) is in
    no field of either slide's layout — and, since LODESTAR 2.7 (item 10), the SELECTED Phase is
    in none either; both tables the Excel export writes carry Phase and never the unselected.

    Red on the tree before D2a (``build_layout`` takes no ``extra_fields`` there). The mutant that
    appends every stored extra cannot reach it — ``document()`` stores only the selected keys — so
    its teeth are the hand-built item of
    :func:`test_an_unselected_extra_held_by_a_hand_built_item_never_reaches_a_label`.

    LEAD NOTE (anti-weakening, ADR-0564): the positive control "P1x is in a label" (2.5) is
    INVERTED by item 10 — P1x is now in no layout — and moved to the Timeline's and Compare's
    items tables, where the same grep for the unselected values runs (the LAW 1 half kept)."""
    prior, current = _pair(_chain(3), _chain(3, tag="x"), None, current_extras=(PHASE,))
    tl = op.build_layout(current.items, TODAY, "t", extra_fields=current.extra_fields)
    cp = oc.build_compare_layout(oc.compare_onepager_docs(prior, current), TODAY, "t")
    for lay in (op.layout_json(tl), oc.compare_layout_json(cp)):
        text = json.dumps(lay)
        assert UNSELECTED not in text and "S1x" not in text and "P1x" not in text
    for ts in (
        op.onepager_tableset(current),
        oc.compare_tableset(oc.compare_onepager_docs(prior, current)),
    ):
        cells = repr([t.rows for t in ts.tables])
        assert "P1x" in cells  # the grep sees the selected field where it goes
        assert UNSELECTED not in cells and "S1x" not in cells


def test_an_unselected_extra_held_by_a_hand_built_item_never_reaches_a_label() -> None:
    """LAW 1, at the functions a label and a table row are built by: an item that HOLDS a value
    of a field not selected (built by hand — ``document()`` stores only the selected keys, so no
    file reaches this) shows nothing of either field in a label (LODESTAR 2.7, item 10: no label
    carries an extra), on the Timeline and on the Compare slide; the items tables, which read by
    the selected KEYS, carry the selected value and never the unselected one.

    LEAD NOTE (anti-weakening, ADR-0564): this asserted ``extras_text`` (removed with item 10:
    nothing paints an extra now) and a label ending ``" · Phase P1x"``. The unselected half is
    kept on the labels and MOVED to the two items tables, the one place an extra is written from
    an item (``onepager_tableset``'s and ``compare_tableset``'s by-key reads). Red under a mutant
    of either table reading every held extra (``tuple(v for _k, v in it.extras)``)."""
    phase = ((PHASE, "Phase"),)
    held = ((PHASE, "P1x"), (OWNER, UNSELECTED))
    it = op.OnePagerItem(
        "Lane A", "Activity 1", dt.date(2026, 3, 2), dt.date(2026, 3, 6), 2, uid="1", extras=held
    )
    tl = op.build_layout([it], TODAY, "t", extra_fields=phase)
    (p,) = tl.items
    assert p.label == "Activity 1" and "P1x" not in p.label and UNSELECTED not in p.label
    doc = replace(_doc(_mspdi(_task(1, 2, last=6)), (PHASE,)), items=(it,), extra_fields=phase)
    timeline = repr(op.onepager_tableset(doc).tables[0].rows)
    assert "P1x" in timeline and UNSELECTED not in timeline
    prior, current = _pair(_chain(3), _chain(3, tag="x"), None, current_extras=(PHASE,))
    leaky = tuple(replace(i, extras=(*i.extras, (OWNER, UNSELECTED))) for i in current.items)
    current = replace(current, items=leaky)
    cd = oc.compare_onepager_docs(prior, current)
    cp = oc.build_compare_layout(cd, TODAY, "t")
    assert all("P1x" not in q.label and UNSELECTED not in q.label for q in cp.items)
    compared = repr(oc.compare_tableset(cd).tables[0].rows)
    assert "P1x" in compared and UNSELECTED not in compared


# --- the driving-slack run ---------------------------------------------------------------------


def _added_prior() -> bytes:
    """The chain without task 1: CURRENT's 1 is ADDED, with a slack."""
    return _mspdi(_task(2, 3, percent=50) + _task(3, 5, after=2, percent=0) + _task(4, 6, after=3))


def _slack_doc(case: str) -> oc.CompareDoc:
    if case == "mixed":
        _p, c = _pair(_chain(3), _chain(3, target_day=9), 4, show=True)
        return oc.compare_onepager_docs(_excel(EXCEL_ROWS), c)
    if case == "change-on-show-off":
        p, c = _pair(_chain(3), _chain(3, target_day=9), 4, show=False)
        p2, c2 = ls.switch(p, c, show=False, change=True)
        assert p2 is not None and c2 is not None
        return oc.compare_onepager_docs(p2, c2)
    pairs: dict[str, tuple[bytes, bytes, int, bool]] = {
        "target": (_chain(3), _chain(3, target_day=9), 4, True),
        "change": (_chain(3), _chain(3, target_day=9), 4, True),
        "zero-change": (_chain(3), _chain(3), 4, True),
        "negative": (_chain(3), _chain(3, target_day=4), 4, True),
        "added": (_added_prior(), _chain(3), 4, True),
        "removed": (_chain(3), _added_prior(), 4, True),
        "prior-refusal": (
            _mspdi(_chain_tasks().split("<Task><UID>4</UID>")[0]),
            _chain(3),
            4,
            True,
        ),
        "two-day-lengths": (_chain(3), _mspdi(_chain_tasks(), TEN), 4, True),
        "show-off": (_chain(3), _chain(3, target_day=9), 4, False),
        "summary-target": (_chain(3), _summary_target(), 9, True),
    }
    prior, current, target, show = pairs[case]
    p, c = _pair(prior, current, target, show=show)
    return oc.compare_onepager_docs(p, c)


def _no_target_tasks() -> str:
    """The chain without its task 4: PRIOR's target is refused (``unknown``)."""
    return _chain_tasks().split("<Task><UID>4</UID>")[0]


def _summary_target() -> bytes:
    return _mspdi(_chain_tasks() + _with(_task(9, 2, last=6), summary=True))


#: ``(case, uid, run)`` — each worked by hand from ``_chain``'s docstring: with 2 on Tuesday the
#: slacks are 1:1, 2:1, 3:0 (4 the target); with 4 on the next Monday each grows a day; with 4 on
#: Wednesday, 3 (Thursday) is two days late (-2) and 2 and 1 one (-1).
SLACK_CASES = [
    ("target", "4", "DS 0.00 d (target)"),
    ("change", "2", "DS 2.00 d (was 1.00 d, +1.00 d)"),
    ("change", "3", "DS 1.00 d (was 0.00 d, +1.00 d)"),
    ("zero-change", "1", "DS 1.00 d (was 1.00 d, +0.00 d)"),
    ("negative", "3", f"DS {MINUS}2.00 d (was 0.00 d, {MINUS}2.00 d)"),
    ("added", "1", "DS 1.00 d"),
    ("removed", "1", ""),
    ("prior-refusal", "1", "DS 1.00 d"),
    # the value is ``driving_slack``'s on a 600-minute day (stage B's, not this test's): the run
    # has no "was" — no change is set beside a value counted in another day length
    ("two-day-lengths", "3", "DS 0.20 d"),
    ("show-off", "2", ""),
    ("change-on-show-off", "2", ""),
    ("mixed", "2", ""),
    ("summary-target", "2", ""),
]


@pytest.mark.parametrize("case,uid,run", SLACK_CASES)
def test_the_slack_run_reads_as_the_plan_says(case: str, uid: str, run: str) -> None:
    """The run after a Compare row's label: the target's own ``DS 0.00 d (target)``; with "show
    the change" on, ``DS v (was p, ±c)`` (a zero change ``+0.00 d``); a negative value with
    U+2212 and no ASCII hyphen anywhere; an ADDED row, a PRIOR whose target is refused, and two
    day lengths ``DS v``; a REMOVED row, "show" off (whatever the change switch), a mixed pair and
    a SUMMARY target (no values) none. The placed row carries the same run.

    Red on the tree before D2a (no ``slack_run``)."""
    doc = _slack_doc(case)
    (row,) = [r for r in doc.rows if r.uid == uid]
    assert oc.slack_run(row, doc) == run
    assert "-" not in run
    lay = oc.build_compare_layout(doc, TODAY, "t")
    assert _placed(lay, uid).slack == run
    assert ("slack" in _kinds(lay)) == any(p.slack for p in lay.items)


def _unflagged_target() -> bytes:
    """The chain with its target, 4, NOT flagged — so it is no drawn row — and named the
    left-out sentinel."""
    four = _task(4, 6, after=3, name=LEFT_OUT).replace(
        "<ExtendedAttribute><FieldID>188743752</FieldID><Value>1</Value></ExtendedAttribute>", ""
    )
    return _mspdi(_chain_tasks().split("<Task><UID>4</UID>")[0] + four)


def test_the_slack_legend_names_the_target_only_while_it_is_selected() -> None:
    """LAW 1 (G49): the legend names the target while it is a DRAWN row of CURRENT; a target that is
    SET but not drawn (unflagged: ``target_name == ""``) reads ``DS: driving slack to Unique ID 4
    (working days)`` — never ``… to  (working days)`` [RA-04] — and the unflagged task's name is
    in no field of the layout.

    Red under mutant 4 (the target's name whatever its selection) and on the tree before D2a."""
    doc = _slack_doc("change")
    lay = oc.build_compare_layout(doc, TODAY, "t")
    (entry,) = [e for e in lay.legend if e.kind == "slack"]
    assert entry.label == "DS: driving slack to Activity 4 (working days)"
    p, c = _pair(_unflagged_target(), _unflagged_target(), 4, show=True)
    doc = oc.compare_onepager_docs(p, c)
    assert c.slack is not None and c.slack.target == 4 and c.slack.target_name == ""
    lay = oc.build_compare_layout(doc, TODAY, "t")
    (entry,) = [e for e in lay.legend if e.kind == "slack"]
    assert entry.label == "DS: driving slack to Unique ID 4 (working days)"
    assert all("to  (" not in e.label for e in lay.legend)
    assert LEFT_OUT not in json.dumps(oc.compare_layout_json(lay))


def test_two_day_lengths_put_the_day_sentence_beside_the_slide() -> None:
    """The two files count a day differently (480 and 600 minutes) and a run is drawn: the
    layout's notes carry ``slack_day_note`` — the page shows it beside the slide. With "show"
    off no run is drawn and the notes do not carry it.

    Red on the tree before D2a (the notes never held it)."""
    doc = _slack_doc("two-day-lengths")
    note = oc.slack_day_note(doc)
    assert note
    assert note in oc.build_compare_layout(doc, TODAY, "t").notes
    p, c = _pair(_chain(3), _mspdi(_chain_tasks(), TEN), 4, show=False)
    off = oc.compare_onepager_docs(p, c)
    assert oc.slack_day_note(off) == note
    assert note not in oc.build_compare_layout(off, TODAY, "t").notes


@pytest.mark.parametrize("n", [200, 255, 1000])
def test_a_long_target_name_stays_on_the_slide(n: int) -> None:
    """A drawn target with a name of ``n`` characters: the page oracle finds nothing off the slide,
    the slack entry lies inside the slide, the 200- and 255-character entries carry the name, the
    1000-character one reads ``Unique ID 4``; the legend never drops below its smallest normal
    size.

    Red on the tree before D2a (no slack entry at all)."""
    name = ("Long target " * 100)[:n]
    tasks = _chain_tasks().replace("<Name>Activity 4</Name>", f"<Name>{name}</Name>")
    p, c = _pair(_mspdi(tasks), _mspdi(tasks), 4, show=True)
    lay = oc.build_compare_layout(oc.compare_onepager_docs(p, c), TODAY, "t")
    assert not [f for f in faults(lay) if f.kind == "off_slide"]
    (entry,) = [e for e in lay.legend if e.kind == "slack"]
    assert entry.x >= 0 and entry.x + entry.w <= lay.w
    if n < 1000:
        assert entry.label == f"DS: driving slack to {name} (working days)"
    else:
        assert entry.label == "DS: driving slack to Unique ID 4 (working days)"
    assert lay.legend_pt >= op.LEGEND_SIZES[-1]


def test_a_change_of_slack_alone_changes_no_status() -> None:
    """Rows 1-3 of ``_chain(3)`` against ``_chain(3, target_day=9)`` keep their dates while their
    slack grows a day: each is UNCHANGED and raises no flag (a row's status is never judged on
    slack or a done part). Row 4, whose finish moved, is not asserted. A pin: it passes on the
    tree before D2a."""
    doc = _slack_doc("change")
    rows = {r.uid: r for r in doc.rows}
    for uid in ("1", "2", "3"):
        assert rows[uid].status == oc.UNCHANGED
        assert rows[uid].slack_change_days is not None and rows[uid].slack_change_days > 0
        assert not any(f"Activity {uid}" in f for f in doc.flags)


def test_the_layout_json_carries_progress_slack_and_done_part() -> None:
    """``layout_json`` and ``compare_layout_json`` carry the four new keys on every item, with
    their values: a shaded Timeline bar, a Compare row with a run.

    Red on the tree before D2a."""
    it, lay = _one(_with(_task(1, 2, last=6, percent=40), stop=_at(4, "12:00:00")))
    (item,) = json.loads(json.dumps(op.layout_json(lay)))["items"]
    assert item["done_part"] == it.done_part and item["progress"] == 40.0
    assert isinstance(item["progress_x"], float) and item["slack"] == ""
    doc = _slack_doc("change")
    cp = json.loads(json.dumps(oc.compare_layout_json(oc.build_compare_layout(doc, TODAY, "t"))))
    assert all(set(op.ADDED_2_5_ITEMS) <= set(row) for row in cp["items"])
    assert {r["uid"]: r["slack"] for r in cp["items"]}["2"] == "DS 2.00 d (was 1.00 d, +1.00 d)"


def test_an_item_built_by_hand_with_a_percent_but_no_shape_is_shaded_whole_only_when_complete() -> (
    None
):
    """``shade_part``'s fourth parameter (A176's L-1): an item with no shape is not a schedule's —
    shaded whole at 100 % from its percent, nothing below; a schedule's item shades only the
    file's done part (a complete summary carries none: nothing)."""
    assert op.shade_part(False, 100.0, None, False) == 1.0
    assert op.shade_part(False, 50.0, 0.5, False) is None
    assert op.shade_part(False, 50.0, 0.5, True) == 0.5
    assert op.shade_part(False, 100.0, None, True) is None
    assert op.shade_part(True, 100.0, 1.0, True) is None
    assert op.shade_part(False, 0.0, 0.5, True) is None
    it = replace(
        op.OnePagerItem("A", "x", dt.date(2026, 3, 2), dt.date(2026, 3, 6), 2), percent=100.0
    )
    (p,) = op.build_layout([it], TODAY, "t").items
    assert p.progress_x == p.x1


# --- A176's addendum: exact microseconds (L-15a), whole days at the window (L-16) ---------------


def _micros(start: str, finish: str, stop: str) -> tuple[int, int, int]:
    """``(num, den, days)`` of the printed instants in MICROSECONDS — each from its own fields
    (days, seconds, microseconds), never the code's floor division — and the drawn bar's calendar
    days: the inputs of the hand arithmetic beside each literal below."""

    def us(d: dt.timedelta) -> int:
        return (d.days * 86400 + d.seconds) * 1_000_000 + d.microseconds

    a, b, s = _instant(start), _instant(finish), _instant(stop)
    return us(s - a), us(b - a), (b.date() - a.date()).days


#: A bar of HALF A SECOND across midnight — 3/3 23:59:59.7 to 3/4 00:00:00.2, 50 % — and its
#: Stop: ``(stop, (num, den, days) in microseconds, the done part)``, worked by hand. den =
#: 0.5 s = 500000 us (whole seconds would make it 0: a division by zero), days = 1 (3/3 to 3/4),
#: k = floor((2 * num * 1 + den) / (2 * den)).
SUB_SECOND = {
    # num = 5 h 0.3 s = 18000300000 us: k = floor(36001100000 / 1000000) = 36001 >= 1: 1.0.
    "stop-0500-next-day": ("2026-03-04T05:00:00", (18000300000, 500000, 1), 1.0),
    # num = 0.3 s = 300000 us: k = floor((600000 + 500000) / 1000000) = 1 = days: 1.0.
    "stop-at-midnight": ("2026-03-04T00:00:00", (300000, 500000, 1), 1.0),
    # num = 0.2 s = 200000 us: k = floor((400000 + 500000) / 1000000) = 0: nothing.
    "stop-before-midnight": ("2026-03-03T23:59:59.9", (200000, 500000, 1), None),
}


@pytest.mark.parametrize("case", list(SUB_SECOND))
def test_a_bar_of_under_a_second_across_midnight_is_measured_in_microseconds(case: str) -> None:
    """DEFECT A of the second D2a verify (A176's L-15a): the reader keeps a fraction of a second,
    so a bar of half a second across midnight has ``finish > start`` and, in whole seconds, a
    length of 0 — a ZeroDivisionError inside ``document()``, which the loader does not catch.
    In exact microseconds the document is built, its done part is the hand value, and the slide
    draws it (the whole 3-pt bar, exactly its drawn right end) or nothing.

    Red on the tree before this fix: ``stop-0500-next-day`` raises ZeroDivisionError,
    ``stop-at-midnight`` reads None (num 0 s); and under the mutant ``int(total_seconds())``."""
    stop, hand, want = SUB_SECOND[case]
    start, finish = "2026-03-03T23:59:59.7", "2026-03-04T00:00:00.2"
    assert _micros(start, finish, stop) == hand  # the printed instants
    task = _with(
        _task(1, 3, last=4, percent=50, start="23:59:59.7", finish="00:00:00.2"), stop=stop
    )
    it, lay = _one(task)
    assert (it.start, it.finish) == (dt.date(2026, 3, 3), dt.date(2026, 3, 4))
    assert it.done_part == want
    (p,) = lay.items
    assert p.done_part == want
    if want is None:
        assert p.progress_x is None and p.progress is None and "progress" not in _kinds(lay)
    else:
        assert p.progress_x == p.x1 and p.progress == 50.0 and "progress" in _kinds(lay)


#: X3 of the fix-2 verify, round 2: the instants are measured in MICROSECONDS, not milliseconds.
#: ``(start, finish, stop, (num, den, days) in microseconds, the done part)``, worked by hand.
SUB_MILLISECOND = {
    # 3/3 23:59:59.999700 to 3/4 00:00:00.000200: den = 500 us (0 whole ms: a division by zero),
    # days = 1. Stop 3/4 05:00: num = 5 h 300 us = 18000000300 us;
    # k = floor((2 * 18000000300 * 1 + 500) / (2 * 500)) = floor(36000001100 / 1000)
    #   = 36000001 >= 1: 1.0.
    "half-a-ms-bar-stop-0500": (
        "23:59:59.9997",
        "00:00:00.0002",
        "2026-03-04T05:00:00",
        (18000000300, 500, 1),
        1.0,
    ),
    # the same bar, Stop 3/4 00:00:00.000100: num = 400 us;
    # k = floor((800 + 500) / 1000) = 1 = days: 1.0.
    "half-a-ms-bar-stop-just-past-midnight": (
        "23:59:59.9997",
        "00:00:00.0002",
        "2026-03-04T00:00:00.0001",
        (400, 500, 1),
        1.0,
    ),
}


@pytest.mark.parametrize("case", list(SUB_MILLISECOND))
def test_a_bar_of_under_a_millisecond_is_measured_in_microseconds(case: str) -> None:
    """X3 of the fix-2 verify (round 2): ``_done_part``'s num / den in MILLISECONDS passed every
    test above (they use tenths of a second) — yet a bar of half a millisecond across midnight is 0
    whole milliseconds long: a ZeroDivisionError. In exact microseconds it is the hand value.

    Red under the mutant ``// dt.timedelta(milliseconds=1)`` (ZeroDivisionError, both cases) and
    under ``int(total_seconds())``."""
    start, finish, stop, hand, want = SUB_MILLISECOND[case]
    assert _micros(f"2026-03-03T{start}", f"2026-03-04T{finish}", stop) == hand
    task = _with(_task(1, 3, last=4, percent=50, start=start, finish=finish), stop=stop)
    it, lay = _one(task)
    assert it.done_part == want
    (p,) = lay.items
    assert p.done_part == want and p.progress_x == p.x1 and "progress" in _kinds(lay)


def test_a_tie_a_fraction_of_a_millisecond_away_is_decided_exactly() -> None:
    """X3's second case: a two-day bar 3/2 08:00:00 to 3/4 08:00:00.001, 50 %. den = 2 d 1 ms =
    172800001000 us, days = 2; the half-up tie (k = 1.5) is at num = 0.75 * den = 129600000750 us
    (3/3 20:00:00.000750). Stop 3/3 20:00:00.0009: num = 129600000900 us;
    k = floor((2 * 129600000900 * 2 + 172800001000) / (2 * 172800001000))
      = floor(691200004600 / 345600002000) = 2 = days: 1.0.
    In whole milliseconds (num 129600000, den 172800001): floor(691200001 / 345600002) = 1: 0.5.
    (Whole seconds land on 1.0 here too — this case pins the millisecond mutant only.)

    Red under the mutant ``// dt.timedelta(milliseconds=1)``."""
    start, finish, stop = (
        "2026-03-02T08:00:00",
        "2026-03-04T08:00:00.001",
        "2026-03-03T20:00:00.0009",
    )
    assert _micros(start, finish, stop) == (129600000900, 172800001000, 2)
    task = _with(
        _task(1, 2, last=4, percent=50, start="08:00:00", finish="08:00:00.001"), stop=stop
    )
    it, lay = _one(task)
    assert it.done_part == 1.0
    (p,) = lay.items
    assert p.done_part == 1.0 and p.progress_x == p.x1


#: A two-day bar 3/2 08:00:00 to 3/4 08:00:01 (den = 2 d 1 s = 172801 s = 172801000000 us), 50 %,
#: whose Stop lies a FRACTION of a second either side of the half-up tie: k = num / den * 2 is
#: 1.5 exactly at num = 1.5 * 172801 / 2 s = 129600.75 s (3/3 20:00:00.75).
FRACTIONAL_TIE = {
    # num = 1 d 12 h 0.9 s = 129600900000 us: num * 2 / den = 259201800000 / 172801000000 =
    # 1.5000017 > 1.5 -> k 2 = days: 1.0 (whole seconds, 129600 s: 1.49999 -> k 1: 0.5).
    "stop-0.9-s-past-the-whole-second": ("2026-03-03T20:00:00.9", 129600900000, 1.0),
    # num = 129600400000 us: 259200800000 / 172801000000 = 1.4999965 < 1.5 -> k 1: 1 / 2 = 0.5.
    "stop-0.4-s-past-the-whole-second": ("2026-03-03T20:00:00.4", 129600400000, 0.5),
}


@pytest.mark.parametrize("case", list(FRACTIONAL_TIE))
def test_a_fraction_of_a_second_decides_a_tie_exactly(case: str) -> None:
    """Lens A's ".9 s past a non-integer tie": the half-up tie of a two-day bar falls at 0.75 s
    past a whole second, so the fraction of the Stop decides it — 0.9 s past: k 2, the whole bar;
    0.4 s past: k 1, half the bar. Whole seconds cut both to the same 0.5.

    Red on the tree before this fix (``stop-0.9-s-past-the-whole-second`` read 0.5) and under the
    mutant ``int(total_seconds())``."""
    stop, num, want = FRACTIONAL_TIE[case]
    start, finish = "2026-03-02T08:00:00", "2026-03-04T08:00:01"
    assert _micros(start, finish, stop) == (num, 172801000000, 2)  # the printed instants
    task = _with(_task(1, 2, last=4, percent=50, finish="08:00:01"), stop=stop)
    it, lay = _one(task)
    assert it.done_part == want
    (p,) = lay.items
    assert p.done_part == want and "progress" in _kinds(lay)
    if want == 1.0:
        assert p.progress_x == p.x1
    else:
        x = _expected_x(lay, it.start, it.finish, want)
        assert p.progress_x is not None and abs(p.progress_x - x) < 1e-9
        assert p.x0 < p.progress_x < p.x1


def _ancient() -> str:
    """DEFECT B's bar: 1990-01-01 08:00 to 9000-01-01 08:00 at 50 %, its Stop one day in
    (1990-01-02 08:00). Drawn days, by hand: 7010 years (1990 to 8999) of 365 days = 2558650, and
    the leap years among them — 1752 divisible by 4 (2249 - 497), less 70 by 100 (89 - 19), plus
    18 by 400 (22 - 4): 1700 — so 2560350 days. num = 1 day, den = 2560350 days: k = floor(1 +
    1/2) = 1, and 1 / 2560350 = 3.9057e-07 rounds to 0.0 at six places: NO done part."""
    task = _task(1, 2, percent=50)
    out = task.replace(
        f"<Start>{_at(2)}</Start><Finish>{_at(2, '17:00:00')}</Finish>",
        "<Start>1990-01-01T08:00:00</Start><Finish>9000-01-01T08:00:00</Finish>",
    )
    assert out != task
    return _with(out, stop="1990-01-02T08:00:00")


def test_one_day_of_a_bar_of_2560350_days_is_no_done_part() -> None:
    """DEFECT B of the second D2a verify (A176's L-15a): ``k = 1`` of a bar of 2,560,350 days is
    ``1 / 2560350``, which rounds to ``0.0`` at six places. A part of 0.0 drew a zero-width span
    AND a "Shaded" legend entry, and wrote a record cell every door refuses. Now it is no done
    part: no span, no legend entry (the record's half: ``test_session_payload_done_part``).

    Red on the tree before this fix (``done_part`` 0.0) and under the mutant that drops ``if part >
    0``."""
    assert (dt.date(9000, 1, 1) - dt.date(1990, 1, 1)).days == 2560350  # the hand count above
    it, lay = _one(_ancient(), today=dt.date(1990, 6, 1))
    assert it.percent == 50.0 and it.done_part is None
    (p,) = lay.items
    assert p.done_part is None and p.progress_x is None and p.progress is None
    assert "progress" not in _kinds(lay)


#: A done point EXACTLY on the window's first day, and one day past it (A176's L-16):
#: ``(Stop day, the bar's last day, the window's first day, the done part, shown)``, each bar from
#: 3/2 08:00 to its last day at 08:00 (den = days * 86400 s), its Stop at 08:00, so num / den *
#: days = k EXACTLY.
WINDOW_DAY = {
    # 3 days; Stop 3/4: k = 2 * 3 / 3 = 2: 2 / 3 = 0.666667; the window opens on 3/4, day 2 of the
    # bar: the done point IS its first day -> nothing (0.666667 * 3 = 2.000001 > 2 would draw a
    # 1.4e-5-pt sliver and a legend entry by the 6th decimal).
    "k-2-of-3-on-the-first-day": (4, 5, 4, 0.666667, False),
    # 3 days; Stop 3/3: k 1: 0.333333; the window opens on 3/3, day 1 -> nothing (0.999999).
    "k-1-of-3-on-the-first-day": (3, 5, 3, 0.333333, False),
    # 4 days; Stop 3/4: k 2: 0.5; the window opens on 3/4, day 2 -> nothing (lens B's MB: 2.0).
    "k-2-of-4-on-the-first-day": (4, 6, 4, 0.5, False),
    # 3 days; Stop 3/4: k 2: 0.666667; the window opens on 3/3, day 1: the done point is ONE day
    # past it -> the span and the legend entry.
    "k-2-of-3-a-day-past-the-first-day": (4, 5, 3, 0.666667, True),
    # 6 days (3/2 to 3/8); Stop 3/4: k = 2 * 6 / 6 = 2: 2 / 6 = 0.333333, which rounds DOWN
    # (0.333333 * 6 = 1.999998 < 2); the window opens on 3/3, day 1: the done point is ONE day
    # past it -> the span and the legend entry (half up: 1.999998 + 0.5 -> 2 > 1; cut instead of
    # rounded, 1.999998 -> 1, not past day 1, would draw nothing — the first D2a fix's verifier).
    "k-2-of-6-rounds-down-a-day-past-the-first-day": (4, 8, 3, 0.333333, True),
}


@pytest.mark.parametrize("slide", ["timeline", "compare"])
@pytest.mark.parametrize("case", list(WINDOW_DAY))
def test_a_done_point_on_the_window_s_first_day_shows_nothing(case: str, slide: str) -> None:
    """A176's L-16: a bar cut at the window's left edge is decided in WHOLE DAYS. A done point
    exactly on the window's first day shows nothing — no span, no legend entry — whichever way
    the sixth decimal of its part fell (2 of 3 days rounds UP to 0.666667, 1 of 3 DOWN to
    0.333333; 2 of 4 is exact); a done point one day past it draws the span and the entry, also
    when its part rounded DOWN (2 of 6 days, 0.333333). On the Timeline and on the Compare slide's
    CURRENT bar.

    Red on the tree before this fix (``k-2-of-3-on-the-first-day``: a sliver and the legend),
    under the mutant that puts back the float compare (the same case), lens B's MB (``>=``:
    every ``on-the-first-day`` case) and the mutant that cuts ``part * days`` instead of
    rounding it, ``int(part * days)`` (``k-2-of-6-rounds-down-a-day-past-the-first-day``)."""
    stop_day, last, first, part, shown = WINDOW_DAY[case]
    days = last - 2
    hand = (stop_day - 2) * 86400, days * 86400, days
    assert _seconds(_at(2), _at(last), _at(stop_day)) == hand  # the printed instants
    window: op.Window = (dt.date(2026, 3, first), dt.date(2026, 4, 30))
    task = _with(_task(1, 2, last=last, percent=50, finish="08:00:00"), stop=_at(stop_day))
    if slide == "timeline":
        it, lay = _one(task, window=window)
    else:
        bare = _task(1, 2, last=last, percent=50, finish="08:00:00")
        prior, current = _pair(_mspdi(bare), _mspdi(task), None)
        doc, _gone = oc.window_compare(oc.compare_onepager_docs(prior, current), window)
        lay = oc.build_compare_layout(doc, TODAY, "t", window=window)
        (it,) = current.items
    p = _placed(lay, "1")
    assert it.done_part == part and p.done_part == part
    assert it.start < window[0] < it.finish  # cut at the window's LEFT edge
    if not shown:
        assert p.progress_x is None and p.progress is None
        assert "progress" not in _kinds(lay)
        return
    assert "progress" in _kinds(lay) and p.progress == 50.0
    x = _expected_x(lay, it.start, it.finish, part)
    assert p.progress_x is not None and abs(p.progress_x - x) < 1e-9 and p.x0 < x < p.x1


#: A part OFF the ``k / days`` grid (only a hand-made record carries one) on a 5-day bar 3/2 to
#: 3/7 under a window opening on 3/4 — day 2 of the bar, the cut: ``(the part, shown)``, worked by
#: hand at the nearest whole day, half up (A176's L-16).
OFF_GRID = {
    # 0.5 * 5 = 2.5 days: half up -> day 3 > 2: the span and the legend entry (half to even,
    # round(2.5) = 2, and a cut, int(2.5) = 2, would both draw nothing).
    "half-a-day-past-the-cut-rounds-up": (0.5, True),
    # 0.46 * 5 = 2.3 days: nearest day 2, not past 2: nothing (the float compare, 2.3 > 2, would
    # draw a span and the legend entry).
    "three-tenths-of-a-day-past-the-cut-rounds-down": (0.46, False),
}


@pytest.mark.parametrize("slide", ["timeline", "compare"])
@pytest.mark.parametrize("case", list(OFF_GRID))
def test_a_part_off_the_day_grid_is_decided_at_its_nearest_whole_day(case: str, slide: str) -> None:
    """A176's L-16, the hand-made record's half: a part that is not ``k / days`` of its bar is
    decided at its NEAREST whole day, half up — 2.5 days past the bar's start, under a window cut
    2 days in, shows (day 3); 2.3 days shows nothing (day 2, the window's first day). The part is
    put on the item by hand (the file's bar has no Stop, so ``document()`` gives it none). On the
    Timeline and on the Compare slide's CURRENT bar.

    Red under the mutants ``round(part * days)`` (half to even) and ``int(part * days)`` (a cut)
    on ``half-a-day-past-the-cut-rounds-up``, and under the float compare ``part * days > cut``
    on ``three-tenths-of-a-day-past-the-cut-rounds-down``."""
    part, shown = OFF_GRID[case]
    window: op.Window = (dt.date(2026, 3, 4), dt.date(2026, 4, 30))
    bare = _task(1, 2, last=7, percent=50, finish="08:00:00")
    if slide == "timeline":
        (plain,) = _doc(_mspdi(bare)).items
        assert plain.done_part is None  # no Stop: the part below comes only from the hand
        it = replace(plain, done_part=part)
        lay = op.build_layout([it], TODAY, "t", window=window)
    else:
        prior, current = _pair(_mspdi(bare), _mspdi(bare), None)
        assert [i.done_part for i in current.items] == [None]  # no Stop
        current = replace(current, items=tuple(replace(i, done_part=part) for i in current.items))
        doc, _gone = oc.window_compare(oc.compare_onepager_docs(prior, current), window)
        lay = oc.build_compare_layout(doc, TODAY, "t", window=window)
        (it,) = current.items
    assert (it.start, it.finish, it.percent) == (dt.date(2026, 3, 2), dt.date(2026, 3, 7), 50.0)
    assert (it.finish - it.start).days == 5 and (window[0] - it.start).days == 2  # the hand's
    p = _placed(lay, "1")
    assert p.done_part == part
    if not shown:
        assert p.progress_x is None and p.progress is None
        assert "progress" not in _kinds(lay)
        return
    assert "progress" in _kinds(lay) and p.progress == 50.0
    x = _expected_x(lay, it.start, it.finish, part)
    assert p.progress_x is not None and abs(p.progress_x - x) < 1e-9 and p.x0 < x < p.x1


def test_a_slide_that_drops_its_only_shaded_item_has_no_shading_legend() -> None:
    """The legend is decided over the items the slide KEEPS: 400 bars, only the last shaded (k = 9
    of 18 days, 0.5), and a slide that holds the first 100 — the shaded bar is dropped, so no
    span and no "Shaded" entry. Laid out alone, the same bar draws both (the teeth).

    Red under lens B's MC (the legend decided over every item, kept or not)."""
    items = [
        op.OnePagerItem(
            f"Lane {i % 9}",
            f"Task number {i} with a long name to fill rows",
            dt.date(2026, 3, 2),
            dt.date(2026, 3, 20),
            i + 2,
            uid=str(i + 1),
            percent=0.0,
            shape="task",
        )
        for i in range(399)
    ]
    shaded = op.OnePagerItem(
        "Lane 3",
        "Task number 399 with a long name to fill rows",
        dt.date(2026, 3, 2),
        dt.date(2026, 3, 20),
        401,
        uid="400",
        percent=50.0,
        shape="task",
        done_part=0.5,
    )
    alone = op.build_layout([shaded], TODAY, "t")
    assert alone.items[0].progress_x is not None and "progress" in _kinds(alone)
    lay = op.build_layout([*items, shaded], TODAY, "t")
    kept = {p.uid for p in lay.items}
    assert "400" not in kept and len(kept) < 400  # the slide dropped it
    assert all(p.progress_x is None for p in lay.items)
    assert "progress" not in _kinds(lay)


# --- SRC-FIX (R-195; E-10-F1): an off-grid part at an exact decimal tie is decided half UP -------

#: a 25-day bar 3/2 … 3/27 under a window whose first day is 3/16 — day 14 of the bar
TIE_WINDOW: op.Window = (dt.date(2026, 3, 16), dt.date(2026, 6, 30))


@pytest.mark.parametrize(
    ("part", "shows"),
    [
        (0.58, True),  # 0.58 * 25 = 14.5 EXACTLY (by hand) -> half up: day 15 > 14 -> shown
        (0.54, False),  # 13.5 -> half up day 14: ON the window's first day -> nothing
        (0.57, False),  # 14.25 -> day 14: ON the window's first day -> nothing
        (0.62, True),  # 15.5 -> day 16 > 14 -> shown
    ],
    ids=["tie-14.5", "tie-13.5", "off-grid-14.25", "tie-15.5"],
)
def test_an_off_grid_part_at_an_exact_tie_is_decided_half_up(part: float, shows: bool) -> None:
    """E-10-F1 (NUMBERS): ``shade_shows`` decides "whole days, half up" (A176 L-16) — on the part
    AS WRITTEN (its repr, the record's six places), so 0.58 of a 25-day bar is 14.5 days exactly,
    half up day 15, past a window cut at day 14: the span AND the legend entry show (on the tree
    before SRC-FIX the float product 14.499999999999998 rounded to 14: nothing). The oracle is the
    hand arithmetic in each case's comment, never the code's."""
    it = op.OnePagerItem(
        "Lane A",
        "Tie",
        dt.date(2026, 3, 2),
        dt.date(2026, 3, 27),
        2,
        uid="9",
        percent=50.0,
        shape="task",
        done_part=part,
    )
    assert (it.finish - it.start).days == 25 and (TIE_WINDOW[0] - it.start).days == 14
    assert op.shade_shows(it.start, it.finish, part, TIE_WINDOW) is shows
    lay = op.build_layout([it], TODAY, "t", window=TIE_WINDOW)
    p = _placed(lay, "9")
    assert ("progress" in _kinds(lay)) is shows
    if shows:
        assert p.progress_x is not None and p.progress_x > p.x0  # the span has a width
    else:
        assert p.progress_x is None and p.progress is None


# --- RVT-FIX (SRC-RV T-1; NUMBERS): a LONG bar's done day needs all SIX places of its part ------


def _six_places(k: int, days: int) -> Fraction:
    """``k / days`` to six places, half up, in exact arithmetic (the reader's part, L-15)."""
    return Fraction(math.floor(Fraction(k, days) * 10**6 + Fraction(1, 2)), 10**6)


def _done_day(part: Fraction, days: int) -> int:
    """``part * days`` rounded half up to a whole day: exact, never a float, never the code's."""
    return math.floor(part * days + Fraction(1, 2))


@pytest.mark.parametrize(
    ("days", "k"),
    [(1100, 555), (2762, 1382), (2762, 2), (999_999, 15839)],
    ids=["1100-days", "2762-days-middle", "2762-days-day-2", "999999-days"],
)
def test_a_long_bars_done_day_is_its_own_k_at_all_six_places(days: int, k: int) -> None:
    """SRC-RV T-1 (NUMBERS): a bar of ``days`` calendar days done to day ``k``, its part
    ``k / days`` to six places. Past a window whose first day is day ``k - 1`` the shading shows;
    ON day ``k`` it shows nothing (A176 L-16), and past it still less. The expected day is worked
    here in EXACT ``Fraction`` arithmetic (and must be ``k``, the hand value), never read off
    ``shade_shows``.
    The witnesses of E-10-F1 used bars of 3 to 25 days, where three places are enough: 1100 x
    0.504545 is 555 but 1100 x 0.505 (three places) is 555.5, day 556 — the mutant that cuts the
    part to three places drew a legend entry and a span a day early (survived 937 tests); 999,999
    days is the longest bar the rule is exact for (under 1,000,000 days), where FIVE places are
    too few (0.01584 x 999,999 is day 15840, not 15839) — the longest PARTLY-DONE, NON-SUMMARY bar
    of the Large Test File family is 2,762 days (``Large Test File2.mpp`` UID 7376, 78 %, measured
    by RVT-RV; SRC-RV measured 34 shaded tasks of the family a day off under the three-place cut.
    Partly-done SUMMARY bars run to 4,335 days, SRC-RV's figure — not re-measured here, and the
    reader shades none of them).

    Red under ``Decimal(repr(round(part, 3)))`` in ``shade_shows`` (the four cases) and under
    ``round(part, 5)`` (the 999,999-day case). To reproduce: in a COPY, edit the one expression of
    ``shade_shows`` (``Decimal(repr(part))``) to either, and run this test (X-c, WP-3: this said
    "commands in the builder's notes", which are not kept)."""
    start = dt.date(2020, 1, 1)
    finish = start + dt.timedelta(days=days)
    far = finish + dt.timedelta(days=30)
    part = _six_places(k, days)
    assert _done_day(part, days) == k  # the hand arithmetic, in exact fractions
    drawn = float(part)  # the float a record carries: its repr is the six places
    assert Fraction(repr(drawn)) == part
    for cut in (k - 1, k, k + 1):  # the window's first day, in days from the bar's start
        want = _done_day(part, days) > cut
        got = op.shade_shows(start, finish, drawn, (start + dt.timedelta(days=cut), far))
        assert got is want, (days, k, cut)
    assert op.shade_shows(start, finish, drawn, (start + dt.timedelta(days=k - 1), far)) is True
    assert op.shade_shows(start, finish, drawn, (start + dt.timedelta(days=k), far)) is False


def test_every_done_day_of_the_longest_large_test_file_bar_is_its_own_k() -> None:
    """SRC-RV T-1: the longest partly-done, non-summary bar of the Large Test File family (2,762
    days, ``Large Test File2.mpp`` UID 7376), EVERY done day ``k`` from 1 to 2,761, its first-day
    cut at ``k - 1`` and at ``k``, against the exact-fraction day of :func:`_done_day` (which must
    be ``k``): 5,522 decisions, none off by a day. A part cut to three places gives the wrong day
    for 1,762 of these 2,761 ``k`` (exact count, RVT-RV; re-counted by WP-3 in ``Fraction``
    arithmetic: 1,762 at three places, none at four or five — so those two cuts are caught only by
    the 999,999-day case above)."""
    days = 2762
    start = dt.date(2015, 6, 1)
    finish = start + dt.timedelta(days=days)
    far = finish + dt.timedelta(days=30)
    wrong: list[tuple[int, int]] = []
    for k in range(1, days):
        part = _six_places(k, days)
        done = _done_day(part, days)
        if done != k:
            wrong.append((k, done))
        for cut in (k - 1, k):
            window = (start + dt.timedelta(days=cut), far)
            if op.shade_shows(start, finish, float(part), window) is not (done > cut):
                wrong.append((k, cut))
    assert wrong == []
