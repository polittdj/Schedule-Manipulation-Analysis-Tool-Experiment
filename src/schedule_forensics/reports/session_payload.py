"""One record of a One-Pager slide, carried inside every export and read back (ADR-0544).

The operator asked (2026-10-01) to "take any export and reimport that file into the program and
have it recreate the OnePager" — the logic links included, "so that the user does not have to
start from scratch each time". A slide is its lists, its settings and the operator's own work on
it; an export is a painting of that slide. So every export carries, beside the painting, THIS
record — the same bytes in each: the PowerPoint in a custom XML part (:mod:`~.pptx`), the PDF as
an embedded file (:mod:`~.pdf`), the Excel workbook as plain sheets (:func:`payload_tables`) — and
a restore reads it back through the SAME readers a drop goes through, so the slide it recreates
is the slide that was exported, with the same keys, the same skipped rows and the same notes.

What the record holds, and why each part is what it is:

* **each list's rows AS READ** — ``(Excel row number, the cells of A to E — A to F for a list
  with the Unique-ID column, ADR-0545)`` straight from
  :func:`~.xlsx_read.read_xlsx_numbered`, never the parsed items: the parser is deterministic over
  its rows, so re-reading them gives the same items, keys, problems and notes (measured over 53
  sheet variants in this change's plan attack), where a rebuilt WORKBOOK mangled a sheet name or a
  carriage return in three of them. The sheet's name, the file's name and the layout the operator
  forced at upload travel with the rows.
* **every logic link** by the keys it had AND the identity of each end (swimlane, name, start,
  finish): the keys resolve when the lists re-read identically (they do), and
  :func:`~.onepager_links.rebind` re-binds by identity if a key's form ever changed — a link
  whose end cannot be found is kept and NAMED as not drawn, as a re-uploaded list does.
* **the risk register's rows as read**, the same way.
* **the settings** — the page, the operator's title (``""`` when the slide uses the file's name),
  the date window, the data date, the marking.

**A list derived from a schedule** (LODESTAR 2.5, format 4: CONTRACT D4, G24, G26, G29) is
written the same way — its rows as the document holds them — plus what no row of a sheet says:
each drawn row's VALUES (its percent complete, its shape, its driving slack AS SHOWN, the
selected fields' values and — only on a row that carries one — its DONE PART, the share of its
bar a slide shades, every one a string), the PIECES a split task was worked in and the flagged
summary a task stands under (LODESTAR 2.9, each only where there is one), the KEYS of the fields
used as swimlane, include flag and extras (with the extras' labels), the tasks the selection left
out by Unique ID and kind, and on Compare the pair's driving-slack state. Such a list is NEVER read
back through the parser: its rows are a schedule's, which the parser's heuristics misread (G29), so
a POSITIONAL reader rebuilds the document and refuses, by name, a row it cannot read. Its sentences
come from the one function that wrote them (``web.lodestar_schedule.schedule_sentences``), which the
caller hands in: this module is below the web layer and imports none of it.

Nothing here draws or decides: :func:`build_payload` reads a session, :func:`restore_payload`
writes one (through the parsers), and the two JSON helpers are the one wire form. Std-lib only,
so LODESTAR carries it verbatim. The key ``"tasks"`` is NEVER written: it is the signature of the
analysis tool's own Save format, which the repository's CUI guard sniffs for — and an operator's
text (a swimlane, a name, a field's label or value) is only ever a VALUE, never a key.
"""

from __future__ import annotations

import datetime as dt
import io
import json
import math
import re
import zipfile
from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import dataclass, replace
from decimal import Decimal
from typing import Any

from schedule_forensics.reports.onepager import (
    DATE_STATUS,
    HAND_FILE,
    HAND_KEY_RE,
    HAND_NAME_MAX,
    LANE_COLOUR_NAMES,
    LANE_GROUND_NAMES,
    MAX_HAND,
    OUTSIDE_DRAWN,
    START_FINISH,
    UID_HEADER_TEXT,
    OnePagerDoc,
    OnePagerItem,
    SlackInfo,
    can_draw,
    colour_key,
    item_ident,
    item_label,
    key_aliases,
    keyed,
    parse_numbered_workbook,
    with_hand,
)
from schedule_forensics.reports.onepager_links import Link, rebind
from schedule_forensics.reports.onepager_tiers import (
    MOST_ROWS,
    USUAL,
    YEARS_RUN,
    Timescale,
    known,
    read_row,
    row_word,
)
from schedule_forensics.reports.schedule_read import LEFT_OUT_REASONS, MAX_EXTRAS, FieldMapping
from schedule_forensics.reports.schedule_slack import NOTE_KINDS
from schedule_forensics.reports.tableset import Cell, Table
from schedule_forensics.reports.xlsx_read import LAST_COLUMN, LAST_ROW, MAX_PADDED_CELLS

#: The record's wire formats. FORMAT 1 is LODESTAR 2.1's (ADR-0544). FORMAT 2 (ADR-0545) has the
#: very same keys — what is new is a list whose rows carry the Unique-ID column, six cells wide,
#: which a 2.1 program would read as rows it cannot use. So a record is written as 2 ONLY when
#: one of its lists has that column (:func:`record_format`), and as 1 otherwise: every slide a
#: 2.1 program could draw still opens in it. A record holding a list derived from a schedule is
#: :data:`SCHEDULE_FORMAT` (LODESTAR 2.5). This program reads 1, 2, 4 and 5 (below); any other
#: number — 3 included: nothing reserves it (the operator's ruling 9) — is refused by name rather
#: than guessed at.
#:
#: FORMAT 5 (LODESTAR 2.7, build 2, item 9) is a Timeline drawn from SEVERAL schedules: ONE
#: format-4-shaped list per schedule, in the slots :data:`PART_SLOTS` (``list``, ``list 2`` …),
#: each with its stable ``ordinal``. It is written ONLY for two schedules or more — a Timeline of
#: one schedule still writes format 4, byte for byte — so every slide LODESTAR 2.6 could draw
#: still opens there, and 2.6 refuses a format-5 record by name (its sentence names the number).
#:
#: FORMAT 6 (LODESTAR 2.8, build 3) is an EXTENDED record: a record of one of the formats above —
#: its ``base`` — plus what only 2.8 carries: the swimlane colours the analyst chose
#: (``colours``: ``[swimlane name, colour name]`` pairs, item 11) and the items added by hand
#: (``manual``, with the mark's switch ``manual_mark``, item 8). It is written ONLY when one of
#: those is used; otherwise the record is its base format, byte for byte (1, 2, 4 or 5), so every
#: slide 2.7 could draw still opens there — and 2.7, which would silently drop an unknown key,
#: refuses a format-6 record by name instead (its sentence names the number). Inside a format-6
#: record every rule of the base format holds as it does in a record of that format.
#:
#: FORMAT 7 (LODESTAR 2.8.1) is a format-6 record that also carries what only 2.8.1 knows: the
#: swimlane backgrounds the analyst chose (``backgrounds``: ``[swimlane name, "White" | "Grey"]``
#: pairs) and Compare's "Pushed by / Why" switch (``push``: ``true``, never written off). It is
#: written ONLY when one of those two applies to the page — else the record is format 6 or its
#: base, byte for byte what 2.8.0 wrote — because 2.8.0, handed either key in a format-6 record,
#: drops it without a word (run on the released archive), and refuses format 7 by name. Every rule
#: of an extended record is one rule for both numbers (:func:`is_extended`), and one function
#: decides which number a record is, once every key is in it (:func:`extend_record`).
#:
#: FORMAT 8 (LODESTAR 2.9) is an extended record one of whose schedules holds a SPLIT task: that
#: list carries ``pieces``, the dates its split tasks were worked between
#: (``[[row, Unique ID, [[start, finish], …]], …]``, every value a string). It is written whenever
#: ANY selected task of ANY list has pieces — outside the date window, in any schedule of a
#: Timeline, in Compare's PRIOR — because 2.8.1, handed the key under a smaller number, drops it
#: and draws the bar solid across the stop (run on the released archive); 2.8.1 refuses 8 by
#: name. It may carry what a 6 and a 7 carry. A list's ``parents`` (``[[row, Unique ID, Unique ID
#: of the flagged summary over it], …]``, only where there is one) raises NO number: it only
#: orders a slide, 2.8.1 drops it and draws its own order, and nothing false is drawn. Nor does its
#: ``unread`` (``[Unique ID, …]``, R-A193-24): the selected tasks whose work records could not be
#: read, so that the page names their bars after a restore. 2.8.1 drops it, as it names none.
#:
#: FORMAT 9 (LODESTAR 2.10) is an extended record that says how its slide is SHOWN: one of
#: :data:`VIEW_KEYS` — the chosen rows of its timeline (``timescale``: ``{"rows": [[unit,
#: form], …], "years": "calendar" | "fiscal"}``, the words of :mod:`~.onepager_tiers`), or its
#: % complete hidden (``percent``: ``false``, never ``true``: shown is what every record is). It is
#: written ONLY when a choice was made for the exported page, because 2.9.0, handed a key under a
#: smaller number, drops it without a word (run on the released archive): it draws years over
#: months, and the shading the analyst hid. 2.9.0 refuses 9 by name. It may carry what a 6, a 7 and
#: an 8 carry, pieces or none.
FORMAT = 2
SCHEDULE_FORMAT = 4
PARTS_FORMAT = 5
EXTENDED_FORMAT = 6
OPTIONS_FORMAT = 7
PIECES_FORMAT = 8
VIEW_FORMAT = 9
FORMATS = (1, 2, 4, 5, 6, 7, 8, 9)
#: The formats of an EXTENDED record: a base record plus the keys of :func:`extended`.
EXTENDED_FORMATS = (EXTENDED_FORMAT, OPTIONS_FORMAT, PIECES_FORMAT, VIEW_FORMAT)
#: ...and the later ones that may also carry an earlier one's own keys: what a 7 was made for
#: (:func:`may_hold_options`), and what an 8 was (:func:`may_hold_pieces`).
OPTIONS_FORMATS = (OPTIONS_FORMAT, PIECES_FORMAT, VIEW_FORMAT)
PIECES_FORMATS = (PIECES_FORMAT, VIEW_FORMAT)
#: The formats an extended record's ``base`` may name: every format but the extended ones.
BASE_FORMATS = (1, 2, 4, 5)
#: The most swimlane colours one record carries — far past any slide (each is one swimlane drawn).
MAX_COLOURS = 1000
#: The most pieces of work ONE record carries, over all its lists (R-A193-5): far past any real
#: schedule (242 in the largest file measured, 8 on one task), and what bounds what a hand-made
#: record can ask the painters for. Held at export too (:func:`export_refusal`).
MAX_PIECES = 5_000
#: The formats that carry a list derived from a schedule.
SCHEDULE_FORMATS = (SCHEDULE_FORMAT, PARTS_FORMAT)
#: The most schedules one Timeline draws from (lead ruling A188), and the record's slot of each,
#: in the Timeline's order: the first is the one-file Timeline's own slot, ``list``.
MAX_PARTS = 6
PART_SLOTS: tuple[str, ...] = ("list", *(f"list {n}" for n in range(2, MAX_PARTS + 1)))
#: ``OnePagerDoc.derived`` of a list derived from a schedule (``web.lodestar_schedule.DERIVED``).
DERIVED = "schedule"
#: A schedule's rows: the template's six headings in row 1, six cells a row (G29).
HEADINGS: tuple[str, ...] = tuple(UID_HEADER_TEXT.split(" · "))
LIST_WIDTH = 6
#: A drawn row's values (G26): its row, Unique ID, percent complete, shape, driving slack as shown
#: and the values of at most six extra fields — eleven cells, and a twelfth — the done part
#: (``OnePagerItem.done_part``) — only on a row that carries one, every one a string. A row with
#: no done part is written ELEVEN cells, byte for byte as LODESTAR 2.4.0 wrote it. LAW 1: the
#: done part travels for every drawn task of BOTH documents that carries one, PRIOR's included
#: (no Compare slide shades a PRIOR bar): a fraction of the task's span, which with the row's
#: dates carries its finished point to about a day — a stored field the analyst did not select.
#: ...and so do, since LODESTAR 2.9, for every SELECTED split task of every list, drawn or outside
#: the window, PRIOR's included: the DATES its work started and stopped between (``pieces``) — never
#: a time of day, a name or a task left out — and the Unique ID of the flagged summary a selected
#: task stands under (``parents``: a selected task's own, already in the rows), and WHICH selected
#: tasks' work records could not be read (``unread``: Unique IDs, already in the rows; never why).
VALUES_WIDTH = 12
VALUES_HEADERS = (
    "Row",
    "Unique ID",
    "Percent complete",
    "Shape",
    "Driving slack (working days)",
    *(f"Value {n}" for n in range(1, MAX_EXTRAS + 1)),
    "Done part",
)
#: The kinds a driving-slack refusal is carried as (``SlackUnavailable.kind``, CONTRACT G13).
SLACK_REFUSALS = ("unknown", "summary", "inactive", "date", "undated", "lag", "cycle", "unsolved")
#: What the restore calls to write a schedule document's ``(problems, notes)`` from what its
#: record carries — ``web.lodestar_schedule.schedule_sentences``, the ONE function (G35).
ScheduleSentences = Callable[
    [FieldMapping, tuple[tuple[int, str], ...], int],
    tuple[tuple[str, ...], tuple[str, ...]],
]
#: What the restore calls to rebuild a Timeline of several schedules from a format-5 record —
#: ``web.lodestar_schedule.assemble``: ``(ordinal, document)`` per schedule, in order, to the
#: parts the session keeps and their merged document; a ``ValueError`` whose message is a clause
#: refuses the record.
MergeParts = Callable[[Sequence[tuple[int, OnePagerDoc]]], tuple[Any, OnePagerDoc]]
#: The root key every carrier looks for.
ROOT = "lodestar"
#: The pages a record can describe, by the studio's API names.
PAGES = ("timeline", "compare")
#: The refusal of a record whose data date is no date ``yyyy-mm-dd`` (a spreadsheet's date cell
#: typed over) — fixed words: the value itself is never echoed (E-14-F1).
DATA_DATE_REFUSED = "the record's data date is not a date written yyyy-mm-dd"
#: ...and one no slide can draw (R-110 N3, ATTACK-R A-2: a data date in year 9999 laid the year band
#: past year 9999 — HTTP 500 at every door AFTER a correct restore). Default words.
DATA_DATE_UNDRAWN = f"the record's data date is outside the dates a slide draws ({OUTSIDE_DRAWN})"
#: The refusal of a record whose risk register holds a figure past any float (E-14-F1's class).
RISKS_REFUSED = "the record's risk register holds a figure too large to read"
#: What a restore says when the FILE was saved as Unclassified and the session is CUI: a file may
#: raise the session's marking, never lower it (the operator's ruling R-105) — default words, the
#: operator's to change at close-out. Fixed words: nothing of the file is in them.
KEPT_CUI = (
    "This file was saved as Unclassified. The session stays marked CUI; use the marking switch if "
    "this session should be Unclassified."
)
#: The settings sheet's name in the Excel carrier, and the sheets that follow it.
SETTINGS_SHEET = "LODESTAR"
LINKS_SHEET = "Links (restore)"
RISKS_SHEET = "Risks (restore)"
#: The items added by hand (LODESTAR 2.8, item 8, format 6): a sheet of their own — no list's
#: rows (the positional reader refuses a row with no Unique ID) — one row per item, seven
#: columns (the Excel door reads thirteen), and the mark's switch among the settings.
HAND_SHEET = "Hand items (restore)"
HAND_HEADERS = ("Key", "Swimlane", "Item", "Type", "Start", "Finish", "Added by hand")
HAND_MARK_SETTING = "added-by-hand mark"
#: Where a split task's work started and stopped (LODESTAR 2.9, format 8): one line a piece, each
#: numbered among its task's ("2 of 4"), so a line deleted, doubled or moved is seen; and the
#: flagged summary over a task, one line a task. Each sheet only when the record has such lines,
#: and beside each a count per list among the settings (``"list split tasks"``), so a task's lines
#: deleted whole are seen too (:func:`check_sheets`).
PIECES_SHEET = "Work pieces (restore)"
PIECES_HEADERS = ("List", "Row", "Unique ID", "Piece", "Piece start", "Piece finish")
SPLIT_SETTING = "split tasks"
PARENTS_SHEET = "Summaries (restore)"
PARENTS_HEADERS = ("List", "Row", "Unique ID", "Under Unique ID")
PARENTS_SETTING = "tasks under a summary"
#: ...and the tasks whose work records could not be read, one line a task, counted the same way.
UNREAD_SHEET = "Work not read (restore)"
UNREAD_HEADERS = ("List", "Unique ID")
UNREAD_SETTING = "tasks whose work could not be read"
#: Compare's "Pushed by / Why" switch among the settings (LODESTAR 2.8.1, format 7): the switch,
#: never the traced answer — a restored Compare holds no schedule to trace.
PUSH_SETTING = "pushed by / why"
#: The rows of the slide's timeline among the settings (LODESTAR 2.10, format 9): ALWAYS four lines,
#: a row that is not there saying so, so that a line deleted is seen and refused by name.
ROW_SETTINGS = tuple(f"timescale row {n}" for n in range(1, MOST_ROWS + 1))
YEARS_SETTING = "timescale years"
NO_ROW = "not shown"
#: ...and whether the slide shows its % complete, a fifth line of every format 9 (R-A195-17).
PERCENT_SETTING = "% complete"
PERCENT_WORDS = {True: "shown", False: "hidden"}
VIEW_SETTINGS = (*ROW_SETTINGS, YEARS_SETTING, PERCENT_SETTING)
LIST_SHEETS = {
    "list": "List (restore)",
    "prior": "Prior list (restore)",
    "current": "Current list (restore)",
    # a Timeline of several schedules (format 5): the second schedule's on, each its own sheet
    **{slot: f"List {slot[5:]} (restore)" for slot in PART_SLOTS[1:]},
}
#: A schedule's drawn rows' values, one sheet per slot beside its list sheet (G26).
SCHEDULE_SHEETS = {
    "list": "Schedule (restore)",
    "prior": "Prior schedule (restore)",
    "current": "Current schedule (restore)",
    **{slot: f"Schedule {slot[5:]} (restore)" for slot in PART_SLOTS[1:]},
}
#: A cap on what a reader will take as a record (a record of a 144-item list is ~40 KB) — and a
#: schedule's record over it is refused at export (:func:`export_refusal`), never written.
MAX_PAYLOAD_BYTES = 8 * 1024 * 1024
#: The deepest nesting a record's JSON may have (R-110 D1 / D2: ONE input, ONE answer on every
#: interpreter the archive supports). The writer nests a record seven deep (measured over every
#: page and kind of slide an export writes); Python 3.10's parser raises past about 1,000 levels
#: and 3.13's only past about 10,000 (MEASURED: the deepest array nesting ``json.loads`` reads is
#: 9,998 on 3.13 and 9,997 on 3.12 wherever it is called; on 3.11 and 3.10 it is about 1,000 and
#: moves with the caller's stack — 993 to 995 at a script's top level, 972 or 973 from 20 frames
#: deeper; by R12-V1, R12-V2 and R12-FIX4), so between them one record was refused on 3.10 ("not
#: JSON", a false sentence) and restored on 3.13, and a deep alt text, PDF attachment or studio
#: call body was an HTTP 500 on 3.10 alone. Every JSON a drop or a studio call hands a parser is
#: measured against this FIRST, with no recursion (:func:`json_too_deep`).
MAX_JSON_DEPTH = 64
#: How many escapes of one string one match of :data:`_JSON_TOKEN` takes. ``re`` keeps one frame
#: per pass of a group's repeat until its match ends: with the repeat unbounded, a string of escape
#: pairs cost about 60 MB per MiB of text on 3.13 and 77 on 3.10 (R12-V2 F-MEM, measured: a 32 KB
#: PDF whose attachment is a valid JSON string of ``\\`` pairs took the restore door from about
#: 0.1 GB to 2 GB; R-190). Bounded, one scan holds at most this many frames, whatever the text.
_ESCAPES_PER_MATCH = 256
#: One bracket (group 1 opens, group 2 closes) or a JSON string (escapes included) — what
#: :func:`json_too_deep` counts. The string's CLOSING quote (group 3) is optional: an
#: unterminated string then runs to the end of the text in ONE match (it is not JSON, and the
#: parser refuses it). With the quote required, every opening quote of an unterminated run
#: re-scanned to the end — quadratic: 32,001 characters took 3.4 s and a 200 KB record held the
#: session lock past any answer (ATTACK-R A-1, measured). A well-formed string ends at its first
#: unescaped quote either way, so a JSON text's verdict is unchanged. Group 4 (empty) marks a
#: string whose match stopped at the bound with another escape next: :data:`_JSON_STRING_REST`
#: takes it on from there, so the string ends where one unbounded match would have ended it.
_JSON_TOKEN = re.compile(
    r'([\[{])|([\]}])|"[^"\\]*(?:\\.[^"\\]*){0,' + str(_ESCAPES_PER_MATCH) + r'}(?:(")|(?=\\.)())?'
)
#: The rest of a string after a match of :data:`_JSON_TOKEN` stopped at the bound: the next
#: escapes (up to the bound again), then the closing quote (group 1) or another stop at the bound
#: before an escape (group 2).
_JSON_STRING_REST = re.compile(
    r'(?:\\.[^"\\]*){1,' + str(_ESCAPES_PER_MATCH) + r'}(?:(")|(?=\\.)())?'
)
#: The refusal of a record nested past :data:`MAX_JSON_DEPTH` — default words, the operator's to
#: change; fixed words: nothing of the record is in them.
TOO_DEEP = "the record is nested deeper than any Marco record"


