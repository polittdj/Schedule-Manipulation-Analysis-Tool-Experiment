"""JSON schedule importer/exporter — the tool's own, human-readable schedule format.

``parse_json_text`` reads a friendly JSON schedule (a ``name`` + ``project_start`` + a list
of ``tasks`` and ``relationships``, with times in working minutes) into the domain
:class:`~schedule_forensics.model.schedule.Schedule`; it also accepts the strict pydantic
serialization as a fallback. ``to_json_text`` writes that friendly format back out (for
"Save .json"), emitting only meaningful fields so saved files stay readable and re-openable.
Best-effort and fail-loud: a malformed document raises :class:`ImporterError`.
"""

from __future__ import annotations

import datetime as dt
import json
import os
from pathlib import Path
from typing import Any

from schedule_forensics.importers._common import anchored_project_start
from schedule_forensics.model import Schedule
from schedule_forensics.model.assignment import Assignment, CostPiece, WorkPiece
from schedule_forensics.model.calendar import Calendar
from schedule_forensics.model.relationship import Relationship, RelationshipType
from schedule_forensics.model.resource import AvailabilityPeriod, Resource, ResourceType
from schedule_forensics.model.saved_view import SavedFilter, SavedGroup
from schedule_forensics.model.source_values import ImporterError
from schedule_forensics.model.task import ConstraintType, Task, TaskType

_DATE_FIELDS = (
    "start",
    "finish",
    "actual_start",
    "actual_finish",
    "baseline_start",
    "baseline_finish",
    "stop",
    "resume",
    "constraint_date",
    "deadline",
)


def _dt(value: Any) -> dt.datetime | None:
    if value in (None, ""):
        return None
    if isinstance(value, dt.datetime):
        return value
    try:
        parsed = dt.datetime.fromisoformat(str(value))
    except ValueError as exc:
        raise ImporterError(f"invalid datetime in JSON schedule: {value!r}") from exc
    # naive like every other importer (source_values.parse_datetime): one tz-aware status_date mixed
    # with naive versions crashed order_versions -> every multi-version page (QC audit D11)
    return parsed.replace(tzinfo=None)


def _work_piece(raw: Any) -> WorkPiece:
    """One piece of a booking's split (ADR-0491) — an object with a start, a finish and its
    work minutes; anything less fails loud (the module's contract), never a fabricated piece."""
    if not isinstance(raw, dict):
        raise ImporterError("invalid work piece in JSON schedule: not an object")
    start, finish = _dt(raw.get("start")), _dt(raw.get("finish"))
    if start is None or finish is None:
        raise ImporterError("invalid work piece in JSON schedule: start and finish are required")
    return WorkPiece(
        start=start, finish=finish, work_minutes=_int(raw.get("work_minutes", 0), "work_minutes")
    )


def _cost_piece(raw: Any) -> CostPiece:
    """One block of a booking's baseline-cost series (ADR-0492) — an object with a start, a
    finish and its cost; anything less fails loud, never a fabricated (zero) piece."""
    if not isinstance(raw, dict):
        raise ImporterError("invalid baseline cost piece in JSON schedule: not an object")
    start, finish = _dt(raw.get("start")), _dt(raw.get("finish"))
    cost = raw.get("cost")
    if (
        start is None
        or finish is None
        or isinstance(cost, bool)
        or not isinstance(cost, int | float)
    ):
        raise ImporterError(
            "invalid baseline cost piece in JSON schedule: start, finish and cost are required"
        )
    return CostPiece(start=start, finish=finish, cost=float(cost))


def _int(value: Any, field: str) -> int:
    """A whole number, read strictly. ``unique_id`` is the SOLE cross-version identity, so a
    fractional value must fail loud, never truncate (``1.5`` silently becoming task ``1`` corrupts
    identity — QC audit D24); the same strictness applies to every integer field for consistency.
    """
    if isinstance(value, bool):
        raise ImporterError(f"invalid integer for {field!r}: {value!r}")
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    try:
        return int(str(value), 10)
    except (TypeError, ValueError) as exc:
        raise ImporterError(f"invalid integer for {field!r}: {value!r}") from exc


