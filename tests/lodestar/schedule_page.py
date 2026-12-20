"""The WHOLE schedule page's test instruments (LODESTAR 2.5, stage C's C10 and C0's rest): the
fixture schedules, the registry of the page's STATES, and a reader that posts what a browser with
scripting OFF posts. Imported by bare name, as ``lodestar_probe`` is (``from schedule_page import
…``); no test lives here.

THE FIXTURES — :func:`schedule` builds MS Project XML in memory (never a file under
``tests/fixtures/``). Its sentinels (``ZQX…QZX``) mark what may never leave the page or never reach
it: the NINE project properties of G35 (:data:`PROPERTIES`: Title, Subject, Author, Company,
Manager, Category, Keywords, Comments and the project Name), a task's Notes (:data:`NOTES`), an
unflagged task's name (:data:`UNFLAGGED`), a left-out task's name (:data:`LEFT_NAME`) and a
picker label nobody selects (:data:`PICKER_ALIAS`). Its tasks: 1 → 2 → 3 → 4 and 1 → 5 → 4, as the
C-core ``plan()`` has them, and beside them an inactive (11), an undated (12), a reversed (13) and
a nameless (14) task, one left out for two reasons (15: no swimlane value AND inactive) and an
elapsed-duration task (16); the five marks :data:`MARKS` on a drawn name (8), a left-out name (9)
and the name of a task that is not drawn (10, unflagged: the target of :data:`MARKS_TARGET`).
``day_end="19:00:00"`` makes a 10-hour day (600 minutes against 480: two day lengths);
``fields=False`` a file with NO Text and NO Flag field; ``flags=False`` one with no Flag field;
``crowded=N`` is task 0, the left-out task 5 and N flagged tasks of one week in ONE swimlane
(a slide that cannot hold them all);
``variant=n`` a file of its own digest.

THE STATES — :data:`STATES` maps a state's name to a :class:`State`: its page, the function that
brings it about through the REAL routes of a live in-process :class:`Server` (uploads, the form
routes, the restore route, undo — never by setting the session), and the KINDS it was built to
be (:data:`SLOT_KINDS` per slot, :data:`PAIR_KINDS` for the pair): facts of construction typed
here, never read off the page — the census's oracle reads them. The states, by name:

* Timeline: ``t-empty``, ``t-excel``, ``t-unmapped``, ``t-mapped`` (swimlane, include and one
  extra, Phase), ``t-six-extras``, ``t-no-flag`` (Text fields, no Flag field), ``t-no-fields``
  (neither), ``t-restored`` (from its own deck), ``t-let-go`` (the eight-schedule bound let the
  first schedule go), ``t-crowded`` (a mapped schedule whose slide leaves tasks off).
* Compare: ``c-empty``, ``c-excel-pair``, ``c-sched-empty-prior`` / ``c-sched-empty-current`` (a
  schedule beside an empty PRIOR / CURRENT slot — the registry ASSERTS that a target and a switch
  are refused there: such a pair holding them is unreachable, attack SK8L-05),
  ``c-sched-excel-prior`` / ``c-sched-excel-current`` (a schedule beside an Excel list in PRIOR /
  CURRENT), ``c-mixed-held`` (a mapped pair with target 4 and both switches ON, then PRIOR
  replaced by an Excel list), ``c-unmapped``, ``c-half-mapped`` (PRIOR mapped, CURRENT waits),
  ``c-mapped``, ``c-target`` (target 4, switches off), ``c-target-both-on``,
  ``c-both-on-cleared`` (both ON, then the target cleared), ``c-restored`` (both from the pair's
  deck), ``c-prior-restored`` (then CURRENT's file dropped again), ``c-two-days`` (CURRENT a
  10-hour day, target 4), ``c-two-days-after-change`` (the 10-hour CURRENT dropped AFTER "show
  the change" was on), ``c-rebuilt`` (from a deck that lost its record), ``c-let-go`` (CURRENT's
  first schedule let go by the bound), ``c-swapped`` (``c-target``, then swapped),
  ``c-six-extras`` (CURRENT shows six extra fields).

To ADD a state: write ``def _my_state(s: Server) -> None`` that drives ``s`` through its routes
(``s.drop``, ``s.post``, ``s.restore``, ``s.undo``) and asserts what it built; register it with
``_state("name", "timeline" | "compare", _my_state, slots=(…), pair="…")`` naming its slot kinds
(one for the Timeline's list; PRIOR then CURRENT on Compare) and its pair kind — each a key of
the census tables in ``test_lodestar_schedule_page.py``, or a new kind typed there first.
:func:`built` gives a live server holding the state (cached per process; :func:`snapshot` and
:func:`put_back` return it to the state exactly after a test changed it).

THE READER — :meth:`Server.page` reads a page as a browser with scripting off reads it:
:class:`PageForm` per form, its :class:`Control` s in tree order (with ``disabled``, ``required``
and ``pattern``), every visible interactive element (``Element.visible``: not under ``hidden``,
``[data-ls-jsonly]`` or ``.ls-js-only``, the DATA drawer excepted as the no-script rule shows it).
``PageForm.body(press)`` is what pressing that button POSTS: the successful controls in tree order
(a select's selected option, else its first enabled one; the pressed button only if it is named;
a ``disabled`` control never) — or :data:`NO_PRESS` (a disabled button, or one that does not
submit) or :data:`POSTS_NOTHING` (a ``required`` control empty, or a value its ``pattern``
refuses; skipped where the form says ``novalidate``).
"""

