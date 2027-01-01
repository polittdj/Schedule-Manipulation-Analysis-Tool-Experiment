"""What Marco does with a request once it has been read — ONE copy, whichever server read it
(ADR-0611).

Two programs serve the One-Pager: Marco, by its own standard-library server
(:mod:`schedule_forensics.lodestar.server`), and Polaris². Until Marco 3.1.1 everything below lived
inside that server's request handler, where no other server could call it. Now the server keeps
what is the WIRE's — the socket, the Host and cross-site gates, the size checks before a byte is
read, the deadline, the headers, Quit — and hands what it read to a :class:`Desk`, which decides
the answer: which page, which action, which export, which refusal.

* **A session is a** :class:`LodestarState`; the desk takes its lock for every read and every
  change, so a server need not.
* **One schedule is read at a time** (G31): :meth:`Desk.begin_upload` takes the gate of a body
  larger than a workbook may be BEFORE that body is read, and :class:`Upload` gives it back on
  every path.
* **A slot that changed while its file was read is not written over** (G31): every slot's generation
  is taken as the request begins and compared at the commit.
* **What differs between the programs** is a :class:`Host`, never an ``if`` in here.
* **The two readers of a body** — :func:`parse_upload` (a multipart form, pre-scanned) and
  :func:`json_fields` (a studio call) — take bytes the server has already bounded.

Standard library only, Python 3.10, so ``Marco.pyz`` carries it. It makes no socket and writes
nothing to disk; a refusal is a :class:`_Refused`, which the server answers with
:meth:`Desk.refusal`.
"""

from __future__ import annotations

import datetime as dt
import email.parser
import email.policy
import json
import re
import threading
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from typing import Any
from urllib.parse import parse_qs, urlsplit

from schedule_forensics.lodestar import intake
from schedule_forensics.reports.onepager import (
    OnePagerDoc,
    OnePagerItem,
    can_draw,
    layout_json,
    parse_date,
)
from schedule_forensics.reports.onepager_compare import compare_layout_json
from schedule_forensics.reports.onepager_links import Link
from schedule_forensics.reports.onepager_risks import RiskDoc, risk_template
from schedule_forensics.reports.onepager_tiers import RefusedChoice, Timescale
from schedule_forensics.reports.schedule_read import MAX_SCHEDULE_BYTES, Schedule
from schedule_forensics.reports.session_payload import json_too_deep
from schedule_forensics.reports.tableset import TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import lodestar_actions as studio_actions
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web.lodestar_history import History
from schedule_forensics.web.lodestar_schedule import Part, digest
from schedule_forensics.web.lodestar_shell import MARCO, Program, lodestar_page, marking
from schedule_forensics.web.lodestar_studio import (
    PAGES,
    deck_blob,
    source_line,
    studio_page,
    studio_state,
)
from schedule_forensics.web.onepager import onepager_deck, onepager_template
from schedule_forensics.web.onepager_common import data_date as _dd_data_date
from schedule_forensics.web.onepager_compare import onepager_compare_deck

