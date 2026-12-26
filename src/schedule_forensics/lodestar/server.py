"""LODESTAR's local web server — the standard library's ``http.server``, nothing else (ADR-0539).

LODESTAR is the One-Pager Timeline and the One-Pager Compare as a program of their own, shared as
ONE file that needs nothing but Python. So it cannot use Polaris²'s FastAPI stack: this module
is the whole server, and it is a thin adapter — every route calls the SAME action
(:mod:`schedule_forensics.web.onepager_actions`) and renders the SAME page body Polaris² does.

Security is Polaris²'s policy, imported rather than copied (:mod:`schedule_forensics.web.security`),
plus what a standard-library server needs on top — each item measured by ADR-0539's red team:

* **HTTP/1.0 framing, and every refusal closes the connection.** On HTTP/1.1 keep-alive a
  refused request whose body was never read left that body on the socket, where it was parsed as
  the NEXT request — past the Host and CSRF gates. A ``Transfer-Encoding`` (chunked) body is
  refused outright: this server never de-chunks.
* **Size before bytes.** A POST's ``Content-Length`` is checked against the cap BEFORE anything
  is read (``rfile.read(n)`` allocates ``n`` up front), then the body is read in chunks, against
  a deadline for the WHOLE body — and read and parsed BEFORE the state lock is taken, so a client
  that stalls or trickles its body holds up no other request — save one kind: a list-slot upload
  LARGER than 20 MB plus framing (a schedule may be 64 MB) takes the one-schedule-at-a-time gate
  BEFORE its body is read, so while a client trickles such a body, every other upload that size
  or a schedule is refused by name, for as long as the body may take — up to about
  :data:`BODY_DEADLINE_S` + :data:`TIMEOUT_S` (90 s as shipped), not the larger of the two: the
  deadline is checked as each chunk lands, so a read already waiting when it passes waits out
  the socket's :data:`TIMEOUT_S` first. Measured with the deadline at 1 s and the timeout at
  2 s (2026-12-04): a client that trickled to the deadline held the gate 1.00 s and was answered
  408; one that trickled 0.9 s and then fell silent held it 2.81 s, until its read timed out; a
  second such body meanwhile was refused at once, and the gate was free after each. Each
  route's cap is fixed by its route before a byte is read — the list routes the schedule cap,
  the risk register and a restore 20 MB — plus the multipart framing, so a file just over the
  file cap reaches the route and is refused by name on its page; a body past even that is
  refused unread, with the page's frame (the credit and the marking), never a bare document
  (ADR-0539's review, UILD-4). A path that ends ``/upload`` and is no upload route is refused
  before its body is read.
* **A multipart upload is pre-scanned** — a few parts, each with short headers, none that is
  itself split into parts (``multipart/*`` or ``message/*``, as the email parser reads the part's
  own headers) — or it is refused before the email parser sees it: its cost grows faster than
  the body on exactly those shapes. The boundary is ONE plain RFC 2046 parameter, and the parser
  is handed that boundary in a header rebuilt from it, never the client's header, which it would
  read its own way (review SLA-1: a duplicated, quoted or commented boundary split differently).
* **Host is exactly this server** — ``127.0.0.1:<port>`` or ``localhost:<port>`` — a stricter
  form of the SEC-3 DNS-rebinding allowlist; **SEC-2's cross-site gate** on every POST.
* **Static files come from a fixed allowlist loaded at start**, never from a path joined onto a
  request (a filesystem package would serve ``../`` from a joined path).
* **Nothing about a request is logged** — not its path, not its file name (the CUI log rule):
  ``log_message`` / ``log_error`` / ``handle_error`` are silenced, and an unexpected error is a
  generic 500 page. With no console at all (``pythonw``) the server still answers.
* **CSP, nosniff, no-referrer and frame-deny on every response**, including every refusal — the
  standard library's own error pages too (an unknown method, a malformed request line, one
  refused before its version was read: the handler's default version is HTTP/1.0, not the
  standard library's HTTP/0.9, which writes no status line and no header) — and
  ``Cache-Control: no-store`` on every page and export.
* **The cross-site gate is exact.** Without ``Sec-Fetch-Site`` an ``Origin`` must be THIS server
  (``127.0.0.1:<port>`` / ``localhost:<port>``), not any loopback port.
* **A GET from another origin is answered only as a link to a page** (R-L1 (4)): a GET or HEAD
  whose ``Sec-Fetch-Site`` is ``cross-site`` or ``same-site`` is answered only when it is a
  top-level navigation to a document (``Sec-Fetch-Mode: navigate``, ``Sec-Fetch-Dest: document``)
  of a path in :data:`PAGE_PATHS`; every other one — the state, an export, a static file — is
  refused as a cross-site POST is. Such a page cannot READ an answer, but an answer that renders
  the session TAKES the one-shot sentence a refusal left for the analyst. A GET or HEAD with NO
  ``Sec-Fetch-Site`` is refused too when it carries an ``Origin`` that is not this server's own
  (the POST door's rule, :func:`_same_origin`): a browser's WebSocket handshake carries ``Origin``
  and no fetch metadata (Chromium 158, measured: E-07-F1), so a page of another origin was
  answered — and took the sentence — that way. And a request asking to ``Upgrade`` the connection
  (``Upgrade``, or ``Connection: upgrade``) is refused whoever sends it: LODESTAR speaks no
  WebSocket, and no page of its own sends one (measured in Chromium: 0 of 96 requests). Two
  limits, named: a request with no fetch metadata and NO ``Origin`` is answered as before — a
  program on this machine sends that, and so does a browser that sends no fetch metadata for
  another site's image or link (LS-V1-X1, measured: answered, and the sentence taken); and a link
  from another site to a page opens it, and that page shows the sentence in its own window.
* **A studio call that names a field twice is refused** — the form door keeps the first of a
  repeated field, so the JSON door may not keep the last (one rule for both doors).
* **No socket is made here** — the listening socket is the standard server's own — so the Law-1
  transport census (``tests/ai/test_txlog_law1.py``) sees no new network site; only its options
  before the bind are this module's (:func:`_bind_options`: no ``SO_REUSEADDR`` on Windows).
"""

