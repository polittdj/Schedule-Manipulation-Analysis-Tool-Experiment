"""No sentence LODESTAR says about a SCHEDULE cites a sheet (stage B11; CONTRACT G30, G32, G48).

A schedule document is drawn from a ``.mpp`` or its MS Project XML: it has no spreadsheet behind
it, so a sentence that names "column B", "the status column", "row 12", "the sheet" — or says a
list "carries no calendar", has "no usable rows" or must be "loaded first" — is FALSE of it. This
file is the census that holds every such sentence out of everything a schedule session shows or
exports, and names the function that wrote one.

**How the census sees.** Sessions are driven through a LIVE ``LodestarServer`` over HTTP — the
real upload routes, the real actions, the real exports — and every surface is collected: each
action's answer (its label, its toast, the page's whole state), both studio pages, ``/api/state``,
the session log, the refusals, the stopped page, and the six exports read INSIDE their containers
(a PowerPoint and a workbook are zips, a PDF's streams are deflated: a search of the file's bytes
sees none of it — pinned below). The CONTROL is the same census over Excel-list sessions, where
the words are true and MUST be found: a census that finds nothing there proves nothing here.

**How a function is named.** While the server works, a profile hook looks at what every function
of the modules LODESTAR carries RETURNS (and at the banner it leaves on the session). A sheet word
is charged to the innermost function that returned it — one whose callee already returned those
very words is not charged again. So a function that answers past the ONE helper
(``reports.onepager.words``) goes red BY ITS OWN NAME, and the in-test mutants below prove it.

**The table.** Every function (and module constant) of the sentence modules whose string literals
carry a sheet word is typed in ``TABLE``: it either answers through the helper, or is never
handed a schedule document — with the reason, checked while the census runs — or is help about
the Excel template itself, which stays true whatever is loaded. A function that gains such a word
without an entry is red (``test_every_function_that_carries_a_sheet_word_is_typed``).

The oracle is typed here: the patterns, the schedules (hand-authored MS Project XML and the
committed test projects), the sentences expected. Nothing below is read out of the modules under
test except the static Excel help, which is exempt BY OBJECT — whatever it says, it is help about
the template — and is pinned word for word elsewhere (``test_lodestar_surface_uid.py``).
"""

from __future__ import annotations

import ast
import datetime as dt
import html
import inspect
import io
import json
import re
import socketserver
import sys
import textwrap
import threading
import types
import zipfile
import zlib
from collections import Counter
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field, is_dataclass, replace
from functools import cache
from pathlib import Path
from typing import Any

import pytest
import test_lodestar_studio_schedule_controls as cc
from lodestar_probe import multipart, request, upload

import schedule_forensics
from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as opc
from schedule_forensics.reports.onepager import OnePagerDoc
from schedule_forensics.reports.onepager_compare import CompareDoc
from schedule_forensics.web.lodestar_schedule import MAX_HELD as _MAX_HELD

TODAY = dt.date(2026, 9, 1)
JSON_CT = ("Content-Type", "application/json")
SRC = Path(schedule_forensics.__file__).resolve().parent
PROJECTS = Path(__file__).resolve().parents[1] / "fixtures" / "test_projects"

# --- the words that are false of a schedule (the oracle: typed, never read from the code) --------

#: ``name -> pattern``. Each is a way of citing a spreadsheet the operator of a schedule never saw.
PATTERNS: dict[str, str] = {
    "a column letter": r"\b[Cc]olumns? [A-F]\b|\b[Cc]olumn-[A-F]\b",
    "a bare letter as a column": (
        r"\bA the swimlane\b|\b[B-F] (?:the|its) \w+"
        r"|\b[A-F] (?:swimlane|Unique ID|task|start|finish|complete) ·"
    ),
    "the status column": r"\bstatus column\b",
    "no calendar": r"\bno calendar\b",
    "a row number": r"\b[Rr]ows? \d|\bsheet rows?\b|\bby sheet and row\b",
    "skipped rows": r"\b[Rr]ows? skipped\b|\brow\(s\) skipped|\bSkipped rows\b|\bROWS SKIPPED\b",
    "the sheet": r"\b[Tt]he (?:(?:prior|current|same) )?sheet\b|\bone sheet\b|\bboth sheets\b",
    "no usable rows": r"\bNo usable rows\b|\bempty of usable rows\b",
    "a list is missing": (
        r"\bload a (?:PRIOR and a CURRENT )?one-pager list first\b|\bNo list loaded\b"
        r"|\bOne list loaded\b"
    ),
}
SHEET_WORD = re.compile("|".join(f"(?:{p})" for p in PATTERNS.values()))
#: What a string must hold before it is worth reading closely (the hook runs on every return).
_QUICK = re.compile(r"[Rr]ow|olumn|sheet|calendar|list|\b[A-F]\b")

_TAG = re.compile(r"<[^>]*>")
_JSON_U = re.compile(r"\\u([0-9a-fA-F]{4})")
_PDF_OCTAL = re.compile(r"\\([0-3][0-7]{2})")
_ATTR = re.compile(r"""\b(?:title|aria-label|placeholder|alt|value|descr|name)=("[^"]*"|'[^']*')""")


def canon(text: str) -> str:
    """``text`` as a reader meets it: JSON and HTML escapes undone, every tag a space (so a
    sentence wrapped over two runs, cells or lines still reads as one), the sentences its
    attributes carry (a ``title``, an ``aria-label``, a shape's alt text, a sheet's name) kept,
    white space single."""
    if "\\" in text:
        text = _JSON_U.sub(lambda m: chr(int(m.group(1), 16)), text)
        text = _PDF_OCTAL.sub(
            lambda m: bytes([int(m.group(1), 8)]).decode("cp1252", "replace"), text
        )
        text = text.replace('\\"', '"').replace("\\n", " ").replace("\\(", "(").replace("\\)", ")")
    attrs = " ".join(m.group(1)[1:-1] for m in _ATTR.finditer(text)) if "=" in text else ""
    return " ".join(html.unescape(f"{_TAG.sub(' ', text)} {attrs}").split())


def hits(text: str) -> list[tuple[str, str]]:
    """``(the words found, their context)`` for every sheet word in canonical ``text``."""
    return [
        (m.group(0), text[max(0, m.start() - 60) : m.end() + 40]) for m in SHEET_WORD.finditer(text)
    ]


# --- the containers, read inside ------------------------------------------------------------------

_PDF_STREAM = re.compile(rb"stream\r?\n(.*?)\r?\nendstream", re.S)
_PDF_BLOCK = re.compile(rb"BT(.*?)ET", re.S)
_PDF_SHOWN = re.compile(rb"\(((?:\\.|[^\\()])*)\)\s*Tj")
_PDF_ESCAPE = re.compile(rb"\\([0-7]{3}|.)", re.S)


def _pdf_literal(raw: bytes) -> str:
    def one(m: re.Match[bytes]) -> bytes:
        got = m.group(1)
        return bytes([int(got, 8)]) if len(got) == 3 else got

    return _PDF_ESCAPE.sub(one, raw).decode("cp1252", "replace")


def inside(data: bytes) -> list[tuple[str, str]]:
    """``(part, its canonical text)`` for every part of an export: each member of a zip
    inflated; each stream of a PDF inflated, a page's text operators decoded run by run and
    joined (a line is one ``BT … ET`` block) and its attachment — the record — as it is."""
    out: list[tuple[str, str]] = []
    if data[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            for name in zf.namelist():
                out.append((name, canon(zf.read(name).decode("utf-8", "replace"))))
        return out
    if data[:5] == b"%PDF-":
        for n, found in enumerate(_PDF_STREAM.finditer(data)):
            try:
                body = zlib.decompress(found.group(1))
            except zlib.error:
                continue
            lines = [
                "".join(_pdf_literal(m.group(1)) for m in _PDF_SHOWN.finditer(block.group(1)))
                for block in _PDF_BLOCK.finditer(body)
            ]
            text = " ".join(lines) if lines else body.decode("utf-8", "replace")
            out.append((f"stream {n}", canon(text)))
        return out
    raise AssertionError(f"not an export: {data[:40]!r}")


# --- the schedules (hand-authored MS Project XML; 2026-03-02 is a Monday) -------------------------

NS = 'xmlns="http://schemas.microsoft.com/project"'
TEXT1, FLAG1 = 188743731, 188743752
LANE, FLAG = f"ext:{TEXT1}", f"ext:{FLAG1}"
#: What may never be said: the file's Title (also task 0's name, as the converter writes it — G51)
#: and the name of a flagged task the selection leaves out (G35).
TITLE, LEFT_OUT_NAME = "ZQXWORDSTITLEQZX", "ZQXWORDSLEFTQZX"
_DAY = (
    "<WorkingTimes><WorkingTime><FromTime>08:00:00</FromTime><ToTime>12:00:00</ToTime>"
    "</WorkingTime><WorkingTime><FromTime>13:00:00</FromTime><ToTime>17:00:00</ToTime>"
    "</WorkingTime></WorkingTimes>"
)
_WEEK = "".join(
    f"<WeekDay><DayType>{d}</DayType><DayWorking>{int(2 <= d <= 6)}</DayWorking>"
    f"{_DAY if 2 <= d <= 6 else ''}</WeekDay>"
    for d in range(1, 8)
)
_CALENDAR = f"<Calendar><UID>1</UID><Name>Standard</Name><WeekDays>{_WEEK}</WeekDays></Calendar>"
#: The same week worked 07:00-12:00 and 13:00-18:00: a ten-hour day.
_LONG_CALENDAR = _CALENDAR.replace("08:00:00", "07:00:00").replace("17:00:00", "18:00:00")
_FIELDS = "".join(
    f"<ExtendedAttribute><FieldID>{fid}</FieldID><FieldName>{raw}</FieldName>"
    f"<Alias>{alias}</Alias></ExtendedAttribute>"
    for fid, raw, alias in ((TEXT1, "Text1", "Swimlane"), (FLAG1, "Flag1", "One Pager"))
)


def _ext(fid: int, stored: str) -> str:
    return f"<ExtendedAttribute><FieldID>{fid}</FieldID><Value>{stored}</Value></ExtendedAttribute>"


def _task(
    uid: int,
    name: str,
    start: int,
    finish: int,
    lane: str,
    *,
    percent: int = 0,
    milestone: bool = False,
    pred: int | None = None,
) -> str:
    """One flagged task of March 2026, ``start`` to ``finish`` the days of the month."""
    link = (
        f"<PredecessorLink><PredecessorUID>{pred}</PredecessorUID><Type>1</Type>"
        "<LinkLag>0</LinkLag><LagFormat>7</LagFormat></PredecessorLink>"
        if pred is not None
        else ""
    )
    return (
        f"<Task><UID>{uid}</UID><Name>{name}</Name>"
        f"<Start>2026-03-{start:02d}T08:00:00</Start><Finish>2026-03-{finish:02d}T17:00:00</Finish>"
        f"<PercentComplete>{percent}</PercentComplete>"
        + ("<Summary>1</Summary>" if uid == 0 else "")
        + ("<Milestone>1</Milestone>" if milestone else "")
        + (_ext(TEXT1, lane) if lane else "")
        + _ext(FLAG1, "1")
        + f"{link}</Task>"
    )


def _mspdi(tasks: list[str], *, long_day: bool = False) -> bytes:
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {NS}><Name>{TITLE}</Name>'
        f"<Title>{TITLE}</Title><StartDate>2026-03-02T08:00:00</StartDate>"
        f"<CalendarUID>1</CalendarUID><ExtendedAttributes>{_FIELDS}</ExtendedAttributes>"
        f"<Calendars>{_LONG_CALENDAR if long_day else _CALENDAR}</Calendars>"
        f"<Tasks>{''.join(tasks)}</Tasks></Project>"
    ).encode()


#: PRIOR: the plan as it stood. Task 0 is the project summary, named the Title, and flagged (so it
#: is left out as such: G51); task 12 has no swimlane value (left out: G35).
MARCH = _mspdi(
    [
        _task(0, TITLE, 2, 31, "Program"),
        _task(1, "Design", 2, 3, "Engineering", percent=100),
        _task(2, "Build", 4, 6, "Engineering", pred=1),
        _task(3, "Test", 9, 11, "Verification", pred=2),
        _task(4, "Ship", 13, 13, "Verification", milestone=True, pred=3),
        _task(5, "Review", 4, 4, "Engineering"),
        _task(6, "Review", 5, 5, "Engineering"),
        _task(7, "Handover", 16, 17, "Operations"),
        _task(9, "Survey", 2, 4, "Operations", percent=100),
        _task(10, "Closeout", 18, 19, "Operations", percent=100),
        _task(12, LEFT_OUT_NAME, 4, 5, ""),
    ]
)
#: CURRENT: 1 slipped though complete and is renamed; 2 and 9 are renamed (9 no longer complete);
#: 3 moved swimlane; 4 is a task now and renamed; 7 is gone and 8 has its swimlane and name; 10 is
#: gone and 11 has its name under another swimlane; the two Reviews stand.
APRIL = _mspdi(
    [
        _task(0, TITLE, 2, 31, "Program"),
        _task(1, "Design update", 2, 5, "Engineering", percent=100),
        _task(2, "Build phase one", 6, 10, "Engineering", pred=1),
        _task(3, "Test", 11, 13, "Quality", pred=2),
        _task(4, "Ship to site", 16, 17, "Verification", pred=3),
        _task(5, "Review", 4, 4, "Engineering"),
        _task(6, "Review", 5, 5, "Engineering"),
        _task(8, "Handover", 18, 19, "Operations"),
        _task(9, "Survey of site", 2, 4, "Operations", percent=50),
        _task(11, "Closeout", 20, 23, "Quality"),
        _task(12, LEFT_OUT_NAME, 4, 5, ""),
    ]
)
#: The current plan again, on a calendar that works ten hours a day (B6's two day lengths).
LONG_APRIL = _mspdi(
    [
        _task(1, "Design update", 2, 5, "Engineering", percent=100),
        _task(2, "Build phase one", 6, 10, "Engineering", pred=1),
        _task(3, "Test", 11, 13, "Quality", pred=2),
        _task(4, "Ship to site", 16, 17, "Verification", pred=3),
    ],
    long_day=True,
)
MAP = {"lane": LANE, "include": FLAG}
#: A plan whose "Review" REPEATS, and its next version: 20 is renamed, 21 stands and 23 is a new
#: Review — so the repeated name's note counts the tasks matched on each side (two prior, one
#: current) — and "Fit out" runs past the edge of a window that ends on the 17th.
TWINS_PRIOR = _mspdi(
    [
        _task(20, "Review", 4, 4, "Lane D"),
        _task(21, "Review", 5, 5, "Lane D"),
        _task(22, "Fit out", 16, 20, "Lane D"),
    ]
)
TWINS_CURRENT = _mspdi(
    [
        _task(20, "Inspect", 4, 4, "Lane D"),
        _task(21, "Review", 5, 5, "Lane D"),
        _task(23, "Review", 6, 6, "Lane D"),
        _task(22, "Fit out", 16, 20, "Lane D"),
    ]
)
#: Two files that NUMBER the same three tasks apart (1, 2, 3 against 101, 102, 103): every task
#: shares its swimlane and name with one of the other file and none shares a Unique ID.
APART_PRIOR = _mspdi(
    [_task(1, "Dig", 2, 3, "Site"), _task(2, "Pour", 4, 5, "Site"), _task(3, "Cure", 6, 10, "Site")]
)
APART_CURRENT = _mspdi(
    [
        _task(101, "Dig", 2, 3, "Site"),
        _task(102, "Pour", 4, 5, "Site"),
        _task(103, "Cure", 6, 10, "Site"),
    ]
)

# --- one session behind its real server -----------------------------------------------------------


class Studio:
    """A LODESTAR session and the server in front of it: every call below is a real request."""

    def __init__(self) -> None:
        self.state = LodestarState(onepager_today=None)
        self.server = LodestarServer(0, self.state, TODAY)
        self.thread = threading.Thread(
            target=self.server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True
        )
        self.thread.start()
        self.port = int(self.server.server_port)

    def close(self) -> None:
        socketserver.BaseServer.shutdown(self.server)
        self.server.server_close()
        self.thread.join(timeout=10)

    def api(self, verb: str, /, **fields: str) -> dict[str, Any]:
        got = request(
            self.port, "POST", f"/api/{verb}", body=json.dumps(fields).encode(), headers=[JSON_CT]
        )
        assert got.status == 200, (verb, got.status, got.body[:300])
        return dict(json.loads(got.body))

    def drop(self, name: str, data: bytes, slot: str = "", *, kind: str = "") -> dict[str, Any]:
        """A file dropped on a slot: ``slot`` "prior" / "current" on Compare, "" the Timeline's;
        ``kind`` "restore" for "Restore a slide" (of the page ``slot`` names, "compare" or "")."""
        stem = "/onepager-compare" if slot else "/onepager"
        route = f"{stem}/restore/upload" if kind == "restore" else f"{stem}/upload"
        fields = {"slot": slot} if slot in ("prior", "current") else {}
        body, ctype = multipart(fields, name, data)
        got = request(
            self.port,
            "POST",
            route,
            body=body,
            headers=[("Content-Type", ctype), ("Accept", "application/json")],
            timeout=120,
        )
        assert got.status == 200, (name, got.status, got.body[:300])
        return dict(json.loads(got.body))

    def get(self, path: str) -> tuple[int, bytes]:
        got = request(self.port, "GET", path, timeout=120)
        return got.status, got.body