def json_too_deep(text: str, limit: int = MAX_JSON_DEPTH) -> bool:
    """Whether ``text`` opens more than ``limit`` arrays and objects inside one another — counted
    by a flat scan (strings skipped whole, so a bracket inside one is not counted), never by a
    parser, so the answer is the same on every Python whatever its recursion limit. Linear in the
    text's length (one match per bracket, per string, and per :data:`_ESCAPES_PER_MATCH` escapes of
    a string), and flat in memory: no match holds more than that many frames and no string is
    copied out of the text (R-190)."""
    depth = 0
    pos = 0
    while True:
        for match in _JSON_TOKEN.finditer(text, pos):
            kind = match.lastindex
            if kind == 1:
                depth += 1
                if depth > limit:
                    return True
            elif kind == 2:
                depth -= 1
            elif kind == 4:  # a string whose match stopped at the bound, an escape next
                break
        else:
            return False
        rest = _JSON_STRING_REST.match(text, match.end())
        while rest is not None and rest.lastindex == 2:  # ...and stopped at the bound again
            rest = _JSON_STRING_REST.match(text, rest.end())
        if rest is None:  # pragma: no cover - group 4 is matched only before an escape
            return False
        pos = rest.end()


class PayloadError(ValueError):
    """The bytes are not a record this program can restore — the sentence says why."""


def sniff_export(data: bytes) -> str:
    """What a dropped file IS, by its bytes — never its name: ``"pptx"`` (a ZIP holding
    ``ppt/presentation.xml``), ``"xlsx"`` (one holding ``xl/workbook.xml``), ``"pdf"``
    (``%PDF-``), ``"zip"`` (some other package) or ``""`` (none of these)."""
    if data[:5] == b"%PDF-":
        return "pdf"
    if data[:2] != b"PK":
        return ""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            names = set(zf.namelist())
    except zipfile.BadZipFile:
        return ""
    if "ppt/presentation.xml" in names:
        return "pptx"
    if "xl/workbook.xml" in names:
        return "xlsx"
    return "zip"


# ── the record of a session ───────────────────────────────────────────────────────────────────


def is_extended(rec: Mapping[str, Any]) -> bool:
    """Whether a record's format is one of :data:`EXTENDED_FORMATS` — THE ONE TEST of it, at every
    place that asks: a rule written for format 6 alone would drop a format-7 record's colours,
    hand items and base without a word."""
    return _format_in(rec, EXTENDED_FORMATS)


def may_hold_options(rec: Mapping[str, Any]) -> bool:
    """Whether a record's format may carry :data:`OPTIONS_KEYS` (7, 8 or 9) — THE ONE TEST of it."""
    return _format_in(rec, OPTIONS_FORMATS)


def may_hold_pieces(rec: Mapping[str, Any]) -> bool:
    """Whether a record's format may carry a split task's ``pieces`` (8 or 9) — THE ONE TEST."""
    return _format_in(rec, PIECES_FORMATS)


def _format_in(rec: Mapping[str, Any], formats: tuple[int, ...]) -> bool:
    got = rec.get("format")
    return not isinstance(got, bool) and got in formats


def _only(formats: tuple[int, ...]) -> str:
    """``only formats 7, 8 and 9 carry`` — how a refusal ends."""
    *head, last = (str(n) for n in formats)
    return (
        f"only formats {', '.join(head)} and {last} carry"
        if head
        else f"only format {last} carries"
    )


def base_format(rec: Mapping[str, Any]) -> Any:
    """The format of a record's LISTS: its ``base`` in an extended record (6 to 9), else its
    format — what every rule about the lists (a schedule's, a Timeline of several) is decided
    by. Read as written: :func:`check_format` judges it."""
    return rec.get("base") if is_extended(rec) else rec.get("format")


#: The keys only an EXTENDED record carries — LODESTAR 2.8's, in formats 6 to 9, 2.8.1's, in
#: formats 7 to 9, and 2.10's, how the slide is shown, in format 9: refused on any other format.
#: (2.9's is a list's own key: :func:`pieced`.) A new key of 2.10 joins :data:`VIEW_KEYS`, and
#: every rule of format 9 then holds for it.
EXTENDED_KEYS = ("colours", "manual", "manual_mark")
OPTIONS_KEYS = ("backgrounds", "push")
VIEW_KEYS = ("timescale", "percent")
#: ...and what each of 2.10's is called in a refusal.
_VIEW_WHAT = {"timescale": "a chosen timescale", "percent": "the switch of the % complete"}


def extended(rec: Mapping[str, Any]) -> bool:
    """Whether a record carries anything only format 6 carries: a swimlane colour (item 11) or
    an item added by hand (item 8). THE ONE PLACE an extension joins, so a record holding none
    of them is never read as format 6."""
    return bool(rec.get("colours")) or bool(rec.get("manual"))


def options(rec: Mapping[str, Any]) -> bool:
    """Whether a record carries anything only format 7 carries (LODESTAR 2.8.1): a swimlane
    background, or Compare's "Pushed by / Why" switch. :func:`extended`'s twin."""
    return bool(rec.get("backgrounds")) or bool(rec.get("push"))


def viewed(rec: Mapping[str, Any]) -> bool:
    """Whether a record carries anything only format 9 carries (LODESTAR 2.10): one of
    :data:`VIEW_KEYS`, whatever it says. Its own reader judges it (:func:`timescale_of`,
    :func:`percent_of`)."""
    return any(key in rec for key in VIEW_KEYS)


def _lists_of(rec: Mapping[str, Any]) -> list[tuple[str, Mapping[str, Any]]]:
    """A record's lists as ``(slot, list)`` — those that ARE one, the slot cut to 20 characters."""
    lists = rec.get("lists")
    items = lists.items() if isinstance(lists, dict) else ()
    return [(str(slot)[:20], item) for slot, item in items if isinstance(item, dict)]


def pieced(rec: Mapping[str, Any]) -> bool:
    """Whether a record carries what format 8 was made for (LODESTAR 2.9): a list with the pieces
    of a split task. :func:`extended`'s and :func:`options`' sibling."""
    return any(bool(item.get("pieces")) for _slot, item in _lists_of(rec))


def pieces_in(rec: Mapping[str, Any]) -> int:
    """How many pieces of work a record carries, over all its lists — whatever else is wrong with
    them (:func:`_pieces_of` judges each)."""
    return sum(
        len(entry[2])
        for _slot, item in _lists_of(rec)
        if isinstance(item.get("pieces"), list)
        for entry in item["pieces"]
        if isinstance(entry, list) and len(entry) == 3 and isinstance(entry[2], list)
    )


def _check_carries(rec: Mapping[str, Any], number: int) -> None:
    """Refuse an extended record of format ``number`` that carries nothing only it carries."""
    only = {
        EXTENDED_FORMAT: extended,
        OPTIONS_FORMAT: options,
        PIECES_FORMAT: pieced,
        VIEW_FORMAT: viewed,
    }
    if not only[number](rec):
        raise PayloadError(
            f"the record is format {number} but carries nothing only format {number} carries"
        )


def _check_pieces(rec: Mapping[str, Any]) -> None:
    """The rules of ``pieces``, ``parents`` and ``unread`` that need the WHOLE record, asked at the
    record's own door and again by the restore: each only on a list derived from a schedule,
    ``pieces`` only in format 8 or 9, no 8 without them (a 9 may have none), at most
    :data:`MAX_PIECES`. What one list's say of its own rows is the positional reader's
    (:func:`_pieces_of`, :func:`_parents_of`, :func:`_unread_of`)."""
    for slot, item in _lists_of(rec):
        for key, what in (
            ("pieces", "where work stopped"),
            ("parents", "its tasks' summaries"),
            ("unread", "tasks whose work could not be read"),
        ):
            if key in item and item.get("derived") != DERIVED:
                raise PayloadError(
                    f"the record's {slot} slot carries {what}, but its list was not derived from a "
                    "schedule"
                )
        if "pieces" in item and not may_hold_pieces(rec):
            raise PayloadError(
                f"the record is format {_format_named(rec.get('format'))} but carries where work "
                f"stopped, which {_only(PIECES_FORMATS)}"
            )
    if rec.get("format") == PIECES_FORMAT:
        _check_carries(rec, PIECES_FORMAT)
    if may_hold_pieces(rec) and pieces_in(rec) > MAX_PIECES:
        raise PayloadError(f"the record carries more than {MAX_PIECES:,} pieces of work")


def _check_push_pair(rec: Mapping[str, Any]) -> None:
    """Refuse "Pushed by / Why" switched on for two lists that are not both schedules."""
    lists = rec.get("lists")
    slots = lists.items() if isinstance(lists, dict) else ()
    derived = {slot for slot, item in slots if isinstance(item, dict) and "derived" in item}
    if rec.get("push") is True and derived != {"prior", "current"}:
        raise PayloadError(
            "the record switches “Pushed by / Why” on, but its two lists are not both schedules"
        )


def extend_record(rec: dict[str, Any], base: int) -> dict[str, Any]:
    """``rec``, a record of format ``base`` with every key it will carry already in it, given its
    format: :data:`VIEW_FORMAT` when it holds one of :data:`VIEW_KEYS`, else
    :data:`PIECES_FORMAT` when a list of it holds a split task's pieces, else
    :data:`OPTIONS_FORMAT` when it holds one of :data:`OPTIONS_KEYS`, else
    :data:`EXTENDED_FORMAT` when it holds one of :data:`EXTENDED_KEYS` — ``base`` named beside
    any of them — else ``base``, untouched. THE ONE PLACE the number is decided, shared by
    :func:`build_payload` and the deck's Title (``web.onepager_actions``), and decided LAST: a
    number set key by key is the last key's, and a background under a 6 is one 2.8.0 drops."""
    if viewed(rec):
        rec.update({"format": VIEW_FORMAT, "base": base})
    elif pieced(rec):
        rec.update({"format": PIECES_FORMAT, "base": base})
    elif any(k in rec for k in OPTIONS_KEYS):
        rec.update({"format": OPTIONS_FORMAT, "base": base})
    elif any(k in rec for k in EXTENDED_KEYS):
        rec.update({"format": EXTENDED_FORMAT, "base": base})
    return rec


#: A character outside XML 1.0's ``Char`` production (``#x9 | #xA | #xD | [#x20-#xD7FF] |
#: [#xE000-#xFFFD] | [#x10000-#x10FFFF]``): no slide, workbook or record part can carry it, so a
#: hand item's name or swimlane holding one is refused by name — by the form (V-A190-6, lead ruling
#: R-A190-2) and by the restore door (:func:`hand_of`) — never altered.
NOT_XML_CHAR = re.compile("[^\t\n\r\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]")