#: An upload is a One-Pager list — a small workbook. Twenty megabytes is far past any list; the
#: email parser holds about 13x a real upload (a file and two fields) in memory, and a body of
#: many small parts — which costs it far more — is refused before it is parsed (``_prescan``;
#: ADR-0539 and its review, measured).
MAX_UPLOAD_BYTES = 20 * 1024 * 1024
#: The multipart framing around the file in an upload's BODY — the delimiters, each part's short
#: header block, the page's one or two small fields (Chromium's, measured through each page's own
#: form with a 205-character file name: 531 and 627 bytes). The body cap carries it, so a file just
#: over :data:`MAX_UPLOAD_BYTES` reaches the route and is refused BY NAME on its page
#: (``read_list``), not by a raw 413 (review UILD-4).
MULTIPART_FRAMING_BYTES = 64 * 1024
#: The risk register's and a restore's cap on the whole body — and, until LODESTAR 2.5, every
#: upload route's — checked, like every cap, before a byte is read.
UPLOAD_BODY_CAP = MAX_UPLOAD_BYTES + MULTIPART_FRAMING_BYTES
#: A list slot also takes a schedule (LODESTAR 2.5, CONTRACT G31): a native ``.mpp`` or its MS
#: Project XML, whose cap is the reader's (an .xlsx over 20 MB is still refused, by its sentence).
SCHEDULE_BODY_CAP = MAX_SCHEDULE_BYTES + MULTIPART_FRAMING_BYTES
#: An upload form carries a file and at most two fields; a few more parts are tolerated, and each
#: part's header block is short — anything past these is refused before it is parsed.
MAX_PARTS = 8
MAX_PART_HEADER_BYTES = 8 * 1024
#: RFC 2046's boundary: one to seventy of its ``bchars``, the last one not a space.
_BOUNDARY = re.compile(r"[0-9A-Za-z'()+_,\-./:=? ]{0,69}[0-9A-Za-z'()+_,\-./:=?]")
#: A ``boundary`` parameter as any MIME reader may take one — after ``;``, ``,`` or white space, in
#: any case, RFC 2231's ``boundary*`` / ``boundary*0`` forms included — so no second one hides.
_BOUNDARY_PARAM = re.compile(r"(?i)(?:^|[;,\s])boundary(\*\d*\*?)?\s*=\s*")
#: The rest of a delimiter's own line (RFC 2046's padding, then the line end — the email parser
#: also takes a bare CR or LF): the part's headers start after it.
_DELIMITER_LINE = re.compile(rb"[ \t]*(?:\r\n|\r|\n)")
#: The upload routes and the page each belongs to: ``route -> (page, its tab's name)``. The risk
#: register and an export to restore come in through their own routes (ADR-0544), every one
#: ending in ``/upload`` — the studio's script and this server both key an upload on that.
_UPLOAD_PAGES: dict[str, tuple[str, str]] = {
    "/onepager/upload": ("/onepager", "Timeline"),
    "/onepager-compare/upload": ("/onepager-compare", "Compare"),
    "/onepager/risks/upload": ("/onepager", "Timeline"),
    "/onepager-compare/risks/upload": ("/onepager-compare", "Compare"),
    "/onepager/restore/upload": ("/onepager", "Timeline"),
    "/onepager-compare/restore/upload": ("/onepager-compare", "Compare"),
}
#: What each upload route carries: a list (the slot named in the form), the risk register, or an
#: export to restore — the ``kind`` the dispatcher reads (never guessed from the file).
_UPLOAD_KINDS: dict[str, str] = {
    "/onepager/upload": "list",
    "/onepager-compare/upload": "list",
    "/onepager/risks/upload": "risks",
    "/onepager-compare/risks/upload": "risks",
    "/onepager/restore/upload": "restore",
    "/onepager-compare/restore/upload": "restore",
}
#: Each upload kind's body cap and, for a refusal, what it did not do (G46 d: each names its own).
_CAPS: dict[str, int] = {
    "list": SCHEDULE_BODY_CAP,
    "risks": UPLOAD_BODY_CAP,
    "restore": UPLOAD_BODY_CAP,
}
_NOT_DONE: dict[str, str] = {
    "list": "List not loaded",
    "risks": "Risk register not loaded",
    "restore": "Slide not restored",
}
#: A second schedule upload while one is read (G31, G46 g) — refused at once, never queued.
_BUSY = (
    "Schedule not loaded — another schedule is being read right now, and Marco reads one at a "
    "time. Load it again once that one is done."
)
#: A schedule whose slot was replaced by another change since its request began — while its body
#: arrived or while it was read (G31; the lead's ruling, 2026-12-04): never committed over it.
_SLOT_MOVED = (
    "{shown} was not loaded: {where} changed while it was read, so it was not put over that "
    "change. Load it again if it is still the one wanted."
)
#: The documents a slot generation counts: the Timeline's list and Compare's PRIOR and CURRENT.
SLOTS: tuple[str, ...] = ("onepager", "prior", "current")
#: The ⤓ EXCEL exports (the list, the comparison, the template). No Word export: no LODESTAR page
#: offers one, and a document titled by Polaris²'s table sets would say POLARIS² (ADR-0539).
_EXPORT_MEDIA: dict[str, tuple[str, Callable[[TableSet], bytes]]] = {
    "xlsx": ("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", render_xlsx),
}
_HTML = "text/html; charset=utf-8"
_JSON = "application/json; charset=utf-8"
#: The v1 form routes and the studio action each one is: ``path -> (action, page)``.
_FORM_ROUTES: dict[str, tuple[str, str]] = {
    "/onepager/title": ("title", "timeline"),
    "/onepager/window": ("window", "timeline"),
    "/onepager/today": ("today", "timeline"),
    "/onepager/clear": ("clear", "timeline"),
    "/onepager/links": ("links", "timeline"),
    "/onepager/example": ("example", "timeline"),
    "/onepager-compare/title": ("title", "compare"),
    "/onepager-compare/window": ("window", "compare"),
    "/onepager-compare/today": ("today", "compare"),
    "/onepager-compare/clear": ("clear", "compare"),
    "/onepager-compare/links": ("links", "compare"),
    "/onepager-compare/swap": ("swap", "compare"),
    "/onepager-compare/example": ("example", "compare"),
    "/onepager/risks": ("risks", "timeline"),
    "/onepager-compare/risks": ("risks", "compare"),
    # a schedule's own actions (LODESTAR 2.5, stage C): each form route beside its /api twin
    "/onepager/mapping": ("mapping", "timeline"),
    # a Timeline of several schedules (LODESTAR 2.7, item 9): remove one of them
    "/onepager/parts": ("parts", "timeline"),
    "/onepager-compare/mapping": ("mapping", "compare"),
    "/onepager-compare/target": ("target", "compare"),
    "/onepager-compare/slack": ("slack", "compare"),
    # the colour of each swimlane's bars and milestones (LODESTAR 2.8, item 11) and the colour
    # behind each swimlane (2.8.1): ONE setting each, either page's form
    "/onepager/colours": ("colours", "timeline"),
    "/onepager-compare/colours": ("colours", "compare"),
    "/onepager/grounds": ("grounds", "timeline"),
    "/onepager-compare/grounds": ("grounds", "compare"),
    # the rows of each slide's timeline (LODESTAR 2.10): one setting per slide
    "/onepager/timescale": ("timescale", "timeline"),
    "/onepager-compare/timescale": ("timescale", "compare"),
    # whether each slide shows its schedule's % complete (LODESTAR 2.10): one switch per slide
    "/onepager/percent": ("percent", "timeline"),
    "/onepager-compare/percent": ("percent", "compare"),
    # the items added by hand (LODESTAR 2.8, item 8): the Timeline's alone — no Compare route
    "/onepager/manual": ("manual", "timeline"),
    # "Pushed by / Why" in the CHANGE SUMMARY (LODESTAR 2.8.1): Compare's alone
    "/onepager-compare/push": ("push", "compare"),
}
#: Where a form route lands after its redirect (the links pane's own form for a link change — an
#: element the pane ALWAYS holds: the list of links, ``#lsLinks``, exists only while one is held,
#: so a refused first link or the removal of the last one landed on nothing, its pane and message
#: hidden with scripting off, V-A190-4; a schedule's driving-slack section for its target and
#: switches; the form of a swimlane's bar and milestone colour, or of its background's; the
#: timeline's rows).
_LANDING = {
    "links": "#lsLinkForm",
    "target": "#lsSlack",
    "slack": "#lsSlack",
    "colours": "#lsColours",
    "grounds": "#lsGrounds",
    "timescale": "#lsTimescale",
    "manual": "#lsManual",
}
#: Where a ``mapping`` form lands: on the card of its own slot. The fragment goes into a
#: ``Location`` header, so it is ONE OF THIS FIXED TABLE — chosen by the page and a slot that is
#: exactly ``prior`` or ``current`` — and never built from the form's text.
_FIELDS_LANDING = {
    ("timeline", ""): "#lsFields",
    ("compare", "prior"): "#lsFieldsPrior",
    ("compare", "current"): "#lsFieldsCurrent",
}
#: The ``Sec-Fetch-Site`` values a GET is answered on whatever it asks for: this page's own, an
#: address typed or a bookmark (``none``), and none sent at all (the Origin line judges that one).
#: Every OTHER value is a request a page of ANOTHER origin made the browser send — ``cross-site``,
#: ``same-site``, and any value the gate does not know (LS-V2-G1: such a value passed).
_OWN_SITES = frozenset({"", "same-origin", "none"})