@dataclass
class Seen:
    """What a census collected: every surface as ``(session, surface, canonical text)``; the
    exports' bytes by ``(session, kind)``; and what the hook charged, counted and caught."""

    surfaces: list[tuple[str, str, str]] = field(default_factory=list)
    exports: dict[tuple[str, str], bytes] = field(default_factory=dict)
    charged: dict[str, list[str]] = field(default_factory=dict)
    calls: Counter[str] = field(default_factory=Counter)
    handed: Counter[str] = field(default_factory=Counter)
    errors: list[str] = field(default_factory=list)

    def found(self, exempt: tuple[str, ...] = ()) -> list[tuple[str, str, str, str]]:
        """``(session, surface, words, context)`` of every sheet word on a surface, the exempt
        texts taken out first."""
        out = []
        for session, surface, text in self.surfaces:
            for gone in exempt:
                text = text.replace(gone, " ")
            out += [(session, surface, words, context) for words, context in hits(text)]
        return out


# --- the hook: which function returned the words --------------------------------------------------

#: The packages whose functions are watched: everything LODESTAR's pages, actions, exports and
#: server are made of.
_WATCHED_PACKAGES = ("reports", "web", "lodestar")
#: The session's one-shot messages: a sentence an action leaves there is the page's banner.
_SINKS = (
    "onepager_msg",
    "onepager_compare_msg",
    "onepager_links_msg",
    "onepager_compare_links_msg",
)


#: The one helper and its vocabulary (``reports.onepager.words`` / ``Words``): never charged.
_THE_HELPER = ("reports.onepager.words", "reports.onepager.Words.")


def _tail(module_name: str) -> str:
    return module_name.removeprefix("schedule_forensics.")


def _codes(
    code: types.CodeType, tail: str, parent: str = ""
) -> Iterator[tuple[types.CodeType, str]]:
    """``code`` and every code object nested in it, each under the name it is charged by:
    ``<module>.<qualified name>`` (``reports.onepager._timeline.draw``) — a lambda or a
    comprehension under the function it stands in."""
    own = f"{tail}.{code.co_qualname.replace('.<locals>', '')}"
    name = parent if code.co_name.startswith("<") and parent else own
    yield code, name
    for const in code.co_consts:
        if isinstance(const, types.CodeType):
            yield from _codes(const, tail, name)


def _functions(module: types.ModuleType) -> Iterator[tuple[types.CodeType, str]]:
    tail = _tail(module.__name__)

    def of(obj: object) -> Iterator[types.FunctionType]:
        if isinstance(obj, (staticmethod, classmethod)):
            obj = obj.__func__
        if isinstance(obj, property):
            obj = obj.fget
        if isinstance(obj, types.FunctionType) and obj.__module__ == module.__name__:
            yield obj

    for value in vars(module).values():
        for fn in of(value):
            yield from _codes(fn.__code__, tail)
        if isinstance(value, type) and value.__module__ == module.__name__:
            for member in vars(value).values():
                for fn in of(member):
                    yield from _codes(fn.__code__, tail)


def _is_schedule(value: object) -> bool:
    if isinstance(value, OnePagerDoc):
        return value.derived == "schedule"
    if isinstance(value, CompareDoc):
        return "schedule" in (value.prior_derived, value.current_derived)
    return False


class Watch:
    """The profile hook. ``seen.charged[function]`` gains a context for every sheet word the
    function was the innermost to return (or to leave on the session's banner); ``seen.calls``
    counts the calls of every function of ``typed``; ``seen.handed`` those calls that were
    handed a schedule document."""

    def __init__(self, seen: Seen, typed: frozenset[str], exempt: tuple[str, ...]) -> None:
        self.seen = seen
        self.typed = typed
        self.exempt = exempt
        self.names: dict[int, str] = {}
        self.has_session: set[int] = set()
        self.keep: list[object] = []  # what an id() stands for stays alive: ids stay unique
        self.clean: set[int] = set()
        self.claimed: set[tuple[str, str]] = set()
        self.lock = threading.Lock()
        self.on = False
        for name, module in sorted(sys.modules.items()):
            parts = name.split(".")
            ours = len(parts) >= 3 and parts[0] == "schedule_forensics"
            if ours and parts[1] in _WATCHED_PACKAGES and module is not None:
                for code, charged in _functions(module):
                    # the helper IS the switch: what it answers is charged to whoever asked
                    if not charged.startswith(_THE_HELPER):
                        self.watch(code, charged)

    def watch(self, code: types.CodeType, name: str) -> None:
        self.names[id(code)] = name
        self.keep.append(code)
        if "st" in code.co_varnames[: code.co_argcount + code.co_kwonlyargcount]:
            self.has_session.add(id(code))

    def __enter__(self) -> Watch:
        # whatever profiled this thread, and new threads, before is put back afterwards
        self.before = (sys.getprofile(), threading.getprofile())
        threading.setprofile(self.hook)
        sys.setprofile(self.hook)
        self.on = True
        return self

    def __exit__(self, *exc: object) -> None:
        self.on = False
        sys.setprofile(self.before[0])
        threading.setprofile(self.before[1])

    def hook(self, frame: types.FrameType, event: str, arg: object) -> None:
        if not self.on:
            return
        name = self.names.get(id(frame.f_code))
        if name is None:
            return
        try:
            if event == "call":
                if name in self.typed:
                    self.seen.calls[name] += 1
                    if any(self._holds_schedule(v) for v in frame.f_locals.values()):
                        self.seen.handed[name] += 1
            elif event == "return":
                self._judge(name, arg, frame)
                if id(frame.f_code) in self.has_session:
                    session = frame.f_locals.get("st")
                    for sink in _SINKS:
                        self._judge(name, getattr(session, sink, None), frame)
        except Exception as exc:  # the hook may never break the request it watches
            self.seen.errors.append(f"{name}: {type(exc).__name__}: {exc}")

    @staticmethod
    def _holds_schedule(value: object) -> bool:
        if isinstance(value, (tuple, list)):
            return any(_is_schedule(v) for v in value)
        return _is_schedule(value)

    def _strings(self, value: object, depth: int = 0) -> Iterator[str]:
        if isinstance(value, str):
            if len(value) > 3 and _QUICK.search(value):
                yield value
        elif depth > 6 or value is None or isinstance(value, (int, float, bytes, bool)):
            return
        elif isinstance(value, (tuple, list, set, frozenset)):
            for one in value:
                yield from self._strings(one, depth + 1)
        elif isinstance(value, dict):
            for key, one in value.items():
                yield from self._strings(key, depth + 1)
                yield from self._strings(one, depth + 1)
        elif is_dataclass(value) and not isinstance(value, type):
            if id(value) in self.clean:
                return
            found = False
            for name in value.__dataclass_fields__:
                for text in self._strings(getattr(value, name, None), depth + 1):
                    found = True
                    yield text
            if not found and value.__dataclass_params__.frozen:  # type: ignore[attr-defined]
                self.clean.add(id(value))
                self.keep.append(value)

    def _said(self, value: object) -> Iterator[tuple[str, str, str]]:
        """``(the 8 characters before, the sheet words, their context)`` for every sheet word in
        ``value``, the exempt texts taken out."""
        for raw in self._strings(value):
            text = canon(raw)
            for gone in self.exempt:
                text = text.replace(gone, " ")
            for found in SHEET_WORD.finditer(text):
                at = found.start()
                yield text[max(0, at - 8) : at], found.group(0), text[max(0, at - 60) : at + 60]

    def _judge(self, name: str, value: object, frame: types.FrameType) -> None:
        handed: set[tuple[str, str]] | None = None
        for left, words, context in self._said(value):
            with self.lock:
                if any(w == words and left.endswith(ctx) for ctx, w in self.claimed):
                    continue  # a callee returned these very words: it was charged
            if handed is None:
                # what the function was GIVEN it did not write: an escape, a wrapper, a painter
                code = frame.f_code
                given = code.co_varnames[: code.co_argcount + code.co_kwonlyargcount]
                handed = {
                    (ctx, w)
                    for arg in given
                    if arg != "st"
                    for ctx, w, _context in self._said(frame.f_locals.get(arg))
                }
            if any(w == words and left.endswith(ctx) for ctx, w in handed):
                continue
            with self.lock:
                self.claimed.add((left, words))
                self.seen.charged.setdefault(name, []).append(context)


# --- the sessions ---------------------------------------------------------------------------------


def _project(name: str) -> bytes:
    return (PROJECTS / f"{name}.xml").read_bytes()


def _variant(n: int) -> bytes:
    """A small schedule that differs from every other ``n``'s — a file of its own digest."""
    return _mspdi([_task(1, f"Step {n} begins", 2, 3, "Alpha"), _task(2, "Wrap", 4, 5, "Alpha")])


def _collect(studio: Studio, seen: Seen, session: str, page: str) -> None:
    """Everything ``page`` shows and exports now, into ``seen`` under ``session``."""
    stem = "/onepager-compare" if page == "compare" else "/onepager"
    status, body = studio.get(stem)
    assert status == 200, (session, status)
    seen.surfaces.append((session, f"page {stem}", canon(body.decode())))
    status, body = studio.get(f"/api/state?page={page}")
    assert status == 200, (session, status)
    seen.surfaces.append((session, "api state", canon(body.decode())))
    for kind in ("pptx", "pdf", "xlsx"):
        status, body = studio.get(f"/export/{kind}{stem}")
        if body[:2] == b"PK" or body[:5] == b"%PDF-":
            seen.exports[(session, kind)] = body
            for part, text in inside(body):
                seen.surfaces.append((session, f"{kind} {part}", text))
        else:
            assert status == 422, (session, kind, status, body[:200])
            seen.surfaces.append((session, f"{kind} refused", canon(body.decode())))


def _said(seen: Seen, session: str, what: str, got: dict[str, Any]) -> dict[str, Any]:
    """An action's answer — its label, its toast and the page's whole state — as a surface."""
    seen.surfaces.append((session, f"answer to {what}", canon(json.dumps(got, ensure_ascii=False))))
    return got


def _timeline_sessions(seen: Seen) -> None:
    """A schedule on the Timeline: unmapped, mapped, linked, windowed, too large for one slide,
    with tasks left out, and every refusal its actions can make."""
    s = Studio()
    try:
        _said(
            seen,
            "timeline unmapped",
            "the drop",
            s.drop("TP1.xml", _project("TP1_Library_Progressed")),
        )
        _collect(s, seen, "timeline unmapped", "timeline")
        for what, fields in (
            ("a field the file lacks", {"lane": "ext:1", "include": "std:Active"}),
            ("a flag that is no flag", {"lane": "std:WBS", "include": "std:Name"}),
            ("a seventh extra", {**{f"extra{n}": "std:Duration" for n in range(1, 8)}}),
        ):
            _said(seen, "timeline unmapped", what, s.api("mapping", page="timeline", **fields))
        _said(seen, "timeline unmapped", "a target", s.api("target", page="timeline", target="5"))
        got = s.api("mapping", page="timeline", lane="std:WBS", include="std:Active")
        _said(seen, "timeline mapped", "the mapping", got)
        _collect(s, seen, "timeline mapped", "timeline")
        keys = [one["key"] for one in got["linkable"]]
        linked = s.api("links", page="timeline", action="add", pred=keys[1], succ=keys[-1])
        _said(seen, "timeline mapped", "a link", linked)
        again = s.api("links", page="timeline", action="add", pred=keys[1], succ=keys[-1])
        _said(seen, "timeline mapped", "the same link", again)
        _said(
            seen,
            "timeline window",
            "the window",
            s.api("window", page="timeline", start="2026-03-01", end="2026-06-30", action="apply"),
        )
        _collect(s, seen, "timeline window", "timeline")
        _said(
            seen,
            "timeline window",
            "an empty window",
            s.api("window", page="timeline", start="2031-01-01", end="2031-02-01", action="apply"),
        )
        _collect(s, seen, "timeline empty window", "timeline")
        s.api("window", page="timeline", action="clear")
        _said(
            seen,
            "timeline capacity",
            "the drop",
            s.drop("TP5.xml", _project("TP5_LongSpan_Synthetic")),
        )
        got = s.api("mapping", page="timeline", lane="std:Name", include="std:Active")
        _said(seen, "timeline capacity", "the mapping", got)
        _collect(s, seen, "timeline capacity", "timeline")
        _said(seen, "timeline left out", "the drop", s.drop("March.xml", MARCH))
        _said(seen, "timeline left out", "the mapping", s.api("mapping", page="timeline", **MAP))
        _collect(s, seen, "timeline left out", "timeline")
        _said(seen, "timeline left out", "undo", s.api("undo", page="timeline"))
        _said(seen, "timeline left out", "redo", s.api("redo", page="timeline"))
        # files the slot refuses (B8), the schedule still standing in it
        for what, name, data in (
            ("a PDF", "slide.pdf", b"%PDF-1.7\n1 0 obj\n<<>>\nendobj\n"),
            ("bytes that are no file it reads", "notes.txt", b"plan of record"),
            ("XML in UTF-16 with no mark", "wide.xml", "<Project/>".encode("utf-16-le")),
        ):
            _said(seen, "timeline left out", f"the drop of {what}", s.drop(name, data))
    finally:
        s.close()


def _compare_sessions(seen: Seen) -> None:
    """Two schedules on Compare: one slot, an unmapped pair, a half-mapped pair, the mapped pair,
    a target with its switches on and off, a window, a swap — and the refusals."""
    s = Studio()
    try:
        _said(seen, "compare one slot", "the drop", s.drop("March.xml", MARCH, "prior"))
        _collect(s, seen, "compare one slot", "compare")
        _said(seen, "compare one slot", "a target", s.api("target", page="compare", target="4"))
        _said(seen, "compare unmapped", "the drop", s.drop("April.xml", APRIL, "current"))
        _collect(s, seen, "compare unmapped", "compare")
        _said(
            seen,
            "compare half mapped",
            "the mapping",
            s.api("mapping", page="compare", slot="prior", **MAP),
        )
        _collect(s, seen, "compare half mapped", "compare")
        got = s.api("mapping", page="compare", slot="current", extra1="std:% Complete", **MAP)
        _said(seen, "compare mapped", "the mapping", got)
        _collect(s, seen, "compare mapped", "compare")
        keys = [one["key"] for one in got["linkable"]]
        linked = s.api("links", page="compare", action="add", pred=keys[0], succ=keys[1])
        _said(seen, "compare mapped", "a link", linked)
        for what, fields in (
            ("a target that is no number", {"target": "four"}),
            ("a target", {"target": "4"}),
        ):
            _said(seen, "compare target", what, s.api("target", page="compare", **fields))
        _said(seen, "compare target", "a switch word", s.api("slack", page="compare", show="yes"))
        _said(
            seen,
            "compare target",
            "the switches",
            s.api("slack", page="compare", show="on", change="on"),
        )
        _collect(s, seen, "compare target", "compare")
        _said(
            seen,
            "compare target off",
            "the switches",
            s.api("slack", page="compare", show="off", change="off"),
        )
        _collect(s, seen, "compare target off", "compare")
        _said(
            seen,
            "compare window",
            "the window",
            s.api("window", page="compare", start="2026-03-01", end="2026-03-08", action="apply"),
        )
        _collect(s, seen, "compare window", "compare")
        _said(
            seen,
            "compare window",
            "an empty window",
            s.api("window", page="compare", start="2031-01-01", end="2031-02-01", action="apply"),
        )
        _collect(s, seen, "compare empty window", "compare")
        s.api("window", page="compare", action="clear")
        _said(seen, "compare swapped", "the swap", s.api("swap", page="compare"))
        _collect(s, seen, "compare swapped", "compare")
        # two calendars that count a day differently: the slack change is not computed, and said
        _said(seen, "compare two day lengths", "the drop", s.drop("Long.xml", LONG_APRIL, "prior"))
        _said(
            seen,
            "compare two day lengths",
            "the mapping",
            s.api("mapping", page="compare", slot="prior", **MAP),
        )
        _collect(s, seen, "compare two day lengths", "compare")
        # the committed pair: real converter output, a target that is a drawn task (each drop
        # replaces its slot: a schedule stands in both throughout)
        for slot, name in (("prior", "TP4_DataCenter_v1"), ("current", "TP4_DataCenter_v2")):
            _said(
                seen,
                "compare projects",
                f"the {slot} drop",
                s.drop(f"{slot}.xml", _project(name), slot),
            )
            got = s.api("mapping", page="compare", slot=slot, lane="std:WBS", include="std:Active")
            _said(seen, "compare projects", f"the {slot} mapping", got)
        _said(seen, "compare projects", "the target", s.api("target", page="compare", target="5"))
        _said(
            seen,
            "compare projects",
            "the switches",
            s.api("slack", page="compare", show="on", change="on"),
        )
        _collect(s, seen, "compare projects", "compare")
    finally:
        s.close()


def _restored_sessions(seen: Seen) -> None:
    """Each schedule slide restored through the record's doors — the PowerPoint's and the PDF's
    JSON, the workbook's sheets — where the document holds no schedule; then its refusals, and
    what it exports again."""
    for origin, page in (("timeline left out", "timeline"), ("compare target", "compare")):
        for kind in ("pptx", "pdf", "xlsx"):
            session = f"{origin} restored from its {kind}"
            s = Studio()
            try:
                got = s.drop(
                    f"export.{kind}",
                    seen.exports[(origin, kind)],
                    "compare" if page == "compare" else "",
                    kind="restore",
                )
                assert got["label"] == f"Restored from export.{kind}", got.get("toast")
                _said(seen, session, "the restore", got)
                _collect(s, seen, session, page)
                slot = {"slot": "current"} if page == "compare" else {}
                _said(seen, session, "a mapping", s.api("mapping", page=page, **slot, **MAP))
                if page == "compare":
                    _said(seen, session, "a target", s.api("target", page=page, target="2"))
                    _said(seen, session, "a switch", s.api("slack", page=page, show="off"))
            finally:
                s.close()