from __future__ import annotations

import html
import json
import re
import socketserver
import threading
import zipfile
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from html.parser import HTMLParser
from io import BytesIO
from typing import Any

from lodestar_probe import HEAD, form, multipart, request, twin_xlsx
from test_lodestar_studio_schedule_controls import (
    _CALENDAR,
    AREA,
    FLAG,
    FLAG1,
    FLAG2,
    FLAG3,
    FRI,
    LANE,
    LEFT_NAME,
    MARKS,
    MON,
    NS,
    PHASE,
    PICKER,
    PICKER_ALIAS,
    TEXT1,
    TEXT2,
    TEXT3,
    TEXT4,
    THU,
    TITLE,
    TODAY,
    TUE,
    UNFLAGGED,
    WED,
    WIDER,
    _ext,
    _link,
)

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.web.lodestar_history import capture
from schedule_forensics.web.lodestar_schedule import MAX_HELD

__all__ = [
    "AREA",
    "FLAG",
    "LANE",
    "LEFT_NAME",
    "MARKS",
    "PHASE",
    "PICKER",
    "PICKER_ALIAS",
    "UNFLAGGED",
    "WIDER",
]

# --- the sentinels and the fields --------------------------------------------------------------

#: G35's nine project properties, each its own sentinel (Title is the C-core file's: task 0, the
#: project summary, carries it as its name, as the converter writes it).
PROPERTIES: dict[str, str] = {
    "Title": TITLE,
    "Subject": "ZQXSUBJECTQZX",
    "Author": "ZQXAUTHORQZX",
    "Company": "ZQXCOMPANYQZX",
    "Manager": "ZQXMANAGERQZX",
    "Category": "ZQXCATEGORYQZX",
    "Keywords": "ZQXKEYWORDSQZX",
    "Comments": "ZQXCOMMENTSQZX",
    "Name": "ZQXPROJECTNAMEQZX",
}
#: A task's Notes: on no page, in no export, ever.
NOTES = "ZQXNOTESQZX"
#: The five marks on a DRAWN name, a LEFT-OUT name and a NOT-DRAWN (unflagged) task's name.
DRAWN_MARKS = f"{MARKS} ZQXDRAWNQZX"
LEFT_MARKS = f"{MARKS} ZQXLEFTMARKSQZX"
TARGET_MARKS = f"{MARKS} ZQXTARGETQZX"
#: The Unique IDs of the tasks above.
DRAWN_MARKS_UID, LEFT_MARKS_UID, MARKS_TARGET = 8, 9, 10
INACTIVE_UID, UNDATED_UID, REVERSED_UID, NAMELESS_UID, TWICE_UID, ELAPSED_UID = (
    11,
    12,
    13,
    14,
    15,
    16,
)
#: Four more Text fields (Text5 … Text8) for six extras and a swimlane nobody else uses.
TEXT5, TEXT6, TEXT7, TEXT8 = 188743743, 188743746, 188743747, 188743748
T5, T6, T7, REGION = (f"ext:{n}" for n in (TEXT5, TEXT6, TEXT7, TEXT8))
#: The six extra fields of the ``six`` states.
SIX = (PHASE, AREA, T5, T6, T7, WIDER)
_ELAPSED_DAYS = 8  # MSPDI DurationFormat "ed" — an elapsed day
#: Every field :func:`schedule` defines — ``(field id, raw name, alias)``: Text1 … Text8 always,
#: Flag1 … Flag3 unless ``flags=False``. A field's key (``ext:<id>``), raw name and alias are
#: PAGE-ONLY (LAW 1): the census of what a press says reads them from HERE, never the product.
TEXT_DEFS: tuple[tuple[int, str, str], ...] = (
    (TEXT1, "Text1", "Swimlane"),
    (TEXT2, "Text2", "Phase"),
    (TEXT3, "Text3", MARKS),
    (TEXT4, "Text4", PICKER_ALIAS),
    (TEXT5, "Text5", "Five"),
    (TEXT6, "Text6", "Six"),
    (TEXT7, "Text7", "Seven"),
    (TEXT8, "Text8", "Region"),
)
FLAG_DEFS: tuple[tuple[int, str, str], ...] = (
    (FLAG1, "Flag1", "One Pager"),
    (FLAG2, "Flag2", "Wider"),
    (FLAG3, "Flag3", "Nobody"),
)

# --- the schedules --------------------------------------------------------------------------------


def _x(text: str) -> str:
    return html.escape(text, quote=False)


def _task(
    uid: int,
    name: str | None,
    when: tuple[str, str] | None,
    lane: str,
    *more: str,
    flagged: bool = True,
    flags: bool = True,
    fields: bool = True,
) -> str:
    parts = [f"<UID>{uid}</UID>"]
    if name is not None:
        parts.append(f"<Name>{_x(name)}</Name>")
    parts.append(f"<WBS>1.{uid}</WBS>")
    if when is not None:
        parts.append(
            f"<Start>{when[0]}</Start><Finish>{when[1]}</Finish>"
            f"<ActualStart>{when[0]}</ActualStart><PercentComplete>50</PercentComplete>"
        )
    if uid == 0:
        parts.append("<Summary>1</Summary>")
    if fields:
        if lane:
            parts.append(_ext(TEXT1, _x(lane)))
        parts += [_ext(TEXT2, f"Phase {uid}"), _ext(TEXT3, "North"), _ext(TEXT4, "Kept")]
        parts += [_ext(TEXT5, "five"), _ext(TEXT6, "six"), _ext(TEXT7, "seven")]
        parts.append(_ext(TEXT8, "Region"))
        if flags:
            parts += [_ext(FLAG1, "1" if flagged else "0"), _ext(FLAG2, "1")]
    return f"<Task>{''.join(parts)}{''.join(more)}</Task>"


