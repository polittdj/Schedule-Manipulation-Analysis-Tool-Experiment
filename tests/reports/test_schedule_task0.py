"""Task 0, the project summary task, is left out by ``select()`` (CONTRACT G51, ruling 13).

MS Project's XML carries the whole project as task 0 — Unique ID 0, a summary — and MPXJ, the
converter, often names it after the schedule's Title (a file written another way need not). The
operator ruled (2026-12-04, ruling 13): "(a), leave task 0 out" — a FLAGGED project summary task
is left out by ``select()`` under a reason of its own, ``project``, and never drawn, so the Title
it carries as its name never enters a document; and G35 keeps the Title out of every document,
record, sentence and export.

The oracle is the file as written here by hand, never the reader's own reading of itself: which
task is Unique ID 0, on which row, which is flagged, which is a summary, which name is the Title.
The project summary is known by its Unique ID alone — the rule the reader and the product's
importer already use to mark it a summary (``uid == 0``) — never by its name, nor its row ID.

Every test was seen to fail first: on the tree before the ruling was built (task 0 drawn, its name
the Title), and under the mutant its docstring names, each run in a scratch copy of ``src``. Three
test the derivation's side of the kind, in ``web/lodestar_schedule.py``: the document, the words
of its sentences and its refusal of an unknown kind, and the page's names of the tasks left out.
"""

from __future__ import annotations

import dataclasses

import pytest

from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.web import lodestar_schedule as ls

NS = 'xmlns="http://schemas.microsoft.com/project"'
TEXT1, FLAG1 = 188743731, 188743752
MAP = sr.FieldMapping(lane=f"ext:{TEXT1}", include=f"ext:{FLAG1}")
#: The schedule's Title — the name the converter gives task 0. Found nowhere it must not be.
TITLE = "SENTINEL-TITLE-G51-4c1d"
MON = ("2026-03-02T08:00:00", "2026-03-02T17:00:00")
TUE = ("2026-03-03T08:00:00", "2026-03-03T17:00:00")
WEEK = ("2026-03-02T08:00:00", "2026-03-06T17:00:00")

_DAY = (
    "<WorkingTimes><WorkingTime><FromTime>08:00:00</FromTime><ToTime>12:00:00</ToTime>"
    "</WorkingTime><WorkingTime><FromTime>13:00:00</FromTime><ToTime>17:00:00</ToTime>"
    "</WorkingTime></WorkingTimes>"
)
_WEEK = "".join(
    f"<WeekDay><DayType>{day}</DayType><DayWorking>{int(2 <= day <= 6)}</DayWorking>"
    f"{_DAY if 2 <= day <= 6 else ''}</WeekDay>"
    for day in range(1, 8)
)
_CALENDAR = f"<Calendar><UID>1</UID><Name>Standard</Name><WeekDays>{_WEEK}</WeekDays></Calendar>"
_DEFS = (
    f"<ExtendedAttribute><FieldID>{TEXT1}</FieldID><FieldName>Text1</FieldName>"
    "<Alias>Swimlane</Alias></ExtendedAttribute>"
    f"<ExtendedAttribute><FieldID>{FLAG1}</FieldID><FieldName>Flag1</FieldName>"
    "<Alias>One Pager</Alias></ExtendedAttribute>"
)


def _ext(field_id: int, stored: str) -> str:
    return (
        f"<ExtendedAttribute><FieldID>{field_id}</FieldID><Value>{stored}</Value>"
        "</ExtendedAttribute>"
    )


def _task(
    uid: int,
    name: str | None,
    dates: tuple[str, str],
    *children: str,
    lane: str = "Lane A",
    flag: str | None = "1",
) -> str:
    """One task named ``name`` (``None``: no ``<Name>`` at all) over ``dates``, in swimlane
    ``lane`` (``""``: no value) and with ``flag`` stored in Flag1 (``None``: no value at all)."""
    parts = [f"<UID>{uid}</UID>" + ("" if name is None else f"<Name>{name}</Name>")]
    parts.append(f"<Start>{dates[0]}</Start><Finish>{dates[1]}</Finish>")
    parts.extend(children)
    if lane:
        parts.append(_ext(TEXT1, lane))
    if flag is not None:
        parts.append(_ext(FLAG1, flag))
    return f"<Task>{''.join(parts)}</Task>"