def _read_by_marco(data: bytes, name: str | None, sniffed: intake.Sniffed) -> Schedule | str:
    """Marco's own reader of a schedule: its bridge to the converter it was built with."""
    return intake.read(data, name, sniffed)


@dataclass(frozen=True)
class Host:
    """What differs between the programs that serve the One-Pager through this module."""

    #: the program, as its pages and exports say it — asked for under the session's lock, before
    #: anything is drawn, because what it says may follow the rest of that program (ADR-0612)
    program: Callable[[], Program] = lambda: MARCO
    #: a schedule's bytes to the schedule, or the sentence that refuses them (no lock is held)
    read_schedule: Callable[[bytes, str | None, intake.Sniffed], Schedule | str] = _read_by_marco


@dataclass
class LodestarState:
    """Everything LODESTAR holds, in memory only: the two pages' lists, titles, windows, links and
    one-shot messages (the :class:`~schedule_forensics.web.onepager_common.OnePagerSession`
    protocol — the same attributes Polaris²'s session carries), the marking choice, and the
    session log every committed change is undone and redone from (ADR-0543)."""

    onepager: OnePagerDoc | None = None
    #: the schedules the Timeline draws from when it draws from two or more (LODESTAR 2.7, build
    #: 2, item 9): each part a one-file document, and ``onepager`` their merged document
    #: (``lodestar_schedule.merge``); ``()`` while the Timeline draws from one schedule or none
    onepager_parts: tuple[Part, ...] = ()
    onepager_title: str = ""
    onepager_msg: str | None = None
    onepager_is_error: bool = False
    onepager_today: dt.date | None = None
    onepager_window: tuple[dt.date, dt.date] | None = None
    onepager_prior: OnePagerDoc | None = None
    onepager_current: OnePagerDoc | None = None
    onepager_compare_title: str = ""
    onepager_compare_msg: str | None = None
    onepager_compare_is_error: bool = False
    onepager_compare_window: tuple[dt.date, dt.date] | None = None
    onepager_links: tuple[Link, ...] = ()
    onepager_compare_links: tuple[Link, ...] = ()
    onepager_links_msg: str | None = None
    onepager_links_is_error: bool = False
    onepager_compare_links_msg: str | None = None
    onepager_compare_links_is_error: bool = False
    onepager_cache: dict[str, tuple[Any, Any]] = field(default_factory=dict)
    #: the operator's risk register (ADR-0544): one for both pages, optional
    onepager_risks: RiskDoc | None = None
    #: the analyst's swimlane colours (LODESTAR 2.8, item 11): ONE setting for both pages,
    #: ``(lane key, colour index)`` pairs sorted by key; ``()`` is no choice
    onepager_lane_colours: tuple[tuple[str, int], ...] = ()
    #: the analyst's swimlane backgrounds (LODESTAR 2.8.1): ONE setting for both pages,
    #: ``(lane key, "White" | "Grey")`` pairs sorted by key; ``()`` is no choice
    onepager_lane_grounds: tuple[tuple[str, str], ...] = ()
    #: whether Compare's CHANGE SUMMARY says what pushed each slipped task (LODESTAR 2.8.1)
    onepager_compare_push: bool = False
    #: the items added by hand on the Timeline (LODESTAR 2.8, item 8), apart from ``onepager``,
    #: and whether they are drawn with their mark
    onepager_manual: tuple[OnePagerItem, ...] = ()
    onepager_manual_mark: bool = True
    #: each slide's chosen timeline rows (LODESTAR 2.10), held per slide as its date window is;
    #: ``None`` is no choice: years over months
    onepager_timescale: Timescale | None = None
    onepager_compare_timescale: Timescale | None = None
    #: whether each slide shows its schedule's % complete (LODESTAR 2.10): on until it is hidden
    onepager_percent: bool = True
    onepager_compare_percent: bool = True
    #: the last refusal of the Timescale box (``OnePagerSession`` says why it is kept)
    onepager_timescale_refused: RefusedChoice | None = None
    unclassified: bool = False
    #: the program that serves the pages (ADR-0612): the desk puts it here before it draws
    program: Program = MARCO
    #: the session log — undo and redo for every committed change (ADR-0543)
    history: History = field(default_factory=History, repr=False)
    lock: threading.RLock = field(default_factory=threading.RLock, repr=False)


class _Refused(Exception):
    """A request refused before any route logic ran: its status and its one-line reason."""

    def __init__(self, status: int, reason: str) -> None:
        super().__init__(reason)
        self.status = status
        self.reason = reason


