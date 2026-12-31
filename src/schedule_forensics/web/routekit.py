"""What the routes of several families share (ADR-0599).

Two kinds, handed over in two ways, and the difference matters:

* **What reads the running app** — the session, the versions that can be solved, an export's
  answer — was nested in ``create_app()`` and closed over it. :func:`route_kit` builds these once
  per app, and a family's ``register_<family>(app, kit)`` binds the ones it uses to their OLD
  names: the routes were moved word for word, and one guard finds the workbook routes by that very
  closure.
* **What needs no app** — parsing a UID, the upload cap, the logger — is module-level here and
  imported by name, so it is a global of the module that uses it, where a test can patch it.

A helper that only one family uses is not here: it lives in that family's file.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import JSONResponse, Response

from schedule_forensics.engine.cpm import CPMError, CPMResult
from schedule_forensics.engine.metrics._common import non_summary
from schedule_forensics.importers import supported_extensions
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.reports.docx import render_docx
from schedule_forensics.reports.tables import TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web.chrome import _cui_marking, _e
from schedule_forensics.web.state import SessionState

logger = logging.getLogger("schedule_forensics.web")


#: Per-file upload cap (bytes). Local operator files; largest real exports are well under this.
_MAX_UPLOAD_BYTES = 500 * 1024 * 1024


def _decimal_digits(text: str) -> bool:
    """``str.isdigit()`` corrected to the digits ``int()`` and ``float()`` actually accept.

    ``str.isdigit()`` is **True** for superscripts (``"\u00b2"``) and circled forms (``"\u2460"``)
    that ``int()`` rejects with ``ValueError``, so an ``isdigit()``-gated conversion is not a guard
    at all: it lets the value through and then crashes. A fuzz of every route's every declared
    field found **12 routes across 5 sites** answering 500 to a superscript typed into an ordinary
    form field (audit 2026-08-16, ``ISDIGIT-INT-500``).

    ``str.isdecimal()`` is the EXACT predicate, and that is measured rather than assumed: across
    all 788 single-character numeric code points, ``isdecimal()`` disagrees with ``int()`` on
    **zero**, while ``isdigit()`` disagrees on 128. Narrowing to ASCII instead would have been a
    different bug — it rejects 650 code points ``int()`` handles fine, including the Arabic-Indic
    digits, so a value that used to parse would silently stop parsing.

    Callers keep their own sign policy — strip the sign before asking, exactly as with
    ``isdigit()``.
    """
    return text.isdecimal()


def _parse_uid(value: str | None) -> int | None:
    """A UniqueID from form/query text — blank, non-numeric, or non-positive means none."""
    if value is None:
        return None
    text = value.strip()
    if not _decimal_digits(text):
        return None
    uid = int(text)
    return uid if uid > 0 else None


def _parse_uid_list(value: str | None) -> list[int]:
    """UniqueIDs from a free-text list (comma / space / semicolon separated), order-preserving.

    Each token is parsed with :func:`_parse_uid` rules (positive integers only); blanks and
    non-numeric tokens are dropped, and duplicates are removed keeping first appearance."""
    if not value:
        return []
    out: list[int] = []
    for token in value.replace(";", " ").replace(",", " ").split():
        uid = _parse_uid(token)
        if uid is not None and uid not in out:
            out.append(uid)
    return out


def _clean_key(name: str) -> str:
    """A friendly schedule key: the filename with all supported extensions stripped.

    Control characters are stripped too (ADR-0263): the epoch cache keys join
    ``key␟scope-signature`` on ``\\x1f``, so a filename smuggling that byte could make one
    session key collide with another key's epoch key. The identity anchor would still catch a
    wrong-schedule hit, but the key space itself must be collision-free by construction."""
    exts = {e.lower() for e in supported_extensions()}
    cleaned = "".join(ch for ch in Path(name).name if ch >= " ")
    path = Path(cleaned)
    while path.suffix.lower() in exts:
        path = path.with_suffix("")
    return path.name or "schedule"


def _find_schedule(st: SessionState, name: str) -> tuple[str | None, Schedule | None]:
    """Resolve a schedule by its session KEY or its display label (source_file / cleaned name).

    Drill panels cite a file by its display label (``source_file``) while the session keys by the
    extension-stripped filename, so a raw ``st.schedules.get(label)`` would miss. This tries the
    key first, then matches on source_file / cleaned name, and returns ``(key, schedule)`` (the key
    is needed for the per-key analysis cache) or ``(None, None)``."""
    sch = st.schedules.get(name)
    if sch is not None:
        return name, sch
    for key, s in st.schedules.items():
        if s.source_file == name or _clean_key(s.source_file or s.name) == name:
            return key, s
    return None, None


@dataclass(frozen=True)
class RouteKit:
    """The shared helpers that read the running app, one field each, named as the helper is."""

    session: Callable[[], SessionState]
    solvable_versions: Callable[[], tuple[list[Schedule], list[CPMResult], list[str]]]
    pair_versions: Callable[[], tuple[list[Schedule], list[CPMResult], list[str]]]
    skipped_notice: Callable[[list[str]], str]
    export_media: dict[str, tuple[str, Callable[[TableSet], bytes]]]
    export_response: Callable[[str, TableSet, str], Response]
    bad_format: Callable[[str], JSONResponse | None]


def route_kit(app: FastAPI) -> RouteKit:
    """The kit of one app: each helper reads THAT app's session, on every call."""

    def session() -> SessionState:
        s: SessionState = app.state.session
        return s

    def _solvable_versions() -> tuple[list[Schedule], list[CPMResult], list[str]]:
        """Ordered (schedules, cpms) for every loaded version whose network solves,
        plus the names of versions skipped (e.g. a logic cycle) — multi-version views
        must degrade to the analyzable subset, never 500 on one bad file."""
        st = session()
        schedules: list[Schedule] = []
        cpms: list[CPMResult] = []
        skipped: list[str] = []
        for key, sch in st.ordered_versions():
            try:
                # ADR-0261 P2: only the solve — never the full monolithic analysis — is needed
                # for the multi-version population pass; a resident full analysis is reused.
                # ADR-0263: the (scoped, cpm) pair comes from ONE call so a concurrent scope
                # change can never pair an old-epoch solve with a new-epoch population.
                scoped, cpm = st.cpm_scoped_for(key, sch)
            except CPMError:
                skipped.append(key)
                continue
            # CPM-04 (ADR-0467): a FILE with no schedulable activity computes no finish and is
            # skipped by name; a filter that leaves nothing in scope is NOT skipped — that state is
            # the page's own disclosure (I-01, ADR-0457: "nothing to compare", never "no findings")
            if not cpm.timings and not non_summary(sch):
                skipped.append(key)
                continue
            cpms.append(cpm)
            schedules.append(scoped)
        return schedules, cpms, skipped

    def _pair_versions() -> tuple[list[Schedule], list[CPMResult], list[str]]:
        """``_solvable_versions`` for version-PAIR forensics (operator 2026-08-08): the active
        filter applies, but the session Target UID does NOT truncate the population — it is the
        counterfactual's MEASUREMENT ANCHOR, not a population cut. Diffing the target-truncated
        pair fabricated changes (cone membership read as file changes) and measured false
        "no effect" reverts (a restored link whose predecessor left the current cone dangles
        into a missing task, so CPM drops it) — see ``SessionState.scope_pair``. Versions whose
        full network cannot solve are skipped and named, exactly as ``_solvable_versions``."""
        st = session()
        schedules: list[Schedule] = []
        cpms: list[CPMResult] = []
        skipped: list[str] = []
        for key, sch in st.ordered_versions():
            try:
                scoped, cpm = st.cpm_pair_for(key, sch)
            except CPMError:
                skipped.append(key)
                continue
            if not cpm.timings and not non_summary(sch):  # CPM-04 (ADR-0467): an activity-less FILE
                skipped.append(key)
                continue
            cpms.append(cpm)
            schedules.append(scoped)
        return schedules, cpms, skipped

    def _skipped_notice(skipped: list[str]) -> str:
        if not skipped:
            return ""
        names = ", ".join(_e(s) for s in skipped)
        return (
            f'<div class="notice err">Skipped (network cannot be solved, or holds no schedulable '
            f"activity — see each report for the reason): {names}</div>"
        )

    _EXPORT_MEDIA: dict[str, tuple[str, Callable[[TableSet], bytes]]] = {
        "xlsx": (
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            render_xlsx,
        ),
        "docx": (
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            render_docx,
        ),
    }

    def _export_response(fmt: str, tableset: TableSet, stem: str) -> Response:
        media, renderer = _EXPORT_MEDIA[fmt]
        safe = "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in stem) or "export"
        # the workbook's printed header / footer follow the session's marking (R-77 (2), R-92):
        # the page's own sentence (``_cui_marking``) only when UNCLASSIFIED; None keeps ADR-0113's
        # CUI words, byte for byte. The .docx is not changed here (recorded for after 2.5.0).
        if renderer is render_xlsx:
            cls, text = _cui_marking(session())
            content = render_xlsx(tableset, marking=text if cls == "unclassified" else None)
        else:
            content = renderer(tableset)
        return Response(
            content=content,
            media_type=media,
            headers={"Content-Disposition": f'attachment; filename="{safe}.{fmt}"'},
        )

    def _bad_format(fmt: str) -> JSONResponse | None:
        if fmt not in _EXPORT_MEDIA:
            return JSONResponse({"error": "format must be xlsx or docx"}, status_code=404)
        return None

    return RouteKit(
        session=session,
        solvable_versions=_solvable_versions,
        pair_versions=_pair_versions,
        skipped_notice=_skipped_notice,
        export_media=_EXPORT_MEDIA,
        export_response=_export_response,
        bad_format=_bad_format,
    )