from __future__ import annotations

import datetime as dt
import email.parser
import email.policy
import http.server
import json
import os
import re
import socket
import socketserver
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from importlib.resources import files
from typing import Any
from urllib.parse import parse_qs, urlsplit

from schedule_forensics.lodestar import intake, mpp_bridge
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
from schedule_forensics.reports.schedule_read import MAX_SCHEDULE_BYTES
from schedule_forensics.reports.session_payload import json_too_deep
from schedule_forensics.reports.tableset import TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import lodestar_actions as studio_actions
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web.lodestar_history import History
from schedule_forensics.web.lodestar_launch import lodestar_launch_html
from schedule_forensics.web.lodestar_schedule import Part, digest
from schedule_forensics.web.lodestar_shell import NAME, lodestar_page, marking, stopped_page
from schedule_forensics.web.lodestar_studio import (
    PAGES,
    deck_blob,
    source_line,
    studio_page,
    studio_state,
)
from schedule_forensics.web.onepager import onepager_deck, onepager_template
from schedule_forensics.web.onepager_common import data_date as _dd_data_date
from schedule_forensics.web.onepager_common import data_date_basis, timeline_doc
from schedule_forensics.web.onepager_compare import onepager_compare_deck
from schedule_forensics.web.security import _SECURITY_HEADERS, _csrf_safe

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
#: Every other POST is a small form (a title, two dates, a link's two keys).
MAX_FORM_BYTES = 64 * 1024
#: A connection that sends nothing for this long is dropped...
TIMEOUT_S = 30
#: ...and a request body that has not arrived IN FULL by then is refused (a trickle of one byte
#: every few seconds would otherwise hold its thread for as long as it liked).
BODY_DEADLINE_S = 60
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
    "Schedule not loaded — another schedule is being read right now, and LODESTAR reads one at a "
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