def schedule(
    *,
    slipped: bool = False,
    day_end: str = "17:00:00",
    fields: bool = True,
    flags: bool = True,
    crowded: int = 0,
    variant: int = 0,
) -> bytes:
    """MS Project XML with every sentinel (the module's docstring says which task is which)."""
    defs = TEXT_DEFS + (FLAG_DEFS if flags else ())
    head = (
        "".join(
            f"<ExtendedAttribute><FieldID>{fid}</FieldID><FieldName>{raw}</FieldName>"
            f"<Alias>{_x(alias)}</Alias></ExtendedAttribute>"
            for fid, raw, alias in defs
        )
        if fields
        else ""
    )
    kw: dict[str, Any] = {"flags": flags, "fields": fields}
    design = f"Design {variant}" if variant else "Design"
    tasks = [
        _task(0, TITLE, (MON[0], FRI[1]), "Program", **kw),
        _task(1, design, MON, "Engineering", f"<Notes>{NOTES}</Notes>", **kw),
        _task(2, "Build", WED if slipped else TUE, "Engineering", _link(1), **kw),
        _task(3, "Test", THU, "Verification", _link(2), **kw),
        _task(4, "Ship", FRI, "Verification", _link(3), _link(5), **kw),
        _task(5, LEFT_NAME, WED, "", _link(1), **kw),
        _task(7, UNFLAGGED, TUE, "Engineering", flagged=False, **kw),
        _task(DRAWN_MARKS_UID, DRAWN_MARKS, TUE, "Engineering", **kw),
        _task(LEFT_MARKS_UID, LEFT_MARKS, WED, "", **kw),
        _task(MARKS_TARGET, TARGET_MARKS, THU, "Verification", flagged=False, **kw),
        _task(INACTIVE_UID, "Inactive step", TUE, "Engineering", "<Active>0</Active>", **kw),
        _task(UNDATED_UID, "Undated step", None, "Engineering", **kw),
        _task(REVERSED_UID, "Reversed step", (THU[0], TUE[1]), "Verification", **kw),
        _task(NAMELESS_UID, None, WED, "Verification", **kw),
        _task(TWICE_UID, "Twice left", TUE, "", "<Active>0</Active>", **kw),
        _task(
            ELAPSED_UID,
            "Elapsed cure",
            WED,
            "Verification",
            f"<Duration>PT24H0M0S</Duration><DurationFormat>{_ELAPSED_DAYS}</DurationFormat>",
            **kw,
        ),
    ]
    if crowded:
        # ONE swimlane of ``crowded`` tasks over one week (each its own row) beside task 0 and
        # the left-out task 5: a slide that cannot hold them all
        tasks = [tasks[0], tasks[5]] + [
            _task(100 + n, f"Crowd {n}", (MON[0], FRI[1]), "Crowd", **kw) for n in range(crowded)
        ]
    props = "".join(
        f"<{tag}>{value}</{tag}>" for tag, value in PROPERTIES.items() if tag != "Title"
    )
    calendar = _CALENDAR.replace("<ToTime>17:00:00</ToTime>", f"<ToTime>{day_end}</ToTime>")
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {NS}>{props}'
        f"<Title>{TITLE}</Title><StartDate>{MON[0]}</StartDate><CalendarUID>1</CalendarUID>"
        f"<ExtendedAttributes>{head}</ExtendedAttributes><Calendars>{calendar}</Calendars>"
        f"<Tasks>{''.join(tasks)}</Tasks></Project>"
    ).encode()


PRIOR_XML, CURRENT_XML = schedule(), schedule(slipped=True)
#: An Excel list (the C-core file's rows).
LIST_XLSX = twin_xlsx(
    [
        HEAD,
        ("Engineering", "Design", "3/2/2026", "3/2/2026", ""),
        ("Verification", "Test", "3/5/2026", "3/5/2026", ""),
    ]
)
#: A crowded schedule: how many tasks of one swimlane the slide cannot all hold (measured: the
#: slide leaves some off — the state's builder asserts it).
CROWD = 400

# --- the page as a browser with scripting OFF reads it --------------------------------------------

#: What pressing a button gives when no request is made.
NO_PRESS = "no press"
#: A form whose ``required`` control is empty, or a value its ``pattern`` refuses.
POSTS_NOTHING = "posts nothing"
_VOID = frozenset(
    "area base br col embed hr img input link meta param source track wbr".split()  # noqa: SIM905
)
_TEXTLIKE = frozenset({"text", "search", "url", "tel", "email", "password"})


@dataclass
class Element:
    """One start tag: its attributes, whether a no-script browser shows it, and its form."""

    tag: str
    attrs: dict[str, str]
    visible: bool
    form: int | None  # the index of its form, or None


@dataclass
class Control:
    """A form's control in tree order: a submit button, an input, a select or a textarea."""

    tag: str
    kind: str
    name: str
    value: str
    attrs: dict[str, str]
    disabled: bool
    label: str = ""
    options: list[tuple[str, str, bool, bool]] = field(default_factory=list)

    @property
    def submits(self) -> bool:
        return (self.tag == "button" and self.kind == "submit") or (
            self.tag == "input" and self.kind in ("submit", "image")
        )


