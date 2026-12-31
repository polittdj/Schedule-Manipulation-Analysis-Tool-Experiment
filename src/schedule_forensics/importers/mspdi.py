"""MSPDI (MS Project Data Interchange XML) importer → the M2 domain model.

Parses a Microsoft Project ``.xml`` (MSPDI) document into a frozen, UniqueID-keyed
:class:`~schedule_forensics.model.schedule.Schedule`. This is the parity-critical
ingestion path: at M4 the vendored MPXJ runner converts native ``.mpp`` to MSPDI and
feeds it straight through here, so every field the DCMA/EVM/forensic metrics read has
a typed home (M5-M11). No conversion, no network — only the standard-library
``xml.etree.ElementTree`` parser (the CUI egress guard stays green).

**Security:** MSPDI files arrive from outside the tool (CUI), so any document carrying a
DTD or entity declaration — the precondition for both XXE and "billion laughs" expansion —
is rejected, making the stdlib parser safe on untrusted input (see ADR-0008): first by a
search of the text for the keyword, then (ADR-0550) by expat's own document-type callback,
which sees what the parser parses in whatever encoding expat settles on, and stops the parse at
the declaration's first byte.

**The text (ADR-0558).** A file's bytes become text only through :func:`decode_mspdi_bytes`:
UTF-8 or UTF-16 where the mark, the bytes and the XML declaration establish it, every other case
refused by name — never a replacement character. :func:`parse_mspdi_text` refuses a NUL, the
trace of UTF-16 or UTF-32 read as UTF-8 and the one way a ``str`` can make expat re-read its
text as UTF-16, so the keyword search and expat read the same text.

**UniqueID is the sole identity.** Tasks/resources are keyed by ``UID``; relationships
reference endpoints by ``UID`` only. A duplicate UID makes the schedule *unconstructable*
(the model validators raise) → :class:`ImporterError`.

**Real-world tolerance (matching the XER importer):** a genuine MS Project export carries
constructs the curated parity files never do — **external / cross-project predecessor
links** (to a master/sub-project UID not in this file), self-referential or duplicate
links, **ALAP** constraints (out of scope for the early-date CPM), and date-requiring
constraints with the date cleared. These are *valid* schedule states, not corruption, so
they are normalized on import (links dropped, those constraints collapsed to ASAP) and
logged by count — never silently changing a parity-relevant value of a well-formed file.
"""

from __future__ import annotations

import datetime as dt
import logging
import os
import re
import xml.etree.ElementTree as ET  # nosec B405  # builds the tree only; _parse_document parses
from decimal import ROUND_HALF_UP, Decimal
from xml.parsers import expat

import pydantic

from schedule_forensics.importers._common import (
    DATE_REQUIRING_CONSTRAINTS,
    anchored_project_start,
    clamped_percent_or_none,
    decimal_digits,
    dominant_day_minutes,
    parse_percent,
    weekday_from_source,
    working_time_span,
)
from schedule_forensics.model import (
    Assignment,
    AvailabilityPeriod,
    Calendar,
    ConstraintType,
    CostPiece,
    Relationship,
    RelationshipType,
    Resource,
    ResourceType,
    Schedule,
    Task,
    TaskType,
    WorkPiece,
)
from schedule_forensics.model.resource import units_in_effect, value_in_effect
from schedule_forensics.model.source_values import (
    ImporterError,
    iso_duration_to_exact_minutes,
    iso_duration_to_minutes,
    parse_datetime,
    parse_float,
)
from schedule_forensics.model.units import MINUTES_PER_DAY

logger = logging.getLogger("schedule_forensics.importers.mspdi")

# --- source enum maps (MS Project standard codes) ---------------------------------

#: MSPDI ``Task/DurationFormat`` codes meaning ELAPSED time (em/eh/ed/ew/emo/e%,
#: plus their "?" estimated variants) — wall-clock durations that ignore calendars.
_ELAPSED_DURATION_FORMATS = frozenset({4, 6, 8, 10, 12, 20, 36, 38, 40, 42, 44, 52})

#: MSPDI ``Task/ConstraintType`` numeric code → model constraint.
_CONSTRAINT_BY_CODE: dict[int, ConstraintType] = {
    0: ConstraintType.ASAP,
    1: ConstraintType.ALAP,
    2: ConstraintType.MSO,
    3: ConstraintType.MFO,
    4: ConstraintType.SNET,
    5: ConstraintType.SNLT,
    6: ConstraintType.FNET,
    7: ConstraintType.FNLT,
}

#: MSPDI ``PredecessorLink/Type`` numeric code → model link type.
_RELATIONSHIP_BY_CODE: dict[int, RelationshipType] = {
    0: RelationshipType.FF,
    1: RelationshipType.FS,
    2: RelationshipType.SF,
    3: RelationshipType.SS,
}

#: MSPDI ``Task/Type`` numeric code → the scheduling type (0 fixed units, 1 fixed duration,
#: 2 fixed work); absent = MS Project's default (ADR-0474).
_TASK_TYPE_BY_CODE: dict[int, TaskType] = {
    0: TaskType.FIXED_UNITS,
    1: TaskType.FIXED_DURATION,
    2: TaskType.FIXED_WORK,
}

#: MSPDI ``Resource/Type`` numeric code → model resource type.
#: SOURCE-PENDING (ADR-0008): confirm against a real export at M4/M9.
_RESOURCE_BY_CODE: dict[int, ResourceType] = {
    0: ResourceType.MATERIAL,
    1: ResourceType.WORK,
    2: ResourceType.COST,
}

#: MSPDI ``LinkLag`` is stored in tenths of a minute for time-unit ``LagFormat``s, so
#: ``LinkLag / 10`` is working minutes directly. For the PERCENT formats (19 / elapsed
#: 20) it is stored in tenths of a percent of the PREDECESSOR's duration instead —
#: ``FS+25%`` arrives as ``LinkLag=250, LagFormat=19``.
_LINKLAG_TENTHS_PER_MINUTE = Decimal(10)
_PERCENT_LAG_FORMATS = frozenset({19, 20})


# --- the text: UTF-8 or UTF-16, established — or refused by name (ADR-0558) ---------

#: What every encoding refusal tells the analyst to do: MS Project's own XML is UTF-8. Each
#: refusal is one line that fits the 160 characters the upload's notice shows (the upload loop of
#: ``web/routes_session.py``), so the remedy is never cut off.
_RESAVE = "Save it as XML again from Microsoft Project, which writes UTF-8"
#: The most of a declared encoding name a refusal repeats — the grammar sets no limit, and a
#: longer name would push the remedy out of the notice.
_NAME_SHOWN = 20

#: The byte-order marks this importer reads. UTF-32's are refused, and ``FF FE 00 00`` (UTF-32
#: little-endian) is tested before ``FF FE`` (UTF-16 little-endian), which it begins with.
_MARKS: tuple[tuple[bytes, str], ...] = (
    (b"\xef\xbb\xbf", "utf-8"),
    (b"\xfe\xff", "utf-16-be"),
    (b"\xff\xfe", "utf-16-le"),
)
_UTF32_MARKS = (b"\x00\x00\xfe\xff", b"\xff\xfe\x00\x00")
_UTF32_REFUSED = "MSPDI in UTF-32 is refused: this importer reads UTF-8 and UTF-16"

#: A codec as the analyst is told it; a UTF-16 byte order as a declaration may name it.
_CODEC_NAMES = {
    "utf-8": "UTF-8",
    "utf-16-le": "UTF-16 little-endian",
    "utf-16-be": "UTF-16 big-endian",
}
_UTF16_ORDERS = {"utf-16-le": "UTF-16LE", "utf-16-be": "UTF-16BE"}
_NON_ASCII = re.compile(rb"[\x80-\xff]")

_XML_S = "[ \t\r\n]"  # XML 1.0 production [3] S
_XML_EQ = f"{_XML_S}*={_XML_S}*"  # [25] Eq
_XML_ENC_NAME = "[A-Za-z][A-Za-z0-9._-]*"  # [81] EncName
#: XML 1.0 [23] XMLDecl, whole: [24] VersionInfo, then [80] EncodingDecl and [32] SDDecl, each
#: optional and in that order, then ``S? '?>'``.
_XML_DECLARATION = re.compile(
    rf"<\?xml{_XML_S}+version{_XML_EQ}(?:\"1\.[0-9]+\"|'1\.[0-9]+')"
    rf"(?:{_XML_S}+encoding{_XML_EQ}(?:\"(?P<dq>{_XML_ENC_NAME})\"|'(?P<sq>{_XML_ENC_NAME})'))?"
    rf"(?:{_XML_S}+standalone{_XML_EQ}(?:\"(?:yes|no)\"|'(?:yes|no)'))?"
    rf"{_XML_S}*\?>"
)


def _refused(situation: str) -> ImporterError:
    """An encoding refusal: the situation by name, then what to do about it."""
    return ImporterError(f"{situation}. {_RESAVE}.")


def _shown(declared: str) -> str:
    """A declared encoding name as a refusal repeats it: at most :data:`_NAME_SHOWN` characters."""
    if len(declared) <= _NAME_SHOWN:
        return declared
    return declared[: _NAME_SHOWN - 3] + "..."