def hand_of(rec: Mapping[str, Any]) -> tuple[tuple[OnePagerItem, ...], bool | None]:
    """The items added by hand a record carries (LODESTAR 2.8, item 8) and the switch of their
    mark — ``((), None)`` when it carries none — or :class:`PayloadError` naming what is wrong:
    a hand item on a Compare record, more than :data:`~.onepager.MAX_HAND`, an entry that is not
    ``{key, lane, name, shape, start, finish, manual}``, a key that is not ``m`` and a whole
    number or is given twice, a blank or over-long name or swimlane or one holding a character
    no export can carry (:data:`NOT_XML_CHAR`), a shape that is neither
    ``task`` nor ``milestone``, a date that is no drawable day, a milestone on two days, a task
    finishing before it starts, an entry not MARKED as added by hand (``manual`` must be
    ``true``: the mark is the record's, whatever the slide drew), a mark switch that is not
    ``true`` or ``false``. Never repaired."""
    raw = rec.get("manual")
    if raw is None:
        if "manual_mark" in rec:
            raise PayloadError("the record has the added-by-hand mark but no item added by hand")
        return (), None
    if not isinstance(raw, list):
        raise PayloadError("the record's items added by hand are not a list")
    if rec.get("page") == "compare":
        raise PayloadError("the record adds items by hand to a Compare slide, which has none")
    if len(raw) > MAX_HAND:
        raise PayloadError(f"the record carries more than {MAX_HAND} items added by hand")
    mark = rec.get("manual_mark")
    if not isinstance(mark, bool):
        raise PayloadError("the record's added-by-hand mark is neither on nor off")
    out: list[OnePagerItem] = []
    seen: set[str] = set()
    for entry in raw:
        if not isinstance(entry, dict) or set(entry) != set(_HAND_KEYS):
            raise PayloadError("an item added by hand in the record is not one")
        if entry["manual"] is not True:
            raise PayloadError("an item in the record's hand items is not marked as added by hand")
        key, lane, name, shape = (entry[k] for k in ("key", "lane", "name", "shape"))
        if not all(isinstance(x, str) for x in (key, lane, name, shape)):
            raise PayloadError("an item added by hand in the record is not one")
        if not HAND_KEY_RE.fullmatch(key) or key in seen:
            raise PayloadError("the record's items added by hand are not keyed m1, m2 …, once each")
        seen.add(key)
        if not name.strip() or len(name) > HAND_NAME_MAX:
            raise PayloadError("an item added by hand in the record has no name, or a longer one")
        if not lane.strip() or len(lane) > HAND_NAME_MAX:
            raise PayloadError(
                "an item added by hand in the record has no swimlane, or a longer one"
            )
        for text, whose in ((name, "name"), (lane, "swimlane name")):
            if (bad := NOT_XML_CHAR.search(text)) is not None:
                raise PayloadError(
                    f"an item added by hand in the record has a {whose} no export can carry "
                    f"(U+{ord(bad.group()):04X})"
                )
        if shape not in ("task", "milestone"):
            raise PayloadError("an item added by hand in the record is neither task nor milestone")
        if not all(isinstance(entry[k], str) for k in ("start", "finish")):
            raise PayloadError("an item added by hand in the record carries a date that is no date")
        start, finish = _iso(entry["start"]), _iso(entry["finish"])
        if start is None or finish is None:
            raise PayloadError("an item added by hand in the record carries a date that is no date")
        if not can_draw(start, finish):
            raise PayloadError(
                f"an item added by hand in the record is dated where {OUTSIDE_DRAWN}"
            )
        if (shape == "milestone" and start != finish) or finish < start:
            raise PayloadError("an item added by hand in the record finishes before it starts")
        out.append(hand_item(key, lane, name, shape, start, finish))
    if not out:
        raise PayloadError("the record's items added by hand are an empty list")
    return tuple(out), mark


#: The fields one hand item's entry in a record holds — no more, no fewer.
_HAND_KEYS = ("key", "lane", "name", "shape", "start", "finish", "manual")


def hand_item(
    key: str, lane: str, name: str, shape: str, start: dt.date, finish: dt.date
) -> OnePagerItem:
    """An item added by hand (LODESTAR 2.8, item 8): its key, swimlane, name, shape and dates —
    no Unique ID, no sheet row, the file :data:`~.onepager.HAND_FILE`, marked ``manual``."""
    return OnePagerItem(
        lane, name, start, finish, 0, None, key, shape=shape, file=HAND_FILE, manual=True
    )


def hand_record(item: OnePagerItem) -> dict[str, Any]:
    """One hand item as the record writes it — the flag ``manual`` always ``true``."""
    return {
        "key": item.key,
        "lane": item.lane,
        "name": item.name,
        "shape": "milestone" if item.milestone else "task",
        "start": item.start.isoformat(),
        "finish": item.finish.isoformat(),
        "manual": True,
    }


def colours_of(rec: Mapping[str, Any]) -> dict[str, int]:
    """The swimlane colours a record carries, ``{lane key: colour index}`` (the key
    :func:`~.onepager.colour_key` of the lane's name) — ``{}`` when it carries none — or
    :class:`PayloadError` naming what is wrong: not a list of ``[swimlane name, colour name]``
    pairs, a colour that is not one of :data:`~.onepager.LANE_COLOUR_NAMES`, a swimlane named
    twice, more than :data:`MAX_COLOURS`. Never repaired."""
    raw = rec.get("colours", [])
    if raw is None:
        raw = []
    if not isinstance(raw, list):
        raise PayloadError("the record's swimlane colours are not a list")
    if len(raw) > MAX_COLOURS:
        raise PayloadError(f"the record carries more than {MAX_COLOURS:,} swimlane colours")
    out: dict[str, int] = {}
    for pair in raw:
        if (
            not isinstance(pair, list)
            or len(pair) != 2
            or not all(isinstance(x, str) for x in pair)
            or not colour_key(pair[0])
        ):
            raise PayloadError(
                "the record's swimlane colours are not pairs of a swimlane and a colour"
            )
        if pair[1] not in LANE_COLOUR_NAMES:
            raise PayloadError(
                "the record names a swimlane colour this program does not know; it knows "
                + ", ".join(LANE_COLOUR_NAMES)
            )
        key = colour_key(pair[0])
        if key in out:
            raise PayloadError("the record names one swimlane's colour twice")
        out[key] = LANE_COLOUR_NAMES.index(pair[1])
    return out


def grounds_of(rec: Mapping[str, Any]) -> dict[str, str]:
    """The swimlane backgrounds a record carries (LODESTAR 2.8.1), ``{lane key: "White" | "Grey"}``
    — ``{}`` when it carries none — or :class:`PayloadError` naming what is wrong, by the rules of
    :func:`colours_of`: not a list of ``[swimlane name, background]`` pairs, a background that is
    not one of :data:`~.onepager.LANE_GROUND_NAMES`, a swimlane named twice, more than
    :data:`MAX_COLOURS`. Never repaired."""
    raw = rec.get("backgrounds", [])
    if not isinstance(raw, list):
        raise PayloadError("the record's swimlane backgrounds are not a list")
    if len(raw) > MAX_COLOURS:
        raise PayloadError(f"the record carries more than {MAX_COLOURS:,} swimlane backgrounds")
    out: dict[str, str] = {}
    for pair in raw:
        if (
            not isinstance(pair, list)
            or len(pair) != 2
            or not all(isinstance(x, str) for x in pair)
            or not colour_key(pair[0])
        ):
            raise PayloadError(
                "the record's swimlane backgrounds are not pairs of a swimlane and a background"
            )
        if pair[1] not in LANE_GROUND_NAMES:
            raise PayloadError(
                "the record names a swimlane background this program does not know; it knows "
                + " and ".join(LANE_GROUND_NAMES)
            )
        key = colour_key(pair[0])
        if key in out:
            raise PayloadError("the record names one swimlane's background twice")
        out[key] = pair[1]
    return out


def push_of(rec: Mapping[str, Any]) -> bool:
    """Whether a record has Compare's "Pushed by / Why" switch ON (LODESTAR 2.8.1): ``push`` is
    exactly ``true``, on a Compare record. Absent is off; anything else, and any ``push`` on a
    Timeline, is a :class:`PayloadError` — no export writes it off."""
    if "push" not in rec:
        return False
    if rec["push"] is not True:
        raise PayloadError("the record's “Pushed by / Why” switch is not one an export writes")
    if rec.get("page") != "compare":
        raise PayloadError(
            "the record switches “Pushed by / Why” on for a Timeline, which has none"
        )
    return True


def timescale_of(rec: Mapping[str, Any]) -> Timescale | None:
    """The timeline rows a record carries (LODESTAR 2.10, format 9) — ``None`` when it carries
    none — or :class:`PayloadError` naming what is wrong: not ``{"rows", "years"}`` and no more; no
    row, more than three, one missing or not in :data:`~.onepager_tiers.UNITS`; one unit twice; a
    longer unit under a shorter; years neither calendar nor fiscal; the usual rows, which are no
    choice and which no export writes. Never repaired, and nothing of the record is repeated."""
    if "timescale" not in rec:
        return None
    raw = rec["timescale"]
    if not isinstance(raw, dict) or set(raw) != {"rows", "years"}:
        raise PayloadError("the record's timescale is not one an export writes")
    rows = raw["rows"]
    if not isinstance(rows, list):
        raise PayloadError("the record's timescale has no row")
    if len(rows) > MOST_ROWS:
        raise PayloadError(f"the record's timescale has more than {MOST_ROWS} rows")
    if None in rows:  # a workbook's line that is gone, named before what the others say
        raise PayloadError(f"row {rows.index(None) + 1} of the record's timescale is missing")
    if raw["years"] not in tuple(YEARS_RUN):
        raise PayloadError(
            "the record's timescale does not say whether its years are calendar or fiscal"
        )
    if not rows:
        raise PayloadError("the record's timescale has no row")
    for n, row in enumerate(rows, start=1):
        if not isinstance(row, list) or len(row) != 2 or not known(*row):
            raise PayloadError(f"row {n} of the record's timescale is not one this program knows")
    if len({unit for unit, _form in rows}) != len(rows):
        raise PayloadError("the record's timescale shows one unit twice")
    try:
        got = Timescale(tuple((unit, form) for unit, form in rows), raw["years"] == "fiscal")
    except ValueError as exc:  # the one rule left: the order
        raise PayloadError("the record's timescale does not put the longest unit on top") from exc
    if got == USUAL:
        raise PayloadError("the record's timescale is the usual one, which is no choice")
    return got


def percent_of(rec: Mapping[str, Any]) -> bool:
    """Whether a record's slide shows its % complete (LODESTAR 2.10, format 9): ``percent`` is
    exactly ``false`` where the analyst hid it, and absent where it is shown. Anything else is a
    :class:`PayloadError` — no export writes it."""
    if "percent" not in rec:
        return True
    if rec["percent"] is None:
        raise PayloadError("the record does not say whether the % complete is shown")
    if rec["percent"] is not False:
        raise PayloadError("the record's switch of the % complete is not one an export writes")
    return False


def timescale_record(chosen: Timescale) -> dict[str, Any]:
    """A slide's chosen timeline rows as the record writes them (:func:`timescale_of`)."""
    return {"rows": [list(row) for row in chosen.rows], "years": chosen.years}


def record_format(docs: Sequence[OnePagerDoc | None]) -> int:
    """The format a record of these lists is written in: :data:`SCHEDULE_FORMAT` when any of them
    is derived from a schedule, else :data:`FORMAT` when any carries the Unique-ID column, else 1
    — what LODESTAR 2.1 reads."""
    if any(d is not None and d.derived == DERIVED for d in docs):
        return SCHEDULE_FORMAT
    return FORMAT if any(d is not None and d.uid_column for d in docs) else 1


#: A format a refusal may repeat: a short decimal numeral (a string a hand-edited record may hold).
_NUMERAL = re.compile(r"[0-9]{1,12}(?:\.[0-9]{1,12})?")


def _format_named(got: object) -> str | None:
    """How a refusal names a record's format: as written when it is a NUMBER of a dozen digits or
    so (``3``, ``2.9``, ``'2'``, ``None``, ``True`` — what a hand-edited record or a retyped sheet
    gives), else ``None`` — the refusal then uses fixed words. A record's value is never repeated
    whole (LS-V2-E1: 100,000 characters of it reached the banner and the toast; LAW 1)."""
    if got is None or isinstance(got, bool):
        return repr(got)
    if isinstance(got, int) and -(10**12) < got < 10**12:
        return repr(got)
    if isinstance(got, float) and math.isfinite(got) and abs(got) < 1e12:
        return repr(got)
    if isinstance(got, str) and _NUMERAL.fullmatch(got):
        return repr(got)
    return None


def _formats_read() -> str:
    """``1, 2, 4 and 5`` — the formats this program reads, as a sentence says them."""
    *head, last = (str(f) for f in FORMATS)
    return f"{', '.join(head)} and {last}" if head else last


def check_format_read(got: object) -> None:
    """Refuse — by name — a format number that is not one of :data:`FORMATS`: a record's, or the
    one a deck's Title names (``web.onepager_actions``)."""
    if isinstance(got, bool) or got not in FORMATS:
        named = _format_named(got)
        raise PayloadError(
            f"the record is format {named}; this program reads formats {_formats_read()}"
            if named is not None
            else "the record names no format this program reads; it reads formats "
            + _formats_read()
        )


def check_format(rec: Mapping[str, Any]) -> None:
    """Refuse — by name — a record in a format this program does not read. EVERY carrier's
    record goes through here: the PowerPoint's and the PDF's in :func:`parse_payload`, the Excel
    workbook's in the restore (its sheets are read by :func:`payload_from_sheets`, which a list
    slot also uses to recognise an export and so must not refuse one).

    The number is one of :data:`FORMATS` — a whole number: a sheet's "2.9" is refused here, by
    the same sentence. And it agrees with the lists (G45 a): a record that says format 4 holds a
    list derived from a schedule, and a list that says it was derived from one is format 4's
    alone; a derivation this program does not know is refused too. Never repaired.

    An extended record (format 6, LODESTAR 2.8; format 7, 2.8.1; format 8, 2.9; format 9, 2.10 —
    :func:`is_extended`) names its lists' format as its ``base`` — one of :data:`BASE_FORMATS` —
    carries something only its own format carries (:func:`extended`; :func:`options`;
    :func:`pieced`; :func:`viewed`), well formed (:func:`colours_of`, :func:`hand_of`,
    :func:`grounds_of`, :func:`push_of`, :func:`_check_pieces`, :func:`timescale_of`,
    :func:`percent_of`), and is then held to every rule of its base; a record of any other format
    that carries one of those keys is refused, and so is a smaller number that carries a larger
    one's own."""
    got = rec.get("format")
    check_format_read(got)
    if got != VIEW_FORMAT:
        for key in VIEW_KEYS:
            if key in rec:
                raise PayloadError(
                    f"the record is format {got!r} but carries {_VIEW_WHAT[key]}, which "
                    f"{_only((VIEW_FORMAT,))}"
                )
    if not may_hold_options(rec):
        for key, what in (
            ("backgrounds", "swimlane backgrounds"),
            ("push", "the “Pushed by / Why” switch"),
        ):
            if key in rec:
                raise PayloadError(
                    f"the record is format {got!r} but carries {what}, which "
                    f"{_only(OPTIONS_FORMATS)}"
                )
    if is_extended(rec):
        got = rec.get("base")
        number = int(rec["format"])
        if isinstance(got, bool) or got not in BASE_FORMATS:
            raise PayloadError(
                f"the record is format {number} but names no format of its lists this program reads"
            )
        colours_of(rec)
        hand_of(rec)
        grounds_of(rec)
        push_of(rec)
        timescale_of(rec)
        percent_of(rec)
        _check_carries(rec, number)
    elif "colours" in rec:
        raise PayloadError(
            f"the record is format {got!r} but carries swimlane colours, which "
            f"{_only(EXTENDED_FORMATS)}"
        )
    elif "manual" in rec or "manual_mark" in rec:
        raise PayloadError(
            f"the record is format {got!r} but carries items added by hand, which "
            f"{_only(EXTENDED_FORMATS)}"
        )
    items = _lists_of(rec)
    for slot, item in items:
        if "derived" in item and item["derived"] != DERIVED:
            raise PayloadError(
                f"the record's {slot} slot names a derivation this program does not know"
            )
    derived = [slot for slot, item in items if "derived" in item]
    _check_pieces(rec)
    _check_push_pair(rec)
    if got == SCHEDULE_FORMAT and not derived:
        raise PayloadError(
            "the record is format 4 but none of its lists was derived from a schedule"
        )
    if got not in SCHEDULE_FORMATS and derived:
        raise PayloadError(
            f"the record is format {got!r} but its {derived[0]} slot holds a list derived from a "
            "schedule, which only formats 4 and 5 carry"
        )
    if got == PARTS_FORMAT:
        _check_parts(rec, items)
    else:
        for slot, _item in items:
            if slot in PART_SLOTS[1:]:  # a second schedule's slot is format 5's alone
                raise PayloadError(f"the record's list slot {slot!r} is not one")


def _check_parts(rec: Mapping[str, Any], items: Sequence[tuple[str, Any]]) -> None:
    """A format-5 record (a Timeline of several schedules): the Timeline's page, two to
    :data:`MAX_PARTS` lists in the slots :data:`PART_SLOTS` in order and no other, every one
    derived from a schedule and numbered by a whole ``ordinal`` from 1 — refused by name."""
    if rec.get("page") != "timeline":
        raise PayloadError("the record is format 5 but its page is not the Timeline")
    slots = [slot for slot, _item in items]
    lists = rec.get("lists")
    if not isinstance(lists, dict) or len(slots) != len(lists):
        raise PayloadError("the record is format 5 but a list of it is not one")
    if not 2 <= len(slots) <= MAX_PARTS or slots != list(PART_SLOTS[: len(slots)]):
        raise PayloadError(
            f"the record is format 5 but its lists are not in the slots list, list 2 … list "
            f"{MAX_PARTS}, two at least"
        )
    for slot, item in items:
        if item.get("derived") != DERIVED:
            raise PayloadError(f"the record is format 5 but its {slot} slot holds no schedule")
        ordinal = item.get("ordinal")
        if isinstance(ordinal, bool) or not isinstance(ordinal, int) or ordinal < 1:
            raise PayloadError(f"the record's {slot} schedule carries no number from 1")