@dataclass(frozen=True)
class _Reply:
    status: int
    body: bytes
    content_type: str
    headers: tuple[tuple[str, str], ...] = ()


def _redirect(location: str) -> _Reply:
    return _Reply(303, b"", _HTML, (("Location", location),))


def _json_error(message: str, status: int = 422) -> _Reply:
    text = message.replace("\\", "\\\\").replace('"', '\\"')
    return _Reply(status, f'{{"error": "{text}"}}'.encode(), "application/json")


def _html(page: str) -> _Reply:
    return _Reply(200, page.encode("utf-8"), _HTML)


def _slots(st: LodestarState) -> tuple[OnePagerDoc | None, ...]:
    """The documents of :data:`SLOTS`, in order."""
    return (st.onepager, st.onepager_prior, st.onepager_current)


def _slot_of(page: str, slot: str | None) -> str:
    """The slot an upload to ``page`` replaces: the Timeline's list, or the Compare slot named
    as ``perform`` reads it (``current`` when none is)."""
    if page != "compare":
        return "onepager"
    return "prior" if (slot or "current").strip().lower() == "prior" else "current"


def _landing(action: str, page: str, form: dict[str, str]) -> str:
    """The fragment a form route's redirect lands on (``""`` for none)."""
    if action == "mapping":
        slot = "" if page == "timeline" else form.get("slot", "")
        return _FIELDS_LANDING.get((page, slot), "")
    return _LANDING.get(action, "")