def parse_json(path: str | os.PathLike[str]) -> Schedule:
    """Parse a ``.json`` schedule file. ``source_file`` is stamped with the file's basename so
    citations carry the file label, exactly like the MSPDI/XER importers (QC audit D24)."""
    p = Path(os.fspath(path))
    try:
        # wrap the read like the MSPDI/XER importers (audit ADR-0250): an unreadable file → a clean
        # ImporterError, not a raw OSError; errors="replace" so a stray non-UTF-8 byte can't raise a
        # bare UnicodeDecodeError past the importer contract.
        text = p.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise ImporterError(f"cannot read JSON schedule file: {exc}") from exc
    return parse_json_text(text).model_copy(update={"source_file": p.name})


def parse_json_text(text: str) -> Schedule:
    """Parse a friendly (or strict-serialized) JSON schedule into a :class:`Schedule`."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ImporterError(f"not valid JSON: {exc}") from exc
    if not isinstance(data, dict) or "tasks" not in data:
        raise ImporterError("JSON schedule must be an object with a 'tasks' array")
    try:
        return _from_friendly(data)
    except ImporterError:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        # fall back to the strict pydantic serialization (round-trips Save .json output)
        try:
            return Schedule.model_validate(data)
        except Exception:
            # surface the friendly-parse cause, not pydantic's strict-schema error
            raise ImporterError(f"could not read JSON schedule: {exc}") from exc


def _calendar(raw: dict[str, Any]) -> Calendar:
    # prefer the exact minute count when present (the writer emits both); a bare
    # hours_per_day is rounded, not truncated (123 min -> 2.05 h must come back as 123)
    if raw.get("working_minutes_per_day") is not None:
        wmpd = int(raw["working_minutes_per_day"])
    else:
        hours = raw.get("hours_per_day")
        # An ABSENT hours_per_day legitimately means "use the standard 8h day". A PROVIDED one is
        # honored verbatim — including a malformed 0, which then reaches Calendar's ``gt=0``
        # validator and fails the import loudly (audit 2026-07-29, V7). The old truthiness test
        # swallowed 0 and substituted 480, silently rescaling EVERY duration in the file (durations
        # are stored in working minutes and divided by this number at the presentation boundary).
        # It also made the two spellings of one input disagree: ``working_minutes_per_day: 0``
        # already raised, while ``hours_per_day: 0`` quietly became 480.
        wmpd = 480 if hours is None else round(hours * 60)
    weekdays = raw.get("work_weekdays")
    kwargs: dict[str, Any] = {
        "name": str(raw.get("name", "Standard")),
        "working_minutes_per_day": wmpd,
    }
    if raw.get("uid") is not None:
        kwargs["uid"] = int(raw["uid"])
    # project-level duration-scale properties (ADR-0354/0355) — absent stays None (MPXJ
    # defaults); a provided non-positive value reaches Calendar's gt=0 validator and fails
    # the import loudly (this path constructs, so validation actually runs)
    if raw.get("declared_minutes_per_day") is not None:
        kwargs["declared_minutes_per_day"] = int(raw["declared_minutes_per_day"])
    if raw.get("minutes_per_week") is not None:
        kwargs["minutes_per_week"] = int(raw["minutes_per_week"])
    if raw.get("days_per_month") is not None:
        kwargs["days_per_month"] = int(raw["days_per_month"])
    # Same rule as hours_per_day above: absent means "use Mon-Fri", but a PROVIDED empty list is
    # malformed and must reach Calendar's "work_weekdays must not be empty" validator rather than
    # being silently replaced by a five-day week the file never declared (audit 2026-07-29, V7).
    if weekdays is not None:
        kwargs["work_weekdays"] = tuple(int(d) for d in weekdays)
    if raw.get("holidays"):
        kwargs["holidays"] = tuple(dt.date.fromisoformat(str(h)) for h in raw["holidays"])
    # working_days exceptions + intraday day_segments round-trip (driving-slack parity inputs)
    if raw.get("working_days"):
        kwargs["working_days"] = tuple(dt.date.fromisoformat(str(d)) for d in raw["working_days"])
    if raw.get("day_segments"):
        # length-guard as well as type-guard (audit ADR-0250) — a segment of length != 2 (e.g.
        # ``[[5]]``) else raises a raw IndexError, bypassing the ImporterError contract; mirror
        # the ``len(pair) == 2`` guard the custom-field parsing already uses.
        kwargs["day_segments"] = tuple(
            (int(s[0]), int(s[1]))
            for s in raw["day_segments"]
            if isinstance(s, (list, tuple)) and len(s) == 2
        )
    return Calendar(**kwargs)


def _task(raw: dict[str, Any]) -> Task:
    uid = _int(raw["unique_id"], "unique_id")
    # a null or empty name falls back to the UID label, matching MSPDI/XER (a literal "None" /
    # empty-string task name corrupted downstream name handling — QC audit D24)
    name = raw.get("name")
    fields: dict[str, Any] = {
        "unique_id": uid,
        "name": str(name) if name not in (None, "") else f"Task {uid}",
        "duration_minutes": _int(raw.get("duration_minutes", 0), "duration_minutes"),
        "duration_is_elapsed": bool(raw.get("duration_is_elapsed", False)),
    }
    for key in (
        "wbs",
        "is_milestone",
        "is_summary",
        "is_manual",
        "is_estimated_duration",
        "is_level_of_effort",
        "is_active",
        "ignore_resource_calendar",
        "percent_complete",
        "resource_names",
    ):
        if key in raw and raw[key] is not None:
            fields[key] = raw[key]
    for key in (
        "remaining_duration_minutes",
        "baseline_duration_minutes",
        "calendar_uid",
        "outline_level",
        "priority",
        "stored_total_float_minutes",
        "leveling_delay_minutes",
    ):
        if raw.get(key) is not None:
            fields[key] = _int(raw[key], key)
    if raw.get("physical_percent_complete") is not None:
        fields["physical_percent_complete"] = float(raw["physical_percent_complete"])
    if raw.get("stored_is_critical") is not None:
        fields["stored_is_critical"] = bool(raw["stored_is_critical"])
    if raw.get("notes") is not None:
        fields["notes"] = str(raw["notes"])
    if raw.get("outline_number") is not None:
        fields["outline_number"] = str(raw["outline_number"])
    if isinstance(raw.get("custom_fields"), list):
        fields["custom_fields"] = tuple(
            (str(pair[0]), str(pair[1]))
            for pair in raw["custom_fields"]
            if isinstance(pair, (list, tuple)) and len(pair) == 2
        )
    for key in ("cost", "actual_cost", "budgeted_cost"):
        if raw.get(key) is not None:
            fields[key] = float(raw[key])
    for key in ("work_minutes", "actual_work_minutes", "baseline_work_minutes"):
        if raw.get(key) is not None:
            fields[key] = _int(raw[key], key)
    for field in _DATE_FIELDS:
        if raw.get(field) is not None:
            fields[field] = _dt(raw[field])
    if raw.get("constraint_type"):
        fields["constraint_type"] = ConstraintType(str(raw["constraint_type"]))
    if raw.get("task_type"):
        fields["task_type"] = TaskType(str(raw["task_type"]))
    if isinstance(fields.get("resource_names"), list):
        fields["resource_names"] = tuple(str(r) for r in fields["resource_names"])
    if isinstance(raw.get("resource_ids"), list):
        fields["resource_ids"] = tuple(_int(r, "resource_ids") for r in raw["resource_ids"])
    if isinstance(raw.get("resource_assignments"), list):
        fields["resource_assignments"] = tuple(
            Assignment(
                resource_id=_int(a["resource_id"], "resource_id"),
                work_minutes=_int(a.get("work_minutes", 0), "work_minutes"),
                units=float(a.get("units", 1.0)),
                remaining_work_minutes=(
                    None
                    if a.get("remaining_work_minutes") is None
                    else _int(a["remaining_work_minutes"], "remaining_work_minutes")
                ),
                # the booking's recorded window (ADR-0487); absent in every earlier Save
                start=_dt(a.get("start")),
                finish=_dt(a.get("finish")),
                # the booking's OWN leveling delay (ADR-0502); absent in every earlier Save
                leveling_delay_minutes=_int(
                    a.get("leveling_delay_minutes", 0), "leveling_delay_minutes"
                ),
                # the booking's leveling split (ADR-0491); absent in every earlier Save
                work_pieces=tuple(
                    _work_piece(piece)
                    for piece in (
                        a["work_pieces"] if isinstance(a.get("work_pieces"), list) else ()
                    )
                ),
                # the booking's baseline-cost series (ADR-0492); absent in every earlier Save
                baseline_cost_pieces=tuple(
                    _cost_piece(piece)
                    for piece in (
                        a["baseline_cost_pieces"]
                        if isinstance(a.get("baseline_cost_pieces"), list)
                        else ()
                    )
                ),
                # the booking's performed-work record and its own costs (ADR-0511); absent in
                # every earlier Save — None, never 0 (0 is a record with nothing performed)
                performed_work_seconds=(
                    None
                    if a.get("performed_work_seconds") is None
                    else _int(a["performed_work_seconds"], "performed_work_seconds")
                ),
                performed_overtime_seconds=(
                    None
                    if a.get("performed_overtime_seconds") is None
                    else _int(a["performed_overtime_seconds"], "performed_overtime_seconds")
                ),
                baseline_cost=(
                    None if a.get("baseline_cost") is None else float(a["baseline_cost"])
                ),
                actual_cost=None if a.get("actual_cost") is None else float(a["actual_cost"]),
            )
            for a in raw["resource_assignments"]
            if isinstance(a, dict) and a.get("resource_id") is not None
        )
    return Task(**fields)


def _resource(raw: dict[str, Any]) -> Resource:
    kwargs: dict[str, Any] = {
        "unique_id": _int(raw["unique_id"], "resource unique_id"),
        "name": str(raw.get("name", f"Resource {raw['unique_id']}")),
        "is_generic": bool(raw.get("is_generic", False)),
    }
    if raw.get("type"):
        kwargs["type"] = ResourceType(str(raw["type"]))
    for key in ("max_units", "standard_rate", "overtime_rate"):
        if raw.get(key) is not None:
            kwargs[key] = float(raw[key])
    if raw.get("calendar_uid") is not None:
        kwargs["calendar_uid"] = _int(raw["calendar_uid"], "resource calendar_uid")
    if isinstance(raw.get("availability"), list):
        # the availability table (ADR-0506): a row without units states nothing
        kwargs["availability"] = tuple(
            AvailabilityPeriod(
                available_from=_dt(row.get("available_from")),
                available_to=_dt(row.get("available_to")),
                units=float(row["units"]),
            )
            for row in raw["availability"]
            if isinstance(row, dict) and row.get("units") is not None
        )
    return Resource(**kwargs)


def _relationship(pred: int, succ: int, raw: dict[str, Any] | None = None) -> Relationship:
    raw = raw or {}
    return Relationship(
        predecessor_id=pred,
        successor_id=succ,
        type=RelationshipType(str(raw.get("type", "FS"))),
        lag_minutes=_int(raw.get("lag_minutes", 0), "lag_minutes"),
    )


def _from_friendly(data: dict[str, Any]) -> Schedule:
    calendars = [_calendar(c) for c in data.get("calendars", []) if isinstance(c, dict)]
    tasks = [_task(t) for t in data["tasks"]]
    rels: list[Relationship] = []
    for r in data.get("relationships", []):
        rels.append(
            _relationship(
                _int(r["predecessor_id"], "predecessor_id"),
                _int(r["successor_id"], "successor_id"),
                r,
            )
        )
    # task-level predecessors: [2] or [{"id": 2, "type": "FS", "lag_minutes": 0}]
    for t in data["tasks"]:
        for p in t.get("predecessors", []) or []:
            if isinstance(p, dict):
                pred_id = p.get("id", p.get("predecessor_id"))
                if pred_id is None:
                    raise ImporterError("task predecessor entry needs an 'id' or 'predecessor_id'")
                rels.append(
                    _relationship(
                        _int(pred_id, "predecessor id"), _int(t["unique_id"], "unique_id"), p
                    )
                )
            else:
                rels.append(
                    _relationship(_int(p, "predecessor id"), _int(t["unique_id"], "unique_id"))
                )
    # project_start is the CPM anchor; a missing/null value must NOT be fabricated (the old
    # 2025-01-06 default invented a forensic input and masked truncated files). Raise like the
    # MSPDI / XER importers do (audit M3).
    project_start = _dt(data.get("project_start"))
    if project_start is None:
        raise ImporterError("JSON schedule is missing 'project_start'")
    schedule_kwargs: dict[str, Any] = {
        "name": str(data.get("name", "Schedule")),
        "project_start": project_start,
        "tasks": tuple(tasks),
        "relationships": tuple(rels),
    }
    if data.get("project_title") not in (None, ""):
        schedule_kwargs["project_title"] = str(data["project_title"])
    if data.get("company") not in (None, ""):
        schedule_kwargs["company"] = str(data["company"])
    if data.get("status_date"):
        schedule_kwargs["status_date"] = _dt(data["status_date"])
    for key in ("project_finish", "baseline_finish"):
        if data.get(key):
            schedule_kwargs[key] = _dt(data[key])
    if isinstance(data.get("custom_field_labels"), list):
        schedule_kwargs["custom_field_labels"] = tuple(str(x) for x in data["custom_field_labels"])
    if isinstance(data.get("custom_field_by_raw_name"), list):
        schedule_kwargs["custom_field_by_raw_name"] = tuple(
            (str(p[0]), str(p[1]))
            for p in data["custom_field_by_raw_name"]
            if isinstance(p, list) and len(p) == 2
        )
    # strict=False so the saved-view JSON lists coerce back into the models' tuple fields (operands
    # / children / clauses) — the frozen models are otherwise strict (no coercion) by construction.
    if isinstance(data.get("saved_filters"), list):
        schedule_kwargs["saved_filters"] = tuple(
            SavedFilter.model_validate(f, strict=False)
            for f in data["saved_filters"]
            if isinstance(f, dict)
        )
    if isinstance(data.get("saved_groups"), list):
        schedule_kwargs["saved_groups"] = tuple(
            SavedGroup.model_validate(g, strict=False)
            for g in data["saved_groups"]
            if isinstance(g, dict)
        )
    if isinstance(data.get("resources"), list):
        schedule_kwargs["resources"] = tuple(
            _resource(r) for r in data["resources"] if isinstance(r, dict)
        )
    # The PROJECT calendar is the explicit "calendar" object when present; "calendars" is the full
    # per-task registry. Older saves carried only a single-entry "calendars" — first-entry remains
    # the fallback for them. Never assume calendars[0] IS the project calendar on a multi-calendar
    # file: a strict model_dump lists the registry in uid order, and picking [0] silently swapped
    # the project calendar (every duration/day conversion shifted — QC audit D9).
    if isinstance(data.get("calendar"), dict):
        schedule_kwargs["calendar"] = _calendar(data["calendar"])
        if calendars:
            schedule_kwargs["calendars"] = tuple(calendars)
    elif calendars:
        schedule_kwargs["calendar"] = calendars[0]
        schedule_kwargs["calendars"] = tuple(calendars)
    # ADR-0310 §5, applied AFTER the project calendar is resolved (the precondition is a
    # property of the pair, not of the start alone). A saved file that already went through
    # this on its first import is unchanged here, so re-opening a save is idempotent.
    project_calendar = schedule_kwargs.get("calendar")
    saved_notes = data.get("import_notes")
    notes: tuple[str, ...] = (
        tuple(n for n in saved_notes if isinstance(n, str)) if isinstance(saved_notes, list) else ()
    )
    schedule_kwargs["project_start"], anchor_note = anchored_project_start(
        project_start,
        project_calendar if isinstance(project_calendar, Calendar) else Calendar(),
        source="JSON schedule",
    )
    if anchor_note and anchor_note not in notes:
        notes = (*notes, anchor_note)
    if notes:
        schedule_kwargs["import_notes"] = notes
    return Schedule(**schedule_kwargs)


def _calendar_out(cal: Calendar) -> dict[str, Any]:
    # working_minutes_per_day is the exact round-trip value; hours_per_day stays for
    # human readability (the parser prefers the minute count)
    return {
        "uid": cal.uid,
        "name": cal.name,
        "hours_per_day": cal.working_minutes_per_day / 60,
        "working_minutes_per_day": cal.working_minutes_per_day,
        # project-level duration-scale properties (ADR-0354/0355); None = the source didn't say
        "declared_minutes_per_day": cal.declared_minutes_per_day,
        "minutes_per_week": cal.minutes_per_week,
        "days_per_month": cal.days_per_month,
        "work_weekdays": list(cal.work_weekdays),
        # holidays / working-day exceptions / intraday segments round-trip exactly so a
        # re-opened file keeps the SSI driving-slack parity inputs (audit C1)
        "holidays": [d.isoformat() for d in cal.holidays],
        "working_days": [d.isoformat() for d in cal.working_days],
        "day_segments": [list(seg) for seg in cal.day_segments],
    }


def to_json_text(schedule: Schedule) -> str:
    """Serialize a schedule to the friendly JSON format (for 'Save .json'); re-openable.

    Lossless by contract: **every** model field round-trips except ``source_file`` (a runtime
    citation label the loader re-stamps from the file name) — a model-introspection guard test
    fails if a new field is added without a writer line. In particular the whole per-task
    ``calendars`` registry is written (Save .json used to keep only the project calendar, leaving
    ``Task.calendar_uid`` dangling and silently changing driving-slack numbers on reopen — QC
    audit D5), along with ``resources``, ``project_finish`` and ``baseline_finish`` (D10/D24).
    """

    def iso(value: dt.datetime | None) -> str | None:
        return value.isoformat() if value is not None else None

    out: dict[str, Any] = {
        "name": schedule.name,
        "project_start": schedule.project_start.isoformat(),
        # the project default calendar, then the FULL per-task registry (QC audit D5) — written
        # AS IS: an empty registry stays empty on reopen instead of growing a one-entry copy of the
        # project calendar the original never had (IMP-06, ADR-0467; the loader's older-save
        # fallback reads a lone ``calendars`` list only when no ``calendar`` object is present)
        "calendar": _calendar_out(schedule.calendar),
        "calendars": [_calendar_out(c) for c in schedule.calendars],
        "tasks": [],
        "relationships": [
            {
                "predecessor_id": r.predecessor_id,
                "successor_id": r.successor_id,
                "type": str(r.type),
                "lag_minutes": r.lag_minutes,
            }
            for r in schedule.relationships
        ],
    }
    if schedule.project_title is not None:
        out["project_title"] = schedule.project_title
    if schedule.company is not None:
        out["company"] = schedule.company
    if schedule.import_notes:
        out["import_notes"] = list(schedule.import_notes)
    if schedule.status_date is not None:
        out["status_date"] = schedule.status_date.isoformat()
    for finish_key, finish_val in (
        ("project_finish", schedule.project_finish),
        ("baseline_finish", schedule.baseline_finish),
    ):
        if finish_val is not None:
            out[finish_key] = finish_val.isoformat()
    if schedule.custom_field_labels:
        out["custom_field_labels"] = list(schedule.custom_field_labels)
    if schedule.custom_field_by_raw_name:
        out["custom_field_by_raw_name"] = [list(p) for p in schedule.custom_field_by_raw_name]
    if schedule.saved_filters:
        out["saved_filters"] = [f.model_dump(mode="json") for f in schedule.saved_filters]
    if schedule.saved_groups:
        out["saved_groups"] = [g.model_dump(mode="json") for g in schedule.saved_groups]
    if schedule.resources:
        out["resources"] = [
            {
                "unique_id": res.unique_id,
                "name": res.name,
                "type": str(res.type),
                "is_generic": res.is_generic,
                "max_units": res.max_units,
                "standard_rate": res.standard_rate,
                "overtime_rate": res.overtime_rate,
                "calendar_uid": res.calendar_uid,
            }
            | (
                {}
                if not res.availability
                else {
                    "availability": [
                        {
                            "available_from": iso(row.available_from),
                            "available_to": iso(row.available_to),
                            "units": row.units,
                        }
                        for row in res.availability
                    ]
                }
            )
            for res in schedule.resources
        ]
    for t in schedule.tasks:
        task: dict[str, Any] = {
            "unique_id": t.unique_id,
            "name": t.name,
            "duration_minutes": t.duration_minutes,
            "duration_is_elapsed": t.duration_is_elapsed,
        }
        if t.percent_complete:
            task["percent_complete"] = t.percent_complete
        if t.resource_names:
            task["resource_names"] = list(t.resource_names)
        if t.resource_ids:
            task["resource_ids"] = list(t.resource_ids)
        if t.resource_assignments:
            task["resource_assignments"] = [
                {"resource_id": a.resource_id, "work_minutes": a.work_minutes, "units": a.units}
                | (
                    {}
                    if a.remaining_work_minutes is None
                    else {"remaining_work_minutes": a.remaining_work_minutes}
                )
                | ({} if a.start is None else {"start": a.start.isoformat()})
                | ({} if a.finish is None else {"finish": a.finish.isoformat()})
                | (
                    {}
                    if not a.leveling_delay_minutes
                    else {"leveling_delay_minutes": a.leveling_delay_minutes}
                )
                | (
                    {}
                    if not a.work_pieces
                    else {
                        "work_pieces": [
                            {
                                "start": piece.start.isoformat(),
                                "finish": piece.finish.isoformat(),
                                "work_minutes": piece.work_minutes,
                            }
                            for piece in a.work_pieces
                        ]
                    }
                )
                | (
                    {}
                    if not a.baseline_cost_pieces
                    else {
                        "baseline_cost_pieces": [
                            {
                                "start": piece.start.isoformat(),
                                "finish": piece.finish.isoformat(),
                                "cost": piece.cost,
                            }
                            for piece in a.baseline_cost_pieces
                        ]
                    }
                )
                | (
                    {}
                    if a.performed_work_seconds is None
                    else {"performed_work_seconds": a.performed_work_seconds}
                )
                | (
                    {}
                    if a.performed_overtime_seconds is None
                    else {"performed_overtime_seconds": a.performed_overtime_seconds}
                )
                | ({} if a.baseline_cost is None else {"baseline_cost": a.baseline_cost})
                | ({} if a.actual_cost is None else {"actual_cost": a.actual_cost})
                for a in t.resource_assignments
            ]
        # every field the parser reads is written back: a Save .json round-trip must not
        # silently demote milestones/summaries or drop WBS, durations, or costs
        if t.wbs is not None:  # an empty-string WBS is a value, not an absence (QC audit D24)
            task["wbs"] = t.wbs
        if t.is_milestone:
            task["is_milestone"] = True
        if t.is_summary:
            task["is_summary"] = True
        if t.is_manual:
            task["is_manual"] = True
        if t.is_estimated_duration:
            task["is_estimated_duration"] = True
        if t.is_level_of_effort:
            task["is_level_of_effort"] = True
        # is_active defaults True; emit only when False so a deactivated task survives a
        # round-trip (re-activating it silently would defeat the inactive-task exclusion — ADR-0128)
        if not t.is_active:
            task["is_active"] = False
        if t.calendar_uid is not None:
            task["calendar_uid"] = t.calendar_uid
        # the scheduling-type / resource-calendar / leveling inputs (ADR-0474): defaults omitted
        if t.task_type is not TaskType.FIXED_UNITS:
            task["task_type"] = str(t.task_type)
        if t.ignore_resource_calendar:
            task["ignore_resource_calendar"] = True
        if t.leveling_delay_minutes:
            task["leveling_delay_minutes"] = t.leveling_delay_minutes
        if t.outline_level:
            task["outline_level"] = t.outline_level
        if t.outline_number is not None:
            task["outline_number"] = t.outline_number
        if t.priority is not None:
            task["priority"] = t.priority
        if t.physical_percent_complete is not None:
            task["physical_percent_complete"] = t.physical_percent_complete
        # stored, progress-aware Total Slack / Critical flag — preferred over recomputed CPM float
        # for Acumen parity (effective_total_float / is_effective_critical); MUST survive Save .json
        if t.stored_total_float_minutes is not None:
            task["stored_total_float_minutes"] = t.stored_total_float_minutes
        if t.stored_is_critical is not None:
            task["stored_is_critical"] = t.stored_is_critical
        if t.custom_fields:
            task["custom_fields"] = [[k, v] for k, v in t.custom_fields]
        if t.notes is not None:
            task["notes"] = t.notes
        if t.remaining_duration_minutes is not None:
            task["remaining_duration_minutes"] = t.remaining_duration_minutes
        if t.baseline_duration_minutes is not None:
            task["baseline_duration_minutes"] = t.baseline_duration_minutes
        if t.cost is not None:
            task["cost"] = t.cost
        if t.actual_cost is not None:
            task["actual_cost"] = t.actual_cost
        if t.budgeted_cost:
            task["budgeted_cost"] = t.budgeted_cost
        if t.work_minutes is not None:
            task["work_minutes"] = t.work_minutes
        if t.actual_work_minutes is not None:
            task["actual_work_minutes"] = t.actual_work_minutes
        if t.baseline_work_minutes is not None:
            task["baseline_work_minutes"] = t.baseline_work_minutes
        for field in _DATE_FIELDS:
            value = iso(getattr(t, field))
            if value is not None:
                task[field] = value
        if t.constraint_type is not ConstraintType.ASAP:
            task["constraint_type"] = str(t.constraint_type)
        out["tasks"].append(task)
    return json.dumps(out, indent=2)