@dataclass
class PageForm:
    """One ``<form>``."""

    action: str
    attrs: dict[str, str]
    controls: list[Control] = field(default_factory=list)

    @property
    def ident(self) -> str:
        return self.attrs.get("id", "")

    @property
    def buttons(self) -> list[Control]:
        return [c for c in self.controls if c.tag == "button" or c.submits]

    @property
    def options(self) -> set[str]:
        return {c.attrs["data-ls-option"] for c in self.controls if c.attrs.get("data-ls-option")}

    def body(self, press: Control | None = None, **typed: str) -> list[tuple[str, str]] | str:
        """What a browser with scripting off posts when ``press`` (default: the form's first
        submit button) is pressed, ``typed`` into the named text boxes or picked in the named
        selects first — as pairs in tree order; or :data:`NO_PRESS` / :data:`POSTS_NOTHING`."""
        if press is None:
            submits = [b for b in self.buttons if b.submits]
            if not submits:
                return NO_PRESS
            press = submits[0]
        if press.disabled or not press.submits:
            return NO_PRESS
        validate = "novalidate" not in self.attrs and "formnovalidate" not in press.attrs
        pairs: list[tuple[str, str]] = []
        for c in self.controls:
            if c.disabled:
                continue
            if c.tag == "button" or c.submits:
                if c is press and c.name:
                    pairs.append((c.name, c.value))
                continue
            if c.tag == "input" and c.kind in ("reset", "button", "file"):
                continue
            if c.tag == "input" and c.kind in ("checkbox", "radio") and "checked" not in c.attrs:
                continue
            value = c.value
            if c.tag == "select":
                live = [o for o in c.options if not o[3]]
                chosen = [o for o in c.options if o[2]]
                picked = chosen[-1] if chosen else (live[0] if live else None)
                if c.name in typed:
                    offered = {o[0] for o in live}
                    assert typed[c.name] in offered, (c.name, typed[c.name], sorted(offered))
                    picked = next(o for o in live if o[0] == typed[c.name])
                if picked is None or picked[3]:
                    value = ""
                    if not c.name:
                        continue
                    if validate and "required" in c.attrs:
                        return POSTS_NOTHING
                    continue
                value = picked[0]
                if validate and "required" in c.attrs and value == "":
                    return POSTS_NOTHING
            elif c.name in typed:
                value = typed[c.name]
            if c.tag in ("input", "textarea") and validate and c.kind != "hidden":
                if "required" in c.attrs and value == "" and "readonly" not in c.attrs:
                    return POSTS_NOTHING
                pattern = c.attrs.get("pattern")
                if (
                    pattern is not None
                    and value != ""
                    and c.kind in _TEXTLIKE
                    and re.fullmatch(f"(?:{pattern})", value) is None
                ):
                    return POSTS_NOTHING
            if not c.name:
                continue
            pairs.append((c.name, value))
        return pairs