def _list_record(doc: OnePagerDoc) -> dict[str, Any]:
    """A list's record: its rows as the document holds them — and, for a list derived from a
    schedule (``derived`` set: never for an Excel list, whose record keeps its four keys and its
    bytes, B0's pins), what no row says: the fields' keys, the extras' labels, each drawn row's
    values and the tasks left out (G24, G26). The pair's driving-slack state is the page's to add
    (:func:`build_payload`: Compare only)."""
    rec: dict[str, Any] = {
        "source": doc.source,
        "sheet": doc.sheet,
        "layout": doc.forced_layout,
        "rows": [[n, list(cells)] for n, cells in doc.rows],
    }
    if doc.derived:
        keys = [key for key, _label in doc.extra_fields]
        mapping = doc.mapping
        rec["derived"] = doc.derived
        rec["lane"] = mapping.lane if mapping is not None else ""
        rec["include"] = mapping.include if mapping is not None else ""
        rec["extras"] = [[key, label] for key, label in doc.extra_fields]
        rec["values"] = [_values_row(it, keys) for it in doc.items]
        rec["left_out"] = [[uid, kind] for uid, kind in doc.left_out]
        # LODESTAR 2.9: each only where a task has one — else the record is 2.8.1's, byte for byte
        found: tuple[tuple[str, Sequence[Any]], ...] = (
            ("pieces", _pieces_record(doc)),
            ("parents", _parents_record(doc)),
            ("unread", _unread_record(doc)),
        )
        for key, entries in found:
            if entries:
                rec[key] = entries
    return rec


def _pieces_record(doc: OnePagerDoc) -> list[list[Any]]:
    """``[[row, Unique ID, [[start, finish], …]], …]`` of every task of a schedule's list that
    has pieces, in row order: strings, each date ``yyyy-mm-dd``."""
    return [
        [str(it.row), it.uid, [[a.isoformat(), b.isoformat()] for a, b in it.pieces]]
        for it in doc.items
        if it.pieces
    ]


def _parents_record(doc: OnePagerDoc) -> list[list[Any]]:
    """``[[row, Unique ID, Unique ID of the flagged summary over it], …]`` of every task of a
    schedule's list that stands under one (``OnePagerItem.parent``), in row order."""
    return [[str(it.row), it.uid, it.parent] for it in doc.items if it.parent]


def _unread_record(doc: OnePagerDoc) -> list[str]:
    """``[Unique ID, …]`` of every task of a schedule's list whose work records could not be read
    (``OnePagerDoc.unread``), in row order: the ID alone, never the reason."""
    held = set(doc.unread)
    return [it.uid for it in doc.items if it.uid in held]


def _values_row(item: OnePagerItem, keys: Sequence[str]) -> list[str]:
    """One drawn row's eleven cells, and a twelfth — the done part — only on a row that carries
    one: its row and Unique ID (the list row it belongs to), percent complete, shape, driving
    slack AS SHOWN, then each extra field's value — ``""`` where none — then the item's
    ``done_part`` as ``repr`` writes the float. A row with no done part ends at its eleventh
    cell, as 2.4.0 wrote it (a blank twelfth on every row would move every schedule export)."""
    shown = dict(item.extras)
    values = [shown.get(key, "") for key in keys]
    return [
        str(item.row),
        item.uid,
        _percent_text(item.percent),
        item.shape,
        _days_text(item.slack_days),
        *values,
        *[""] * (MAX_EXTRAS - len(values)),
        *([] if item.done_part is None else [repr(item.done_part)]),
    ]


def _percent_text(percent: float | None) -> str:
    """A percent complete as text that reads back to the same number: a whole one without its
    ``.0`` (``0`` is ``"0"``, never dropped as falsy), any other as the shortest exact form. A
    schedule's item always states one (the file's, ``0`` where it is silent), so ``""`` — none —
    is never written for it, and the reader refuses it."""
    if percent is None:
        return ""
    value = float(percent)
    return str(int(value)) if value.is_integer() else repr(value)


def _days_text(days: Decimal | None) -> str:
    """A driving slack as shown — working days to two decimals — and a zero is ``0.00``, never
    ``-0.00`` (G40): in the record a value is its text, a ``Decimal`` never reaches JSON."""
    if days is None:
        return ""
    return "0.00" if days == 0 else f"{days:.2f}"


def _slack_record(info: SlackInfo | None) -> dict[str, Any]:
    """The pair's driving-slack state as this list holds it (G23, G38, G39): the target and both
    switches ALWAYS — so the switches survive a restore with no target set — and, WHENEVER a
    target is set, whether or not "show driving slack" is on, the target's name on this side (its
    name only while it is a drawn row here: G49), the day the slack is counted in, the refusal's
    kind and the notes as (kind, count) pairs. A document that holds no state (a schedule loaded
    before the pair took one up) has no target and both switches off."""
    if info is None or info.target is None:
        return {
            "target": None,
            "show": bool(info is not None and info.show_slack),
            "change": bool(info is not None and info.show_change),
        }
    return {
        "target": info.target,
        "show": info.show_slack,
        "change": info.show_change,
        "name": info.target_name,
        "day": info.per_day,
        "refusal": info.refusal,
        "notes": [[kind, count] for kind, count in info.notes],
    }


def _link_record(ln: Link) -> dict[str, Any]:
    return {
        "pred": ln.pred,
        "succ": ln.succ,
        "kind": ln.kind,
        "pred_label": ln.pred_label,
        "succ_label": ln.succ_label,
        "pred_ident": list(ln.pred_ident),
        "succ_ident": list(ln.succ_ident),
    }


def status_unrecorded(doc: Any) -> bool:
    """A schedule's list RESTORED from an export (it holds no schedule and no digest: the shape
    ``lodestar_schedule.not_held`` reads) whose export did not record a status date — the file
    had none, or the export drew another date (R-88 L1: the record carries only the date the
    slide draws). The page cannot tell those two apart, and says only what is true of both."""
    return (
        doc is not None
        and bool(getattr(doc, "derived", ""))
        and getattr(doc, "status_date", None) is None
        and getattr(doc, "schedule", None) is None
        and not getattr(doc, "schedule_digest", "")
        # the merged document of a Timeline of several schedules holds no schedule of its own
        # and was never restored as one (LODESTAR 2.7, item 9: premise P-H)
        and not getattr(doc, "files", ())
    )


def status_slot(prior: Any, current: Any) -> str:
    """Which Compare slot's status date is the page's default data date (LODESTAR 2.6, the
    operator's request of 2026-12-18, item 5 — "the most recent" schedule is the one with the
    LATEST status date, their answer 2): ``"prior"`` only when a CURRENT is loaded and the PRIOR's
    status date is later than the CURRENT's, or the CURRENT carries none; else ``"current"`` (a tie
    is the CURRENT's; with neither date the page draws the computer's date).

    THE EXCEPTION (lead ruling, build 1): when EITHER slot holds a restored list whose export
    recorded no status date (:func:`status_unrecorded`) its date is unknown, not absent — a later
    one may be the one it lacks — so the page keeps 2.5's rule exactly: the CURRENT's (the
    computer's date, said as ``unrecorded``, when that is the restored one)."""
    if status_unrecorded(prior) or status_unrecorded(current):
        return "current"
    p = getattr(prior, "status_date", None) if prior is not None else None
    c = getattr(current, "status_date", None) if current is not None else None
    if current is not None and p is not None and (c is None or p > c):
        return "prior"
    return "current"


def build_payload(
    st: Any,
    page: str,
    *,
    program: str,
    today: dt.date | None = None,
) -> dict[str, Any]:
    """The record of ``page`` on session ``st`` (any object carrying the One-Pager session
    attributes — LODESTAR's state). ``today`` is the operator's data date when one is set."""
    compare = page == "compare"
    lists: dict[str, Any] = {}
    docs: list[OnePagerDoc | None]
    parts: tuple[Any, ...] = ()
    if compare:
        docs = [st.onepager_prior, st.onepager_current]
        for slot, doc in (("prior", st.onepager_prior), ("current", st.onepager_current)):
            if doc is not None:
                lists[slot] = _list_record(doc)
                if doc.derived:
                    lists[slot]["slack"] = _slack_record(doc.slack)
        title = st.onepager_compare_title
        window = st.onepager_compare_window
        links = st.onepager_compare_links
    else:
        docs = [st.onepager]
        parts = _parts_of(st)
        if parts:
            # a Timeline of several schedules (format 5): each schedule's own record, its slot in
            # the Timeline's order, its stable ordinal beside it
            for slot, part in zip(PART_SLOTS, parts, strict=False):
                lists[slot] = {**_list_record(part.doc), "ordinal": part.ordinal}
        elif st.onepager is not None:
            lists["list"] = _list_record(st.onepager)
        title = st.onepager_title
        window = st.onepager_window
        links = st.onepager_links
    # the items added by hand (LODESTAR 2.8, item 8): the Timeline's alone, never a list's rows
    hand = () if compare else tuple(getattr(st, "onepager_manual", ()) or ())
    # DD (R-84 (3), R-88 L1): the status dates the slide's data date is decided from — the
    # Timeline's list's; on Compare EACH slot's own file's (LODESTAR 2.6, lead ruling A187, which
    # lifts ADR-0571's DISCLOSED LIMIT 1 "never the PRIOR's": with both recorded, a restore draws
    # the date the export drew — the later, :func:`status_slot` — and the reversed-roles alert can
    # show again) — only while nothing is typed (``today`` None), only for a list derived from a
    # schedule, each only when its file has one, and never one slot's date under another's.
    for slot in ("prior", "current") if compare else ("list",):
        item = lists.get(slot)
        doc = getattr(st, f"onepager_{slot}" if compare else "onepager", None)
        sd = getattr(doc, "status_date", None)
        if today is None and sd is not None and item and item.get("derived") and not parts:
            item["status_date"] = sd.isoformat()
    for slot, part in zip(PART_SLOTS, parts if not compare else (), strict=False):
        # a Timeline of several schedules: EACH schedule's own status date, where its file has
        # one — the restore draws the latest of them, or the computer's date where one has none
        sd = getattr(part.doc, "status_date", None)
        if today is None and sd is not None:
            lists[slot]["status_date"] = sd.isoformat()
    risks = getattr(st, "onepager_risks", None)
    risk_record: dict[str, Any] | None = None
    fmt = PARTS_FORMAT if lists and "list 2" in lists else record_format(docs)
    if risks is not None:
        risk_record = {
            "source": risks.source,
            "sheet": risks.sheet,
            "rows": [[n, list(cells)] for n, cells in risks.rows],
        }
    rec: dict[str, Any] = {
        "format": fmt,
        "program": program,
        "page": "compare" if compare else "timeline",
        "title": title,
        "window": [window[0].isoformat(), window[1].isoformat()] if window else None,
        "today": today.isoformat() if today is not None else None,
        "marking": "unclassified" if getattr(st, "unclassified", False) else "cui",
        "lists": lists,
        "links": [_link_record(ln) for ln in links],
        "risks": risk_record,
    }
    # LODESTAR 2.8 (format 6): the swimlane colours chosen for THIS page's swimlanes — only when
    # there is one; a record with none keeps its base format, byte for byte
    drawn = page_lanes([*docs, with_hand(None, hand)], risks)
    colours = _page_colours(st, drawn)
    if colours:
        rec["colours"] = colours
    if hand:
        # LODESTAR 2.8 (format 6): every item added by hand, each MARKED as one whatever the
        # slide drew, and the switch of the mark — only when there is one
        rec["manual"] = [hand_record(it) for it in hand]
        rec["manual_mark"] = bool(getattr(st, "onepager_manual_mark", True))
    # LODESTAR 2.8.1 (format 7): the backgrounds chosen for THIS page's swimlanes, and Compare's
    # "Pushed by / Why" switch while it applies — each only when there is one
    grounds = _page_grounds(st, drawn)
    if grounds:
        rec["backgrounds"] = grounds
    if compare and push_applies(st):
        rec["push"] = True
    # LODESTAR 2.10 (format 9): the rows chosen for THIS page's timeline — only when there is one
    scale = getattr(st, "onepager_compare_timescale" if compare else "onepager_timescale", None)
    if scale is not None:
        rec["timescale"] = timescale_record(scale)
    # ...and its % complete, only while it is hidden on a page that has one
    shown = getattr(st, "onepager_compare_percent" if compare else "onepager_percent", True)
    if not shown and any(item and item.get("derived") for item in lists.values()):
        rec["percent"] = False
    return {ROOT: extend_record(rec, fmt)}


def push_applies(st: Any) -> bool:
    """Whether "Pushed by / Why" (LODESTAR 2.8.1) applies to the session's comparison: its switch
    is on and BOTH sides are schedules — held or restored; a list has no logic to trace. What a
    Compare record carries as ``push``."""
    sides = (getattr(st, "onepager_prior", None), getattr(st, "onepager_current", None))
    return bool(getattr(st, "onepager_compare_push", False)) and all(
        d is not None and d.derived == DERIVED for d in sides
    )


def page_lanes(docs: Sequence[OnePagerDoc | None], risks: Any = None) -> dict[str, str]:
    """A page's swimlanes, ``{lane key: name}`` (:func:`~.onepager.colour_key`; the FIRST
    spelling of each, as the slide names it): every item's of ``docs`` in order, then the risk
    register's."""
    out: dict[str, str] = {}
    lanes = [it.lane for d in docs if d is not None for it in d.items]
    lanes += [r.lane for r in getattr(risks, "risks", ()) or ()]
    for lane in lanes:
        key = colour_key(lane)
        if key and key not in out:
            out[key] = lane
    return out


def _page_colours(st: Any, lanes: Mapping[str, str]) -> list[list[str]]:
    """``[swimlane name, colour name]`` for each of the page's ``lanes`` (:func:`page_lanes`) whose
    colour the analyst chose (``onepager_lane_colours``), in the page's swimlane order — never a
    choice for a swimlane of the OTHER page (a record holds its own slide)."""
    chosen = dict(getattr(st, "onepager_lane_colours", ()) or ())
    if not chosen:
        return []
    return [
        [name, LANE_COLOUR_NAMES[chosen[key]]]
        for key, name in lanes.items()
        if key in chosen and 0 <= chosen[key] < len(LANE_COLOUR_NAMES)
    ]


def _page_grounds(st: Any, lanes: Mapping[str, str]) -> list[list[str]]:
    """``[swimlane name, background]`` for each of the page's ``lanes`` whose background the analyst
    chose (``onepager_lane_grounds``, LODESTAR 2.8.1), as :func:`_page_colours`."""
    chosen = dict(getattr(st, "onepager_lane_grounds", ()) or ())
    return [
        [name, chosen[key]] for key, name in lanes.items() if chosen.get(key) in LANE_GROUND_NAMES
    ]


def _parts_of(st: Any) -> tuple[Any, ...]:
    """The schedules a Timeline of SEVERAL draws from (``web.lodestar_schedule.Part`` s: an
    ``ordinal`` and a ``doc``) — only while its list slot holds their merged document, which
    names one file per part — else ``()``: the Timeline is recorded as one list (format 4 or
    less, byte for byte)."""
    parts = getattr(st, "onepager_parts", ())
    doc = getattr(st, "onepager", None)
    if (
        isinstance(parts, tuple)
        and len(parts) >= 2
        and doc is not None
        and len(getattr(doc, "files", ())) == len(parts)
    ):
        return parts
    return ()


def payload_bytes(payload: Mapping[str, Any]) -> bytes:
    """The record as the bytes every carrier embeds — compact, sorted, UTF-8, deterministic."""
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(
        "utf-8"
    )


def export_refusal(payload: Mapping[str, Any], raw: bytes | None = None) -> str:
    """``""`` when ``payload`` may leave in an export; else the sentence refusing it — a schedule's
    record (format 4) larger than :data:`MAX_PAYLOAD_BYTES`, or with more pieces of work than
    :data:`MAX_PIECES`, which every reader refuses, is never written to be refused later (G24):
    every export of it says so instead. ``raw`` is the record's bytes when the caller has them. An
    Excel list's record is not held to it here (its exports are the released program's bytes, B0's
    pins)."""
    if base_format(payload[ROOT]) not in SCHEDULE_FORMATS:
        return ""
    pieces = pieces_in(payload[ROOT])
    if pieces > MAX_PIECES:
        return (
            f"the slide's split tasks were worked in {pieces:,} pieces, more than the "
            f"{MAX_PIECES:,} a record may carry — draw fewer tasks to export it"
        )
    size = len(payload_bytes(payload) if raw is None else raw)
    if size <= MAX_PAYLOAD_BYTES:
        return ""
    return (
        f"the slide's record is {size:,} bytes, more than the "
        f"{MAX_PAYLOAD_BYTES / (1024 * 1024):g} MB a record may carry — draw fewer tasks or fewer "
        "extra fields to export it"
    )


