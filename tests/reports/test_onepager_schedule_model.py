"""LODESTAR 2.5's model of a slide fed by a schedule: what an item and a document gain (D3).

A schedule's task brings what an Excel list never had — its stored % complete, the file's own
Milestone field, the extra fields the operator selects, its driving slack — and its document
brings what it was derived from: the mapping, the pair's driving-slack state, the tasks the
selection left out, and the schedule itself (CONTRACT D3, G23, G28, G35, G36). Every new field
defaults to "says nothing", so an Excel list's document must be EXACTLY what it was: this file
holds that, and the three rules the new fields bring with them.

* An Excel list's document and items compare, hash and print as LODESTAR 2.4's did. The oracle is
  2.4 itself: the two repr literals below are what the RELEASED 2.4.0 archive printed for the same
  lists (and the pristine tree, ``f029700c``, whose ``reports/onepager.py`` is 2.4.0's), and every
  other list here is held to the dataclass repr of 2.4's own fields, written out in this file.
  The hash VALUE is not 2.4's — the generated hash takes every compared field, the digest among
  them (G36) — and nothing reads one across processes (a ``str`` hash is salted per process);
  what holds is what a hash is for: documents equal as in 2.4 hash alike, and an Excel list's
  documents are equal exactly when 2.4's fields are.
* The schedule a document carries is never compared, hashed or printed: equality and every cache
  key go by the digest of the uploaded bytes, which is never printed either (G36; a repr reaches
  assertion messages and logs).
* A task the file marks Milestone is a milestone whatever its dates; one the file marks a task is
  not, even on one day; an Excel list's item is one when its dates are equal, as before (G28).
* A driving-slack note travels as a ``(kind, count)`` pair and is written by ONE function, whose
  sentences are stage A's to the letter (G23 as amended, attack SK1-02).

DERIVED 2026-12-04 (stage B1): ``_DOC_REPR_2_4`` and ``_ITEM_REPR_2_4`` by
``derive_repr_literals.py <src or archive>`` (stage B1's notes keep it), the same text from ``git
archive f029700c src`` (Python 3.13) and from ``git show bb33bd23:lodestar/LODESTAR.pyz``, sha256
``5dd622eb…f95f``, run as ``python3.10 -I`` (3.10.20); ``_SENTENCES`` by running the pristine
``schedule_slack.driving_slack`` over this file's documents (``a9_notes.py``: 16 cases, none to
three of each kind). Each test was seen RED first on the unchanged model, and under the mutant
its docstring names (stage B1's notes: the commands and the summary lines).
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import hashlib
from typing import Any

import pytest

from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports import schedule_slack as ss
from schedule_forensics.reports.onepager import OnePagerDoc, OnePagerItem

#: The fields an item and a document had in LODESTAR 2.4, in their order.
ITEM_2_4 = ("lane", "name", "start", "finish", "row", "complete", "key", "uid")
DOC_2_4 = (
    "source",
    "sheet",
    "items",
    "problems",
    "notes",
    "completion_notes",
    "layout",
    "status_column",
    "layout_note",
    "rows",
    "forced_layout",
    "uid_column",
)
#: What 2.5 adds, each at its default: "says nothing".
NEW_ITEM: dict[str, Any] = {
    "percent": None,
    "shape": "",
    "extras": (),
    "slack_days": None,
    "done_part": None,  # D2a: the done part (an Excel list's item has none)
    # LODESTAR 2.7 (build 2, item 9): the file of a task on a Timeline of several schedules —
    # LAST, "" on every Excel list's item (and every one-file document's), its repr unprinted
    "file": "",
    # LODESTAR 2.8 (build 3, item 8): an item ADDED BY HAND on the Timeline — LAST, False on every
    # list's and schedule's item, its repr unprinted (the list grew by name; it ended at "file")
    "manual": False,
    # LODESTAR 2.9 (R-A193-22): the flagged summary a schedule's task stands under — LAST, "" on
    # every list's item, its repr unprinted
    "parent": "",
    # lead note: LODESTAR 2.9 (R-A193-5): the dates a split task was worked between — LAST, () on
    # every list's item, its repr unprinted
    "pieces": (),
}
NEW_DOC: dict[str, Any] = {
    "derived": "",
    "extra_fields": (),
    "left_out": (),
    "mapping": None,
    "slack": None,
    "schedule": None,
    "schedule_digest": "",
    # DD (R-84 (3), R-88 L3): the schedule's status date — LAST, None on every Excel list, no repr.
    # RE-PINNED BY NAME (DD-v3 §8 P3, ruled R-180 Q5): the old dict ended at "schedule_digest"
    "status_date": None,
    # LODESTAR 2.7 (build 2, item 9): the files a Timeline of several schedules merges — LAST,
    # () on every Excel list's document (and every one-file one's), its repr unprinted
    "files": (),
    # lead note: LODESTAR 2.9 (R-A193-24): the tasks whose work could not be read — LAST, () on
    # every Excel list's document, its repr unprinted
    "unread": (),
}

#: Excel lists as LODESTAR has always read them: the current layout with a status column, a
#: skipped row and an inherited swimlane; a Unique-ID list; the older layout; an empty workbook.
SHEETS: tuple[dict[str, list[list[str]]], ...] = (
    {
        "Sheet1": [
            ["Swimlane", "Task", "Start", "Finish", "Complete"],
            ["Design", "PDR", "1/5/2026", "3/20/2026", ""],
            ["Design", "CDR", "4/1/2026", "4/1/2026", "Yes"],
            ["", "Build frame", "4/6/2026", "8/14/2026", "no"],
            ["Test", "Bad date row", "13/45/2026", "x", ""],
        ]
    },
    {
        "Sheet1": [
            ["Swimlane", "Unique ID", "Task", "Start", "Finish", "Complete"],
            ["Ops", "12", "Ship", "12/4/2026", "12/4/2026", ""],
            ["Ops", "13", "Install", "12/7/2026", "1/8/2027", ""],
        ]
    },
    {
        "Sheet1": [
            ["Lane", "Item", "Date", "Status"],
            ["A", "M1", "05/2026", "done"],
            ["A", "R1", "04/20/2027 - 06/20/2027", ""],
        ]
    },
    {"Empty": [[""]]},
)

#: ``repr`` of SHEETS[1]'s document and of SHEETS[0]'s first item, as the pristine tree printed
#: them (LODESTAR 2.4's model; see the module docstring).
_DOC_REPR_2_4 = (
    "OnePagerDoc(source='list1.xlsx', sheet='Sheet1', items=(OnePagerItem(lane='Ops', "
    "name='Ship', start=datetime.date(2026, 12, 4), finish=datetime.date(2026, 12, 4), "
    "row=2, complete=None, key='1dc467838fb9cd13', uid='12'), OnePagerItem(lane='Ops', "
    "name='Install', start=datetime.date(2026, 12, 7), finish=datetime.date(2027, 1, 8), "
    "row=3, complete=None, key='43dadd8b7c0df9f0', uid='13')), problems=(), notes=(), "
    "completion_notes=(), layout='start-finish', status_column='', layout_note='', "
    "rows=((1, ('Swimlane', 'Unique ID', 'Task', 'Start', 'Finish', 'Complete')), (2, "
    "('Ops', '12', 'Ship', '12/4/2026', '12/4/2026', '')), (3, ('Ops', '13', 'Install', "
    "'12/7/2026', '1/8/2027', ''))), forced_layout=None, uid_column='B')"
)
_ITEM_REPR_2_4 = (
    "OnePagerItem(lane='Design', name='PDR', start=datetime.date(2026, 1, 5), "
    "finish=datetime.date(2026, 3, 20), row=2, complete=False, key='bb86cdaf824d168f', "
    "uid='')"
)


def _lists() -> list[OnePagerDoc]:
    return [op.parse_workbook(sheets, f"list{i}.xlsx") for i, sheets in enumerate(SHEETS)]


def _repr_2_4(obj: Any, names: tuple[str, ...]) -> str:
    """The dataclass repr over 2.4's fields — written out here, so the model's own repr is not
    its own oracle."""
    shown = ", ".join(f"{name}={getattr(obj, name)!r}" for name in names)
    return f"{type(obj).__qualname__}({shown})"


def _old(obj: Any, names: tuple[str, ...]) -> tuple[Any, ...]:
    return tuple(getattr(obj, name) for name in names)


# --- schedules, written as MS Project's XML ------------------------------------------------------

_NS = 'xmlns="http://schemas.microsoft.com/project"'
_DAY = (
    "<WorkingTimes><WorkingTime><FromTime>08:00:00</FromTime><ToTime>12:00:00</ToTime>"
    "</WorkingTime><WorkingTime><FromTime>13:00:00</FromTime><ToTime>17:00:00</ToTime>"
    "</WorkingTime></WorkingTimes>"
)
_WEEK = "".join(
    f"<WeekDay><DayType>{day}</DayType>"
    + ("<DayWorking>0</DayWorking>" if day in (1, 7) else f"<DayWorking>1</DayWorking>{_DAY}")
    + "</WeekDay>"
    for day in range(1, 8)
)
_CALENDAR = (
    "<Calendar><UID>1</UID><Name>Standard</Name><BaseCalendarUID>-1</BaseCalendarUID>"
    f"<WeekDays>{_WEEK}</WeekDays></Calendar>"
)


def _task(uid: int, *children: str, name: str = "") -> str:
    return (
        f"<Task><UID>{uid}</UID><Name>{name or f'Activity {uid}'}</Name>"
        "<Start>2026-03-02T08:00:00</Start><Finish>2026-03-02T17:00:00</Finish>"
        f"{''.join(children)}</Task>"
    )


def _link(pred: int) -> str:
    return (
        f"<PredecessorLink><PredecessorUID>{pred}</PredecessorUID><Type>1</Type>"
        "<LinkLag>0</LinkLag><LagFormat>7</LagFormat></PredecessorLink>"
    )


def _schedule(tasks: str, *, title: str = "", source: str = "synthetic.xml") -> sr.Schedule:
    document = (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {_NS}><Title>{title}</Title>'
        "<StartDate>2026-03-02T08:00:00</StartDate><CalendarUID>1</CalendarUID>"
        f"<Calendars>{_CALENDAR}</Calendars><Tasks>{tasks}</Tasks></Project>"
    )
    return sr.read_mspdi(document.encode("utf-8"), source)


# --- an Excel list is what it was -----------------------------------------------------------------


def test_an_excel_lists_document_and_items_are_what_they_were() -> None:
    """Every field 2.5 adds is LAST (a test builds both classes positionally: 89 and 51 times)
    and at its default on every list the parser reads; the document and its items print as 2.4
    printed them, byte for byte; they are equal to the same values built as today, positionally,
    and hash alike; and two lists' documents are equal exactly when 2.4's fields are.

    Seen red: the model as it was (no new field); and, in a scratch copy, each new field's own
    default repr (an Excel item printed ``percent=None, shape='', extras=(), slack_days=None``)."""
    assert [f.name for f in dataclasses.fields(OnePagerItem)] == [*ITEM_2_4, *NEW_ITEM]
    assert [f.name for f in dataclasses.fields(OnePagerDoc)] == [*DOC_2_4, *NEW_DOC]
    docs, again = _lists(), _lists()
    assert repr(docs[1]) == _DOC_REPR_2_4
    assert repr(docs[0].items[0]) == _ITEM_REPR_2_4
    assert sum(len(doc.items) for doc in docs) == 7 and docs[0].problems and docs[0].notes
    for doc in docs:
        assert {name: getattr(doc, name) for name in NEW_DOC} == NEW_DOC
        assert repr(doc) == str(doc) == _repr_2_4(doc, DOC_2_4)
        built = OnePagerDoc(*_old(doc, DOC_2_4))  # as every caller builds one today
        assert built == doc and hash(built) == hash(doc) and repr(built) == repr(doc)
        for item in doc.items:
            assert {name: getattr(item, name) for name in NEW_ITEM} == NEW_ITEM
            assert repr(item) == _repr_2_4(item, ITEM_2_4)
            assert item.milestone == (item.start == item.finish)
            twin = OnePagerItem(*_old(item, ITEM_2_4))
            assert twin == item and hash(twin) == hash(item) and repr(twin) == repr(item)
    for a in docs:
        for b in again:
            assert (a == b) == (_old(a, DOC_2_4) == _old(b, DOC_2_4))
            if a == b:
                assert hash(a) == hash(b)
    assert sum(a == b for a in docs for b in again) == len(docs)  # each equals its own re-read


# --- the schedule a document carries, and its digest ----------------------------------------------


class _Untouchable(sr.Schedule):
    """A schedule that fails the test the moment anything compares, hashes or prints it."""

    def __eq__(self, other: object) -> bool:
        raise AssertionError("the document compared its schedule")

    def __hash__(self) -> int:
        raise AssertionError("the document hashed its schedule")

    def __repr__(self) -> str:
        raise AssertionError("the document printed its schedule")


def _untouchable(schedule: sr.Schedule) -> _Untouchable:
    return _Untouchable(*_old(schedule, tuple(f.name for f in dataclasses.fields(schedule))))


def test_the_schedule_a_document_carries_is_not_compared_hashed_or_printed() -> None:
    """Two documents that differ only in the schedule they carry are equal and hash alike, and
    neither repr shows it — two real schedules of different content, and schedules that raise
    the moment they are compared, hashed or printed. The digest still tells documents apart
    (:func:`test_two_documents_of_different_digests_differ`).

    Seen red: the model as it was (no ``schedule``); and, in a scratch copy, the field with
    ``compare=True``, with ``hash=True``, and with ``repr=True``."""
    alpha = _schedule(
        _task(1, name="SENTINEL-TASK-ALPHA"), title="SENTINEL-TITLE-ALPHA", source="alpha.xml"
    )
    bravo = _schedule(
        _task(1, name="SENTINEL-TASK-BRAVO") + _task(2),
        title="SENTINEL-TITLE-BRAVO",
        source="bravo.xml",
    )
    assert alpha != bravo
    digest = hashlib.sha256(b"one upload").hexdigest()
    base = dataclasses.replace(_lists()[1], derived="schedule", schedule_digest=digest)
    first = dataclasses.replace(base, schedule=alpha)
    second = dataclasses.replace(base, schedule=bravo)
    assert first.schedule is alpha and second.schedule is bravo
    assert first == second and hash(first) == hash(second)
    assert first != dataclasses.replace(first, derived="")  # equality still reads the rest
    held = dataclasses.replace(base, schedule=_untouchable(alpha))
    other = dataclasses.replace(base, schedule=_untouchable(bravo))
    assert held == other and hash(held) == hash(other) == hash(base)
    assert {held: "slide"}[other] == "slide"  # as a cache key
    for doc in (first, second, held, other):
        shown = repr(doc)
        assert shown == str(doc)
        assert "SENTINEL" not in shown and ".xml" not in shown and "Schedule(" not in shown
        assert "schedule=" not in shown
        assert "derived='schedule'" in shown  # a field 2.5 adds is printed once it says something


def test_two_documents_of_different_digests_differ() -> None:
    """The digest of the uploaded bytes is what equality and the cache keys go by (G36): two
    documents alike in every other field but derived from different uploads are not equal, and a
    cache keyed by them keeps both.

    Seen red: the model as it was (no ``schedule_digest``); and, in a scratch copy, the field
    with ``compare=False``."""
    base = dataclasses.replace(_lists()[1], derived="schedule")
    one = dataclasses.replace(base, schedule_digest=hashlib.sha256(b"one").hexdigest())
    two = dataclasses.replace(base, schedule_digest=hashlib.sha256(b"two").hexdigest())
    assert one != two and one != base
    assert one == dataclasses.replace(base, schedule_digest=one.schedule_digest)
    cache = {one: "one", two: "two"}
    assert len(cache) == 2 and cache[dataclasses.replace(two)] == "two"


def test_the_digest_a_document_carries_is_not_printed() -> None:
    """A repr reaches assertion messages and logs (G36 as amended, attack SK2-06): the digest of
    the operator's file is in no repr or str of the document, alone or inside another object,
    while what the document says of itself is.

    Seen red: the model as it was (no ``schedule_digest``); and, in a scratch copy, the field
    printed as a default ``repr`` prints it (``repr=True``)."""
    digest = hashlib.sha256(b"the bytes of the operator's upload").hexdigest()
    doc = dataclasses.replace(
        _lists()[1], derived="schedule", left_out=((809, "lane"),), schedule_digest=digest
    )
    assert doc.schedule_digest == digest
    for shown in (repr(doc), str(doc), repr((doc,)), repr({"doc": doc}), f"{doc}", f"{doc!r}"):
        assert digest not in shown and digest[:8] not in shown
        assert "schedule_digest" not in shown
        assert "derived='schedule'" in shown and "left_out=((809, 'lane'),)" in shown


# --- a milestone ---------------------------------------------------------------------------------


def test_a_marked_milestone_is_one_whatever_its_dates_and_a_one_day_task_is_not() -> None:
    """G28 (ruling 7): ``shape`` is the file's word — ``"milestone"`` is a milestone over any
    span, ``"task"`` is not on any, a one-day one included (a bar at the layout's minimum, never
    a diamond); with no word (``""``, every Excel list) the dates decide, as before.

    Seen red: the model as it was (no ``shape``); and, in a scratch copy, ``milestone`` back to
    ``start == finish``."""
    day, later = dt.date(2027, 3, 1), dt.date(2027, 3, 19)

    def item(shape: str, start: dt.date, finish: dt.date) -> OnePagerItem:
        return OnePagerItem("Lane", "Name", start, finish, 2, None, "", "7", 25.0, shape)

    cases = {
        ("milestone", day, later): True,  # marked Milestone, a stored start before its finish
        ("milestone", day, day): True,
        ("task", day, day): False,  # a one-day task the file does not mark Milestone
        ("task", day, later): False,
        ("", day, day): True,  # an Excel list's row, as it always was
        ("", day, later): False,
    }
    assert {case: item(*case).milestone for case in cases} == cases


# --- the slack notes -----------------------------------------------------------------------------

#: Stage A's sentences, as the pristine ``driving_slack`` wrote them (module docstring).
_SENTENCES = {
    ("calendar", 1): (
        "1 task on this path names a calendar the file does not define; the project calendar "
        "is used for them."
    ),
    ("calendar", 2): (
        "2 tasks on this path name a calendar the file does not define; the project calendar "
        "is used for them."
    ),
    ("calendar", 3): (
        "3 tasks on this path name a calendar the file does not define; the project calendar "
        "is used for them."
    ),
    ("summary", 1): "1 logic link into this path comes from a summary task and is not followed.",
    ("summary", 2): "2 logic links into this path come from a summary task and are not followed.",
    ("summary", 3): "3 logic links into this path come from a summary task and are not followed.",
}


def _noted(calendars: int, summaries: int) -> sr.Schedule:
    """Target 100, driven by ``calendars`` tasks that each name a calendar the file does not
    define, and linked from ``summaries`` summary tasks (links a trace does not follow)."""
    drivers = "".join(
        _task(uid, f"<CalendarUID>{90 + uid}</CalendarUID>") for uid in range(1, calendars + 1)
    )
    summary = "".join(_task(50 + n, "<Summary>1</Summary>") for n in range(1, summaries + 1))
    links = [_link(uid) for uid in range(1, calendars + 1)]
    links += [_link(50 + n) for n in range(1, summaries + 1)]
    return _schedule(drivers + summary + _task(100, *links))


def test_the_slack_notes_are_kind_and_count_pairs_whose_sentences_are_todays() -> None:
    """A table's notes are its ``(kind, count)`` pairs written by ONE function, and that
    function writes stage A's sentences to the letter — so a note a record carries as a pair
    reads, restored, as the page first said it. The document's ``SlackInfo`` holds the pairs,
    never a sentence. A pair with no true sentence (a kind of no note, a count below one) is
    refused.

    Seen red: the model as it was (no ``note_kinds``); and, in a scratch copy, a pair written by
    a second function that drifts from today's sentence — on either side: the table's notes, or
    the function a restore would call."""
    assert ss.NOTE_KINDS == ("calendar", "summary")
    for (kind, count), sentence in _SENTENCES.items():
        assert ss.note_sentence(kind, count) == sentence
    for calendars, summaries in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 3), (3, 2)):
        table = ss.driving_slack(_noted(calendars, summaries), 100)
        pairs = tuple(
            (kind, count)
            for kind, count in (("calendar", calendars), ("summary", summaries))
            if count
        )
        assert table.note_kinds == pairs
        assert table.notes == tuple(_SENTENCES[pair] for pair in pairs)
        assert table.notes == tuple(ss.note_sentence(*pair) for pair in table.note_kinds)
    table = ss.driving_slack(_noted(2, 3), 100)
    assert [f.name for f in dataclasses.fields(op.SlackInfo)] == [
        "target",
        "show_slack",
        "show_change",
        "target_name",
        "per_day",
        "refusal",
        "notes",
    ]
    info = op.SlackInfo(100, True, False, "", table.per_day, "", table.note_kinds)
    assert info.notes == (("calendar", 2), ("summary", 3))
    assert tuple(ss.note_sentence(*pair) for pair in info.notes) == table.notes
    with pytest.raises(dataclasses.FrozenInstanceError):
        info.notes = ()
    refused: list[tuple[str, Any]] = [
        ("calendar", 0),
        ("summary", -1),
        ("calendar", True),
        ("summary", 1.0),
        ("summary", "1"),
        ("lag", 1),
        ("", 1),
        ("Calendar", 1),
    ]
    for kind, count in refused:
        with pytest.raises(ValueError, match=r"^A driving-slack note "):
            ss.note_sentence(kind, count)