#: The ONLY static files LODESTAR serves (ADR-0543, LODESTAR 2.0 — none of Polaris²'s but ONE:
#: ``printguard.js``, ADR-0566's print guard, shared so both programs keep one rule): the view
#: switch (pre-paint), the A1 design tokens and the studio's styles, the slide's painter, the
#: studio's controller, the launch page's script and styles, the vendored fonts and their licence,
#: and the icon. Loaded once, at start, from the package (inside the .pyz or on disk alike); a name
#: is looked up EXACTLY — never joined onto a path — and anything else under /static/ is a 404.
STATIC_ASSETS: dict[str, str] = {
    "printguard.js": "text/javascript; charset=utf-8",
    "lodestar_view.js": "text/javascript; charset=utf-8",
    "lodestar_slide.js": "text/javascript; charset=utf-8",
    "lodestar_studio.js": "text/javascript; charset=utf-8",
    "lodestar_launch.js": "text/javascript; charset=utf-8",
    "lodestar_tokens.css": "text/css; charset=utf-8",
    "lodestar_studio.css": "text/css; charset=utf-8",
    "lodestar_launch.css": "text/css; charset=utf-8",
    "lodestar.ico": "image/x-icon",
    "fonts/LICENSE-fonts.txt": "text/plain; charset=utf-8",
    "fonts/space-grotesk-latin-500-normal.woff2": "font/woff2",
    "fonts/space-grotesk-latin-600-normal.woff2": "font/woff2",
    "fonts/space-grotesk-latin-700-normal.woff2": "font/woff2",
    "fonts/ibm-plex-sans-latin-400-normal.woff2": "font/woff2",
    "fonts/ibm-plex-sans-latin-500-normal.woff2": "font/woff2",
    "fonts/ibm-plex-sans-latin-600-normal.woff2": "font/woff2",
    "fonts/ibm-plex-sans-latin-700-normal.woff2": "font/woff2",
    "fonts/ibm-plex-mono-latin-400-normal.woff2": "font/woff2",
    "fonts/ibm-plex-mono-latin-500-normal.woff2": "font/woff2",
    "fonts/ibm-plex-mono-latin-600-normal.woff2": "font/woff2",
    "fonts/ibm-plex-mono-latin-700-normal.woff2": "font/woff2",
}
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


#: The PAGES a page of another origin may still open with a link (R-L1 (4); attack SK8L-01) — the
#: root's redirect, the launch screen and the two studios — and nothing else: a navigation to the
#: state, an export or a static file from another origin is refused (``_Handler._gate``).
PAGE_PATHS: frozenset[str] = frozenset({"/", "/launch", *(route for route, *_ in PAGES.values())})
#: The ``Sec-Fetch-Site`` values a GET is answered on whatever it asks for: this page's own, an
#: address typed or a bookmark (``none``), and none sent at all (the Origin line judges that one).
#: Every OTHER value is a request a page of ANOTHER origin made the browser send — ``cross-site``,
#: ``same-site``, and any value the gate does not know (LS-V2-G1: such a value passed).
_OWN_SITES = frozenset({"", "same-origin", "none"})


def _bind_options(os_name: str) -> tuple[tuple[int, int, int], ...]:
    """The ``(level, option, value)`` set on the listening socket BEFORE it is bound — the ONE
    place (R-L1 (6)). On POSIX, ``SO_REUSEADDR`` 1 (what ``http.server`` always set: a port left
    in TIME_WAIT can be bound again at once). On Windows, NOT ``SO_REUSEADDR`` — there it lets a
    SECOND socket bind the very port a live LODESTAR listens on, another account's too — and
    ``SO_EXCLUSIVEADDRUSE`` 1 (Microsoft Learn, "Using SO_REUSEADDR and SO_EXCLUSIVEADDRUSE": "All
    server applications must set SO_EXCLUSIVEADDRUSE"). Its one cost — a port so held is not
    bound again at once after close — is harmless: ``__main__`` falls back to a free port. The
    constant exists only on Windows' Python; elsewhere a stand-in marks its place (only a test asks
    for the Windows set there, and it is never applied to a socket)."""
    if os_name == "nt":
        exclusive = getattr(socket, "SO_EXCLUSIVEADDRUSE", ~socket.SO_REUSEADDR)
        return ((socket.SOL_SOCKET, exclusive, 1),)
    return ((socket.SOL_SOCKET, socket.SO_REUSEADDR, 1),)