def _without_record(deck: bytes) -> bytes:
    """The deck as a program that drops the custom XML part re-saves it: every shape and its alt
    text kept, the record and every pointer to it gone."""
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(deck)) as src, zipfile.ZipFile(out, "w") as dst:
        for info in src.infolist():
            blob = src.read(info.filename)
            if info.filename.startswith("customXml/"):
                continue
            if info.filename == "[Content_Types].xml":
                blob = re.sub(rb'<Override PartName="/customXml/[^>]*/>', b"", blob)
            if info.filename.endswith(".rels"):
                blob = re.sub(rb"<Relationship [^>]*customXml[^>]*/>", b"", blob)
            dst.writestr(info.filename, blob, zipfile.ZIP_DEFLATED)
    return out.getvalue()


def _fallback_sessions(seen: Seen) -> None:
    """A deck that lost its record, rebuilt from its shapes (G27) — and what it exports again."""
    for origin, page in (("timeline left out", "timeline"), ("compare target", "compare")):
        session = f"{origin} rebuilt from its deck"
        s = Studio()
        try:
            got = s.drop(
                "deck.pptx",
                _without_record(seen.exports[(origin, "pptx")]),
                "compare" if page == "compare" else "",
                kind="restore",
            )
            assert got["label"] == "Restored from deck.pptx", got.get("toast")
            _said(seen, session, "the restore", got)
            _collect(s, seen, session, page)
            slot = {"slot": "current"} if page == "compare" else {}
            _said(seen, session, "a mapping", s.api("mapping", page=page, **slot, **MAP))
            if page == "compare":
                _said(seen, session, "a target", s.api("target", page=page, target="2"))
        finally:
            s.close()


def _let_go_session(seen: Seen) -> None:
    """MAX_HELD + 1 schedules loaded in turn (nine: the bound keeps EIGHT since LODESTAR 2.7,
    item 9), so the first capture's document
    no longer holds its schedule — and was NOT restored from a record."""
    s = Studio()
    try:
        # MOVED BY NAME (LODESTAR 2.7, item 9, A188): the bound keeps EIGHT; nine is one past it
        for n in range(1, _MAX_HELD + 2):
            s.drop(f"plan{n}.xml", _variant(n))
            s.api("mapping", page="timeline", **MAP)
        # back to the first schedule, its fields chosen (a slide is drawn). Undo until it is
        # there, not a counted number of steps: a schedule that replaces a mapped one KEEPS its
        # fields (A1), so the mapping calls after the later drops change nothing and log no step
        for _ in range(2 * _MAX_HELD + 4):
            got = s.api("undo", page="timeline")
            if s.state.onepager is not None and s.state.onepager.source == "plan1.xml":
                break
        doc = s.state.onepager
        assert doc is not None and doc.source == "plan1.xml", doc
        assert doc.schedule is None and doc.schedule_digest, "the bound let no schedule go"
        _said(seen, "timeline let go", "the last undo", got)
        _collect(s, seen, "timeline let go", "timeline")
        _said(seen, "timeline let go", "a mapping", s.api("mapping", page="timeline", **MAP))
    finally:
        s.close()


def _other_pages(seen: Seen) -> None:
    """The launch page, and the stopped page as Quit writes it."""
    s = Studio()
    try:
        s.drop("March.xml", MARCH)
        status, body = s.get("/launch")
        assert status == 200
        seen.surfaces.append(("the launch page", "page /launch", canon(body.decode())))
        got = request(s.port, "POST", "/quit", body=b"", headers=[("Content-Length", "0")])
        assert got.status == 200, got.status
        seen.surfaces.append(("the stopped page", "page /quit", canon(got.body.decode())))
    finally:
        s.thread.join(timeout=10)
        s.server.server_close()


HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
#: The control's own list: a row that cannot be read, a status column, Unique IDs.
LIST_ROWS: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Alpha", 1, "Design Review", "1/15/2027", "1/15/2027", "Complete"),
    ("Alpha", 2, "Build", "2/1/2027", "4/15/2027", ""),
    ("Alpha", 3, "Bad date", "not a date", "", ""),
    ("Beta", 4, "Test", "5/1/2027", "6/30/2027", ""),
    ("Beta", 5, "Ship", "7/15/2027", "7/15/2027", ""),
)
#: ... and one too long for a slide: seventy swimlanes of one task each.
LONG_ROWS: tuple[tuple[object, ...], ...] = (
    HEAD,
    *((f"Lane {n:02d}", 100 + n, f"Task {n:02d}", "3/1/2027", "3/9/2027", "") for n in range(70)),
)


def _excel(studio: Studio, rows: tuple[tuple[object, ...], ...], name: str, slot: str = "") -> Any:
    from web.onepager_twin import twin_xlsx

    return studio.drop(name, twin_xlsx(rows, omit_blank=True), slot)


def _control_sessions(seen: Seen) -> None:
    """Excel lists through the same routes: where the sheet words are TRUE, and must be found."""
    s = Studio()
    try:
        _said(seen, "excel timeline", "the drop", _excel(s, LIST_ROWS, "list.xlsx"))
        _collect(s, seen, "excel timeline", "timeline")
        _said(
            seen,
            "excel window",
            "the window",
            s.api("window", page="timeline", start="2027-01-01", end="2027-03-01", action="apply"),
        )
        _collect(s, seen, "excel window", "timeline")
        s.api("window", page="timeline", action="clear")
        _said(seen, "excel capacity", "the drop", _excel(s, LONG_ROWS, "long.xlsx"))
        _collect(s, seen, "excel capacity", "timeline")
        _said(seen, "excel empty", "the drop", _excel(s, (HEAD,), "empty.xlsx"))
        _collect(s, seen, "excel empty", "timeline")
        _said(seen, "excel pair", "the example", s.api("example", page="compare"))
        _collect(s, seen, "excel pair", "compare")
        _said(seen, "excel empty pair", "the prior", _excel(s, (HEAD,), "a.xlsx", "prior"))
        _said(seen, "excel empty pair", "the current", _excel(s, (HEAD,), "b.xlsx", "current"))
        _collect(s, seen, "excel empty pair", "compare")
    finally:
        s.close()


# --- what stays true whatever is loaded: help about the Excel template itself ---------------------


def exempt_texts() -> tuple[str, ...]:
    """The static Excel help, in canonical form — exempt BY OBJECT (each is LODESTAR's own
    constant, whatever it says): what an Excel list holds, the tour's first step, and what the
    risk register — a workbook whatever the list slot holds — carries."""
    from schedule_forensics.web import lodestar_studio as studio

    return (canon(studio.COLUMNS_HELP), canon(studio.TOUR[0][2]), canon(studio.RISK_COLUMNS_HELP))


# --- the table: every function that carries a sheet word, typed -----------------------------------

#: The modules that write the sentences: the shared report and page modules, and LODESTAR's own.
SENTENCE_MODULES: tuple[str, ...] = (
    "reports/onepager.py",
    "reports/onepager_compare.py",
    # LODESTAR 2.10: what a timeline that cannot be is refused with
    "reports/onepager_tiers.py",
    "reports/pptx.py",
    "web/onepager.py",
    "web/onepager_compare.py",
    "web/onepager_actions.py",
    "web/onepager_common.py",
    "web/lodestar_studio.py",
    "web/lodestar_launch.py",
    "web/lodestar_actions.py",
    "web/lodestar_schedule.py",
)
#: What marks a string literal as one that may speak of a sheet (looser than ``PATTERNS``: an
#: f-string's "row " is followed by a hole, not by a digit).
_STEM = re.compile(
    r"(?<![-\w])[Rr]ows?\b(?!-)|[Cc]olumn|(?<![-\w.])[Ss]heets?\b|no calendar|usable|list first"
    r"|[Ss]kipped|No list loaded|One list loaded"
)
_IDENTIFIER = re.compile(r"[a-z_]+")

HELPER = "answers through the helper"
READER = (
    "never: the sheet reader — a schedule's document is written from select(), never parsed (G29)"
)
POLARIS = "never: Polaris²'s own page, which LODESTAR does not serve and which holds no schedule"
EXCEL_UPLOAD = (
    "never: a workbook's upload — a schedule is handed to perform() already read, and lands "
    "through lodestar_actions._schedule_loaded"
)
SLIDE_ROWS = "plain: it counts the slide's or a table's own rows, and cites no sheet"
TIMELINE_ROWS = "plain: the rows of the slide's timeline (years, quarters, months), never a sheet's"
REGISTER = "plain: the risk register's rows — a workbook whatever the list slot holds"
#: ``module.qualified name -> how it is true of a schedule``. Three kinds of FUNCTION: it
#: ``answers through the helper``; it is ``never:`` handed a schedule document, because …; or its
#: words are ``plain:`` — true whatever is loaded. A module CONSTANT is ``excel:`` (said of an
#: Excel list only, by whom), ``help:`` (the static Excel help, exempt by object) or ``plain:``.
TABLE: dict[str, str] = {
    # reports/onepager.py — the model, the sheet reader, the layout's sentences
    "reports.onepager.UID_REMEDY_LEAD": "excel: the sheet reader's remedy (uid_remedy_of)",
    "reports.onepager.UID_REMEDY": "excel: the sheet reader's remedy",
    "reports.onepager.older_layout_note": "never: handed a column letter; names a sheet's layout",
    "reports.onepager.OLDER_LAYOUT_NOTE": "excel: a sheet's layout; a schedule's layout_note is ''",
    "reports.onepager.Words.left_out": "the helper itself",
    "reports.onepager.Words.at": "the helper itself",
    "reports.onepager.Words.ats": "the helper itself",
    "reports.onepager.status_label": (
        "never: handed column letters, never a document — a schedule's is '' and it then says ''"
    ),
    "reports.onepager.detect_layout": READER,
    "reports.onepager._row_span": READER,
    "reports.onepager._row_span.bad": READER,
    "reports.onepager._rows_text": READER,
    "reports.onepager._uid_header": READER,
    "reports.onepager.read_sheet": READER,
    "reports.onepager._read_sheet": READER,
    "reports.onepager._uid_notes": READER,
    "reports.onepager._uid_remedy": READER,
    "reports.onepager.parse_workbook": READER,
    "reports.onepager.parse_numbered_workbook": READER,
    "reports.onepager.size_notes": HELPER,
    # W: it counts the rows — a schedule's slide, the tasks — the words it is handed say. Re-typed
    # by stage Pb (G4, LEAD-RULINGS-A178 R-30): LODESTAR draws every slide on the DECK, where the
    # chips never yield [PT-01], so no schedule's slide reaches it — the census holds it to that
    "reports.onepager.legend_chips_note": (
        "never: only the OLD one-slide seam's legend gives up its chips, and LODESTAR draws every "
        "slide on the deck, where they never yield [PT-01]"
    ),
    # LODESTAR 2.5 P (A177 R-10): build_layout's draw is now _timeline's (shared with the deck),
    # NOT verbatim (an AST compare first differs at its 11th statement) — a new function, typed
    # by its own class: it asks the helper, and the census reaches it
    "reports.onepager._timeline.draw": HELPER,
    "reports.onepager.slides_note": (
        "never: handed a count and the words its caller asked the helper for (words(derived), "
        "CompareDoc.said) — never a document; a pair of schedules is told 'every compared task'"
    ),
    "reports.onepager.onepager_tableset": HELPER,
    # reports/onepager_compare.py — the comparison's sentences
    "reports.onepager_compare.complete_count": HELPER,
    "reports.onepager_compare._collapse": (
        "plain: its status-column words are said where two copies of ONE row disagree in their "
        "status cell — a schedule's task has no such cell, and no two of its tasks collapse"
    ),
    "reports.onepager_compare.UID_PROBLEM_END": (
        "excel: a Unique ID on two rows — the schedule reader refuses a file with one"
    ),
    "reports.onepager_compare.TIE_PROBLEM_END": (
        "excel: a tie needs rows with no Unique ID of their own — a schedule's task has one"
    ),
    "reports.onepager_compare.compare_onepager_docs.was": HELPER,
    "reports.onepager_compare.compare_onepager_docs": HELPER,
    # LODESTAR 2.5 P (A177 R-10): build_compare_layout's body is now _compare's, NOT verbatim
    "reports.onepager_compare._compare": "plain: an internal error's message",
    "reports.onepager_compare._compare.draw": HELPER,
    "reports.onepager_compare.SUMMARY_COUNTS_ALL": (
        "excel: two lists' or a mixed pair's — a pair of schedules is told "
        "SUMMARY_COUNTS_ALL_TASKS (W)"
    ),
    "reports.onepager_compare.compare_tableset": HELPER,
    "reports.pptx.left_off_text": (
        "never: handed the layout, whose left-off lines the layout wrote through the helper; its "
        "own sentence counts the slide's rows"
    ),
    # web/onepager.py — the shared Timeline pieces, and Polaris²'s page
    "web.onepager.risks_view": REGISTER,
    "web.onepager.option_label": (
        "never: handed a label, a row and a place — a schedule's item comes with its place "
        "(linkable_places asks the helper), and only an item without one is told by its row"
    ),
    "web.onepager.WINDOW_LEAVES_OFF": SLIDE_ROWS,
    "web.onepager._data_table": POLARIS,
    "web.onepager.LEFT_OFF_LEAD": (
        "excel: a list's or a mixed pair's fallback lead — a schedule's slide is told "
        "LEFT_OFF_LEAD_TASKS where the caller names its words (W)"
    ),
    "web.onepager.left_off_block": POLARIS,
    "web.onepager.COLUMNS_HELP": "help: what an Excel list holds",
    "web.onepager._dropzone": POLARIS,
    "web.onepager.EMPTY_HEAD": (
        "excel: said with nothing loaded, or of an Excel list with no usable row — a schedule's "
        "page asks lodestar_schedule.timeline_waits"
    ),
    "web.onepager._onepager_body": POLARIS,
    # web/onepager_compare.py — the shared Compare pieces, and Polaris²'s page
    "web.onepager_compare._data_table": POLARIS,
    "web.onepager_compare._change_log_table": POLARIS,
    "web.onepager_compare._change_log_panel": POLARIS,
    "web.onepager_compare._summary_table": POLARIS,
    "web.onepager_compare._slot": POLARIS,
    "web.onepager_compare._slots": POLARIS,
    "web.onepager_compare._RULES": (
        "excel: shown verbatim for two Excel lists — lodestar_studio.rule_paras gives a pair of "
        "schedules LODESTAR's own seven"
    ),
    "web.onepager_compare.EMPTY_SUB": (
        "excel: said with no schedule in a slot — lodestar_schedule.compare_waits speaks for one"
    ),
    "web.onepager_compare.empty_head": (
        "never: handed a count — LODESTAR's studio asks lodestar_schedule.compare_waits first"
    ),
    "web.onepager_compare.matching_notice": HELPER,
    "web.onepager_compare._schedule_matching": HELPER,
    "web.onepager_compare.slide_sentences": HELPER,
    "web.onepager_compare._onepager_compare_body": POLARIS,
    # web/onepager_actions.py — the shared actions
    "web.onepager_actions.read_list": EXCEL_UPLOAD,
    "web.onepager_actions._why_empty": EXCEL_UPLOAD,
    "web.onepager_actions.load_list": EXCEL_UPLOAD,
    "web.onepager_actions.load_compare": EXCEL_UPLOAD,
    "web.onepager_actions.load_risks": "never: the risk register's upload",
    "web.onepager_actions._from_shapes": (
        "never: handed a deck's shapes — its words follow the deck's Title marker, and are "
        "pinned in tests/reports/test_deck_fallback_schedule.py"
    ),
    "web.onepager_actions._no_timeline_slide": HELPER,
    "web.onepager_actions._no_compare_slide": HELPER,
    "web.onepager_actions._NO_ITEMS_IN_LIST": "plain: said of the Excel list beside a schedule",
    "web.onepager_actions.onepager_workbook": HELPER,
    "web.onepager_actions.compare_workbook": HELPER,
    "web.onepager_actions._NO_ITEMS": "excel: an Excel list's — a schedule's is _NO_TASKS",
    "web.onepager_actions._NO_ROWS": "excel: two Excel lists' — with a schedule, _NO_FILE_ROWS",
    # web/onepager_common.py — Polaris²'s chrome, and the slides' source line (stage Ps: the
    # "N rows" of the Compare source line moved here from compare_pptx / compare_pdf, word for word)
    # E-04-T1 (WP-3): the reason said "it counts the slide's own rows" — true of an Excel pair; of
    # a SCHEDULE pair the line says "121 rows" for 121 compared TASKS (a pinned line: the typed
    # lines of test_lodestar_progress_page.py), a list word LIST_WORDS (a closed list) never holds.
    "web.onepager_common.compare_source": (
        "plain: it cites no sheet; its '<n> rows' counts the comparison's own rows — TASKS, for a "
        "schedule pair, said 'rows' on the pinned line (E-04-T1)"
    ),
    "web.onepager_common.COMPARE_EXPLAINER": (
        "excel: Polaris²'s — lodestar_studio.compare_explainer gives a pair with a schedule its own"
    ),
    "web.onepager_common.uid_card": (
        "never: LODESTAR's studio asks the helper first (_card_said, _slot_info), and Polaris² "
        "holds no schedule"
    ),
    # web/lodestar_studio.py — the studio
    "web.lodestar_studio._risk_notices": REGISTER,
    "web.lodestar_studio.list_to_slide": "plain: the teaching animation's markup",
    # P1: it speaks through the words it is handed (a schedule's toolbar: "tasks", "the tables")
    "web.lodestar_studio._panel": HELPER,
    "web.lodestar_studio._risk_rows": REGISTER,
    "web.lodestar_studio._data_drawer": HELPER,
    "web.lodestar_studio._compare_rows": HELPER,
    "web.lodestar_studio._change_log": HELPER,
    "web.lodestar_studio._MIXED_RULE_LEAD": (
        "plain: says what a schedule does NOT have, beside an Excel list (a mixed pair only)"
    ),
    "web.lodestar_studio._MIXED_HOW": "plain: names the LIST's status column (a mixed pair only)",
    "web.lodestar_studio.compare_explainer": HELPER,
    "web.lodestar_studio._slot_info": HELPER,
    # LODESTAR 2.7, build 2: item 10's words ("Add an Excel column"; the help's "added as columns
    # to the Excel export") name the WORKBOOK's columns, where a schedule's added field goes —
    # true of a schedule; debt B's notice names an Excel LIST's rows, and asks the helper first
    "web.lodestar_studio.SCHEDULE_HELP": (
        "plain: a schedule's added fields are columns of the Excel export (item 10)"
    ),
    "web.lodestar_studio._schedule_card": (
        "plain: 'Add an Excel column' — a schedule's field added to the Excel export (item 10)"
    ),
    "web.lodestar_studio._early_year_notices": HELPER,
    # LODESTAR 2.8, item 12 (the menu bar): Data ▸ "Excel columns…" and its pane — the plan's
    # menu table names it so ("Excel columns (added fields)"); item 10's words: a schedule's added
    # fields are columns of the Excel export. ``lsPaneColumns`` is the pane's id, not a sentence
    "web.lodestar_studio._columns_timeline": (
        "plain: the Data menu's 'Excel columns' pane — a schedule's fields added to the export"
    ),
    "web.lodestar_studio._columns_compare": (
        "plain: the Data menu's 'Excel columns' pane — a schedule's fields added to the export"
    ),
    "web.lodestar_studio.bar_region": (
        "plain: the Data menu's 'Excel columns…' entry and its pane's id (item 12)"
    ),
    # the lead's item-10 wording of the six-field line (A188, 2026-12-20): the cap's columns are
    # the Excel export's, where a schedule's added field goes — true of a schedule
    "web.lodestar_studio._SIX_SHOWN": (
        "plain: 'Six Excel columns are added' — a schedule's fields added to the Excel export"
    ),
    "web.lodestar_studio.RISK_COLUMNS_HELP": "help: what the risk register holds",
    "web.lodestar_studio._risks_section": REGISTER,
    "web.lodestar_studio.TOUR": "help: the tour's first step names the Excel template's columns",
    "web.lodestar_launch.HEROES": "plain: 'named, by row or by Unique ID' — each where it is true",
    "web.lodestar_actions.perform": "plain: the example pair's sentence — the template's own rows",
    # LODESTAR 2.10: a "row" of these is one of the timeline's own, whatever the slide draws
    **dict.fromkeys(
        (
            "reports.onepager_tiers._with_years",
            "reports.onepager_tiers.problem",
            "web.lodestar_actions._SCALE_LEFT_TOAST",
            "web.lodestar_actions._SCALE_NONE",
            "web.lodestar_actions._SCALE_NONE_TOAST",
            "web.lodestar_actions._SCALE_ROW",
            "web.lodestar_actions._SCALE_TOAST",
            "web.lodestar_actions._scale_warn",
            "web.lodestar_actions._timescale",
            "web.lodestar_studio.TIMESCALE_LINE",
            "web.lodestar_studio._timescale_section",
        ),
        TIMELINE_ROWS,
    ),
    "web.lodestar_schedule._PAIR_LINE": (
        "plain: 'an Excel list's Unique ID column' — true of the list a schedule may stand beside"
    ),
    "web.lodestar_schedule.compare_waits": HELPER,
    "web.lodestar_schedule._held": "plain: refuses an EXCEL list's mapping — 'its columns' is true",
    # LODESTAR 2.7, build 2, item 9 (a Timeline of several schedules): both name the Excel
    # EXPORT's columns, where a schedule's added field goes — true of a schedule
    "web.lodestar_schedule.assemble": (
        "plain: 'add more than 6 Excel columns' — a format-5 record's schedules' added fields"
    ),
    "web.lodestar_studio.HEADED_APART": (
        "plain: 'an Excel column of such a field' — the export's column of a field the files share"
    ),
}
#: The FUNCTIONS of the table (a module constant is named in capitals): each is judged by name
#: while the schedule sessions are served.
FUNCTIONS = sorted(
    name
    for name, how in TABLE.items()
    if (how == HELPER or how.startswith(("never:", "plain:")))
    and not name.rsplit(".", 1)[1].lstrip("_").isupper()
)


