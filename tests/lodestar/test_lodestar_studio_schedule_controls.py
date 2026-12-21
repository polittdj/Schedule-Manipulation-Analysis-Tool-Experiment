"""The studio's controls for a schedule (LODESTAR 2.5, stage C-CORE): the fields of a schedule's
slot and the pair's driving-slack target and switches — each a plain HTML form.

Every test here drives a LIVE server the way a browser with scripting OFF would: it reads the
page the server writes, takes a ``<form>`` out of it with a reader that knows nothing of the
module that wrote it (hidden fields, the selected ``<option>``, the text box's value; a checkbox,
a form inside a form or a field named twice is refused outright), and posts that body urlencoded
to the form's own ``action``. What a form did is then read back from the next page, from the
session's own documents and from the exports.

What is pinned (CONTRACT D5, G35, G39, G49, G51, R-L1 (2); the operator's rulings 15 and 17):

* **the card** — an unmapped schedule shows a card on its slot (Timeline, PRIOR, CURRENT) whose
  form draws the slide; "add a field" and each chosen field's own remove; a seventh field and
  the four fields every table shows are refused by name; a ``mapping`` body keeps what it does
  not name; a schedule that is not held says that it needs its file again;
* **the driving-slack section** — a TYPED Unique ID, the one task then named on the page; only
  the clear form clears; each switch its own ON and its own OFF; why nothing shows;
* **ruling 15** — what the loaded files cannot do is HIDDEN with one plain line in its place,
  while what turns a state OFF or clears it stays wherever a document still holds it;
* **the pair's gate** — no comparison is drawn while a schedule waits for its fields;
* **Law 1** — a left-out task's name, the name of a target that is not drawn and a picker's
  field label are on the PAGE and in no export, no log label and no print; an unflagged task's
  name and the schedule's Title are nowhere at all.

Every sentence, label and id below is TYPED here, never read out of the modules under test. The
sentinels (``ZQX…QZX``) mark what may never leave the page, or never reach it.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
import socketserver
import threading
import zipfile
import zlib
from collections.abc import Iterator
from dataclasses import dataclass, field
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from typing import Any

import pytest
from lodestar_probe import HEAD, form, multipart, request, twin_xlsx

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import onepager as op
from schedule_forensics.web import lodestar_schedule as ls
from web.browser_chrome import chrome_kwargs

TODAY = dt.date(2026, 9, 1)
JSON_CT = ("Content-Type", "application/json")
STATIC = Path(ls.__file__).resolve().parent / "static"
#: MS Project's own field ids (PjField constants): the keys a custom field travels by.
TEXT1, TEXT2, TEXT3, TEXT4 = 188743731, 188743734, 188743737, 188743740
FLAG1, FLAG2, FLAG3 = 188743752, 188743753, 188743754
LANE, PHASE, AREA, PICKER, FLAG, WIDER, NOBODY = (
    f"ext:{n}" for n in (TEXT1, TEXT2, TEXT3, TEXT4, FLAG1, FLAG2, FLAG3)
)
#: What never leaves the page: a picker's label, a left-out task's name. And what is nowhere at
#: all: the schedule's Title (task 0's name, as the converter writes it) and an unflagged task's.
PICKER_ALIAS, LEFT_NAME = "ZQXPICKERQZX", "ZQXLEFTOUTQZX"
TITLE, UNFLAGGED = "ZQXTITLEQZX", "ZQXUNFLAGGEDQZX"
#: An alias with the five marks markup is made of: no element and no attribute may come of it.
MARKS = 'Area & "Team" <b>\'s'

# --- the words, typed (the oracle) --------------------------------------------------------------

SEVENTH = "At most 6 Excel columns can be added at once; 7 were chosen."  # 2.7 item 10 words
TABLE_FIELD = (
    "Unique ID, Name, Start and Finish are in every table already: they cannot be added as "
    "extra fields."
)
TYPE_A_UID = "Type the task's Unique ID — a whole number such as 152. Nothing changed."
NO_FIELD_NAMED = "Say which field to change. Nothing changed."
EXCEL_PAGE_LINE = {
    "timeline": "Load a .mpp to choose its swimlane field, its include flag and extra fields.",
    "compare": (
        "Load a .mpp to choose its swimlane field, its include flag and extra fields — and, "
        "with a .mpp in both slots, to see driving slack."
    ),
}
EXCEL_SLOT_LINE = (
    "This is an Excel list: it has no fields to choose. Load a .mpp here to choose a swimlane "
    "field, an include flag and extra fields."
)
SIX_SHOWN = "Six Excel columns are added — remove one to add another."  # 2.7 item 10
NEEDS_FILE = (
    "To change these fields or see the left-out names, drop the schedule's file here again."
)
PICK_A_TARGET = "Set a target to show driving slack."
MIXED_LINE = "Driving slack needs a schedule in both slots — PRIOR holds an Excel list."
WAITS_CURRENT = (
    "Choose the CURRENT schedule's swimlane field and include flag to compare it with PRIOR."
)
WAITS_PRIOR = (
    "Choose the PRIOR schedule's swimlane field and include flag to compare it with CURRENT."
)
REFUSALS = {
    "unknown": "Unique ID 7 is not a task of the CURRENT schedule.",
    "summary": (
        "In the CURRENT schedule Unique ID 7 is a summary task; driving slack is measured to a "
        "task or a milestone, not to a summary."
    ),
    "inactive": (
        "In the CURRENT schedule Unique ID 7 is an inactive task; it is not part of the "
        "schedule's logic."
    ),
    "date": (
        "Driving slack to Unique ID 7 cannot be shown for the CURRENT schedule: a task carries "
        "a date in the last half minute of the year 9999, past which working time cannot be "
        "counted."
    ),
    "undated": (
        "Driving slack to Unique ID 7 cannot be shown for the CURRENT schedule: a task on its "
        "path carries no stored start or finish, and this program does not calculate a date "
        "the file leaves out."
    ),
    "lag": (
        "Driving slack to Unique ID 7 cannot be shown for the CURRENT schedule: a lag on its "
        "path is in a percent, an elapsed or an unrecognised format, which this program does "
        "not convert to working time."
    ),
    "cycle": (
        "Driving slack to Unique ID 7 cannot be shown for the CURRENT schedule: the logic on "
        "its path loops back on itself."
    ),
    "unsolved": (
        "Driving slack to Unique ID 7 cannot be shown for the CURRENT schedule: a task that is "
        "not on its path carries no stored start or finish, and the dates the file leaves out "
        "cannot be calculated."
    ),
}

# --- the schedules (2026-03-02 is a Monday; 08-12 and 13-17 on weekdays) ------------------------

NS = 'xmlns="http://schemas.microsoft.com/project"'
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


def _on(day: int) -> tuple[str, str]:
    return f"2026-03-{day:02d}T08:00:00", f"2026-03-{day:02d}T17:00:00"


MON, TUE, WED, THU, FRI = (_on(d) for d in range(2, 7))


def _ext(field_id: int, stored: str) -> str:
    return (
        f"<ExtendedAttribute><FieldID>{field_id}</FieldID><Value>{stored}</Value>"
        "</ExtendedAttribute>"
    )


def _link(pred: int) -> str:
    return (
        f"<PredecessorLink><PredecessorUID>{pred}</PredecessorUID><Type>1</Type>"
        "<LinkLag>0</LinkLag><LagFormat>7</LagFormat></PredecessorLink>"
    )


def _task(
    uid: int, name: str, when: tuple[str, str], lane: str, *more: str, flagged: bool = True
) -> str:
    parts = [
        f"<UID>{uid}</UID><Name>{name}</Name><WBS>1.{uid}</WBS><Start>{when[0]}</Start>"
        f"<Finish>{when[1]}</Finish><ActualStart>{when[0]}</ActualStart>"
        "<PercentComplete>50</PercentComplete>"
    ]
    if uid == 0:
        parts.append("<Summary>1</Summary>")
    if lane:
        parts.append(_ext(TEXT1, lane))
    parts += [_ext(TEXT2, f"Phase {uid}"), _ext(TEXT3, "North"), _ext(TEXT4, "Kept")]
    parts += [_ext(FLAG1, "1" if flagged else "0"), _ext(FLAG2, "1")]
    return f"<Task>{''.join(parts)}{''.join(more)}</Task>"


def plan(*, slipped: bool = False) -> bytes:
    """A small project: 1 → 2 → 3 → 4 and 1 → 5 → 4, Finish-to-Start. Flag1 marks every task but
    7, whose name is a sentinel that may reach NO page. Task 5 has no swimlane value —
    ``select()`` leaves it out — and a sentinel name the PAGE alone may show; task 0, the project
    summary, is named the Title, as the converter writes it. Text3's alias is the five marks;
    Text4's, which no test chooses, a sentinel no export may carry; Flag3 is defined and set on
    no task. ``slipped`` moves 2 a day."""
    defs = [
        (TEXT1, "Text1", "Swimlane"),
        (TEXT2, "Text2", "Phase"),
        (TEXT3, "Text3", html.escape(MARKS, quote=False)),
        (TEXT4, "Text4", PICKER_ALIAS),
        (FLAG1, "Flag1", "One Pager"),
        (FLAG2, "Flag2", "Wider"),
        (FLAG3, "Flag3", "Nobody"),
    ]
    head = "".join(
        f"<ExtendedAttribute><FieldID>{fid}</FieldID><FieldName>{raw}</FieldName>"
        f"<Alias>{alias}</Alias></ExtendedAttribute>"
        for fid, raw, alias in defs
    )
    tasks = [
        _task(0, TITLE, (MON[0], FRI[1]), "Program"),
        _task(1, "Design", MON, "Engineering"),
        _task(2, "Build", WED if slipped else TUE, "Engineering", _link(1)),
        _task(3, "Test", THU, "Verification", _link(2)),
        _task(4, "Ship", FRI, "Verification", _link(3), _link(5)),
        _task(5, LEFT_NAME, WED, "", _link(1)),
        _task(7, UNFLAGGED, TUE, "Engineering", flagged=False),
    ]
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {NS}><Name>{TITLE}</Name>'
        f"<Title>{TITLE}</Title><StartDate>{MON[0]}</StartDate><CalendarUID>1</CalendarUID>"
        f"<ExtendedAttributes>{head}</ExtendedAttributes><Calendars>{_CALENDAR}</Calendars>"
        f"<Tasks>{''.join(tasks)}</Tasks></Project>"
    ).encode()


PRIOR_XML, CURRENT_XML = plan(), plan(slipped=True)
LIST_ROWS: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Engineering", "Design", "3/2/2026", "3/2/2026", ""),
    ("Verification", "Test", "3/5/2026", "3/5/2026", ""),
)
#: Each page's path, its card ids by slot and its form routes.
PATH = {"timeline": "/onepager", "compare": "/onepager-compare"}
CARD = {"list": "lsFields", "prior": "lsFieldsPrior", "current": "lsFieldsCurrent"}

# --- the page as a browser with scripting off reads it ------------------------------------------


@dataclass
class Form:
    """One ``<form>``: where it posts, the fields a browser would send for it as it stands (in
    document order), what each ``<select>`` offers, and the names its submit buttons read by."""

    action: str
    attrs: dict[str, str]
    fields: list[tuple[str, str]] = field(default_factory=list)
    offers: dict[str, list[tuple[str, str]]] = field(default_factory=dict)
    buttons: list[str] = field(default_factory=list)
    options: set[str] = field(default_factory=set)

    def body(self, **chosen: str) -> dict[str, str]:
        """What pressing the form's button posts, with ``chosen`` typed or picked first. A
        picked value must be one the control offers."""
        sent = dict(self.fields)
        assert len(sent) == len(self.fields), ("a field is named twice", self.fields)
        for name, value in chosen.items():
            assert name in sent, (name, self.fields)
            if name in self.offers:
                assert value in {v for v, _label in self.offers[name]}, (name, value)
            sent[name] = value
        return sent


class _Reader(HTMLParser):
    """Every form of a page. Refuses what a no-script browser and this reader would disagree
    on: a checkbox, a form inside a form, a control tied to a form by ``form=`` — and, in a
    schedule's own forms, a button that carries a name."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.forms: list[Form] = []
        self._form: Form | None = None
        self._select: tuple[str, list[tuple[str, str, bool]]] | None = None
        self._option: list[Any] | None = None
        self._button: list[str] | None = None
        self.ids: list[str] = []
        self.elements: list[tuple[str, dict[str, str]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: (v or "") for k, v in attrs}
        self.elements.append((tag, a))
        if "id" in a:
            self.ids.append(a["id"])
        assert "form" not in a or tag == "form", ("a control uses form=", tag, a)
        if tag == "form":
            assert self._form is None, ("a form inside a form", a)
            self._form = Form(a.get("action", ""), a)
            self.forms.append(self._form)
            return
        if self._form is None:
            return
        if tag == "input":
            kind = a.get("type", "text")
            if kind == "radio":  # today's link picker: one checked radio is one field
                if "checked" in a and a.get("name"):
                    self._form.fields.append((a["name"], a.get("value", "on")))
                return
            assert kind != "checkbox", ("a checkbox", a)
            if kind not in ("file", "submit", "button") and a.get("name"):
                self._form.fields.append((a["name"], a.get("value", "")))
        elif tag == "select":
            self._select = (a.get("name", ""), [])
        elif tag == "option" and self._select is not None:
            self._option = [a.get("value"), "", "selected" in a]
        elif tag == "button":
            if self._form.action.rsplit("/", 1)[-1] in ("mapping", "target", "slack"):
                # a schedule's own forms: ONE nameless button (it must not ride on the script's
                # submitter); the older forms' named buttons are theirs
                assert not a.get("name"), ("a button that carries a name", a)
            self._button = [a.get("aria-label", "")]
            self._form.options.add(a.get("data-ls-option", ""))
        if tag in ("select", "input") and a.get("data-ls-option"):
            self._form.options.add(a["data-ls-option"])

    def handle_data(self, data: str) -> None:
        if self._option is not None:
            self._option[1] += data
        if self._button is not None:
            self._button.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "option" and self._option is not None and self._select is not None:
            value, label, selected = self._option
            self._select[1].append((label if value is None else value, label.strip(), selected))
            self._option = None
        elif tag == "select" and self._select is not None and self._form is not None:
            name, options = self._select
            assert options, ("a select with no option", name)
            picked = next((v for v, _l, sel in options if sel), options[0][0])
            self._form.fields.append((name, picked))
            self._form.offers[name] = [(v, label) for v, label, _sel in options]
            self._select = None
        elif tag == "button" and self._button is not None and self._form is not None:
            aria, *text = self._button
            self._form.buttons.append(aria or " ".join("".join(text).split()))
            self._button = None
        elif tag == "form":
            self._form = None


@dataclass
class Page:
    text: str
    reader: _Reader

    def forms(self, action: str, option: str = "") -> list[Form]:
        return [
            f
            for f in self.reader.forms
            if f.action == action and (not option or option in f.options)
        ]

    def one(self, action: str, option: str = "", **having: str) -> Form:
        got = [
            f
            for f in self.forms(action, option)
            if all(dict(f.fields).get(k) == v for k, v in having.items())
        ]
        assert len(got) == 1, (action, option, having, [(f.action, f.fields) for f in got])
        return got[0]

    def plain(self) -> list[tuple[str, str]]:
        """``(what it stands for, its text)`` of every plain line (ruling 15's)."""
        return [
            (m.group(1), _text(m.group(2)))
            for m in re.finditer(
                r'<div class=ls-plain data-ls-stands-for="([^"]*)">(.*?)</div>', self.text, re.S
            )
        ]

    def block(self, ident: str, tag: str) -> str:
        """The text of the element ``<tag … id=ident …>``, ``""`` when the page has none."""
        m = re.search(rf"<{tag}\b[^>]*\bid={ident}\b", self.text)
        if m is None:
            return ""
        depth = 0
        for step in re.finditer(rf"<(/?){tag}\b", self.text[m.start() :]):
            depth += -1 if step.group(1) else 1
            if not depth:
                return self.text[m.start() : m.start() + step.end()]
        raise AssertionError(f"<{tag} id={ident}> is not closed")


def _text(markup: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", markup)).split())


# --- the live server ------------------------------------------------------------------------------


@dataclass
class Live:
    server: LodestarServer
    state: LodestarState
    thread: threading.Thread

    @property
    def port(self) -> int:
        return int(self.server.server_port)

    def page(self, page: str) -> Page:
        got = request(self.port, "GET", PATH[page])
        assert got.status == 200, got.status
        assert got.headers["cache-control"] == "no-store"
        reader = _Reader()
        reader.feed(got.text)
        assert len(set(reader.ids)) == len(reader.ids), sorted(
            i for i in set(reader.ids) if reader.ids.count(i) > 1
        )
        return Page(got.text, reader)

    def press(self, action: str, body: dict[str, str]) -> str:
        """A form posted as a browser with scripting off posts it; where it lands."""
        got = form(self.port, action, body)
        assert got.status == 303, (action, got.status, got.text[:200])
        assert got.headers["cache-control"] == "no-store"
        return got.headers["location"]

    def log(self) -> list[str]:
        return [step.label for step in self.state.history.past]

    def docs(self) -> tuple[op.OnePagerDoc | None, op.OnePagerDoc | None]:
        return self.state.onepager_prior, self.state.onepager_current

    def api(self, page: str) -> dict[str, Any]:
        got = request(self.port, "GET", f"/api/state?page={page}")
        assert got.status == 200, got.status
        return dict(json.loads(got.body))


@pytest.fixture
def live() -> Iterator[Live]:
    st = LodestarState(onepager_today=None)
    srv = LodestarServer(0, st, TODAY)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield Live(srv, st, thread)
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def _drop(live: Live, name: str, data: bytes, slot: str = "") -> None:
    route = "/onepager-compare/upload" if slot else "/onepager/upload"
    body, ctype = multipart({"slot": slot} if slot else {}, name, data)
    got = request(live.port, "POST", route, body=body, headers=[("Content-Type", ctype)])
    assert got.status == 303, (name, got.status, got.text[:200])


def _route(slot: str, action: str = "mapping") -> str:
    return f"{'/onepager' if slot == 'list' else '/onepager-compare'}/{action}"


def _page_of(slot: str) -> str:
    return "timeline" if slot == "list" else "compare"


def _choose(live: Live, slot: str, lane: str = LANE, include: str = FLAG) -> str:
    """The card's fields form, its two selects picked, pressed. Where it lands."""
    fields = live.page(_page_of(slot)).one(_route(slot), "lane", slot=slot)
    return live.press(_route(slot), fields.body(lane=lane, include=include))


def _mapped_pair(live: Live) -> None:
    _drop(live, "March.xml", PRIOR_XML, "prior")
    _drop(live, "April.xml", CURRENT_XML, "current")
    _choose(live, "prior")
    _choose(live, "current")


def _slack(live: Live) -> tuple[int | None, bool, bool]:
    states = {
        (d.slack.target, d.slack.show_slack, d.slack.show_change)
        for d in live.docs()
        if d is not None and d.slack is not None
    }
    assert len(states) == 1, states
    return next(iter(states))


def _export(live: Live, fmt: str, stem: str) -> bytes:
    got = request(live.port, "GET", f"/export/{fmt}/{stem}")
    assert got.status == 200 and got.body[:2] in (b"PK", b"%P"), (fmt, got.status, got.body[:200])
    return got.body


def _carried(data: bytes) -> bytes:
    """Every byte an export carries that a reader could find: the file, each zip member inflated,
    each PDF stream inflated."""
    found = [data]
    if data[:2] == b"PK":
        with zipfile.ZipFile(BytesIO(data)) as z:
            found += [z.read(name) for name in z.namelist()]
    for stream in re.findall(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        try:
            found.append(zlib.decompress(stream))
        except zlib.error:
            found.append(stream)
    return b"\n".join(found)


def _leaks(data: bytes, *words: str) -> list[str]:
    """The sentinels ``data`` carries in any form a writer could use: UTF-8, UTF-16 either way,
    and hex (a PDF's text strings)."""
    text = _carried(data)
    out = []
    for word in words:
        forms = [word.encode(), word.encode("utf-16-be"), word.encode("utf-16-le")]
        forms += [f.hex().encode() for f in forms[:2]] + [
            f.hex().upper().encode() for f in forms[:2]
        ]
        if any(f in text for f in forms):
            out.append(word)
    return out


def _nowhere(live: Live, *words: str) -> None:
    """None of ``words`` on either page nor in either page's state."""
    for page in ("timeline", "compare"):
        seen = live.page(page).text + json.dumps(live.api(page), ensure_ascii=False)
        assert [w for w in words if w in seen] == [], page


# --- the card: an unmapped schedule's fields, chosen by form ------------------------------------


@pytest.mark.parametrize("slot", ["list", "prior", "current"])
def test_an_unmapped_schedule_shows_its_card_and_the_card_draws_the_slide_by_form(
    live: Live, slot: str
) -> None:
    """Every real upload lands unmapped. Its slot then shows a card — a sibling of the upload
    form, under the id a form post lands on — whose ONE fields form offers Text1-Text30 for the
    swimlane and Flag1-Flag20 for the include flag, alias first; pressed, it draws the tasks,
    lands back on the card, is ONE step of the log and one undo takes it back. Red before the
    card existed: the page had no form that posts to ``mapping``, and the route was a 404."""
    page = _page_of(slot)
    if slot == "list":
        _drop(live, "March.xml", PRIOR_XML)
    else:
        _drop(live, "March.xml", PRIOR_XML, "prior")
        _drop(live, "April.xml", CURRENT_XML, "current")
    card = live.page(page).block(CARD[slot], "details")
    assert card.startswith("<details open"), card[:80]
    # not a drop zone in this cut: the script hands a zone to FormData as a form (it is unchanged)
    assert "data-ls-drop" not in card[: card.index(">")]
    got = live.page(page)
    main = got.text[got.text.index("<main") : got.text.index("</main>")]
    assert f'href="#{CARD[slot]}"' in main, "the waiting page points at the card"
    assert "Load the example" not in main and "Download the template" not in main
    fields = got.one(_route(slot), "lane", slot=slot)
    assert fields.offers["lane"][0] == ("", "Choose the swimlane field…")
    assert [label for _v, label in fields.offers["lane"][1:]] == [
        "Swimlane (Text1)",
        "Phase (Text2)",
        f"{MARKS} (Text3)",
        f"{PICKER_ALIAS} (Text4)",
    ]
    assert fields.offers["include"] == [
        ("", "Choose the include flag…"),
        (FLAG, "One Pager (Flag1)"),
        (WIDER, "Wider (Flag2)"),
        (NOBODY, "Nobody (Flag3)"),
    ]
    assert fields.body() == {"slot": slot, "lane": "", "include": ""}
    landed = _choose(live, slot)
    assert landed == f"{PATH[page]}#{CARD[slot]}"
    doc = (
        live.state.onepager
        if slot == "list"
        else dict(zip(("prior", "current"), live.docs(), strict=True))[slot]
    )
    assert doc is not None and [it.name for it in doc.items] == ["Design", "Build", "Test", "Ship"]
    label = (
        "Schedule fields changed" if slot == "list" else f"{slot.upper()} schedule fields changed"
    )
    assert live.log()[-1] == label
    again = live.page(page).one(_route(slot), "lane", slot=slot)
    assert again.body() == {"slot": slot, "lane": LANE, "include": FLAG}
    assert live.press("/undo", {"next": PATH[page]}) == PATH[page]
    back = (
        live.state.onepager
        if slot == "list"
        else dict(zip(("prior", "current"), live.docs(), strict=True))[slot]
    )
    assert back is not None and back.items == () and label not in live.log()


def test_the_counts_line_says_flagged_selected_and_left_out_and_the_page_names_who(
    live: Live,
) -> None:
    """ONE counts line a card — flagged, selected, left out — and under it the tasks left out, BY
    NAME with the reason: page only. Task 0, the project summary, is shown by its reason: never
    "(no name)", never its name (the schedule's Title, which is nowhere). Nothing of it leaves:
    the three exports and the log carry no left-out name and no picker's label. Red before the
    card existed (no counts line, no name on any page)."""
    _drop(live, "March.xml", PRIOR_XML)
    _choose(live, "list")
    page = live.page("timeline")
    card = _text(page.block("lsFields", "details"))
    assert "6 flagged: 4 selected in 2 swimlanes, 2 left out" in card, card
    assert f"Unique ID 5 — {LEFT_NAME} — no swimlane value" in card
    assert "Unique ID 0 — the project summary task" in card
    assert "(no name)" not in card
    _nowhere(live, TITLE, UNFLAGGED)
    for fmt in ("pptx", "pdf", "xlsx"):
        assert _leaks(_export(live, fmt, "onepager"), LEFT_NAME, PICKER_ALIAS, TITLE) == [], fmt
    assert LEFT_NAME not in json.dumps(live.log()) and PICKER_ALIAS not in json.dumps(live.log())


def test_a_task_left_out_for_two_reasons_is_counted_once(live: Live) -> None:
    """The counts are of TASKS: a flagged task left out for two reasons — no swimlane value AND
    inactive — is ONE task left out, on one line that gives both reasons. Seen red under a
    ``counts()`` that counts the document's (task, reason) pairs: "7 flagged … 3 left out"
    (the independent verifier's surviving mutant M11, 2026-12-05)."""
    twice = PRIOR_XML.decode().replace(
        f"<Name>{LEFT_NAME}</Name>", f"<Name>{LEFT_NAME}</Name><Active>0</Active>"
    )
    assert twice != PRIOR_XML.decode()
    _drop(live, "March.xml", twice.encode())
    _choose(live, "list")
    card = _text(live.page("timeline").block("lsFields", "details"))
    assert "6 flagged: 4 selected in 2 swimlanes, 2 left out" in card, card
    assert card.count(f"Unique ID 5 — {LEFT_NAME} — ") == 1, card
    assert f"Unique ID 5 — {LEFT_NAME} — no swimlane value; inactive" in card, card


def test_an_extra_field_is_added_and_removed_by_its_own_form_and_keeps_the_others(
    live: Live,
) -> None:
    """ "Add a field" posts ``slot`` and ``add`` alone, each chosen field's remove ``slot`` and
    ``remove`` alone — and the action KEEPS what a body does not name: the swimlane, the flag
    and the other extras, in their order. A key that holds a space or a percent sign travels
    whole. Each is one undoable step. Red before: a body with one field emptied the rest."""
    _drop(live, "March.xml", PRIOR_XML)
    _choose(live, "list")
    for key in ("std:Actual Start", "std:% Complete", PHASE):
        add = live.page("timeline").one("/onepager/mapping", "add")
        assert set(add.body()) == {"slot", "add"}
        assert live.press("/onepager/mapping", add.body(add=key)) == "/onepager#lsFields"
    doc = live.state.onepager
    assert doc is not None and doc.mapping is not None
    assert doc.mapping == ls.FieldMapping(LANE, FLAG, ("std:Actual Start", "std:% Complete", PHASE))
    assert len(doc.items) == 4
    page = live.page("timeline")
    removes = page.forms("/onepager/mapping", "remove")
    assert [f.body() for f in removes] == [
        {"slot": "list", "remove": key} for key in ("std:Actual Start", "std:% Complete", PHASE)
    ]
    assert [f.buttons for f in removes] == [
        ["Remove Actual Start"],
        ["Remove % Complete"],
        ["Remove Phase (Text2)"],
    ]
    # what is chosen is offered no more; nor what every table shows, the swimlane or the flag
    offered = {v for v, _label in page.one("/onepager/mapping", "add").offers["add"]}
    assert offered.isdisjoint(
        {"std:Actual Start", "std:% Complete", PHASE, LANE, FLAG, "std:Unique ID", "std:Name"}
        | {"std:Start", "std:Finish"}
    )
    assert {AREA, PICKER, WIDER, "std:WBS"} <= offered
    live.press("/onepager/mapping", removes[1].body())
    doc = live.state.onepager
    assert doc is not None and doc.mapping == ls.FieldMapping(
        LANE, FLAG, ("std:Actual Start", PHASE)
    )
    # each body changed ONE part: the log names its kind, never the field (A10)
    assert live.log()[-4:] == ["A field added"] * 3 + ["A field removed"]
    live.press("/undo", {"next": "/onepager"})
    doc = live.state.onepager
    assert doc is not None and doc.mapping is not None and len(doc.mapping.extras) == 3
    # a hand-made body that names the swimlane alone keeps the flag and the extras too
    live.press("/onepager/mapping", {"slot": "list", "lane": PHASE})
    doc = live.state.onepager
    assert doc is not None and doc.mapping == ls.FieldMapping(
        PHASE, FLAG, ("std:Actual Start", "std:% Complete", PHASE)
    )


def test_a_seventh_field_is_refused_by_name_and_at_six_the_page_offers_no_add(live: Live) -> None:
    """Six extras at most (G7): with six chosen the add form is gone and ONE line says why; a
    seventh asked for by hand is refused by name, changing and logging nothing."""
    _drop(live, "March.xml", PRIOR_XML)
    _choose(live, "list")
    for key in (PHASE, AREA, PICKER, WIDER, "std:WBS", "std:% Complete"):
        live.press("/onepager/mapping", {"slot": "list", "add": key})
    page = live.page("timeline")
    assert page.forms("/onepager/mapping", "add") == []
    assert ("add", SIX_SHOWN) in page.plain()
    steps = live.log()
    live.press("/onepager/mapping", {"slot": "list", "add": "std:Actual Start"})
    assert live.log() == steps
    assert SEVENTH in _text(live.page("timeline").text)
    doc = live.state.onepager
    assert doc is not None and doc.mapping is not None and len(doc.mapping.extras) == 6


@pytest.mark.parametrize("key", ["std:Unique ID", "std:Name", "std:Start", "std:Finish"])
def test_the_four_fields_every_table_shows_are_refused_as_extras(live: Live, key: str) -> None:
    """Unique ID, Name, Start and Finish head every table already: as an extra each is refused by
    name — through ``add`` and through a whole mapping — and nothing changes. Red before: each
    was accepted and doubled a heading."""
    _drop(live, "March.xml", PRIOR_XML)
    _choose(live, "list")
    steps = live.log()
    for body in ({"add": key}, {"lane": LANE, "include": FLAG, "extra1": key}):
        live.press("/onepager/mapping", {"slot": "list", **body})
        assert TABLE_FIELD in _text(live.page("timeline").text), body
    doc = live.state.onepager
    assert live.log() == steps and doc is not None and doc.mapping == ls.FieldMapping(LANE, FLAG)


def test_a_mapping_body_that_names_no_field_or_misuses_add_and_remove_is_refused(
    live: Live,
) -> None:
    """Refused by name, nothing changed, nothing logged: a body with no field; ``add`` of a
    field already chosen or of one the file lacks; ``remove`` of one not chosen; ``add`` beside
    a whole list of extras."""
    _drop(live, "March.xml", PRIOR_XML)
    _choose(live, "list")
    live.press("/onepager/mapping", {"slot": "list", "add": PHASE})
    steps = live.log()
    cases = [
        ({}, NO_FIELD_NAMED),
        ({"add": PHASE}, "An extra field was chosen twice; each is shown once."),
        ({"add": "ext:1"}, "1 of the extra fields chosen is not a field of this schedule."),
        ({"remove": AREA}, "The field to remove is not one of the fields shown. Nothing changed."),
        (
            {"add": AREA, "extra1": PHASE},
            "Send the whole list of extra fields, or add or remove one — not both. "
            "Nothing changed.",
        ),
    ]
    for body, said in cases:
        live.press("/onepager/mapping", {"slot": "list", **body})
        assert said in _text(live.page("timeline").text), body
    doc = live.state.onepager
    assert live.log() == steps
    assert doc is not None and doc.mapping == ls.FieldMapping(LANE, FLAG, (PHASE,))


def test_a_value_in_force_outside_the_offer_is_shown_and_survives_the_fields_form(
    live: Live,
) -> None:
    """The action is wider than the offer: a hand-made request may hold a swimlane field that is
    no Text field (here one whose key holds a space). The select then ends with that one key,
    marked, and selected — a select with no matching option would post its first, and empty a
    field the analyst never touched. Changing the flag by the form keeps it."""
    _drop(live, "March.xml", PRIOR_XML)
    live.press("/onepager/mapping", {"slot": "list", "lane": "std:Actual Start", "include": FLAG})
    fields = live.page("timeline").one("/onepager/mapping", "lane")
    assert fields.offers["lane"][-1] == ("std:Actual Start", "Actual Start — not offered here")
    assert fields.body() == {"slot": "list", "lane": "std:Actual Start", "include": FLAG}
    live.press("/onepager/mapping", fields.body(include=WIDER))
    doc = live.state.onepager
    assert doc is not None and doc.mapping == ls.FieldMapping("std:Actual Start", WIDER)


def test_a_label_makes_no_element_and_no_attribute(live: Live) -> None:
    """A field's alias is the file's text: with the five marks in it — in an option, in a
    ``title``, in a chosen field's remove button — the page gains no element (no ``<b>`` of the
    alias's) and every attribute still parses whole (the reader reads the keys back)."""
    _drop(live, "March.xml", PRIOR_XML)
    _choose(live, "list", lane=AREA)
    live.press("/onepager/mapping", {"slot": "list", "add": AREA})
    page = live.page("timeline")
    card = page.block("lsFields", "details")
    assert "<b>'s" not in card and html.escape(MARKS, quote=True) in card
    (remove,) = page.forms("/onepager/mapping", "remove")
    assert remove.body() == {"slot": "list", "remove": AREA}
    assert remove.buttons == [f"Remove {MARKS} (Text3)"]
    titles = [a.get("title", "") for tag, a in page.reader.elements if tag in ("select", "option")]
    assert f"{MARKS} (Text3)" in titles


def test_a_schedule_that_is_not_held_says_it_needs_the_file_again(live: Live) -> None:
    """After a restore the document holds its fields' keys, its counts and its left-out tasks by
    Unique ID and reason — and no schedule: the card offers no select, no add and no remove,
    says what it still knows as text, and ONE line asks for the file again. No name is shown."""
    _drop(live, "March.xml", PRIOR_XML)
    _choose(live, "list")
    live.press("/onepager/mapping", {"slot": "list", "add": PHASE})
    deck = _export(live, "pptx", "onepager")
    live.press("/onepager/clear", {})
    body, ctype = multipart({}, "export.pptx", deck)
    got = request(
        live.port, "POST", "/onepager/restore/upload", body=body, headers=[("Content-Type", ctype)]
    )
    assert got.status == 303, got.text[:200]
    doc = live.state.onepager
    assert doc is not None and doc.schedule is None and len(doc.items) == 4
    page = live.page("timeline")
    assert page.forms("/onepager/mapping") == []
    card = _text(page.block("lsFields", "details"))
    assert "6 flagged: 4 selected in 2 swimlanes, 2 left out" in card
    assert "Unique ID 5 — no swimlane value" in card and LEFT_NAME not in page.text
    assert "Unique ID 0 — the project summary task" in card
    assert "Phase (Text2)" in card
    assert ("lane include add remove", NEEDS_FILE) in page.plain()


# --- ruling 15: hidden, with one plain line -----------------------------------------------------


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_page_of_excel_lists_shows_no_card_no_section_and_one_line(live: Live, page: str) -> None:
    """An Excel list has no fields to choose and no driving slack: the page shows no card and no
    driving-slack section — ONE plain line says what loading a .mpp would add — and the line is
    the page's alone: no export carries it."""
    data = twin_xlsx(list(LIST_ROWS))
    if page == "timeline":
        _drop(live, "list.xlsx", data)
        stems = ["onepager"]
    else:
        _drop(live, "prior.xlsx", data, "prior")
        _drop(live, "current.xlsx", data, "current")
        stems = ["onepager-compare"]
    got = live.page(page)
    assert "ls-sched" not in got.text and "id=lsSlack" not in got.text
    assert [text for _for, text in got.plain()] == [EXCEL_PAGE_LINE[page]]
    assert got.forms(f"{PATH[page]}/mapping") == [] and got.forms("/onepager-compare/target") == []
    for stem in stems:
        for fmt in ("pptx", "pdf", "xlsx"):
            assert _leaks(_export(live, fmt, stem), "Load a .mpp") == [], fmt


def test_an_empty_page_says_nothing_new(live: Live) -> None:
    for page in ("timeline", "compare"):
        got = live.page(page)
        assert got.plain() == [] and "ls-sched" not in got.text and "id=lsSlack" not in got.text


def test_a_mixed_pair_hides_what_it_cannot_do_and_still_offers_the_way_out(live: Live) -> None:
    """A target and a switch set on two schedules; then an Excel list is loaded over PRIOR. The
    remaining schedule document still HOLDS the state (G39), so: the controls that SET a target
    or turn a switch ON are hidden and ONE line stands in their place; the Excel slot has no
    card and one line of its own; "Clear the target" and the switch's "Hide" stay — and both
    work. Red before: nothing on the page could clear either, and OFF was refused there."""
    _mapped_pair(live)
    live.press("/onepager-compare/target", {"target": "4"})
    live.press("/onepager-compare/slack", {"show": "on"})
    assert _slack(live) == (4, True, False)
    _drop(live, "prior.xlsx", twin_xlsx(list(LIST_ROWS)), "prior")
    page = live.page("compare")
    assert page.forms("/onepager-compare/target", "target-set") == []
    assert page.forms("/onepager-compare/slack", "show-on") == []
    assert page.forms("/onepager-compare/slack", "change-on") == []
    plain = page.plain()
    assert ("target-set show-on change-on", MIXED_LINE) in plain
    assert ("lane include add remove", EXCEL_SLOT_LINE) in plain
    assert page.block("lsFieldsPrior", "details") == ""
    assert page.block("lsFieldsCurrent", "details") != ""
    section = _text(page.block("lsSlack", "section"))
    assert "The target is still Unique ID 4." in section
    # turning a switch ON by hand is still refused by name: the backstop
    steps = live.log()
    live.press("/onepager-compare/slack", {"change": "on"})
    assert live.log() == steps and _slack(live) == (4, True, False)
    hide = live.page("compare").one("/onepager-compare/slack", "show-off")
    assert hide.buttons == ["Hide driving slack"] and hide.body() == {"show": "off"}
    assert live.press("/onepager-compare/slack", hide.body()) == "/onepager-compare#lsSlack"
    assert _slack(live) == (4, False, False)
    clear = live.page("compare").one("/onepager-compare/target", "target-clear")
    assert clear.buttons == ["Clear the target"] and clear.body() == {"action": "clear"}
    live.press("/onepager-compare/target", clear.body())
    assert _slack(live) == (None, False, False)
    assert live.log()[-2:] == ["Driving slack hidden", "Driving-slack target cleared"]


# --- the driving-slack section --------------------------------------------------------------------


def test_a_typed_target_is_named_on_the_page_and_a_name_that_is_not_drawn_never_leaves(
    live: Live,
) -> None:
    """The target is a TYPED Unique ID — the section then names that ONE task. A drawn target is
    named as the slide names it; a target that is not drawn (task 5, left out) is named on the
    PAGE alone: in no export and no log label (G49); task 0 is "Unique ID 0", its name — the
    Title — nowhere. And no page ever lists the schedule's tasks: an unflagged task's name is on
    none (R-L1 (2))."""
    _mapped_pair(live)
    page = live.page("compare")
    assert page.block("lsSlack", "section") != ""
    # the TYPED box — one of the two forms that set a target (the picker is the other: P2)
    box = page.one("/onepager-compare/target", "target-set", target="")
    assert box.body() == {"target": ""} and box.buttons == ["Set target"]
    (typed,) = [
        a for tag, a in page.reader.elements if tag == "input" and a.get("name") == "target"
    ]
    assert typed["type"] == "text" and "required" in typed and typed["autocomplete"] == "off"
    # MOVED BY NAME (P2, item 5): {1,10} -> {1,18}, the digits the action takes since A
    assert typed["pattern"] == r"\s*[0-9]{1,18}\s*"
    assert (
        live.press("/onepager-compare/target", box.body(target="4")) == "/onepager-compare#lsSlack"
    )
    assert "Target: Unique ID 4 — Ship" in _text(live.page("compare").block("lsSlack", "section"))
    live.press("/onepager-compare/target", box.body(target=" 5 "))
    assert _slack(live)[0] == 5
    section = _text(live.page("compare").block("lsSlack", "section"))
    assert f"Target: Unique ID 5 — {LEFT_NAME}" in section, section
    for fmt in ("pptx", "pdf", "xlsx"):
        assert _leaks(_export(live, fmt, "onepager-compare"), LEFT_NAME, TITLE) == [], fmt
    assert LEFT_NAME not in json.dumps(live.log())
    assert live.log()[-1] == "Driving-slack target: Unique ID 5"
    live.press("/onepager-compare/target", box.body(target="0"))
    section = _text(live.page("compare").block("lsSlack", "section"))
    assert "Target: Unique ID 0" in section and "Target: Unique ID 0 —" not in section
    _nowhere(live, TITLE, UNFLAGGED)
    # the one task typed is named; that is all: 7, unflagged, is named when it is the target
    live.press("/onepager-compare/target", box.body(target="7"))
    assert f"Target: Unique ID 7 — {UNFLAGGED}" in _text(live.page("compare").text)
    live.press("/onepager-compare/target", box.body(target="4"))
    _nowhere(live, UNFLAGGED)


def test_only_the_clear_form_clears_the_target(live: Live) -> None:
    """ "Set" and "clear" once posted the same bytes, parted by the browser's ``required`` alone.
    Now only ``action=clear`` clears: the set form posted with its box empty — or with no box —
    is refused by name and the target stands; a value that is no Unique ID likewise; the clear
    form clears, in one undoable step. Red before: an empty ``target`` cleared."""
    _mapped_pair(live)
    live.press("/onepager-compare/target", {"target": "4"})
    steps = live.log()
    for body in ({"target": ""}, {}, {"target": "   "}):
        live.press("/onepager-compare/target", body)
        assert TYPE_A_UID in _text(live.page("compare").text), body
        assert _slack(live)[0] == 4 and live.log() == steps
    clear = live.page("compare").one("/onepager-compare/target", "target-clear")
    live.press("/onepager-compare/target", clear.body())
    assert _slack(live)[0] is None and live.log()[-1] == "Driving-slack target cleared"
    assert live.page("compare").forms("/onepager-compare/target", "target-clear") == []
    live.press("/undo", {"next": "/onepager-compare"})
    assert _slack(live)[0] == 4


def test_each_switch_has_its_own_on_and_its_own_off_and_says_what_it_acts_on(live: Live) -> None:
    """Each switch is its state in words and ONE form: a hidden field and one nameless button
    whose own words say what it acts on — never a checkbox. ON then OFF, each by the form the
    page shows, each one step of the log that one undo takes back."""
    _mapped_pair(live)
    live.press("/onepager-compare/target", {"target": "4"})
    names = []
    for switch, word, on, off in (
        ("show", "Driving slack", "Driving slack shown", "Driving slack hidden"),
        ("change", "Change from PRIOR", "Change from PRIOR shown", "Change from PRIOR hidden"),
    ):
        index = ("show", "change").index(switch)
        page = live.page("compare")
        assert f"{word}: hidden" in _text(page.block("lsSlack", "section"))
        assert page.forms("/onepager-compare/slack", f"{switch}-off") == []
        turn_on = page.one("/onepager-compare/slack", f"{switch}-on")
        assert turn_on.body() == {switch: "on"}
        assert live.press("/onepager-compare/slack", turn_on.body()) == "/onepager-compare#lsSlack"
        assert _slack(live)[1 + index] is True and live.log()[-1] == on
        page = live.page("compare")
        assert f"{word}: shown" in _text(page.block("lsSlack", "section"))
        assert page.forms("/onepager-compare/slack", f"{switch}-on") == []
        turn_off = page.one("/onepager-compare/slack", f"{switch}-off")
        assert turn_off.body() == {switch: "off"}
        live.press("/onepager-compare/slack", turn_off.body())
        assert _slack(live)[1 + index] is False and live.log()[-1] == off
        live.press("/undo", {"next": "/onepager-compare"})
        assert _slack(live)[1 + index] is True
        live.press("/undo", {"next": "/onepager-compare"})
        assert _slack(live)[1 + index] is False
        names += turn_on.buttons + turn_off.buttons
    assert names == [
        "Show driving slack",
        "Hide driving slack",
        "Show the change from PRIOR",
        "Hide the change from PRIOR",
    ]


def test_with_no_target_no_switch_can_be_turned_on_and_a_switch_left_on_can_be_turned_off(
    live: Live,
) -> None:
    """With no target there is nothing to show: no "Show" button, and ONE line says to set a
    target. A switch that is ON when the target is cleared keeps its "Hide" — a state no control
    could empty is the trap G39's amendment names."""
    _mapped_pair(live)
    page = live.page("compare")
    assert page.forms("/onepager-compare/slack") == []
    assert ("show-on change-on", PICK_A_TARGET) in page.plain()
    live.press("/onepager-compare/target", {"target": "4"})
    live.press("/onepager-compare/slack", {"show": "on"})
    live.press("/onepager-compare/target", {"action": "clear"})
    assert _slack(live) == (None, True, False)
    page = live.page("compare")
    assert page.forms("/onepager-compare/slack", "show-on") == []
    hide = page.one("/onepager-compare/slack", "show-off")
    live.press("/onepager-compare/slack", hide.body())
    assert _slack(live) == (None, False, False)


def test_the_section_says_why_no_slack_shows(live: Live) -> None:
    """A target a file does not hold, or a summary, is still SET (a kind, not an error): the
    section says why nothing shows, per side, in a sentence."""
    _mapped_pair(live)
    live.press("/onepager-compare/target", {"target": "99"})
    section = _text(live.page("compare").block("lsSlack", "section"))
    assert "Unique ID 99 is not a task of the PRIOR schedule." in section
    assert "Unique ID 99 is not a task of the CURRENT schedule." in section
    live.press("/onepager-compare/target", {"target": "0"})
    section = _text(live.page("compare").block("lsSlack", "section"))
    assert (
        "In the CURRENT schedule Unique ID 0 is a summary task; driving slack is measured to a "
        "task or a milestone, not to a summary."
    ) in section


@pytest.mark.parametrize("kind", sorted(REFUSALS))
def test_every_refusal_kind_has_one_sentence(kind: str) -> None:
    """ONE function turns a refusal's KIND into its sentence — the target's Unique ID and the
    side its only variables — so a restored pair says what the live one said. An unknown kind
    is an error, never a guess."""
    assert ls.refusal_sentence(kind, 7, "CURRENT") == REFUSALS[kind]
    assert ls.refusal_sentence(kind, 7, "PRIOR") == REFUSALS[kind].replace("CURRENT", "PRIOR")
    with pytest.raises(ValueError):
        ls.refusal_sentence("no-such-kind", 7, "CURRENT")
    with pytest.raises(ValueError):
        ls.refusal_sentence(kind, 7, "current")


# --- the pair's gate: no comparison while a schedule waits for its fields -----------------------


@pytest.mark.parametrize("waits", ["prior", "current"])
def test_a_pair_with_fields_on_one_schedule_is_not_compared_and_the_page_says_which_slot_waits(
    live: Live, waits: str
) -> None:
    """Fields chosen on ONE schedule of a pair compared a drawn schedule with an empty one:
    "0 slipped … 4 removed", on the page and in every export — and nothing was removed. Now the
    pair is not compared while a schedule waits for its fields: the page is no slide, says which
    slot waits and points at its card; the PowerPoint and the PDF answer that sentence; the
    workbook is written with no compared item in it."""
    _drop(live, "March.xml", PRIOR_XML, "prior")
    _drop(live, "April.xml", CURRENT_XML, "current")
    _choose(live, "current" if waits == "prior" else "prior")
    state = live.api("compare")
    said = WAITS_PRIOR if waits == "prior" else WAITS_CURRENT
    assert state["kind"] == "unusable" and state["takeaway"] == said, state["takeaway"]
    page = live.page("compare")
    main = page.text[page.text.index("<main") : page.text.index("</main>")]
    assert f'href="#{CARD[waits]}"' in main
    assert "Load the example pair" not in main and "Download the template" not in main
    assert re.search(r"\d+ (?:removed|new|slipped)\b", _text(page.text)) is None
    assert state["hud"] == [] and state["layout"] is None
    for fmt in ("pptx", "pdf"):
        got = request(live.port, "GET", f"/export/{fmt}/onepager-compare")
        assert got.status == 422, (fmt, got.status)
        assert (
            f"the {waits.upper()} schedule waits for its swimlane field and include flag"
            in (json.loads(got.body)["error"])
        )
    book = _carried(_export(live, "xlsx", "onepager-compare"))
    assert b"REMOVED" not in book and b"removed" not in book
    # the other slot's fields chosen: the comparison is drawn
    _choose(live, waits)
    assert live.api("compare")["kind"] == "slide"


def test_a_schedule_beside_an_excel_list_waits_for_its_fields_too(live: Live) -> None:
    _drop(live, "prior.xlsx", twin_xlsx(list(LIST_ROWS)), "prior")
    _drop(live, "April.xml", CURRENT_XML, "current")
    state = live.api("compare")
    assert state["kind"] == "unusable" and state["takeaway"] == WAITS_CURRENT
    _choose(live, "current")
    assert live.api("compare")["kind"] == "slide"


def test_a_schedule_whose_flag_marks_no_task_is_still_compared(live: Live) -> None:
    """Waiting is about FIELDS: a schedule with both fields chosen whose flag marks no task
    draws nothing and IS compared — every item of the other side is NEW: that is a comparison.
    The gate reads the fields, never the count alone."""
    _drop(live, "March.xml", PRIOR_XML, "prior")
    _drop(live, "April.xml", CURRENT_XML, "current")
    _choose(live, "prior", include=NOBODY)
    _choose(live, "current")
    prior, current = live.docs()
    assert prior is not None and prior.items == () and current is not None and current.items
    state = live.api("compare")
    assert state["kind"] == "slide" and "4 new" in state["takeaway"], state["takeaway"]


# --- the doors -----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("route", "body", "landing"),
    [
        ("/onepager/mapping", {"slot": "list", "lane": LANE}, "/onepager#lsFields"),
        (
            "/onepager-compare/mapping",
            {"slot": "prior", "lane": LANE},
            "/onepager-compare#lsFieldsPrior",
        ),
        (
            "/onepager-compare/mapping",
            {"slot": "current", "lane": LANE},
            "/onepager-compare#lsFieldsCurrent",
        ),
        ("/onepager-compare/target", {"target": "4"}, "/onepager-compare#lsSlack"),
        ("/onepager-compare/slack", {"show": "on"}, "/onepager-compare#lsSlack"),
    ],
    ids=["timeline-mapping", "prior-mapping", "current-mapping", "target", "slack"],
)
def test_a_schedule_actions_form_route_redirects_to_its_card(
    live: Live, route: str, body: dict[str, str], landing: str
) -> None:
    """Each schedule action has a form route beside its ``/api`` twin: 303 to its own card, never
    cached. Red before: 404."""
    assert live.press(route, body) == landing


@pytest.mark.parametrize("slot", ["prior#x", "current\r\nX-Y: z", "p" * 300, ""])
def test_a_landing_is_one_of_the_fixed_anchors_whatever_the_form_says(
    live: Live, slot: str
) -> None:
    """The fragment goes into a ``Location`` header: it is one of a fixed table, chosen by the
    action, the page and a slot that is exactly ``prior`` or ``current`` — never the form's text."""
    landed = live.press("/onepager-compare/mapping", {"slot": slot, "lane": LANE})
    assert landed == "/onepager-compare"


def test_a_form_and_its_api_twin_do_the_same(live: Live) -> None:
    """The same steps through the form routes and through ``/api/…`` leave the same documents'
    fields and the same pair state."""
    _mapped_pair(live)
    live.press("/onepager-compare/mapping", {"slot": "current", "add": PHASE})
    live.press("/onepager-compare/target", {"target": "4"})
    live.press("/onepager-compare/slack", {"change": "on"})
    by_form = ([d.mapping for d in live.docs() if d is not None], _slack(live), live.log()[-5:])
    live.press("/onepager-compare/clear", {})
    _drop(live, "March.xml", PRIOR_XML, "prior")
    _drop(live, "April.xml", CURRENT_XML, "current")
    for verb, fields in (
        ("mapping", {"slot": "prior", "lane": LANE, "include": FLAG}),
        ("mapping", {"slot": "current", "lane": LANE, "include": FLAG}),
        ("mapping", {"slot": "current", "add": PHASE}),
        ("target", {"target": "4"}),
        ("slack", {"change": "on"}),
    ):
        got = request(
            live.port,
            "POST",
            f"/api/{verb}",
            body=json.dumps({"page": "compare", **fields}).encode(),
            headers=[JSON_CT],
        )
        assert got.status == 200, (verb, got.text[:200])
    by_api = ([d.mapping for d in live.docs() if d is not None], _slack(live), live.log()[-5:])
    assert by_api == by_form
    assert by_form[2] == [
        "PRIOR schedule fields changed",
        "CURRENT schedule fields changed",
        "CURRENT: a field added",
        "Driving-slack target: Unique ID 4",
        "Change from PRIOR shown",
    ]


# --- the shape of every state: no checkbox, no nested form, nothing printed ---------------------


def test_no_control_is_a_checkbox_and_every_new_control_says_what_it_is(live: Live) -> None:
    """Over the states of this file the reader refuses a checkbox, a form in a form, a named
    button and an id used twice (it asserts as it reads). And every control this stage adds
    carries ``data-ls-option``, every select and text box a ``<label for>`` and an id."""
    _mapped_pair(live)
    live.press("/onepager-compare/mapping", {"slot": "current", "add": PHASE})
    live.press("/onepager-compare/target", {"target": "5"})
    live.press("/onepager-compare/slack", {"show": "on"})
    _drop(live, "March.xml", PRIOR_XML)
    _choose(live, "list")
    for name in ("timeline", "compare"):
        page = live.page(name)
        labelled = {a["for"] for tag, a in page.reader.elements if tag == "label" and "for" in a}
        for route in ("mapping", "target", "slack"):
            for one in page.forms(f"{PATH[name]}/{route}"):
                assert one.options - {""}, (one.action, one.fields)
        for tag, a in page.reader.elements:
            if tag in ("select", "input") and a.get("data-ls-option"):
                assert a.get("id") and a["id"] in labelled, a
    # a card is a sibling of its slot's upload form, never inside it
    text = live.page("compare").text
    for slot in ("Prior", "Current"):
        start = text.index(f"id=lsSlot{slot}")
        assert text.index("</form>", start) < text.index(f"id=lsFields{slot}")


def test_no_rule_of_the_new_classes_declares_visibility() -> None:
    """The page-only names are not printed by ONE stylesheet rule: under print media everything
    but the print zone is ``visibility:hidden``. A class that declared ``visibility`` would be
    printed again — so no rule that names the card, a chip, a plain line or the section may."""
    css = (STATIC / "lodestar_studio.css").read_text(encoding="utf-8")
    assert "body.ls-app *{visibility:hidden}" in css
    rules = re.findall(r"([^{}]+)\{([^{}]*)\}", css)
    named = [sel for sel, _body in rules if re.search(r"\.ls-(sched|plain|field-chip|slack)", sel)]
    assert named, "the new classes are styled"
    assert [
        sel
        for sel, body in rules
        if re.search(r"\.ls-(sched|plain|field-chip|slack)", sel) and "visibility" in body
    ] == []


@pytest.mark.parametrize("scripting", [True, False], ids=["scripting-on", "scripting-off"])
def test_the_page_only_names_are_not_printed(live: Live, scripting: bool) -> None:
    """Under print media, with scripting on and off, the left-out task's name, the undrawn
    target's name and a picker's label are on the page and NOT visible (a real browser)."""
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    _mapped_pair(live)
    live.press("/onepager-compare/target", {"target": "5"})
    probe = """() => {
      const out = [];
      const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let n = walk.nextNode(); n; n = walk.nextNode()) {
        if (!/ZQX[A-Z]+QZX/.test(n.textContent)) continue;
        const el = n.parentElement, cs = getComputedStyle(el), box = el.getBoundingClientRect();
        out.push([n.textContent.match(/ZQX[A-Z]+QZX/)[0], el.tagName,
                  cs.visibility !== 'hidden' && cs.display !== 'none' && box.width > 0]);
      }
      return out;
    }"""
    with sync_playwright() as pw:
        browser = pw.chromium.launch(**chrome_kwargs())
        try:
            context = browser.new_context(java_script_enabled=scripting)
            tab = context.new_page()
            # PAGE RE-HOMED (LODESTAR 2.8, item 12): the cards (their left-out names) are Data ▸
            # Excel columns, a pane — opened by its fragment, with scripting on or off. Was: the
            # page with no fragment, waiting for the rail's #lsSlack
            tab.goto(f"http://127.0.0.1:{live.port}/onepager-compare#lsPaneColumns")
            tab.wait_for_selector("#lsPaneColumns")
            on_screen = tab.evaluate(probe)
            tab.emulate_media(media="print")
            printed = tab.evaluate(probe)
        finally:
            browser.close()
    # an <option> of a closed select reports no box: the names shown outside one are the witness
    seen = {word for word, tag, visible in on_screen if visible and tag != "OPTION"}
    assert LEFT_NAME in seen, on_screen
    assert {word for word, _tag, _visible in on_screen} >= {LEFT_NAME, PICKER_ALIAS}
    assert [row for row in printed if row[2] and row[1] != "OPTION"] == [], printed


# --- the hooks the studio's script reads (sub-stage S) --------------------------------------------


def _schedule_forms(page: Page) -> list[Form]:
    return [f for f in page.reader.forms if f.action.rsplit("/", 1)[-1] in SCHEDULE_VERBS]


SCHEDULE_VERBS = ("mapping", "target", "slack")


def _attrs_of(page: Page, ident: str) -> dict[str, str]:
    (found,) = [a for _tag, a in page.reader.elements if a.get("id") == ident]
    return found


def _lands_on(page: Page, chain: str) -> str:
    """The first id of a ``data-ls-focus-next`` chain that stands on ``page`` (``""``: none)."""
    return next((i for i in chain.split() if i in page.reader.ids), "")


def test_every_schedule_form_has_a_stable_id_and_every_control_that_vanishes_names_where_focus_goes(
    live: Live,
) -> None:
    """The script's queue keeps the latest submission of a form BY ITS ID, and its swap puts the
    keyboard back BY ID: so every form of a schedule carries a stable id (typed here, never read
    from the module), and every control a press makes vanish — a chip's "Remove …", "Clear the
    target" — names in ``data-ls-focus-next`` the ids focus goes to, tried in order: pressed as a
    browser with scripting off presses it, the first that stands on the next page is a control of
    the same card (the next chip, else "Add a field", else the swimlane) or section. The auto
    selects carry ``data-ls-auto`` and the buttons they stand in for ``data-ls-nojs``. Red before:
    "8 | with an id: 0" (the planner's probe p3)."""
    _drop(live, "March.xml", PRIOR_XML)
    _choose(live, "list")
    for key in ("std:Actual Start", PHASE):
        live.press("/onepager/mapping", {"slot": "list", "add": key})
    page = live.page("timeline")
    rm = [f"lsRmForm-{key.encode().hex()}" for key in ("std:Actual Start", PHASE)]
    assert sorted(f.attrs.get("id", "") for f in _schedule_forms(page)) == sorted(
        ["lsFieldsForm", "lsAddForm", *rm]
    )
    for auto in ("lsLane", "lsInclude", "lsAdd"):
        assert "data-ls-auto" in _attrs_of(page, auto), auto
    for nojs in ("lsApply", "lsAddGo"):
        assert "data-ls-nojs" in _attrs_of(page, nojs), nojs
    first = f"lsRm-{b'std:Actual Start'.hex()}"
    last = f"lsRm-{PHASE.encode().hex()}"
    assert _attrs_of(page, first)["data-ls-focus-next"].split() == [last, "lsAdd", "lsLane"]
    assert _attrs_of(page, last)["data-ls-focus-next"].split() == ["lsAdd", "lsLane"]
    # pressed: the chain's first standing id is the next chip; the last chip's, "Add a field"
    live.press("/onepager/mapping", page.forms("/onepager/mapping", "remove")[0].body())
    after = live.page("timeline")
    assert first not in after.reader.ids
    assert _lands_on(after, _attrs_of(page, first)["data-ls-focus-next"]) == last
    live.press("/onepager/mapping", after.one("/onepager/mapping", "remove").body())
    assert _lands_on(live.page("timeline"), _attrs_of(after, last)["data-ls-focus-next"]) == "lsAdd"
    # Compare: the two cards' forms, the target's two and the switches' two
    _mapped_pair(live)
    live.press("/onepager-compare/target", {"target": "4"})
    live.press("/onepager-compare/slack", {"show": "on"})
    page = live.page("compare")
    ids = sorted(f.attrs.get("id", "") for f in _schedule_forms(page))
    assert ids == sorted(
        [f"{base}{sfx}" for base in ("lsFieldsForm", "lsAddForm") for sfx in ("Prior", "Current")]
        + ["lsTargetForm", "lsTargetPickForm", "lsTargetClearForm", "lsShowForm", "lsChangeForm"]
    ), ids
    chain = _attrs_of(page, "lsTargetClear")["data-ls-focus-next"]
    live.press(
        "/onepager-compare/target", page.one("/onepager-compare/target", "target-clear").body()
    )
    assert _lands_on(live.page("compare"), chain) == "lsTarget"
    # P2: a schedule that waits beside a mapped one takes its fields by ONE form, keyed by its id;
    # the form vanishes when pressed and the keyboard goes to the card's swimlane select
    live.press("/onepager-compare/clear", {})
    _drop(live, "March.xml", PRIOR_XML, "prior")
    _drop(live, "April.xml", CURRENT_XML, "current")
    _choose(live, "prior")
    page = live.page("compare")
    take = page.one("/onepager-compare/mapping", "take-fields")
    assert take.attrs["id"] == "lsTakeFormCurrent"
    assert "lsTakeFormCurrent" in {f.attrs.get("id", "") for f in _schedule_forms(page)}
    chain = _attrs_of(page, "lsTakeCurrent")["data-ls-focus-next"]
    live.press("/onepager-compare/mapping", take.body())
    after = live.page("compare")
    assert "lsTakeFormCurrent" not in after.reader.ids
    assert _lands_on(after, chain) == "lsLaneCurrent"