def parse_payload(data: bytes) -> dict[str, Any]:
    """The record out of a carrier's bytes, checked to its shape — or :class:`PayloadError`
    saying what is wrong (never a KeyError deep in a restore)."""
    if len(data) > MAX_PAYLOAD_BYTES:
        raise PayloadError("the record is larger than any slide's")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise PayloadError("the record is not JSON") from exc
    if json_too_deep(text):  # R-110 D1: one answer on every Python, judged before any parser
        raise PayloadError(TOO_DEEP)
    try:
        got = json.loads(text)
    except (ValueError, RecursionError) as exc:
        raise PayloadError("the record is not JSON") from exc
    if not isinstance(got, dict) or not isinstance(got.get(ROOT), dict):
        raise PayloadError("the record carries no Marco slide")
    rec = got[ROOT]
    check_format(rec)
    if rec.get("page") not in PAGES:
        raise PayloadError("the record names no page")
    lists = rec.get("lists")
    if not isinstance(lists, dict):
        raise PayloadError("the record carries no lists")
    for slot, item in lists.items():
        if slot not in LIST_SHEETS or not isinstance(item, dict):
            raise PayloadError(f"the record's list slot {str(slot)[:20]!r} is not one")
        _check_rows(item.get("rows"), slot)
    risks = rec.get("risks")
    if risks is not None:
        if not isinstance(risks, dict):
            raise PayloadError("the record's risk register is not one")
        _check_rows(risks.get("rows"), "risks")
    if not isinstance(rec.get("links", []), list):
        raise PayloadError("the record's links are not a list")
    return got


# The three sentences R-110 H1 / A-3 added below — "numbered outside a sheet's rows", "wider than a
# sheet", "make a larger sheet than LODESTAR reads" — are default words, the operator's to change;
# fixed words: nothing of the record but its slot's name (already checked) is in them.
def _check_rows(rows: object, what: str) -> None:
    if not isinstance(rows, list):
        raise PayloadError(f"the record's {what} rows are not a list")
    for row in rows:
        if (
            not isinstance(row, list)
            or len(row) != 2
            or not isinstance(row[0], int)
            or not isinstance(row[1], list)
            or not all(isinstance(c, str) for c in row[1])
        ):
            raise PayloadError(f"the record's {what} rows are not rows")
        # R-110 H1: a row number is a row of a sheet — 1 to Excel's last row, the workbook door's
        # own bound — never a count the workbook export would build row by row (a row numbered
        # 10**400 held the session lock past any answer); ``True`` is no row number
        if isinstance(row[0], bool) or not 1 <= row[0] <= LAST_ROW:
            raise PayloadError(f"the record's {what} rows are numbered outside a sheet's rows")
        if len(row[1]) > LAST_COLUMN:  # ATTACK-R A-3 (R-177 Q15): a row of a sheet, in width too
            raise PayloadError(f"the record's {what} rows are wider than a sheet")
    # ...and the sheet the workbook export builds from them (:func:`_rows_table`: every row up to
    # the last, each padded to the widest, at least five) is held to the workbook door's own cell
    # budget — a 60 KB record asked for two billion cells and the export ran out of memory (A-3)
    if rows:
        last = max(row[0] for row in rows)
        widest = max(5, max(len(row[1]) for row in rows))
        if last * widest > MAX_PADDED_CELLS:
            raise PayloadError(f"the record's {what} rows make a larger sheet than Marco reads")


# ── the lists back through the parser ─────────────────────────────────────────────────────────


def _numbered(rows: Sequence[Sequence[Any]]) -> list[tuple[int, list[str]]]:
    return [(int(n), [str(c) for c in cells]) for n, cells in rows]


def list_from_record(item: Mapping[str, Any]) -> OnePagerDoc:
    """A list read from its record exactly as a drop reads it (:func:`parse_numbered_workbook`
    over the SAME rows, the forced layout honoured)."""
    layout = item.get("layout")
    forced = layout if layout in (START_FINISH, DATE_STATUS) else None
    sheet = str(item.get("sheet") or "Sheet1")
    source = str(item.get("source") or "list.xlsx")[:120]
    return parse_numbered_workbook({sheet: _numbered(item["rows"])}, source, forced)


# ── a schedule's list back, by position (format 4: G29) ───────────────────────────────────────

_UID = re.compile(r"0|[1-9][0-9]*")
#: A whole number as a sheet's text may give it — bounded, so no cell can ask for a huge integer.
_INT = re.compile(r"0|[1-9][0-9]{0,17}")
_ISO = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_DAYS = re.compile(r"-?(?:0|[1-9][0-9]*)\.[0-9]{2}")
_NUMBER = re.compile(r"-?[0-9]+(?:\.[0-9]+)?(?:e[+-]?[0-9]+)?")
#: A schedule's drawn row is a bar or a diamond as the file's Milestone field says (G28) — never
#: the empty shape an Excel list's item has, which would draw a one-day bar as a diamond.
_SHAPES = ("task", "milestone")


def schedule_from_record(
    item: Mapping[str, Any],
    slot: str,
    page: str,
    sentences: ScheduleSentences | None,
) -> OnePagerDoc:
    """A list derived from a schedule, rebuilt from its record (format 4) — never through the
    sheet parser and its heuristics (no header, layout, Unique-ID-majority, placeholder or
    date-name test, no trimming, no date swap: G29), so what the derivation wrote is what comes
    back. The rows are read by POSITION (:func:`_positional`); each drawn row's values, the
    fields' keys and labels, the tasks left out and the pair's driving-slack state are laid over
    them; the sentences are ``sentences``' (the ONE function that wrote them, G35). What the
    record cannot say — the schedule itself and its digest — stays empty: changing the fields or
    the target needs the file again (G10). A record no export writes is refused by name."""
    if item.get("derived") != DERIVED:
        raise PayloadError(
            f"the record's {slot} slot names a derivation this program does not know"
        )
    if sentences is None:
        raise PayloadError(
            "the record holds a list derived from a schedule, which this page cannot restore"
        )
    where = f"the record's {slot} schedule"
    rows, base = _positional(item.get("rows"), slot)
    lane, include = item.get("lane"), item.get("include")
    if not isinstance(lane, str) or not isinstance(include, str):
        raise PayloadError(f"{where} names no swimlane field or include flag")
    extras = _extras_of(item.get("extras"), where)
    drawn = {it.uid for it in base}
    left_out = _left_out_of(item.get("left_out"), where, drawn)
    state = _state_of(item, slot, page, drawn)
    values = _values_of(item.get("values"), slot, base, extras, state)
    pieces = _pieces_of(item["pieces"], slot, base, values) if "pieces" in item else {}
    parents = _parents_of(item["parents"], slot, base) if "parents" in item else {}
    unread = _unread_of(item["unread"], slot, base, values, pieces) if "unread" in item else ()
    items: list[OnePagerItem] = []
    for it in base:
        percent, shape, shown, days, part = values[it.row]
        items.append(
            replace(
                it,
                percent=percent,
                shape=shape,
                extras=shown,
                slack_days=days,
                done_part=part,
                parent=parents.get(it.row, ""),
                pieces=pieces.get(it.row, ()),
            )
        )
    raw_status = item.get("status_date")
    status_date = None
    if raw_status is not None:
        status_date = _iso(raw_status) if isinstance(raw_status, str) else None
        if status_date is None:
            raise PayloadError(f"{where} carries a status date that is not a date")
        if not can_draw(status_date):
            # R-110 N3, the record-key half of lane R's Q10b (R-180 F2): the drawn slot's status
            # date is the page's data date (lane DD), and one no slide can draw laid the year band
            # past year 9999 — 40 HTTP 500s through the eight carriers (ATTACK-DDR). Refused here,
            # before the session is touched, by fixed words (the value is never echoed)
            raise PayloadError(f"{where} carries a status date no slide can draw — {OUTSIDE_DRAWN}")
    mapping = FieldMapping(lane, include, tuple(key for key, _label in extras))
    problems, notes = sentences(mapping, left_out, len(items))
    layout = item.get("layout")
    return OnePagerDoc(
        str(item.get("source") or "list.xlsx")[:120],
        str(item.get("sheet") or "Sheet1"),
        tuple(keyed(items)),
        tuple(problems),
        tuple(notes),
        layout=START_FINISH,
        status_column="",
        rows=rows,
        forced_layout=layout if layout in (START_FINISH, DATE_STATUS) else None,
        uid_column="B",
        derived=DERIVED,
        extra_fields=extras,
        left_out=left_out,
        mapping=mapping,
        slack=state,
        status_date=status_date,
        unread=unread,
    )


def _positional(
    rows: object, slot: str
) -> tuple[tuple[tuple[int, tuple[str, ...]], ...], tuple[OnePagerItem, ...]]:
    """A schedule's rows, by position: numbered 1 to N, row 1 the six headings, then each drawn
    row's swimlane, Unique ID, name, stored start and finish (``yyyy-mm-dd``: a reader of another
    form, or of Python 3.11's wider ISO, would read a date the derivation never wrote) and a blank
    F. A row is PADDED to six cells — a sheet drops a trailing blank, so F comes back five cells
    wide (G44) — and a longer one is refused. Nothing is trimmed, swapped or guessed: the rows
    as they are, and the items they are (``key`` set later, the same rule a live document's
    took)."""
    where = f"the record's {slot} schedule"
    if not isinstance(rows, list) or not all(
        isinstance(row, list)
        and len(row) == 2
        and isinstance(row[0], int)
        and isinstance(row[1], list)
        and all(isinstance(c, str) for c in row[1])
        for row in rows
    ):
        raise PayloadError(f"{where} rows are not rows")
    if not rows or [n for n, _c in rows] != list(range(1, len(rows) + 1)):
        raise PayloadError(f"{where} rows are not numbered 1 to {max(len(rows), 1)}")
    padded: list[tuple[int, tuple[str, ...]]] = []
    for n, cells in rows:
        if len(cells) > LIST_WIDTH:
            raise PayloadError(f"row {n} of {where} is wider than six cells")
        padded.append((n, tuple([*cells, *[""] * (LIST_WIDTH - len(cells))])))
    if padded[0][1] != HEADINGS:
        raise PayloadError(f"{where} does not start with the six headings")
    items: list[OnePagerItem] = []
    for n, (lane, uid, name, start, finish, column_f) in padded[1:]:
        if not _UID.fullmatch(uid):
            raise PayloadError(f"row {n} of {where} carries no Unique ID")
        begins, ends = _iso(start), _iso(finish)
        if begins is None or ends is None:
            raise PayloadError(f"row {n} of {where} carries a date that is not yyyy-mm-dd")
        if not (can_draw(begins) and can_draw(ends)):  # R-110 N3
            raise PayloadError(
                f"row {n} of {where} carries a date no slide can draw — {OUTSIDE_DRAWN}"
            )
        if ends < begins:
            raise PayloadError(f"row {n} of {where} finishes before it starts")
        if column_f:
            raise PayloadError(f"row {n} of {where} carries a value in column F")
        items.append(OnePagerItem(lane, name, begins, ends, n, None, "", uid))
    return tuple(padded), tuple(items)


def _iso(text: str) -> dt.date | None:
    if not _ISO.fullmatch(text):
        return None
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        return None


def _extras_of(value: object, where: str) -> tuple[tuple[str, str], ...]:
    if not isinstance(value, list) or not all(
        isinstance(pair, list)
        and len(pair) == 2
        and all(isinstance(x, str) for x in pair)
        and pair[0]
        for pair in value
    ):
        raise PayloadError(f"{where} names an extra field that is not a key and a label")
    if len(value) > MAX_EXTRAS:
        raise PayloadError(f"{where} names more than six extra fields")
    keys = [key for key, _label in value]
    if len(set(keys)) != len(keys):
        raise PayloadError(f"{where} names an extra field twice")
    return tuple((key, label) for key, label in value)


def _left_out_of(value: object, where: str, drawn: set[str]) -> tuple[tuple[int, str], ...]:
    """The tasks the selection left out, by Unique ID and kind — one per task and reason (G35,
    G45 c); never a task the slide draws."""
    if not isinstance(value, list):
        raise PayloadError(f"{where} lists no left-out tasks")
    out: list[tuple[int, str]] = []
    for entry in value:
        if not (
            isinstance(entry, list)
            and len(entry) == 2
            and isinstance(entry[0], int)
            and not isinstance(entry[0], bool)
            and entry[0] >= 0
            and isinstance(entry[1], str)
            and entry[1] in LEFT_OUT_REASONS
        ):
            raise PayloadError(
                f"{where} lists a left-out task that is not a Unique ID and a reason"
            )
        if str(entry[0]) in drawn:
            raise PayloadError(f"{where} lists a drawn task as left out")
        out.append((entry[0], entry[1]))
    return tuple(out)


def _state_of(item: Mapping[str, Any], slot: str, page: str, drawn: set[str]) -> SlackInfo | None:
    """The pair's driving-slack state as this list carries it (G23): a Compare schedule's always
    — the target and both switches, and with a target its name (only for a target this side
    draws: G49), its day, its refusal's kind and its (kind, count) notes; with no target, the
    switches alone — and a Timeline list's never."""
    if page != "compare":
        if "slack" in item:
            raise PayloadError("a Timeline list carries no driving-slack state")
        return None
    if "slack" not in item:
        raise PayloadError(f"the record's {slot} schedule carries no driving-slack state")
    state = item["slack"]
    bad = PayloadError(f"the record's {slot} driving-slack state is not one")
    if not isinstance(state, dict):
        raise bad
    target, show, change = state.get("target"), state.get("show"), state.get("change")
    if not isinstance(show, bool) or not isinstance(change, bool):
        raise bad
    if target is None:
        if set(state) != {"target", "show", "change"}:
            raise bad
        return SlackInfo(None, show, change, "", 0, "", ())
    full = {"target", "show", "change", "name", "day", "refusal", "notes"}
    if isinstance(target, bool) or not isinstance(target, int) or target < 0 or set(state) != full:
        raise bad
    name, day, refusal, notes = state["name"], state["day"], state["refusal"], state["notes"]
    if (
        not isinstance(name, str)
        or isinstance(day, bool)
        or not isinstance(day, int)
        or day < 1
        or not isinstance(refusal, str)
        or (refusal and refusal not in SLACK_REFUSALS)
        or not isinstance(notes, list)
        or not all(
            isinstance(note, list)
            and len(note) == 2
            and isinstance(note[0], str)
            and note[0] in NOTE_KINDS
            and isinstance(note[1], int)
            and not isinstance(note[1], bool)
            and note[1] >= 1
            for note in notes
        )
        or (refusal and notes)
    ):
        raise bad
    if name and str(target) not in drawn:
        raise PayloadError(
            f"the record's {slot} driving-slack state names a target the slide does not draw"
        )
    return SlackInfo(target, show, change, name, day, refusal, tuple((k, c) for k, c in notes))


