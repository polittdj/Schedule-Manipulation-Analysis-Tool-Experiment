"""A schedule becomes a One-Pager document: LODESTAR's derivation, with no markup and no I/O.

LODESTAR 2.5 reads a native ``.mpp`` (through the vendored converter) or its MS Project XML into a
:class:`~schedule_forensics.reports.schedule_read.Schedule`. This module turns that schedule, under
the operator's field mapping, into the :class:`~schedule_forensics.reports.onepager.OnePagerDoc`
every page, table and export already draws from (CONTRACT D3, G29). Pure functions of what they are
given, each named by the stage-B plan as its contract with the stages after it: loading a slot calls
:func:`digest` and :func:`document` (and on Compare :func:`reuse_mapping` and :func:`adopt`); the
actions :func:`remap`, :func:`retarget` and :func:`switch`; the record's restore
:func:`schedule_sentences`; the memory bound — the session log's walk —
:func:`bound`, which interns by :func:`find_schedule`; the page :func:`left_out_named`,
:func:`unshaded_named` and what it says of a schedule's slot — :func:`card_line`,
:func:`slot_line`, :func:`timeline_waits`,
:func:`compare_waits`, :func:`not_held`: a schedule's own words, never a sheet's (CONTRACT G30) —
and the FACTS a schedule's card and the driving-slack section are rendered from (stage C):
:func:`counts`, :func:`left_out_listed`, :func:`target_name`, :func:`slack_valued`, the offers
(:func:`lane_offer`, :func:`include_offer`, :func:`extra_offer`), :func:`chosen_labels` and
:func:`refusal_sentence`.
Standard library and the One-Pager's report modules only, so LODESTAR carries it unchanged.

**The rows are WRITTEN, never parsed.** A schedule document is built directly from
:func:`~schedule_forensics.reports.schedule_read.select`. Its ``rows`` are the template's six
columns: row 1 the headings ``UID_HEADER_TEXT`` names, then one row per task ``select()`` keeps, in
its order — the swimlane as ``display()`` gives it, the Unique ID, the name as the reader gives it,
the STORED start and finish in ISO ``yyyy-mm-dd`` (a two-digit year reads back a century late), and
a blank. The items are made from the same tasks, never read back from those rows: the sheet
parser's heuristics misread a list whose names look like dates or placeholders (G29: v1 refuted).
Each item's ``key`` and ``uid`` follow an Excel Unique-ID list's own rule (``onepager.keyed`` over
the Unique IDs), so logic links, the comparison and the record treat the two alike: on every MSPDI
fixture an Excel list with the same rows reads back the same items, keys included.

**What enters a document** (G35). The tasks drawn: swimlane, Unique ID, name, stored dates, stored
percent complete, shape (the file's Milestone field decides: G28, ruling 7) and the selected fields
as ``display()`` shows them — G35's NAMED Law-2 exception: a duration in the file's declared day to
two decimals, so 900 minutes on an 8-hour day is ``1.88 d`` where the product's tables show 1.9. A
flagged task ``select()`` leaves out enters by Unique ID and reason alone; its name is the page's
(:func:`left_out_named`), from the schedule the document holds — save the project summary task's
(kind ``project``): often the Title, it is withheld from the page too, which shows that task by
its reason (G51, ruling 13). The file's Title, Subject, Author, Company, Manager, Category,
Keywords and Comments and its project-level Name enter nothing, and nor do the reader's own
``Schedule.notes``: those are the page's (G23 as amended, attack SK1-02).

**Where a task's work stopped is on its item, as dates** (LODESTAR 2.9, R-A193-5:
``OnePagerItem.pieces``, :func:`_pieces`), and in its record with it: the slide draws the pieces,
a dotted line over each stop, and shades the pieces alone. The reader gives a task the worked
segments its recorded work falls into (``SchedTask.segments``) or names why it could not read them
(``SchedTask.segments_withheld``). A task whose segments are withheld is one solid bar with NO done
part — no span, no mark, an eleven-cell record row — since nobody knows where its work stopped
(:func:`unshaded_why`). The PAGE names the drawn tasks so treated (:func:`unshaded_named`, the
studio's notice); no slide, note or workbook's Notes sheet does. The record carries their Unique
IDs alone (``OnePagerDoc.unread``, R-A193-24), never the reader's reason, so the page names them
after a restore too, and cannot say why. (LODESTAR 2.5.0 to 2.8.1 drew no stop, and left a bar
unshaded wherever the shading would have crossed one: lead rulings R-86 and R-90.) Since
LODESTAR 2.7 (build 2, debt A) the page also names a task IN PROGRESS whose file records no Stop
date (:data:`NO_STOP`): it was never shaded — no span is derived — and is now said, page only. A
SUMMARY in progress is shaded since 3.1.0 to the day through which nothing under it is left undone
(:func:`_done_through`, ADR-0598), and is named the same way when the file does not say which.

**The pair's driving-slack state** (G23) lives in the documents, as IDENTICAL copies in a Compare
pair's two: the target's Unique ID and the two switches. Each document then derives its own side
from its own file. The target's name, while the target is a DRAWN row of it, else ``""`` (G49's
safe default while the operator has not ruled: an undrawn target's name never leaves, and every
carrier says "Unique ID N"). The project calendar's day the slack is counted in
(``SlackTable.per_day``, never the file's declared ``MinutesPerDay``). A refusal as its KIND, one
of G13's eight (the page writes the sentence). The notes as ``(kind, count)`` pairs. And on each
drawn item the slack as shown, two decimals, where a value that rounds to zero is ``0.00``, never
``-0.00`` (G40). With no target set nothing is derived (``per_day`` 0). A Timeline document holds
no state, and nor does an Excel list's.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import zip_longest

from schedule_forensics.reports.onepager import (
    START_FINISH,
    UID_HEADER_TEXT,
    OnePagerDoc,
    OnePagerItem,
    SlackInfo,
    item_done,
    keyed,
    nothing_drawn,
    waits_for_fields,
    words,
)
from schedule_forensics.reports.schedule_read import (
    LEFT_OUT_REASONS,
    MAX_EXTRAS,
    FieldDef,
    FieldMapping,
    SchedTask,
    Schedule,
    _parse_datetime,
    display,
    duration_day,
    flag_fields,
    select,
    text_fields,
    value,
)
from schedule_forensics.reports.schedule_slack import SlackUnavailable, driving_slack

#: ``OnePagerDoc.derived`` of a schedule's document, and the sheet its rows stand in for.
DERIVED = "schedule"
SHEET = "Schedule"
#: Row 1 of a schedule document: the template's six headings.
HEADINGS: tuple[str, ...] = tuple(UID_HEADER_TEXT.split(" · "))
#: The most Unique IDs one sentence spells out — the driving-slack sentences' rule.
_NAMED = 10
#: How each of ``select()``'s reasons reads in a sentence.
_REASON_WORDS = {
    "lane": "no swimlane value",
    "undated": "no stored start or finish",
    "inactive": "inactive",
    "nameless": "no name",
    "reversed": "finish before start",
    "project": "the project summary task",
}
_LANE_WORDS = "the field that names each task's swimlane"
_INCLUDE_WORDS = "the flag that marks the tasks to draw"
_NONE_FLAGGED = "No task of the schedule is flagged to be drawn."
_FIELDS_LOST = (
    "The fields this slide was drawn with are not known: they were in the record its deck lost. "
    "Drop the schedule's file again to choose them."
)
#: Why a schedule document holds no schedule (:func:`not_held`), each a clause.
_RESTORED = "the slide was restored from its record"
_REBUILT = "the slide was rebuilt from the shapes of a deck that had lost its record"
#: What a schedule's slot says while a Compare page cannot draw (:func:`compare_waits`).
_PAIR_LINE = (
    "A schedule's tasks are matched by their Unique IDs — against another schedule's, or "
    "against an Excel list's Unique ID column — so a renamed or re-homed task is one item, not "
    "a removal and an addition. The slide draws the current position solid (an unchanged item "
    "once), the prior as a ghost where it moved, and an arrow for every finish that moved; how "
    "far, in calendar days, is in the CHANGE SUMMARY beside each swimlane and in the change "
    "log. NEW and REMOVED items are tagged by name, and a check marks what is complete."
)
_ZERO = Decimal("0.00")
#: The four fields every table shows already: never an extra (B9's item 3), never offered as one.
TABLE_FIELDS: tuple[str, ...] = ("std:Unique ID", "std:Name", "std:Start", "std:Finish")
_TABLE_FIELD = (
    "Unique ID, Name, Start and Finish are in every table already: they cannot be added as "
    "extra fields."
)
#: The most left-out tasks a card lists one by one; the rest are counted by reason.
LEFT_OUT_CAP = 100
#: What :func:`refusal_sentence` says for each of the eight kinds a driving-slack refusal has
#: (``schedule_slack.SlackUnavailable.kind``). The live sentence names the tasks at fault; a
#: document keeps the KIND alone (no list of Unique IDs enters it: G23), so these name none —
#: and a restored pair says what the live one said. ``{t}`` the target, ``{side}`` the slot.
_CANNOT = "Driving slack to Unique ID {t} cannot be shown for the {side} schedule: "
_REFUSALS = {
    "unknown": "Unique ID {t} is not a task of the {side} schedule.",
    "summary": (
        "In the {side} schedule Unique ID {t} is a summary task; driving slack is measured to a "
        "task or a milestone, not to a summary."
    ),
    "inactive": (
        "In the {side} schedule Unique ID {t} is an inactive task; it is not part of the "
        "schedule's logic."
    ),
    "date": (
        _CANNOT + "a task carries a date in the last half minute of the year 9999, past which "
        "working time cannot be counted."
    ),
    "undated": (
        _CANNOT + "a task on its path carries no stored start or finish, and this program does "
        "not calculate a date the file leaves out."
    ),
    "lag": (
        _CANNOT + "a lag on its path is in a percent, an elapsed or an unrecognised format, "
        "which this program does not convert to working time."
    ),
    "cycle": _CANNOT + "the logic on its path loops back on itself.",
    "unsolved": (
        _CANNOT + "a task that is not on its path carries no stored start or finish, and the "
        "dates the file leaves out cannot be calculated."
    ),
}


class Refused(ValueError):
    """A derivation that cannot be made. The message is a whole sentence for the page and quotes
    nothing of the file."""


def digest(data: bytes) -> str:
    """The SHA-256 of the UPLOADED bytes, in hex: a document's ``schedule_digest`` (G36) — of the
    ``.mpp`` itself, never of the XML the converter writes from it (two conversions of one file
    differ by the converter's clock). Kept in memory only: never in a record, export or sentence."""
    return hashlib.sha256(data).hexdigest()


def document(
    schedule: Schedule,
    mapping: FieldMapping,
    *,
    source: str,
    digest: str,
    pair: SlackInfo | None = None,
) -> OnePagerDoc:
    """The schedule's document under ``mapping`` (G29). ``source`` is the upload's file name;
    ``digest`` the :func:`digest` of its bytes; ``pair`` the pair's driving-slack state a Compare
    document takes — its target and switches, its own side derived here — and ``None`` for a
    Timeline document, which holds none.

    Nothing is drawn until the mapping names both the swimlane field and the include flag — the
    state every upload starts in — and the document's one note then says what to choose. A field
    the file does not carry, an include field that is no flag, or an extra field chosen twice is
    :class:`Refused`: a document's mapping is either incomplete or one this file answers, which is
    what lets :func:`schedule_sentences` tell the two apart from the record alone."""
    _check(schedule, mapping)
    chosen = select(schedule, mapping)
    labels = {field.key: field.label for field in schedule.fields}
    rows: list[tuple[int, tuple[str, ...]]] = [(1, HEADINGS)]
    items: list[OnePagerItem] = []
    above = _summaries(schedule, {task.uid for task in chosen.tasks})
    through = _done_through(schedule)
    for row, (task, lane) in enumerate(zip(chosen.tasks, chosen.lanes, strict=True), start=2):
        start, finish = _stored_dates(task)
        name = value(task, "std:Name")
        uid = str(task.uid)
        rows.append((row, (lane, uid, name, start.isoformat(), finish.isoformat(), "")))
        items.append(
            OnePagerItem(
                lane,
                name,
                start,
                finish,
                row,
                None,
                "",
                uid,
                percent=task.percent,
                shape="milestone" if task.milestone else "task",
                extras=tuple((key, display(schedule, task, key)) for key in mapping.extras),
                done_part=_done_part(task, through.get(task.uid, "")),
                parent=above.get(task.uid, ""),
                pieces=_pieces(task),
            )
        )
    left_out = tuple((uid, reason) for uid, _name, reason in chosen.left_out)
    problems, notes = schedule_sentences(mapping, left_out, len(items))
    doc = OnePagerDoc(
        source,
        SHEET,
        tuple(keyed(items)),
        problems,
        notes,
        layout=START_FINISH,
        status_column="",
        rows=tuple(rows),
        uid_column="B",
        derived=DERIVED,
        extra_fields=tuple((key, _headed(schedule, key, labels[key])) for key in mapping.extras),
        left_out=left_out,
        mapping=mapping,
        schedule=schedule,
        schedule_digest=digest,
        status_date=schedule.status_date.date() if schedule.status_date is not None else None,
        unread=tuple(str(task.uid) for task in chosen.tasks if task.segments_withheld),
    )
    if pair is None:
        return doc
    return _with_state(doc, pair.target, pair.show_slack, pair.show_change)


def _summaries(schedule: Schedule, drawn: set[int]) -> dict[int, str]:
    """The nearest DRAWN summary task over each task that has one, as its Unique ID
    (``OnePagerItem.parent``): the file's outline — its tasks in file order and each one's
    OutlineLevel, never the WBS, which a project may write as it likes — looked past the summaries
    that are not drawn."""
    out: dict[int, str] = {}
    open_: list[tuple[int, str]] = []  # the summaries a task stands in: level, nearest drawn
    for task in schedule.tasks:
        while open_ and open_[-1][0] >= task.outline_level:
            open_.pop()
        over = open_[-1][1] if open_ else ""
        if over:
            out[task.uid] = over
        if task.summary:
            open_.append((task.outline_level, str(task.uid) if task.uid in drawn else over))
    return out


def _done_through(schedule: Schedule) -> dict[int, dt.datetime | str]:
    """The instant through which NOTHING under each summary task is left undone (3.1.0, ADR-0598),
    by its Unique ID, or why the file does not say (:data:`NO_STATUS_DATE`,
    :data:`NOT_SAID_UNDER`): the file's status date, or the earliest instant an unfinished task
    under it is undone from (:func:`_undone_from`). Under it by the file's outline, at any depth, a
    milestone too; never an inactive task, and never a summary's own dates, which only repeat
    those of its tasks: MS Project stores the EARLIEST of their Stops as a summary's Stop."""
    status = schedule.status_date
    if status is None:
        return {task.uid: NO_STATUS_DATE for task in schedule.tasks if task.summary}
    out: dict[int, dt.datetime | str] = {}
    open_: list[SchedTask] = []  # the tasks this one stands under
    for task, after in zip_longest(schedule.tasks, schedule.tasks[1:]):
        while open_ and open_[-1].outline_level >= task.outline_level:
            open_.pop()
        if after is not None and after.outline_level > task.outline_level:
            open_.append(task)
        elif task.active:
            end = status if task.percent >= 100 else _undone_from(task)
            for over in open_:
                held = out.get(over.uid, status)
                if isinstance(held, str) or isinstance(end, str):
                    out[over.uid] = NOT_SAID_UNDER
                else:
                    out[over.uid] = min(held, end)
    return {task.uid: out.get(task.uid, NOT_SAID_UNDER) for task in schedule.tasks if task.summary}


def _undone_from(task: SchedTask) -> dt.datetime | str:
    """Where the undone work of an unfinished task begins: its Start when it is not started; in
    progress, its Resume (where MS Project has put the work that remains, so work moved past the
    status date is not undone before it), or its Stop where the file stores no Resume. Never a
    guess: :data:`NOT_SAID_UNDER` where that date is missing or no date, where the work records of
    a task in progress could not be read, and for a summary with no task under it."""
    at = task.start
    if task.percent > 0:
        said = value(task, "std:Resume") or value(task, "std:Stop")
        at = None if task.segments_withheld else _parse_datetime(said or None)
    return NOT_SAID_UNDER if at is None or task.summary else at


def _pieces(task: SchedTask) -> tuple[tuple[dt.date, dt.date], ...]:
    """``OnePagerItem.pieces``: the DATES of the task's worked segments (``SchedTask.segments``,
    two or more; none of a summary, a milestone or a withheld task), held inside the task's own
    dates — the reader allows work a minute outside them — and to its two ends: the first piece
    starts at the stored start and the last ends at the stored finish, as an unsplit bar does
    whatever its first work record says."""
    if not task.segments:
        return ()
    first, last = _stored_dates(task)
    held = [
        (min(max(a.date(), first), last), min(max(b.date(), first), last)) for a, b in task.segments
    ]
    held[0] = (first, held[0][1])
    held[-1] = (held[-1][0], last)
    return tuple(held)


def schedule_sentences(
    mapping: FieldMapping, left_out: tuple[tuple[int, str], ...], drawn: int
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """``(problems, notes)`` of a schedule document: the ONE function that writes them, from what
    its record carries — the mapping's keys, the left-out ``(Unique ID, reason)`` pairs and the
    number of rows drawn — so a restored document says what the live one said (G35).

    ``problems``: one sentence counting the DISTINCT tasks left out, each by Unique ID with its
    reasons (ten spelled out at most). ``notes``: with a field still to choose, what to choose;
    with both chosen and no task flagged, that none is; with rows drawn and no field named — a
    slide rebuilt from a deck that lost its record (G27) — that the fields are not known. Counts
    and Unique IDs only — never a name, a field's label or anything else of the file."""
    problems: tuple[str, ...] = ()
    if left_out:
        reasons: dict[int, set[str]] = {}
        for uid, reason in left_out:
            if reason not in _REASON_WORDS:
                raise ValueError(
                    "A flagged task is left out for one of the reasons lane, undated, inactive, "
                    "nameless, reversed or project."
                )
            reasons.setdefault(uid, set()).add(reason)
        named = [
            f"Unique ID {uid} "
            f"({'; '.join(_REASON_WORDS[reason] for reason in LEFT_OUT_REASONS if reason in why)})"
            for uid, why in reasons.items()
        ]
        count = len(named)
        shown = named[:_NAMED] + ([f"{count - _NAMED} more"] if count > _NAMED else [])
        tasks = "task" if count == 1 else "tasks"
        problems = (f"{count} flagged {tasks} left out: {_series(shown)}.",)
    missing = [
        words
        for key, words in ((mapping.lane, _LANE_WORDS), (mapping.include, _INCLUDE_WORDS))
        if not key
    ]
    notes: tuple[str, ...] = ()
    if missing and drawn:
        # rows drawn with no field named: a deck that lost its record, rebuilt from its shapes
        # (LODESTAR 2.5, CONTRACT G27) — the fields were in the record it lost, never "nothing"
        notes = (_FIELDS_LOST,)
    elif missing:
        notes = (f"Nothing is drawn yet: choose {' and '.join(missing)}.",)
    elif not drawn and not left_out:
        notes = (_NONE_FLAGGED,)
    return problems, notes


def remap(doc: OnePagerDoc, mapping: FieldMapping) -> OnePagerDoc:
    """``doc`` derived again from the schedule it holds under a new ``mapping``, its slack with it
    (G23: new rows left underived would say "no path"); the pair's state it holds is kept."""
    schedule = _held(doc)
    return document(
        schedule, mapping, source=doc.source, digest=doc.schedule_digest, pair=doc.slack
    )


def retarget(
    prior: OnePagerDoc | None, current: OnePagerDoc | None, target: int | None
) -> tuple[OnePagerDoc | None, OnePagerDoc | None]:
    """The pair with ``target`` as the driving-slack target in BOTH documents (identical copies,
    G23), each side derived from its own file; a target a file lacks is that side's refusal
    (``unknown``), never an error. ``None`` CLEARS the target wherever a document holds the state
    — no schedule needed, a mixed pair's and a restored pair's too (G39 as amended, attack SK2-07).
    SETTING one needs a schedule held in both slots: an Excel list, an empty slot or a document
    restored from its record is :class:`Refused`, naming the slot."""
    show, change = _switches(prior, current)
    if target is None:
        return _cleared(prior, show, change), _cleared(current, show, change)
    left = _settable("prior", prior)
    right = _settable("current", current)
    return _with_state(left, target, show, change), _with_state(right, target, show, change)


def switch(
    prior: OnePagerDoc | None,
    current: OnePagerDoc | None,
    *,
    show: bool | None = None,
    change: bool | None = None,
) -> tuple[OnePagerDoc | None, OnePagerDoc | None]:
    """The pair with the switches "show driving slack" (``show``) and "show the change from PRIOR"
    (``change``) set — ``None`` keeps one as it is — as identical copies in every document that
    holds the state. A switch governs the painting alone: nothing is derived again (G38)."""
    was_show, was_change = _switches(prior, current)
    now_show = was_show if show is None else show
    now_change = was_change if change is None else change

    def one(doc: OnePagerDoc | None) -> OnePagerDoc | None:
        if doc is None or doc.slack is None:
            return doc
        return replace(doc, slack=replace(doc.slack, show_slack=now_show, show_change=now_change))

    return one(prior), one(current)


def adopt(doc: OnePagerDoc, other: OnePagerDoc | None) -> OnePagerDoc:
    """A schedule document loaded into a Compare slot: it takes the pair's state from the other
    slot's document — its target and switches — and derives its own side; with no state there (an
    empty slot, an Excel list) it starts from none: no target, both switches off. An Excel list's
    document holds no state and is returned as it is."""
    if doc.derived != DERIVED:
        return doc
    state = None if other is None else other.slack
    if state is None:
        return _with_state(doc, None, False, False)
    return _with_state(doc, state.target, state.show_slack, state.show_change)


def left_out_named(doc: OnePagerDoc) -> tuple[tuple[int, str, str], ...]:
    """``(Unique ID, name, reason)`` of each task the document leaves out — for the PAGE only, and
    only while the document holds its schedule (``()`` after a restore: the names need the file
    again). The name is the one the file stores, ``""`` when it stores none; never a made-up one.
    A task left out as the project summary task (kind ``project``) has ``""`` for its name under
    EVERY reason it is listed for, whatever the file stores — often the schedule's Title, which
    enters no sentence (G35; G51, ruling 13) — so the page shows that task by its reason."""
    if doc.schedule is None:
        return ()
    withheld = {uid for uid, reason in doc.left_out if reason == "project"}
    names = {task.uid: value(task, "std:Name") for task in doc.schedule.tasks}
    return tuple(
        (uid, "" if uid in withheld else names.get(uid, ""), reason) for uid, reason in doc.left_out
    )


# --- what the page says of a schedule's slot (CONTRACT G30: a schedule's own words) ---------------


def not_held(doc: OnePagerDoc) -> str:
    """Why ``doc`` — a schedule's document — holds no schedule, as a clause for a sentence that
    asks for the file again. Three states, told apart by what the document still carries: the
    session log let it go to keep at most :data:`MAX_HELD` in memory (its digest is kept: G36);
    it was rebuilt from the shapes of a deck that had lost its record (rows drawn, no field
    named: G27); or it was restored from its record (G24). Never one for another: "restored from
    its record" was said of all three."""
    if doc.schedule_digest:
        return (
            f"Marco keeps at most {MAX_HELD} schedules in memory at a time, and this one was let go"
        )
    mapping = doc.mapping
    if doc.items and (mapping is None or not (mapping.lane and mapping.include)):
        return _REBUILT
    return _RESTORED


def _not_held_sentence(doc: OnePagerDoc) -> str:
    return (
        f"The schedule this slide was drawn from is not held: {not_held(doc)}. "
        "Drop the schedule's file again to change its fields or its driving-slack target."
    )


def _left(doc: OnePagerDoc) -> str:
    """`` · N flagged task(s) left out`` — distinct tasks — or ``""``."""
    count = len({uid for uid, _reason in doc.left_out})
    if not count:
        return ""
    return f" · {count:,} flagged task{'' if count == 1 else 's'} left out"


def _again(doc: OnePagerDoc) -> str:
    """`` · its file is needed again to change its fields`` while the schedule is not held (G10)."""
    return "" if doc.schedule is not None else " · its file is needed again to change its fields"


def card_line(doc: OnePagerDoc) -> str:
    """The line under a schedule's file name on the Timeline's card: what it draws — items,
    swimlanes, tasks left out — in a schedule's words (an Excel list's card says which column
    its Unique IDs were read from: a schedule has no column)."""
    if not doc.items:
        return f"a schedule · nothing drawn yet{_left(doc)}{_again(doc)}"
    lanes = len({it.lane for it in doc.items})
    return (
        f"a schedule · {len(doc.items)} items · {lanes} swimlanes · by its tasks' Unique IDs"
        f"{_left(doc)}{_again(doc)}"
    )


def slot_line(doc: OnePagerDoc) -> str:
    """A Compare slot's line for a schedule: the file, what it draws, how many of its tasks are
    100 % complete and how many flagged tasks are left out — never "column B", "no status
    column" or "row(s) skipped", which are a sheet's."""
    if not doc.items:
        return f"Loaded {doc.source} · a schedule · nothing drawn yet{_left(doc)}{_again(doc)}."
    done = sum(1 for it in doc.items if item_done(it))
    return (
        f"Loaded {doc.source} · a schedule · {len(doc.items)} item(s) by Unique ID · {done} at "
        f"100 % complete{_left(doc)}{_again(doc)}."
    )


def timeline_waits(doc: OnePagerDoc, parts: Sequence[OnePagerDoc] = ()) -> tuple[str, str]:
    """``(takeaway, its line)`` — plain text — of a schedule's document that draws no task: why,
    in the document's own words (what to choose, that no task is flagged, or that every flagged
    task is left out), and what was read — never that no list is loaded: one is.

    On a Timeline of SEVERAL schedules (``doc.files``: two or more; ``parts`` their documents,
    in order) it names every file and says how many schedules — and, while each part holds its
    schedule, how many tasks they have between them — never "a.xml + b.xml is a schedule" (verify
    F8: the merged document holds no schedule of its own)."""
    if len(doc.files) >= 2:
        names = list(doc.files)
        series = names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"
        held = [part.schedule for part in parts]
        tasks = (
            sum(len(schedule.tasks) for schedule in held if schedule is not None)
            if held and all(schedule is not None for schedule in held)
            else None
        )
        count = "" if tasks is None else f" of {tasks:,} task{'' if tasks == 1 else 's'}"
        return (
            nothing_drawn(doc),
            f"{series} are {len(names)} schedules{count}. The slide draws the tasks the shared "
            "include flag marks in every file, each in the swimlane the shared swimlane field "
            "names, with the start and finish dates its schedule stores.",
        )
    read = (
        f"{doc.source} is a schedule"
        if doc.schedule is None
        else f"{doc.source} is a schedule of {len(doc.schedule.tasks):,} "
        f"task{'' if len(doc.schedule.tasks) == 1 else 's'}"
    )
    return (
        nothing_drawn(doc),
        f"{read}. The slide draws the tasks its include flag marks, each in the swimlane its "
        "swimlane field names, with the start and finish dates the schedule stores.",
    )


def compare_waits(prior: OnePagerDoc | None, current: OnePagerDoc | None) -> tuple[str, str] | None:
    """``(takeaway, its line)`` — plain text — while Compare cannot draw and a slot holds a
    SCHEDULE; ``None`` when neither does (two Excel lists, or nothing: their words stand). One
    slot loaded: which, and that the other is waited for. Both loaded and nothing to compare:
    what each file lacks — a schedule draws no task (its own note says why), an Excel list has
    no usable row. And where one file draws items while a schedule beside it WAITS for its
    fields (the pair's gate: nothing is compared), which slot waits and what to choose."""
    slots = (("PRIOR", prior), ("CURRENT", current))
    if not any(doc is not None and words(doc.derived).schedule for _slot, doc in slots):
        return None
    loaded = [(slot, doc) for slot, doc in slots if doc is not None]
    waiting = [slot for slot, doc in loaded if waits_for_fields(doc)]
    if len(loaded) == 2 and waiting and any(doc.items for _slot, doc in loaded):
        # fields chosen on ONE side (or an Excel list beside a schedule with none): nothing is
        # compared until the other has its own — never "N removed" of tasks never drawn
        slot = waiting[0]
        other = "CURRENT" if slot == "PRIOR" else "PRIOR"
        return (
            f"Choose the {slot} schedule's swimlane field and include flag to compare it with "
            f"{other}.",
            f"Nothing is compared while a schedule waits for its fields. {slot}: "
            f"{nothing_drawn(dict(loaded)[slot])}",
        )
    if len(loaded) == 1:
        slot = loaded[0][0]
        other = "CURRENT" if slot == "PRIOR" else "PRIOR"
        return (
            f"The {slot} schedule is loaded — drop a file on the {other} slot to compare.",
            _PAIR_LINE,
        )
    lacks = [
        f"the {slot} schedule draws no task"
        if words(doc.derived).schedule
        else f"the {slot} list has no usable item"
        for slot, doc in loaded
    ]
    why = " ".join(
        f"{slot}: {nothing_drawn(doc)}" for slot, doc in loaded if words(doc.derived).schedule
    )
    return f"Nothing to compare yet: {' and '.join(lacks)}.", why


def _headed(schedule: Schedule, key: str, label: str) -> str:
    """An extra field's heading: its label, and for a duration the day its ``d`` is counted in
    (E-11-F2) — ``"Duration (d = 8 h)"``. Default words, the operator's to change."""
    day = duration_day(schedule, key)
    return f"{label} ({day})" if day else label


#: The day :func:`_headed` adds to a duration's heading — what :func:`_file_labels` takes off
#: again, so the day LODESTAR names is never read as the FILE's own heading (ATTACK-R A-4).
_DAY_SUFFIX = re.compile(r" \(d = [0-9]+(?:\.[0-9]+)? h\)$")


def _file_labels(doc: OnePagerDoc) -> dict[str, str]:
    """Each chosen field's heading AS ITS FILE GIVES IT: read from the file while the document
    holds it (:func:`chosen_labels`); after a restore the extras' recorded labels without the day
    :func:`_headed` added (a record carries no swimlane or include label: those are not known)."""
    if doc.schedule is not None:
        return chosen_labels(doc)
    return {key: _DAY_SUFFIX.sub("", label) for key, label in doc.extra_fields}


def differently_headed(prior: OnePagerDoc, current: OnePagerDoc) -> tuple[tuple[str, str], ...]:
    """``(PRIOR's heading, CURRENT's heading)`` of every field BOTH documents choose — the
    swimlane field, the include flag and the extras, paired by MS Project's field id — whose
    headings differ (E-11-F1, lead ruling R-91: never a silent pairing). Each side's heading is
    its OWN file's (:func:`_file_labels`) — never with the day LODESTAR names beside a duration,
    which is LODESTAR's words, not the file's (ATTACK-R A-4: two files that both head Duration
    "Duration" under an 8- and a 10-hour day are headed ALIKE; the tables name each day); a
    field whose heading a side cannot give (a restored swimlane or include flag) is not compared."""
    if prior.mapping is None or current.mapping is None:
        return ()
    mine, theirs = _file_labels(prior), _file_labels(current)
    a, b = prior.mapping, current.mapping
    keys = [k for k in (a.lane, a.include) if k and k in (b.lane, b.include)]
    keys += [k for k in a.extras if k in b.extras and k not in keys]
    return tuple(
        (mine[k], theirs[k]) for k in keys if k in mine and k in theirs and mine[k] != theirs[k]
    )


def reuse_mapping(schedule: Schedule, mapping: FieldMapping | None) -> FieldMapping:
    """The other Compare slot's ``mapping`` as far as THIS ``schedule`` carries it — what a schedule
    newly loaded into a slot starts from (D5). Fields are matched by KEY — a custom field's key is
    MS Project's own field id — never by a label or an alias. It is reused only when this file
    carries the swimlane field, and the include field as a Yes / No field; the extra fields it
    carries are kept, in their order, and the rest dropped. Anything less — no mapping, one still
    incomplete, a swimlane or include field this file lacks — is the unmapped state every upload
    starts in (the narrowest reading: the contract does not say what part of a mapping carries)."""
    if mapping is None or not mapping.lane or not mapping.include:
        return FieldMapping()
    kinds = {field.key: field.kind for field in schedule.fields}
    if mapping.lane not in kinds or kinds.get(mapping.include) not in {"flag", "bool"}:
        return FieldMapping()
    extras = tuple(key for key in mapping.extras if key in kinds)
    return FieldMapping(mapping.lane, mapping.include, extras)


def find_schedule(docs: Iterable[OnePagerDoc | None], digest: str) -> Schedule | None:
    """The ``Schedule`` a document of ``docs`` holds for ``digest`` — the first in the order
    given — or ``None``. A restored document's empty digest matches nothing."""
    if not digest:
        return None
    for doc in docs:
        if doc is not None and doc.schedule is not None and doc.schedule_digest == digest:
            return doc.schedule
    return None


# --- a Timeline drawn from SEVERAL schedules (LODESTAR 2.7, build 2, item 9) ---------------------

#: The most schedules ONE Timeline draws from (lead ruling A188): a seventh is refused by name.
#: With Compare's PRIOR and CURRENT that is :data:`MAX_HELD`, the memory bound.
MAX_PARTS = 6


@dataclass(frozen=True)
class Part:
    """One schedule of a Timeline drawn from several (item 9): ``doc`` is EXACTLY the document a
    one-file upload of that file builds (:func:`document`), bare keys and all; ``ordinal`` is its
    stable number — 1 for the file the Timeline started with, whose items keep their bare keys,
    and for a file added later the next number, given once and NEVER renumbered: removing a part
    renames no other part's keys, so a logic link made on one survives adding or removing a
    file (:func:`part_key`)."""

    ordinal: int
    doc: OnePagerDoc


def part_key(ordinal: int, key: str) -> str:
    """An item's key on a Timeline of several schedules: the part's own key for the first file
    (ordinal 1 — a one-file Timeline's keys, unchanged), else that key behind the part's stable
    ordinal (``s2.`` …): the same Unique ID in two files is two items, never one."""
    return key if ordinal == 1 else f"s{ordinal}.{key}"


def shown_names(sources: Iterable[str]) -> tuple[str, ...]:
    """Each part's file name as the page and the exports show it, in order: its own name, and a
    second file of the SAME name ``Schedule.mpp (2)`` (the next free number) — a file name alone
    is not unique (premise P-J)."""
    used: set[str] = set()
    out: list[str] = []
    for source in sources:
        name, n = source, 1
        while name in used:
            n += 1
            name = f"{source} ({n})"
        used.add(name)
        out.append(name)
    return tuple(out)


def _merged_extras(parts: Sequence[Part]) -> tuple[tuple[str, str], ...]:
    """The merged document's extra fields — the Excel columns — keyed by MS Project's field id
    across the files, in the order they are first chosen. A field two files head differently
    is headed by both headings, ``"A / B"`` (each as its own document heads it: a duration's
    day included), never by one of them alone."""
    order: list[str] = []
    heads: dict[str, list[str]] = {}
    for part in parts:
        for key, label in part.doc.extra_fields:
            if key not in heads:
                order.append(key)
                heads[key] = []
            if label not in heads[key]:
                heads[key].append(label)
    return tuple((key, " / ".join(heads[key])) for key in order)


def merge(parts: Sequence[Part]) -> OnePagerDoc | None:
    """The ONE document a Timeline drawn from ``parts`` shows, exports and records the view of —
    ``None`` for no part, and for ONE part that part's document UNCHANGED (the same object): a
    one-file Timeline is what it was, byte for byte.

    With two or more: every part's items in part order, each keyed by :func:`part_key` and
    carrying its file's shown name (:func:`shown_names`) in ``file``; one swimlane band per
    swimlane NAME across the files (the layout merges equal names); the shared swimlane field and
    include flag, and the extras keyed by field id (:func:`_merged_extras`); each part's problems
    and notes behind its file's name; the LATEST status date when every part's file records one,
    else none — the page then draws the computer's date and says why (item 9's data-date rule).
    It holds no schedule and no digest (the parts hold them) and names its files in ``files``,
    so it is never taken for a restored or a let-go document."""
    if not parts:
        return None
    if len(parts) == 1:
        return parts[0].doc
    names = shown_names(part.doc.source for part in parts)
    items = tuple(
        replace(it, key=part_key(part.ordinal, it.key), file=name)
        for part, name in zip(parts, names, strict=True)
        for it in part.doc.items
    )
    first = parts[0].doc.mapping or FieldMapping()
    extras = _merged_extras(parts)
    dates = [part.doc.status_date for part in parts]
    return OnePagerDoc(
        " + ".join(names),
        SHEET,
        items,
        tuple(
            f"{name}: {said}"
            for part, name in zip(parts, names, strict=True)
            for said in part.doc.problems
        ),
        tuple(
            f"{name}: {said}"
            for part, name in zip(parts, names, strict=True)
            for said in part.doc.notes
        ),
        layout=START_FINISH,
        status_column="",
        uid_column="B",
        derived=DERIVED,
        extra_fields=extras,
        mapping=FieldMapping(first.lane, first.include, tuple(key for key, _label in extras)),
        status_date=max(d for d in dates if d is not None)
        if all(d is not None for d in dates)
        else None,
        files=names,
    )


def assemble(pairs: Sequence[tuple[int, OnePagerDoc]]) -> tuple[tuple[Part, ...], OnePagerDoc]:
    """A Timeline of several schedules rebuilt from its record (format 5): ``(ordinal, document)``
    per part, in order -> the parts and their merged document. A record no export writes is
    refused by a :class:`ValueError` whose message is a clause (the restore names it): fewer
    than two parts or more than :data:`MAX_PARTS`, an ordinal that is not a whole number from 1
    or is given twice, parts that do not share one swimlane field and include flag, or more
    than six extra fields between them."""
    if not 2 <= len(pairs) <= MAX_PARTS:
        raise ValueError(f"the record holds {len(pairs)} schedules; a Timeline draws 2 to 6")
    ordinals = [ordinal for ordinal, _doc in pairs]
    if any(isinstance(o, bool) or not isinstance(o, int) or o < 1 for o in ordinals):
        raise ValueError("the record numbers a schedule with no whole number from 1")
    if len(set(ordinals)) != len(ordinals):
        raise ValueError("the record numbers two schedules alike")
    shared = {
        (d.mapping.lane, d.mapping.include) if d.mapping is not None else ("", "")
        for _o, d in pairs
    }
    if len(shared) != 1:
        raise ValueError("the record's schedules do not share one swimlane field and include flag")
    parts = tuple(Part(ordinal, doc) for ordinal, doc in pairs)
    if len(_merged_extras(parts)) > MAX_EXTRAS:
        raise ValueError(f"the record's schedules add more than {MAX_EXTRAS} Excel columns")
    merged = merge(parts)
    if merged is None:  # pragma: no cover - two parts or more always merge
        raise ValueError("the record holds no schedule")
    return parts, merged


def holds_parts(st: object) -> bool:
    """Whether ``st``'s Timeline draws from two or more schedules: its parts, and the merged
    document of exactly those parts in its list slot (a writer that replaced the list without
    them leaves parts no document is made of — those are not held: :func:`timeline_parts`)."""
    parts = getattr(st, "onepager_parts", ())
    doc = getattr(st, "onepager", None)
    return (
        isinstance(parts, tuple)
        and len(parts) >= 2
        and isinstance(doc, OnePagerDoc)
        and len(doc.files) == len(parts)
    )


def timeline_parts(st: object) -> tuple[Part, ...]:
    """The schedules ``st``'s Timeline draws from: its parts (:func:`holds_parts`); else its one
    schedule document as part 1; else none (an Excel list, or nothing)."""
    if holds_parts(st):
        parts: tuple[Part, ...] = getattr(st, "onepager_parts", ())
        return parts
    doc = getattr(st, "onepager", None)
    if isinstance(doc, OnePagerDoc) and doc.derived == DERIVED and not doc.files:
        return (Part(1, doc),)
    return ()


def _field_said(parts: Sequence[Part], key: str, what: str) -> str:
    """How a refusal names a shared field: ``what``, then its heading in the first part whose
    file is held (page only: a refusal is the page's banner and toast)."""
    for part in parts:
        if part.doc.schedule is not None:
            label = next((f.label for f in part.doc.schedule.fields if f.key == key), "")
            if label:
                return f"{what} “{label}”"
    return what


def add_part(
    parts: Sequence[Part], schedule: Schedule, *, source: str, digest: str
) -> tuple[Part, ...]:
    """``parts`` with ``schedule`` added as a new part, derived under the SHARED fields — the
    swimlane field and include flag of the parts, and the extras this file carries — and given
    the next ordinal; or :class:`Refused`, naming the file: no schedule with its fields chosen
    to add to, :data:`MAX_PARTS` drawn already, or a file that lacks the swimlane field or the
    include flag (a sentence naming the file and the field)."""
    if not parts:
        raise Refused(
            f"{source} was not added: “Add another schedule” adds to the schedule the Timeline "
            "draws — drop a schedule on the list slot first."
        )
    if len(parts) >= MAX_PARTS:
        raise Refused(
            f"{source} was not added: a Timeline draws at most {MAX_PARTS} schedules. Remove one "
            "to add another."
        )
    merged = merge(parts)
    mapping = None if merged is None else merged.mapping
    if mapping is None or not (mapping.lane and mapping.include):
        raise Refused(
            f"{source} was not added: choose the swimlane field and the include flag of the "
            "Timeline's schedule first — every schedule added uses the same two."
        )
    kinds = {field.key: field.kind for field in schedule.fields}
    lacks = []
    if mapping.lane not in kinds:
        lacks.append(_field_said(parts, mapping.lane, "the swimlane field"))
    if kinds.get(mapping.include) not in {"flag", "bool"}:
        lacks.append(_field_said(parts, mapping.include, "the include flag"))
    if lacks:
        raise Refused(
            f"{source} was not added: it lacks {' and '.join(lacks)}. Every schedule of a "
            "Timeline uses the same swimlane field and include flag."
        )
    extras = tuple(key for key in mapping.extras if key in kinds)
    doc = document(
        schedule, FieldMapping(mapping.lane, mapping.include, extras), source=source, digest=digest
    )
    return (*parts, Part(max(part.ordinal for part in parts) + 1, doc))


def remap_parts(parts: Sequence[Part], mapping: FieldMapping) -> tuple[Part, ...]:
    """Every part derived again under the SHARED ``mapping`` — its extras those each file carries
    — or :class:`Refused`, naming the file: one whose schedule is not held, or that lacks the
    swimlane field or the include flag, or an extra field no file carries."""
    for part in parts:
        if part.doc.schedule is None:
            raise Refused(
                f"{part.doc.source} is not held: {not_held(part.doc)}. Drop its file on “Add "
                "another schedule” again, or remove it, to change the Timeline's fields."
            )
    out: list[Part] = []
    carried: set[str] = set()
    for part in parts:
        fields = part.doc.schedule.fields if part.doc.schedule is not None else ()
        kinds = {field.key: field.kind for field in fields}
        lacks = []
        if mapping.lane and mapping.lane not in kinds:
            lacks.append(_field_said(parts, mapping.lane, "the swimlane field chosen"))
        if mapping.include and kinds.get(mapping.include) not in {"flag", "bool"}:
            lacks.append(_field_said(parts, mapping.include, "the include flag chosen"))
        if lacks:
            raise Refused(
                f"{part.doc.source} lacks {' and '.join(lacks)}: every schedule of the "
                "Timeline uses the same swimlane field and include flag. Nothing changed."
            )
        extras = tuple(key for key in mapping.extras if key in kinds)
        carried.update(extras)
        out.append(
            Part(part.ordinal, remap(part.doc, FieldMapping(mapping.lane, mapping.include, extras)))
        )
    unknown = sum(1 for key in mapping.extras if key not in carried)
    if unknown:
        raise Refused(
            f"{unknown} of the extra fields chosen {'is' if unknown == 1 else 'are'} a field of "
            "none of the Timeline's schedules. Nothing changed."
        )
    return tuple(out)


def parts_offer(parts: Sequence[Part], which: str) -> tuple[tuple[str, str], ...]:
    """The swimlane (``which`` ``"lane"``) or include (``"include"``) choices of a Timeline of
    several schedules: the first part's offer, less a field some other held file lacks (every
    file must carry the shared field). ``()`` while any part's schedule is not held."""
    if any(part.doc.schedule is None for part in parts):
        return ()
    merged = merge(parts)
    first = replace(parts[0].doc, mapping=None if merged is None else merged.mapping)
    offer = lane_offer(first) if which == "lane" else include_offer(first)
    keys = [
        {f.key for f in (text_fields if which == "lane" else flag_fields)(part.doc.schedule)}
        for part in parts[1:]
        if part.doc.schedule is not None
    ]
    return tuple((key, label) for key, label in offer if all(key in k for k in keys))


def parts_extra_offer(
    parts: Sequence[Part],
) -> tuple[tuple[str, tuple[tuple[str, str], ...]], ...]:
    """What "add an Excel column" offers on a Timeline of several schedules: every field ANY held
    file carries (a file that lacks it shows the column blank), first by the first file that
    carries it, less what every table shows, the shared swimlane field and include flag and the
    columns added already. ``()`` while any part's schedule is not held."""
    if any(part.doc.schedule is None for part in parts):
        return ()
    merged = merge(parts)
    mapping = (merged.mapping if merged is not None else None) or FieldMapping()
    groups: dict[str, list[tuple[str, str]]] = {}
    seen: set[str] = set()
    for part in parts:
        for group, found in extra_offer(replace(part.doc, mapping=mapping)):
            for key, label in found:
                if key not in seen:
                    seen.add(key)
                    groups.setdefault(group, []).append((key, label))
    return tuple((group, tuple(found)) for group, found in groups.items())


# --- the page's FACTS about a schedule's slot (stage C: pure functions of a document) ------------


def refusal_sentence(kind: str, target: int, side: str) -> str:
    """The sentence for a driving-slack refusal of ``kind`` — the ONE function that writes it
    (G23), for a live pair and a restored one alike: the target's Unique ID and the side
    (``"PRIOR"`` / ``"CURRENT"``) are its only variables. A kind that is none of the eight, or a
    side that is neither, is refused: there is no true sentence for it."""
    if kind not in _REFUSALS:
        raise ValueError("A driving-slack refusal is of one of the eight kinds the reader names.")
    if side not in ("PRIOR", "CURRENT"):
        raise ValueError("A driving-slack refusal is the PRIOR or the CURRENT schedule's.")
    return _REFUSALS[kind].format(t=target, side=side)


@dataclass(frozen=True)
class Counts:
    """A schedule document's counts, from the document alone (so they survive a restore):
    ``selected`` tasks — those ``select()`` keeps; the slide may still leave some OFF —, in how
    many ``lanes``; ``left_out``, DISTINCT flagged tasks left out; ``flagged``, their sum."""

    flagged: int
    selected: int
    lanes: int
    left_out: int


def counts(doc: OnePagerDoc) -> Counts:
    """:class:`Counts` of ``doc``."""
    selected = len(doc.items)
    left = len({uid for uid, _reason in doc.left_out})
    return Counts(selected + left, selected, len({it.lane for it in doc.items}), left)


def left_out_listed(
    doc: OnePagerDoc, cap: int = LEFT_OUT_CAP
) -> tuple[tuple[tuple[int, str | None, tuple[str, ...]], ...], tuple[tuple[str, int], ...]]:
    """``(listed, rest)`` — the tasks ``doc`` leaves out, for the PAGE only (G35). ``listed``:
    one entry per TASK, in the document's order, ``cap`` at most: its Unique ID, its name and
    its reasons in words. The name is ``None`` where it is WITHHELD — the project summary task's,
    under every reason it has (it is often the schedule's Title: G51; the page shows that task
    by its reason) — and where the schedule is not held (after a restore: Unique IDs and reasons
    only); ``""`` when the file stores none. ``rest``: the tasks past the cap, counted by
    reason's words. One pass over the schedule's tasks, for the names of the listed alone."""
    reasons: dict[int, list[str]] = {}
    for uid, reason in doc.left_out:
        reasons.setdefault(uid, []).append(reason)
    order = list(reasons)
    shown = order[: max(cap, 0)]
    wanted = {uid for uid in shown if "project" not in reasons[uid]}
    names: dict[int, str] = {}
    if doc.schedule is not None and wanted:
        names = {
            task.uid: value(task, "std:Name") for task in doc.schedule.tasks if task.uid in wanted
        }
    listed = tuple(
        (
            uid,
            names.get(uid, "") if uid in wanted and doc.schedule is not None else None,
            tuple(_REASON_WORDS[r] for r in LEFT_OUT_REASONS if r in reasons[uid]),
        )
        for uid in shown
    )
    more: dict[str, int] = {}
    for uid in order[len(shown) :]:
        for reason in LEFT_OUT_REASONS:
            if reason in reasons[uid]:
                more[_REASON_WORDS[reason]] = more.get(_REASON_WORDS[reason], 0) + 1
    return listed, tuple(more.items())


def target_name(doc: OnePagerDoc) -> str | None:
    """The driving-slack target's name for the PAGE alone (G49: a target that is not drawn is
    named on the page and in nothing that leaves), read from the schedule ``doc`` holds by the
    target's Unique ID: the stored name, ``""`` when the file stores none. ``None`` for no
    target, a schedule not held, a task the file lacks — and Unique ID 0, the project summary
    task, whose name is often the schedule's Title (G51). Never a made-up name."""
    slack = doc.slack
    if slack is None or slack.target is None or slack.target == 0 or doc.schedule is None:
        return None
    for task in doc.schedule.tasks:
        if task.uid == slack.target:
            return value(task, "std:Name")
    return None


def slack_valued(doc: OnePagerDoc) -> int:
    """How many of ``doc``'s selected tasks carry a driving-slack value (a logic path to the
    target)."""
    return sum(1 for it in doc.items if it.slack_days is not None)


def _offer(
    fields: tuple[FieldDef, ...], schedule: Schedule, in_force: str
) -> tuple[tuple[str, str], ...]:
    out = [(f.key, f.label) for f in fields]
    if in_force and in_force not in {key for key, _label in out}:
        # a hand-made request or a restored record holds a field outside the offer: the select
        # must show the truth — with no matching option it would post its first, and empty it
        label = next((f.label for f in schedule.fields if f.key == in_force), in_force)
        out.append((in_force, f"{label} — not offered here"))
    return tuple(out)


def lane_offer(doc: OnePagerDoc) -> tuple[tuple[str, str], ...]:
    """``(key, label)`` of the swimlane choices of the schedule ``doc`` holds — its Text1 to
    Text30, alias first — ending with the field in force when it is none of them. ``()`` when
    the schedule is not held."""
    if doc.schedule is None:
        return ()
    in_force = "" if doc.mapping is None else doc.mapping.lane
    return _offer(text_fields(doc.schedule), doc.schedule, in_force)


def include_offer(doc: OnePagerDoc) -> tuple[tuple[str, str], ...]:
    """As :func:`lane_offer`, for the include flag: the schedule's Flag1 to Flag20."""
    if doc.schedule is None:
        return ()
    in_force = "" if doc.mapping is None else doc.mapping.include
    return _offer(flag_fields(doc.schedule), doc.schedule, in_force)


def extra_offer(doc: OnePagerDoc) -> tuple[tuple[str, tuple[tuple[str, str], ...]], ...]:
    """What "add an Excel column" offers, ``(group, ((key, label), …))`` — the standard fields
    the file carries, then its custom fields — less the four fields every table shows, the
    swimlane, the include flag and what is chosen already. ``()`` when the schedule is not held.
    A field added is a column of the Excel export, the DATA drawer and the record, never drawn
    on the slide (LODESTAR 2.7, build 2, item 10)."""
    if doc.schedule is None:
        return ()
    mapping = doc.mapping or FieldMapping()
    taken = {*TABLE_FIELDS, mapping.lane, mapping.include, *mapping.extras}
    groups: dict[str, list[tuple[str, str]]] = {}
    for f in doc.schedule.fields:
        if f.key not in taken:
            groups.setdefault(
                "Custom fields" if f.group == "custom" else "Standard fields", []
            ).append((f.key, f.label))
    return tuple((group, tuple(found)) for group, found in groups.items())


def chosen_labels(doc: OnePagerDoc) -> dict[str, str]:
    """The labels of ``doc``'s chosen fields by key, read from ITS OWN file while it is held
    (a custom field's id may be another field in another project); after a restore the extras'
    labels the document carries, and no other."""
    labels = dict(doc.extra_fields)
    if doc.schedule is not None and doc.mapping is not None:
        wanted = {doc.mapping.lane, doc.mapping.include, *doc.mapping.extras}
        labels.update({f.key: f.label for f in doc.schedule.fields if f.key in wanted})
    return labels


# --- the memory bound (G36) ---------------------------------------------------------------------

#: The most DISTINCT schedules a session holds at once (CONTRACT G36), counted by identity over
#: everything that can hold one: the slots — the Timeline's list and EVERY schedule it draws from
#: (its parts, LODESTAR 2.7 item 9), Compare's PRIOR and CURRENT —, every capture of the session
#: log — undo's and redo's — and the documents in the layout cache's keys. A ``Schedule`` is
#: large — measured, about 24 MB for the 23.8 MB reference file and about 260 MB for 200,000 lean
#: tasks — and the log keeps sixty captures by reference. EIGHT since LODESTAR 2.7 (lead ruling
#: A188; it was four): a Timeline draws from at most :data:`MAX_PARTS` schedules, and Compare
#: holds two, all of them live — the bound never lets go of a schedule a slot or a part holds.
MAX_HELD = 8

#: Whatever a capture or a cache key holds: its documents are found among its values by type —
#: a document, a :class:`Part`'s document, or one inside a tuple of them (a Timeline's parts),
#: however deep: a walk that looked ONE level down let the parts' schedules escape the count
#: (premise P-K: seven held under a bound of four).
Values = tuple[object, ...]


def _docs_in(value: object) -> Iterable[OnePagerDoc]:
    """Every document ``value`` holds: itself, a part's, or one inside a tuple, at any depth."""
    if isinstance(value, OnePagerDoc):
        yield value
    elif isinstance(value, Part):
        yield value.doc
    elif isinstance(value, tuple):
        for member in value:
            yield from _docs_in(member)


def bound(
    slots: tuple[object, ...],
    captures: tuple[Values, ...],
    keys: tuple[Values, ...],
) -> tuple[tuple[object, ...], tuple[Values, ...], tuple[bool, ...]]:
    """The session's documents with at most :data:`MAX_HELD` distinct schedules among them — the
    walk the session log runs after every step it logs, every undo and every redo (G36).

    ``slots`` are the slots' values — the three slots' documents and the Timeline's parts (a
    tuple of :class:`Part`); ``captures`` every capture of the log, NEAREST the present first
    (the step undo would restore, then redo's, and so on outwards); ``keys`` the layout cache's
    keys. A document is found at any depth: in a part, in a tuple of parts, in a tuple of those
    (:func:`_docs_in`). Returns the slots, the captures (each the SAME tuple — and every part
    and tuple in it the same object — when nothing in it changed) and, per key, whether its
    entry may stay.

    1. **Interned by digest.** A document holding a schedule whose digest — of the uploaded bytes —
       a capture, a cache key or another slot holds already takes that HELD object (B2's
       :func:`find_schedule`, the slots looked at last: a schedule just committed is the fresh
       one) and the fresh one is let go. Only the schedule: the document is a new one, so a file
       dropped twice is still a new document and a logged step (``perform`` goes by identity).
    2. **Eight kept**: every slot's and every LIVE part's (never let go, however many), then the
       nearest captures' in order, then the cache's. A capture past them keeps its documents —
       items, rows, digest: it draws exactly as it did and compares equal — without their
       schedule: "needs the file again", as after a restore. A cache entry that holds one past
       them is dropped, never rewritten: it is laid out again when asked for."""
    holding = [
        doc
        for values in (*captures, *keys, slots)
        for doc in _docs_in(values)
        if doc.schedule is not None
    ]
    if not holding:
        return slots, captures, tuple(True for _ in keys)
    canon: dict[int, Schedule] = {}  # id of a held schedule -> the object every holder takes
    for doc in holding:
        if doc.schedule is not None and id(doc.schedule) not in canon:
            held = find_schedule(holding, doc.schedule_digest)
            canon[id(doc.schedule)] = doc.schedule if held is None else held
    kept: dict[int, Schedule] = {}
    for values in (slots, *captures, *keys):  # the slots first: never let go
        for member in _docs_in(values):
            if member.schedule is not None:
                taken = canon[id(member.schedule)]
                if id(taken) not in kept and (len(kept) < MAX_HELD or values is slots):
                    kept[id(taken)] = taken
    done: dict[int, OnePagerDoc] = {}

    def held_doc(doc: OnePagerDoc) -> OnePagerDoc:
        """``doc`` holding its schedule's held object, or none past the bound — ``doc`` itself
        when that is what it holds (one new document per document, however often it is held)."""
        if doc.schedule is None:
            return doc
        if id(doc) not in done:
            taken = canon[id(doc.schedule)]
            schedule = taken if id(taken) in kept else None
            done[id(doc)] = doc if doc.schedule is schedule else replace(doc, schedule=schedule)
        return done[id(doc)]

    def rebuilt(value: object) -> object:
        """``value`` with each document it holds, at any depth, as :func:`held_doc` has it —
        ``value`` itself (the same object) when none changed."""
        if isinstance(value, OnePagerDoc):
            return held_doc(value)
        if isinstance(value, Part):
            doc = held_doc(value.doc)
            return value if doc is value.doc else replace(value, doc=doc)
        if isinstance(value, tuple):
            now = tuple(rebuilt(v) for v in value)
            return value if all(a is b for a, b in zip(now, value, strict=True)) else now
        return value

    def capture_of(values: Values) -> Values:
        now = rebuilt(values)
        return now if isinstance(now, tuple) else values

    def stays(key: Values) -> bool:
        return all(doc.schedule is None or held_doc(doc) is doc for doc in _docs_in(key))

    return (
        tuple(rebuilt(value) for value in slots),
        tuple(capture_of(values) for values in captures),
        tuple(stays(key) for key in keys),
    )


# --- the derivation's parts ---------------------------------------------------------------------


def _check(schedule: Schedule, mapping: FieldMapping) -> None:
    kinds = {field.key: field.kind for field in schedule.fields}
    if mapping.lane and mapping.lane not in kinds:
        raise Refused("The swimlane field chosen is not a field of this schedule.")
    if mapping.include and kinds.get(mapping.include) not in {"flag", "bool"}:
        raise Refused(
            "The field chosen to mark the tasks to draw is not a Yes / No field of this schedule."
        )
    unknown = sum(1 for key in mapping.extras if key not in kinds)
    if unknown:
        raise Refused(
            f"{unknown} of the extra fields chosen {'is' if unknown == 1 else 'are'} not a field "
            "of this schedule."
        )
    if len(set(mapping.extras)) != len(mapping.extras):
        raise Refused("An extra field was chosen twice; each is shown once.")
    if any(key in TABLE_FIELDS for key in mapping.extras):
        raise Refused(_TABLE_FIELD)


def _stored_dates(task: SchedTask) -> tuple[dt.date, dt.date]:
    start, finish = task.start, task.finish
    if start is None or finish is None:  # select() keeps no such task
        raise ValueError(f"Unique ID {task.uid} has no stored start or finish.")
    return start.date(), finish.date()


#: Why a task IN PROGRESS is drawn without shading when its file records no Stop date (LODESTAR
#: 2.7, build 2, debt A; REVIEW-B N2; the operator's ruling of 2026-12-20: name it, no shading, no
#: invented number). Ruling 24 shades to the Stop and nothing else: no span is derived (a percent
#: of the duration is not where MS Project's progress bar ends). Fixed words, nothing of the file
#: (LAW 1); the page names it, like a task whose work records the reader WITHHELD, which is told
#: by the reader's own reason (``SchedTask.segments_withheld``, one of
#: ``schedule_read.SEGMENTS_WITHHELD``).
NO_STOP = "it is in progress and the file records no Stop date"
#: ...and when the file DOES record a Stop, on or before the task's Start (verify F6: MS Project
#: writes one — EVM1's UID 17, 99 % with its Stop on its Start): the same unshaded bar, said as
#: what the file records.
STOP_NOT_AFTER = "it is in progress and the Stop date the file records is not after its Start"

#: ...and why a SUMMARY task in progress is (3.1.0, ADR-0598): the file holds no status date; it
#: does not say how far a task under the summary is done; or the instant :func:`_done_through`
#: gives is not after the summary's Start.
NO_STATUS_DATE = "it is a summary task in progress and the file records no status date"
NOT_SAID_UNDER = (
    "it is a summary task in progress and the file does not say how far the work under it is done"
)
UNDONE_AT_START = (
    "it is a summary task in progress and the status date, or work left undone under it, is not "
    "after its Start"
)


def unshaded_why(task: SchedTask, through: dt.datetime | str = "") -> str:
    """Why the page must name ``task``: it is drawn WITHOUT the shading a reader would look for, or
    solid though nobody could read where its work stops — or ``""``. The ONE answer
    :func:`_done_part` and the studio's notice both read, so the slide and the page cannot
    disagree.

    A task whose work stopped has been shaded since LODESTAR 2.9, on the pieces it was worked in
    (``OnePagerItem.pieces``), and so is named no more: from 2.5.0 to 2.8.1, which drew no stop,
    one whose done point lay past a stop had no shading (lead rulings R-86, R-90).

    An IN-PROGRESS task — not a summary, not a milestone, more than 0 % and less than 100 % —
    whose file stores no Stop, or a Stop not after its Start, has no shading to lose: it was
    never shaded (:func:`_shading`'s LAW 2 ``None``) and the page said nothing of it until
    LODESTAR 2.7. It answers :data:`NO_STOP` (debt A) — :data:`STOP_NOT_AFTER` where the file
    stores a Stop that is not after the Start (verify F6) — and its done part stays ``None``.
    A SUMMARY in progress (3.1.0) answers what ``through``, its :func:`_done_through`, says is
    missing, or :data:`UNDONE_AT_START`.

    A WITHHELD task is asked for FIRST, whatever its percent (LODESTAR 2.9, R-A193-13): from 2.9
    on a solid bar says the file records no stop, so a bar whose records could not be read is
    named even at 0 %, where there is no shading to lose. (The reader withholds nothing of a
    summary or a milestone.)"""
    if task.segments_withheld:
        return task.segments_withheld
    if _shading(task, through) is not None or not _in_progress_without_end(task, through):
        return ""
    if task.summary:
        return through if isinstance(through, str) else UNDONE_AT_START
    stop = _parse_datetime(value(task, "std:Stop") or None)
    return NO_STOP if stop is None or task.start is None else STOP_NOT_AFTER


def _in_progress_without_end(task: SchedTask, through: dt.datetime | str) -> bool:
    """Whether ``task`` is in progress — not a milestone, a percent above 0 and below 100 — with no
    end that :func:`_shading` can shade to: none stored, or one not after the stored Start (a task
    with no stored Start is never drawn: ``select`` leaves it out)."""
    if task.milestone or task.percent is None or not 0 < task.percent < 100:
        return False
    end = _done_end(task, through)
    return end is None or task.start is None or end <= task.start


def _done_end(task: SchedTask, through: dt.datetime | str) -> dt.datetime | None:
    """The instant the finished part of a bar in progress ends at, or ``None``: a task's stored
    Stop; a summary's ``through`` (:func:`_done_through`)."""
    if task.summary:
        return None if isinstance(through, str) else through
    return _parse_datetime(value(task, "std:Stop") or None)


def unshaded_named(doc: OnePagerDoc, keys: Iterable[str]) -> tuple[tuple[int, str, str], ...]:
    """``(Unique ID, name, why)`` of each item of ``doc`` whose ``key`` is in ``keys`` — the
    items a slide DRAWS — that :func:`unshaded_why` leaves without shading: for the PAGE only.
    ``why`` is :data:`NO_STOP`, :data:`STOP_NOT_AFTER`, a summary's reason (:data:`NO_STATUS_DATE`
    …) or the reader's; the name is the one the file stores, ``""`` when it stores none — a drawn
    task's, whose name is on the slide already. An item not drawn is neither named nor counted.

    A document that holds no schedule (restored, or let go) names the tasks whose work records
    could not be read, which it carries (``OnePagerDoc.unread``; R-A193-24), by its own rows'
    names and with no reason (``""``): the reason, and every other one, needs the file again."""
    if doc.schedule is None:
        return unread_named(doc, keys)
    drawn = set(keys)
    tasks = {str(task.uid): task for task in doc.schedule.tasks}
    through = _done_through(doc.schedule)
    out: list[tuple[int, str, str]] = []
    for it in doc.items:
        task = tasks.get(it.uid) if it.key in drawn else None
        why = "" if task is None else unshaded_why(task, through.get(task.uid, ""))
        if task is not None and why:
            out.append((task.uid, value(task, "std:Name"), why))
    return tuple(out)


def unread_named(doc: OnePagerDoc, keys: Iterable[str]) -> tuple[tuple[int, str, str], ...]:
    """``(Unique ID, name, why)`` of each item of ``doc`` whose ``key`` is in ``keys`` and whose
    work records could not be read (``OnePagerDoc.unread``); ``why`` is the reader's reason while
    the document holds its schedule, else ``""``."""
    drawn, held = set(keys), set(doc.unread)
    tasks = doc.schedule.tasks if doc.schedule is not None else ()
    why = {str(task.uid): task.segments_withheld for task in tasks}
    return tuple(
        (int(it.uid), it.name, why.get(it.uid, ""))
        for it in doc.items
        if it.key in drawn and it.uid in held
    )


def _done_part(task: SchedTask, through: dt.datetime | str = "") -> float | None:
    """``OnePagerItem.done_part``: :func:`_shading`'s share of the bar, or ``None`` — no span, no
    mark, an eleven-cell record row — for a task :func:`unshaded_why` leaves without shading
    (its work records could not be read). Every other task's answer is :func:`_shading`'s."""
    return None if unshaded_why(task, through) else _shading(task, through)


#: The done part of a split task of which one piece is over and no whole day: the smallest share
#: the six places of a record can say. It rounds to day 0 of any bar of under 500,000 days, the day
#: that piece began and ended on, so the slide shades the piece whole and nothing after it.
LEAST_PART = 0.000001


def _piece_over(task: SchedTask, stop: dt.datetime) -> dt.date | None:
    """The date the last piece of a split ``task`` that was over by ``stop`` ended on, by the
    file's own instants — of those before a work stop, never the task's last — or ``None``."""
    ends = [end for _start, end in task.segments[:-1] if end <= stop]
    if not ends or task.start is None or task.finish is None:
        return None
    return min(max(max(ends).date(), task.start.date()), task.finish.date())


def _shading(task: SchedTask, through: dt.datetime | str = "") -> float | None:
    """The share of ``task``'s bar that is DONE, as a slide shades it; ``None``: nothing shaded.

    The share (``OnePagerItem.done_part``): MS Project's Gantt progress bar runs from the bar's
    start to the task's Stop (CONTRACT ruling 24, the operator's "At the Stop date"), so the share
    is ``(Stop - Start) / (Finish - Start)`` of the file's own INSTANTS, in EXACT MICROSECONDS
    (``timedelta``'s own resolution: the reader keeps a fraction of a second to its sixth digit —
    a seventh and later digit is dropped, E-09-F1 — and a bar of under a second still has a
    length — A176 L-15a) — never percent times length.
    The operator's "round it to whole days for now" (A176 L-15): the share is then ROUNDED TO
    WHOLE DRAWN DAYS — ``k`` of the bar's ``days`` calendar days (its stored dates, as it is
    drawn), half up in exact integer arithmetic — and the part is ``k / days`` to six places; a
    same-day bar is whole or nothing. The shading then ends at the start DATE plus ``k`` days; on
    a task whose work stopped it covers the pieces up to that day, and no stop.

    A SUMMARY (3.1.0, ADR-0598: the operator's "color the portion black on the summary task that
    is done"; to 3.0.0 it was never shaded, as in MS Project's Gantt Chart view) is measured the
    same way, to ``through`` (:func:`_done_through`) in place of its Stop, and never past its own
    finish. So its share can differ from its percent, which weighs its tasks by their durations.

    ``None`` — nothing shaded — for a milestone, a task or a summary not started, a task in progress
    whose file stores no Stop or whose Stop is not past its Start, a summary in progress the file
    does not say enough of (LAW 2: no span, never a guess), one whose share rounds to no whole day,
    and one whose ``k / days`` rounds to nothing at six places (one day of a bar of more than about
    2,000,000 days: a part of ``0.0`` would draw nothing yet write a cell no door restores). A
    COMPLETE task is ``1.0``, the whole bar, and so is a share that rounds to every day of the bar.

    A PIECE that was over by the Stop (LODESTAR 2.9, :func:`_piece_over`) is finished whatever the
    share rounds to: the done day is never before the day it ended. Where that is the bar's own
    first day the part is :data:`LEAST_PART`: that one piece, and no day of the bar beside it."""
    if task.milestone or task.percent is None or task.percent <= 0:
        return None
    if task.percent >= 100:  # complete: the whole bar
        return 1.0
    stop = _done_end(task, through)
    start, finish = task.start, task.finish
    if stop is None or start is None or finish is None or finish <= start:
        return None  # LAW 2: no end stored -> no span, never a guess
    num = (stop - start) // dt.timedelta(microseconds=1)  # exact: timedelta's own resolution
    den = (finish - start) // dt.timedelta(microseconds=1)  # > 0 exactly when finish > start
    days = (finish.date() - start.date()).days  # the drawn bar's length in calendar days
    if num <= 0:
        return None
    if days <= 0:  # a same-day bar (drawn 3 pt): whole or nothing
        return 1.0 if 2 * num >= den else None
    k = (2 * num * days + den) // (2 * den)  # half up, exact integers: no float rounding at .5
    over = _piece_over(task, stop)
    if over is not None:
        k = max(k, (over - start.date()).days)
        if k <= 0:  # a one-day first piece is over, and no whole day of the bar is
            return LEAST_PART
    if k <= 0:
        return None
    if k >= days:
        return 1.0
    part = round(k / days, 6)
    if part <= 0:  # a share that rounds to nothing at 6 places draws nothing
        return None
    return part


def _series(parts: list[str]) -> str:
    return parts[0] if len(parts) == 1 else f"{', '.join(parts[:-1])} and {parts[-1]}"


def _held(doc: OnePagerDoc) -> Schedule:
    if doc.derived != DERIVED:
        raise Refused(
            "An Excel list's swimlanes and tasks are its columns: it has no fields to map."
        )
    if doc.schedule is None:
        raise Refused(_not_held_sentence(doc))
    return doc.schedule


def _settable(slot: str, doc: OnePagerDoc | None) -> OnePagerDoc:
    if doc is None or doc.derived != DERIVED:
        held = "nothing" if doc is None else "an Excel list"
        raise Refused(
            f"A driving-slack target needs a schedule in both slots; the {slot} slot holds {held}."
        )
    if doc.schedule is None:
        raise Refused(
            f"The {slot} schedule is not held: {not_held(doc)}. Drop that "
            f"file on the {slot} slot again to set a driving-slack target."
        )
    return doc


def _switches(*docs: OnePagerDoc | None) -> tuple[bool, bool]:
    """The pair's two switches, from the first document that holds the state."""
    for doc in docs:
        if doc is not None and doc.slack is not None:
            return doc.slack.show_slack, doc.slack.show_change
    return False, False


def _cleared(doc: OnePagerDoc | None, show: bool, change: bool) -> OnePagerDoc | None:
    if doc is None or doc.slack is None:
        return doc
    return _with_state(doc, None, show, change)


def _with_state(doc: OnePagerDoc, target: int | None, show: bool, change: bool) -> OnePagerDoc:
    """``doc`` holding the pair's state, its own side derived from its own schedule (G23)."""
    if target is None:
        info = SlackInfo(None, show, change, "", 0, "", ())
        return replace(doc, slack=info, items=tuple(_valued(it, None) for it in doc.items))
    schedule = doc.schedule
    if schedule is None:
        raise Refused(_not_held_sentence(doc))
    name = ""
    if str(target) in {it.uid for it in doc.items}:
        # a DRAWN target: its name is on the slide already (a drawn task always has one:
        # select() leaves a nameless task out)
        name = next((value(task, "std:Name") for task in schedule.tasks if task.uid == target), "")
    try:
        table = driving_slack(schedule, target)
    except SlackUnavailable as refusal:
        info = SlackInfo(target, show, change, name, schedule.minutes_per_day, refusal.kind, ())
        return replace(doc, slack=info, items=tuple(_valued(it, None) for it in doc.items))
    info = SlackInfo(target, show, change, name, table.per_day, "", table.note_kinds)
    return replace(
        doc,
        slack=info,
        items=tuple(_valued(it, _shown(table.days(int(it.uid)))) for it in doc.items),
    )


def _shown(days: Decimal | None) -> Decimal | None:
    """A slack as shown: ``days()`` answers ``-0.00`` for -1 and -2 minutes, and a value that
    rounds to zero is ``0.00`` (G40) — normalised here, once, where it becomes ``slack_days``."""
    if days is None:
        return None
    return _ZERO if days == 0 else days


def _valued(item: OnePagerItem, days: Decimal | None) -> OnePagerItem:
    return item if item.slack_days is None and days is None else replace(item, slack_days=days)