def _summary(
    uid: int,
    name: str | None,
    *children: str,
    lane: str = "Lane A",
    flag: str | None = "1",
    row: int | None = None,
) -> str:
    """A task the file marks a summary (``<Summary>1</Summary>``) over the week; task 0 as the
    converter writes it is one: ID 0, OutlineLevel 0. ``row`` puts it on another row ID."""
    if row is None and uid == 0:
        row = 0
    head = "" if row is None else f"<ID>{row}</ID>"
    head += "<OutlineLevel>0</OutlineLevel>" if uid == 0 else ""
    return _task(uid, name, WEEK, head, "<Summary>1</Summary>", *children, lane=lane, flag=flag)


def _read(tasks: str, *, title: str = TITLE) -> sr.Schedule:
    data = (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {NS}><Title>{title}</Title>'
        "<StartDate>2026-03-02T08:00:00</StartDate><CalendarUID>1</CalendarUID>"
        f"<ExtendedAttributes>{_DEFS}</ExtendedAttributes><Calendars>{_CALENDAR}</Calendars>"
        f"<Tasks>{tasks}</Tasks></Project>"
    ).encode()
    schedule = sr.read_mspdi(data, "task0.xml")
    assert schedule.title == title  # the file carries what the test guards
    return schedule


def _flagged_project() -> sr.Schedule:
    """Task 0 named after the Title, flagged, dated, in a swimlane — drawn before ruling 13 — beside
    an ordinary flagged task, a flagged ordinary summary, and a flagged summary the file also marks
    Milestone (ruling 7: a milestone)."""
    return _read(
        _summary(0, TITLE)
        + _task(1, "Pour slab", MON)
        + _summary(2, "Structures")
        + _summary(3, "Handover", "<Milestone>1</Milestone>")
    )


def test_a_flagged_project_summary_is_left_out_under_a_kind_of_its_own() -> None:
    """A flagged task 0 is never drawn: it is listed once, as ``(0, "", "project")`` — Unique ID
    0, NO name (its name is the Title), and a kind of its own, the sixth, listed last. A flagged
    ORDINARY summary is still drawn, and a summary the file marks Milestone too (G28, ruling 7).
    The Title is in no field of the selection, nor in its repr.

    Seen red: on the tree before ruling 13 (task 0 drawn, the Title its name); under every
    summary left out (2 and 3 not drawn); an existing kind reused (``nameless``); the uid-0 entry
    dropped from ``left_out`` (task 0 neither drawn nor listed); its name not withheld."""
    schedule = _flagged_project()
    assert [t.summary for t in schedule.tasks] == [True, False, True, True]
    chosen = sr.select(schedule, MAP)
    assert [t.uid for t in chosen.tasks] == [1, 2, 3]
    assert chosen.lanes == ("Lane A", "Lane A", "Lane A")
    assert chosen.left_out == ((0, "", "project"),)
    assert sr.LEFT_OUT_REASONS == ("lane", "undated", "inactive", "nameless", "reversed", "project")
    assert chosen.ready
    every_field = [repr(getattr(chosen, f.name)) for f in dataclasses.fields(chosen)]
    assert [shown for shown in (repr(chosen), str(chosen), *every_field) if TITLE in shown] == []


def test_the_project_summary_is_known_by_its_unique_id_never_by_its_name() -> None:
    """The project summary task is Unique ID 0 — the reader's and the product's own rule — whatever
    it is named: a task 0 NOT named after the Title is left out all the same, and an ordinary task
    that happens to bear the Title as its name is drawn, by its name, as any flagged task is.

    Seen red: on the tree before ruling 13 (task 0 drawn); under task 0 left out by its name
    (``value(task, "std:Name") == schedule.title``: task 0 drawn, task 7 left out)."""
    schedule = _read(_summary(0, "Whole project row") + _task(7, TITLE, MON))
    chosen = sr.select(schedule, MAP)
    assert [(t.uid, sr.value(t, "std:Name")) for t in chosen.tasks] == [(7, TITLE)]
    assert chosen.left_out == ((0, "", "project"),)