def _sheet_scopes(path: Path) -> dict[str, list[str]]:
    """``qualified name -> its string literals that carry a sheet stem`` for one module: a
    function's own name (``_timeline.draw``, ``Words.at``), or a module-level name's. Docstrings
    are not sentences; nor is a bare lower-case word outside an f-string (a key, a field name)."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    docstrings: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            first = node.body[0] if node.body else None
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                docstrings.add(id(first.value))
    found: dict[str, list[str]] = {}

    def walk(node: ast.AST, scope: str, in_fstring: bool) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                walk(child, f"{scope}.{child.name}" if scope else child.name, False)
                continue
            here = scope
            if not scope and isinstance(child, (ast.Assign, ast.AnnAssign)):
                target = child.targets[0] if isinstance(child, ast.Assign) else child.target
                if isinstance(target, ast.Tuple) and target.elts:
                    target = target.elts[0]
                if isinstance(target, ast.Name):
                    here = target.id
            if isinstance(child, ast.Constant) and isinstance(child.value, str):
                text = child.value
                spoken = in_fstring or not _IDENTIFIER.fullmatch(text)
                if id(child) not in docstrings and spoken and _STEM.search(text):
                    found.setdefault(here or "<module>", []).append(text)
            walk(child, here, in_fstring or isinstance(child, ast.JoinedStr))

    walk(tree, "", False)
    return found


def _asks_the_helper(path: Path, qualified: str) -> bool:
    """Whether the function's own body names the helper: ``words`` / ``Words``, or the words it
    was handed or took from a document (``said``, ``said_p`` …, ``doc.said``)."""
    node: ast.AST = ast.parse(path.read_text(encoding="utf-8"))
    for part in qualified.split("."):
        node = next(
            n
            for n in ast.walk(node)
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == part
        )
    names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
    names |= {n.attr for n in ast.walk(node) if isinstance(n, ast.Attribute)}
    names |= {a.arg for n in ast.walk(node) if isinstance(n, ast.arguments) for a in n.args}
    return any(n in ("words", "Words") or n.startswith("said") for n in names)


# --- the census, taken once -----------------------------------------------------------------------


@cache
def _schedule_census() -> Seen:
    """Every schedule session, served under the hook. No slot is ever EMPTY while it runs and no
    Excel list or risk register is loaded: whatever is said, is said of a schedule."""
    seen = Seen()
    with Watch(seen, frozenset(TABLE), exempt_texts()):
        _timeline_sessions(seen)
        _compare_sessions(seen)
        _restored_sessions(seen)
        _fallback_sessions(seen)
        _let_go_session(seen)
        _other_pages(seen)
    return seen


@cache
def _control_census() -> Seen:
    seen = Seen()
    with Watch(seen, frozenset(TABLE), ()):
        _control_sessions(seen)
    return seen


def _texts(seen: Seen, session: str, surface: str = "") -> str:
    """Everything ``session`` showed on the surfaces whose name starts with ``surface``."""
    got = [t for s, name, t in seen.surfaces if s == session and name.startswith(surface)]
    assert got, f"the census holds no {surface or 'surface'} of {session!r}"
    return "\n".join(got)


# --- the tests ------------------------------------------------------------------------------------


def test_the_census_sees_the_sheet_words_of_an_excel_session() -> None:
    """THE CONTROL. Excel lists through the same routes, read by the same readers: every kind of
    sheet word is found, on every kind of surface — the answers, the pages, the state and INSIDE
    all three exports — and the hook names the functions that wrote them. A census that finds
    nothing here would prove nothing about a schedule."""
    seen = _control_census()
    assert seen.errors == []
    found = seen.found()
    by_surface = Counter(surface.split(" ")[0] for _session, surface, _w, _c in found)
    assert set(by_surface) == {"answer", "page", "api", "pptx", "pdf", "xlsx"}, by_surface
    # LODESTAR 2.5 (stage Px): no export leaves a row off for space, so the left-off rows — one
    # "row N" each, most of what the exports used to carry — are on none of them; the exports'
    # floor is what they write without them (measured at the Px build: pptx 10, pdf 7, xlsx 15)
    pages = {k: n for k, n in by_surface.items() if k in ("answer", "page", "api")}
    exports = {k: n for k, n in by_surface.items() if k in ("pptx", "pdf", "xlsx")}
    assert all(count >= 30 for count in pages.values()), by_surface
    assert all(count >= 5 for count in exports.values()), by_surface
    kinds = {
        name
        for name, pattern in PATTERNS.items()
        for _session, _surface, words, _context in found
        if re.fullmatch(pattern, words)
    }
    assert kinds == set(PATTERNS), sorted(set(PATTERNS) - kinds)
    named = set(seen.charged)
    assert named >= {
        "web.onepager_common.uid_card",
        "web.onepager.option_label",
        "web.lodestar_studio._slot_info",
        # (re-pinned by stage Pb, G4: ``reports.onepager.size_notes`` and
        # ``reports.onepager._timeline.draw`` wrote their sheet words only in the OLD one-slide
        # seam's left-off and size sentences — nothing is left off the studio's slide now, and
        # no LODESTAR surface draws on that seam: they are no longer charged here)
        "reports.onepager.windowed_doc",
        "reports.onepager.status_label",
        "web.onepager_compare.matching_notice",
        "web.onepager_compare.slide_sentences",
        "web.onepager_actions._why_empty",
    }, sorted(named)


def test_the_census_reads_inside_the_containers() -> None:
    """A PowerPoint and a workbook are zips and a PDF's streams are deflated: the sheet words an
    Excel session's exports carry are in NONE of the three files' own bytes, and in every one
    once it is read inside — so a census that searched the bytes would count nothing."""
    seen = _control_census()
    for kind in ("pptx", "pdf", "xlsx"):
        files = [data for (_session, made), data in seen.exports.items() if made == kind]
        assert len(files) >= 4, (kind, len(files))
        read_inside = sum(len(hits(text)) for data in files for _part, text in inside(data))
        in_the_bytes = sum(len(hits(canon(data.decode("latin-1")))) for data in files)
        # >= 5, not 30 (LODESTAR 2.5, stage Px): the left-off rows are on no export any more
        assert read_inside >= 5 and in_the_bytes == 0, (kind, read_inside, in_the_bytes)


def test_no_surface_of_a_schedule_session_cites_a_sheet() -> None:
    """Everything a schedule session shows or exports — live, restored through each of the
    record's doors, rebuilt from a deck that lost its record, let go by the session log —
    carries no sheet word. And the census saw the sessions it claims: a schedule's own sentences
    are found on the page, in the state and inside every export."""
    seen = _schedule_census()
    assert seen.errors == []
    assert seen.found(exempt_texts()) == []
    sessions = {session for session, _surface, _text in seen.surfaces}
    assert len(sessions) == 28, sorted(sessions)
    assert len(seen.exports) >= 48, len(seen.exports)
    # what it is held to seeing: a schedule's sentences, where each is said
    left = "2 flagged tasks left out: Unique ID 12 (no swimlane value) and Unique ID 0"
    for surface in ("page", "api", "xlsx"):
        assert left in _texts(seen, "timeline left out", surface), surface
    for surface in ("page", "api", "pptx", "pdf"):
        assert "1 at 100 % complete · moves in calendar days" in _texts(
            seen, "compare target", surface
        ), surface
    renamed = "Unique ID 2 (Engineering · Build phase one): it was named “Build” in the prior"
    for surface in ("page", "api", "xlsx"):
        assert renamed in _texts(seen, "compare mapped", surface), surface


@pytest.mark.parametrize("function", FUNCTIONS)
def test_no_sentence_about_a_schedule_cites_a_sheet(function: str) -> None:
    """Function by function, while the schedule sessions are served: none of the typed functions
    is the one that wrote a sheet word; one typed ``never:`` was handed no schedule document; and
    one that answers through the helper was really reached — so its answer was judged."""
    seen = _schedule_census()
    assert seen.charged.get(function) is None, seen.charged[function][:3]
    how = TABLE[function]
    if how.startswith("never:"):
        assert seen.handed[function] == 0, f"{function} was handed a schedule document"
    if how == HELPER:
        assert seen.calls[function] > 0, f"the census never reached {function}"


def test_no_other_function_wrote_a_sheet_word_about_a_schedule() -> None:
    """... and no function OUTSIDE the table did either (one that gained such a word by a
    variable, or lives in a module the table does not read)."""
    seen = _schedule_census()
    assert seen.charged == {}, {name: said[:2] for name, said in seen.charged.items()}


def test_every_function_that_carries_a_sheet_word_is_typed() -> None:
    """The guard that keeps the census whole: every function and module constant of the
    sentence modules whose string literals carry a sheet stem is in ``TABLE`` — a function that
    gains such a word without an entry is red, and so is an entry whose function is gone. One
    typed as answering through the helper names the helper in its own body."""
    carried: dict[str, Path] = {}
    for module in SENTENCE_MODULES:
        path = SRC / module
        tail = module.removesuffix(".py").replace("/", ".")
        for scope in _sheet_scopes(path):
            carried[f"{tail}.{scope}"] = path
    assert sorted(set(carried) - set(TABLE)) == [], "carries a sheet word and is not typed"
    assert sorted(set(TABLE) - set(carried)) == [], "typed, and carries no sheet word any more"
    for name, how in TABLE.items():
        assert (
            how == HELPER
            or how.split(":")[0] in ("never", "plain", "excel", "help")
            or (how == "the helper itself")
        ), (name, how)
        if how == HELPER:
            module, _, qualified = name.partition(".")[2].partition(".")
            assert _asks_the_helper(carried[name], qualified), f"{name} does not ask the helper"
    # the static help is exempt by OBJECT: exactly the three the table calls help
    assert sorted(name for name, how in TABLE.items() if how.startswith("help:")) == [
        "web.lodestar_studio.RISK_COLUMNS_HELP",
        "web.lodestar_studio.TOUR",
        "web.onepager.COLUMNS_HELP",
    ]


# --- mutation: a function that answers past the helper is named -----------------------------------

#: ``function -> (its line that asks the helper, the same line asking for an Excel list's
#: words whatever the document, who is then charged)``. ``_slot_info``'s mutant falls through to
#: the Excel line, whose Unique-ID clause is ``uid_card``'s: both are named.
BYPASSES: dict[str, tuple[str, str, set[str]]] = {
    "reports.onepager.windowed_doc": (
        "said = words(doc.derived)",
        "said = words()",
        {"reports.onepager.windowed_doc"},
    ),
    "reports.onepager_compare.complete_count": (
        "done, said = doc.totals.complete, doc.said",
        "done, said = doc.totals.complete, words()",
        {"reports.onepager_compare.complete_count"},
    ),
    "web.onepager_actions._no_timeline_slide": (
        "if doc is not None and words(doc.derived).schedule:",
        "if doc is not None and words().schedule:",
        {"web.onepager_actions._no_timeline_slide"},
    ),
    "web.lodestar_studio._slot_info": (
        "if words(doc.derived).schedule:",
        "if words().schedule:",
        {"web.lodestar_studio._slot_info", "web.onepager_common.uid_card"},
    ),
}


def _small_sessions(seen: Seen) -> None:
    """One schedule on the Timeline — unmapped, then mapped under a window — and a mapped pair."""
    s = Studio()
    try:
        _said(seen, "small unmapped", "the drop", s.drop("March.xml", MARCH))
        _collect(s, seen, "small unmapped", "timeline")
        s.api("mapping", page="timeline", **MAP)
        s.api("window", page="timeline", start="2026-03-01", end="2026-03-08", action="apply")
        _collect(s, seen, "small window", "timeline")
        s.drop("March.xml", MARCH, "prior")
        s.drop("April.xml", APRIL, "current")
        for slot in ("prior", "current"):
            _said(seen, "small pair", slot, s.api("mapping", page="compare", slot=slot, **MAP))
        _collect(s, seen, "small pair", "compare")
    finally:
        s.close()


def _bypassed(
    monkeypatch: pytest.MonkeyPatch, function: str, asks: str, bypasses: str
) -> types.FunctionType:
    """``function`` compiled again from its OWN source with the line that asks the helper
    replaced, and bound wherever the original is (every module that imported it by name)."""
    tail, _, name = function.rpartition(".")
    module = sys.modules[f"schedule_forensics.{tail}"]
    original = getattr(module, name)
    source = textwrap.dedent(inspect.getsource(original))
    assert source.count(asks) == 1, (function, source.count(asks))
    scope: dict[str, Any] = {}
    code = compile(source.replace(asks, bypasses), original.__code__.co_filename, "exec")
    exec(code, vars(module), scope)  # the module's own source, one line changed
    mutant = scope[name]
    assert isinstance(mutant, types.FunctionType)
    bound = 0
    for other in list(sys.modules.values()):
        if getattr(other, "__name__", "").startswith("schedule_forensics."):
            for attribute, value in list(vars(other).items()):
                if value is original:
                    monkeypatch.setattr(other, attribute, mutant)
                    bound += 1
    assert bound >= 1, function
    return mutant


def test_the_small_sessions_are_clean_before_any_mutant() -> None:
    """The mutants' control: the sessions they run under charge no function as they stand."""
    seen = Seen()
    with Watch(seen, frozenset(TABLE), exempt_texts()):
        _small_sessions(seen)
    assert seen.errors == [] and seen.charged == {} and seen.found(exempt_texts()) == []