def _no_repeat(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """A JSON object's ``object_pairs_hook``: the object, or a refusal when a key is repeated."""
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise _Refused(400, "a request field is repeated")
        out[key] = value
    return out


def _landing(action: str, page: str, form: dict[str, str]) -> str:
    """The fragment a form route's redirect lands on (``""`` for none)."""
    if action == "mapping":
        slot = "" if page == "timeline" else form.get("slot", "")
        return _FIELDS_LANDING.get((page, slot), "")
    return _LANDING.get(action, "")


def load_assets() -> dict[str, tuple[bytes, str]]:
    """Every allowlisted static file's bytes and type — read once, from the package."""
    static = files("schedule_forensics.web").joinpath("static")
    out: dict[str, tuple[bytes, str]] = {}
    for name, ct in STATIC_ASSETS.items():
        node = static
        for part in name.split("/"):  # a sub-path one segment at a time: any Traversable takes it
            node = node.joinpath(part)
        out[name] = (node.read_bytes(), ct)
    return out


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


def _safe_header(value: str) -> str:
    """A header value that can be sent: no CR or LF (no header injection) and Latin-1 only."""
    if "\r" in value or "\n" in value:
        raise ValueError("header value carries a line break")
    value.encode("latin-1")
    return value


class LodestarServer(http.server.ThreadingHTTPServer):
    """The standard threading server, bound to 127.0.0.1 only, with the host-name lookup
    ``HTTPServer.server_bind`` performs (``getfqdn``) skipped, its socket's options before the
    bind :func:`_bind_options`'s (never ``SO_REUSEADDR`` on Windows), and every error kept off
    the console."""

    daemon_threads = True
    #: ``socketserver`` would set ``SO_REUSEADDR`` itself; :meth:`server_bind` sets the options
    allow_reuse_address = False

    def __init__(self, port: int, state: LodestarState, today: dt.date | None = None) -> None:
        self.state = state
        self.today = today
        self.assets = load_assets()
        #: ONE schedule upload at a time — its body (when it is larger than today's upload cap),
        #: its conversion and its XML parse (G31, G46 g); taken without waiting, never queued
        self.gate = threading.Lock()
        #: each slot's generation (:data:`SLOTS`): it moves on EVERY committed replacement of that
        #: slot's document — counted here, under the session lock, by identity before and after
        #: each action, so no writer is missed — and never goes back (G31, G46 f)
        self.generations: dict[str, int] = dict.fromkeys(SLOTS, 0)
        super().__init__(("127.0.0.1", port), _Handler)

    def server_bind(self) -> None:
        # the OS name is read at bind time (a test reads the Windows set on any platform)
        for level, option, value in _bind_options(os.name):
            self.socket.setsockopt(level, option, value)
        socketserver.TCPServer.server_bind(self)  # the bind itself, as the standard server does
        host, port = self.server_address[:2]
        self.server_name = str(host)
        self.server_port = int(port)

    def handle_error(self, request: object, client_address: object) -> None:
        """Say nothing: a traceback could carry a file name or a task name (the CUI log rule)."""

    @property
    def origin_hosts(self) -> frozenset[str]:
        return frozenset({f"127.0.0.1:{self.server_port}", f"localhost:{self.server_port}"})


class _Handler(http.server.BaseHTTPRequestHandler):
    """One request. HTTP/1.0 on purpose (see the module docstring) — never raise it."""

    protocol_version = "HTTP/1.0"
    #: What a request line refused BEFORE its version is read is answered as (a malformed line,
    #: ``HTTP/2.0``, an HTTP/0.9 ``GET /x``): the standard library's ``HTTP/0.9`` writes neither a
    #: status line nor a header — so no CSP, nosniff or frame-deny (review SLA-3).
    default_request_version = "HTTP/1.0"
    timeout = TIMEOUT_S
    server: LodestarServer
    server_version = NAME
    sys_version = ""
    #: the header names this response has sent so far, and whether it is Quit's
    _sent: set[str]
    _quit: bool = False

    # ── silence: nothing about a request reaches a console or a log ──
    def log_message(self, format: str, *args: object) -> None:
        return

    def log_error(self, format: str, *args: object) -> None:
        return

    # ── the security headers on EVERY response — the standard library's own error pages too
    # (an unknown method, a malformed request line, a too-long URI): whatever sends the headers,
    # what it did not send itself is added before the headers end ──
    def send_response(self, code: int, message: str | None = None) -> None:
        self._sent = set()
        super().send_response(code, message)

    def send_header(self, keyword: str, value: str) -> None:
        sent: set[str] = getattr(self, "_sent", set())
        sent.add(keyword.lower())
        super().send_header(keyword, value)

    def end_headers(self) -> None:
        sent: set[str] = getattr(self, "_sent", set())
        for key, value in {**_SECURITY_HEADERS, "Cache-Control": "no-store"}.items():
            if key.lower() not in sent:
                super().send_header(key, value)
        super().end_headers()

    def do_GET(self) -> None:
        self._dispatch("GET")

    def do_HEAD(self) -> None:
        self._dispatch("HEAD")

    def do_POST(self) -> None:
        self._dispatch("POST")

    def do_PUT(self) -> None:
        self._dispatch("PUT")

    def do_DELETE(self) -> None:
        self._dispatch("DELETE")

    def do_PATCH(self) -> None:
        self._dispatch("PATCH")

    def do_OPTIONS(self) -> None:
        self._dispatch("OPTIONS")

    # ── the one dispatcher: gates in a fixed order, then the route, then the reply ──
    def _dispatch(self, method: str) -> None:
        self._quit = False
        try:
            self._gate(method)
            reply = self._route(method)
        except _Refused as refused:
            self.close_connection = True
            reply = self._refusal(refused)
        except Exception:
            self.close_connection = True
            reply = _Reply(500, b"LODESTAR hit an unexpected error.", "text/plain; charset=utf-8")
        self._send(reply, head_only=method == "HEAD")
        if self._quit:
            # only now, with the "stopped" page written and flushed, does the server stop
            self.close_connection = True
            threading.Thread(target=self.server.shutdown, daemon=True).start()

    def _refusal(self, refused: _Refused) -> _Reply:
        """A refusal's reply: its reason as JSON — except a body too large on an upload route,
        or a schedule upload while another is read (429). A person meets those by choosing a
        file in the page's own form, so each is that page's FRAME (the credit, the CURRENT marking
        top and bottom) with its sentence — the route's own kind and cap — and a way back, still
        unread (review UILD-4; G46 d)."""
        path = urlsplit(self.path).path
        page = _UPLOAD_PAGES.get(path)
        if refused.status not in (413, 429) or page is None:
            return _json_error(refused.reason, refused.status)
        sentence = refused.reason
        if refused.status == 413:
            kind = _UPLOAD_KINDS[path]
            cap = (_CAPS[kind] - MULTIPART_FRAMING_BYTES) // (1024 * 1024)
            sentence = f"{_NOT_DONE[kind]} — the upload is over the {cap} MB cap."
        if self._wants_json():
            # the studio posted the file with fetch: it shows the page's own sentence
            return _json_error(sentence, refused.status)
        back, name = page
        body = (
            f'<div class="notice warn" role=alert>{sentence}</div>'
            f'<p><a href="{back}">Back to the {name}</a></p>'
        )
        unclassified = self.server.state.unclassified
        page_html = lodestar_page(name, body, path=back, unclassified=unclassified)
        return _Reply(refused.status, page_html.encode("utf-8"), _HTML)

    def _gate(self, method: str) -> None:
        host = self.headers.get("Host", "").strip().lower()
        if host not in self.server.origin_hosts:
            raise _Refused(400, "invalid host header")
        if method not in ("GET", "HEAD", "POST"):
            raise _Refused(405, "method not allowed")
        if "Transfer-Encoding" in self.headers:
            raise _Refused(400, "chunked request bodies are not accepted")
        if method == "POST":
            fetch_site, origin = self.headers.get("Sec-Fetch-Site"), self.headers.get("Origin")
            if not (
                _csrf_safe(fetch_site, origin)
                and _same_origin(fetch_site, origin, self.server.origin_hosts)
            ):
                raise _Refused(403, "cross-site request refused")
        elif not self._may_get():
            raise _Refused(403, "cross-site request refused")

    def _may_get(self) -> bool:
        """A GET or HEAD a page of ANOTHER origin made the browser send (``Sec-Fetch-Site``
        ``cross-site`` / ``same-site``, or a value the gate does not know — LS-V2-G1: fail closed)
        is answered only as a top-level navigation to a document
        of a page (:data:`PAGE_PATHS`) — a link followed; never an image, a script, a ``fetch``,
        a frame, or a navigation to the state, an export or a static file (R-L1 (4); SK8L-01).
        A request asking to ``Upgrade`` the connection is refused whoever sends it, and one with
        NO ``Sec-Fetch-Site`` whose ``Origin`` is not this server's own is refused as the POST
        door refuses it (:func:`_same_origin`) — a browser's WebSocket handshake from another
        origin carries exactly that, and no fetch metadata (E-07-F1). ``same-origin``, ``none``,
        and NO ``Sec-Fetch-Site`` with no ``Origin`` pass, as before: the last is a named limit —
        a program on this machine, or a browser that sends no fetch metadata for another site's
        image or link (LS-V1-X1), can still take the one-shot sentence."""
        connection = (self.headers.get("Connection") or "").lower().split(",")
        if "Upgrade" in self.headers or "upgrade" in (token.strip() for token in connection):
            return False
        site = (self.headers.get("Sec-Fetch-Site") or "").strip().lower()
        if not site and not _same_origin(
            None, self.headers.get("Origin"), self.server.origin_hosts
        ):
            return False
        if site in _OWN_SITES:
            return True
        # ``cross-site``, ``same-site`` — and any value the gate does not know, judged like a
        # foreign one (LS-V2-G1: it failed OPEN; no browser sends another today)
        mode = (self.headers.get("Sec-Fetch-Mode") or "").strip().lower()
        dest = (self.headers.get("Sec-Fetch-Dest") or "").strip().lower()
        path = urlsplit(self.path).path
        return mode == "navigate" and dest == "document" and path in PAGE_PATHS

    def _body(self, cap: int) -> bytes:
        raw = self.headers.get("Content-Length")
        if raw is None or not raw.strip().isdecimal():
            raise _Refused(411, "a POST needs a Content-Length")
        size = int(raw)
        if size > cap:
            limit = f"{cap // (1024 * 1024)} MB" if cap >= 1024 * 1024 else f"{cap // 1024} KB"
            raise _Refused(413, f"request too large (over {limit})")
        chunks: list[bytes] = []
        left = size
        deadline = time.monotonic() + BODY_DEADLINE_S
        while left > 0:
            chunk = self.rfile.read1(min(left, 65536))
            if not chunk:
                raise _Refused(400, "the request body ended early")
            if time.monotonic() > deadline:
                raise _Refused(408, "the request body took too long to arrive")
            chunks.append(chunk)
            left -= len(chunk)
        return b"".join(chunks)

    def _form(self) -> dict[str, str]:
        body = self._body(MAX_FORM_BYTES).decode("utf-8", "replace")
        return {k: v[0] for k, v in parse_qs(body, keep_blank_values=True).items()}

    def _upload(self) -> tuple[dict[str, str], str | None, bytes]:
        """``(fields, file name, file bytes)`` of a multipart form — parsed by the standard
        library's email parser (round-trip-exact on binary workbooks, ADR-0539 measured) — under
        its ROUTE's body cap (G31)."""
        ctype = self.headers.get("Content-Type", "")
        if not ctype.lower().startswith("multipart/form-data"):
            raise _Refused(400, "an upload must be multipart/form-data")
        kind = _UPLOAD_KINDS.get(urlsplit(self.path).path, "")
        body = self._body(_CAPS.get(kind, UPLOAD_BODY_CAP))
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

    def _dates(self, page: str = "timeline") -> tuple[dt.date, dt.date]:
        """``(data date, prepared)`` of ``page``: the data date is the operator's when set, else
        the status date of the schedule that page draws (DD, R-84 (3); Compare: the later of the
        two, LODESTAR 2.6), else
        the clock; ``prepared`` is the clock — the server's fixed one when a test gave it one,
        else the computer's date. ONE setting for both pages, a per-page default (R-88 L4)."""
        st = self.server.state
        clock = self.server.today or dt.date.today()
        return _dd_data_date(st, page, clock), clock

    def _route(self, method: str) -> _Reply:
        path = urlsplit(self.path).path
        st = self.server.state
        if method == "POST":
            if path.endswith("/upload"):
                return self._upload_route(path)
            # the body is read and parsed BEFORE the lock: a slow client holds up only itself
            body: dict[str, str] = {}
            preview: dict[str, Any] = {}
            if path.startswith("/api/"):
                preview = self._json_body(preview=path == "/api/preview")
                body = {k: v for k, v in preview.items() if isinstance(v, str)}
            else:
                body = self._form()
            with st.lock:
                before = _slots(st)
                try:
                    if path.startswith("/api/"):
                        return self._api(path, body, preview)
                    return self._post(path, body)
                finally:
                    self._count(before)
        if method in ("GET", "HEAD"):
            if path == "/" or path == "":
                return _redirect("/onepager")
            if path.startswith("/static/") or path == "/favicon.ico":
                # /favicon.ico is LODESTAR's own icon (ADR-0541), not Polaris²'s; a static name is
                # looked up EXACTLY in the allowlist — never joined onto a filesystem path
                name = "lodestar.ico" if path == "/favicon.ico" else path[len("/static/") :]
                asset = self.server.assets.get(name)
                if asset is None:
                    return _Reply(404, b"not found", "text/plain; charset=utf-8")
                return _Reply(200, asset[0], asset[1], (("Cache-Control", "no-cache"),))
            with st.lock:
                return self._get(path)
        raise _Refused(405, "method not allowed")

    def _upload_route(self, path: str) -> _Reply:
        """An upload (G31): its route's cap, fixed before a byte is read; for a list slot the
        kind told by the bytes (:mod:`~schedule_forensics.lodestar.intake`) — a workbook down
        today's path, a schedule read OUTSIDE the session lock on this very thread (whose errors
        are silenced: no worker thread), ONE at a time, and committed only if its slot was not
        replaced since the request BEGAN: every slot's generation is taken before a byte of the
        body is read and the slot's compared at the commit, so a change made while the body
        arrived refuses it as one made while it was read does (the lead's ruling on G31,
        2026-12-04). The gate is never waited for, and released on every path."""
        if not self.headers.get("Content-Type", "").lower().startswith("multipart/form-data"):
            raise _Refused(400, "an upload must be multipart/form-data")
        kind = _UPLOAD_KINDS.get(path)
        if kind is None:
            raise _Refused(404, "no upload route here")  # refused before its body is read (G46 c)
        srv, st = self.server, self.server.state
        began: dict[str, int] = {}
        if kind == "list":
            with st.lock:
                # every slot's generation as the request BEGINS, before a byte of its body is
                # read (Compare's slot is named in the form, which only the body carries)
                began = dict(srv.generations)
        raw = self.headers.get("Content-Length", "")
        declared = int(raw) if raw.strip().isdecimal() else 0
        held = False
        try:
            if kind == "list" and UPLOAD_BODY_CAP < declared <= _CAPS[kind]:
                # a body larger than today's cap takes the gate BEFORE it is read: at most one
                # such body is held at a time (G46 g; map M2, H4)
                held = srv.gate.acquire(blocking=False)
                if not held:
                    raise _Refused(429, _BUSY)
            fields, name, data = self._upload()
            page = "compare" if path.startswith("/onepager-compare") else "timeline"
            params = {**fields, "page": page, "kind": kind}
            sniffed = (
                intake.sniff(data, name) if kind == "list" else intake.Sniffed(intake.WORKBOOK)
            )
            if sniffed.kind in (intake.WORKBOOK, intake.REFUSED):
                if held:  # a workbook never holds the gate past its read
                    srv.gate.release()
                    held = False
                return self._commit(page, params, name, data, sniffed.refusal or None)
            if not held:
                held = srv.gate.acquire(blocking=False)
                if not held:
                    raise _Refused(429, _BUSY)
            slot = _slot_of(page, params.get("slot"))
            got = intake.read(data, name, sniffed)  # the conversion and the parse: no lock held
            if isinstance(got, str):
                return self._commit(page, params, name, b"", got)
            held_schedule = (got, digest(data))
            return self._commit(page, params, name, b"", held_schedule, (slot, began[slot]))
        finally:
            if held:
                srv.gate.release()

    def _commit(
        self,
        page: str,
        params: dict[str, str],
        name: str | None,
        data: bytes,
        schedule: tuple[Any, str] | str | None,
        moved: tuple[str, int] | None = None,
    ) -> _Reply:
        """The upload's action, under the session lock: ``schedule`` is ``None`` for today's
        path, a sentence for a refusal, or a schedule with its digest — refused by name when its
        slot's generation moved since its request began (``moved``: the slot and its generation
        then)."""
        st = self.server.state
        with st.lock:
            before = _slots(st)
            try:
                if moved is not None and self.server.generations[moved[0]] != moved[1]:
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
                if self._wants_json():
                    # the studio posts the file with fetch and repaints from the answer
                    return self._studio(landed, reveal=outcome.label is not None, outcome=outcome)
                return _redirect(PAGES[landed][0])
            finally:
                self._count(before)

    def _count(self, before: tuple[OnePagerDoc | None, ...]) -> None:
        """Move the generation of every slot whose document was replaced since ``before`` — the
        ONE place slot generations are counted (G31): it sees every writer, the session lock
        held, and never moves one back."""
        now = _slots(self.server.state)
        for slot, was, doc in zip(SLOTS, before, now, strict=True):
            if doc is not was:
                self.server.generations[slot] += 1

    def _json_body(self, *, preview: bool) -> dict[str, Any]:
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
        ctype = self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
        if ctype != "application/json":
            raise _Refused(415, "a studio call must be application/json")
        raw = self._body(MAX_FORM_BYTES)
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

    def _studio(self, page: str, *, reveal: bool = False, outcome: Any = None) -> _Reply:
        """The page's state as JSON (the regions included) — what every studio call answers."""
        st = self.server.state
        today, made = self._dates(page)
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
        st = self.server.state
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
        if name not in studio_actions.ACTIONS or name == "upload":
            return _json_error(f"no studio action named {name[:24]!r}", 404)
        # a timescale changes no date, so the slide its toast speaks of is the one drawn below
        dates = self._dates(page) if name == "timescale" else None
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
        st = self.server.state
        made = clock = self._dates(page)[1]  # the ONE clock (A4); the data date: the COPY's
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

    def _get(self, path: str) -> _Reply:
        st = self.server.state
        compare_route = path in ("/onepager-compare",) or path.endswith("/onepager-compare")
        today, made = self._dates("compare" if compare_route else "timeline")
        _cls, text = marking(st.unclassified)
        if path == "/launch":
            # the boot screen the program opens on (ADR-0541) — outside the frame
            chosen = st.onepager_today is not None
            pages = tuple(
                (name, d, data_date_basis(st, page, d))
                for name, page, held in (
                    ("Timeline", "timeline", timeline_doc(st) is not None),
                    ("Compare", "compare", st.onepager_current is not None),
                )
                if held
                for d in (self._dates(page)[0],)
            )
            return _html(
                lodestar_launch_html(
                    st, unclassified=st.unclassified, today=today, chosen=chosen, pages=pages
                )
            )
        for page, (route, _label, _icon, _eyebrow) in PAGES.items():
            if path == route:
                return _html(studio_page(st, st.history, page, today, made))
        if path == "/api/state":
            query = parse_qs(urlsplit(self.path).query)
            return self._studio(studio_actions.page_of((query.get("page") or ["timeline"])[0]))
        if path == "/export/pptx/onepager":
            return self._download(actions.onepager_pptx(st, today, text, NAME, made))
        if path == "/export/pptx/onepager-compare":
            return self._download(actions.compare_pptx(st, today, text, NAME, made))
        if path == "/export/pdf/onepager":
            return self._download(actions.onepager_pdf(st, today, text, NAME, made))
        if path == "/export/pdf/onepager-compare":
            return self._download(actions.compare_pdf(st, today, text, NAME, made))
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
                    got = actions.onepager_workbook(st, today, made, NAME)
                else:
                    got = actions.compare_workbook(st, today, made, NAME)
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

    def _wants_json(self) -> bool:
        return "application/json" in self.headers.get("Accept", "")

    def _post(self, path: str, form: dict[str, str]) -> _Reply:
        st = self.server.state
        get = form.get
        if path == "/quit":
            self._quit = True  # the server stops once this page is written (``_dispatch``)
            # every conversion is ended and its folder removed FIRST, so that the page says what
            # is still on disk — a copy of a schedule is never left unmentioned (G33, G47)
            left = mpp_bridge.stop()
            said = tuple(mpp_bridge.left_behind(folder) for folder in left)
            return _html(stopped_page(unclassified=st.unclassified, left_behind=said))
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

    def _send(self, reply: _Reply, *, head_only: bool) -> None:
        try:
            self.send_response(reply.status)
            self.send_header("Content-Type", reply.content_type)
            self.send_header("Content-Length", str(len(reply.body)))
            headers = dict(reply.headers)
            headers.setdefault("Cache-Control", "no-store")
            for key, value in {**_SECURITY_HEADERS, **headers}.items():
                self.send_header(key, _safe_header(value))
            if self.close_connection:
                self.send_header("Connection", "close")
            self.end_headers()
            if not head_only:
                self.wfile.write(reply.body)
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True


def _slots(st: LodestarState) -> tuple[OnePagerDoc | None, ...]:
    """The documents of :data:`SLOTS`, in order."""
    return (st.onepager, st.onepager_prior, st.onepager_current)


def _slot_of(page: str, slot: str | None) -> str:
    """The slot an upload to ``page`` replaces: the Timeline's list, or the Compare slot named
    as ``perform`` reads it (``current`` when none is)."""
    if page != "compare":
        return "onepager"
    return "prior" if (slot or "current").strip().lower() == "prior" else "current"


def _same_origin(fetch_site: str | None, origin: str | None, hosts: frozenset[str]) -> bool:
    """LODESTAR's origin rule ON TOP of Polaris²'s gate (``_csrf_safe``): that gate lets an Origin
    from ANY loopback port through when the browser sends no ``Sec-Fetch-Site`` (and a test
    client's ``testserver``); LODESTAR's own origin is exact, as its Host gate already is."""
    if fetch_site is not None or origin is None:
        return True
    return urlsplit(origin.strip()).netloc.lower() in hosts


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


def serve(port: int = 0, state: LodestarState | None = None) -> LodestarServer:
    """A LODESTAR server bound to 127.0.0.1 (``port`` 0: any free port the system picks)."""
    return LodestarServer(port, state or LodestarState())