def test_unique_id_0_is_the_project_summary_on_whatever_row_it_sits() -> None:
    """The project summary task is Unique ID 0 on whatever row (``<ID>``) the file puts it — the
    row ID renumbers, the Unique ID does not. Task 0 on row 3, after the tasks it sums up and with
    no task on row 0, is left out all the same.

    Seen red: on the tree before ruling 13 (task 0 drawn, by the Title); under the project summary
    known by its ROW ID (``task.id == 0``: task 0 drawn, by the Title); under the file's first task
    taken for it (task 1 left out, task 0 drawn)."""
    schedule = _read(
        _task(1, "Pour slab", MON, "<ID>1</ID>")
        + _task(2, "Frame walls", TUE, "<ID>2</ID>")
        + _summary(0, TITLE, row=3)
    )
    assert [(t.uid, t.id) for t in schedule.tasks] == [(1, 1), (2, 2), (0, 3)]  # as written
    chosen = sr.select(schedule, MAP)
    assert [t.uid for t in chosen.tasks] == [1, 2]
    assert chosen.left_out == ((0, "", "project"),)
    assert TITLE not in repr(chosen)


def test_a_task_on_row_0_under_another_unique_id_is_drawn_as_any_task() -> None:
    """A task the file puts on row 0 under another Unique ID is no project summary: it is drawn,
    by its name, as any flagged task is — and the file's Unique ID 0, on row 1, is the one left
    out.

    Seen red: on the tree before ruling 13 (task 0 drawn too); under the project summary known by
    its ROW ID (``task.id == 0``: task 9 left out as ``project``, task 0 drawn by the Title)."""
    schedule = _read(_task(9, "Row zero task", MON, "<ID>0</ID>") + _summary(0, TITLE, row=1))
    assert [(t.uid, t.id) for t in schedule.tasks] == [(9, 0), (0, 1)]  # as written
    chosen = sr.select(schedule, MAP)
    assert [(t.uid, sr.value(t, "std:Name")) for t in chosen.tasks] == [(9, "Row zero task")]
    assert chosen.left_out == ((0, "", "project"),)


def test_a_project_summary_left_out_for_other_reasons_too_is_listed_under_each_by_number() -> None:
    """A flagged task 0 that ALSO has no swimlane value is listed under each reason that applies
    (stage B1's rule, kept): ``lane`` in its place among the other tasks, then ``project`` — and
    under neither by its name, which the tree before ruling 13 carried under ``lane``.

    Seen red: on the tree before ruling 13 (``(0, <the Title>, "lane")`` alone); under the name
    not withheld; under ``project`` replacing the other reasons (``lane`` lost); ``project``
    listed first."""
    schedule = _read(
        _summary(0, TITLE, lane="")
        + _task(1, "Pour slab", MON)
        + _task(5, "Unplaced", TUE, lane="")
    )
    chosen = sr.select(schedule, MAP)
    assert [t.uid for t in chosen.tasks] == [1]
    assert chosen.left_out == ((0, "", "lane"), (5, "Unplaced", "lane"), (0, "", "project"))
    assert TITLE not in repr(chosen)


def test_a_nameless_project_summary_is_left_out_as_the_project_all_the_same() -> None:
    """A flagged task 0 that stores no name — no ``<Name>`` at all, or white space alone — is the
    project summary task all the same (its Unique ID decides, never its name): it is listed under
    ``project`` AND under every other reason stage B1's rule finds for it — ``nameless`` (the
    reader's made-up "Task 0" is no name), and ``lane`` too where it has no swimlane value.

    Seen red: on the tree before ruling 13 (``nameless`` alone); under ``project`` kept for a
    NAMED task 0 only (``task.uid == 0 and value(task, "std:Name")``: ``project`` lost)."""
    both = ((0, "", "nameless"), (0, "", "project"))
    for task0, left_out in (
        (_summary(0, None), both),
        (_summary(0, "   "), both),
        (_summary(0, None, lane=""), ((0, "", "lane"), *both)),
    ):
        schedule = _read(task0 + _task(1, "Pour slab", MON))
        assert [sr.value(t, "std:Name") for t in schedule.tasks] == ["", "Pour slab"]  # as written
        chosen = sr.select(schedule, MAP)
        assert ([t.uid for t in chosen.tasks], chosen.left_out) == ([1], left_out), task0
        assert "Task 0" not in repr(chosen)