def decode_mspdi_bytes(data: bytes) -> str:
    """The text of an MSPDI file's bytes — or :class:`ImporterError` naming why it is not read.

    XML 1.0 requires every processor to read UTF-8 and UTF-16 (§4.3.3), and this importer reads
    exactly those two, where the bytes establish them (ADR-0558):

    - **A byte-order mark decides:** ``EF BB BF`` UTF-8; ``FE FF`` / ``FF FE`` UTF-16 big- /
      little-endian (the mark is not part of the text); ``00 00 FE FF`` / ``FF FE 00 00`` UTF-32,
      refused. A declaration naming another encoding contradicts the mark: refused.
    - **No mark, a ``00`` among the first two bytes:** UTF-16 in that byte order — UTF-32 or
      UCS-4, refused, when both are ``00`` or three of the first four are. Read only when its XML
      declaration names UTF-16, or UTF-16LE / UTF-16BE agreeing with the order — XML 1.0 reads an
      entity with neither a mark nor an encoding declaration as UTF-8, so a UTF-16 file with
      neither is refused, never guessed.
    - **Otherwise the UTF-8 family:** UTF-8 when the declaration names UTF-8 or no encoding (or
      there is none); the ASCII it must then be when it names US-ASCII or ISO-8859-1 — every
      byte below ``0x80``, where all three readings agree — and refused when it names anything
      else (windows-1252, Shift_JIS, UTF-16 on 8-bit bytes, …).

    The declaration is read by XML 1.0's grammar; text that begins as one (``<?xml`` then a space
    or ``?``) but is not one is refused — nothing is guessed past it. Decoding is strict: a byte
    the encoding cannot decode is refused with its offset, never replaced. Each refusal names its
    situation and the remedy. This is the one decoder of every route a file's bytes take to
    :func:`parse_mspdi_text`: a file opened, a file uploaded, the converter's output.
    """
    if data[:4] in _UTF32_MARKS:
        raise _refused(_UTF32_REFUSED)
    by_mark = next(((codec, len(mark)) for mark, codec in _MARKS if data.startswith(mark)), None)
    if by_mark is not None:
        codec, start = by_mark
    elif data[:2] == b"\x00\x00" or data[:4].count(0) >= 3:
        raise _refused(_UTF32_REFUSED)
    elif len(data) >= 2 and (data[0] == 0) != (data[1] == 0):
        codec, start = ("utf-16-be" if data[0] == 0 else "utf-16-le"), 0
    else:
        codec, start = "utf-8", 0
    declared = _declared_encoding(data, start, codec)
    _require_established(data, codec, marked=by_mark is not None, declared=declared)
    try:
        return data[start:].decode(codec)
    except UnicodeDecodeError as exc:
        raise _refused(
            f"MSPDI is not valid {_CODEC_NAMES[codec]} at byte {start + exc.start}"
        ) from exc


def _declared_encoding(data: bytes, start: int, codec: str) -> str | None:
    """The encoding named by the XML declaration at ``start``, read in ``codec``: ``None`` when
    the text does not begin with one, ``""`` when it names no encoding. One more mark after the
    first is passed over, as expat passes it over when it parses the text."""
    unit = len("<".encode(codec))
    second_mark = "\ufeff".encode(codec)
    if data.startswith(second_mark, start):
        start += len(second_mark)
    if not data.startswith("<?xml".encode(codec), start):
        return None
    if data[start + 5 * unit : start + 6 * unit] not in {c.encode(codec) for c in " \t\r\n?"}:
        return None  # another processing instruction (``<?xml-stylesheet …?>``), not a declaration
    # The first "?>" closes it. In UTF-16 one that straddles two characters can come first only
    # when a character before it is not ASCII — which no declaration holds, so it is refused
    # either way (a split character does not decode; a whole one does not match the grammar).
    close = "?>".encode(codec)
    end = data.find(close, start)
    try:
        head = data[start : end + len(close)].decode(codec) if end >= 0 else ""
    except UnicodeDecodeError:
        head = ""
    found = _XML_DECLARATION.fullmatch(head)
    if found is None:
        raise _refused("MSPDI whose XML declaration cannot be read is refused")
    return found.group("dq") or found.group("sq") or ""


def _require_established(data: bytes, codec: str, *, marked: bool, declared: str | None) -> None:
    """Refuse, by name, an encoding the mark, the bytes and the declaration do not establish."""
    name = (declared or "").upper()  # "" = no declaration, or one that names no encoding
    if marked:
        agreeing = {"", "UTF-8"} if codec == "utf-8" else {"", "UTF-16", _UTF16_ORDERS[codec]}
        if name not in agreeing:
            raise _refused(
                f"MSPDI with a {_CODEC_NAMES[codec]} byte-order mark declaring "
                f"'{_shown(declared or '')}' is refused"
            )
        return
    if codec != "utf-8":
        if name in {"UTF-16", _UTF16_ORDERS[codec]}:
            return
        must = "MSPDI in UTF-16 without a byte-order mark must declare UTF-16"
        if declared is None:
            raise _refused(f"{must}; it has no XML declaration")
        if not declared:
            raise _refused(f"{must}; it declares no encoding")
        if name in {"UTF-16LE", "UTF-16BE"}:
            raise _refused(f"{must}; '{declared}' is the wrong order")
        raise _refused(f"{must}, not '{_shown(declared)}'")
    if name in {"", "UTF-8"}:
        return
    if name in {"US-ASCII", "ISO-8859-1"}:
        high = _NON_ASCII.search(data)
        if high is None:
            return
        raise _refused(
            f"MSPDI declaring the encoding '{declared}' is read only as ASCII; byte "
            f"{high.start()} is 0x{data[high.start()]:02X}"
        )
    if name in {"UTF-16", "UTF-16LE", "UTF-16BE"}:
        raise _refused(
            f"MSPDI declaring the encoding '{declared}' is refused: its bytes are not UTF-16"
        )
    raise _refused(
        f"MSPDI declaring the encoding '{_shown(declared or '')}' is refused: only UTF-8 and "
        "UTF-16 are read"
    )


