"""Primavera P6 XER importer → the M2 domain model.

Parses a P6 ``.xer`` export into a frozen, UniqueID-keyed
:class:`~schedule_forensics.model.schedule.Schedule`. XER is a tab-delimited text
format: a ``%T`` line names a table, the following ``%F`` line names its columns,
each ``%R`` line is a data row (zipped positionally to the column names), and ``%E``
ends the file. Fields are read **by name**, never by position, so column reordering
is harmless. Only the standard library is used (the CUI egress guard stays green).

**UniqueID is the sole identity — and it must survive re-import.** P6's ``task_id``
is an internal database row id: re-importing or copying a project between monthly
submittals renumbers it, which silently broke every cross-version UniqueID join
(CEI read 0.00 forever, diffs saw all-added/all-removed). The stable operator-facing
identity is the **Activity ID** (``task_code``), so when every in-scope task carries
a unique ``task_code`` the model ``unique_id`` is ``CRC32(task_code)`` (31-bit) —
deterministic, so the same activity gets the same UniqueID in every export
(ADR-0185). The remap is all-or-nothing: any missing/duplicate code or hash
collision falls the WHOLE file back to raw ``task_id`` (never mixed keying). Logic
(``TASKPRED``) and assignments (``TASKRSRC``) reference tasks by raw ``task_id`` in
the file and are translated through the same map. Links the selected project cannot
resolve — dangling endpoints (filtered/partial exports), cross-project rows,
self-references, duplicates — are valid real-world P6 states and are dropped with a
count logged (the same tolerance classes as the MSPDI importer; ALAP and dateless
date-constraints likewise normalize to ASAP).

``TASKRSRC`` quantities drive the ``CP_Units`` percent complete (actual ÷ at-completion
units); ``TASKRSRC`` assignment costs + ``PROJCOST`` expenses roll up into the per-task
cost fields (ADR-0029, the EVM basis); the project's ``CALENDAR`` row drives the
schedule calendar (work weekdays, per-day minutes, holidays — ADR-0028). Deferred
(ADR-0008): per-task calendars (the engine models one schedule-level calendar). The
parity-critical ingestion path is MSPDI (from ``.mpp`` via MPXJ, M4); XER is a
secondary native format.
"""

from __future__ import annotations

import datetime as dt
import logging
import os
import re
import zlib
from collections import Counter
from typing import NamedTuple

import pydantic

from schedule_forensics.importers._common import (
    DATE_REQUIRING_CONSTRAINTS,
    anchored_project_start,
    clamped_percent_or_none,
    dominant_day_minutes,
    excel_serial_to_date,
    hours_to_minutes,
    parse_percent,
    weekday_from_source,
    working_span_minutes,
)
from schedule_forensics.model import (
    Assignment,
    Calendar,
    ConstraintType,
    Relationship,
    RelationshipType,
    Resource,
    ResourceType,
    Schedule,
    Task,
)
from schedule_forensics.model.source_values import ImporterError, parse_datetime, parse_float

logger = logging.getLogger("schedule_forensics.importers.xer")

Row = dict[str, str]
Tables = dict[str, list[Row]]

#: XER ``TASK.cstr_type`` enum → model constraint. SOURCE-PENDING (ADR-0008):
#: re-confirm against the live P6 object model at M4/M9.
_CONSTRAINT_BY_XER: dict[str, ConstraintType] = {
    "CS_ALAP": ConstraintType.ALAP,
    "CS_MSO": ConstraintType.MSO,  # Start On
    "CS_MEO": ConstraintType.MFO,  # Finish On
    "CS_MSOA": ConstraintType.SNET,  # Start On or After
    "CS_MSOB": ConstraintType.SNLT,  # Start On or Before
    "CS_MEOA": ConstraintType.FNET,  # Finish On or After
    "CS_MEOB": ConstraintType.FNLT,  # Finish On or Before
    "CS_MANDSTART": ConstraintType.MSO,  # Mandatory Start (hard)
    "CS_MANDFIN": ConstraintType.MFO,  # Mandatory Finish (hard)
}

#: XER ``TASKPRED.pred_type`` enum → model link type.
_RELATIONSHIP_BY_XER: dict[str, RelationshipType] = {
    "PR_FS": RelationshipType.FS,
    "PR_SS": RelationshipType.SS,
    "PR_FF": RelationshipType.FF,
    "PR_SF": RelationshipType.SF,
}

#: XER ``RSRC.rsrc_type`` enum → model resource type.
_RESOURCE_BY_XER: dict[str, ResourceType] = {
    "RT_Labor": ResourceType.WORK,
    "RT_Equip": ResourceType.WORK,
    "RT_Mat": ResourceType.MATERIAL,
}

_MILESTONE_TYPES = frozenset({"TT_Mile", "TT_FinMile"})