def _values_of(
    value: object,
    slot: str,
    base: Sequence[OnePagerItem],
    extras: Sequence[tuple[str, str]],
    state: SlackInfo | None,
) -> dict[int, tuple[float, str, tuple[tuple[str, str], ...], Decimal | None, float | None]]:
    """Each drawn row's values, by its row — eleven cells, and a twelfth — the done part — only
    on a row that carries one; PADDED to twelve (a sheet drops trailing blanks, and a row of the
    2.4.0 record, or one with no done part, is eleven wide: no done part, no span, no refusal)
    and a longer row refused; one per drawn row, naming that row's Unique ID (G26). A row states
    its percent complete and its shape always (a schedule's item has both: ``0`` where the file
    states no percent, ``task`` where it marks no milestone), so an EMPTY one is a cell no export
    writes, refused by name like any other (G29) — and so is a percent outside 0 to 100, a percent
    written as no export writes it, and a done part that is not a number in ``(0, 1]``, is written
    as no export writes it, stands on a row not in progress or complete, or on a milestone. A
    COMPLETE row's done part is ``1.0`` or none (a summary's, to 3.0.0, was none). The done part is
    never checked against the row's dates."""
    where = f"the record's {slot} schedule"
    if not isinstance(value, list) or not all(
        isinstance(cells, list) and all(isinstance(c, str) for c in cells) for cells in value
    ):
        raise PayloadError(f"the values of {where} are not rows")
    rows = {it.row: it for it in base}
    got: dict[
        int, tuple[float, str, tuple[tuple[str, str], ...], Decimal | None, float | None]
    ] = {}
    for raw in value:
        cells = [str(c) for c in raw]
        if len(cells) > VALUES_WIDTH:
            raise PayloadError(f"a values row of {where} is wider than twelve cells")
        # the twelfth cell is the done part, never an extra's value
        row_text, uid, percent_text, shape, days_text, *shown, part_text = [
            *cells,
            *[""] * (VALUES_WIDTH - len(cells)),
        ]
        row = int(row_text) if _INT.fullmatch(row_text) else None
        if row is None or row not in rows:
            raise PayloadError(f"a values row of {where} names no row of its list")
        if row in got:
            raise PayloadError(f"row {row} of {where} has two values rows")
        said = f"the values of row {row} of {where}"
        if uid != rows[row].uid:
            raise PayloadError(f"{said} carry another Unique ID than the row")
        if not percent_text:
            raise PayloadError(f"{said} carry no percent complete")
        percent = float(percent_text) if _NUMBER.fullmatch(percent_text) else math.nan
        if not math.isfinite(percent):
            raise PayloadError(f"{said} carry a percent complete that is not a number")
        if not 0 <= percent <= 100:
            raise PayloadError(f"{said} carry a percent complete outside 0 to 100")
        if _percent_text(percent) != percent_text:
            raise PayloadError(f"{said} carry a percent complete no export writes")
        if not shape:
            raise PayloadError(f"{said} carry no shape")
        if shape not in _SHAPES:
            raise PayloadError(f"{said} carry a shape that is neither task nor milestone")
        days: Decimal | None = None
        if days_text:
            if state is None or state.target is None:
                raise PayloadError(
                    f"{said} carry a driving slack, but the {slot} schedule has no target"
                )
            if state.refusal:
                raise PayloadError(
                    f"{said} carry a driving slack, but the {slot} schedule's target is refused"
                )
            if days_text == "-0.00":
                raise PayloadError(f"{said} carry a driving slack of -0.00, where zero is 0.00")
            if not _DAYS.fullmatch(days_text):
                raise PayloadError(f"{said} carry a driving slack that is not a two-decimal number")
            days = Decimal(days_text)
        part: float | None = None
        if part_text:
            try:
                part = float(part_text)
            except ValueError:
                part = math.nan
            if not (math.isfinite(part) and 0 < part <= 1):
                raise PayloadError(f"{said} carry a done part that is not a number between 0 and 1")
            if repr(round(part, 6)) != part_text:
                raise PayloadError(f"{said} carry a done part no export writes")
            if not 0 < percent <= 100:
                raise PayloadError(
                    f"{said} carry a done part, but no percent complete above 0 and up to 100"
                )
            if percent >= 100 and part != 1.0:
                raise PayloadError(f"{said} carry a done part no export writes")
            if shape == "milestone":
                raise PayloadError(f"{said} carry a done part on a milestone")
        if any(shown[len(extras) :]):
            raise PayloadError(f"{said} carry a value with no field")
        pairs = tuple((key, text) for (key, _label), text in zip(extras, shown, strict=False))
        got[row] = (percent, shape, pairs, days, part)
    for it in base:
        if it.row not in got:
            raise PayloadError(f"row {it.row} of {where} has no values row")
    return got


def _of_rows(
    value: object, slot: str, base: Sequence[OnePagerItem], what: str
) -> list[tuple[OnePagerItem, Any]]:
    """The entries ``[row, Unique ID, …]`` a schedule's list carries of SOME of its rows
    (``pieces``, ``parents``), each as ``(its row's item, what it says)`` — one at most a row,
    naming that row's Unique ID, and never an empty list, which no export writes. ``what`` names
    one entry in a refusal; nothing of the record is repeated but a row's number."""
    where = f"the record's {slot} schedule"
    if not isinstance(value, list) or not value:
        raise PayloadError(f"{where} holds an empty list where a {what} should be")
    rows = {str(it.row): it for it in base}
    out: list[tuple[OnePagerItem, Any]] = []
    seen: set[str] = set()
    for entry in value:
        if not (
            isinstance(entry, list)
            and len(entry) == 3
            and isinstance(entry[0], str)
            and isinstance(entry[1], str)
        ):
            raise PayloadError(f"{where} carries a {what} that is not one an export writes")
        it = rows.get(entry[0])
        if it is None:
            raise PayloadError(f"a {what} of {where} names no row of its list")
        if entry[0] in seen:
            raise PayloadError(f"row {it.row} of {where} is a {what} twice")
        seen.add(entry[0])
        if entry[1] != it.uid:
            raise PayloadError(
                f"the {what} at row {it.row} of {where} carries another Unique ID than the row"
            )
        out.append((it, entry[2]))
    return out


def _pieces_of(
    value: object, slot: str, base: Sequence[OnePagerItem], values: Mapping[int, tuple[Any, ...]]
) -> dict[int, tuple[tuple[dt.date, dt.date], ...]]:
    """Each split task's pieces, by its row (LODESTAR 2.9, format 8), refused by name unless they
    are what the derivation writes: two or more, each ``[start, finish]`` two strings
    ``yyyy-mm-dd``, in order (two may touch on one date), inside the row's dates, the first
    starting and the last finishing with the row — and never a milestone's. ``values`` are the
    rows' own (:func:`_values_of`), for the shape."""
    out: dict[int, tuple[tuple[dt.date, dt.date], ...]] = {}
    for it, runs in _of_rows(value, slot, base, "split task"):
        said = f"the pieces of row {it.row} of the record's {slot} schedule"
        if values[it.row][1] == "milestone":
            raise PayloadError(f"{said} stand on a milestone")
        if not isinstance(runs, list) or len(runs) < 2:
            raise PayloadError(f"{said} are fewer than two")
        dates: list[dt.date] = []
        for run in runs:
            ends = run if isinstance(run, list) and len(run) == 2 else [None]
            read = [_iso(end) if isinstance(end, str) else None for end in ends]
            for day in read:
                if day is None:
                    raise PayloadError(f"{said} carry a date that is not yyyy-mm-dd")
                dates.append(day)
        if min(dates) < it.start or max(dates) > it.finish:
            raise PayloadError(f"{said} are outside the row's dates")
        if dates != sorted(dates):
            raise PayloadError(f"{said} are out of order")
        if dates[0] != it.start or dates[-1] != it.finish:
            raise PayloadError(f"{said} do not start and finish with the row")
        out[it.row] = tuple(zip(dates[::2], dates[1::2], strict=True))
    return out


def _parents_of(value: object, slot: str, base: Sequence[OnePagerItem]) -> dict[int, str]:
    """The Unique ID of the flagged summary over each task that has one, by its row (LODESTAR 2.9,
    ``OnePagerItem.parent``): a task on an EARLIER row of the same list — a schedule's rows are in
    file order, where a summary comes before its own tasks — so no task stands under itself and no
    two under each other."""
    first: dict[str, int] = {}
    for it in base:
        first.setdefault(it.uid, it.row)
    out: dict[int, str] = {}
    for it, over in _of_rows(value, slot, base, "task under a summary"):
        if not isinstance(over, str) or first.get(over, it.row) >= it.row:
            raise PayloadError(
                f"row {it.row} of the record's {slot} schedule stands under a summary that is no "
                "task above it"
            )
        out[it.row] = over
    return out


def _unread_of(
    value: object,
    slot: str,
    base: Sequence[OnePagerItem],
    values: Mapping[int, tuple[Any, ...]],
    pieces: Mapping[int, Any],
) -> tuple[str, ...]:
    """The tasks of a schedule's list whose work records could not be read (LODESTAR 2.9,
    ``OnePagerDoc.unread``), in row order, refused by name unless they are what the derivation
    writes: one or more Unique IDs, each a string, a row's of this list and there once — and never
    a milestone's, nor a task's that has pieces or a done part, which are known only of work that
    WAS read. ``values`` are the rows' own (:func:`_values_of`), ``pieces`` the list's
    (:func:`_pieces_of`)."""
    where = f"the record's {slot} schedule"
    what = "a task whose work could not be read"
    if not isinstance(value, list) or not value:
        raise PayloadError(f"{where} holds an empty list where {what} should be")
    rows = {it.uid: it.row for it in base}
    seen: set[str] = set()
    for uid in value:
        if not isinstance(uid, str) or uid not in rows:
            raise PayloadError(f"{where} names {what} that is no row of its list")
        row = rows[uid]
        if uid in seen:
            raise PayloadError(f"row {row} of {where} is {what} twice")
        seen.add(uid)
        _percent, shape, _shown, _days, part = values[row]
        if shape == "milestone" or part is not None or row in pieces:
            raise PayloadError(
                f"row {row} of {where} is {what}, but it is a milestone or carries work that was"
            )
    return tuple(it.uid for it in base if it.uid in seen)


def links_from_record(
    records: Sequence[Mapping[str, Any]],
    idents: Mapping[str, tuple[str, ...]],
    labels: Mapping[str, str],
    aliases: Mapping[str, str] | None = None,
) -> tuple[Link, ...]:
    """The links as the restored lists hold them: each by its stored keys when those keys are in
    the lists again (they are, when the lists re-read identically), else by the key its item
    answered to before it had a Unique ID (``aliases``, ADR-0545), else re-bound by identity
    (:func:`~.onepager_links.rebind`); a link that resolves to none is kept as it was and
    the slide names it as not drawn. A malformed record is skipped, never guessed at."""
    links: list[Link] = []
    for r in records:
        try:
            pred, succ, kind = str(r["pred"])[:64], str(r["succ"])[:64], str(r["kind"])[:4]
            p_ident = tuple(str(x) for x in r.get("pred_ident", ()))
            s_ident = tuple(str(x) for x in r.get("succ_ident", ()))
            p_label, s_label = str(r.get("pred_label", "")), str(r.get("succ_label", ""))
        except (KeyError, TypeError):
            continue
        if not pred or not succ:
            continue
        links.append(Link(pred, succ, kind, p_label, s_label, p_ident, s_ident))
    return rebind(links, idents, labels, aliases)


def list_idents(doc: OnePagerDoc) -> dict[str, tuple[str, ...]]:
    return {it.key: item_ident(it.lane, it.name, it.start, it.finish) for it in doc.items}


def list_aliases(doc: OnePagerDoc | None) -> dict[str, str]:
    """The keys this list's items answered to before they had Unique IDs — ``{}`` for a list
    without them (:func:`~schedule_forensics.reports.onepager.key_aliases`)."""
    return key_aliases(doc.items) if doc is not None else {}


def list_labels(doc: OnePagerDoc) -> dict[str, str]:
    return {it.key: item_label(it) for it in doc.items}


# ── the Excel carrier: plain sheets, readable by eye and by this module ────────────────────────


def payload_tables(payload: Mapping[str, Any]) -> list[Table]:
    """The record as sheets appended to the Excel export: a settings sheet, one sheet per list
    (its rows at their Excel row numbers — droppable as a list in its own right), the links by
    identity, the risk register's rows, the hand items, and since LODESTAR 2.9 where the work of
    split tasks stopped, the summary over each task that has one and the tasks whose work could
    not be read."""
    rec = payload[ROOT]
    settings: list[tuple[Cell, ...]] = [
        ("format", rec["format"]),
        ("program", rec["program"]),
        ("page", rec["page"]),
        ("title", rec["title"]),
        ("window", " to ".join(rec["window"]) if rec["window"] else ""),
        ("today", rec["today"] or ""),
        ("marking", rec["marking"]),
    ]
    if is_extended(rec):  # LODESTAR 2.8: the lists' own format, then the colours
        settings.append(("base format", rec["base"]))
        for n, (lane, colour) in enumerate(rec.get("colours") or (), start=1):
            settings.append((f"swimlane colour {n} lane", lane))
            settings.append((f"swimlane colour {n}", colour))
        if rec.get("manual"):
            settings.append((HAND_MARK_SETTING, "on" if rec["manual_mark"] else "off"))
        for n, (lane, ground) in enumerate(rec.get("backgrounds") or (), start=1):  # format 7
            settings.append((f"swimlane background {n} lane", lane))
            settings.append((f"swimlane background {n}", ground))
        if rec.get("push"):
            settings.append((PUSH_SETTING, "on"))
        if rec["format"] == VIEW_FORMAT:  # five lines, always: one deleted is seen
            chosen = rec.get("timescale") or _NO_TIMESCALE
            rows = [row_word((unit, form)) for unit, form in chosen["rows"]]
            rows += [NO_ROW] * (MOST_ROWS - len(rows))
            said = (*rows, chosen["years"], PERCENT_WORDS["percent" not in rec])
            settings.extend(zip(VIEW_SETTINGS, said, strict=True))
    for slot, item in rec["lists"].items():
        settings.append((f"{slot} source", item["source"]))
        settings.append((f"{slot} sheet", item["sheet"]))
        settings.append((f"{slot} layout", item["layout"] or ""))
        if item.get("derived"):
            settings.extend(_schedule_settings(slot, item))
    risks = rec.get("risks")
    if risks:
        settings.append(("risks source", risks["source"]))
        settings.append(("risks sheet", risks["sheet"]))
    tables = [Table(SETTINGS_SHEET, ("Setting", "Value"), tuple(settings))]
    for slot, item in rec["lists"].items():
        tables.append(_rows_table(LIST_SHEETS[slot], item["rows"]))
        if item.get("derived"):
            values = tuple(tuple(row) for row in item["values"])
            tables.append(Table(SCHEDULE_SHEETS[slot], VALUES_HEADERS, values))
    links = rec.get("links") or []
    tables.append(
        Table(
            LINKS_SHEET,
            (
                "From key",
                "From swimlane",
                "From item",
                "From start",
                "From finish",
                "To key",
                "To swimlane",
                "To item",
                "To start",
                "To finish",
                "Type",
                "From label",
                "To label",
            ),
            tuple(
                (
                    ln["pred"],
                    *_four(ln.get("pred_ident")),
                    ln["succ"],
                    *_four(ln.get("succ_ident")),
                    ln["kind"],
                    ln.get("pred_label", ""),
                    ln.get("succ_label", ""),
                )
                for ln in links
            ),
        )
    )
    if risks:
        tables.append(_rows_table(RISKS_SHEET, risks["rows"]))
    if rec.get("manual"):  # LODESTAR 2.8 (item 8): the items added by hand, a sheet of their own
        tables.append(
            Table(
                HAND_SHEET,
                HAND_HEADERS,
                tuple(
                    tuple(
                        str(e[k]) if k != "manual" else ("yes" if e[k] is True else "no")
                        for k in ("key", "lane", "name", "shape", "start", "finish", "manual")
                    )
                    for e in rec["manual"]
                ),
            )
        )
    lists = rec["lists"].items()
    pieces = tuple(
        (slot, row, uid, f"{n} of {len(runs)}", start, finish)
        for slot, item in lists
        for row, uid, runs in item.get("pieces", ())
        for n, (start, finish) in enumerate(runs, start=1)
    )
    if pieces:
        tables.append(Table(PIECES_SHEET, PIECES_HEADERS, pieces))
    parents = tuple((slot, *entry) for slot, item in lists for entry in item.get("parents", ()))
    if parents:
        tables.append(Table(PARENTS_SHEET, PARENTS_HEADERS, parents))
    unread = tuple((slot, uid) for slot, item in lists for uid in item.get("unread", ()))
    if unread:
        tables.append(Table(UNREAD_SHEET, UNREAD_HEADERS, unread))
    return tables


#: How a switch reads in the settings sheet, and back.
_SWITCH = {True: "on", False: "off"}


#: The list keys with a sheet of their own, and the setting that counts a list's entries in it.
_COUNTED = (
    ("pieces", SPLIT_SETTING),
    ("parents", PARENTS_SETTING),
    ("unread", UNREAD_SETTING),
)


def _schedule_settings(slot: str, item: Mapping[str, Any]) -> list[tuple[Cell, ...]]:
    """A schedule's list in the settings sheet, in the ``"{slot} source"`` form: each row under a
    label of its OWN — the sheet is read back into a dictionary by label, where the last of equal
    labels wins — numbered where a slot has several (G26, G44). Every value is text."""
    rows: list[tuple[Cell, ...]] = [
        (f"{slot} derived", item["derived"]),
        (f"{slot} lane", item["lane"]),
        (f"{slot} include", item["include"]),
    ]
    if "ordinal" in item:  # a Timeline of several schedules (format 5): the schedule's number
        rows.append((f"{slot} ordinal", str(item["ordinal"])))
    if "status_date" in item:
        rows.append((f"{slot} status date", item["status_date"]))
    for n, (key, label) in enumerate(item["extras"], start=1):
        rows.append((f"{slot} extra {n} key", key))
        rows.append((f"{slot} extra {n} label", label))
    for n, (uid, kind) in enumerate(item["left_out"], start=1):
        rows.append((f"{slot} left out {n}", f"{uid} {kind}"))
    for key, setting in _COUNTED:  # how many lines' worth stand in the sheet of their own
        if item.get(key):
            rows.append((f"{slot} {setting}", str(len(item[key]))))
    state = item.get("slack")
    if state is not None:
        target = state["target"]
        rows.append((f"{slot} slack target", "" if target is None else str(target)))
        rows.append((f"{slot} slack show", _SWITCH[bool(state["show"])]))
        rows.append((f"{slot} slack change", _SWITCH[bool(state["change"])]))
        if target is not None:
            rows.append((f"{slot} slack name", state["name"]))
            rows.append((f"{slot} slack day", str(state["day"])))
            rows.append((f"{slot} slack refusal", state["refusal"]))
            for n, (kind, count) in enumerate(state["notes"], start=1):
                rows.append((f"{slot} slack note {n}", f"{kind} {count}"))
    return rows