class Desk:
    """One session and what answers for it: every public method takes what a server read and gives
    back a :class:`_Reply`, or raises :class:`_Refused`. The session's lock is taken in here."""

    def __init__(
        self, state: LodestarState, *, host: Host | None = None, today: dt.date | None = None
    ) -> None:
        self.state = state
        self.host = host or Host()
        #: the computer's date, fixed when a test gives one
        self.today = today
        #: ONE schedule upload at a time — its body (when it is larger than today's upload cap),
        #: its conversion and its XML parse (G31, G46 g); taken without waiting, never queued
        self.gate = threading.Lock()
        #: each slot's generation (:data:`SLOTS`): it moves on EVERY committed replacement of that
        #: slot's document — counted here, under the session lock, by identity before and after
        #: each action, so no writer is missed — and never goes back (G31, G46 f)
        self.generations: dict[str, int] = dict.fromkeys(SLOTS, 0)

    # ── what a server calls ──
    def get(self, path: str, query: str) -> _Reply:
        """A page, the state or an export — ``query`` is the address's, undecoded."""
        with self.state.lock:
            self.state.program = self.host.program()
            return self._get(path, query)

    def form(self, path: str, form: dict[str, str]) -> _Reply:
        """A form route: its action, then the redirect to where the page shows it."""
        with self.state.lock:
            self.state.program = self.host.program()
            before = _slots(self.state)
            try:
                return self._post(path, form)
            finally:
                self._count(before)

    def call(self, path: str, raw: dict[str, Any]) -> _Reply:
        """A studio call (``/api/…``) with the fields :func:`json_fields` read."""
        body = {k: v for k, v in raw.items() if isinstance(v, str)}
        with self.state.lock:
            self.state.program = self.host.program()
            before = _slots(self.state)
            try:
                return self._api(path, body, raw)
            finally:
                self._count(before)

    def begin_upload(self, path: str, ctype: str, declared: int) -> Upload:
        """An upload whose body is NOT read yet: what can be refused now is, and the
        :class:`Upload` says how large a body may be read. :meth:`Upload.close` it on every path."""
        return Upload(self, path, ctype, declared)

    def refusal(self, refused: _Refused, path: str, *, wants_json: bool) -> _Reply:
        """A refusal's reply: its reason as JSON — except a body too large on an upload route,
        or a schedule upload while another is read (429). A person meets those by choosing a
        file in the page's own form, so each is that page's FRAME (the credit, the CURRENT marking
        top and bottom) with its sentence — the route's own kind and cap — and a way back, still
        unread (review UILD-4; G46 d)."""
        page = _UPLOAD_PAGES.get(path)
        if refused.status not in (413, 429) or page is None:
            return _json_error(refused.reason, refused.status)
        sentence = refused.reason
        if refused.status == 413:
            kind = _UPLOAD_KINDS[path]
            cap = (_CAPS[kind] - MULTIPART_FRAMING_BYTES) // (1024 * 1024)
            sentence = f"{_NOT_DONE[kind]} — the upload is over the {cap} MB cap."
        if wants_json:
            # the studio posted the file with fetch: it shows the page's own sentence
            return _json_error(sentence, refused.status)
        back, name = page
        body = (
            f'<div class="notice warn" role=alert>{sentence}</div>'
            f'<p><a href="{back}">Back to the {name}</a></p>'
        )
        page_html = lodestar_page(
            name,
            body,
            path=back,
            unclassified=self.state.unclassified,
            program=self.host.program(),
        )
        return _Reply(refused.status, page_html.encode("utf-8"), _HTML)

    def dates(self, page: str = "timeline") -> tuple[dt.date, dt.date]:
        """``(data date, prepared)`` of ``page``: the data date is the operator's when set, else
        the status date of the schedule that page draws (DD, R-84 (3); Compare: the later of the
        two, LODESTAR 2.6), else
        the clock; ``prepared`` is the clock — the server's fixed one when a test gave it one,
        else the computer's date. ONE setting for both pages, a per-page default (R-88 L4)."""
        st = self.state
        clock = self.today or dt.date.today()
        return _dd_data_date(st, page, clock), clock

    def _commit(
        self,
        page: str,
        params: dict[str, str],
        name: str | None,
        data: bytes,
        schedule: tuple[Any, str] | str | None,
        moved: tuple[str, int] | None = None,
        *,
        wants_json: bool,
    ) -> _Reply:
        """The upload's action, under the session lock: ``schedule`` is ``None`` for today's
        path, a sentence for a refusal, or a schedule with its digest — refused by name when its
        slot's generation moved since its request began (``moved``: the slot and its generation
        then)."""
        st = self.state
        with st.lock:
            st.program = self.host.program()
            before = _slots(st)
            try:
                if moved is not None and self.generations[moved[0]] != moved[1]:
                    where = (
                        "the list slot"
                        if moved[0] == "onepager"
                        else f"the {moved[0].upper()} slot"
                    )
                    schedule = _SLOT_MOVED.format(shown=intake.shown(name), where=where)
                outcome = studio_actions.perform(
                    st,
                    st.history,
                    "upload",
                    params,
                    max_bytes=MAX_UPLOAD_BYTES,
                    upload=(name, data),
                    schedule=schedule,
                )
                landed = outcome.page or page  # a restore lands on the page its export came from
                if wants_json:
                    # the studio posts the file with fetch and repaints from the answer
                    return self._studio(landed, reveal=outcome.label is not None, outcome=outcome)
                return _redirect(PAGES[landed][0])
            finally:
                self._count(before)

    def _count(self, before: tuple[OnePagerDoc | None, ...]) -> None:
        """Move the generation of every slot whose document was replaced since ``before`` — the
        ONE place slot generations are counted (G31): it sees every writer, the session lock
        held, and never moves one back."""
        now = _slots(self.state)
        for slot, was, doc in zip(SLOTS, before, now, strict=True):
            if doc is not was:
                self.generations[slot] += 1

    def _studio(self, page: str, *, reveal: bool = False, outcome: Any = None) -> _Reply:
        """The page's state as JSON (the regions included) — what every studio call answers."""
        st = self.state
        today, made = self.dates(page)
        state = studio_state(st, st.history, page, today, made, reveal=reveal)
        if outcome is not None:
            state["label"] = outcome.label
            state["toast"] = (
                {"text": outcome.toast, "status": outcome.status} if outcome.toast else None
            )
        return _Reply(200, json.dumps(state, ensure_ascii=False).encode("utf-8"), _JSON)

    def _api(self, path: str, body: dict[str, str], raw: dict[str, Any]) -> _Reply:
        """``POST /api/<action>`` — the studio's live path (ADR-0543): every change is the SAME
        action the form routes take (:func:`~schedule_forensics.web.lodestar_actions.perform`),
        answered with the page's whole state instead of a redirect."""
        st = self.state
        name = path[len("/api/") :]
        page = studio_actions.page_of(body.get("page"))
        if name in ("undo", "redo"):
            label = st.history.undo(st) if name == "undo" else st.history.redo(st)
            outcome = studio_actions.Outcome(
                label,
                (f"Undid: {label}" if name == "undo" else f"Redid: {label}")
                if label
                else ("Nothing to undo." if name == "undo" else "Nothing to redo."),
                "info",
            )
            return self._studio(page, outcome=outcome)
        if name == "preview":
            return self._preview(page, raw)
        # a part's marking is set by the program it is part of: no action of the studio's (ADR-0612)
        foreign = name == "marking" and not st.program.stands_alone
        if name not in studio_actions.ACTIONS or name == "upload" or foreign:
            return _json_error(f"no studio action named {name[:24]!r}", 404)
        # a timescale changes no date, so the slide its toast speaks of is the one drawn below
        dates = self.dates(page) if name == "timescale" else None
        outcome = studio_actions.perform(
            st, st.history, name, body, max_bytes=MAX_UPLOAD_BYTES, dates=dates
        )
        return self._studio(page, reveal=name == "example", outcome=outcome)

    def _preview(self, page: str, raw: dict[str, Any]) -> _Reply:
        """``POST /api/preview`` — the slide for a PROPOSED change, never committed: a copy of the
        session (its own empty layout cache, its own empty log) takes the change and is laid out;
        the session itself, its cache and its log are untouched. The scrubber asks it while it is
        dragged; the Show-me demos run on it. Proposals: ``today`` (an ISO date), ``window``
        (two ISO dates, or null for all dates), ``link`` (``pred`` / ``succ`` / ``kind``) and
        ``example`` (the example list or pair, when the page has none)."""
        st = self.state
        made = clock = self.dates(page)[1]  # the ONE clock (A4); the data date: the COPY's
        copy = replace(st, onepager_cache={}, history=History(), lock=threading.RLock())
        compare = page == "compare"
        if raw.get("example") is True:
            has = st.onepager_prior is not None and st.onepager_current is not None
            if not (has if compare else st.onepager is not None):
                studio_actions.example_session(copy, page, max_bytes=MAX_UPLOAD_BYTES)
        when = raw.get("today")
        if isinstance(when, str) and when:
            got = parse_date(when[:40])
            # a proposed data date no slide can draw is not taken, as one not read (R-110 N3)
            if got is not None and can_draw(got[0]):
                copy.onepager_today = got[0]
        if "window" in raw:
            win = raw.get("window")
            if win is None:
                window = None
            elif isinstance(win, list) and len(win) == 2:
                parsed = actions.parse_window(win[0], win[1])
                window = None if isinstance(parsed, str) else parsed
            else:
                window = None
            if compare:
                copy.onepager_compare_window = window
            else:
                copy.onepager_window = window
        if isinstance(raw.get("pred"), str) and isinstance(raw.get("succ"), str):
            actions.edit_links(
                copy,
                "compare" if compare else "onepager",
                "add",
                raw["pred"],
                raw["succ"],
                str(raw.get("kind") or "FS"),
            )
        # the copy's DECK (LODESTAR 2.5, stage P): ``layout`` is its page 1, then the state's three
        # pages keys (null at one slide) — the studio previews the page it shows. ``source`` is
        # the COPY's source line (R-50): a slide printed while it shows a preview says the line
        # of what it shows, never the committed session's
        today = _dd_data_date(copy, page, clock)  # DD: after the example and the proposal
        seam = onepager_compare_deck if compare else onepager_deck
        deck = seam(copy, today, made)
        blob = None
        if deck is not None:
            first = deck.pages[0]
            blob = compare_layout_json(first) if compare else layout_json(first)
        out = {
            "page": page,
            "layout": blob,
            "dataDate": today.isoformat(),
            "source": source_line(copy, page, deck, made),
            **deck_blob(deck),
        }
        return _Reply(200, json.dumps(out, ensure_ascii=False).encode("utf-8"), _JSON)

    def _get(self, path: str, query: str) -> _Reply:
        st = self.state
        compare_route = path in ("/onepager-compare",) or path.endswith("/onepager-compare")
        today, made = self.dates("compare" if compare_route else "timeline")
        _cls, text = marking(st.unclassified)
        name = st.program.maker
        for page, (route, _label, _icon, _eyebrow) in PAGES.items():
            if path == route:
                return _html(studio_page(st, st.history, page, today, made))
        if path == "/api/state":
            asked = parse_qs(query).get("page") or ["timeline"]
            return self._studio(studio_actions.page_of(asked[0]))
        if path == "/export/pptx/onepager":
            return self._download(actions.onepager_pptx(st, today, text, name, made))
        if path == "/export/pptx/onepager-compare":
            return self._download(actions.compare_pptx(st, today, text, name, made))
        if path == "/export/pdf/onepager":
            return self._download(actions.onepager_pdf(st, today, text, name, made))
        if path == "/export/pdf/onepager-compare":
            return self._download(actions.compare_pdf(st, today, text, name, made))
        if path == "/export/xlsx/risks-template":
            return _Reply(
                200,
                # the printed header / footer follow the session's marking (R-92): its sentence
                # only when UNCLASSIFIED; None keeps ADR-0113's CUI words, byte for byte
                render_xlsx(risk_template(), marking=text if st.unclassified else None),
                _EXPORT_MEDIA["xlsx"][0],
                (("Content-Disposition", 'attachment; filename="risk-register-template.xlsx"'),),
            )
        for stem, fname in (
            ("onepager-template", "one-pager-template"),
            ("onepager-compare", "one-pager-compare"),
            ("onepager", "one-pager-list"),
        ):
            for fmt, (media, render) in _EXPORT_MEDIA.items():
                if path != f"/export/{fmt}/{stem}":
                    continue
                if stem == "onepager-template":
                    got: TableSet | str = onepager_template()
                elif stem == "onepager":
                    got = actions.onepager_workbook(st, today, made, name)
                else:
                    got = actions.compare_workbook(st, today, made, name)
                if isinstance(got, str):
                    return _json_error(got)
                sheet_marking = text if st.unclassified else None  # R-92, as above
                body = (
                    render_xlsx(got, marking=sheet_marking)
                    if render is render_xlsx
                    else render(got)
                )
                return _Reply(
                    200,
                    body,
                    media,
                    (("Content-Disposition", f'attachment; filename="{fname}.{fmt}"'),),
                )
        return _Reply(404, b"not found", "text/plain; charset=utf-8")

    def _post(self, path: str, form: dict[str, str]) -> _Reply:
        st = self.state
        get = form.get
        back = get("next", "")
        back = back if back in ("/onepager", "/onepager-compare") else "/onepager"
        if path == "/marking":
            # the page the form lands on gets a refusal's sentence on its banner (R-113 (2))
            landed = "compare" if back == "/onepager-compare" else "timeline"
            studio_actions.perform(
                st,
                st.history,
                "marking",
                {"marking": get("marking", ""), "page": landed},
                max_bytes=MAX_UPLOAD_BYTES,
            )
            return _redirect(back)
        if path in ("/undo", "/redo"):
            # the header's two buttons with scripting off (the studio posts /api/undo / redo)
            if path == "/undo":
                st.history.undo(st)
            else:
                st.history.redo(st)
            return _redirect(back)
        route = _FORM_ROUTES.get(path)
        if route is None:
            return _Reply(404, b"not found", "text/plain; charset=utf-8")
        action, page = route
        studio_actions.perform(
            st, st.history, action, {**form, "page": page}, max_bytes=MAX_UPLOAD_BYTES
        )
        return _redirect(PAGES[page][0] + _landing(action, page, form))

    def _download(self, got: actions.Download | str) -> _Reply:
        if isinstance(got, str):
            return _json_error(got)
        return _Reply(200, got.content, got.media_type, (("Content-Disposition", got.disposition),))