@pytest.mark.parametrize("function", sorted(BYPASSES))
def test_mutation_a_function_that_bypasses_the_helper_is_named(
    function: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ONE function made to answer past the helper — its own source, the one line that asks
    ``words`` for the document's words changed to ask for an Excel list's — and the census is red
    BY THAT FUNCTION'S NAME: the hook charges it (and nothing it did not cause), and the sheet
    words are on the surfaces."""
    asks, bypasses, charged = BYPASSES[function]
    mutant = _bypassed(monkeypatch, function, asks, bypasses)
    seen = Seen()
    watch = Watch(seen, frozenset(TABLE) | {function}, exempt_texts())
    for code, _name in _codes(mutant.__code__, function.rpartition(".")[0]):
        watch.watch(code, function)  # the mutant stands where the function stood
    with watch:
        _small_sessions(seen)
    assert seen.errors == []
    assert seen.calls[function] > 0, "the mutant was never reached: the patch is inert"
    assert set(seen.charged) == charged, {k: v[:2] for k, v in seen.charged.items()}
    assert seen.found(exempt_texts()) != []


# --- G30's own cases: what a schedule's page says -------------------------------------------------

NOTHING_YET = (
    "Nothing is drawn yet: choose the field that names each task's swimlane and the flag that "
    "marks the tasks to draw."
)


def test_a_schedule_with_nothing_mapped_is_never_told_to_load_a_list() -> None:
    """A schedule dropped on a slot starts with no field chosen: nothing is drawn — and the page
    says what was read and what to choose. Its takeaway, its line, its card, its slot line and
    the exports' refusals are a schedule's; none says a list is missing, has no usable rows, or
    must be loaded first."""
    seen = _schedule_census()
    page = _texts(seen, "timeline unmapped", "api state")
    state = json.loads(_raw_state(seen, "timeline unmapped"))
    assert state["kind"] == "unusable" and state["takeaway"] == NOTHING_YET
    assert state["sub"] == (
        "TP1.xml is a schedule of 28 tasks. The slide draws the tasks its include flag marks, "
        "each in the swimlane its swimlane field names, with the start and finish dates the "
        "schedule stores."
    )
    assert "a schedule · nothing drawn yet" in page
    for kind in ("pptx", "pdf"):
        assert _texts(seen, "timeline unmapped", f"{kind} refused") == (
            f'{{"error": "{NOTHING_YET} There is no slide to export."}}'
        )
    # the workbook is still written — and says a schedule's words too
    book = _texts(seen, "timeline unmapped", "xlsx")
    assert NOTHING_YET in book and "Flagged tasks left out" in book
    # Compare: one schedule and an empty slot; then two schedules, neither mapped
    one = json.loads(_raw_state(seen, "compare one slot"))
    assert one["kind"] == "empty"
    assert one["takeaway"] == (
        "The PRIOR schedule is loaded — drop a file on the CURRENT slot to compare."
    )
    for kind, tail in (("pptx", "there is no slide"), ("xlsx", "nothing to export")):
        assert _texts(seen, "compare one slot", f"{kind} refused") == (
            '{"error": "the CURRENT slot is empty: Compare needs a PRIOR and a CURRENT — '
            f'{tail}"}}'
        )
    two = json.loads(_raw_state(seen, "compare unmapped"))
    assert two["kind"] == "unusable"
    assert two["takeaway"] == (
        "Nothing to compare yet: the PRIOR schedule draws no task and the CURRENT schedule "
        "draws no task."
    )
    assert two["sub"] == f"PRIOR: {NOTHING_YET} CURRENT: {NOTHING_YET}"
    assert "Loaded April.xml · a schedule · nothing drawn yet." in _texts(
        seen, "compare unmapped", "api state"
    )
    assert _texts(seen, "compare unmapped", "pdf refused") == (
        f'{{"error": "no task is drawn yet — there is no slide. PRIOR: {NOTHING_YET} '
        f'CURRENT: {NOTHING_YET}"}}'
    )
    for session in ("timeline unmapped", "compare one slot", "compare unmapped"):
        said = _texts(seen, session)
        for never in ("No list loaded", "list first", "usable rows", "One list loaded"):
            assert never not in said, (session, never)


def _raw_state(seen: Seen, session: str) -> str:
    """The session's ``/api/state`` as the server sent it — its canonical text is still JSON
    once the regions' markup is gone, so the plain fields can be read back."""
    text = _texts(seen, session, "api state")
    fields = {}
    for key in ("kind", "takeaway", "sub"):
        found = re.search(rf'"{key}": "((?:[^"\\\\]|\\\\.)*?)"(?=, ")', text)
        assert found, (session, key)
        fields[key] = found.group(1)
    return json.dumps(fields)


def test_a_left_out_project_summary_task_is_named_by_its_reason_never_its_name() -> None:
    """G51 (ruling 13): task 0, the project summary, is left out and said so by its REASON —
    "Unique ID 0 (the project summary task)" — never "(no name)" (false: it has a name, withheld)
    and never the Title the converter writes as its name. The file's Title is on NO surface of
    any session; and no EXPORT — read inside — carries the name of a left-out task (G35: the
    page alone may name one, from the schedule it holds)."""
    seen = _schedule_census()
    for session in (
        "timeline left out",
        "compare mapped",
        "timeline left out restored from its pdf",
    ):
        said = _texts(seen, session, "api state")
        assert "Unique ID 0 (the project summary task)" in said, session
    everything = "\n".join(text for _session, _surface, text in seen.surfaces)
    assert "(no name)" not in everything and TITLE not in everything
    exported = "\n".join(
        text
        for _session, surface, text in seen.surfaces
        if surface.split(" ")[0] in ("pptx", "pdf", "xlsx")
    )
    assert LEFT_OUT_NAME not in exported
    # the search sees a DRAWN task's name in the same exports
    for kind in ("pptx", "pdf", "xlsx"):
        assert "Build phase one" in _texts(seen, "compare target", kind), kind


def test_a_schedule_slide_that_leaves_tasks_off_names_them_by_unique_id() -> None:
    """G48, G50: a schedule slide that leaves tasks OFF — outside its date window — names each by
    swimlane, name, dates and "Unique ID N", never "row N", on the page's state and the
    workbook's Notes. Past what one slide holds NOTHING is left off any more (LODESTAR 2.5: the
    exports since stage Px, the studio's page since stage Pb — re-pinned, ruling 23): the deck's
    sentence says how many slides, in the schedule's words, on the state and in the workbook."""
    seen = _schedule_census()
    line = "Chain 02 step 020 · Chain 02 step 020 (12/12/20 to 2/24/21, Unique ID 40)"
    lead = (
        "This schedule does not fit one slide even at the smallest size: the last 81 of its "
        "flagged tasks are left off the slide (named below) and 39 are drawn, in 39 rows across "
        "39 swimlanes. Flag fewer tasks, or split them between two one-pagers."
    )
    # NOTHING leaves a task off for space (LODESTAR 2.5): not the exports (stage Px) and not the
    # page (stage Pb, G4 — re-pinned: "nothing is left off the studio's slide", ruling 23) — the
    # deck draws every flagged task once, on as many slides as it takes, and says how many
    for surface in ("api state", "pptx", "pdf", "xlsx"):
        said = _texts(seen, "timeline capacity", surface)
        assert line not in said and lead not in said, surface
        # (the state's regions carry the static demo blurb "items left off are named")
        assert ("Tasks left off the slide" if surface == "api state" else "left off") not in said
    deck = zipfile.ZipFile(io.BytesIO(seen.exports[("timeline capacity", "pptx")]))
    slides = [n for n in deck.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
    for surface in ("api state", "xlsx"):
        needs = re.findall(
            r"This schedule needs (\d+) slides so that its labels stay readable \(at least 5\.0 "
            r"pt\): every flagged task is drawn once\.",
            _texts(seen, "timeline capacity", surface),
        )
        # the workbook says it once; the state in its notice, the notice's markup and page 1's
        # own notes (``layout`` and ``pages[0]``) — every time the same K
        assert needs and set(needs) == {str(len(slides))} and len(slides) >= 2, (surface, needs)
        assert surface != "xlsx" or len(needs) == 1, needs
    # the task the old slide left off is DRAWN on a page the state hands the studio
    assert "Chain 02 step 020" in _texts(seen, "timeline capacity", "api state")
    gone = "1.1 · Notice to proceed (1/5/26, Unique ID 11)"
    for surface in ("api state", "xlsx"):
        assert gone in _texts(seen, "timeline window", surface), surface
    for session in ("timeline capacity", "timeline window"):
        for kind in ("pptx", "pdf", "xlsx"):  # the exports carry no static help: read them bare
            assert not re.search(r"\brow \d", _texts(seen, session, kind)), (session, kind)


def test_a_schedule_the_log_let_go_is_not_said_to_be_restored_from_a_record() -> None:
    """B10's finding: the session log keeps four schedules; a capture past them keeps its
    document and lets its schedule go. Undone to, that document was NOT "restored from its
    record" — the refusal says what happened, and what a restored one says is unchanged."""
    seen = _schedule_census()
    let_go = _texts(seen, "timeline let go", "answer to a mapping")
    assert (
        # MOVED BY NAME (LODESTAR 2.7, item 9, A188): the sentence names the bound, now eight
        "The schedule on the list slot is not held: LODESTAR keeps at most 8 schedules in memory "
        "at a time, and this one was let go. Drop its file on the list slot again to change its "
        "fields."
    ) in let_go
    assert "restored from its record" not in _texts(seen, "timeline let go")
    restored = _texts(seen, "timeline left out restored from its xlsx", "answer to a mapping")
    assert (
        "The schedule on the list slot is not held: the slide was restored from its record. "
        "Drop its file on the list slot again to change its fields."
    ) in restored
    both = _texts(seen, "compare target restored from its pptx", "answer to a target")
    assert (
        "The PRIOR and CURRENT schedules are not held: the slide was restored from its record. "
        "Drop each one's file on its slot again to set a driving-slack target."
    ) in both
    # the card says the file is needed again, whichever way the schedule went
    for session in ("timeline let go", "timeline left out restored from its xlsx"):
        assert "its file is needed again to change its fields" in _texts(seen, session, "api state")


def test_a_slide_rebuilt_from_its_deck_says_so_and_exports_no_false_sentence() -> None:
    """B5's findings: a deck that lost its record is rebuilt from its shapes. Its fields are
    then NOT known — never "Nothing is drawn yet" beside drawn rows — its schedule is not held
    because the deck lost its record (never "restored from its record"), and the workbook it
    exports again carries the same true sentences."""
    seen = _schedule_census()
    lost = (
        "The fields this slide was drawn with are not known: they were in the record its deck "
        "lost. Drop the schedule's file again to choose them."
    )
    for session, slot in (
        ("timeline left out rebuilt from its deck", "The schedule on the list slot"),
        ("compare target rebuilt from its deck", "The CURRENT schedule"),
    ):
        for surface in ("api state", "xlsx"):
            assert lost in _texts(seen, session, surface), (session, surface)
        everything = _texts(seen, session)
        assert "Nothing is drawn yet" not in everything, session
        assert "restored from its record" not in everything, session
        assert (
            f"{slot} is not held: the slide was rebuilt from the shapes of a deck that had lost "
            "its record."
        ) in _texts(seen, session, "answer to a mapping")


def test_the_rules_are_polaris_seven_for_excel_lists_and_lodestars_own_for_schedules() -> None:
    """The matching rules. Two Excel lists are shown Polaris²'s seven paragraphs, verbatim — and
    there are SEVEN (the studio's comment said six). Two schedules are shown LODESTAR's own
    seven, the same subjects as they are true of schedules; a mixed pair, a lead that says what
    is true of the schedule, then Polaris²'s seven."""
    from schedule_forensics.web import lodestar_studio as studio
    from schedule_forensics.web import onepager_compare as page_compare

    polaris = tuple(re.findall(r"<p>.*?</p>", page_compare._RULES, flags=re.S))
    heads = [re.match(r"<p><b>(.*?)</b>", p).group(1) for p in polaris]  # type: ignore[union-attr]
    assert heads == [
        "The key.",
        "A rename or a swimlane move.",
        "The change log.",
        "The unit.",
        "Which list is prior.",
        "The status column.",
        "Logic links.",
    ]
    assert studio.rule_paras(op.words()) == polaris
    assert studio.rule_paras(op.words("", "")) == polaris
    own = studio.rule_paras(op.words("schedule", "schedule"))
    assert [re.match(r"<p><b>(.*?)</b>", p).group(1) for p in own] == [  # type: ignore[union-attr]
        "The key.",
        "A rename or a swimlane move.",
        "The change log.",
        "The unit.",
        "Which schedule is prior.",
        "Complete.",
        "Logic links.",
    ]
    assert hits(canon("".join(own))) == []
    assert own[2] == polaris[2]  # the change log's is true of both
    mixed = studio.rule_paras(op.words("schedule", ""))
    assert len(mixed) == 8 and mixed[1:] == polaris
    assert mixed[0].startswith("<p><b>One list, one schedule.</b>")
    # on the page: an Excel pair's rules, and a schedule pair's
    excel = _texts(_control_census(), "excel pair", "api state")
    assert "The status column. Column F in a list with the Unique ID column" in excel
    assert "How the two lists are matched" in excel
    said = _texts(_schedule_census(), "compare mapped", "api state")
    assert "How the two schedules are matched" in said
    assert "Complete. A task its schedule holds at 100 % complete is complete" in said
    assert "Driving slack, where a target is set, is counted in working days" in said


def test_a_mixed_pair_names_each_side_in_its_own_words() -> None:
    """One Excel list and one schedule (the operator's own case): each side is named in ITS
    words — the list's item by its row, the schedule's task by its Unique ID; the list's slot
    by its column, the schedule's by what it draws — and the pair's sentences name both: the
    completions (the list's status column, the schedule's 100 %), the matching, the rules."""
    s = Studio()
    try:
        rows: tuple[tuple[object, ...], ...] = (
            HEAD,
            ("Engineering", 1, "Design", "3/2/2026", "3/3/2026", "Complete"),
            ("Engineering", 2, "Build", "3/4/2026", "3/6/2026", ""),
            ("Verification", 3, "Test", "3/9/2026", "3/11/2026", ""),
        )
        _excel(s, rows, "March.xlsx", "prior")
        s.drop("April.xml", APRIL, "current")
        got = s.api("mapping", page="compare", slot="current", **MAP)
    finally:
        s.close()
    assert got["kind"] == "slide", got.get("toast")
    notices = {n["key"]: n for n in got["notices"]}
    assert notices["matching"]["title"] == "How the files were matched"
    assert notices["matching"]["text"].startswith(
        "By Unique ID: 3 of the 3 matched item(s) are paired by their Unique ID — the PRIOR "
        "list's Unique ID column against the CURRENT schedule's own Unique IDs"
    )
    assert notices["left-out"]["title"] == "Flagged tasks left out"
    assert "skipped" not in notices  # the list skipped no row
    notes = " | ".join(notices["assumed"]["items"])
    assert (
        "Unique ID 2 (Engineering · Build phase one): it was named “Build” in the prior list "
        "(row 3) — one item, drawn under its current name"
    ) in notes
    assert "1 marked complete in column F or at 100 %." in got["takeaway"]
    assert "1 complete (column F or 100 %)" in got["layout"]["subtitle"]
    legend = [entry["label"] for entry in got["layout"]["legend"]]
    assert "Complete" in legend and not any("column" in label for label in legend), legend
    # PAGE RE-HOMED (LODESTAR 2.8, item 12): both slots loaded, their forms are File ▸ Open's
    # pane, in the menu bar. Was: canon(got["regions"]["rail"])
    rail = canon(got["regions"]["bar"])
    assert "Loaded March.xlsx · 3 item(s) · Unique IDs in column B · column F: 1 complete." in rail
    assert "Loaded April.xml · a schedule · 9 item(s) by Unique ID · 1 at 100 % complete" in rail
    main = canon(got["regions"]["main"])
    assert "How the list and the schedule are matched" in main
    assert "One list, one schedule. The schedule's tasks carry MS Project's own Unique IDs" in main
    assert "or the schedule holds it at 100 %" in main
    # the schedule's own tasks are never placed by a row
    assert "— Unique ID 2" in rail and not re.search(r"— row \d", rail)


# --- G32: LODESTAR's own invitations; Polaris² stays Excel-only -----------------------------------

#: Polaris²'s sentences, typed: their bytes are what stage B11 may not move.
POLARIS_EMPTY = (
    "No list loaded — drop an Excel list to build the one-pager.",
    "Swimlane · Unique ID · task or milestone · start · finish · complete. The page draws the "
    "slide, draws the logic links you pick, and exports it to PowerPoint as editable shapes.",
)
POLARIS_EMPTY_SUB = (
    "The same sheet the One-Pager takes, twice — with an optional status column. Tasks are "
    "matched by their Unique ID when both lists carry the column (a renamed or re-homed task is "
    "then one item, not a removal and an addition), otherwise by swimlane and name. The slide "
    "draws the current position solid (an unchanged item once), the prior as a ghost where it "
    "moved, and an arrow for every finish that moved; how far, in calendar days, is in the "
    "CHANGE SUMMARY beside each swimlane and in the change log. NEW and REMOVED items are "
    "tagged by name, and a check marks what is complete."
)
POLARIS_HEADS = (
    "Drop two One-Pager lists — a PRIOR and a CURRENT — to see what moved.",
    "One list loaded — drop the other slot to compare.",
    "Both lists are empty of usable rows — nothing to compare.",
)
_INVITES = re.compile(r"\.mpp|MS Project|schedule")


def test_lodestars_empty_state_and_help_invite_a_schedule_and_polaris_stays_excel_only() -> None:
    """G32. LODESTAR takes a schedule and says so wherever it invites a file: the empty Timeline
    and Compare, the help beside "What the Excel list holds", the tour's first step, the launch
    page, the slots, and the script's own toasts. Each is Polaris²'s sentence plus LODESTAR's
    addition — and Polaris²'s own sentences, objects and pages keep their bytes: its pages take
    an Excel list and nothing else."""
    from schedule_forensics.web import chrome
    from schedule_forensics.web import lodestar_launch as launch
    from schedule_forensics.web import lodestar_studio as studio
    from schedule_forensics.web import onepager as page_timeline
    from schedule_forensics.web import onepager_common as common
    from schedule_forensics.web import onepager_compare as page_compare

    # Polaris²'s: typed, byte for byte
    assert page_timeline.EMPTY_SENTENCES == POLARIS_EMPTY
    assert page_compare.EMPTY_SUB == POLARIS_EMPTY_SUB
    assert tuple(page_compare.empty_head(n) for n in range(3)) == POLARIS_HEADS
    for text in (
        *page_timeline.EMPTY_SENTENCES,
        page_timeline.COLUMNS_HELP,
        page_compare.EMPTY_SUB,
        *common.COMPARE_EXPLAINER[:2],
        page_timeline._onepager_body(LodestarState(), TODAY),
        page_compare._onepager_compare_body(LodestarState(), TODAY),
    ):
        assert not re.search(r"\.mpp|MS Project", text), text[:80]
    assert chrome._EXPLAINERS["One-Pager Compare"] is common.COMPARE_EXPLAINER
    assert 'accept=".xlsx"' in page_timeline._onepager_body(LodestarState(), TODAY)
    assert page_compare._onepager_compare_body(LodestarState(), TODAY).count('accept=".xlsx"') == 2

    # LODESTAR's: the base, then its own addition
    assert studio.TIMELINE_EMPTY[0] == (
        "No list loaded — drop an Excel list, or a .mpp or MS Project XML schedule, to build the "
        "one-pager."
    )
    assert studio.TIMELINE_EMPTY[0].startswith(page_timeline.EMPTY_HEAD)
    assert POLARIS_EMPTY[0].startswith(page_timeline.EMPTY_HEAD)
    assert page_timeline.EMPTY_HEAD == "No list loaded — " and POLARIS_EMPTY[0].index("drop") == 17
    assert studio.TIMELINE_EMPTY[1].startswith(POLARIS_EMPTY[1] + " A schedule gives the same")
    assert studio.COMPARE_EMPTY_SUB.startswith(POLARIS_EMPTY_SUB + " Two schedules are compared")
    assert _INVITES.search(studio.COMPARE_EMPTY_HEAD)
    # the explainer: Polaris²'s object for two Excel lists, a NEW one with a schedule in the pair
    assert studio.compare_explainer(op.words("", "")) is common.COMPARE_EXPLAINER
    own = studio.compare_explainer(op.words("schedule", "schedule"))
    assert own is not common.COMPARE_EXPLAINER and own[0].startswith("Two schedules — a prior")
    assert hits(canon(" ".join(own))) == []
    # the help and the tour
    assert studio.COLUMNS_HELP is page_timeline.COLUMNS_HELP  # true of an Excel list: kept
    assert ".mpp" in studio.SCHEDULE_HELP and "MS Project XML" in studio.SCHEDULE_HELP
    assert studio.TOUR[0][2].endswith(
        "Or drop a schedule — a .mpp or its MS Project XML — and choose the fields that give its "
        "swimlanes and mark the tasks to draw."
    )
    assert "workbook" not in " ".join(body for _target, _title, body in studio.TOUR)

    # ... and on the pages LODESTAR serves with nothing loaded
    s = Studio()
    try:
        timeline = s.api("clear", page="timeline")
        compare = s.api("clear", page="compare")
        status, launched = s.get("/launch")
    finally:
        s.close()
    assert timeline["kind"] == "empty" and timeline["takeaway"] == studio.TIMELINE_EMPTY[0]
    main = canon(timeline["regions"]["main"])
    assert "What the Excel list holds A the swimlane name" in main
    # MOVED BY NAME (P2, item 3): the help's first sentence now says the size a schedule may be
    gives = "What a schedule gives A native .mpp file or its MS Project XML (.xml), at most 64 MB"
    assert gives in main
    assert "Drop the Excel list, or a schedule (.mpp or .xml), here, or" in canon(
        timeline["regions"]["rail"]
    )
    assert compare["takeaway"] == (
        "Drop two One-Pager lists, or two schedules (.mpp or MS Project XML) — a PRIOR and a "
        "CURRENT — to see what moved."
    )
    assert compare["sub"] == studio.COMPARE_EMPTY_SUB
    assert status == 200
    page = canon(launched.decode())
    assert "Drop a plain Excel list — or a .mpp or MS Project XML schedule — and get" in page
    assert "One Excel list, or one schedule (.mpp or .xml), becomes one swimlane slide" in page
    assert "named, by row or by Unique ID" in page
    for heroes in launch.HEROES[:2]:
        assert _INVITES.search(heroes[2]), heroes[2]
    # the script's own sentences: a FILE is dropped and loaded, never "the workbook"
    script = (SRC / "web" / "static" / "lodestar_studio.js").read_text(encoding="utf-8")
    assert '"The file was not loaded."' in script
    assert (
        '"Drop the file onto the PRIOR or the CURRENT slot — the page never guesses which is '
        'which."'
    ) in script
    assert "workbook" not in script and "The list was not loaded" not in script
    assert hits(canon(script)) == []


def test_a_list_slot_accepts_mpp_and_xml_and_the_other_slots_do_not() -> None:
    """D5: the Timeline's list slot and Compare's PRIOR and CURRENT slots offer ``.xlsx``,
    ``.mpp`` and ``.xml`` to the file picker (a drop ignores ``accept``: the bytes decide). The
    risk register stays a workbook, and Restore takes what LODESTAR exports."""
    s = Studio()
    try:
        # PAGE RE-HOMED (LODESTAR 2.8, item 12): the side panel AND the menu bar (risks and
        # restore are panes of the bar). Was: ["regions"]["rail"] alone
        got = s.api("clear", page="timeline")["regions"]
        timeline = got["rail"] + got["bar"]
        got = s.api("clear", page="compare")["regions"]
        compare = got["rail"] + got["bar"]
    finally:
        s.close()

    def accepts(rail: str) -> dict[str, str]:
        found = re.findall(r'<input type=file name=file accept="([^"]*)" id=(\w+)', rail)
        return {input_id: accept for accept, input_id in found}

    assert accepts(timeline) == {
        "lsFile": ".xlsx,.mpp,.xml",
        "lsFileRisks": ".xlsx",
        "lsFileRestore": ".pptx,.pdf,.xlsx",
    }
    assert accepts(compare) == {
        "lsFilePrior": ".xlsx,.mpp,.xml",
        "lsFileCurrent": ".xlsx,.mpp,.xml",
        "lsFileRisks": ".xlsx",
        "lsFileRestore": ".pptx,.pdf,.xlsx",
    }
    assert timeline.count("<input type=file") == 3 and compare.count("<input type=file") == 4


def test_the_three_names_of_a_schedules_document_are_one_word() -> None:
    """``words`` asks for ``FROM_SCHEDULE``; the derivation and the record each name the same
    ``derived`` — three constants in three layers, held to one value here."""
    from schedule_forensics.reports import session_payload
    from schedule_forensics.web import lodestar_schedule

    assert op.FROM_SCHEDULE == lodestar_schedule.DERIVED == session_payload.DERIVED == "schedule"
    assert op.words("schedule").schedule and not op.words("").schedule
    assert not op.words("Schedule").schedule and not op.words().schedule
    pair = op.words("schedule", "")
    assert pair.mixed and not pair.schedule and opc.CompareDoc.said.fget is not None


# --- the helper, word for word --------------------------------------------------------------------

_DAY_ONE = dt.date(2026, 3, 2)


def _one(uid: str, row: int, *, schedule: bool, done: bool = True) -> op.OnePagerItem:
    if schedule:
        percent = 100.0 if done else 40.0
        return op.OnePagerItem(
            "L",
            f"Task {uid}",
            _DAY_ONE,
            _DAY_ONE,
            row,
            None,
            "",
            uid,
            percent=percent,
            shape="task",
        )
    return op.OnePagerItem("L", f"Task {uid}", _DAY_ONE, _DAY_ONE, row, done, "", uid)


def _doc_of(kind: str, status_column: str = "F") -> OnePagerDoc:
    """A one-item document: ``kind`` "schedule", or an Excel list with ``status_column``."""
    if kind == "schedule":
        return OnePagerDoc(
            "a.xml",
            "Schedule",
            (_one("1", 2, schedule=True),),
            (),
            (),
            uid_column="B",
            derived=kind,
        )
    item = (_one("1", 2, schedule=False),)
    return OnePagerDoc(
        "a.xlsx", "Sheet1", item, (), (), status_column=status_column, uid_column="B"
    )


def test_the_helper_gives_each_kind_of_document_its_own_words() -> None:
    """``words`` and the sentences built straight on it, each typed: an Excel list's are what
    they were, byte for byte; a schedule's name no row, column, sheet or status column; a pair of
    one of each is neither, and names both. Every branch — the census reaches most of them
    through the pages, and this reaches the rest."""
    from schedule_forensics.web import lodestar_schedule

    excel, schedule, mixed = op.words(""), op.words("schedule"), op.words("", "schedule")
    assert (excel.at(12, "152"), schedule.at(12, "152")) == ("row 12", "Unique ID 152")
    two = [_one("152", 4, schedule=True), _one("160", 9, schedule=True)]
    assert (excel.ats(two), schedule.ats(two)) == ("rows 4, 9", "Unique IDs 152, 160")
    assert (excel.ats(two[:1]), schedule.ats(two[:1])) == ("row 4", "Unique ID 152")
    assert (excel.list, excel.sheet, excel.row, excel.marked, excel.left_out) == (
        "list",
        "sheet",
        "row",
        "marked complete",
        "Rows skipped",
    )
    assert (schedule.list, schedule.sheet, schedule.row, schedule.marked, schedule.left_out) == (
        "schedule",
        "schedule",
        "task",
        "100 % complete",
        "Flagged tasks left out",
    )
    assert excel.row_column and not schedule.row_column
    assert mixed.mixed and not mixed.schedule and not excel.mixed and not schedule.mixed
    assert op.words() == excel == op.EXCEL_WORDS and op.words("schedule", "schedule").schedule

    # the size sentences: 81 left off, 39 drawn
    head = "does not fit one slide even at the smallest size: the last"
    tail = "left off the slide (named below) and 39 are drawn, in 39 rows across 39 swimlanes."
    assert op.size_notes(81, 5.0, 4.0, 39, 39, 39, "list") == [
        f"This list {head} 81 rows of the sheet are {tail} Split the list into two one-pagers."
    ]
    assert op.size_notes(81, 5.0, 4.0, 39, 39, 39, "list", schedule) == [
        f"This schedule {head} 81 of its flagged tasks are {tail} Flag fewer tasks, or split "
        "them between two one-pagers."
    ]
    assert op.size_notes(1, 5.0, 4.0, 39, 39, 39, "comparison", schedule) == [
        f"This comparison {head} 1 task is {tail} Flag fewer tasks, or split them between two "
        "one-pagers."
    ]
    assert op.size_notes(2, 5.0, 4.0, 39, 39, 39, "comparison", mixed) == [
        f"This comparison {head} 2 rows are {tail} Split the lists into two one-pagers."
    ]
    assert op.size_notes(2, 5.0, 4.0, 39, 39, 39, "comparison") == [
        f"This comparison {head} 2 rows of the sheet are {tail} Split the lists into two "
        "one-pagers."
    ]
    dense = "Extremely dense one-pager: 300 items in 90 rows — labels at 4.0 pt are too small"
    assert op.size_notes(0, 5.0, 4.0, 300, 90, 30, "list") == [
        f"{dense} to read comfortably; consider splitting the list into two one-pagers."
    ]
    assert op.size_notes(0, 5.0, 4.0, 300, 90, 30, "list", schedule) == [
        f"{dense} to read comfortably; consider flagging fewer tasks, or splitting them between "
        "two one-pagers."
    ]

    # how many are complete, and by what
    def counted(prior: OnePagerDoc, current: OnePagerDoc) -> tuple[str, str]:
        pair = opc.compare_onepager_docs(prior, current)
        return opc.complete_count(pair), opc.complete_count(pair, marked=True)

    assert counted(_doc_of(""), _doc_of("")) == (
        "1 complete (column F)",
        "1 marked complete in column F",
    )
    assert counted(_doc_of("", "E"), _doc_of("")) == (
        "1 complete (the status column)",
        "1 marked complete in the status column",
    )
    assert counted(_doc_of("", ""), _doc_of("", "")) == (
        "1 complete (status column)",
        "1 marked complete in the status column",
    )
    assert counted(_doc_of("schedule"), _doc_of("schedule")) == (
        "1 at 100 % complete",
        "1 at 100 % complete",
    )
    assert counted(_doc_of(""), _doc_of("schedule")) == (
        "1 complete (column F or 100 %)",
        "1 marked complete in column F or at 100 %",
    )
    assert counted(_doc_of("schedule"), _doc_of("", "")) == (
        "1 at 100 % complete",
        "1 at 100 % complete",
    )
    # a mixed pair's legend and read-me name no column: its checks are not one column's
    assert opc.compare_onepager_docs(_doc_of(""), _doc_of("schedule")).status_label == ""
    assert opc.compare_onepager_docs(_doc_of(""), _doc_of("")).status_label == "column F"

    # why a schedule draws nothing, and why it is not held
    bare = OnePagerDoc("a.xml", "Schedule", (), (), (), uid_column="B", derived="schedule")
    assert op.nothing_drawn(bare) == "No task of the schedule is drawn."
    left = OnePagerDoc(
        "a.xml", "Schedule", (), ("1 flagged task left out: Unique ID 9 (inactive).",), ()
    )
    assert op.nothing_drawn(left) == (
        "No task of the schedule is drawn: every flagged task is left out."
    )
    noted = OnePagerDoc("a.xml", "Schedule", (), (), ("One.", "Two."))
    assert op.nothing_drawn(noted) == "One. Two."
    drawn = _doc_of("schedule")
    assert lodestar_schedule.not_held(drawn) == (
        "the slide was rebuilt from the shapes of a deck that had lost its record"
    )
    mapped = OnePagerDoc(
        "a.xml",
        "Schedule",
        drawn.items,
        (),
        (),
        uid_column="B",
        derived="schedule",
        mapping=lodestar_schedule.FieldMapping("std:WBS", "std:Active"),
    )
    assert lodestar_schedule.not_held(mapped) == "the slide was restored from its record"
    assert lodestar_schedule.not_held(bare) == "the slide was restored from its record"
    let_go = OnePagerDoc(
        "a.xml", "Schedule", drawn.items, (), (), derived="schedule", schedule_digest="ab" * 32
    )
    assert lodestar_schedule.not_held(let_go) == (
        # MOVED BY NAME (LODESTAR 2.7, item 9, A188): the sentence names the bound, now eight
        "LODESTAR keeps at most 8 schedules in memory at a time, and this one was let go"
    )


# --- the studio's own sentences about a schedule (sub-stage P1; B11's verifier V1 (iii), V3) ----

#: A schedule is not "a list" and holds no "rows" (the lead's ruling on B11's V3). ``id -> (what a
#: SCHEDULE session must say, what it must not, what the same sentence says of EXCEL lists — kept
#: byte for byte)``. Each a sentence of the studio itself; the shared reports' are not here.
STUDIO_SENTENCES: dict[str, tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]] = {
    "compare-data-caption": (
        (
            ", and each task's Unique ID with the name and swimlane a matched task had in the "
            "PRIOR schedule",
        ),
        ("had in the prior list", "each row's Unique ID"),
        (
            ", and each row's Unique ID with the name and swimlane a matched task had in the "
            "prior list",
        ),
    ),
    "timeline-data-caption": (
        (
            "Selected tasks — swimlane, Unique ID, item, type, start, finish, complete (yes at "
            "100 %)",
        ),
        ("Parsed rows",),
        ("Parsed rows — swimlane, item, type, start, finish, complete, sheet row",),
    ),
    # re-pinned by stage Pb (G4; was "left-off-title"): nothing is left off the studio's slide
    # (ruling 23) — no left-off notice for either; the deck's sentence, each in its own words
    "deck-sentence": (
        (
            "This schedule needs ",
            "every flagged task is drawn once.",
            "every compared task is drawn once.",
        ),
        ("Tasks left off the slide", "Rows left off the slide", "every row of the list"),
        (
            "This list needs ",
            "every row of the list is drawn once.",
            "every compared row is drawn once.",
        ),
    ),
    "window-notice": (
        (
            "left off the slide, the PowerPoint, ▦ DATA and the Excel export:",
            "left off the slide, the PowerPoint, the compared tasks of ▦ DATA and the Excel "
            "export — the change log keeps every one that changed:",
        ),
        ("▦ DATA and the Excel list", "the compared rows of ▦ DATA"),
        (
            "left off the slide, the PowerPoint, ▦ DATA and the Excel list:",
            "left off the slide, the PowerPoint, the compared rows of ▦ DATA and the Excel list "
            "— the change log keeps every one that changed:",
        ),
    ),
    # a window that holds no task: both pages say it on a path of their own (P1V-2)
    "window-empty": (
        (
            "left off the slide, the PowerPoint, ▦ DATA and the Excel export:",
            "left off the slide, the PowerPoint, the compared tasks of ▦ DATA and the Excel "
            "export — the change log keeps every one that changed:",
        ),
        ("▦ DATA and the Excel list", "the compared rows of ▦ DATA"),
        (
            "left off the slide, the PowerPoint, ▦ DATA and the Excel list:",
            "left off the slide, the PowerPoint, the compared rows of ▦ DATA and the Excel list "
            "— the change log keeps every one that changed:",
        ),
    ),
    "panel-labels": (
        (
            'aria-label="Data grid — the selected tasks"',
            'aria-label="Data grid — the compared tasks and the change log"',
            'aria-label="Export the tables to Excel"',
        ),
        ("Data grid — the parsed rows", "Export the rows", "Data grid — the compared rows"),
        (
            'aria-label="Data grid — the parsed rows"',
            'aria-label="Data grid — the compared rows and the change log"',
            'aria-label="Export the rows to Excel"',
        ),
    ),
}
#: An Excel list carrying Unique IDs, PRIOR and CURRENT (typed: the template's six columns).
_ID_HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
_ID_PRIOR = (
    _ID_HEAD,
    ("Engineering", "1", "Design", "3/2/2026", "3/2/2026", ""),
    ("Engineering", "2", "Build", "3/3/2026", "3/3/2026", ""),
    ("Verification", "4", "Ship", "3/6/2026", "3/6/2026", ""),
)
_ID_CURRENT = (
    _ID_HEAD,
    ("Engineering", "1", "Design", "3/2/2026", "3/2/2026", ""),
    ("Engineering", "2", "Build", "3/4/2026", "3/4/2026", ""),
    ("Verification", "4", "Ship", "3/6/2026", "3/6/2026", ""),
)
#: The date window each window case sets on both pages: one that still shows tasks, and one
#: wholly outside every task (each page then says the sentence on a path of its own).
_WINDOWS = {
    "window-notice": ("2026-03-02", "2026-03-03"),
    "window-empty": ("2030-01-01", "2030-01-02"),
}
#: More swimlanes than one slide holds at its smallest size: some are left off it.
_CROWD = 60


def _crowded(xml: bytes) -> bytes:
    """``xml`` (the C-core file's ``plan()``) with ``_CROWD`` more flagged tasks, each on a
    swimlane of its own."""
    more = "".join(
        cc._task(100 + n, f"Step {n:02d}", cc._on(2 + n % 5), f"Lane {n:02d}")
        for n in range(_CROWD)
    )
    return xml.replace(b"</Tasks>", more.encode() + b"</Tasks>")


def _crowded_rows() -> tuple[tuple[object, ...], ...]:
    return (
        _ID_HEAD,
        *(
            (f"Lane {n:02d}", "", f"Step {n:02d}", "3/2/2026", "3/3/2026", "")
            for n in range(_CROWD)
        ),
    )


@contextmanager
def _served() -> Iterator[cc.Live]:
    st = LodestarState(onepager_today=None)
    srv = LodestarServer(0, st, TODAY)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield cc.Live(srv, st, thread)
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def _window(live: cc.Live, page: str, start: str, end: str) -> None:
    route = f"{cc.PATH[page]}/window"
    live.press(route, {"start": start, "end": end, "action": "apply"})


def _schedule_pages(case: str) -> str:
    """Both pages of a session that holds SCHEDULES only, as markup and as read text."""
    with _served() as live:
        crowd = case == "deck-sentence"
        prior = _crowded(cc.PRIOR_XML) if crowd else cc.PRIOR_XML
        current = _crowded(cc.CURRENT_XML) if crowd else cc.CURRENT_XML
        cc._drop(live, "March.xml", current)
        cc._choose(live, "list")
        cc._drop(live, "March.xml", prior, "prior")
        cc._drop(live, "April.xml", current, "current")
        cc._choose(live, "prior")
        cc._choose(live, "current")
        if case in _WINDOWS:
            _window(live, "timeline", *_WINDOWS[case])
            _window(live, "compare", *_WINDOWS[case])
        return _both(live)


def _excel_pages(case: str) -> str:
    """... and the same session made of EXCEL lists (the control: the sentences are kept)."""
    with _served() as live:
        crowd = case == "deck-sentence"
        ids = case == "compare-data-caption"
        timeline = _crowded_rows() if crowd else cc.LIST_ROWS
        prior = _crowded_rows() if crowd else _ID_PRIOR if ids else cc.LIST_ROWS
        current = _crowded_rows() if crowd else _ID_CURRENT if ids else cc.LIST_ROWS
        for path, rows, name, slot in (
            ("/onepager/upload", timeline, "list.xlsx", ""),
            ("/onepager-compare/upload", prior, "a.xlsx", "prior"),
            ("/onepager-compare/upload", current, "b.xlsx", "current"),
        ):
            got = upload(live.port, path, rows, name, **({"slot": slot} if slot else {}))
            assert got.status == 303, (case, name, got.status)
        if case == "window-notice":
            _window(live, "timeline", "2026-03-02", "2026-03-02")
            _window(live, "compare", "2026-03-02", "2026-03-02")
        elif case in _WINDOWS:
            _window(live, "timeline", *_WINDOWS[case])
            _window(live, "compare", *_WINDOWS[case])
        return _both(live)


def _both(live: cc.Live) -> str:
    pages = [live.page(page).text for page in ("timeline", "compare")]
    return "\n".join([*(html.unescape(p) for p in pages), *(cc._text(p) for p in pages)])


@pytest.mark.parametrize("case", list(STUDIO_SENTENCES))
def test_the_studios_own_sentences_speak_of_a_schedules_tasks(case: str) -> None:
    """V1 (iii) and V3 of B11's verifier, the lead's ruling: what the STUDIO itself says of a
    schedule — the DATA drawer's two captions, the left-off notice's title, the date window's
    sentence, the panel's toolbar labels — speaks of its tasks, its PRIOR schedule and the Excel
    export; never of rows, of a list, or of "the Excel list". The control: the same sentences of
    EXCEL lists keep their bytes. Seen red on the tree before P1 (each case: the schedule's old
    words were there)."""
    said, unsaid, excel = STUDIO_SENTENCES[case]
    schedule = _schedule_pages(case)
    assert [s for s in said if s not in schedule] == [], case
    assert [s for s in unsaid if s in schedule] == [], case
    lists = _excel_pages(case)
    assert [s for s in excel if s not in lists] == [], case
    assert [s for s in said if s in lists] == [], case


#: Each page's toolbar labels, by the kind of document the page holds (``True``: a schedule, or a
#: pair of schedules). The Compare toolbar's follow the PAIR, never the Timeline's document.
_TOOLBAR = {
    ("timeline", True): (
        'aria-label="Data grid — the selected tasks"',
        'aria-label="Export the tables to Excel"',
    ),
    ("timeline", False): (
        'aria-label="Data grid — the parsed rows"',
        'aria-label="Export the rows to Excel"',
    ),
    ("compare", True): (
        'aria-label="Data grid — the compared tasks and the change log"',
        'aria-label="Export the tables to Excel"',
    ),
    ("compare", False): (
        'aria-label="Data grid — the compared rows and the change log"',
        'aria-label="Export the rows to Excel"',
    ),
}


@pytest.mark.parametrize("timeline", ["schedule", "excel"])
def test_each_pages_toolbar_speaks_of_its_own_document(timeline: str) -> None:
    """The verifier's P1V-1: the two pages hold DIFFERENT kinds of document — a schedule on the
    Timeline and two Excel lists on Compare, and the reverse. Each page's toolbar speaks of its
    own: the Timeline's of its document, Compare's of the pair (``_pair_words``). Seen red under
    the verifier's mutant V10 (Compare's toolbar taking the Timeline's document's words)."""
    schedule_first = timeline == "schedule"
    with _served() as live:
        if schedule_first:
            cc._drop(live, "March.xml", cc.CURRENT_XML)
            cc._choose(live, "list")
            for rows, name, slot in (
                (cc.LIST_ROWS, "a.xlsx", "prior"),
                (cc.LIST_ROWS, "b.xlsx", "current"),
            ):
                got = upload(live.port, "/onepager-compare/upload", rows, name, slot=slot)
                assert got.status == 303, (name, got.status)
        else:
            got = upload(live.port, "/onepager/upload", cc.LIST_ROWS, "list.xlsx")
            assert got.status == 303, got.status
            cc._mapped_pair(live)
        pages = {p: html.unescape(live.page(p).text) for p in ("timeline", "compare")}
    holds = {"timeline": schedule_first, "compare": not schedule_first}
    for page, markup in pages.items():
        said, other = _TOOLBAR[page, holds[page]], _TOOLBAR[page, not holds[page]]
        assert [s for s in said if s not in markup] == [], (timeline, page)
        assert [s for s in other if s in markup and s not in said] == [], (timeline, page)


#: A mixed pair (PRIOR an Excel list, CURRENT a schedule) keeps the Excel bytes of the studio's
#: own sentences: ``case -> (what Compare must say, what it must not)``.
MIXED_SENTENCES: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    # re-pinned by stage Pb (G4; was "panel-and-left-off"): no left-off notice — the deck's
    # sentence, in the PAIR's words (a mixed pair compares ROWS)
    "panel-and-deck-sentence": (
        (*_TOOLBAR["compare", False], "every compared row is drawn once."),
        (
            *_TOOLBAR["compare", True],
            "Tasks left off the slide",
            "Rows left off the slide",
            "every compared task",
        ),
    ),
    "window-notice": (
        (
            "left off the slide, the PowerPoint, the compared rows of ▦ DATA and the Excel list "
            "— the change log keeps every one that changed:",
        ),
        ("the compared tasks of ▦ DATA and the Excel export",),
    ),
    "window-empty": (
        (
            "left off the slide, the PowerPoint, the compared rows of ▦ DATA and the Excel list "
            "— the change log keeps every one that changed:",
        ),
        ("the compared tasks of ▦ DATA and the Excel export",),
    ),
}