def parse_mspdi(path: str | os.PathLike[str]) -> Schedule:
    """Parse an MSPDI ``.xml`` file at ``path`` into a :class:`Schedule`.

    The file name (not its path) becomes ``Schedule.source_file`` for citations. The bytes are
    decoded by :func:`decode_mspdi_bytes` (ADR-0558). Raises :class:`ImporterError` on any
    malformed input.
    """
    file_path = os.fspath(path)
    try:
        with open(file_path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        raise ImporterError(f"cannot read MSPDI file: {exc}") from exc
    return parse_mspdi_text(decode_mspdi_bytes(data), source_file=os.path.basename(file_path))


def parse_mspdi_text(text: str, *, source_file: str | None = None) -> Schedule:
    """Parse an MSPDI document already held as a string — decoded from a file's bytes by
    :func:`decode_mspdi_bytes`, which every route of the product uses.

    ``source_file`` is recorded on the schedule for citations. Raises
    :class:`ImporterError` if the document is not well-formed MSPDI or does not
    form a valid schedule, and (ADR-0558) for a text that holds a NUL (U+0000): no XML document
    can hold one, it is the trace of UTF-16 or UTF-32 read as UTF-8, and it is the one way a
    ``str`` makes expat re-read its text as UTF-16 (expat sniffs a ``00`` among the first two
    bytes even of the UTF-8 that ``pyexpat`` makes of a ``str``).
    """
    nul = text.find("\x00")
    if nul >= 0:
        raise _refused(f"MSPDI that holds a NUL character (U+0000) at character {nul} is refused")
    root = _parse_document(text)
    _strip_namespaces(root)
    if root.tag != "Project":
        raise ImporterError(
            f"not an MSPDI document (root element is {root.tag!r}, expected 'Project')"
        )

    project_start = parse_datetime(_text(root, "StartDate"))
    if project_start is None:
        raise ImporterError("MSPDI is missing a usable Project/StartDate")

    # ADR-0310 §5: the offset ↔ datetime conversion only holds while a full working day fits
    # inside the calendar day it starts in, so the anchor is enforced here rather than left for
    # every downstream consumer to re-derive. Normalises or rejects; never merely warns.
    project_calendar = _parse_project_calendar(root)  # ADR-0028; defaults on any surprise

    # Project-level duration-scale properties (ADR-0354; hardened ADR-0355): MinutesPerDay /
    # MinutesPerWeek / DaysPerMonth feed the MPXJ-conformant duration literals in saved
    # filters. Absent, zero, or NEGATIVE values stay None (model_copy bypasses the model's
    # gt=0 validation, so the sanitizing happens HERE — a malformed document must not invert
    # week/year thresholds); consumers fall back to MPXJ's own defaults, never a guess.
    def _positive(tag: str) -> int | None:
        v = _int(root, tag)
        return v if v is not None and v > 0 else None

    mpd_prop = _positive("MinutesPerDay")
    mpw = _positive("MinutesPerWeek")
    dpm = _positive("DaysPerMonth")
    if mpd_prop or mpw or dpm:
        project_calendar = project_calendar.model_copy(
            update={
                "declared_minutes_per_day": mpd_prop,
                "minutes_per_week": mpw,
                "days_per_month": dpm,
            }
        )
    project_start, anchor_note = anchored_project_start(
        project_start, project_calendar, source="MSPDI"
    )
    if anchor_note:
        logger.warning("%s", anchor_note)

    # the schedule's own "now" (ADR-0506, R-63): a resource's time-varying tables resolve at the
    # status date, else the project start — never at the converter's wall clock
    status_date = parse_datetime(_text(root, "StatusDate"))
    resources = _parse_resources(root, status_date or project_start)
    resource_name_by_uid = {res.unique_id: res.name for res in resources}
    assigned_uids_by_task, assigned_names_by_task, assignments_by_task = _parse_assignments(
        root, resource_name_by_uid
    )
    ext_defs = _parse_extended_attribute_defs(root)
    raw_name_map = _parse_extended_attribute_raw_names(root)

    tasks: list[Task] = []
    raw_links: list[tuple[int, ET.Element]] = []
    tasks_el = root.find("Tasks")
    task_els = [] if tasks_el is None else tasks_el.findall("Task")
    # R-49 (ADR-0490) / R-62 (ADR-0507): the file carries the element somewhere — so EVERY absent
    # one is a zero the vendored writer dropped, never an unknown (see _stored_slack_minutes)
    file_carries_slack = any(el.find("TotalSlack") is not None for el in task_els)
    for task_el in task_els:
        if _text(task_el, "IsNull") == "1":
            continue  # an explicitly null placeholder row (not a real activity)
        task = _parse_task(
            task_el,
            assigned_uids_by_task,
            assigned_names_by_task,
            assignments_by_task,
            ext_defs,
            file_carries_slack=file_carries_slack,
        )
        tasks.append(task)
        raw_links.extend((task.unique_id, el) for el in task_el.findall("PredecessorLink"))

    # the selectable custom fields: those actually populated on ≥1 task, in project-declared order
    # (so the picker shows only fields with data, not every empty Text/Number slot the file holds).
    populated = {label for t in tasks for label, _ in t.custom_fields}
    custom_field_labels = tuple(
        dict.fromkeys(label for label in ext_defs.values() if label in populated)
    )

    # links resolve after all tasks parse: a percent lag is a share of the PREDECESSOR's
    # duration, and predecessors can appear later in the file than their successors
    durations = {t.unique_id: t.duration_minutes for t in tasks}
    relationships = _in_file_links(_build_links(raw_links, durations), {t.unique_id for t in tasks})

    project_finish = parse_datetime(_text(root, "FinishDate"))
    baseline_finish = _project_baseline_finish(root)
    # the real document Title (for grouping files into Projects) — None when the file carries none,
    # kept distinct from ``name`` which falls back to <Name>/filename
    project_title = _text(root, "Title")
    # the document Company (site/installation signal for the Portfolio rollup, ADR-0260) —
    # None when absent, never guessed from any other field
    company = _text(root, "Company")
    name = project_title or _text(root, "Name") or (source_file or "Untitled")

    try:
        return Schedule(
            name=name,
            project_title=project_title,
            company=company,
            source_file=source_file,
            project_start=project_start,
            project_finish=project_finish,
            status_date=status_date,
            baseline_finish=baseline_finish,
            calendar=project_calendar,
            # per-task calendars (ADR-0118) + assigned resources' off-pattern calendars (ADR-0474)
            calendars=parse_calendar_registry(
                root, tuple(tasks), tuple(resources), project_calendar
            ),
            tasks=tuple(tasks),
            relationships=tuple(relationships),
            resources=tuple(resources),
            custom_field_labels=custom_field_labels,
            custom_field_by_raw_name=tuple(raw_name_map.items()),
            import_notes=(anchor_note,) if anchor_note else (),
        )
    except pydantic.ValidationError as exc:
        raise ImporterError(f"MSPDI does not form a valid schedule: {exc}") from exc


# --- the XML guard (ADR-0550) -----------------------------------------------------

#: What a refused document type is told — the same words since ADR-0008, so a caller that
#: matches on "DTD or entity" still does.
_DECLARATION_REFUSED = "MSPDI with a DTD or entity declaration is rejected (XXE defense)"


def _refuse_declaration(*_args: object) -> None:
    """expat's document-type callback: an MS Project schedule never carries a DTD, and every
    entity declaration (internal, external or parameter) can only live inside one."""
    raise ImporterError(_DECLARATION_REFUSED)


def _parse_document(text: str) -> ET.Element:
    """Parse ``text`` into an element tree, refusing any document type declaration — twice.

    **The keyword test (ADR-0008), unchanged.** A text that spells ``<!DOCTYPE`` / ``<!ENTITY``
    anywhere — a comment or a CDATA section included — is refused before it is parsed. It stays
    for two reasons: hardening may refuse more, never less (removing it would READ documents this
    importer has always refused), and LODESTAR's reader refuses exactly what this importer
    refuses, keyword test included (pull request #738, its ruling G14).

    **Why a parser callback as well (ADR-0550).** The callers decoded a file's bytes as UTF-8, so
    a UTF-16 document with no byte-order mark arrived with a NUL between every character and the
    keyword test found nothing — while expat, which sniffs the first two bytes for UTF-16 even
    after Python declares a ``str`` to be UTF-8, decoded it, read the declaration and expanded its
    entities (measured: the title came back as the entity's text). The callback sees what the
    parser parses, whatever the encoding, and a callback that raises stops expat at once (measured
    on 3.11, 3.12 and 3.13: the parse ends at the declaration's first byte), so nothing is
    declared, expanded or built — independently of expat's own amplification limit. Since
    ADR-0558 every route decodes through :func:`decode_mspdi_bytes` and :func:`parse_mspdi_text`
    refuses a NUL before this function runs, so the keyword test sees the text expat parses; the
    callback stays as the parser's own layer, and still refuses such a text handed here directly.

    The tree is the one ``ET.fromstring`` built: the same C ``TreeBuilder``, the same ``}``
    namespace separator (tags arrive as ``uri}name`` and :func:`_strip_namespaces` drops the
    ``uri}`` either way), comments and processing instructions dropped. Measured identical on
    every tracked XML file and on the 23 MB reference conversion, and no slower.
    """
    if "<!DOCTYPE" in text or "<!ENTITY" in text:
        raise ImporterError(_DECLARATION_REFUSED)
    builder = ET.TreeBuilder()
    parser = expat.ParserCreate(None, "}")
    parser.buffer_text = True  # coalesce a text run before the builder (which joins runs too)
    parser.StartDoctypeDeclHandler = _refuse_declaration
    parser.StartElementHandler = builder.start
    parser.EndElementHandler = builder.end
    parser.CharacterDataHandler = builder.data
    try:
        parser.Parse(text, True)
    except expat.ExpatError as exc:  # the message ElementTree's ParseError carried, verbatim
        raise ImporterError(f"malformed MSPDI XML: {exc}") from exc
    except UnicodeError as exc:  # a str no encoder accepts (an unpaired surrogate)
        raise ImporterError(f"malformed MSPDI XML: {exc}") from exc
    return builder.close()


# --- element helpers --------------------------------------------------------------


def _strip_namespaces(root: ET.Element) -> None:
    """Drop the namespace from every tag — ``http://schemas.microsoft.com/project}`` as expat
    reports it (ADR-0550), or ``{…}`` as ElementTree's own parser wrote it."""
    for el in root.iter():
        if isinstance(el.tag, str) and "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]


def _text(parent: ET.Element, tag: str) -> str | None:
    """Return the stripped text of the first ``tag`` child, or ``None`` if absent/empty."""
    child = parent.find(tag)
    if child is None or child.text is None:
        return None
    stripped = child.text.strip()
    return stripped or None


def _int(parent: ET.Element, tag: str) -> int | None:
    """Parse an integer child element; ``None`` if absent. Raises on non-integer text."""
    raw = _text(parent, tag)
    if raw is None:
        return None
    try:
        return int(raw)
    except ValueError as exc:
        raise ImporterError(f"expected an integer for <{tag}>, got {raw!r}") from exc


def _cosmetic_int(parent: ET.Element, tag: str, default: int) -> int:
    """Parse an integer for a **cosmetic-only** field (e.g. OutlineLevel — Gantt indentation).

    A non-integer in such a field must NOT refuse the whole file (audit L7): the value is purely
    presentational, so a malformed entry falls back to ``default``. Identity / structural fields
    keep the loud :func:`_int` that raises."""
    raw = _text(parent, tag)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _bool(parent: ET.Element, tag: str, *, default: bool) -> bool:
    """MSPDI boolean; absent → ``default``. MS Project writes ``"1"``/``"0"`` but
    xsd:boolean also admits ``"true"``/``"false"``, which third-party exporters use."""
    raw = _text(parent, tag)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true"}


def _bool_or_none(parent: ET.Element, tag: str) -> bool | None:
    """MSPDI boolean that distinguishes *absent* (``None``) from ``0``/``1`` — so a metric
    can tell "the source tool did not provide this" from "the source says false"."""
    raw = _text(parent, tag)
    if raw is None:
        return None
    return raw.strip().lower() in {"1", "true"}


def _currency(parent: ET.Element, tag: str) -> float | None:
    """An MSPDI currency element → currency units (``None`` if absent). MS Project's XML stores
    every cost field in HUNDREDTHS of the currency unit (``<CurrencyDigits>2</CurrencyDigits>``):
    a $1,334.00 task is written ``<Cost>133400</Cost>``, and MPXJ's MSPDI writer multiplies by
    100 for the same reason. Read verbatim, every cost the tool showed from an MSPDI / ``.mpp``
    source was 100 times the file's figure — the operator's Hard_File_updated carried a BAC of
    $133,400 and an ACWP of $20,800 in the Fuse ribbon while the tool summed 13,340,000 and
    2,080,000 (ADR-0473). Ratios (SPI / CPI / TCPI) cancelled the scale; the task-info drawer's
    amounts and the JCL's dollar figures did not. A P6 XER carries real currency and is untouched.
    """
    raw = parse_float(_text(parent, tag))
    return None if raw is None else raw / 100.0


def _stored_slack_minutes(task_el: ET.Element, *, zero_when_absent: bool = False) -> int | None:
    """MSPDI ``Task/TotalSlack`` → working minutes (``None`` if absent — unless the caller has
    proven the absence is a dropped zero, ``zero_when_absent``). MS Project stores slack fields
    in **tenths of a minute** (verified against the goldens — stored ÷ 10 == recomputed CPM
    float on clean tasks); the engine's float axis is whole minutes (480/day).

    ``zero_when_absent`` (R-49, ADR-0490; widened by R-62, ADR-0507): the vendored MPXJ MSPDI
    writer OMITS a zero duration — ``printDurationInIntegerTenthsOfMinutes`` returns null for a
    null duration and for one whose value is ``0.0`` (the bytecode). MPXJ's Total Slack is itself
    computed from the file's stored Start Slack and Finish Slack (the MPP reader maps those two,
    never a total), by MS Project's own rule (the smaller of the two; a started task's finish
    slack). Measured over the 29 intake ``.mpp`` files (17,402 tasks): the element is absent for
    exactly the 7,095 tasks whose computed total is ``0.0`` — 5,466 completed activities, 583
    Critical incomplete ones, 1,046 summaries, no other class — and every completed activity
    stores the pair (0, 0). So the caller passes it whenever the FILE carries ``TotalSlack``
    somewhere (a writer that never emits the element dropped nothing); a task's class is not the
    evidence, the writer's rule is. ADR-0490 had bounded the inference to ``Critical`` tasks and
    priced the rest as R-62; a completed activity read ``None`` (an em-dash) where MS Project
    shows ``0d``."""
    raw = _int(task_el, "TotalSlack")
    if raw is None:
        return 0 if zero_when_absent else None
    return round(raw / 10)


# --- calendar ---------------------------------------------------------------------

#: Defensive cap when expanding one exception date range into holidays — real holiday
#: ranges are days long; a malformed multi-decade range must not balloon the model.
_MAX_EXCEPTION_RANGE_DAYS = 366


def _parse_project_calendar(root: ET.Element) -> Calendar:
    """``Project/CalendarUID`` → the model :class:`Calendar` (ADR-0028).

    Reads the project calendar's working weekdays, its dominant per-day working-minute
    total, and its non-working exceptions (holidays). A derived calendar with no day
    pattern of its own walks its base chain (cycle-safe); exceptions collect across the
    chain. The engine models ONE schedule-level calendar with one contiguous block per
    day, so varying day lengths use the dominant total and per-task/per-resource
    calendars stay out of scope (both documented). Any structural surprise degrades to
    the standard 8h/Mon-Fri default with a logged note — a bad calendar must never sink
    an otherwise valid schedule (the Law-2 tolerance posture).
    """
    try:
        return _project_calendar(root)
    except Exception:
        logger.warning("unreadable project calendar; using the standard 8h/Mon-Fri default")
        return Calendar()


def _project_calendar(root: ET.Element) -> Calendar:
    """The project's calendar, or the 8h/Mon-Fri default **with a logged reason**.

    The caller's ``except`` handler logs when the calendar is structurally *unreadable*, but the
    UNRESOLVABLE cases below raise nothing and so used to default in total silence (audit
    2026-07-29, V4). That matters: a file can name a calendar UID that does not exist while
    *carrying* a real 10-hour calendar, and every duration-in-days figure downstream is then
    overstated by 25% with nothing in the log to tell the analyst why.
    """
    by_uid = _calendars_by_uid(root)
    target_uid = _text(root, "CalendarUID")
    if target_uid is None:
        logger.warning(
            "no project CalendarUID in the file; using the standard 8h/Mon-Fri default "
            "(%d calendar(s) present but none designated)",
            len(by_uid),
        )
        return Calendar()
    cal = _build_calendar(target_uid, by_uid)
    if cal is None:
        logger.warning(
            "project CalendarUID %r does not resolve to a readable calendar (%d present: %s); "
            "using the standard 8h/Mon-Fri default",
            target_uid,
            len(by_uid),
            ", ".join(sorted(by_uid)) or "none",
        )
        return Calendar()
    return cal


def _calendars_by_uid(root: ET.Element) -> dict[str, ET.Element]:
    """``<Calendars>`` indexed by UID string (the base-calendar chain resolves through this)."""
    calendars_el = root.find("Calendars")
    if calendars_el is None:
        return {}
    out: dict[str, ET.Element] = {}
    for el in calendars_el.findall("Calendar"):
        uid = _text(el, "UID")
        if uid is not None:
            out[uid] = el
    return out


def parse_calendar_registry(
    root: ET.Element,
    tasks: tuple[Task, ...],
    resources: tuple[Resource, ...] = (),
    project_calendar: Calendar | None = None,
) -> tuple[Calendar, ...]:
    """Every calendar an activity is scheduled on (plus the project calendar), UID-keyed.

    Task calendars feed the SSI driving-slack parity path (ADR-0118 — a link's free float is
    counted on the successor's own calendar) and the base CPM (ADR-0322). Since ADR-0474 the
    calendars of the WORK resources any task is assigned to are registered too — MS Project
    schedules an assignment on the resource's calendar, so the engine must resolve them by
    uid — but only when their working pattern differs from ``project_calendar``'s: a
    same-pattern resource calendar (the common derived "Resource X" calendar that inherits
    everything) schedules identically to the project calendar and would only clutter the
    registry the pages list. Best-effort: a calendar that won't parse is skipped, never
    sinking the file."""
    by_uid = _calendars_by_uid(root)
    needed: set[str] = set()
    proj = _text(root, "CalendarUID")
    if proj is not None:
        needed.add(proj)
    needed.update(str(t.calendar_uid) for t in tasks if t.calendar_uid is not None)
    out: dict[int, Calendar] = {}
    for uid in needed:
        try:
            cal = _build_calendar(uid, by_uid)
        except Exception:
            cal = None
        if cal is not None:
            out[cal.uid] = cal
    assigned = {a.resource_id for t in tasks for a in t.resource_assignments}
    resource_uids = {
        str(r.calendar_uid)
        for r in resources
        if r.calendar_uid is not None and r.unique_id in assigned and r.type is ResourceType.WORK
    } - needed
    project_key = None if project_calendar is None else project_calendar.working_pattern_key()
    for uid in resource_uids:
        try:
            cal = _build_calendar(uid, by_uid)
        except Exception:
            cal = None
        if cal is None or cal.uid in out:
            continue
        if project_key is not None and cal.working_pattern_key() == project_key:
            continue
        out[cal.uid] = cal
    return tuple(out[k] for k in sorted(out))


def _build_calendar(target_uid: str | None, by_uid: dict[str, ET.Element]) -> Calendar | None:
    """Parse one calendar (walking its base-calendar chain) into a model :class:`Calendar`.

    Holidays (``DayWorking=0`` exceptions) and extra working days (``DayWorking=1`` — a worked
    weekend or a recovered holiday) collect across the chain; the weekday pattern + intraday
    segments come from the first chain member that defines one. ``None`` if no usable weekday
    pattern is found. Per-task calendars feed the driving-slack parity (ADR-0118); the engine's
    other metrics still consume the single project calendar (ADR-0028).
    """
    cal_el = by_uid.get(target_uid) if target_uid is not None else None
    if cal_el is None or target_uid is None:
        return None

    # the base-calendar chain: this calendar first, then its bases (cycle-safe; the "-1" base
    # UID of a base calendar resolves to nothing and ends the walk)
    chain: list[ET.Element] = []
    seen: set[str] = set()
    cursor: ET.Element | None = cal_el
    cursor_uid: str = target_uid
    while cursor is not None and cursor_uid not in seen:
        chain.append(cursor)
        seen.add(cursor_uid)
        base_uid = _text(cursor, "BaseCalendarUID")
        cursor = by_uid.get(base_uid) if base_uid is not None else None
        cursor_uid = base_uid or ""

    work_weekdays: set[int] = set()
    day_totals: list[int] = []
    segments_by_total: dict[int, tuple[tuple[int, int], ...]] = {}
    holidays: set[dt.date] = set()
    working: set[dt.date] = set()
    pattern_found = False
    for el in chain:
        weekdays_el = el.find("WeekDays")
        entries = [] if weekdays_el is None else weekdays_el.findall("WeekDay")
        # old-style exception entries (DayType 0 + TimePeriod) apply at every chain level
        for wd in entries:
            if (_int(wd, "DayType") or 0) != 0:
                continue
            sink = working if _bool(wd, "DayWorking", default=False) else holidays
            sink.update(_exception_range(wd.find("TimePeriod")))
        # the weekday pattern comes from the FIRST chain member that defines one (a
        # derived resource/project calendar without WeekDays inherits its base's week)
        day_entries = [wd for wd in entries if (_int(wd, "DayType") or 0) != 0]
        if day_entries and not pattern_found:
            pattern_found = True
            for wd in day_entries:
                weekday = weekday_from_source(_int(wd, "DayType") or 0)
                if weekday is None or not _bool(wd, "DayWorking", default=False):
                    continue
                work_weekdays.add(weekday)
                segments = tuple(
                    span
                    for wt in wd.iter("WorkingTime")
                    if (span := working_time_span(_text(wt, "FromTime"), _text(wt, "ToTime")))
                )
                minutes = sum(end - start for start, end in segments)
                if minutes <= 0:
                    # IMP-01: the file SAYS this day is working but declares no usable
                    # WorkingTimes (none at all, or only zero-length/inverted spans) — MS
                    # Project's "the default times". Weigh it in the census at exactly what
                    # the fallback below already declares it to be worth. Skipping it instead
                    # let a MINORITY explicit day win the census outright and rescale every
                    # duration-in-days figure in the file (a 4 h Monday among four default
                    # days yielded 240 min/day, displaying an 80 h task as 20 days, not 10).
                    day_totals.append(MINUTES_PER_DAY)
                    continue
                day_totals.append(minutes)
                # keep the segment layout of the dominant day length (resolved below) so
                # the driving-slack pass can honor intraday gaps (e.g. a lunch break)
                segments_by_total.setdefault(minutes, tuple(sorted(segments)))
        # modern exceptions, collected across the whole chain
        for exc in el.iter("Exception"):
            sink = working if _bool(exc, "DayWorking", default=False) else holidays
            occ = _int(exc, "Occurrences")
            sink.update(_exception_range(exc.find("TimePeriod"), occurrences=occ))

    if not work_weekdays:
        if pattern_found:
            return None  # a DECLARED week with no working day — genuinely unusable
        # No weekday pattern anywhere in the chain. MS Project semantics: a base calendar
        # without WeekDay 1-7 rows works the DEFAULT week (Mon-Fri at the default times) — the
        # file simply omits the implicit pattern and carries only its exceptions. Treating
        # "no pattern" as "unreadable" discarded the exceptions with it: the operator's
        # Starlight workbook stored its project calendar exactly this way, and all 112
        # holidays vanished while the engine reran on a naked Mon-Fri default (ADR-0430).
        logger.info(
            "calendar %r (%s) declares no weekday pattern; using the default Mon-Fri week and "
            "keeping its %d holiday / %d working exception day(s)",
            _text(cal_el, "Name") or "?",
            target_uid,
            len(holidays),
            len(working),
        )
        work_weekdays = set(range(5))
        day_totals.append(MINUTES_PER_DAY)
    # A DayWorking day with no WorkingTimes means "the default times" (480) in MS Project —
    # applied in the census loop above (IMP-01), which is the ONE place that rule now lives.
    # Every working weekday therefore contributes a positive total, so ``or MINUTES_PER_DAY``
    # is a type-narrowing floor here, not a second copy of the semantic: it is unreachable
    # while ``work_weekdays`` is non-empty, and the guard above already returned if it is not.
    minutes_per_day = dominant_day_minutes(day_totals) or MINUTES_PER_DAY
    # only carry intraday segments when they actually gap (a lunch break); a single
    # contiguous block is the legacy default and stays as () so nothing else changes
    segments = segments_by_total.get(minutes_per_day, ())
    day_segments = segments if len(segments) > 1 else ()
    # keep only working-day exceptions that a weekday-minus-holiday count would miss
    extra_working = tuple(
        sorted(d for d in working if d.weekday() not in work_weekdays or d in holidays)
    )
    return Calendar(
        uid=int(target_uid) if decimal_digits(target_uid.lstrip("-")) else 0,
        name=_text(cal_el, "Name") or "Standard",
        working_minutes_per_day=minutes_per_day,
        work_weekdays=tuple(sorted(work_weekdays)),
        # a weekend holiday is a no-op for the engine; keep the model lean
        holidays=tuple(sorted(h for h in holidays if h.weekday() in work_weekdays)),
        working_days=extra_working,
        day_segments=day_segments,
    )


def _exception_range(
    period_el: ET.Element | None, *, occurrences: int | None = None
) -> set[dt.date]:
    """A ``TimePeriod``'s ``FromDate``..``ToDate`` (inclusive) as dates, capped defensively.

    A **recurring** exception ("every Friday off", a yearly holiday) carries a TimePeriod
    spanning first..last occurrence — expanding that contiguously would erase whole months
    of working days. MS Project writes ``Occurrences``: a contiguous daily exception has
    occurrences == days-in-range; anything else is a recurrence pattern, which the
    single-block model cannot represent — skipped with a logged note (under-modeling is
    honest; fabricating weeks of holidays is not).
    """
    if period_el is None:
        return set()
    start = parse_datetime(_text(period_el, "FromDate"))
    finish = parse_datetime(_text(period_el, "ToDate"))
    if start is None or finish is None or finish < start:
        return set()
    days = (finish.date() - start.date()).days + 1
    if occurrences is not None and occurrences > 1 and occurrences != days:
        logger.info(
            "skipped a recurring calendar exception (%d occurrences over %d days — "
            "recurrence patterns are outside the single-block day model)",
            occurrences,
            days,
        )
        return set()
    days = min(days, _MAX_EXCEPTION_RANGE_DAYS)
    return {start.date() + dt.timedelta(days=i) for i in range(days)}


# --- task ------------------------------------------------------------------------


def _parse_extended_attribute_defs(root: ET.Element) -> dict[str, str]:
    """Map each custom field's ``FieldID`` → display label (``Alias`` when set, else ``FieldName``).

    MSPDI declares custom/extended fields once at the project level (``<ExtendedAttributes>``); each
    task then carries values keyed by ``FieldID``. The label is what the user picks fields by, so an
    operator-given alias (e.g. ``CA-WBS``) wins over the raw field name (``Text20``)."""
    defs: dict[str, str] = {}
    container = root.find("ExtendedAttributes")
    for ea in [] if container is None else container.findall("ExtendedAttribute"):
        field_id = _text(ea, "FieldID")
        if field_id is None:
            continue
        defs[field_id] = _text(ea, "Alias") or _text(ea, "FieldName") or field_id
    return defs


def _parse_extended_attribute_raw_names(root: ET.Element) -> dict[str, str]:
    """Map each custom field's raw ``FieldName`` (e.g. ``Text9``) → its stored label (``Alias`` when
    set, else the raw name).

    MS Project **filters/groups reference the raw name**, but each task stores custom values keyed
    by the label, so faithful filter/group evaluation (#10) needs this raw-name → label indirection
    (ADR-0231). Built from every declared extended-attribute def (not just the populated ones), so a
    referenced-but-empty field resolves to "absent" rather than "unknown"."""
    out: dict[str, str] = {}
    container = root.find("ExtendedAttributes")
    for ea in [] if container is None else container.findall("ExtendedAttribute"):
        field_name = _text(ea, "FieldName")
        if field_name is None:
            continue
        out[field_name] = _text(ea, "Alias") or field_name
    return out


def _task_custom_fields(
    task_el: ET.Element, ext_defs: dict[str, str]
) -> tuple[tuple[str, str], ...]:
    """The task's populated custom fields as ``(label, value)`` pairs (file order, dedup by label).

    A value whose ``FieldID`` has no project-level definition is skipped — it cannot be labelled."""
    out: list[tuple[str, str]] = []
    seen: set[str] = set()
    for ea in task_el.findall("ExtendedAttribute"):
        field_id = _text(ea, "FieldID")
        value = _text(ea, "Value")
        if field_id is None or value is None:
            continue
        label = ext_defs.get(field_id)
        if label is None or label in seen:
            continue
        seen.add(label)
        out.append((label, value))
    return tuple(out)


def _parse_task(
    task_el: ET.Element,
    assigned_uids_by_task: dict[int, tuple[int, ...]],
    assigned_names_by_task: dict[int, tuple[str, ...]],
    assignments_by_task: dict[int, tuple[Assignment, ...]],
    ext_defs: dict[str, str],
    *,
    file_carries_slack: bool = False,
) -> Task:
    uid = _int(task_el, "UID")
    if uid is None:
        raise ImporterError("a <Task> has no <UID> (UniqueID is the required identity key)")
    stored_critical = _bool_or_none(task_el, "Critical")

    constraint_code = _int(task_el, "ConstraintType")
    constraint_type = _CONSTRAINT_BY_CODE.get(constraint_code or 0, ConstraintType.ASAP)
    constraint_date = parse_datetime(_text(task_el, "ConstraintDate"))
    # Normalize two valid-but-unschedulable real-world constraint states the curated parity
    # files never contain (the CPM engine would otherwise refuse the whole schedule, Law 2):
    #   * ALAP — as-late-as-possible is out of scope for this early-date engine;
    #   * a date-requiring constraint whose date is missing/sentinel — meaningless.
    # Both collapse to ASAP (no constraint). ALAP/SNET/etc. are not "Hard Constraints" unless
    # dated, so the DCMA §B counts are unaffected for well-formed schedules.
    if constraint_type is ConstraintType.ALAP or (
        constraint_type in DATE_REQUIRING_CONSTRAINTS and constraint_date is None
    ):
        constraint_type = ConstraintType.ASAP
        constraint_date = None
    bl_start, bl_finish, bl_cost, bl_duration, bl_work = _primary_baseline(task_el)

    cal_uid = _int(task_el, "CalendarUID")
    if cal_uid is not None and cal_uid < 0:  # MSPDI writes -1 for "use the project calendar"
        cal_uid = None

    try:
        return Task(
            unique_id=uid,
            name=_text(task_el, "Name") or f"Task {uid}",
            wbs=_text(task_el, "WBS"),
            calendar_uid=cal_uid,
            outline_level=_cosmetic_int(task_el, "OutlineLevel", 0),
            outline_number=_text(task_el, "OutlineNumber"),
            priority=_priority(task_el),
            duration_minutes=iso_duration_to_minutes(_text(task_el, "Duration")),
            duration_is_elapsed=_int(task_el, "DurationFormat") in _ELAPSED_DURATION_FORMATS,
            is_estimated_duration=_bool(task_el, "Estimated", default=False),
            remaining_duration_minutes=_optional_minutes(task_el, "RemainingDuration"),
            baseline_duration_minutes=bl_duration,
            is_milestone=_bool(task_el, "Milestone", default=False),
            is_summary=_bool(task_el, "Summary", default=False) or uid == 0,
            is_level_of_effort=False,  # not represented in MSPDI (ADR-0008)
            is_active=_bool(task_el, "Active", default=True),
            is_manual=_bool(task_el, "Manual", default=False),
            constraint_type=constraint_type,
            constraint_date=constraint_date,
            deadline=parse_datetime(_text(task_el, "Deadline")),
            notes=_text(task_el, "Notes"),
            percent_complete=parse_percent(_text(task_el, "PercentComplete")),
            physical_percent_complete=clamped_percent_or_none(
                _text(task_el, "PhysicalPercentComplete")
            ),
            start=parse_datetime(_text(task_el, "Start")),
            finish=parse_datetime(_text(task_el, "Finish")),
            actual_start=parse_datetime(_text(task_el, "ActualStart")),
            actual_finish=parse_datetime(_text(task_el, "ActualFinish")),
            baseline_start=bl_start,
            baseline_finish=bl_finish,
            stop=parse_datetime(_text(task_el, "Stop")),
            resume=parse_datetime(_text(task_el, "Resume")),
            cost=_currency(task_el, "Cost"),
            actual_cost=_currency(task_el, "ActualCost"),
            budgeted_cost=bl_cost,
            work_minutes=_optional_minutes(task_el, "Work"),
            actual_work_minutes=_optional_minutes(task_el, "ActualWork"),
            baseline_work_minutes=bl_work,
            resource_names=assigned_names_by_task.get(uid, ()),
            resource_ids=assigned_uids_by_task.get(uid, ()),
            resource_assignments=assignments_by_task.get(uid, ()),
            task_type=_TASK_TYPE_BY_CODE.get(_int(task_el, "Type") or 0, TaskType.FIXED_UNITS),
            ignore_resource_calendar=_bool(task_el, "IgnoreResourceCalendar", default=False),
            # tenths of a minute in the file (like LinkLag); a negative value is meaningless
            leveling_delay_minutes=max(0, (_int(task_el, "LevelingDelay") or 0) // 10),
            stored_total_float_minutes=_stored_slack_minutes(
                task_el, zero_when_absent=file_carries_slack
            ),
            stored_is_critical=stored_critical,
            custom_fields=_task_custom_fields(task_el, ext_defs),
        )
    except pydantic.ValidationError as exc:
        raise ImporterError(f"task UID {uid} is invalid: {exc}") from exc


def _priority(task_el: ET.Element) -> int | None:
    """MS Project ``<Priority>`` (0-1000), or ``None`` when absent/garbled.

    Cosmetic (grouping/leveling display) — a malformed value must never sink the file, and an
    out-of-range one is clamped rather than refused (MSP itself clamps to the 0-1000 scale).
    """
    raw = _text(task_el, "Priority")
    if raw is None:
        return None
    try:
        return min(1000, max(0, int(raw)))
    except ValueError:
        return None


def _optional_minutes(parent: ET.Element, tag: str) -> int | None:
    """ISO-8601 duration child → minutes, or ``None`` when the element is absent."""
    raw = _text(parent, tag)
    return None if raw is None else iso_duration_to_minutes(raw)


def _primary_baseline(
    task_el: ET.Element,
) -> tuple[dt.datetime | None, dt.datetime | None, float, int | None, int | None]:
    """Primary baseline (``Number == 0``, else the first) → start / finish / cost / duration / work.

    Baseline cost is the budget-at-completion (BAC) basis for EVM; absent → ``0.0``
    (the model's ``budgeted_cost`` default; never fabricated). Baseline work is the DCMA-10
    "Resources" discriminator (ADR-0280); absent → ``None`` (never assumed 0).
    """
    chosen: ET.Element | None = None
    for bl in task_el.findall("Baseline"):
        if _text(bl, "Number") == "0":
            chosen = bl
            break
        if chosen is None:
            chosen = bl
    if chosen is None:
        return None, None, 0.0, None, None
    cost = _currency(chosen, "Cost")
    duration = _optional_minutes(chosen, "Duration")
    work = _optional_minutes(chosen, "Work")
    return (
        parse_datetime(_text(chosen, "Start")),
        parse_datetime(_text(chosen, "Finish")),
        # the BAC basis cannot be negative (EV is never earned against a negative budget);
        # a negative baseline cost (a credit) clamps to 0 rather than rejecting the file
        max(0.0, cost) if cost is not None else 0.0,
        duration,
        work,
    )


def _project_baseline_finish(root: ET.Element) -> dt.datetime | None:
    """Latest non-summary task baseline finish — the project baseline finish (CPLI basis)."""
    tasks_el = root.find("Tasks")
    finishes: list[dt.datetime] = []
    for task_el in [] if tasks_el is None else tasks_el.findall("Task"):
        # mirror the model's effective-summary rule (`is_summary or uid == 0`, :531): a UID-0
        # project-summary row whose XML omits <Summary> must NOT leak its project-spanning
        # rollup baseline into the CPLI basis (audit M4).
        if _bool(task_el, "Summary", default=False) or _int(task_el, "UID") == 0:
            continue
        # an INACTIVE task is out of the schedule (MS Project excludes it from every rollup, and
        # so does the whole engine — CPM/metrics/driving-slack); a late baseline finish on an
        # inactive row must not inflate the project baseline finish either (else the CPLI basis
        # disagrees with the network the rest of the tool computes on).
        if not _bool(task_el, "Active", default=True):
            continue
        _, bl_finish, _, _, _ = _primary_baseline(task_el)
        if bl_finish is not None:
            finishes.append(bl_finish)
    return max(finishes) if finishes else None


# --- relationships ---------------------------------------------------------------


def _build_links(
    raw_links: list[tuple[int, ET.Element]], pred_durations: dict[int, int]
) -> list[Relationship]:
    """``(successor_uid, <PredecessorLink>)`` pairs → :class:`Relationship` edges."""
    links: list[Relationship] = []
    for successor_uid, link_el in raw_links:
        predecessor_uid = _int(link_el, "PredecessorUID")
        if predecessor_uid is None:
            raise ImporterError(
                f"a <PredecessorLink> on task {successor_uid} has no <PredecessorUID>"
            )
        if predecessor_uid == successor_uid:
            continue  # a self-referential link is meaningless; drop it (the model forbids it)
        type_code = _int(link_el, "Type")
        link_type = _RELATIONSHIP_BY_CODE.get(
            1 if type_code is None else type_code, RelationshipType.FS
        )
        if _int(link_el, "LagFormat") in _PERCENT_LAG_FORMATS:
            lag = _percent_lag_to_minutes(
                _text(link_el, "LinkLag"), pred_durations.get(predecessor_uid, 0)
            )
        else:
            lag = _link_lag_to_minutes(_text(link_el, "LinkLag"))
        try:
            links.append(
                Relationship(
                    predecessor_id=predecessor_uid,
                    successor_id=successor_uid,
                    type=link_type,
                    lag_minutes=lag,
                )
            )
        except pydantic.ValidationError as exc:
            raise ImporterError(
                f"invalid logic link {predecessor_uid}->{successor_uid}: {exc}"
            ) from exc
    return links


def _in_file_links(relationships: list[Relationship], task_uids: set[int]) -> list[Relationship]:
    """Keep only logic links whose endpoints are both activities in *this* file.

    Real MS Project exports carry **external / cross-project** predecessor links (to a
    master or sub-project's UID) and occasional self-referential or duplicate links. The
    CPM engine already ignores edges whose endpoints are outside the task set, but the
    strict :class:`Schedule` model would reject the whole schedule — so a single external
    link sank an otherwise valid file. We drop those links here (matching the XER
    importer's existing cross-project handling) and log the count (no CUI — a number only).
    """
    kept: list[Relationship] = []
    seen: set[tuple[int, int, RelationshipType]] = set()
    dropped = 0
    for r in relationships:
        # KNOWN APPROXIMATION (audit L11): duplicate links differing ONLY by lag collapse to the
        # first occurrence (file order) — dedup keys on (pred, succ, type), matching the XER
        # importer. MSP itself forbids exact same-pair duplicates in the UI, so a real export
        # carries them only via XML editing; negligible impact, documented rather than modelled.
        key = (r.predecessor_id, r.successor_id, r.type)
        if (
            r.predecessor_id not in task_uids
            or r.successor_id not in task_uids
            or r.predecessor_id == r.successor_id
            or key in seen
        ):
            dropped += 1
            continue
        seen.add(key)
        kept.append(r)
    if dropped:
        logger.info(
            "dropped %d logic link(s) not resolvable within this file "
            "(external/cross-project, self-referential, or duplicate)",
            dropped,
        )
    return kept


def _link_lag_to_minutes(value: str | None) -> int:
    """MSPDI ``LinkLag`` (tenths of a minute, sign preserved) → working minutes."""
    tenths = _lag_tenths(value)
    return int((tenths / _LINKLAG_TENTHS_PER_MINUTE).to_integral_value(rounding="ROUND_HALF_UP"))


def _percent_lag_to_minutes(value: str | None, pred_duration_minutes: int) -> int:
    """``LinkLag`` under a percent ``LagFormat`` (tenths of a percent of the predecessor's
    duration, sign preserved) → working minutes. ``FS+25%`` on a 10-day predecessor is
    1 200 minutes, not the 25 "minutes" a tenths-of-a-minute reading would fabricate."""
    tenths_of_pct = _lag_tenths(value)
    share = tenths_of_pct / Decimal(1000)  # tenths of a percent -> fraction
    return int((share * pred_duration_minutes).to_integral_value(rounding="ROUND_HALF_UP"))


def _lag_tenths(value: str | None) -> Decimal:
    if value is None or not value.strip():
        return Decimal(0)
    try:
        tenths = Decimal(value.strip())
    except (ValueError, ArithmeticError) as exc:
        raise ImporterError(f"unparseable <LinkLag>: {value!r}") from exc
    return tenths if tenths.is_finite() else Decimal(0)  # NaN/Infinity are data noise


# --- resources & assignments -----------------------------------------------------


def _parse_resources(root: ET.Element, as_of: dt.datetime) -> list[Resource]:
    """``Project/Resources/Resource`` → :class:`Resource` list (blank-name rows skipped).

    ``as_of`` is the schedule's own "now" — the status date, else the project start — at which a
    resource's time-varying tables resolve (ADR-0506, R-63): ``max_units`` is the availability
    table's units in force then and ``standard_rate`` is cost-rate table A's rate in force then;
    the scalar ``<MaxUnits>`` / ``<StandardRate>`` elements are read ONLY for a resource that
    carries no table. Those scalars are MS Project's "current row" of each table, and the
    vendored MPXJ writer resolves them at CONVERSION time (measured 2026-09-17: the same
    Hard_File_updated3 save converted under a 07-09 and a 09-14 clock differs on exactly
    ``CurrentDate`` and the per-resource ``MaxUnits`` / ``OverAllocated`` / ``AvailableFrom`` /
    ``AvailableTo`` / ``StandardRate`` / ``OvertimeRate``, while every table is byte-identical).
    """
    resources: list[Resource] = []
    resources_el = root.find("Resources")
    for res_el in [] if resources_el is None else resources_el.findall("Resource"):
        uid = _int(res_el, "UID")
        name = _text(res_el, "Name")
        if uid is None or name is None:
            continue  # the UID-0 / unnamed placeholder resource MS Project always emits
        type_code = _int(res_el, "Type")
        try:
            availability = _availability_periods(res_el)
            resources.append(
                Resource(
                    unique_id=uid,
                    name=name,
                    type=_RESOURCE_BY_CODE.get(
                        1 if type_code is None else type_code, ResourceType.WORK
                    ),
                    is_generic=_bool(res_el, "IsGeneric", default=False),
                    max_units=(
                        units_in_effect(availability, as_of)
                        if availability
                        else parse_float(_text(res_el, "MaxUnits"))
                    ),
                    standard_rate=_rate_in_effect(res_el, as_of, "StandardRate"),
                    # the overtime rate, the same table's same row (ADR-0511, R-45): the
                    # reference prices a booking's performed overtime at it
                    overtime_rate=_rate_in_effect(res_el, as_of, "OvertimeRate"),
                    availability=availability,
                    # the resource's own calendar (ADR-0474); MSPDI writes -1 for "none"
                    calendar_uid=_positive_int_or_none(res_el, "CalendarUID"),
                )
            )
        except pydantic.ValidationError as exc:
            raise ImporterError(f"resource UID {uid} is invalid: {exc}") from exc
    return resources


def _availability_periods(res_el: ET.Element) -> tuple[AvailabilityPeriod, ...]:
    """The resource's availability table in time order (ADR-0506): every ``AvailabilityPeriod``
    row that states units. MS Project's "NA" start (written 1984-01-01) reads as an open start
    through the shared pre-1985 sentinel rule; a row without ``AvailableUnits`` states nothing
    and is dropped rather than read as zero capacity."""
    table = res_el.find("AvailabilityPeriods")
    rows: list[AvailabilityPeriod] = []
    for period_el in [] if table is None else table.findall("AvailabilityPeriod"):
        units = parse_float(_text(period_el, "AvailableUnits"))
        if units is None:
            continue
        rows.append(
            AvailabilityPeriod(
                available_from=parse_datetime(_text(period_el, "AvailableFrom")),
                available_to=parse_datetime(_text(period_el, "AvailableTo")),
                units=units,
            )
        )
    rows.sort(key=lambda p: (p.available_from is not None, p.available_from or dt.datetime.min))
    return tuple(rows)


def _rate_in_effect(res_el: ET.Element, as_of: dt.datetime, tag: str) -> float | None:
    """Cost-rate table A's ``tag`` rate (``StandardRate`` or ``OvertimeRate``) in force at
    ``as_of`` (ADR-0506; the overtime rate since ADR-0511): the ``Rates/Rate`` rows with
    ``RateTable`` 0 (MS Project's table A, the one a booking uses unless it names another). A
    resource with no such row keeps the scalar element of the same name. Tables B to E are not
    read: the model carries one rate pair and no consumer reads a per-booking table."""
    rates = res_el.find("Rates")
    rows: list[tuple[dt.datetime | None, float]] = []
    for rate_el in [] if rates is None else rates.findall("Rate"):
        if (_text(rate_el, "RateTable") or "0").strip() != "0":
            continue
        rate = parse_float(_text(rate_el, tag))
        if rate is None:
            continue
        rows.append((parse_datetime(_text(rate_el, "RatesFrom")), rate))
    if not rows:
        return parse_float(_text(res_el, tag))
    rows.sort(key=lambda r: (r[0] is not None, r[0] or dt.datetime.min))
    return value_in_effect(rows, as_of)


def _standard_rate_in_effect(res_el: ET.Element, as_of: dt.datetime) -> float | None:
    """ADR-0506's name for :func:`_rate_in_effect` on ``StandardRate``."""
    return _rate_in_effect(res_el, as_of, "StandardRate")


def _positive_int_or_none(parent: ET.Element, tag: str) -> int | None:
    """An integer UID reference, or ``None`` when absent or negative (MSPDI's -1 sentinel)."""
    value = _int(parent, tag)
    return value if value is not None and value >= 0 else None


#: MSPDI ``TimephasedData/Type`` codes of a booking's own WORK series: 1 = assignment remaining
#: work, 2 = assignment actual work. Verified block-for-block against MPXJ 16.2.0's
#: ``getRawTimephasedRemainingRegularWork`` / ``getRawTimephasedActualRegularWork`` on the
#: Hard_File_updated3 save (Revision 2) whose UID 403 carries the split (ADR-0491). Every other
#: Type (baseline work 4, baseline cost 5, overtime, cost) is not read.
_WORK_SERIES = frozenset({"1", "2"})
#: MSPDI ``TimephasedData/Type`` 5 = assignment BASELINE COST: the booking's planned value as MS
#: Project time-phases it (ADR-0492, R-46). Measured on the Hard_File_updated save (Revision 1):
#: the series sums to the file's 133,400 BAC, its per-block values are the crew's rate times the
#: block's hours, and its blocks finishing on or before the status date sum to 16,000 — the
#: Fuse ribbon's PV (BCWS) to the unit.
_BASELINE_COST_SERIES = "5"
#: MSPDI ``TimephasedData/Type`` 2 = assignment ACTUAL work, 3 = assignment actual OVERTIME work:
#: the booking's performed work as the file records it (ADR-0511, R-45). MS Project's BCWP and
#: ACWP — the fields Fuse imports as EV / AC — are computed from these blocks, not from the scalar
#: ``ActualWork``: Hard_File_updated3's UID 290 says 31 h in the scalar and 16 h + 6 h in the
#: record, and the ribbon's 53,715 / 66,245 follow the record.
_ACTUAL_WORK_SERIES = "2"
_ACTUAL_OVERTIME_SERIES = "3"
#: A booking "has a record" when the file time-phases any of its own work series (1, 2 or 3); one
#: that carries only baseline blocks (4, 5) or none at all is unrecorded and reads ``None``.
_OWN_WORK_SERIES = frozenset({"1", "2", "3"})


def _performed_seconds(assign_el: ET.Element, type_code: str) -> int | None:
    """The booking's performed work of one series (``_ACTUAL_WORK_SERIES`` or
    ``_ACTUAL_OVERTIME_SERIES``) as the file time-phases it: every block's ``Value`` summed at the
    file's own resolution — the blocks carry seconds (14h 46m 9s on Hard_File_updated2's UID 210)
    — and kept in whole SECONDS, rounded once. Minutes are not enough: the reference prices the
    record to the unit, and per-booking minute rounding reads 64,104.17 where the ribbon prints
    64,105 (the exact 64,104.61). ``None`` when the booking has no record at all."""
    blocks = assign_el.findall("TimephasedData")
    if not any(_text(tp, "Type") in _OWN_WORK_SERIES for tp in blocks):
        return None
    total = sum(
        (
            iso_duration_to_exact_minutes(_text(tp, "Value"))
            for tp in blocks
            if _text(tp, "Type") == type_code
        ),
        Decimal(0),
    )
    return max(0, int((total * 60).quantize(Decimal(1), rounding=ROUND_HALF_UP)))


def _timephased_pieces(assign_el: ET.Element) -> list[WorkPiece]:
    """The booking's work as the file time-phases it, split at its zero-work blocks (ADR-0491):
    the ``TimephasedData`` blocks of the booking's own work series in time order — the writer's
    raw blocks, a block with no ``Value`` (or a zero one) written exactly where MS Project's
    leveling split the booking. Every maximal run of worked blocks is one piece; a zero block
    between two runs is the split; a zero block at either edge bounds nothing. Fewer than two
    pieces is no split: ``[]`` (the engine's ordinary contiguous leg)."""
    blocks: list[tuple[dt.datetime, dt.datetime, int]] = []
    for tp in assign_el.findall("TimephasedData"):
        if _text(tp, "Type") not in _WORK_SERIES:
            continue
        start = parse_datetime(_text(tp, "Start"))
        finish = parse_datetime(_text(tp, "Finish"))
        if start is None or finish is None:
            continue
        blocks.append((start, finish, max(0, iso_duration_to_minutes(_text(tp, "Value")))))
    blocks.sort(key=lambda b: (b[0], b[1]))
    runs: list[tuple[dt.datetime, dt.datetime, int]] = []
    open_run = False
    for start, finish, minutes in blocks:
        if minutes <= 0:
            open_run = False  # a zero-work block closes the run
            continue
        if open_run:
            run_start, run_finish, run_minutes = runs[-1]
            runs[-1] = (run_start, max(run_finish, finish), run_minutes + minutes)
        else:
            runs.append((start, finish, minutes))
            open_run = True
    if len(runs) < 2:
        return []
    return [WorkPiece(start=s, finish=f, work_minutes=m) for s, f, m in runs]


def _baseline_cost_pieces(assign_el: ET.Element) -> list[CostPiece]:
    """The booking's baseline cost as the file time-phases it (ADR-0492): every Type-5 block
    with a value, in time order — the value in currency units (the file writes hundredths,
    like every MSPDI cost element). A block with no ``Value`` or a zero one is nothing planned
    (a night, a weekend, a gap) and carries no piece; a block with no dates, or an inverted
    one, is not a block. The series is read as recorded — a merged block spanning several equal
    days stays one piece; the engine prorates it where the status date falls inside."""
    out: list[CostPiece] = []
    for tp in assign_el.findall("TimephasedData"):
        if _text(tp, "Type") != _BASELINE_COST_SERIES:
            continue
        start = parse_datetime(_text(tp, "Start"))
        finish = parse_datetime(_text(tp, "Finish"))
        if start is None or finish is None or finish <= start:
            continue
        value = parse_float(_text(tp, "Value"))
        if not value:
            continue
        out.append(CostPiece(start=start, finish=finish, cost=value / 100.0))
    out.sort(key=lambda p: (p.start, p.finish))
    return out


def _parse_assignments(
    root: ET.Element, resource_name_by_uid: dict[int, str]
) -> tuple[
    dict[int, tuple[int, ...]],
    dict[int, tuple[str, ...]],
    dict[int, tuple[Assignment, ...]],
]:
    """``Project/Assignments`` → per-task resource UID / name tuples (order-preserving) and the
    richer per-task :class:`Assignment` list (resource UID + Work minutes + Units) the resource
    loading view needs. Multiple assignment rows for the same task+resource are summed (work) /
    kept (units) so a task carries one Assignment per resource."""
    uids_by_task: dict[int, list[int]] = {}
    names_by_task: dict[int, list[str]] = {}
    work_by_task_res: dict[int, dict[int, int]] = {}
    units_by_task_res: dict[int, dict[int, float]] = {}
    remaining_by_task_res: dict[int, dict[int, int]] = {}
    window_by_task_res: dict[int, dict[int, tuple[dt.datetime | None, dt.datetime | None]]] = {}
    delay_by_task_res: dict[int, dict[int, int]] = {}
    pieces_by_task_res: dict[int, dict[int, list[WorkPiece]]] = {}
    cost_by_task_res: dict[int, dict[int, list[CostPiece]]] = {}
    performed_by_task_res: dict[int, dict[int, int]] = {}
    overtime_by_task_res: dict[int, dict[int, int]] = {}
    blcost_by_task_res: dict[int, dict[int, float]] = {}
    actual_by_task_res: dict[int, dict[int, float]] = {}
    assignments_el = root.find("Assignments")
    # the vendored MPXJ writer omits a ZERO-valued cost element (ADR-0507's writer rule, seen
    # on Task/ActualCost: present on exactly the activities that have spent), so a booking with
    # no <ActualCost> in a file that writes the element for other bookings has spent 0 — never
    # "unknown", which would send its whole task back to the scalar (ADR-0511)
    file_records_booking_actuals = any(
        _text(a, "ActualCost") is not None
        for a in ([] if assignments_el is None else assignments_el.findall("Assignment"))
    )
    for assign_el in [] if assignments_el is None else assignments_el.findall("Assignment"):
        task_uid = _int(assign_el, "TaskUID")
        resource_uid = _int(assign_el, "ResourceUID")
        if task_uid is None or resource_uid is None or resource_uid < 0:
            continue
        uids = uids_by_task.setdefault(task_uid, [])
        if resource_uid not in uids:
            uids.append(resource_uid)
        name = resource_name_by_uid.get(resource_uid)
        if name is not None:
            names = names_by_task.setdefault(task_uid, [])
            if name not in names:
                names.append(name)
        work = iso_duration_to_minutes(_text(assign_el, "Work")) or 0
        units = parse_float(_text(assign_el, "Units"))
        work_map = work_by_task_res.setdefault(task_uid, {})
        work_map[resource_uid] = work_map.get(resource_uid, 0) + max(0, work)
        units_map = units_by_task_res.setdefault(task_uid, {})
        # keep the first/representative units booked for the pair (typically constant per pair)
        units_map.setdefault(resource_uid, 1.0 if units is None else max(0.0, units))
        # per-assignment remaining work (None when the file omits it — distinct from 0 = done);
        # summed like work when a pair carries several rows
        rem = _text(assign_el, "RemainingWork")
        if rem is not None:
            rem_map = remaining_by_task_res.setdefault(task_uid, {})
            rem_map[resource_uid] = rem_map.get(resource_uid, 0) + max(
                0, iso_duration_to_minutes(rem)
            )
        # the BOOKING's own leveling delay (ADR-0502, R-57), tenths of a minute like the task's;
        # to the NEAREST minute, not truncated — measured against MS Project's own
        # Assignment/Start on the 24 delayed bookings of the goldens, round reproduces 17 and
        # floor 14, and round is never the worse of the two on any one of them. The largest
        # value for a pair recorded in several rows wins (the delay is the pair's, not a row's).
        delay_tenths = _int(assign_el, "LevelingDelay")
        if delay_tenths:
            delay_map = delay_by_task_res.setdefault(task_uid, {})
            delay_map[resource_uid] = max(
                delay_map.get(resource_uid, 0), max(0, round(delay_tenths / 10))
            )
        # the booking's recorded window (ADR-0487): a pair with several rows spans the earliest
        # start to the latest finish; a row without dates leaves the window as it is
        w_start = parse_datetime(_text(assign_el, "Start"))
        w_finish = parse_datetime(_text(assign_el, "Finish"))
        if w_start is not None or w_finish is not None:
            win_map = window_by_task_res.setdefault(task_uid, {})
            prev = win_map.get(resource_uid, (None, None))
            win_map[resource_uid] = (
                min((x for x in (prev[0], w_start) if x is not None), default=None),
                max((x for x in (prev[1], w_finish) if x is not None), default=None),
            )
        # the booking's leveling split (ADR-0491): its worked runs, split at zero-work blocks;
        # a pair with several rows gathers every row's pieces in time order
        pieces = _timephased_pieces(assign_el)
        if pieces:
            pieces_by_task_res.setdefault(task_uid, {}).setdefault(resource_uid, []).extend(pieces)
        # the booking's baseline-cost series (ADR-0492): every row's valued blocks, gathered so
        # a pair recorded in several rows carries all of its planned value in time order
        cost_pieces = _baseline_cost_pieces(assign_el)
        if cost_pieces:
            cost_by_task_res.setdefault(task_uid, {}).setdefault(resource_uid, []).extend(
                cost_pieces
            )
        # the booking's performed work as the file time-phases it (ADR-0511, R-45): a pair
        # recorded in several rows sums every row's record; a row without one adds nothing and
        # leaves the pair unrecorded unless another row records it
        performed = _performed_seconds(assign_el, _ACTUAL_WORK_SERIES)
        if performed is not None:
            perf_map = performed_by_task_res.setdefault(task_uid, {})
            perf_map[resource_uid] = perf_map.get(resource_uid, 0) + performed
            ot_map = overtime_by_task_res.setdefault(task_uid, {})
            ot_map[resource_uid] = ot_map.get(resource_uid, 0) + (
                _performed_seconds(assign_el, _ACTUAL_OVERTIME_SERIES) or 0
            )
        # the booking's own baseline cost (its Baseline number 0 — present, its Cost or the
        # writer's omitted zero; absent, unbaselined; a negative clamped to 0 like the task's) and
        # actual cost, currency units, summed over a pair's rows
        baseline_el = next(
            (
                bl
                for bl in assign_el.findall("Baseline")
                if (_text(bl, "Number") or "0").strip() == "0"
            ),
            None,
        )
        if baseline_el is not None:
            bl_map = blcost_by_task_res.setdefault(task_uid, {})
            bl_map[resource_uid] = bl_map.get(resource_uid, 0.0) + max(
                0.0, _currency(baseline_el, "Cost") or 0.0
            )
        actual = _currency(assign_el, "ActualCost")
        if actual is None and file_records_booking_actuals:
            actual = 0.0
        if actual is not None:
            act_map = actual_by_task_res.setdefault(task_uid, {})
            act_map[resource_uid] = act_map.get(resource_uid, 0.0) + actual
    assignments_by_task: dict[int, tuple[Assignment, ...]] = {}
    for task_uid, uids in uids_by_task.items():
        work_map = work_by_task_res.get(task_uid, {})
        units_map = units_by_task_res.get(task_uid, {})
        rem_map = remaining_by_task_res.get(task_uid, {})
        win_map = window_by_task_res.get(task_uid, {})
        delay_map = delay_by_task_res.get(task_uid, {})
        pieces_map = pieces_by_task_res.get(task_uid, {})
        cost_map = cost_by_task_res.get(task_uid, {})
        perf_map = performed_by_task_res.get(task_uid, {})
        ot_map = overtime_by_task_res.get(task_uid, {})
        bl_map = blcost_by_task_res.get(task_uid, {})
        act_map = actual_by_task_res.get(task_uid, {})
        assignments_by_task[task_uid] = tuple(
            Assignment(
                resource_id=ruid,
                work_minutes=work_map.get(ruid, 0),
                units=units_map.get(ruid, 1.0),
                remaining_work_minutes=rem_map.get(ruid),
                start=win_map.get(ruid, (None, None))[0],
                finish=win_map.get(ruid, (None, None))[1],
                leveling_delay_minutes=delay_map.get(ruid, 0),
                work_pieces=tuple(
                    sorted(pieces_map.get(ruid, []), key=lambda p: (p.start, p.finish))
                ),
                baseline_cost_pieces=tuple(
                    sorted(cost_map.get(ruid, []), key=lambda p: (p.start, p.finish))
                ),
                performed_work_seconds=perf_map.get(ruid),
                performed_overtime_seconds=ot_map.get(ruid),
                baseline_cost=bl_map.get(ruid),
                actual_cost=act_map.get(ruid),
            )
            for ruid in uids
        )
    return (
        {uid: tuple(v) for uid, v in uids_by_task.items()},
        {uid: tuple(v) for uid, v in names_by_task.items()},
        assignments_by_task,
    )