class Upload:
    """One upload from before its body is read until it is answered (G31): its route's cap, fixed
    before a byte is read; for a list slot the kind told by the bytes
    (:mod:`~schedule_forensics.lodestar.intake`) — a workbook down today's path, a schedule read
    OUTSIDE the session lock on this very thread (whose errors are silenced: no worker thread), ONE
    at a time, and committed only if its slot was not replaced since the request BEGAN: every
    slot's generation is taken before a byte of the body is read and the slot's compared at the
    commit, so a change made while the body arrived refuses it as one made while it was read does
    (the lead's ruling on G31, 2026-12-04). The gate is never waited for, and released on every
    path: :meth:`close`."""

    def __init__(self, desk: Desk, path: str, ctype: str, declared: int) -> None:
        if not ctype.lower().startswith("multipart/form-data"):
            raise _Refused(400, "an upload must be multipart/form-data")
        kind = _UPLOAD_KINDS.get(path)
        if kind is None:
            raise _Refused(404, "no upload route here")  # refused before its body is read (G46 c)
        self.desk, self.path, self.kind = desk, path, kind
        #: how large a body the server may read for it
        self.cap = _CAPS[kind]
        self._held = False
        self._began: dict[str, int] = {}
        if kind == "list":
            with desk.state.lock:
                # every slot's generation as the request BEGINS, before a byte of its body is
                # read (Compare's slot is named in the form, which only the body carries)
                self._began = dict(desk.generations)
            if UPLOAD_BODY_CAP < declared <= self.cap:
                # a body larger than today's cap takes the gate BEFORE it is read: at most one
                # such body is held at a time (G46 g; map M2, H4)
                self._take()

    def _take(self) -> None:
        self._held = self.desk.gate.acquire(blocking=False)
        if not self._held:
            raise _Refused(429, _BUSY)

    def close(self) -> None:
        """Give the gate back, if it is held."""
        if self._held:
            self._held = False
            self.desk.gate.release()

    def land(
        self, fields: dict[str, str], name: str | None, data: bytes, *, wants_json: bool
    ) -> _Reply:
        """What :func:`parse_upload` read of the body: told, read, and committed."""
        desk, kind = self.desk, self.kind
        page = "compare" if self.path.startswith("/onepager-compare") else "timeline"
        params = {**fields, "page": page, "kind": kind}
        sniffed = intake.sniff(data, name) if kind == "list" else intake.Sniffed(intake.WORKBOOK)
        if sniffed.kind in (intake.WORKBOOK, intake.REFUSED):
            self.close()  # a workbook never holds the gate past its read
            refusal = sniffed.refusal or None
            return desk._commit(page, params, name, data, refusal, wants_json=wants_json)
        if not self._held:
            self._take()
        slot = _slot_of(page, params.get("slot"))
        got = desk.host.read_schedule(data, name, sniffed)  # the conversion, the parse: no lock
        if isinstance(got, str):
            return desk._commit(page, params, name, b"", got, wants_json=wants_json)
        held_schedule = (got, digest(data))
        moved = (slot, self._began[slot])
        return desk._commit(page, params, name, b"", held_schedule, moved, wants_json=wants_json)