def _four(ident: object) -> tuple[Cell, Cell, Cell, Cell]:
    parts = [str(x) for x in ident] if isinstance(ident, list) else []
    parts = [*parts, "", "", "", ""][:4]
    return parts[0], parts[1], parts[2], parts[3]


def _rows_table(title: str, rows: Sequence[Sequence[Any]]) -> Table:
    """A list's rows at their Excel row numbers: row 1 is the header the sheet carried (or
    blank), every row after it in its own place, the gaps left blank — so the sheet reads back
    through the parser with the same row numbers, and drops as a list in its own right."""
    by_number: dict[int, list[str]] = {int(n): [str(c) for c in cells] for n, cells in rows}
    last = max(by_number, default=1)
    width = max((len(c) for c in by_number.values()), default=5)
    width = max(width, 5)

    def padded(cells: Sequence[str]) -> tuple[str, ...]:
        return tuple(([*cells, *([""] * width)])[:width])

    header = padded(by_number.get(1, []))
    body: tuple[tuple[Cell, ...], ...] = tuple(
        padded(by_number.get(n, [])) for n in range(2, last + 1)
    )
    return Table(title, header, body)


def _settings_of(sheets: Mapping[str, Sequence[tuple[int, Sequence[str]]]]) -> dict[str, str]:
    """An export workbook's settings sheet as ``{setting: value}``, or :class:`PayloadError` when
    the workbook carries none."""
    settings_rows = sheets.get(SETTINGS_SHEET)
    if settings_rows is None:
        raise PayloadError("the workbook carries no LODESTAR settings sheet")
    settings: dict[str, str] = {}
    for _n, cells in settings_rows:
        if len(cells) >= 2 and cells[0] and cells[0] != "Setting":
            settings[cells[0]] = cells[1]
    return settings


def _lines(
    sheets: Mapping[str, Sequence[tuple[int, Sequence[str]]]], name: str, width: int
) -> list[list[str]]:
    """The lines under a restore sheet's header, each padded to ``width`` (or as wide as it is)."""
    return [
        [*cells, *[""] * (width - len(cells))]
        for n, cells in _sheet_rows(sheets.get(name, ()))
        if n != 1
    ]


def _entries_from_sheets(
    sheets: Mapping[str, Sequence[tuple[int, Sequence[str]]]],
) -> dict[str, dict[str, list[Any]]]:
    """The three sheets of LODESTAR 2.9 back to the record's entries, ``{key: {list: entries}}``,
    each sheet read once: consecutive lines of one row and Unique ID in :data:`PIECES_SHEET` are
    one task's pieces. Every cell as it is — the positional reader judges it."""
    pieces: dict[str, list[list[Any]]] = {}
    for name, row, uid, _nth, start, finish, *_more in _lines(sheets, PIECES_SHEET, 6):
        tasks = pieces.setdefault(name, [])
        if not tasks or tasks[-1][:2] != [row, uid]:
            tasks.append([row, uid, []])
        tasks[-1][2].append([start, finish])
    parents: dict[str, list[list[Any]]] = {}
    for name, *entry in _lines(sheets, PARENTS_SHEET, 4):
        parents.setdefault(name, []).append(entry[:3])
    unread: dict[str, list[str]] = {}
    for name, uid, *_more in _lines(sheets, UNREAD_SHEET, 2):
        unread.setdefault(name, []).append(uid)
    return {"pieces": pieces, "parents": parents, "unread": unread}


def check_sheets(
    sheets: Mapping[str, Sequence[tuple[int, Sequence[str]]]], rec: Mapping[str, Any]
) -> None:
    """Refuse — by name — an export workbook whose :data:`PIECES_SHEET`, :data:`PARENTS_SHEET`
    or :data:`UNREAD_SHEET` is not the one LODESTAR wrote: a line naming no list of the record, a
    split task's lines not numbered 1 to N in order (one deleted, doubled or moved), or another
    number of tasks than the settings sheet counts (a task's lines deleted whole). A stop lost in
    silence would come back as a solid bar. Asked by the restore alone, after
    :func:`check_format`: a list slot only recognises an export (:func:`payload_from_sheets`
    refuses none of this)."""
    settings = _settings_of(sheets)
    lists = dict(_lists_of(rec))
    for sheet, key, setting in (
        (PIECES_SHEET, "pieces", SPLIT_SETTING),
        (PARENTS_SHEET, "parents", PARENTS_SETTING),
        (UNREAD_SHEET, "unread", UNREAD_SETTING),
    ):
        if any(cells[0] not in lists for cells in _lines(sheets, sheet, 1)):
            raise PayloadError(f"a line of the workbook's “{sheet}” sheet names no list of it")
        for slot, item in lists.items():
            found = len(item.get(key, ()))
            if settings.get(f"{slot} {setting}", "0") != str(found):
                raise PayloadError(
                    f"the workbook's “{sheet}” sheet does not hold the {setting} its settings "
                    f"count for the record's {slot} schedule"
                )
    lines = _lines(sheets, PIECES_SHEET, 6)
    numbers = [cells[3] for cells in lines]
    wanted = [
        f"{n} of {len(runs)}"
        for slot in dict.fromkeys(cells[0] for cells in lines)
        for _row, _uid, runs in lists[slot]["pieces"]
        for n in range(1, len(runs) + 1)
    ]
    if numbers != wanted:
        raise PayloadError(
            f"the pieces in the workbook's “{PIECES_SHEET}” sheet are not numbered as Marco "
            "writes them — a line was deleted, added or moved"
        )


def payload_from_sheets(
    sheets: Mapping[str, Sequence[tuple[int, Sequence[str]]]],
) -> dict[str, Any]:
    """The record back out of an export workbook's sheets (``read_xlsx_numbered``'s shape), or
    :class:`PayloadError` when the workbook carries no settings sheet (a plain list, then).

    TOLERANT: a list slot recognises an export by this (it reads only two columns), so it refuses
    nothing a restore can refuse by name later. The format cell is read with ``float()``: no finite
    number names no format; a whole one is an ``int`` ("4.0" is 4); any other finite one is passed
    on as it is, for :func:`check_format` to refuse by its sentence (G45 b). A schedule's list
    (format 4) is turned back into its record's shapes where its text is well formed and passed on
    as text where it is not — the positional reader refuses that by name."""
    settings = _settings_of(sheets)
    try:
        number = float(settings.get("format", ""))
    except ValueError as exc:
        raise PayloadError("the settings sheet names no record format") from exc
    if not math.isfinite(number):
        raise PayloadError("the settings sheet names no record format")
    fmt: int | float = int(number) if number.is_integer() else number
    page = settings.get("page", "")
    if page not in PAGES:
        raise PayloadError("the settings sheet names no page")
    window_text = settings.get("window", "")
    window = window_text.split(" to ", 1) if " to " in window_text else None
    entries = _entries_from_sheets(sheets)
    lists: dict[str, Any] = {}
    for slot, sheet_name in LIST_SHEETS.items():
        if sheet_name not in sheets:
            continue
        lists[slot] = {
            "source": settings.get(f"{slot} source", "list.xlsx"),
            "sheet": settings.get(f"{slot} sheet", "Sheet1"),
            "layout": settings.get(f"{slot} layout") or None,
            "rows": _sheet_rows(sheets[sheet_name]),
        }
        if settings.get(f"{slot} derived"):
            lists[slot].update(_schedule_from_sheets(settings, sheets, slot))
        for key, by_list in entries.items():  # LODESTAR 2.9, only where it has one
            if slot in by_list:
                lists[slot][key] = by_list[slot]
    links: list[dict[str, Any]] = []
    for _n, cells in sheets.get(LINKS_SHEET, ()):
        c = list(cells) + [""] * 13
        if not c[0] or c[0] == "From key":
            continue
        links.append(
            {
                "pred": c[0],
                "pred_ident": [x for x in c[1:5]] if any(c[1:5]) else [],
                "succ": c[5],
                "succ_ident": [x for x in c[6:10]] if any(c[6:10]) else [],
                "kind": c[10],
                "pred_label": c[11],
                "succ_label": c[12],
            }
        )
    risks: dict[str, Any] | None = None
    if RISKS_SHEET in sheets:
        risks = {
            "source": settings.get("risks source", "risks.xlsx"),
            "sheet": settings.get("risks sheet", "Sheet1"),
            "rows": _sheet_rows(sheets[RISKS_SHEET]),
        }
    rec: dict[str, Any] = {
        "format": fmt,
        "program": settings.get("program", ""),
        "page": page,
        "title": settings.get("title", ""),
        "window": window,
        "today": settings.get("today") or None,
        "marking": settings.get("marking", "cui"),
        "lists": lists,
        "links": links,
        "risks": risks,
    }
    # LODESTAR 2.8 (format 6): passed on as written — :func:`check_format` judges them
    if "base format" in settings:
        rec["base"] = _number_of(settings["base format"])
    if HAND_SHEET in sheets or HAND_MARK_SETTING in settings:
        rec["manual"] = [_hand_entry(cells) for _n, cells in sheets.get(HAND_SHEET, [])[1:]]
        rec["manual_mark"] = {"on": True, "off": False}.get(settings.get(HAND_MARK_SETTING, ""))
    for key, what in (("colours", "colour"), ("backgrounds", "background")):  # (format 7's)
        lanes = _labelled_series(settings, "swimlane", what, " lane")
        named = _labelled_series(settings, "swimlane", what, "")
        if lanes or named:
            rec[key] = (
                [[lane, chosen] for lane, chosen in zip(lanes, named, strict=True)]
                if len(lanes) == len(named)
                else [None]
            )
    if PUSH_SETTING in settings:
        rec["push"] = _switch_of(settings[PUSH_SETTING])
    if fmt == VIEW_FORMAT or any(label in settings for label in VIEW_SETTINGS):  # (format 9's)
        rec.update(_view_from_sheet(settings))
    return {ROOT: rec}


#: What the four timescale lines of a format 9 say of a slide whose timeline is the usual one.
_NO_TIMESCALE: dict[str, Any] = {"rows": [], "years": "calendar"}


def _view_from_sheet(settings: Mapping[str, str]) -> dict[str, Any]:
    """The five lines of a format 9 (:data:`VIEW_SETTINGS`) as the record's entries: nothing for
    the usual timeline and nothing for a % complete that is shown, as the record writes them; a
    line that is gone is passed on as ``None`` and any other text as it is, refused by name."""
    out: dict[str, Any] = {}
    scale = _timescale_from_sheet(settings)
    if scale != _NO_TIMESCALE:
        out["timescale"] = scale
    text = settings.get(PERCENT_SETTING)
    if text != PERCENT_WORDS[True]:
        out["percent"] = False if text == PERCENT_WORDS[False] else text
    return out


def _timescale_from_sheet(settings: Mapping[str, str]) -> dict[str, Any]:
    """The four timescale lines of the settings sheet as the record's entry: the rows up to the
    last one shown, a line that is gone as ``None`` and any other text as it is — judged, and
    refused by name, by :func:`timescale_of`."""
    rows: list[Any] = []
    for label in ROW_SETTINGS:
        text = settings.get(label)
        row = read_row(text) if text is not None else None
        rows.append(text if row is None else list(row))
    while rows and rows[-1] == NO_ROW:
        rows.pop()
    return {"rows": rows, "years": settings.get(YEARS_SETTING)}


def _hand_entry(cells: Sequence[str]) -> Any:
    """One row of :data:`HAND_SHEET` as the record's entry — passed on as written, judged by
    :func:`hand_of`: a row that is not seven cells is ``None`` (refused by name)."""
    row = list(cells) + [""] * (len(HAND_HEADERS) - len(cells))
    if len(row) != len(HAND_HEADERS):
        return None
    key, lane, name, shape, start, finish, manual = row
    return {
        "key": key,
        "lane": lane,
        "name": name,
        "shape": shape,
        "start": start,
        "finish": finish,
        "manual": manual == "yes",
    }


def _number_of(text: str) -> Any:
    """A settings cell's number as :func:`payload_from_sheets` reads the format: a whole one as
    an ``int``, any other finite one as a ``float``, else the text as it is (refused later)."""
    try:
        number = float(text)
    except ValueError:
        return text
    if not math.isfinite(number):
        return text
    return int(number) if number.is_integer() else number


def _schedule_from_sheets(
    settings: Mapping[str, str],
    sheets: Mapping[str, Sequence[tuple[int, Sequence[str]]]],
    slot: str,
) -> dict[str, Any]:
    """A schedule's list's format-4 keys from its labelled settings rows and its values sheet
    (:func:`_schedule_settings` wrote them), as the record holds them. Tolerant: what is not well
    formed is passed on as the text it is (a gap in a numbered series as ``None``) and the
    positional reader refuses it by name."""
    keys = _labelled_series(settings, slot, "extra", " key")
    labels = _labelled_series(settings, slot, "extra", " label")
    extras: list[Any] = (
        [
            [key, label] if key is not None and label is not None else None
            for key, label in zip(keys, labels, strict=True)
        ]
        if len(keys) == len(labels)
        else [None]
    )
    left_out = _labelled_series(settings, slot, "left out", "")
    out: dict[str, Any] = {
        "derived": settings.get(f"{slot} derived", ""),
        "lane": settings.get(f"{slot} lane", ""),
        "include": settings.get(f"{slot} include", ""),
        "extras": extras,
        "left_out": [_split(entry, r"(0|[1-9][0-9]{0,17}) (\S+)", 1) for entry in left_out],
        "values": [
            list(cells)
            for n, cells in _sheet_rows(sheets.get(SCHEDULE_SHEETS[slot], ()))
            if n != 1  # row 1 is the sheet's header, never a value
        ],
    }
    if f"{slot} status date" in settings:
        out["status_date"] = settings[f"{slot} status date"]
    if f"{slot} ordinal" in settings:
        ordinal = settings[f"{slot} ordinal"]
        out["ordinal"] = int(ordinal) if _INT.fullmatch(ordinal) else ordinal
    if any(f"{slot} slack {what}" in settings for what in ("target", "show", "change")):
        target_text = settings.get(f"{slot} slack target", "")
        target: Any = (
            None
            if target_text == ""
            else int(target_text)
            if _INT.fullmatch(target_text)
            else target_text
        )
        state: dict[str, Any] = {
            "target": target,
            "show": _switch_of(settings.get(f"{slot} slack show", "")),
            "change": _switch_of(settings.get(f"{slot} slack change", "")),
        }
        notes = [
            _split(text, r"(\S+) (0|[1-9][0-9]{0,17})", 2)
            for text in _labelled_series(settings, slot, "slack note", "")
        ]
        if target is not None:
            day = settings.get(f"{slot} slack day", "")
            state["name"] = settings.get(f"{slot} slack name", "")
            state["day"] = int(day) if _INT.fullmatch(day) else day
            state["refusal"] = settings.get(f"{slot} slack refusal", "")
            state["notes"] = notes
        else:
            # rows the writer never writes for a slot with no target: passed on to be refused
            for key in ("name", "day", "refusal"):
                if f"{slot} slack {key}" in settings:
                    state[key] = settings[f"{slot} slack {key}"]
            if notes:
                state["notes"] = notes
        out["slack"] = state
    return out


def _labelled_series(
    settings: Mapping[str, str], slot: str, what: str, tail: str
) -> list[str | None]:
    """The values under ``"{slot} {what} 1{tail}"``, ``… 2{tail}``, … in order. A series that is
    not 1 to N — a row deleted, or a number made up — gives a ``None`` for the reader to refuse."""
    pattern = re.compile(
        rf"{re.escape(slot)} {re.escape(what)} ([1-9][0-9]{{0,5}}){re.escape(tail)}"
    )
    found: dict[int, str] = {}
    for label, value in settings.items():
        matched = pattern.fullmatch(label)
        if matched:
            found[int(matched.group(1))] = value
    if set(found) != set(range(1, len(found) + 1)):
        return [None]
    return [found[n] for n in range(1, len(found) + 1)]


def _split(text: str | None, pattern: str, number_at: int) -> Any:
    """``"809 lane"`` → ``[809, "lane"]`` (``number_at`` the group holding the number); anything
    else is passed on as it is."""
    matched = re.fullmatch(pattern, text) if text is not None else None
    if not matched:
        return text
    parts: list[Any] = [matched.group(1), matched.group(2)]
    parts[number_at - 1] = int(parts[number_at - 1])
    return parts


def _switch_of(text: str) -> Any:
    """``"on"`` / ``"off"`` → ``True`` / ``False``; anything else is passed on as it is."""
    return {"on": True, "off": False}.get(text, text)