@pytest.mark.parametrize("case", list(MIXED_SENTENCES))
def test_a_mixed_pair_keeps_the_excel_words_of_the_studios_own_sentences(case: str) -> None:
    """The verifier's P1V-3 (the brief: "a mixed pair's Excel side keep[s its] bytes"): a pair of
    one Excel list and one schedule keeps the Excel words of the panel's toolbar, the left-off
    notice's title and the date window's sentence. Seen red under the verifier's mutant V1 (the
    toolbar treating a mixed pair as schedules)."""
    said, unsaid = MIXED_SENTENCES[case]
    crowd = case == "panel-and-deck-sentence"
    with _served() as live:
        rows = _crowded_rows() if crowd else cc.LIST_ROWS
        got = upload(live.port, "/onepager-compare/upload", rows, "a.xlsx", slot="prior")
        assert got.status == 303, got.status
        cc._drop(
            live, "April.xml", _crowded(cc.CURRENT_XML) if crowd else cc.CURRENT_XML, "current"
        )
        cc._choose(live, "current")
        if case in _WINDOWS:
            _window(live, "compare", *_WINDOWS[case])
        page = live.page("compare").text
    text = "\n".join((html.unescape(page), cc._text(page)))
    assert [s for s in said if s not in text] == [], case
    assert [s for s in unsaid if s in text] == [], case