def _same_origin(fetch_site: str | None, origin: str | None, hosts: frozenset[str]) -> bool:
    """LODESTAR's origin rule ON TOP of Polaris²'s gate (``_csrf_safe``): that gate lets an Origin
    from ANY loopback port through when the browser sends no ``Sec-Fetch-Site`` (and a test
    client's ``testserver``); LODESTAR's own origin is exact, as its Host gate already is."""
    if fetch_site is not None or origin is None:
        return True
    return urlsplit(origin.strip()).netloc.lower() in hosts


def may_get(
    header: Callable[[str], str | None], target: str, hosts: frozenset[str], pages: frozenset[str]
) -> bool:
    """A GET or HEAD a page of ANOTHER origin made the browser send (``Sec-Fetch-Site``
    ``cross-site`` / ``same-site``, or a value the gate does not know — LS-V2-G1: fail closed)
    is answered only as a top-level navigation to a document
    of a page (``pages``) — a link followed; never an image, a script, a ``fetch``,
    a frame, or a navigation to the state, an export or a static file (R-L1 (4); SK8L-01).
    A request asking to ``Upgrade`` the connection is refused whoever sends it, and one with
    NO ``Sec-Fetch-Site`` whose ``Origin`` is not this server's own is refused as the POST
    door refuses it (:func:`_same_origin`) — a browser's WebSocket handshake from another
    origin carries exactly that, and no fetch metadata (E-07-F1). ``same-origin``, ``none``,
    and NO ``Sec-Fetch-Site`` with no ``Origin`` pass, as before: the last is a named limit —
    a program on this machine, or a browser that sends no fetch metadata for another site's
    image or link (LS-V1-X1), can still take the one-shot sentence."""
    connection = (header("Connection") or "").lower().split(",")
    if header("Upgrade") is not None or "upgrade" in (token.strip() for token in connection):
        return False
    site = (header("Sec-Fetch-Site") or "").strip().lower()
    if not site and not _same_origin(None, header("Origin"), hosts):
        return False
    if site in _OWN_SITES:
        return True
    # ``cross-site``, ``same-site`` — and any value the gate does not know, judged like a
    # foreign one (LS-V2-G1: it failed OPEN; no browser sends another today)
    mode = (header("Sec-Fetch-Mode") or "").strip().lower()
    dest = (header("Sec-Fetch-Dest") or "").strip().lower()
    path = urlsplit(target).path
    return mode == "navigate" and dest == "document" and path in pages


def parse_upload(ctype: str, body: bytes) -> tuple[dict[str, str], str | None, bytes]:
    """``(fields, file name, file bytes)`` of a multipart form — parsed by the standard library's
    email parser (round-trip-exact on binary workbooks, ADR-0539 measured). ``body`` is already
    under its route's cap."""
    boundary = _prescan(ctype, body)
    # the parser splits on the boundary the prescan split on — never the client's header
    msg = email.parser.BytesParser(policy=email.policy.HTTP).parsebytes(
        _multipart_head(boundary) + body
    )
    if not msg.is_multipart():
        raise _Refused(400, "the upload carried no parts")
    fields: dict[str, str] = {}
    name: str | None = None
    data: bytes | None = None
    for part in msg.iter_parts():
        key = part.get_param("name", header="content-disposition")
        if not isinstance(key, str):
            continue
        payload = part.get_payload(decode=True)
        content = payload if isinstance(payload, bytes) else b""
        if key == "file" and data is None:
            name, data = part.get_filename(), content
        elif key != "file":
            fields[key] = content.decode("utf-8", "replace")
    if data is None:
        raise _Refused(400, "the upload carried no file")
    return fields, name, data