class NoScriptReader(HTMLParser):
    """Every form and every start tag of a page, as a browser with scripting OFF has them. A
    control tied to a form by ``form=``, a form inside a form, or a repeated id is refused (the
    page's rules); everything else is read, not judged."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.forms: list[PageForm] = []
        self.elements: list[Element] = []
        self._stack: list[tuple[str, bool, bool]] = []  # (tag, hidden-here, disabled fieldset)
        self._form: int | None = None
        self._control: Control | None = None
        self._option: list[Any] | None = None
        self.ids: list[str] = []

    def _hidden(self) -> bool:
        return any(h for _t, h, _d in self._stack)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: (v or "") for k, v in attrs}
        if "id" in a:
            self.ids.append(a["id"])
        assert "form" not in a or tag == "form", ("a control uses form=", tag, a)
        classes = a.get("class", "").split()
        here_hidden = (
            ("hidden" in a and a.get("id") != "lsData")
            or "data-ls-jsonly" in a
            or "ls-js-only" in classes
            or (tag == "input" and a.get("type") == "hidden")
            or tag in ("template", "script", "style")
        )
        visible = not self._hidden() and not here_hidden
        if tag == "form":
            assert self._form is None, ("a form inside a form", a)
            self.forms.append(PageForm(a.get("action", ""), a))
            self._form = len(self.forms) - 1
        self.elements.append(Element(tag, a, visible, self._form))
        disabled = "disabled" in a or any(d for _t, _h, d in self._stack)
        if self._form is not None and tag in ("input", "button", "select", "textarea"):
            kind = a.get("type", "submit" if tag == "button" else "text").lower()
            c = Control(tag, kind, a.get("name", ""), a.get("value", ""), a, disabled)
            self.forms[self._form].controls.append(c)
            if tag in ("button", "select", "textarea"):
                self._control = c
        if tag == "option" and self._control is not None and self._control.tag == "select":
            self._option = [a.get("value"), "", "selected" in a, "disabled" in a]
        if tag not in _VOID:
            self._stack.append((tag, here_hidden, tag == "fieldset" and "disabled" in a))

    def handle_data(self, data: str) -> None:
        if self._option is not None:
            self._option[1] += data
        elif self._control is not None and self._control.tag == "button":
            self._control.label += data
        elif self._control is not None and self._control.tag == "textarea":
            self._control.value += data

    def handle_endtag(self, tag: str) -> None:
        if tag == "option" and self._option is not None and self._control is not None:
            value, label, selected, off = self._option
            label = " ".join(label.split())
            self._control.options.append((label if value is None else value, label, selected, off))
            self._option = None
        elif tag in ("select", "button", "textarea"):
            if self._control is not None and self._control.tag == "button":
                aria = self._control.attrs.get("aria-label", "")
                self._control.label = aria or " ".join(self._control.label.split())
            self._control = None
        elif tag == "form":
            self._form = None
        for at in range(len(self._stack) - 1, -1, -1):
            if self._stack[at][0] == tag:
                del self._stack[at:]
                break


def text_of(markup: str) -> str:
    """The words of ``markup``: tags out, entities read, white space folded."""
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", markup)).split())


@dataclass
class PageView:
    """A page as read: its text, its forms, its elements."""

    text: str
    reader: NoScriptReader

    @property
    def forms(self) -> list[PageForm]:
        return self.reader.forms

    def block(self, ident: str, tag: str) -> str:
        """The markup of ``<tag … id=ident …>`` to its end tag (``""`` when absent)."""
        m = re.search(rf"<{tag}\b[^>]*\bid=\"?{re.escape(ident)}\b", self.text)
        if m is None:
            return ""
        depth = 0
        for step in re.finditer(rf"<(/?){tag}\b", self.text[m.start() :]):
            depth += -1 if step.group(1) else 1
            if not depth:
                end = self.text.index(">", m.start() + step.end()) + 1
                return self.text[m.start() : end]
        raise AssertionError(f"<{tag} id={ident}> is not closed")

    def plain(self, markup: str | None = None) -> list[tuple[list[str], str]]:
        """``(the options it stands for, its text)`` of every plain line (ruling 15's)."""
        return [
            (html.unescape(m.group(1)).split(), text_of(m.group(2)))
            for m in re.finditer(
                r'<div class=ls-plain data-ls-stands-for="([^"]*)">(.*?)</div>',
                self.text if markup is None else markup,
                re.S,
            )
        ]

    def banner(self) -> str:
        """The words of the page's one-shot banner (``#lsBanner``): what an action left for the
        next page view — a refusal's sentence, or a change's."""
        return text_of(self.block("lsBanner", "div"))


# --- the live server ------------------------------------------------------------------------------

PATH = {"timeline": "/onepager", "compare": "/onepager-compare"}
JSON_CT = ("Content-Type", "application/json")


@dataclass
class Server:
    """A LODESTAR server in this process, on a free port, and what a test does to it."""

    server: LodestarServer
    state: LodestarState
    thread: threading.Thread

    @classmethod
    def start(cls) -> Server:
        st = LodestarState(onepager_today=None)
        srv = LodestarServer(0, st, TODAY)
        thread = threading.Thread(
            target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True
        )
        thread.start()
        return cls(srv, st, thread)

    def close(self) -> None:
        socketserver.BaseServer.shutdown(self.server)
        self.server.server_close()
        self.thread.join(timeout=10)

    @property
    def port(self) -> int:
        return int(self.server.server_port)

    def page(self, page: str) -> PageView:
        """A GET of the page (it TAKES the one-shot sentence a refusal left)."""
        got = request(self.port, "GET", PATH[page], timeout=60)
        assert got.status == 200, got.status
        assert got.headers["cache-control"] == "no-store"
        reader = NoScriptReader()
        reader.feed(got.text)
        reader.close()
        dup = sorted({i for i in reader.ids if reader.ids.count(i) > 1})
        assert dup == [], ("an id is repeated", dup)
        return PageView(got.text, reader)

    def post(self, path: str, body: dict[str, str] | list[tuple[str, str]]) -> Any:
        """An urlencoded POST (a form route); the raw reply."""
        return form(self.port, path, dict(body) if isinstance(body, dict) else body, timeout=60)

    def press(self, path: str, body: dict[str, str]) -> str:
        got = self.post(path, body)
        assert got.status == 303, (path, body, got.status, got.text[:200])
        return str(got.headers["location"])

    def drop(self, name: str, data: bytes, slot: str = "", *, kind: str = "") -> None:
        """A file dropped on a slot through the real upload route ("" = the Timeline's)."""
        if kind == "restore":
            route = "/onepager-compare/restore/upload" if slot else "/onepager/restore/upload"
            fields: dict[str, str] = {}
        else:
            route = "/onepager-compare/upload" if slot else "/onepager/upload"
            fields = {"slot": slot} if slot else {}
        body, ctype = multipart(fields, name, data)
        got = request(
            self.port, "POST", route, body=body, headers=[("Content-Type", ctype)], timeout=120
        )
        assert got.status == 303, (name, got.status, got.text[:300])

    def api(self, verb: str, **fields: str) -> dict[str, Any]:
        got = request(
            self.port,
            "POST",
            f"/api/{verb}",
            body=json.dumps(fields).encode(),
            headers=[JSON_CT],
            timeout=60,
        )
        assert got.status == 200, (verb, got.status, got.body[:200])
        return dict(json.loads(got.body))

    def export(self, fmt: str, page: str) -> bytes:
        got = request(self.port, "GET", f"/export/{fmt}{PATH[page]}", timeout=120)
        assert got.status == 200, (fmt, page, got.status, got.body[:200])
        return got.body

    def undo(self, page: str) -> None:
        self.press("/undo", {"next": PATH[page]})

    def log(self) -> list[str]:
        return [step.label for step in self.state.history.past]

    def slack(self) -> set[tuple[object, ...]]:
        """``(target, show, change)`` of each slot document that carries a driving-slack state."""
        return {
            (d.slack.target, d.slack.show_slack, d.slack.show_change)
            for d in (self.state.onepager_prior, self.state.onepager_current)
            if d is not None and d.slack is not None
        }


def without_record(deck: bytes) -> bytes:
    """``deck`` as a program that drops the custom XML part re-saves it: every shape kept, the
    record and every pointer to it gone (the census file's ``_without_record``)."""
    out = BytesIO()
    with zipfile.ZipFile(BytesIO(deck)) as src, zipfile.ZipFile(out, "w") as dst:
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


# --- the states -----------------------------------------------------------------------------------

#: The slot kinds a state can declare (the census types each one's expectations).
SLOT_KINDS = (
    "empty",
    "excel",
    "excel-in-pair",
    "unmapped",
    "waits",
    "mapped",
    "six",
    "notheld",
    "nofields",
    "noflag",
)
#: The pair kinds (Compare) — and ``timeline-schedule`` (held) / ``timeline-notheld`` /
#: ``timeline-none`` for the Timeline.
PAIR_KINDS = (
    "timeline-schedule",
    "timeline-notheld",
    "timeline-none",
    "empty",
    "excel",
    "one",
    "one-held",
    "held-none",
    "target",
    "target-on",
    "on-no-target",
    "two-days",
    "two-days-change-on",
    "notheld-target",
    "notheld-none",
)


@dataclass(frozen=True)
class State:
    name: str
    page: str
    build: Callable[[Server], None]
    slots: tuple[str, ...]
    pair: str


STATES: dict[str, State] = {}


def _state(
    name: str, page: str, build: Callable[[Server], None], *, slots: tuple[str, ...], pair: str
) -> None:
    assert name not in STATES and page in PATH, name
    assert all(k in SLOT_KINDS for k in slots) and pair in PAIR_KINDS, (name, slots, pair)
    assert len(slots) == (1 if page == "timeline" else 2), name
    STATES[name] = State(name, page, build, slots, pair)


def map_slot(s: Server, slot: str, *extras: str, lane: str = LANE, include: str = FLAG) -> None:
    """A slot's fields chosen by its form route ("list" = the Timeline's)."""
    route = "/onepager/mapping" if slot == "list" else "/onepager-compare/mapping"
    s.press(route, {"slot": slot, "lane": lane, "include": include})
    for key in extras:
        s.press(route, {"slot": slot, "add": key})


def _pair(s: Server, prior: bytes = PRIOR_XML, current: bytes = CURRENT_XML) -> None:
    s.drop("March.xml", prior, "prior")
    s.drop("April.xml", current, "current")


def _mapped_pair(s: Server, current: bytes = CURRENT_XML) -> None:
    _pair(s, current=current)
    map_slot(s, "prior", PHASE)
    map_slot(s, "current", PHASE)


def _target(s: Server, uid: str = "4", *switches: str) -> None:
    s.press("/onepager-compare/target", {"target": uid})
    for name in switches:
        s.press("/onepager-compare/slack", {name: "on"})


# Timeline


def _t_empty(s: Server) -> None:
    assert s.state.onepager is None


def _t_excel(s: Server) -> None:
    s.drop("list.xlsx", LIST_XLSX)


def _t_unmapped(s: Server) -> None:
    s.drop("March.xml", PRIOR_XML)


def _t_mapped(s: Server) -> None:
    s.drop("March.xml", PRIOR_XML)
    map_slot(s, "list", PHASE)


def _t_six(s: Server) -> None:
    s.drop("March.xml", PRIOR_XML)
    map_slot(s, "list", *SIX)
    assert s.state.onepager is not None and s.state.onepager.mapping is not None
    assert len(s.state.onepager.mapping.extras) == 6


def _t_no_flag(s: Server) -> None:
    s.drop("March.xml", schedule(flags=False))


def _t_no_fields(s: Server) -> None:
    s.drop("March.xml", schedule(fields=False))


def _t_restored(s: Server) -> None:
    _t_mapped(s)
    deck = s.export("pptx", "timeline")
    s.press("/onepager/clear", {})
    s.drop("export.pptx", deck, kind="restore")
    doc = s.state.onepager
    assert doc is not None and doc.schedule is None and doc.items, "not restored"


def _t_let_go(s: Server) -> None:
    # MOVED BY NAME (LODESTAR 2.7, item 9, A188): the bound keeps EIGHT; nine is one past it
    for n in range(1, MAX_HELD + 2):
        s.drop(f"plan{n}.xml", schedule(variant=n))
        if n == 1:
            map_slot(s, "list", PHASE)
    for _ in range(2 * MAX_HELD + 4):
        doc = s.state.onepager
        if doc is not None and doc.source == "plan1.xml":
            break
        s.undo("timeline")
    doc = s.state.onepager
    assert doc is not None and doc.source == "plan1.xml", doc
    assert doc.schedule is None and doc.schedule_digest, "the bound let no schedule go"


def _t_crowded(s: Server) -> None:
    s.drop("Crowd.xml", schedule(crowded=CROWD))
    map_slot(s, "list", PHASE)


_state("t-empty", "timeline", _t_empty, slots=("empty",), pair="timeline-none")
_state("t-excel", "timeline", _t_excel, slots=("excel",), pair="timeline-none")
_state("t-unmapped", "timeline", _t_unmapped, slots=("unmapped",), pair="timeline-schedule")
_state("t-mapped", "timeline", _t_mapped, slots=("mapped",), pair="timeline-schedule")
_state("t-six-extras", "timeline", _t_six, slots=("six",), pair="timeline-schedule")
_state("t-no-flag", "timeline", _t_no_flag, slots=("noflag",), pair="timeline-schedule")
_state("t-no-fields", "timeline", _t_no_fields, slots=("nofields",), pair="timeline-schedule")
_state("t-restored", "timeline", _t_restored, slots=("notheld",), pair="timeline-notheld")
_state("t-let-go", "timeline", _t_let_go, slots=("notheld",), pair="timeline-notheld")
_state("t-crowded", "timeline", _t_crowded, slots=("mapped",), pair="timeline-schedule")

# Compare


def _c_empty(s: Server) -> None:
    assert s.state.onepager_prior is None and s.state.onepager_current is None


def _c_excel_pair(s: Server) -> None:
    s.drop("prior.xlsx", LIST_XLSX, "prior")
    s.drop("current.xlsx", LIST_XLSX, "current")


def _refused_alone(s: Server) -> None:
    """A schedule beside an empty slot takes no target and no switch (SK8L-05): each asked by its
    form route is refused, and nothing changes."""
    before, steps = capture(s.state), s.log()
    for body in ({"target": "4"},):
        s.press("/onepager-compare/target", body)
    for body in ({"show": "on"}, {"change": "on"}):
        s.press("/onepager-compare/slack", body)
    assert capture(s.state) == before and s.log() == steps
    assert s.slack() <= {(None, False, False)}, s.slack()
    s.page("compare")  # the refusals' one-shot sentence is taken


def _c_sched_empty_prior(s: Server) -> None:
    s.drop("April.xml", CURRENT_XML, "current")
    map_slot(s, "current", PHASE)
    _refused_alone(s)


def _c_sched_empty_current(s: Server) -> None:
    s.drop("March.xml", PRIOR_XML, "prior")
    map_slot(s, "prior", PHASE)
    _refused_alone(s)


def _c_sched_excel_prior(s: Server) -> None:
    s.drop("prior.xlsx", LIST_XLSX, "prior")
    s.drop("April.xml", CURRENT_XML, "current")
    map_slot(s, "current", PHASE)


def _c_sched_excel_current(s: Server) -> None:
    s.drop("March.xml", PRIOR_XML, "prior")
    map_slot(s, "prior", PHASE)
    s.drop("current.xlsx", LIST_XLSX, "current")


def _c_mixed_held(s: Server) -> None:
    _mapped_pair(s)
    _target(s, "4", "show", "change")
    assert s.slack() == {(4, True, True)}
    s.drop("prior.xlsx", LIST_XLSX, "prior")
    assert s.slack() == {(4, True, True)}, s.slack()


def _c_unmapped(s: Server) -> None:
    _pair(s)


def _c_half_mapped(s: Server) -> None:
    _pair(s)
    map_slot(s, "prior", PHASE)


def _c_mapped(s: Server) -> None:
    _mapped_pair(s)


def _c_target(s: Server) -> None:
    _mapped_pair(s)
    _target(s, "4")
    assert s.slack() == {(4, False, False)}


def _c_target_both_on(s: Server) -> None:
    _mapped_pair(s)
    _target(s, "4", "show", "change")
    assert s.slack() == {(4, True, True)}


def _c_both_on_cleared(s: Server) -> None:
    _c_target_both_on(s)
    s.press("/onepager-compare/target", {"action": "clear"})
    assert s.slack() == {(None, True, True)}, s.slack()


def _c_restored(s: Server) -> None:
    _c_target_both_on(s)
    deck = s.export("pptx", "compare")
    s.press("/onepager-compare/clear", {})
    s.drop("export.pptx", deck, "prior", kind="restore")
    for d in (s.state.onepager_prior, s.state.onepager_current):
        assert d is not None and d.schedule is None, "not restored"
    assert s.slack() == {(4, True, True)}, s.slack()


def _c_prior_restored(s: Server) -> None:
    _c_restored(s)
    s.drop("April.xml", CURRENT_XML, "current")
    current = s.state.onepager_current
    assert current is not None and current.schedule is not None


def _c_two_days(s: Server) -> None:
    _mapped_pair(s, current=schedule(slipped=True, day_end="19:00:00"))
    _target(s, "4")
    assert s.slack() == {(4, False, False)}


def _c_two_days_after_change(s: Server) -> None:
    _c_target_both_on(s)
    s.drop("April10.xml", schedule(slipped=True, day_end="19:00:00"), "current")
    current = s.state.onepager_current
    assert current is not None and current.schedule is not None


def _c_rebuilt(s: Server) -> None:
    _c_target(s)
    deck = without_record(s.export("pptx", "compare"))
    s.press("/onepager-compare/clear", {})
    s.drop("deck.pptx", deck, "prior", kind="restore")
    for d in (s.state.onepager_prior, s.state.onepager_current):
        assert d is not None and d.schedule is None, "not rebuilt"


def _c_let_go(s: Server) -> None:
    s.drop("March.xml", PRIOR_XML, "prior")
    map_slot(s, "prior", PHASE)
    # MOVED BY NAME (LODESTAR 2.7, item 9, A188): the bound keeps EIGHT; nine is one past it
    for n in range(1, MAX_HELD + 2):
        s.drop(f"plan{n}.xml", schedule(slipped=True, variant=n), "current")
        if n == 1:
            map_slot(s, "current", PHASE)
    for _ in range(2 * MAX_HELD + 4):
        doc = s.state.onepager_current
        if doc is not None and doc.source == "plan1.xml":
            break
        s.undo("compare")
    doc = s.state.onepager_current
    assert doc is not None and doc.source == "plan1.xml", doc
    assert doc.schedule is None and doc.schedule_digest, "the bound let no schedule go"
    prior = s.state.onepager_prior
    assert prior is not None and prior.schedule is not None


def _c_swapped(s: Server) -> None:
    _c_target(s)
    s.press("/onepager-compare/swap", {})


def _c_six(s: Server) -> None:
    _pair(s)
    map_slot(s, "prior", PHASE)
    map_slot(s, "current", *SIX)


_state("c-empty", "compare", _c_empty, slots=("empty", "empty"), pair="empty")
_state(
    "c-excel-pair", "compare", _c_excel_pair, slots=("excel-in-pair", "excel-in-pair"), pair="excel"
)
_state(
    "c-sched-empty-prior", "compare", _c_sched_empty_prior, slots=("empty", "mapped"), pair="one"
)
_state(
    "c-sched-empty-current",
    "compare",
    _c_sched_empty_current,
    slots=("mapped", "empty"),
    pair="one",
)
_state(
    "c-sched-excel-prior", "compare", _c_sched_excel_prior, slots=("excel", "mapped"), pair="one"
)
_state(
    "c-sched-excel-current",
    "compare",
    _c_sched_excel_current,
    slots=("mapped", "excel"),
    pair="one",
)
_state("c-mixed-held", "compare", _c_mixed_held, slots=("excel", "mapped"), pair="one-held")
_state("c-unmapped", "compare", _c_unmapped, slots=("unmapped", "unmapped"), pair="held-none")
_state("c-half-mapped", "compare", _c_half_mapped, slots=("mapped", "waits"), pair="held-none")
_state("c-mapped", "compare", _c_mapped, slots=("mapped", "mapped"), pair="held-none")
_state("c-target", "compare", _c_target, slots=("mapped", "mapped"), pair="target")
_state(
    "c-target-both-on", "compare", _c_target_both_on, slots=("mapped", "mapped"), pair="target-on"
)
_state(
    "c-both-on-cleared",
    "compare",
    _c_both_on_cleared,
    slots=("mapped", "mapped"),
    pair="on-no-target",
)
_state("c-restored", "compare", _c_restored, slots=("notheld", "notheld"), pair="notheld-target")
_state(
    "c-prior-restored",
    "compare",
    _c_prior_restored,
    slots=("notheld", "mapped"),
    pair="notheld-target",
)
_state("c-two-days", "compare", _c_two_days, slots=("mapped", "mapped"), pair="two-days")
_state(
    "c-two-days-after-change",
    "compare",
    _c_two_days_after_change,
    slots=("mapped", "mapped"),
    pair="two-days-change-on",
)
_state("c-rebuilt", "compare", _c_rebuilt, slots=("notheld", "notheld"), pair="notheld-none")
_state("c-let-go", "compare", _c_let_go, slots=("mapped", "notheld"), pair="notheld-none")
_state("c-swapped", "compare", _c_swapped, slots=("mapped", "mapped"), pair="target")
_state("c-six-extras", "compare", _c_six, slots=("mapped", "six"), pair="held-none")

# --- a built state, kept per process, and put back exactly after a test changed it -------------

_BUILT: dict[str, Server] = {}


def built(name: str) -> Server:
    """A live server holding state ``name`` — built once per process through its routes."""
    if name not in _BUILT:
        s = Server.start()
        try:
            STATES[name].build(s)
            s.page(STATES[name].page)  # a builder's last sentence is taken: a clean page
        except BaseException:
            s.close()
            raise
        _BUILT[name] = s
    return _BUILT[name]


def close_all() -> None:
    while _BUILT:
        _BUILT.popitem()[1].close()


@dataclass(frozen=True)
class Snapshot:
    content: tuple[object, ...]
    past: tuple[object, ...]
    future: tuple[object, ...]
    messages: tuple[tuple[str, object], ...]


_MESSAGE_ATTRS = (
    "onepager_msg",
    "onepager_is_error",
    "onepager_links_msg",
    "onepager_links_is_error",
    "onepager_compare_msg",
    "onepager_compare_is_error",
    "onepager_compare_links_msg",
    "onepager_compare_links_is_error",
)


def snapshot(s: Server) -> Snapshot:
    st = s.state
    return Snapshot(
        capture(st),
        tuple(st.history.past),
        tuple(st.history.future),
        tuple((a, getattr(st, a, None)) for a in _MESSAGE_ATTRS),
    )


def put_back(s: Server, snap: Snapshot) -> None:
    """The session exactly as ``snap`` holds it: content, log, redo list, one-shot sentences."""
    from schedule_forensics.web.lodestar_history import CONTENT

    st = s.state
    for name, value in zip(CONTENT, snap.content, strict=True):
        setattr(st, name, value)
    st.history.past[:] = list(snap.past)  # type: ignore[arg-type]
    st.history.future[:] = list(snap.future)  # type: ignore[arg-type]
    for name, value in snap.messages:
        setattr(st, name, value)
    assert capture(st) == snap.content


@dataclass
class Scope:
    """A built state lent to one test: its name and :class:`State`, the server, and the
    snapshot it goes back to."""

    name: str
    server: Server
    snap: Snapshot

    @property
    def state(self) -> State:
        return STATES[self.name]


def lend(name: str) -> Iterator[Scope]:
    """For a fixture: state ``name``'s server, put back exactly after the test."""
    s = built(name)
    snap = snapshot(s)
    try:
        yield Scope(name, s, snap)
    finally:
        put_back(s, snap)