# --- the reports' own sentences about a schedule (sub-stage W; B11's verifier V1 (i), (ii), V3) --

#: The date window the TWINS pairs are shown under: "Fit out" (the 16th to the 20th) runs past it.
_TWINS_WINDOW = ("2026-03-01", "2026-03-17")
#: The TWINS pair as two EXCEL lists carrying Unique IDs: the same facts, in a sheet's words.
_TWINS_ROWS_PRIOR: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Lane D", 20, "Review", "3/4/2026", "3/4/2026", ""),
    ("Lane D", 21, "Review", "3/5/2026", "3/5/2026", ""),
    ("Lane D", 22, "Fit out", "3/16/2026", "3/20/2026", ""),
)
_TWINS_ROWS_CURRENT: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Lane D", 20, "Inspect", "3/4/2026", "3/4/2026", ""),
    ("Lane D", 21, "Review", "3/5/2026", "3/5/2026", ""),
    ("Lane D", 23, "Review", "3/6/2026", "3/6/2026", ""),
    ("Lane D", 22, "Fit out", "3/16/2026", "3/20/2026", ""),
)
#: The C-core file's fields: its swimlane field and include flag.
_CC_MAP = {"lane": cc.LANE, "include": cc.FLAG}


@dataclass
class _Said:
    """The W sessions: what a schedule session and an Excel session said (``seen``), the page
    state each crowded session served (``states``) and the slide each laid out (``layouts``)."""

    seen: Seen = field(default_factory=Seen)
    states: dict[str, dict[str, Any]] = field(default_factory=dict)
    layouts: dict[str, Any] = field(default_factory=dict)


def _cleared(said: _Said, session: str, got: dict[str, Any]) -> None:
    """A clear's label and toast only — the page it leaves is EMPTY, of no document."""
    toast = (got.get("toast") or {}).get("text", "")
    said.seen.surfaces.append((session, "answer to clear", f"{got['label']} | {toast}"))


def _as_rows(xml: bytes) -> tuple[tuple[object, ...], ...]:
    """The tasks a schedule draws, as an Excel list's rows with their Unique IDs: the same slide,
    in a sheet's words (the control's crowded lists)."""
    s = Studio()
    try:
        s.drop("Crowd.xml", xml)
        s.api("mapping", page="timeline", **_CC_MAP)
        doc = s.state.onepager
        assert doc is not None and doc.items
        return (
            HEAD,
            *(
                (i.lane, i.uid, i.name, f"{i.start:%m/%d/%Y}", f"{i.finish:%m/%d/%Y}", "")
                for i in doc.items
            ),
        )
    finally:
        s.close()


def _w_sessions(schedule: bool) -> _Said:
    """The TWINS pair under its window; a crowded Timeline and a crowded pair (they leave tasks
    off); each page's slots cleared — as SCHEDULES, or (``schedule`` false) as Excel lists."""
    from schedule_forensics.web.onepager import onepager_layout
    from schedule_forensics.web.onepager_compare import onepager_compare_layout

    said, s = _Said(), Studio()
    tag = "" if schedule else "excel "
    try:
        if schedule:
            s.drop("Twins1.xml", TWINS_PRIOR, "prior")
            s.drop("Twins2.xml", TWINS_CURRENT, "current")
            for slot in ("prior", "current"):
                s.api("mapping", page="compare", slot=slot, **MAP)
        else:
            _excel(s, _TWINS_ROWS_PRIOR, "a.xlsx", "prior")
            _excel(s, _TWINS_ROWS_CURRENT, "b.xlsx", "current")
        start, end = _TWINS_WINDOW
        s.api("window", page="compare", start=start, end=end, action="apply")
        _collect(s, said.seen, f"{tag}twins", "compare")
        s.api("window", page="compare", action="clear")
        if schedule:
            s.drop("Crowd.xml", _crowded(cc.CURRENT_XML))
            s.api("mapping", page="timeline", **_CC_MAP)
            s.drop("P.xml", _crowded(cc.PRIOR_XML), "prior")
            s.drop("C.xml", _crowded(cc.CURRENT_XML), "current")
            for slot in ("prior", "current"):
                got = s.api("mapping", page="compare", slot=slot, **_CC_MAP)
            # a link to a task the crowded pair leaves off: its reason is said of a schedule
            keys = [one["key"] for one in got["linkable"]]
            s.api("links", page="compare", action="add", pred=keys[0], succ=keys[-1])
        else:
            _excel(s, _as_rows(_crowded(cc.CURRENT_XML)), "crowd.xlsx")
            _excel(s, _as_rows(_crowded(cc.PRIOR_XML)), "a.xlsx", "prior")
            _excel(s, _as_rows(_crowded(cc.CURRENT_XML)), "b.xlsx", "current")
        for session, page in ((f"{tag}crowded", "timeline"), (f"{tag}crowded pair", "compare")):
            _collect(s, said.seen, session, page)
            status, body = s.get(f"/api/state?page={page}")
            assert status == 200, (session, status)
            said.states[session] = json.loads(body)
        said.layouts[f"{tag}crowded"] = onepager_layout(s.state, TODAY)
        said.layouts[f"{tag}crowded pair"] = onepager_compare_layout(s.state, TODAY)
        _cleared(said, f"{tag}cleared", s.api("clear", page="timeline"))
        _cleared(said, f"{tag}cleared", s.api("clear", page="compare"))
    finally:
        s.close()
    return said