def parse_xer(path: str | os.PathLike[str]) -> Schedule:
    """Parse a P6 ``.xer`` file at ``path`` into a :class:`Schedule`.

    The file name becomes ``Schedule.source_file`` for citations. Raises
    :class:`ImporterError` on any malformed input.
    """
    file_path = os.fspath(path)
    try:
        with open(file_path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        raise ImporterError(f"cannot read XER file: {exc}") from exc
    return parse_xer_text(decode_xer_bytes(data), source_file=os.path.basename(file_path))


#: Byte-order marks, UTF-32 before UTF-16: UTF-32-LE's mark BEGINS with UTF-16-LE's (ADR-0557).
_XER_BOMS: tuple[tuple[bytes, str], ...] = (
    (b"\xff\xfe\x00\x00", "utf-32-le"),
    (b"\x00\x00\xfe\xff", "utf-32-be"),
    (b"\xef\xbb\xbf", "utf-8"),
    (b"\xff\xfe", "utf-16-le"),
    (b"\xfe\xff", "utf-16-be"),
)
#: How an XER document begins: P6's export header line, or a bare table line.
_XER_HEADERS = ("ERMHDR", "%T")
#: The encodings whose ASCII carries NUL bytes. With no byte-order mark, only the header's NUL
#: pattern can name one of them, and each header names exactly one (ADR-0557).
_WIDE_CODECS = ("utf-16-le", "utf-16-be", "utf-32-le", "utf-32-be")
#: Where no byte-order mark can stand in decoded text: at its very start (the mark was doubled)
#: or right after a CR or LF (two marked files joined). There U+FEFF glued itself to the line's
#: tag, and a ``%T`` line's whole table vanished from an accepted file (ADR-0559).
_XER_MARK_STARTING_A_LINE = re.compile(r"(?:\A|(?<=[\r\n]))\ufeff")


def decode_xer_bytes(data: bytes) -> str:
    """Decode raw XER bytes, establishing the encoding from the bytes or refusing by name.

    An XER declares no encoding, so the bytes must establish it (ADR-0557):

    1. a byte-order mark names it (UTF-32 checked before UTF-16, whose mark is a prefix of
       UTF-32-LE's), and the text after the mark must decode strictly; a UTF-16 or UTF-32 mark
       whose ``ERMHDR`` or ``%T`` header is in a different wide layout is refused;
    2. with no mark, a NUL byte means the file is not 8-bit text: only its header -- ``ERMHDR``
       or ``%T`` in UTF-16-LE/BE or UTF-32-LE/BE -- names the encoding; anything else is refused,
       save a run of NUL padding at the very end of an 8-bit file, after its final ``%E`` record:
       that is outside the document, and only the bytes before it are decoded;
    3. with neither, strict UTF-8, then strict Windows-1252 -- the deliberate fallback for legacy
       Windows-ANSI P6 exports. The five bytes Windows-1252 leaves undefined are refused, never
       shown as a substitute character. That a non-UTF-8 file WAS written in Windows-1252 is an
       assumption the bytes cannot prove: another 8-bit code page reads as Windows-1252 text;
    4. whatever the route, decoded text holding U+0000 is refused -- once a trailing run of it
       after the final ``%E`` record is dropped as padding -- and so is a U+FEFF at the start of
       the text or of a line (:data:`_XER_MARK_STARTING_A_LINE`).

    Every refusal is an :class:`ImporterError` that names the cause and the file's own byte
    offset, the mark included. Shared by the file path and the web upload path, so the same file
    can never parse differently depending on how it entered the tool."""
    codec, start = _xer_encoding(data)
    if codec is None:
        # 8-bit text: any NUL byte here is end padding after the %E record (``_xer_encoding``
        # let nothing else through), so the bytes before the padding are the document.
        body = data.rstrip(b"\x00")
        try:
            text, codec = body.decode("utf-8"), "utf-8"
        except UnicodeDecodeError:
            text, codec = _decode_strict(body, "cp1252", 0), "cp1252"
    else:
        text = _without_end_padding(_decode_strict(data[start:], codec, start))
    nul = text.find("\x00")
    if nul >= 0:
        raise ImporterError(
            f"XER read as {codec.upper()} holds a NUL character (U+0000) at byte offset "
            f"{_byte_offset(text, nul, codec, start)}: that is not schedule text, so the file is "
            "refused rather than shown"
        )
    mark = _XER_MARK_STARTING_A_LINE.search(text)
    if mark is not None:
        raise ImporterError(
            f"XER read as {codec.upper()} has a byte-order mark (U+FEFF) starting a line at byte "
            f"offset {_byte_offset(text, mark.start(), codec, start)}: a doubled mark, or two "
            "files joined - refused rather than guessed"
        )
    return text


def _xer_encoding(data: bytes) -> tuple[str | None, int]:
    """The encoding the bytes themselves establish and the offset where the text starts.

    ``(None, 0)`` means 8-bit text: no byte-order mark, and no NUL byte outside a trailing run of
    padding after the final ``%E`` record. Raises :class:`ImporterError` when the bytes hold any
    other NUL but neither a mark nor the header names a wide encoding, and when a UTF-16 or
    UTF-32 mark is followed by a header in a different wide layout (ADR-0559)."""
    for bom, codec in _XER_BOMS:
        if data.startswith(bom):
            start = len(bom)
            if codec in _WIDE_CODECS and not _starts_with_header(data, start, codec):
                for other in _WIDE_CODECS:
                    if _starts_with_header(data, start, other):
                        raise ImporterError(
                            f"XER's byte-order mark says {codec.upper()} but its header at byte "
                            f"offset {start} is {other.upper()} - refused rather than guessed"
                        )
            return codec, start
    nul = data.find(b"\x00")
    if nul < 0:
        return None, 0
    for codec in _WIDE_CODECS:
        if _starts_with_header(data, 0, codec):
            return codec, 0
    if len(data.rstrip(b"\x00")) == nul and _ends_with_end_record(data[:nul]):
        return None, 0  # every NUL byte is padding after the %E record: outside the document
    raise ImporterError(
        f"XER encoding cannot be established: a NUL byte at offset {nul}, no byte-order mark, "
        "and no 'ERMHDR' or '%T' header in UTF-16 or UTF-32 - refused rather than guessed"
    )


def _decode_strict(data: bytes, codec: str, offset: int) -> str:
    """Decode ``data`` with no substitution; a byte the codec rejects refuses the file by name.

    ``offset`` is where ``data`` starts in the file (the byte-order mark's length), so the
    reported position is the file's own."""
    try:
        return data.decode(codec)
    except UnicodeDecodeError as exc:
        where = offset + exc.start
        if codec == "cp1252":
            raise ImporterError(
                f"XER is neither UTF-8 nor Windows-1252: byte 0x{data[exc.start]:02X} at offset "
                f"{where} is not a Windows-1252 character - refused rather than shown as a "
                "substitute"
            ) from exc
        raise ImporterError(
            f"XER is not valid {codec.upper()} at byte offset {where} ({exc.reason}) - refused "
            "rather than shown with substituted characters"
        ) from exc


def _starts_with_header(data: bytes, start: int, codec: str) -> bool:
    """Whether ``data`` holds an ``ERMHDR`` or ``%T`` header in ``codec`` at byte ``start``."""
    return any(data.startswith(header.encode(codec), start) for header in _XER_HEADERS)


def _ends_with_end_record(head: bytes) -> bool:
    """Whether ``head``, less any trailing CR and LF bytes, ends with a ``%E`` record line.

    Read on the bytes of an 8-bit file: CR, LF, TAB and ``%E`` are the same single bytes in UTF-8
    and in Windows-1252, and no byte of a multi-byte UTF-8 sequence is ASCII (ADR-0559). The test
    is the parser's own: a line whose first tab-separated token is ``%E`` ends the document."""
    body = head.rstrip(b"\r\n")
    last = body[max(body.rfind(b"\r"), body.rfind(b"\n")) + 1 :]
    return last.split(b"\t", 1)[0] == b"%E"


def _without_end_padding(text: str) -> str:
    """``text`` less a trailing run of U+0000 that follows its final ``%E`` record line.

    Such a run is padding outside the document -- the parser stops at ``%E`` -- so it is dropped,
    as the bytes of an 8-bit file's padding are (ADR-0559). Any other U+0000 is left in place
    for :func:`decode_xer_bytes` to refuse."""
    body = text.rstrip("\x00")
    if len(body) == len(text):
        return text
    rest = body.rstrip("\r\n")
    last = rest[max(rest.rfind("\r"), rest.rfind("\n")) + 1 :]
    return body if last.split("\t", 1)[0] == "%E" else text


def _byte_offset(text: str, index: int, codec: str, start: int) -> int:
    """The file's own byte offset of ``text[index]``: ``start`` (the mark's length) plus the
    bytes ``codec`` spends on the text before it -- never a character index (ADR-0559)."""
    return start + len(text[:index].encode(codec))


def parse_xer_text(text: str, *, source_file: str | None = None) -> Schedule:
    """Parse an XER document already held as a string.

    Raises :class:`ImporterError` if the document has no usable ``PROJECT``/
    ``TASK`` data or does not form a valid schedule.
    """
    tables = _parse_tables(text)

    projects = tables.get("PROJECT", [])
    all_tasks = tables.get("TASK", [])
    project = _select_project(projects, all_tasks)
    proj_id = _g(project, "proj_id")

    if len(projects) > 1 and proj_id is not None:
        task_rows = [t for t in all_tasks if _g(t, "proj_id") == proj_id]
    else:
        task_rows = all_tasks

    project_start = parse_datetime(_g(project, "plan_start_date"))
    if project_start is None:
        raise ImporterError("XER PROJECT is missing a usable plan_start_date")

    # ADR-0310 §5, same enforcement as the MSPDI path (shared helper so the two cannot drift).
    project_calendar = _parse_project_calendar(tables, project)  # ADR-0028
    project_start, anchor_note = anchored_project_start(
        project_start, project_calendar, source="XER"
    )
    if anchor_note:
        logger.warning("%s", anchor_note)

    wbs_short, wbs_parent = _wbs_index(tables.get("PROJWBS", []))
    # the data date anchors which RSRCRATE availability row is "in effect" (fallback: the
    # project start) — hoisted here so resources and the Schedule share one parse.
    status_date = parse_datetime(_g(project, "last_recalc_date"))
    resources = _parse_resources(
        tables.get("RSRC", []), tables.get("RSRCRATE", []), status_date or project_start
    )
    resource_name_by_id = {r.unique_id: r.name for r in resources}
    uids_by_task, names_by_task = _parse_assignments(
        tables.get("TASKRSRC", []), resource_name_by_id
    )
    work_resource_ids = {r.unique_id for r in resources if r.type is ResourceType.WORK}
    assignments_by_task = _parse_assignment_objects(tables.get("TASKRSRC", []), work_resource_ids)
    units_pct_by_task = _units_percent_by_task(tables.get("TASKRSRC", []))
    costs_by_task = _costs_by_task(tables.get("TASKRSRC", []), tables.get("PROJCOST", []))

    uid_map = _stable_uid_map(task_rows)  # ADR-0185: Activity-ID identity, all-or-nothing
    tasks = [
        _parse_task(
            row,
            wbs_short,
            wbs_parent,
            uids_by_task,
            names_by_task,
            units_pct_by_task,
            costs_by_task,
            uid_map,
            assignments_by_task,
        )
        for row in task_rows
    ]
    # the cross-project id universe is built tolerantly: a non-integer task_id in a
    # non-selected/partial-export row must not sink the file (audit H3). In-scope rows were
    # already validated loudly by `_parse_task` above. TASKPRED endpoints are raw task_ids,
    # so scope membership is checked on raw ids and translated through `uid_map` at the end.
    all_task_ids = {i for t in all_tasks if (i := _drop_int(t, "task_id")) is not None}
    in_scope_ids = {i for t in task_rows if (i := _drop_int(t, "task_id")) is not None}
    relationships = _parse_relationships(
        tables.get("TASKPRED", []), all_task_ids, in_scope_ids, uid_map
    )

    # XER has no exact document Title; the closest real analogue is the P6 project NAME — the
    # selected project's root ``PROJWBS`` row's ``wbs_name`` — which survives the per-update
    # copy workflow. ``proj_short_name`` is P6's Project ID: unique per EPS, so every monthly
    # copy carries a NEW one, and grouping loose versions by it shattered one real project into
    # N one-version populations (every cross-version view then read "needs two versions of the
    # active project" — operator 2026-08-20). The short name stays the fallback identity when
    # the export carries no usable root, and ``name`` keeps its historical short-name-first
    # derivation so display strings are unchanged either way.
    # XER/P6 also carries no company-equivalent header field (no MPP-style Company), so
    # ``Schedule.company`` stays None for XER imports — documented, never guessed (ADR-0260).
    short_name = _g(project, "proj_short_name")
    project_title = _root_project_name(tables.get("PROJWBS", []), proj_id) or short_name
    # IMP-05 (ADR-0467): the per-task baseline dates below are P6's TARGET (Planned) dates —
    # MPXJ 16.2.0 maps the same columns to PLANNED_START / PLANNED_FINISH, never to a baseline.
    # P6 shows them as the BL dates only while no baseline project is assigned; an assigned
    # baseline project is a separate PROJECT the XER may not even carry, and is not read here.
    # The values stay (they are what P6 shows in the no-baseline case); their provenance is SAID.
    planned_note = (
        "P6 XER: baseline start/finish are the activities' target (Planned) dates "
        "(target_start_date / target_end_date) — what P6 shows as BL dates only while no "
        "baseline project is assigned; an assigned baseline project is not read from an XER."
        if any(t.baseline_start is not None or t.baseline_finish is not None for t in tasks)
        else None
    )
    try:
        return Schedule(
            name=short_name or proj_id or (source_file or "Untitled"),
            project_title=project_title,
            source_file=source_file,
            project_start=project_start,
            project_finish=parse_datetime(_g(project, "plan_end_date")),
            status_date=status_date,
            baseline_finish=None,  # P6 baseline lives in a separate project (deferred)
            calendar=project_calendar,
            tasks=tuple(tasks),
            relationships=tuple(relationships),
            resources=tuple(resources),
            # register the Activity-ID custom field (ADR-0185) as a selectable
            # grouping/display field — grouping only resolves registered labels
            custom_field_labels=(("Activity ID",) if any(t.custom_fields for t in tasks) else ()),
            import_notes=tuple(n for n in (anchor_note, planned_note) if n),
        )
    except pydantic.ValidationError as exc:
        raise ImporterError(f"XER does not form a valid schedule: {exc}") from exc


# --- table parsing ----------------------------------------------------------------


#: Where an XER record ends: CR LF, LF or CR -- the universal newlines -- and nowhere else.
#: ``str.splitlines()`` also ends a line at VT, FF, FS, GS, RS, NEL, U+2028 and U+2029, so a field
#: holding one was cut there and the rest of its row lost -- the name shortened, the duration 0
#: (ADR-0559).
_XER_LINE_END = re.compile(r"\r\n|\r|\n")


def _parse_tables(text: str) -> Tables:
    """Split the ``%T/%F/%R/%E`` stream into ``{table_name: [row_dict, ...]}``.

    A record ends only at CR LF, LF or CR (:data:`_XER_LINE_END`); fields are tab-separated.
    Lines before the first ``%T`` line that names a table (``ERMHDR``, ``#`` comments, orphan
    ``%R`` records) are ignored, blank lines are skipped, a row shorter than its ``%F`` line is
    padded with ``""``, and nothing after ``%E`` is read. Three shapes that would put a value
    under the wrong column are refused by name instead (ADR-0559):

    * a ``%R`` row holding a non-empty value beyond its table's ``%F`` columns -- a tab inside a
      field shifts every later column -- named by table and 1-based row number within it; empty
      values past the last column (a trailing tab) carry nothing and are accepted;
    * a ``%F`` line naming one column more than once -- one value would be read as the other;
    * once a table is open, a line that is not a ``%T``, ``%F``, ``%R`` or ``%E`` record -- a
      field holding a line break cuts its record there, and the rest of it becomes such a line."""
    tables: Tables = {}
    current: str | None = None
    fields: list[str] = []
    opened: str | None = None  # the table the last %T line that names one opened
    for number, line in enumerate(_XER_LINE_END.split(text), start=1):
        if not line:
            continue
        tokens = line.split("\t")
        tag = tokens[0]
        if tag == "%T":
            current = tokens[1] if len(tokens) > 1 else None
            fields = []
            if current is not None:
                tables.setdefault(current, [])
                opened = current
        elif tag == "%F":
            fields = tokens[1:]
            if current is not None:
                repeated = next((name for name, n in Counter(fields).items() if n > 1), None)
                if repeated is not None:
                    raise ImporterError(
                        f"XER table {current} names the column {repeated!r} more than once in its "
                        "%F line - refused rather than read one of its values as the other"
                    )
        elif tag == "%R":
            if current is None:
                continue
            values = tokens[1:]
            rows = tables[current]
            if any(values[len(fields) :]):
                raise ImporterError(
                    f"XER table {current} row {len(rows) + 1} holds a value beyond the "
                    f"{len(fields)} columns its %F line names - a tab inside a field shifts every "
                    "later column; refused rather than read shifted"
                )
            rows.append(
                {field: (values[i] if i < len(values) else "") for i, field in enumerate(fields)}
            )
        elif tag == "%E":
            break
        elif opened is not None:
            raise ImporterError(
                f"XER line {number} (table {opened}) is not a %T, %F, %R or %E record - a field "
                "holding a line break cuts its record there; refused rather than read cut short"
            )
        # Before the first table opens, ERMHDR and any other leading line are ignored.
    return tables


def _g(row: Row, key: str) -> str | None:
    """Return ``row[key]`` stripped, or ``None`` when missing/blank."""
    value = row.get(key)
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def _req_int(row: Row, key: str) -> int:
    """Parse a required integer column; raise :class:`ImporterError` if absent/non-int."""
    raw = _g(row, key)
    if raw is None:
        raise ImporterError(f"XER row missing required integer column {key!r}")
    try:
        return int(raw)
    except ValueError as exc:
        raise ImporterError(f"expected an integer for {key!r}, got {raw!r}") from exc


def _opt_int(row: Row, key: str) -> int | None:
    """Parse an optional integer column; ``None`` if absent. Raises on non-int text."""
    raw = _g(row, key)
    if raw is None:
        return None
    try:
        return int(raw)
    except ValueError as exc:
        raise ImporterError(f"expected an integer for {key!r}, got {raw!r}") from exc


def _drop_int(row: Row, key: str) -> int | None:
    """Parse an integer column, returning ``None`` on missing OR non-integer text (never raises).

    Used for the cross-project task-id *universe* and for ``TASKPRED`` endpoints, where an
    unparseable id from a non-selected/partial-export row is a droppable real-world state, not
    corruption — it must not sink an otherwise-valid file (audit H3/H4). In-scope task rows are
    still validated loudly by ``_parse_task`` / ``_req_int``.
    """
    raw = _g(row, key)
    if raw is None:
        return None
    try:
        return int(raw)
    except ValueError:
        return None


def _opt_hours(row: Row, key: str) -> int | None:
    """Optional hour-count column → working minutes, or ``None`` when absent."""
    raw = _g(row, key)
    return None if raw is None else hours_to_minutes(raw)


def _select_project(projects: list[Row], task_rows: list[Row]) -> Row:
    """Pick the project to analyse: the only one, or the one owning the most tasks."""
    if not projects:
        raise ImporterError("XER has no PROJECT table")
    if len(projects) == 1:
        return projects[0]
    counts = Counter(_g(t, "proj_id") for t in task_rows)
    return max(projects, key=lambda p: counts.get(_g(p, "proj_id"), 0))


def _root_project_name(wbs_rows: list[Row], proj_id: str | None) -> str | None:
    """The P6 project NAME: the selected project's root ``PROJWBS`` row's ``wbs_name``.

    The root is the row flagged ``proj_node_flag=Y``; when the flag column is absent (older
    or hand-cut exports), it is a row whose ``parent_wbs_id`` is blank or points outside the
    project's own rows (a real export's root parents into the EPS node, which ``PROJWBS``
    does not carry). Rows are pre-filtered to the selected ``proj_id`` when given
    (multi-project exports must not read another project's name). ``None`` when no root row
    carries a usable name — the caller falls back to ``proj_short_name``.
    """
    rows = [r for r in wbs_rows if proj_id is None or _g(r, "proj_id") == proj_id]
    ids = {wid for r in rows if (wid := _g(r, "wbs_id")) is not None}
    flagged = [r for r in rows if (_g(r, "proj_node_flag") or "").upper() == "Y"]
    rootish = [r for r in rows if (parent := _g(r, "parent_wbs_id")) is None or parent not in ids]
    for row in (*flagged, *rootish):
        name = _g(row, "wbs_name")
        if name is not None:
            return name
    return None


# --- WBS --------------------------------------------------------------------------


def _wbs_index(wbs_rows: list[Row]) -> tuple[dict[str, str], dict[str, str | None]]:
    """Index ``PROJWBS`` → (wbs_id → short name, wbs_id → parent wbs_id)."""
    short: dict[str, str] = {}
    parent: dict[str, str | None] = {}
    for row in wbs_rows:
        wbs_id = _g(row, "wbs_id")
        if wbs_id is None:
            continue
        short[wbs_id] = _g(row, "wbs_short_name") or _g(row, "wbs_name") or ""
        parent[wbs_id] = _g(row, "parent_wbs_id")
    return short, parent


def _wbs_path(
    wbs_id: str | None, short: dict[str, str], parent: dict[str, str | None]
) -> str | None:
    """Build a dotted root→leaf WBS path for ``wbs_id`` (cycle-safe), or ``None``."""
    if wbs_id is None or wbs_id not in short:
        return None
    segments: list[str] = []
    seen: set[str] = set()
    current: str | None = wbs_id
    while current is not None and current in short and current not in seen:
        seen.add(current)
        segment = short[current]
        if segment:
            segments.append(segment)
        current = parent.get(current)
    return ".".join(reversed(segments)) or None


# --- task -------------------------------------------------------------------------


def _stable_uid_map(task_rows: list[Row]) -> dict[int, int] | None:
    """Raw ``task_id`` → stable ``CRC32(task_code)`` UniqueID map, or ``None`` (ADR-0185).

    P6 renumbers ``task_id`` whenever a project is re-imported/copied — the norm for
    monthly contractor XER submittals — so keying tasks by it broke every cross-version
    UniqueID join (CEI's prior→current lookup missed on all tasks and read a flat 0.00).
    The Activity ID (``task_code``) is the identity P6 users actually maintain, so when
    EVERY in-scope task carries a unique non-empty ``task_code`` and no two codes collide
    in the 31-bit CRC32 space, tasks are keyed by ``CRC32(task_code) & 0x7FFFFFFF`` —
    the same activity then gets the same UniqueID in every export of the project.

    The remap is **all-or-nothing**: any row without a parseable ``task_id`` or a
    ``task_code``, any duplicate code, or any CRC collision returns ``None`` and the
    whole file keeps raw ``task_id`` keys — mixed keying could silently mis-join
    versions, which is worse than honestly not joining at all.
    """
    mapping: dict[int, int] = {}
    seen_codes: set[str] = set()
    seen_uids: set[int] = set()
    for row in task_rows:
        task_id = _drop_int(row, "task_id")
        code = _g(row, "task_code")
        if task_id is None or code is None:
            return None  # no universal Activity ID — raw task_id keys stay
        uid = zlib.crc32(code.encode("utf-8")) & 0x7FFFFFFF
        if code in seen_codes or uid in seen_uids:
            # counts only, never the code text (a real Activity ID could be CUI-adjacent)
            logger.warning(
                "duplicate or CRC-colliding Activity ID among %d tasks; keeping raw task_id "
                "keys (cross-version joins may not align if P6 renumbered them)",
                len(task_rows),
            )
            return None
        seen_codes.add(code)
        seen_uids.add(uid)
        mapping[task_id] = uid
    return mapping or None


def _parse_task(
    row: Row,
    wbs_short: dict[str, str],
    wbs_parent: dict[str, str | None],
    uids_by_task: dict[int, tuple[int, ...]],
    names_by_task: dict[int, tuple[str, ...]],
    units_pct_by_task: dict[int, float],
    costs_by_task: dict[int, _TaskCosts],
    uid_map: dict[int, int] | None,
    assignments_by_task: dict[int, list[Assignment]] | None = None,
) -> Task:
    task_id = _req_int(row, "task_id")
    costs = costs_by_task.get(task_id, _NO_COSTS)
    task_type = _g(row, "task_type") or ""
    constraint = _g(row, "cstr_type")
    physical = _g(row, "phys_complete_pct")
    task_code = _g(row, "task_code")
    name = _g(row, "task_name") or task_code or f"Task {task_id}"
    constraint_type = _CONSTRAINT_BY_XER.get(constraint or "", ConstraintType.ASAP)
    constraint_date = parse_datetime(_g(row, "cstr_date"))
    # the same real-world normalization the MSPDI importer applies (Law 2): ALAP is out of
    # scope for the early-date engine, and a date-requiring constraint with the date
    # cleared is meaningless — both collapse to ASAP instead of refusing the schedule
    if constraint_type is ConstraintType.ALAP or (
        constraint_type in DATE_REQUIRING_CONSTRAINTS and constraint_date is None
    ):
        constraint_type = ConstraintType.ASAP
        constraint_date = None

    wbs_path = _wbs_path(_g(row, "wbs_id"), wbs_short, wbs_parent)
    try:
        return Task(
            # the stable Activity-ID identity when the file supports it (ADR-0185);
            # `uid_map` covers every in-scope row or is None — never a partial remap
            unique_id=uid_map[task_id] if uid_map is not None else task_id,
            name=name,
            wbs=wbs_path,
            # XER carries no MS-Project outline level; the WBS path depth IS the task's
            # level in the P6 hierarchy (cosmetic — drives Gantt indentation, ADR-0188)
            outline_level=(wbs_path.count(".") + 1) if wbs_path else 0,
            duration_minutes=hours_to_minutes(_g(row, "target_drtn_hr_cnt")),
            remaining_duration_minutes=_opt_hours(row, "remain_drtn_hr_cnt"),
            # P6's own progress-aware Total Float — the "stored float wins" Acumen-parity input
            # (effective_total_float). Without it every progressed P6 schedule silently fell back
            # to recomputed pure-logic CPM float (QC audit D12). XER has no stored critical flag.
            stored_total_float_minutes=_opt_hours(row, "total_float_hr_cnt"),
            baseline_duration_minutes=None,  # P6 baseline duration is in a separate project
            is_milestone=task_type in _MILESTONE_TYPES,
            is_summary=task_type == "TT_WBS",
            is_level_of_effort=task_type == "TT_LOE",
            is_active=True,  # XER has no per-task active flag (status_code is progress)
            constraint_type=constraint_type,
            constraint_date=constraint_date,
            deadline=None,  # P6 deadlines are a secondary constraint (deferred)
            percent_complete=_percent_complete(row, units_pct_by_task.get(task_id)),
            physical_percent_complete=(
                clamped_percent_or_none(physical)
                if _g(row, "complete_pct_type") == "CP_Phys"
                else None
            ),
            start=parse_datetime(_g(row, "early_start_date")),
            finish=parse_datetime(_g(row, "early_end_date")),
            actual_start=parse_datetime(_g(row, "act_start_date")),
            actual_finish=parse_datetime(_g(row, "act_end_date")),
            baseline_start=parse_datetime(_g(row, "target_start_date")),
            baseline_finish=parse_datetime(_g(row, "target_end_date")),
            cost=costs.cost,
            actual_cost=costs.actual,
            budgeted_cost=costs.budget if costs.budget is not None else 0.0,
            resource_names=names_by_task.get(task_id, ()),
            resource_ids=uids_by_task.get(task_id, ()),
            # real Assignment objects (operator 2026-08-20) — quantities as work minutes for
            # hour-booking resources, so the Resources page loads P6 files at last
            resource_assignments=tuple((assignments_by_task or {}).get(task_id, ())),
            # the human P6 handle rides along for citations/grouping/traceability
            custom_fields=(("Activity ID", task_code),) if task_code is not None else (),
        )
    except pydantic.ValidationError as exc:
        raise ImporterError(f"task task_id {task_id} is invalid: {exc}") from exc


def _percent_complete(row: Row, units_pct: float | None = None) -> float:
    """P6 activity % complete honoring ``complete_pct_type``.

    ``phys_complete_pct`` only carries the user-maintained *physical* % — under the
    P6-default ``CP_Drtn`` it stays 0 while work progresses, so reading it universally
    imported finished work as "not started". Actual dates are facts and rule first:
    finished → 100, not started → 0. In between, ``CP_Phys`` reads the physical %,
    ``CP_Units`` reads the TASKRSRC quantity share (``units_pct``, actual ÷
    at-completion units) when the file carries quantities, and ``CP_Drtn`` — or any
    type left without a usable basis — derives duration % = (target - remaining) /
    target, with the physical % as the last fallback.
    """
    if _g(row, "act_end_date") is not None:
        return 100.0
    if _g(row, "act_start_date") is None:
        return 0.0
    pct_type = _g(row, "complete_pct_type") or "CP_Drtn"
    if pct_type == "CP_Phys":
        return parse_percent(_g(row, "phys_complete_pct"))
    if pct_type == "CP_Units" and units_pct is not None:
        return units_pct
    target = parse_float(_g(row, "target_drtn_hr_cnt"))
    remain = parse_float(_g(row, "remain_drtn_hr_cnt"))
    if not target or target <= 0 or remain is None:
        return parse_percent(_g(row, "phys_complete_pct"))
    return min(100.0, max(0.0, 100.0 * (1.0 - remain / target)))


# --- relationships ----------------------------------------------------------------


def _parse_relationships(
    pred_rows: list[Row],
    all_task_ids: set[int],
    in_scope_ids: set[int],
    uid_map: dict[int, int] | None,
) -> list[Relationship]:
    """``TASKPRED`` → :class:`Relationship` edges (UID-keyed).

    ``TASKPRED`` endpoints are raw ``task_id`` values, so scope/dangling checks run on
    raw ids; the kept endpoints are then translated through ``uid_map`` so the edges
    reference the same (possibly Activity-ID-remapped, ADR-0185) UniqueIDs the tasks
    carry. Real exports (filtered or multi-project) carry rows this file cannot resolve:
    endpoints absent from the file entirely (an external/partial-export link), links
    into another project, self-referential rows, and duplicates. All are *valid P6
    states*, not corruption — they are dropped and logged by count (no CUI — numbers
    only), matching the MSPDI importer's tolerance classes.
    """
    relationships: list[Relationship] = []
    seen: set[tuple[int, int, RelationshipType]] = set()
    dropped = 0
    for row in pred_rows:
        # a non-integer endpoint can't resolve to any task — drop the link (count it), don't
        # raise: a single malformed TASKPRED row must not sink the whole file (audit H4).
        successor = _drop_int(row, "task_id")
        predecessor = _drop_int(row, "pred_task_id")
        if successor is None or predecessor is None:
            dropped += 1
            continue
        link_type = _RELATIONSHIP_BY_XER.get(_g(row, "pred_type") or "", RelationshipType.FS)
        key = (predecessor, successor, link_type)
        if (
            successor not in all_task_ids  # dangling endpoint (filtered/partial export)
            or predecessor not in all_task_ids
            or successor not in in_scope_ids  # cross-project link; out of scope
            or predecessor not in in_scope_ids
            or predecessor == successor  # self-referential row
            or key in seen  # duplicate TASKPRED row (would double-count DCMA edges)
        ):
            dropped += 1
            continue
        seen.add(key)
        try:
            relationships.append(
                Relationship(
                    predecessor_id=uid_map[predecessor] if uid_map is not None else predecessor,
                    successor_id=uid_map[successor] if uid_map is not None else successor,
                    type=link_type,
                    lag_minutes=hours_to_minutes(_g(row, "lag_hr_cnt")),
                )
            )
        except pydantic.ValidationError as exc:
            raise ImporterError(f"invalid logic link {predecessor}->{successor}: {exc}") from exc
    if dropped:
        # WARNING, not info: a dropped link changes DCMA logic-density denominators, and the
        # default logging config never surfaced INFO (QC audit D25)
        logger.warning(
            "dropped %d TASKPRED link(s) not resolvable within this project "
            "(external/cross-project, dangling, self-referential, or duplicate)",
            dropped,
        )
    return relationships


# --- calendar -----------------------------------------------------------------------

#: ``clndr_data`` day-of-week nodes look like ``(0||3()`` (3 = Tuesday; 1=Sun..7=Sat).
_CLNDR_DAY_RE = re.compile(r"\(0\|\|([1-7])\(\)")
#: One working-time span inside a day or exception node: ``s|08:00|f|17:00``.
_CLNDR_SPAN_RE = re.compile(r"s\|(\d{1,2}:\d{2})\|f\|(\d{1,2}:\d{2})")
#: An exception node: ``(0||N(d|45292)`` — ``d|`` carries the Excel serial day number.
_CLNDR_EXCEPTION_RE = re.compile(r"\(0\|\|\d+\(d\|(\d+)\)")


def _parse_project_calendar(tables: Tables, project: Row) -> Calendar:
    """The project's ``CALENDAR`` row → the model :class:`Calendar` (ADR-0028).

    ``PROJECT.clndr_id`` picks the row (fallback: the ``default_flag=Y`` row); the
    packed ``clndr_data`` yields the work weekdays, the dominant per-day working-minute
    total, and full non-working exception days (holidays). A row with no parseable day
    grid walks its ``base_clndr_id`` chain (cycle-safe), then falls back to
    ``day_hr_cnt``. The engine models ONE schedule-level calendar (per-task
    ``TASK.clndr_id`` calendars stay deferred). Any structural surprise degrades to
    the standard 8h/Mon-Fri default with a logged note — a bad calendar must never
    sink an otherwise valid schedule.
    """
    try:
        return _project_calendar(tables, project)
    except Exception:
        logger.warning("unreadable project calendar; using the standard 8h/Mon-Fri default")
        return Calendar()


def _project_calendar(tables: Tables, project: Row) -> Calendar:
    """The project's calendar, or the 8h/Mon-Fri default **with a logged reason**.

    The caller's ``except`` handler logs a structurally unreadable calendar; these unresolvable
    paths raise nothing and used to default silently (audit 2026-07-29, V4), leaving no trace that
    every duration-in-days figure downstream rests on an assumed calendar.
    """
    rows = tables.get("CALENDAR", [])
    if not rows:
        logger.warning(
            "no CALENDAR table in the XER; using the standard 8h/Mon-Fri default",
        )
        return Calendar()
    by_id = {cal_id: r for r in rows if (cal_id := _g(r, "clndr_id")) is not None}
    proj_cal_id = _g(project, "clndr_id")
    row = by_id.get(proj_cal_id) if proj_cal_id is not None else None
    if row is None:
        row = next((r for r in rows if (_g(r, "default_flag") or "").upper() == "Y"), None)
    if row is None:
        logger.warning(
            "PROJECT.clndr_id %r matches no CALENDAR row and no default_flag=Y row exists "
            "(%d row(s) present); using the standard 8h/Mon-Fri default",
            proj_cal_id,
            len(rows),
        )
        return Calendar()
    name = _g(row, "clndr_name") or "Standard"

    # the day grid comes from this row, else its base chain (cycle-safe)
    seen: set[str] = set()
    cursor: Row | None = row
    weekdays: set[int] = set()
    day_totals: list[int] = []
    holidays: set[dt.date] = set()
    worked: set[dt.date] = set()
    while cursor is not None and (_g(cursor, "clndr_id") or "") not in seen:
        seen.add(_g(cursor, "clndr_id") or "")
        weekdays, day_totals, holidays, worked = _parse_clndr_data(cursor.get("clndr_data") or "")
        if weekdays:
            break
        base_id = _g(cursor, "base_clndr_id")
        cursor = by_id.get(base_id) if base_id is not None else None

    if not weekdays:
        # no parseable day grid anywhere — day_hr_cnt is the only remaining signal
        hours = parse_float(_g(row, "day_hr_cnt"))
        if hours is not None and hours > 0:
            return Calendar(
                name=name, working_minutes_per_day=hours_to_minutes(_g(row, "day_hr_cnt"))
            )
        return Calendar(name=name)
    minutes_per_day = dominant_day_minutes(day_totals)
    if minutes_per_day is None:  # unreachable while weekdays implies positive totals
        return Calendar(name=name)
    return Calendar(
        name=name,
        working_minutes_per_day=minutes_per_day,
        work_weekdays=tuple(sorted(weekdays)),
        # a weekend holiday is a no-op for the engine; keep the model lean
        holidays=tuple(sorted(h for h in holidays if h.weekday() in weekdays)),
        # worked-weekend exceptions: a working-time exception on a normally-non-working weekday
        # (an extra working day, MSPDI DayWorking=1 analogue). A working-time exception ON a
        # working weekday is only a changed-hours day — outside the single-block model — so drop it.
        working_days=tuple(sorted(d for d in worked if d.weekday() not in weekdays)),
    )


def _parse_clndr_data(data: str) -> tuple[set[int], list[int], set[dt.date], set[dt.date]]:
    """P6's packed ``clndr_data`` → (work weekdays, per-day minute totals, holidays, worked days).

    The format is a nested ``(0||key(params)(children))`` token tree; rather than a
    full grammar, anchored patterns read it positionally: day nodes ``(0||<1-7>()``
    own the ``s|HH:MM|f|HH:MM`` spans up to the next day node, and ``Exceptions``
    entries ``(0||N(d|<serial>)`` are per-date overrides — with **no** working span they
    are full days off (holidays); **with** a working span they are working-time exceptions.
    A working-time exception on a normally-NON-working weekday is a **worked weekend** (an
    extra working day, P6's analogue of MSPDI ``DayWorking=1``); on a normally-working
    weekday it is only a changed-hours day, outside the single-block model, so the caller
    keeps just the worked-weekend ones. Tolerant by construction: anything unrecognized
    contributes nothing.
    """
    exceptions_at = data.find("Exceptions")
    day_part = data if exceptions_at < 0 else data[:exceptions_at]
    exception_part = "" if exceptions_at < 0 else data[exceptions_at:]

    weekdays: set[int] = set()
    day_totals: list[int] = []
    day_marks = list(_CLNDR_DAY_RE.finditer(day_part))
    for i, mark in enumerate(day_marks):
        end = day_marks[i + 1].start() if i + 1 < len(day_marks) else len(day_part)
        spans = _CLNDR_SPAN_RE.findall(day_part[mark.end() : end])
        minutes = sum(working_span_minutes(start, finish) for start, finish in spans)
        weekday = weekday_from_source(int(mark.group(1)))
        if minutes <= 0 or weekday is None:
            continue  # a day node without a working span is a non-working day
        weekdays.add(weekday)
        day_totals.append(minutes)

    holidays: set[dt.date] = set()
    worked: set[dt.date] = set()
    exception_marks = list(_CLNDR_EXCEPTION_RE.finditer(exception_part))
    for i, mark in enumerate(exception_marks):
        end = (
            exception_marks[i + 1].start() if i + 1 < len(exception_marks) else len(exception_part)
        )
        has_span = _CLNDR_SPAN_RE.search(exception_part[mark.end() : end]) is not None
        day = excel_serial_to_date(int(mark.group(1)))
        if day is None:
            continue
        if has_span:
            worked.add(day)  # a working-time exception — a worked day (filtered by the caller)
        else:
            holidays.add(day)  # no working span — a full day off
    return weekdays, day_totals, holidays, worked


# --- resources & assignments ------------------------------------------------------


def _max_units_by_resource(rate_rows: list[Row], as_of: dt.datetime | None) -> dict[int, float]:
    """``RSRCRATE`` → each resource's Max Units/Time ratio IN EFFECT at ``as_of``.

    P6 stores availability as time-varying rate rows (``max_qty_per_hr``, a units ratio where
    1.0 = 100%). The row that governs is the latest whose ``start_date`` is absent or not
    after ``as_of`` (the data date, else the project start); a file whose every row starts in
    the future keeps the EARLIEST row rather than inventing a value from nothing. Rows with
    no parseable id or ratio contribute nothing (operator 2026-08-20)."""
    per_res: dict[int, list[tuple[dt.datetime | None, float]]] = {}
    for row in rate_rows:
        rsrc_id = _opt_int(row, "rsrc_id")
        ratio = parse_float(_g(row, "max_qty_per_hr"))
        if rsrc_id is None or ratio is None:
            continue
        per_res.setdefault(rsrc_id, []).append((parse_datetime(_g(row, "start_date")), ratio))
    out: dict[int, float] = {}
    for rsrc_id, rows in per_res.items():
        dated = sorted(rows, key=lambda r: (r[0] is not None, r[0] or dt.datetime.min))
        effective = [r for r in dated if r[0] is None or as_of is None or r[0] <= as_of]
        out[rsrc_id] = (effective[-1] if effective else dated[0])[1]
    return out


def _parse_resources(
    rsrc_rows: list[Row],
    rate_rows: list[Row] | None = None,
    as_of: dt.datetime | None = None,
) -> list[Resource]:
    """``RSRC`` → :class:`Resource` list (rows without an id or name are skipped).

    Max units (operator 2026-08-20): the resource's own ``max_qty_per_hr`` column when the
    export carries it, else the ``RSRCRATE`` rate in effect at the data date — both are the
    P6 Max Units/Time ratio (1.0 = 100%), the exact analogue of MSPDI ``<MaxUnits>``. A file
    that states neither leaves ``max_units`` ``None`` (the engine's documented 1.0 default
    applies downstream) — never a fabricated 0."""
    rated = _max_units_by_resource(rate_rows or [], as_of)
    resources: list[Resource] = []
    for row in rsrc_rows:
        rsrc_id = _opt_int(row, "rsrc_id")
        name = _g(row, "rsrc_name") or _g(row, "rsrc_short_name")
        if rsrc_id is None or name is None:
            continue
        own = parse_float(_g(row, "max_qty_per_hr"))
        max_units = own if own is not None else rated.get(rsrc_id)
        try:
            resources.append(
                Resource(
                    unique_id=rsrc_id,
                    name=name,
                    type=_RESOURCE_BY_XER.get(_g(row, "rsrc_type") or "", ResourceType.WORK),
                    max_units=max_units if max_units is None or max_units >= 0 else None,
                    standard_rate=parse_float(_g(row, "cost_per_qty")),
                )
            )
        except pydantic.ValidationError as exc:
            raise ImporterError(f"resource rsrc_id {rsrc_id} is invalid: {exc}") from exc
    return resources


def _parse_assignment_objects(
    taskrsrc_rows: list[Row], work_resource_ids: set[int]
) -> dict[int, list[Assignment]]:
    """``TASKRSRC`` → per-task :class:`Assignment` objects (operator 2026-08-20).

    Work minutes are the assignment's at-completion HOURS — actual (regular + overtime) plus
    remaining when any is present, else the budgeted ``target_qty`` — and only for resources
    whose type books hours (labor/equipment, ``work_resource_ids``): a material's quantities
    are in MATERIAL units (tons, m³), and reading them as hours would fabricate load, so a
    material/cost assignment is recorded with zero work minutes (the roster still counts the
    linkage). ``units`` is P6's assignment Units/Time ratio (``target_qty_per_hr``, 1.0 =
    100%). Negative quantities (credits/adjustments) clamp to the model's ``ge=0`` floor."""
    out: dict[int, list[Assignment]] = {}
    for row in taskrsrc_rows:
        task_id = _opt_int(row, "task_id")
        rsrc_id = _opt_int(row, "rsrc_id")
        if task_id is None or rsrc_id is None:
            continue
        act = parse_float(_g(row, "act_reg_qty"))
        overtime = parse_float(_g(row, "act_ot_qty"))
        remain = parse_float(_g(row, "remain_qty"))
        target = parse_float(_g(row, "target_qty"))
        if act is not None or overtime is not None or remain is not None:
            hours: float | None = (act or 0.0) + (overtime or 0.0) + (remain or 0.0)
        else:
            hours = target
        if rsrc_id not in work_resource_ids:
            hours = None  # material/cost quantities are not hours — never fabricate load
        units = parse_float(_g(row, "target_qty_per_hr"))
        remaining_minutes = (
            max(0, round(remain * 60))
            if remain is not None and rsrc_id in work_resource_ids
            else None
        )
        out.setdefault(task_id, []).append(
            Assignment(
                resource_id=rsrc_id,
                work_minutes=max(0, round(hours * 60)) if hours is not None else 0,
                units=units if units is not None and units >= 0 else 1.0,
                remaining_work_minutes=remaining_minutes,
            )
        )
    return out


class _TaskCosts(NamedTuple):
    """One task's rolled-up costs: current total, actuals (ACWP), budget (BAC basis)."""

    cost: float | None
    actual: float | None
    budget: float | None


_NO_COSTS = _TaskCosts(None, None, None)


def _costs_by_task(taskrsrc_rows: list[Row], projcost_rows: list[Row]) -> dict[int, _TaskCosts]:
    """``TASKRSRC`` assignment costs + ``PROJCOST`` expenses → per-task cost roll-up.

    Per task: **actual** = Σ(``act_reg_cost`` + ``act_ot_cost``) + Σ expense ``act_cost``
    (the ACWP basis); **cost** = actual + Σ remaining (the current at-completion total,
    the MSPDI ``Cost`` analogue); **budget** = Σ ``target_cost`` clamped to ≥ 0 (the
    BAC/EV basis cannot be negative — same rule as the MSPDI baseline cost). Absence is
    honest: a field is set only when the file carried at least one contributing value
    for that task (a cost-less schedule keeps ``None``/default and the EVM indices stay
    NA). Negative actual/remaining values (credits, adjustments) are preserved.
    """
    actual: dict[int, float] = {}
    remaining: dict[int, float] = {}
    target: dict[int, float] = {}
    has_remaining: set[int] = set()

    def add(bucket: dict[int, float], task_id: int, value: float | None) -> bool:
        if value is None:
            return False
        bucket[task_id] = bucket.get(task_id, 0.0) + value
        return True

    for row in taskrsrc_rows:
        task_id = _opt_int(row, "task_id")
        if task_id is None:
            continue
        add(actual, task_id, parse_float(_g(row, "act_reg_cost")))
        add(actual, task_id, parse_float(_g(row, "act_ot_cost")))
        if add(remaining, task_id, parse_float(_g(row, "remain_cost"))):
            has_remaining.add(task_id)
        add(target, task_id, parse_float(_g(row, "target_cost")))
    for row in projcost_rows:
        task_id = _opt_int(row, "task_id")
        if task_id is None:
            continue
        add(actual, task_id, parse_float(_g(row, "act_cost")))
        if add(remaining, task_id, parse_float(_g(row, "remain_cost"))):
            has_remaining.add(task_id)
        add(target, task_id, parse_float(_g(row, "target_cost")))

    out: dict[int, _TaskCosts] = {}
    for task_id in set(actual) | has_remaining | set(target):
        act = actual.get(task_id)
        cost: float | None = None
        if act is not None or task_id in has_remaining:
            cost = (act or 0.0) + remaining.get(task_id, 0.0)
        budget = target.get(task_id)
        out[task_id] = _TaskCosts(
            cost=cost,
            actual=act,
            budget=max(0.0, budget) if budget is not None else None,
        )
    return out


def _units_percent_by_task(taskrsrc_rows: list[Row]) -> dict[int, float]:
    """``TASKRSRC`` quantities → per-task units % complete (P6 "Units % Complete").

    Units % = actual ÷ at-completion units summed across the task's assignments, where
    actual = ``act_reg_qty`` + ``act_ot_qty`` and at-completion = actual + ``remain_qty``.
    Tasks with no parseable quantities (or zero at-completion units) are absent —
    :func:`_percent_complete` falls back to the duration share for those, so a file
    without quantities behaves exactly as before.
    """
    actual: dict[int, float] = {}
    remaining: dict[int, float] = {}
    for row in taskrsrc_rows:
        task_id = _opt_int(row, "task_id")
        if task_id is None:
            continue
        regular = parse_float(_g(row, "act_reg_qty"))
        overtime = parse_float(_g(row, "act_ot_qty"))
        remain = parse_float(_g(row, "remain_qty"))
        if regular is None and overtime is None and remain is None:
            continue  # an assignment with no quantities carries no progress signal
        actual[task_id] = actual.get(task_id, 0.0) + (regular or 0.0) + (overtime or 0.0)
        remaining[task_id] = remaining.get(task_id, 0.0) + (remain or 0.0)
    out: dict[int, float] = {}
    for task_id, act in actual.items():
        at_completion = act + remaining[task_id]
        if at_completion > 0:
            out[task_id] = min(100.0, max(0.0, 100.0 * act / at_completion))
    return out


def _parse_assignments(
    taskrsrc_rows: list[Row], resource_name_by_id: dict[int, str]
) -> tuple[dict[int, tuple[int, ...]], dict[int, tuple[str, ...]]]:
    """``TASKRSRC`` → per-task resource UID and name tuples (order-preserving)."""
    uids_by_task: dict[int, list[int]] = {}
    names_by_task: dict[int, list[str]] = {}
    for row in taskrsrc_rows:
        task_id = _opt_int(row, "task_id")
        rsrc_id = _opt_int(row, "rsrc_id")
        if task_id is None or rsrc_id is None:
            continue
        uids = uids_by_task.setdefault(task_id, [])
        if rsrc_id not in uids:
            uids.append(rsrc_id)
        name = resource_name_by_id.get(rsrc_id)
        if name is not None:
            names = names_by_task.setdefault(task_id, [])
            if name not in names:
                names.append(name)
    return (
        {uid: tuple(v) for uid, v in uids_by_task.items()},
        {uid: tuple(v) for uid, v in names_by_task.items()},
    )