def _sheet_rows(numbered: Sequence[tuple[int, Sequence[str]]]) -> list[list[Any]]:
    """A restore sheet's rows back to ``(row number, cells)`` — a row the writer left blank is
    dropped (the parser's own reading leaves a blank row out too), trailing blanks trimmed."""
    out: list[list[Any]] = []
    for n, cells in numbered:
        trimmed = list(cells)
        while trimmed and not trimmed[-1]:
            trimmed.pop()
        if trimmed:
            out.append([int(n), trimmed])
    return out


# ── restoring ─────────────────────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class Restored:
    """What a restore put on the session: the page it belongs to and one sentence about it."""

    page: str
    message: str
    counts: dict[str, int]


def restore_payload(
    st: Any,
    payload: Mapping[str, Any],
    *,
    risks_reader: Any = None,
    schedule_sentences: ScheduleSentences | None = None,
    merge_parts: MergeParts | None = None,
) -> Restored:
    """Put the record's slide on session ``st`` — the lists through the parser, the settings as
    they were, the links re-bound, the risk register through ``risks_reader(sheets, source)``
    when the record carries one (``None``: the register is left as it is). A list derived from a
    schedule is rebuilt by the positional reader instead (:func:`schedule_from_record`), its
    sentences by ``schedule_sentences`` — :class:`PayloadError` when the caller hands none, or
    when the record is one no export writes. Everything that can refuse — every list, the links,
    the data date, the risk register — is read and judged before the session is touched, so a
    refusal leaves it as it was, marking included (E-14-F1). The record's marking may RAISE the
    session's, never lower it (R-105), and one the reader cannot read — absent included — is CUI
    (R-98, R-103); the sentence says which. The caller logs the step and clears the one-shot
    messages; this only writes the state.

    A format-5 record — a Timeline of SEVERAL schedules (LODESTAR 2.7, item 9) — rebuilds each
    schedule as a format-4 list is rebuilt (no schedule held: each needs its file again) and the
    parts and their merged document through ``merge_parts`` (``web.lodestar_schedule.assemble``,
    which this module may not import); with none such a record is refused by name. The session
    keeps the parts in ``onepager_parts`` where it has that attribute; any other Timeline record
    empties it."""
    rec = payload[ROOT]
    page = str(rec["page"])
    compare = page == "compare"
    _check_pieces(rec)  # asked here too: not every caller came through :func:`check_format`
    lists = {
        slot: schedule_from_record(item, str(slot), page, schedule_sentences)
        if item.get("derived")
        else list_from_record(item)
        for slot, item in rec["lists"].items()
    }
    parts: Any = ()
    merged: OnePagerDoc | None = None
    if base_format(rec) == PARTS_FORMAT:
        if merge_parts is None:
            raise PayloadError(
                "the record holds a Timeline drawn from several schedules, which this page "
                "cannot restore"
            )
        try:
            parts, merged = merge_parts(
                [(_ordinal(rec["lists"][slot]), lists[slot]) for slot in lists]
            )
        except ValueError as exc:
            raise PayloadError(str(exc)) from exc
    states = {
        (d.slack.target, d.slack.show_slack, d.slack.show_change)
        for d in lists.values()
        if d.slack is not None
    }
    if len(states) > 1:
        raise PayloadError("the record's two copies of the driving-slack state differ")
    counts = {"items": 0, "links": 0, "risks": 0, "not_drawn": 0}
    window = _window(rec.get("window"))
    title = str(rec.get("title") or "")[:120]
    # EVERYTHING that can refuse is read and judged here, BEFORE the session is touched (E-14-F1:
    # a data date that is no date raised after the lists were on the session and before the
    # record's marking was applied — a CUI list then drawn under Unclassified strips, no log step)
    doc = lists.get("current") if compare else merged or lists.get("list")
    # the items added by hand (LODESTAR 2.8, item 8): judged here — a deck's alt text reaches
    # this door without :func:`check_format` — and drawn after the list's, so a link to one finds it
    hand, hand_mark = hand_of(rec) if is_extended(rec) else ((), None)
    if hand and not hasattr(st, "onepager_manual"):
        raise PayloadError("the record holds items added by hand, which this page cannot restore")
    drawn = doc if compare else with_hand(doc, hand)
    idents = list_idents(drawn) if drawn is not None else {}
    labels = list_labels(drawn) if drawn is not None else {}
    # a Timeline of several schedules keys its items by part (``web.lodestar_schedule.part_key``):
    # its links' keys are the merged document's own, and no list of it had a 2.1 slide
    aliases = {} if merged is not None else list_aliases(doc)
    links = links_from_record(rec.get("links") or [], idents, labels, aliases)
    today = rec.get("today")
    data_date: dt.date | None = None
    if isinstance(today, str) and today:
        # the SHAPE first, on every interpreter (R-94): from 3.11 fromisoformat also reads
        # "20250207" and "2025-W06-5" (measured on 3.13), 3.10's does not — one record, one answer
        data_date = _iso(today)
        if data_date is None:
            raise PayloadError(DATA_DATE_REFUSED)
        if not can_draw(data_date):
            raise PayloadError(DATA_DATE_UNDRAWN)
    marking = rec.get("marking")
    # the swimlane colours (LODESTAR 2.8, format 6): judged here — a deck's alt text reaches this
    # door without :func:`check_format` — and a record of another format carries none
    colours = colours_of(rec) if is_extended(rec) else {}
    # ...and the backgrounds and Compare's "Pushed by / Why" switch (LODESTAR 2.8.1, format 7)
    grounds = grounds_of(rec) if is_extended(rec) else {}
    push = push_of(rec) if is_extended(rec) else False
    # ...and the rows chosen for its timeline and its % complete (LODESTAR 2.10, format 9)
    scale = timescale_of(rec) if is_extended(rec) else None
    percent = percent_of(rec) if is_extended(rec) else True
    if may_hold_options(rec):
        # a deck's Title makes a 7 or a 9 too: held to the record's own two rules of one (F6)
        _check_carries(rec, int(rec["format"]))
        _check_push_pair(rec)
    risks = rec.get("risks")
    read_risks = bool(risks) and risks_reader is not None
    register: Any = None
    if read_risks:
        try:
            register = risks_reader(
                {str(risks.get("sheet") or "Sheet1"): _numbered(risks["rows"])},
                str(risks.get("source") or "risks.xlsx")[:120],
            )
        except OverflowError as exc:  # a figure past any float (the reader's own limit)
            raise PayloadError(RISKS_REFUSED) from exc
    # from here on nothing raises: the session takes the whole record
    if compare:
        st.onepager_prior = lists.get("prior")
        st.onepager_current = doc
        st.onepager_compare_title = title
        st.onepager_compare_window = window
        st.onepager_compare_links = links
        counts["items"] = sum(len(d.items) for d in lists.values())
    else:
        st.onepager = doc
        if hasattr(st, "onepager_parts"):  # LODESTAR's session: the schedules it draws from
            st.onepager_parts = parts
        st.onepager_title = title
        st.onepager_window = window
        st.onepager_links = links
        if hasattr(st, "onepager_manual"):  # LODESTAR's session: the items added by hand
            st.onepager_manual = hand
            if hand_mark is not None:
                st.onepager_manual_mark = hand_mark
        counts["items"] = len(drawn.items) if drawn is not None else 0
    counts["links"] = len(links)
    counts["not_drawn"] = sum(1 for ln in links if ln.pred not in idents or ln.succ not in idents)
    st.onepager_today = data_date
    applied = [f"data date {today}" if st.onepager_today else "the computer's date"]
    # DD W8 (R-84 (3), R-88 L4): nothing typed in the export and a document of the session carries
    # a status date -> each page starts at its own; the sentence says so instead of "the computer's
    # date". Every slot read with getattr: lane S's tests restore onto MINIMAL sessions (F-7).
    held = [getattr(st, a, None) for a in ("onepager", "onepager_prior", "onepager_current")]
    status_said = st.onepager_today is None and any(
        getattr(d, "status_date", None) is not None for d in held if d is not None
    )
    landed = (
        getattr(st, f"onepager_{status_slot(st.onepager_prior, st.onepager_current)}", None)
        if compare
        else getattr(st, "onepager", None)
    )  # the document whose status date this page draws (Compare: the later, LODESTAR 2.6)
    landed_sd = getattr(landed, "status_date", None)
    if status_said:
        applied = []  # the marking's part (lane S) is appended below, as it always is
    # THE RECORD'S MARKING — one rule, every door (the workbook, the PowerPoint's record, a deck's
    # alt text, the PDF's record all reach it here). Only the exact word ``unclassified`` reads as
    # Unclassified: a marking that is ABSENT, padded, re-cased or anything else is one the reader
    # cannot read, so CUI — LAW 1's safe direction (LS-V1-F1 / R-98, LS-V2-F1 / R-103). And a FILE
    # may RAISE the session's marking, never LOWER it (the operator, R-105): an Unclassified file
    # restored into a CUI session leaves it CUI and says so; only the analyst's switch lowers it.
    file_unclassified = marking == "unclassified"
    kept_cui = file_unclassified and not getattr(st, "unclassified", False)
    if not kept_cui:
        st.unclassified = file_unclassified
        applied.append(f"marking {'Unclassified' if file_unclassified else 'CUI'}")
    if read_risks:
        st.onepager_risks = register
        counts["risks"] = len(register.risks)
    elif risks is None:
        st.onepager_risks = None
    lanes = page_lanes(
        [*lists.values(), with_hand(None, hand)], getattr(st, "onepager_risks", None)
    )
    colour_said = _restore_choices(
        st, "onepager_lane_colours", lanes, colours, COLOURS_RESTORED, COLOURS_DEFAULT
    )
    ground_said = _restore_choices(
        st, "onepager_lane_grounds", lanes, grounds, GROUNDS_RESTORED, GROUNDS_DEFAULT
    )
    push_said = _restore_push(st, push) if compare else ""
    scale_said = _restore_timescale(st, page, scale)
    percent_said = _restore_percent(st, page, percent)
    hand_said = HAND_RESTORED.format(n=len(hand)) if hand else ""
    what = ", ".join(
        f"{counts[k]} {w}"
        for k, w in (("items", "item(s)"), ("links", "logic link(s)"), ("risks", "risk(s)"))
        if counts[k] or k == "items"
    )
    sources = " and ".join(d.source for d in lists.values()) or "the export"
    tail = (
        f" {counts['not_drawn']} link(s) name an item not in the list and are kept, not drawn."
        if counts["not_drawn"]
        else ""
    )
    # the record's data date and marking now stand on BOTH pages — said, never silent; a marking
    # the file could not lower is said too (R-105)
    joined = " and ".join(applied)
    said = f" {joined[0].upper()}{joined[1:]} applied to both pages." if applied else ""
    if status_said:
        this = landed_sd.isoformat() if landed_sd is not None else "the computer's date"
        # default words, the operator's to change (E8, R-189): the rule first, this page's date last
        said = (
            " No data date was set in the export: each page draws its schedule's status date, "
            f"or the computer's date when its schedule has none (this page: {this})." + said
        )
    words = getattr(getattr(st, "program", None), "kept_cui", "") or KEPT_CUI
    kept = f" {words}" if kept_cui else ""
    return Restored(
        page,
        f"Restored the {page.capitalize()} slide from {sources}: {what}.{said}{kept}{tail}"
        + hand_said
        + colour_said
        + ground_said
        + push_said
        + scale_said
        + percent_said,
        counts,
    )


#: What a restore says of the items added by hand (LODESTAR 2.8, item 8) — default words.
HAND_RESTORED = " Added by hand: {n} item(s), each marked so."
#: What a restore says of the swimlane colours (LODESTAR 2.8, item 11) — default words, the
#: operator's to change. Nothing of the file is in them but a count.
COLOURS_RESTORED = " The file's bar and milestone colours were applied ({n})."
COLOURS_DEFAULT = (
    " This slide's bars and milestones are back to their default colours: the file chose none for "
    "them."
)
#: ...of the swimlane backgrounds and of Compare's "Pushed by / Why" (LODESTAR 2.8.1), the same way.
GROUNDS_RESTORED = " The file's swimlane background colours were applied ({n})."
GROUNDS_DEFAULT = (
    " This slide's swimlane backgrounds are back to the light tint of their bar colour: the file "
    "chose no background colour for them."
)
PUSH_ON = " “Pushed by / Why” is on, as in the file: load both schedules again to see it."
PUSH_OFF = " “Pushed by / Why” is off, as in the file."
#: ...and of the timeline's rows (LODESTAR 2.10), by the slide they are on.
SCALE_RESTORED = " The file's timescale was applied to the {slide} slide."
SCALE_DEFAULT = (
    " The {slide} slide is back to the usual timeline, years over months: the file chose no "
    "timescale for it."
)
#: ...and of its % complete (LODESTAR 2.10), by the slide it is on.
PERCENT_HIDDEN = " The {slide} slide hides the % complete, as in the file."
PERCENT_SHOWN = " The {slide} slide shows the % complete again: the file does not hide it."


def _restore_choices(
    st: Any,
    attr: str,
    lanes: Collection[str],
    chosen: Mapping[str, Any],
    applied: str,
    default: str,
) -> str:
    """Put the record's per-swimlane choices on the session — ``attr`` the colours (LODESTAR 2.8,
    item 11) or the backgrounds (2.8.1): the slide comes back as it was exported: every swimlane
    of the restored page (``lanes``, its keys) takes the record's choice, or none (its default)
    where the record has none; a choice for a swimlane of the OTHER page is kept. A session
    without the setting is left as it is. Returns what the restore says of it: ``applied`` with
    the count, ``default`` where a choice was undone, ``""`` when nothing changed — a record with
    no choice restored into a session that has none says nothing, as before format 6."""
    if not hasattr(st, attr):
        return ""
    before = dict(getattr(st, attr) or ())
    after = {k: v for k, v in before.items() if k not in lanes and k not in chosen}
    after.update(chosen)
    setattr(st, attr, tuple(sorted(after.items())))
    if chosen:
        return applied.format(n=len(chosen))
    return default if after != before else ""


def _restore_push(st: Any, push: bool) -> str:
    """Put a Compare record's "Pushed by / Why" switch on the session (LODESTAR 2.8.1): what its
    file says, absent being off. Returns what the restore says of it — on, that both schedules are
    needed again (the record carries the switch, never the traced answer); off, only where the
    session had it on."""
    if not hasattr(st, "onepager_compare_push"):
        return ""
    before, st.onepager_compare_push = bool(st.onepager_compare_push), push
    return PUSH_ON if push else PUSH_OFF if before else ""


def _restore_timescale(st: Any, page: str, chosen: Timescale | None) -> str:
    """Put a record's timeline rows on ITS OWN slide (LODESTAR 2.10, R-A195-4): what its file
    chose, else the usual timeline; the other slide keeps its own. Returns what the restore says
    of it: that the file's were applied, or, only where that undid a choice, that the usual
    timeline is back."""
    attr = "onepager_compare_timescale" if page == "compare" else "onepager_timescale"
    if not hasattr(st, attr):
        return ""
    before = getattr(st, attr)
    setattr(st, attr, chosen)
    said = SCALE_RESTORED if chosen is not None else SCALE_DEFAULT if before is not None else ""
    return said.format(slide=page.capitalize())


def _restore_percent(st: Any, page: str, shown: bool) -> str:
    """Put a record's switch of the % complete on ITS OWN slide (LODESTAR 2.10, R-A195-19), absent
    being shown; the other slide keeps its own. Returns what the restore says of it: hidden, or,
    only where that undid the session's own, shown again."""
    attr = "onepager_compare_percent" if page == "compare" else "onepager_percent"
    if not hasattr(st, attr):
        return ""
    before = bool(getattr(st, attr))
    setattr(st, attr, shown)
    said = PERCENT_HIDDEN if not shown else "" if before else PERCENT_SHOWN
    return said.format(slide=page.capitalize())


def _ordinal(item: Mapping[str, Any]) -> int:
    """A format-5 list's ``ordinal`` — ``0``, which no part carries, when it is not a whole
    number (``merge_parts`` refuses it by name)."""
    ordinal = item.get("ordinal")
    return ordinal if isinstance(ordinal, int) and not isinstance(ordinal, bool) else 0


def _window(value: object) -> tuple[dt.date, dt.date] | None:
    """A record's window — both dates by the SHAPE yyyy-mm-dd first (:func:`_iso`, R-94), on every
    interpreter; a window that is not two such dates in order, or holds a date no slide can draw
    (R-110 N3), is not taken (all dates shown)."""
    if not isinstance(value, list) or len(value) != 2:
        return None
    a, b = _iso(str(value[0])), _iso(str(value[1]))
    if a is None or b is None or not (can_draw(a) and can_draw(b)):  # R-110 N3: not taken, as R-96
        return None
    return (a, b) if a <= b else None