@cache
def _w_census() -> tuple[_Said, _Said]:
    """``(the schedule sessions, the Excel sessions)`` of :func:`_w_sessions`."""
    return _w_sessions(True), _w_sessions(False)


#: THE SECOND TYPED ORACLE (B11's verifier V3; the lead's ruling: a schedule is not "a list" and
#: holds no "rows"): ``pattern -> who said it of a schedule``. None stands on any surface of a
#: schedule-only session; the control finds each in an Excel session.
LIST_WORDS: dict[str, str] = {
    r"row\(s\) matched by Unique ID": "compare_onepager_docs, the repeated name's note (V1 (i))",
    r"row\(s\) run past": "_compare.scene, the window's cut shapes (V1 (ii))",
    r"\bthe prior list\b": "the DATA drawer's Compare caption (P1)",
    r"\bParsed rows\b": "the DATA drawer's Timeline caption (P1)",
    r"\bRows left off the slide\b": "the left-off notice's title (P1)",
    r"\bthe list does not fit one page\b": "left_off_note, LEFT_OFF_REASON",
    r"\brows left off\b": "left_off_subtitle; SUMMARY_COUNTS_ALL",
    r"\bmore rows? would be left off\b": "legend_chips_note",
    r"▦ DATA and the Excel list\b": "the date window's notice (P1)",
    r"\bList cleared\b": "the clear action (A)",
    r"\bBoth lists cleared\b": "the clear action (A)",
    r"\bCompared rows\b": "the DATA drawer's Compare caption (P2: Compared tasks)",
}
#: ``(surface, its EXACT phrase)``: said of a schedule today, owned by a later stage (D2's
#: painters: ``reports/pdf.py::_ANNEX_HEAD``) — exempt on that surface only, and each must
#: still be found there, so the exemption cannot outlive what it exempts.
#: (LODESTAR 2.5, stage Px: the PDF's "Rows left off the slide" page is written by no export any
#: more — nothing is left off for space — so its exemption is gone and the phrase is caught.)
LIST_WORDS_LATER: tuple[tuple[str, str], ...] = ()


def _list_words(surfaces: list[tuple[str, str, str]]) -> list[tuple[str, str, str, str]]:
    """``(session, surface, words, context)`` of every LIST_WORDS phrase, the later ones out."""
    out = []
    for session, surface, text in surfaces:
        for where, phrase in LIST_WORDS_LATER:
            if surface.startswith(where):
                text = text.replace(phrase, " ")
        for pattern in LIST_WORDS:
            for m in re.finditer(pattern, text):
                context = text[max(0, m.start() - 60) : m.end() + 40]
                out.append((session, surface, m.group(0), context))
    return out


def test_a_schedule_pair_never_counts_its_tasks_as_rows() -> None:
    """V1 (i) and (ii) of B11's verifier: a pair of SCHEDULES whose "Review" repeats — one copy
    renamed, one new — shown under a date window that cuts "Fit out". The repeated name's note
    counts the tasks matched by Unique ID on each side, and the cut shapes are tasks: on the page,
    in the state and (the note) in the workbook — never rows. Seen red on 534b33c5."""
    seen = _w_census()[0].seen
    matched = (
        "“Review” (Lane D) appears 2 time(s) in the prior schedule and 2 in the current: 2 prior "
        "and 1 current task(s) matched by Unique ID, 1 new"
    )
    cut = "1 task(s) run past the date window's edge — a shape is cut at the edge"
    for surface in ("page", "api", "xlsx"):
        assert matched in _texts(seen, "twins", surface), surface
    for surface in ("page", "api"):
        assert cut in _texts(seen, "twins", surface), surface
    assert "a matched task had in the PRIOR schedule" in _texts(seen, "twins", "page")
    said = _texts(seen, "twins")
    assert [n for n in ("row(s) matched", "row(s) run past", "the prior list") if n in said] == []


def test_no_surface_of_a_schedule_session_says_a_phrase_of_the_list_words() -> None:
    """The second typed oracle over every schedule-only session — the census's and the W
    sessions (a repeated name, a window, tasks left off, slots cleared): no surface says one of
    the CLOSED set of phrases of ``LIST_WORDS`` ("Parsed rows", "the prior list", "rows left off",
    ...). It is NOT "no surface calls a schedule a list or its tasks rows" (its name until WP-3;
    E-04-T1 / E-21-T1): the studio's rail heads its first section "1 · The list" over a schedule
    too (``lodestar_studio.py``), and the Compare source line counts a schedule pair's TASKS as
    "121 rows" — neither is in a pattern, both are pinned words. The phrases a later stage owns
    are exempt by their exact words on their own surface, and are still there. Seen red on
    89e70076 (every phrase) and on 534b33c5 (the reports' phrases)."""
    surfaces = [*_schedule_census().surfaces, *_w_census()[0].seen.surfaces]
    for where, phrase in LIST_WORDS_LATER:
        assert any(s.startswith(where) and phrase in t for _n, s, t in surfaces), (where, phrase)
    found = _list_words(surfaces)
    assert found == [], (sorted({words for _n, _s, words, _c in found}), found[:6])
    # ... and the first oracle holds over the W sessions too: no sheet word
    assert _w_census()[0].seen.found(exempt_texts()) == []


#: A schedule slide's left-off note, as the layout writes it (the names follow).
_TASKS_LEFT_OFF = (
    "left off the slide (the selected tasks do not fit one page; still in the data and the "
    "Excel export): "
)
_ROWS_LEFT_OFF = (
    "left off the slide (the list does not fit one page; still in the data and the Excel export): "
)


@pytest.mark.parametrize("case", ["timeline", "compare", "workbook-notes"])
def test_the_left_off_sentences_of_a_schedule_slide_speak_of_tasks(case: str) -> None:
    """V3: a schedule slide that leaves tasks OFF says so in a schedule's words — its subtitle,
    its left-off note, its legend's sentence (judged on the OLD one-slide seam, which still
    writes them) and the workbook's Notes (attack SK8A-01). Seen red on 534b33c5.

    Re-pinned by stage Pb (G4, ATK-Pb-08 accepted by LEAD-RULINGS-A178 R-36): "nothing is left
    off the studio's slide" (ruling 23) — the STATE the studio is handed draws the crowded
    schedule on K slides, carries no left-off notice, opens "Read with an assumption" with the
    deck's sentence in a schedule's words, and gives a link to a task on another slide its reason
    as ``ON_SLIDE_REASON`` ("is on slide m") — never a left-off reason."""
    seen = _w_census()[0]
    if case == "workbook-notes":
        # LODESTAR 2.5 (stage Px): the workbook belongs to the export, and no export leaves a
        # task off — its Notes say how many slides the deck takes, in a schedule's words
        for session, said in (
            (
                "crowded",
                "This schedule needs {k} slides so that its labels stay readable (at "
                "least 5.0 pt): every flagged task is drawn once.",
            ),
            (
                "crowded pair",
                "This comparison needs {k} slides so that its labels stay readable "
                "(at least 5.0 pt): every compared task is drawn once.",
            ),
        ):
            # the OLD seam's witness: the tasks it leaves off (the state's page leaves none)
            gone = list(seen.layouts[session].left_off)
            book = _texts(seen.seen, session, "xlsx")
            assert gone and _TASKS_LEFT_OFF + gone[0] not in book, session
            assert "does not fit one slide" not in book and "left off" not in book, session
            pptx = seen.seen.exports[(session, "pptx")]
            names = zipfile.ZipFile(io.BytesIO(pptx)).namelist()
            k = sum(1 for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n))
            assert k >= 2 and book.count(said.format(k=k)) == 1, (session, k)
            assert "the list does not fit one page" not in book, session
        return
    session = "crowded" if case == "timeline" else "crowded pair"
    # the V3 words, on the OLD one-slide seam (Polaris²'s page still draws it; ATK-Pb-08)
    old = seen.layouts[session]
    gone = list(old.left_off)
    assert len(gone) >= 5, len(gone)
    assert old.subtitle.endswith(f" · {len(gone)} tasks left off (does not fit one slide)")
    assert _TASKS_LEFT_OFF + "; ".join(gone) in old.notes
    assert re.fullmatch(
        r"The legend leaves out the swimlane colour chips on this slide: with them \d+ more "
        r"tasks? would be left off it\. Every swimlane's name stands on its own colour in the "
        r"swimlane column\.",
        old.legend_note,
    ), old.legend_note
    # the STATE (stage Pb): K slides, nothing left off, the deck's sentence in a schedule's words
    st = seen.states[session]
    k = len(st["pages"])
    assert k >= 2 and st["layout"] == st["pages"][0], k
    assert all(lay["left_off"] == [] and not lay["legend_note"] for lay in st["pages"])
    notices = {n["key"]: n for n in st["notices"]}
    assert "left-off" not in notices, notices["left-off"]["title"]
    what, every = (
        ("schedule", "every flagged task")
        if case == "timeline"
        else ("comparison", "every compared task")
    )
    assumed = notices["assumed"]["items"]
    assert assumed[0] == (
        f"This {what} needs {k} slides so that its labels stay readable (at least 5.0 pt): "
        f"{every} is drawn once."
    ), assumed[:1]
    assert not [a for a in assumed if "left off" in a], assumed
    if case == "compare":
        # a link to a task on another slide gives THAT reason — never a left-off one (WV-1's
        # words stay the old seam's)
        for surface in ("page", "api"):
            linked = _texts(seen.seen, session, surface)
            assert "is on slide " in linked, surface
            assert op.LEFT_OFF_TASKS_REASON not in linked, surface
            assert op.LEFT_OFF_REASON not in linked, surface


def test_the_left_off_notice_recognises_its_note_in_either_wording() -> None:
    """Attack SK8A-01: ``left_off_notice`` takes the layout's left-off note out of the notes it
    hands on — in a schedule's words as in a list's — so it is never filed as an assumption, on
    LODESTAR's page (its call names no document) or in the workbook. With the layout's own lead
    gone, its fallback speaks the document's words. Red under the reviser's mutant (the note
    reworded, the notice matching only the list's)."""
    from schedule_forensics.web.onepager import LEFT_OFF_LEAD, left_off_notice

    schedules, lists = _w_census()
    for said, tag, note in ((schedules, "", _TASKS_LEFT_OFF), (lists, "excel ", _ROWS_LEFT_OFF)):
        for page in ("crowded", "crowded pair"):
            lay = said.layouts[f"{tag}{page}"]
            assert [n for n in lay.notes if n.startswith(note)], (tag, page)
            for kind in ("", "schedule"):
                lead, gone, rest = left_off_notice(lay, op.words(kind))
                assert gone == tuple(lay.left_off) and "does not fit one slide" in lead
                assert [n for n in rest if n.startswith("left off the slide (")] == [], (tag, kind)
                assert len(rest) == len(lay.notes) - 2, (tag, page, kind)
            assert left_off_notice(lay)[2] == left_off_notice(lay, op.words("schedule"))[2]
            # with the layout's own lead gone, the fallback is the document's
            bare = replace(lay, notes=[n for n in lay.notes if "does not fit one slide" not in n])
            assert left_off_notice(bare)[0] == LEFT_OFF_LEAD
            assert left_off_notice(bare, op.words("schedule"))[0] == (
                "The slide cannot hold every selected task at the smallest size: the tasks below "
                "are left off it. Every task is still in the data and in the Excel export."
            )


def test_an_excel_session_keeps_every_one_of_these_sentences() -> None:
    """THE CONTROL: the same sessions made of EXCEL lists keep every one of these sentences byte
    for byte — rows matched and cut, rows left off, the list that does not fit, the legend's row,
    "List cleared" — and the second oracle finds each of its phrases in an Excel session (a
    phrase it could not find would prove nothing about a schedule)."""
    lists = _w_census()[1]
    seen = lists.seen
    matched = (
        "“Review” (Lane D) appears 2 time(s) in the prior list and 2 in the current: 2 prior and "
        "1 current row(s) matched by Unique ID, 1 new"
    )
    for surface in ("page", "api", "xlsx"):
        assert matched in _texts(seen, "excel twins", surface), surface
    cut = "1 row(s) run past the date window's edge — a shape is cut at the edge"
    for surface in ("page", "api"):
        assert cut in _texts(seen, "excel twins", surface), surface
    for session in ("excel crowded", "excel crowded pair"):
        st = lists.states[session]
        # the rows left off, the subtitle and the notes: the OLD one-slide seam's, which keeps
        # them byte for byte (Polaris²'s page draws it); the studio's STATE leaves nothing off
        # (re-pinned by stage Pb, G4 — ruling 23)
        old = lists.layouts[session]
        lay = {"subtitle": old.subtitle, "notes": old.notes, "legend_note": old.legend_note}
        gone = list(old.left_off)
        assert len(gone) >= 5, len(gone)
        assert lay["subtitle"].endswith(f" · {len(gone)} rows left off (does not fit one slide)")
        assert _ROWS_LEFT_OFF + "; ".join(gone) in lay["notes"]
        # the export's workbook leaves no row off (LODESTAR 2.5, stage Px): its Notes say how
        # many slides the deck takes, in a list's (a comparison's) words — kept for an Excel list
        book = _texts(seen, session, "xlsx")
        assert _ROWS_LEFT_OFF + gone[0] not in book and "left off" not in book, session
        what, every = (
            ("comparison", "every compared row")
            if session.endswith("pair")
            else ("list", "every row of the list")
        )
        names = zipfile.ZipFile(io.BytesIO(seen.exports[(session, "pptx")])).namelist()
        k = sum(1 for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n))
        assert k >= 2, (session, k)
        assert (
            book.count(
                f"This {what} needs {k} slides so that its labels stay readable (at least 5.0 pt): "
                f"{every} is drawn once."
            )
            == 1
        ), (session, k)
        if lay["legend_note"]:
            assert re.search(r"with them \d+ more rows? would be left off it", lay["legend_note"])
        # the STATE: no left-off notice; the deck's sentence, the same K, in the list's words
        notices = {n["key"]: n for n in st["notices"]}
        assert "left-off" not in notices and len(st["pages"]) == k, (session, len(st["pages"]))
        assert notices["assumed"]["items"][0] == (
            f"This {what} needs {k} slides so that its labels stay readable (at least 5.0 pt): "
            f"{every} is drawn once."
        ), session
    cleared = _texts(seen, "excel cleared")
    assert "List cleared" in cleared and "Both lists cleared" in cleared
    # the oracle's control: every phrase is found where it is true. Since stage Pb (G4) the
    # left-off phrases stand on no LODESTAR surface (nothing is left off the studio's slide): the
    # control reads them where they are still written — the OLD one-slide seam's own notes,
    # subtitle and legend note, and Polaris²'s left-off notice of that slide (``left_off_block``)
    from schedule_forensics.web.onepager import left_off_block

    texts = [t for _n, _s, t in (*_control_census().surfaces, *seen.surfaces)]
    for session in ("excel crowded", "excel crowded pair"):
        old = lists.layouts[session]
        texts += [*old.notes, old.subtitle, old.legend_note, left_off_block(old)[0]]
    assert [p for p in LIST_WORDS if not any(re.search(p, t) for t in texts)] == []


@pytest.mark.parametrize("schedule", ["current", "prior"])
def test_a_mixed_pair_keeps_the_excel_words_of_the_reports_sentences(schedule: str) -> None:
    """A schedule beside an Excel list (on either side): the pair holds a list, so the repeated
    name's note counts ROWS matched by Unique ID on both sides and the window's cut shapes are
    rows — on the page, in the state and (the note) in the workbook — never one side's words
    alone (WV-2: a note in the current side's words, or a cut counted in tasks whenever either
    side is a schedule)."""
    s, seen = Studio(), Seen()
    try:
        if schedule == "current":
            _excel(s, _TWINS_ROWS_PRIOR, "a.xlsx", "prior")
            s.drop("Twins2.xml", TWINS_CURRENT, "current")
        else:
            s.drop("Twins1.xml", TWINS_PRIOR, "prior")
            _excel(s, _TWINS_ROWS_CURRENT, "b.xlsx", "current")
        s.api("mapping", page="compare", slot=schedule, **MAP)
        start, end = _TWINS_WINDOW
        s.api("window", page="compare", start=start, end=end, action="apply")
        _collect(s, seen, "mixed", "compare")
    finally:
        s.close()
    prior = "list" if schedule == "current" else "schedule"
    matched = (
        f"“Review” (Lane D) appears 2 time(s) in the prior {prior} and 2 in the current: 2 prior "
        "and 1 current row(s) matched by Unique ID, 1 new"
    )
    cut = "1 row(s) run past the date window's edge — a shape is cut at the edge"
    for surface in ("page", "api", "xlsx"):
        assert matched in _texts(seen, "mixed", surface), surface
    for surface in ("page", "api"):
        assert cut in _texts(seen, "mixed", surface), surface
    said = _texts(seen, "mixed")
    assert [n for n in ("task(s) matched", "task(s) run past") if n in said] == []