def _multipart_head(boundary: str) -> bytes:
    """The header the email parser is handed: ``multipart/form-data`` with THIS boundary, quoted
    (a plain RFC 2046 boundary carries no quote or backslash)."""
    return (
        b'Content-Type: multipart/form-data; boundary="' + boundary.encode("ascii") + b'"\r\n\r\n'
    )


def _boundary(ctype: str) -> str:
    """The ONE boundary ``ctype`` names — refused unless there is exactly one ``boundary``
    parameter and it is plain: RFC 2046's characters, 1 to 70 of them, a space only inside quotes;
    and unless the email parser reads the rebuilt header back as that same boundary."""
    found = list(_BOUNDARY_PARAM.finditer(ctype))
    if not found:
        raise _Refused(400, "the upload names no multipart boundary")
    if len(found) > 1:
        raise _Refused(400, "the upload names more than one multipart boundary")
    param = found[0]
    rest = ctype[param.end() :]
    if rest.startswith('"'):
        value, closed, _after = rest[1:].partition('"')
        plain = bool(closed)
    else:
        value = rest.split(";", 1)[0].strip()
        plain = " " not in value
    if not (plain and param.group(1) is None and _BOUNDARY.fullmatch(value)):
        raise _Refused(400, "the upload's multipart boundary is not a plain one")
    head = email.parser.BytesParser(policy=email.policy.HTTP).parsebytes(
        _multipart_head(value), headersonly=True
    )
    if head.get_boundary() != value:
        raise _Refused(400, "the upload's multipart boundary is not a plain one")
    return value


def _prescan(ctype: str, body: bytes) -> str:
    """Refuse a multipart body the upload form never sends, before the email parser — whose cost
    grows faster than the body on exactly these shapes — ever sees it; return the boundary it
    was split on, the one the parser must use.

    Refused: a boundary that is not ONE plain parameter (:func:`_boundary`); more than
    :data:`MAX_PARTS` parts; a part whose header block runs past :data:`MAX_PART_HEADER_BYTES` or
    never ends; a part that is itself split into parts — ``multipart/*``, or ``message/*`` (the
    parser reads a message part's body as a message, which may be multipart). A part's type is
    taken as the email parser itself reads that part's header block, so an encoded word or a
    folded line reads the same to both. Every delimiter but a closing one opens a part — the LAST
    one too when no closing delimiter follows (the parser reads that part to the end)."""
    boundary = _boundary(ctype)
    parts = [p for p in body.split(b"--" + boundary.encode("ascii"))[1:] if not p.startswith(b"--")]
    if len(parts) > MAX_PARTS:
        raise _Refused(400, "the upload carried too many parts")
    for part in parts:
        end = part.find(b"\r\n\r\n")
        if end < 0 or end > MAX_PART_HEADER_BYTES:
            raise _Refused(400, "an upload part's headers are too long or unfinished")
        line = _DELIMITER_LINE.match(part)
        head = part[line.end() if line else 0 : end + 4]
        kind = email.parser.BytesParser(policy=email.policy.HTTP).parsebytes(head, headersonly=True)
        if kind.get_content_maintype() in ("multipart", "message"):
            raise _Refused(400, "an upload part may not itself hold parts")
    return boundary


def check_json_type(ctype: str) -> None:
    """A studio call is JSON, and says so — asked before its body is read."""
    if ctype.split(";", 1)[0].strip().lower() != "application/json":
        raise _Refused(415, "a studio call must be application/json")


def json_fields(raw: bytes, *, preview: bool) -> dict[str, Any]:
    """A studio API call's body: one small JSON object (``Content-Type: application/json``,
    the form cap) whose values are strings, passed whole as the form path passes them (each
    action caps its own field). A PREVIEW may also carry a flag (``example``) and a list of
    two short dates (``window``). Anything else is refused by name before the lock is taken
    — never read as a missing field (a ``"title": true`` once cleared the title).

    A field named TWICE is refused too ("a request field is repeated"), a preview's included:
    the form door keeps the first of a repeated field, and the JSON door kept the last, so
    ``{"show": "off", "show": "on"}`` turned a switch ON. That is consistency, not a browser
    defence — no browser page can send it (a cross-site JSON POST is refused, its preflight
    405, and the studio's script builds an object): it holds the two doors to ONE rule
    against a client that sends no fetch headers (attacks SKC1-08, SK8L-04)."""
    try:
        text = raw.decode("utf-8") or "{}"
        if json_too_deep(text):  # R-110 D2: never a RecursionError (HTTP 500 on 3.10)
            raise ValueError("nested too deep")
        data = json.loads(text, object_pairs_hook=_no_repeat)
    except (UnicodeDecodeError, ValueError, RecursionError) as exc:
        raise _Refused(400, "the request body is not JSON") from exc
    if not isinstance(data, dict):
        raise _Refused(400, "the request body must be a JSON object")
    out: dict[str, Any] = {}
    for key, value in data.items():
        if not isinstance(key, str) or len(key) > 32:
            raise _Refused(400, "a request field name is not valid")
        flag = isinstance(value, bool) or value is None
        pair = (
            isinstance(value, list)
            and len(value) <= 2
            and all(isinstance(v, str) and len(v) <= 40 for v in value)
        )
        if not (isinstance(value, str) or (preview and (flag or pair))):
            raise _Refused(400, "a request field is not a string")
        out[key] = list(value) if isinstance(value, list) else value
    return out


def _no_repeat(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """A JSON object's ``object_pairs_hook``: the object, or a refusal when a key is repeated."""
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise _Refused(400, "a request field is repeated")
        out[key] = value
    return out