def test_an_unflagged_project_summary_is_neither_drawn_nor_listed() -> None:
    """A task "left out" is a FLAGGED one ``select()`` does not draw. A task 0 that is not flagged —
    no value, or a stored ``0`` — is neither drawn nor listed, as before ruling 13; the other
    tasks are selected exactly as they were.

    Seen red: under the project summary weighed before its flag (task 0 listed unflagged)."""
    for flag in (None, "0"):
        schedule = _read(_summary(0, TITLE, flag=flag) + _task(1, "Pour slab", MON))
        chosen = sr.select(schedule, MAP)
        assert ([t.uid for t in chosen.tasks], chosen.left_out) == ([1], ()), flag
        assert TITLE not in repr(chosen)


def test_the_document_derived_from_it_carries_no_title() -> None:
    """The document stage B2 derives from such a selection (``lodestar_schedule.document``) draws
    neither task 0 nor its name: the Title is in no field of the document — its rows, items,
    problems, notes, left-out pairs — nor in its repr or str; task 0 enters it by Unique ID and
    kind alone, ``(0, "project")``. (The schedule the document HOLDS is the page's, never carried:
    its repr is withheld, G36.)

    Seen red: on the tree before ruling 13 (task 0 a row and an item, named the Title); and while
    the derivation's sentence function has no words for the kind, by its refusal of it."""
    schedule = _flagged_project()
    doc = ls.document(schedule, MAP, source="task0.xml", digest="d")
    assert [item.uid for item in doc.items] == ["1", "2", "3"]
    assert [cells[1] for _row, cells in doc.rows[1:]] == ["1", "2", "3"]
    assert doc.left_out == ((0, "project"),)
    carried = [repr(doc), str(doc)]
    carried += [repr(getattr(doc, f.name)) for f in dataclasses.fields(doc) if f.name != "schedule"]
    assert [shown for shown in carried if TITLE in shown] == []
    assert all("Unique ID 0" in sentence for sentence in doc.problems) and doc.problems


def test_every_kind_reads_in_words_and_the_refusal_names_every_kind() -> None:
    """The ONE function that writes a schedule document's sentences, a restore's too
    (``lodestar_schedule.schedule_sentences``), has words for every kind ``select()`` lists, the
    sixth included: task 0 is counted by Unique ID with its reasons — "the project summary task"
    — never by a name. A kind it does not know is refused by a sentence naming every kind there
    is, in their order.

    Seen red: while the sentence function has no words for ``project`` (it refuses the kind:
    ``ValueError``); under the refusal still naming five kinds."""
    for kind in sr.LEFT_OUT_REASONS:
        problems, _notes = ls.schedule_sentences(MAP, ((7, kind),), 1)
        assert problems[0].startswith("1 flagged task left out: Unique ID 7 ("), kind
    problems, _notes = ls.schedule_sentences(MAP, ((0, "lane"), (0, "project")), 1)
    assert problems == (
        "1 flagged task left out: Unique ID 0 (no swimlane value; the project summary task).",
    )
    with pytest.raises(ValueError, match="one of the reasons") as refused:
        ls.schedule_sentences(MAP, ((7, "no such kind"),), 1)
    kinds = sr.LEFT_OUT_REASONS
    assert f"{', '.join(kinds[:-1])} or {kinds[-1]}." in str(refused.value)


def test_the_page_names_the_project_summary_by_its_reason_never_by_its_title() -> None:
    """The page's list of the tasks left out (``lodestar_schedule.left_out_named``, from the
    schedule the document holds) gives the project summary task ``""`` for its name under EVERY
    reason it is listed for — the reading of ruling 13's "named on the page only" that sends less:
    the Title enters no sentence (G35), the page's neither — while a task left out for another
    reason keeps the name the file stores, as G35's page names it.

    Seen red: while the derivation has no words for ``project`` (``ValueError``); under the page's
    list re-reading task 0's name from the file (the Title, under ``lane`` and ``project``); under
    the name withheld on the ``project`` entry alone (the Title under ``lane``); under every name
    withheld (``Unplaced`` lost)."""
    schedule = _read(
        _summary(0, TITLE, lane="")
        + _task(1, "Pour slab", MON)
        + _task(5, "Unplaced", TUE, lane="")
    )
    doc = ls.document(schedule, MAP, source="task0.xml", digest="d")
    assert doc.left_out == ((0, "lane"), (5, "lane"), (0, "project"))
    named = ls.left_out_named(doc)
    assert named == ((0, "", "lane"), (5, "Unplaced", "lane"), (0, "", "project"))
    assert TITLE not in repr(named)
