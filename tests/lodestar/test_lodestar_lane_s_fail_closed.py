"""Three doors that failed OPEN now fail CLOSED (LODESTAR 2.5, stage E's fix round, lane S, fixer 2:
R-108 Nd, LS-V2-G1, LS-V2-E1 — each ruled in R-108 / R-110).

R-108 Nd (LAW 1, PRODUCT, measured by fixer 2 on the lane's tree): a marking request naming NEITHER
word — ``xyz``, an empty field, no field — TOGGLED the marking, so it LOWERED a CUI session to
Unclassified. Now it changes nothing and is refused by fixed words; the page's own switch always
sends one of the two words, so nothing a user does moves.

LS-V2-G1: the GET gate let a ``Sec-Fetch-Site`` value it does not know (``cross-origin``, ``xyz``)
through — even with a foreign ``Origin`` the state was answered and the one-shot sentence TAKEN.
Now any value but ``same-origin`` / ``none`` is judged like a foreign one: only a top-level
navigation to a page is answered. No browser sends another value today.

LS-V2-E1 (LAW 1): a format refusal repeated the record's value whole — 100,000 characters reached
the banner and the toast. Now only a short number is repeated (``3``, ``2.9``: the pins of
``tests/reports/test_session_payload_uid.py`` / ``_schedule.py`` stand); anything else is refused by
fixed words.
"""

from __future__ import annotations

import datetime as dt
import html
import io
import json
import re
import socketserver
import threading
import zipfile
from collections.abc import Iterator
from dataclasses import dataclass
from html.parser import HTMLParser

import pytest
from lodestar_probe import ROWS, form, multipart, request, upload

from schedule_forensics.lodestar.server import LodestarServer, LodestarState, serve
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.onepager import parse_numbered_workbook
from schedule_forensics.web.lodestar_actions import MARKING_REFUSED

TODAY = dt.date(2026, 9, 1)
_ONE_SHOT = "Date window not applied"


@dataclass
class Live:
    server: LodestarServer
    state: LodestarState

    @property
    def port(self) -> int:
        return int(self.server.server_port)


@pytest.fixture
def live() -> Iterator[Live]:
    state = LodestarState(onepager_today=TODAY)
    srv = serve(0, state)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield Live(srv, state)
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def _mark(live: Live, marking: str) -> None:
    assert form(live.port, "/marking", {"marking": marking, "next": "/onepager"}).status == 303
    assert live.state.unclassified is (marking == "unclassified")


# ── R-108 Nd: a marking request naming neither word changes nothing ───────────────────────────

#: ``id -> the form's fields`` — every one names neither word.
_UNKNOWN = {
    "another-word": {"marking": "xyz"},
    "secret": {"marking": "secret"},
    "empty": {"marking": ""},
    "no-field": {},
    "a-letter": {"marking": "u"},
}


@pytest.mark.parametrize("session", ["cui", "unclassified"])
@pytest.mark.parametrize("fields", list(_UNKNOWN))
def test_a_marking_form_naming_neither_word_changes_nothing(
    live: Live, fields: str, session: str
) -> None:
    """LAW 1 (R-108 Nd): the form route, scripting off — a CUI session stays CUI (it was LOWERED),
    an Unclassified one stays Unclassified; no step is logged."""
    _mark(live, session)
    steps = len(live.state.history.past)
    got = form(live.port, "/marking", {**_UNKNOWN[fields], "next": "/onepager"})
    assert got.status == 303
    assert live.state.unclassified is (session == "unclassified")
    assert len(live.state.history.past) == steps


@pytest.mark.parametrize("session", ["cui", "unclassified"])
@pytest.mark.parametrize("fields", list(_UNKNOWN))
def test_a_marking_call_naming_neither_word_is_refused_by_name(
    live: Live, fields: str, session: str
) -> None:
    """The scripted route (``POST /api/marking``): nothing changed, and the toast says so in fixed
    words (nothing of the request repeated)."""
    _mark(live, session)
    got = request(
        live.port,
        "POST",
        "/api/marking",
        body=json.dumps({"page": "timeline", **_UNKNOWN[fields]}).encode(),
        headers=[("Content-Type", "application/json")],
    )
    assert got.status == 200, got.body[:200]
    answer = json.loads(got.body)
    assert answer["toast"] == {"text": MARKING_REFUSED, "status": "warn"}
    assert answer["marking"]["cls"] == session
    assert live.state.unclassified is (session == "unclassified")


def test_the_refusal_names_the_two_words_and_echoes_nothing() -> None:
    assert "{" not in MARKING_REFUSED and "Nothing changed" in MARKING_REFUSED
    assert "CUI" in MARKING_REFUSED and "Unclassified" in MARKING_REFUSED


@pytest.mark.parametrize("word", ["cui", "unclassified", " CUI ", "Unclassified"])
def test_the_two_words_still_switch_the_marking(live: Live, word: str) -> None:
    """The controls: the analyst's switch is untouched — either word, as the page's own forms send
    it (and with the case and spaces the route has always forgiven), sets the marking."""
    want = word.strip().lower() == "unclassified"
    _mark(live, "unclassified" if not want else "cui")
    assert form(live.port, "/marking", {"marking": word, "next": "/onepager"}).status == 303
    assert live.state.unclassified is want


class _Banner(HTMLParser):
    """A page's banner (``#lsBanner``): its text and the KIND of its notice — the first element's
    class and role (a warning is ``aismat-toast--warn`` / ``alert``, a pass ``--pass`` /
    ``status``: ``web/lodestar_studio.toast_html``)."""

    def __init__(self, page: str) -> None:
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.text = ""
        self.kind: tuple[str | None, str | None] | None = None
        self.feed(page)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.depth:
            if self.kind is None:
                got = dict(attrs)
                self.kind = (got.get("class"), got.get("role"))
            self.depth += 1
        elif ("id", "lsBanner") in attrs:
            self.depth = 1

    def handle_endtag(self, tag: str) -> None:
        if self.depth:
            self.depth -= 1

    def handle_data(self, data: str) -> None:
        if self.depth:
            self.text += data


_PAGES = {"timeline": "/onepager", "compare": "/onepager-compare"}


@pytest.mark.parametrize("session", ["cui", "unclassified"])
@pytest.mark.parametrize("landed", list(_PAGES))
@pytest.mark.parametrize("fields", list(_UNKNOWN))
def test_a_marking_form_naming_neither_word_says_so_on_the_landed_page(
    live: Live, fields: str, landed: str, session: str
) -> None:
    """R-113 (2): the form route with scripting off SAYS the refusal — the page the form lands on
    (its ``next``: the Timeline or Compare) carries :data:`MARKING_REFUSED` on its banner, as a
    WARNING, once; the other page's banner stays empty. A request that changes nothing must not
    look, on either route, as if it did (the scripted route's toast:
    :func:`test_a_marking_call_naming_neither_word_is_refused_by_name`). Seen red before the fix:
    the landed banner was empty."""
    _mark(live, session)
    for path in _PAGES.values():  # nothing waiting on either page
        request(live.port, "GET", path)
    got = form(live.port, "/marking", {**_UNKNOWN[fields], "next": _PAGES[landed]})
    assert got.status == 303 and got.headers.get("location") == _PAGES[landed]
    assert live.state.unclassified is (session == "unclassified")  # nothing changed
    other = _PAGES["compare" if landed == "timeline" else "timeline"]
    assert _Banner(request(live.port, "GET", other).text).text == ""
    banner = _Banner(request(live.port, "GET", _PAGES[landed]).text)
    assert banner.text.strip() == MARKING_REFUSED
    assert banner.kind == ("aismat-toast aismat-toast--warn", "alert"), banner.kind
    # one-shot, like every banner sentence: the next view no longer shows it
    assert _Banner(request(live.port, "GET", _PAGES[landed]).text).text == ""


@pytest.mark.parametrize("word", ["cui", "unclassified"])
def test_a_marking_form_naming_a_word_lands_with_no_refusal(live: Live, word: str) -> None:
    """The control: the switch's own two words land on a page whose banner carries no refusal."""
    _mark(live, "unclassified" if word == "cui" else "cui")
    request(live.port, "GET", "/onepager")
    assert form(live.port, "/marking", {"marking": word, "next": "/onepager"}).status == 303
    assert MARKING_REFUSED not in _Banner(request(live.port, "GET", "/onepager").text).text


# ── LS-V2-G1: a Sec-Fetch-Site value the gate does not know is a foreign one ─────────────────


def _leave_the_sentence(live: Live) -> None:
    window = {"start": "2027-05-01", "end": "2027-01-01", "action": "apply"}
    assert form(live.port, "/onepager-compare/window", window).status == 303
    assert (live.state.onepager_compare_msg or "").startswith(_ONE_SHOT)


_STRANGE_SITES = ["cross-origin", "xyz", "same-site-ish", "*"]


@pytest.mark.parametrize("origin", ["foreign", "no-origin"])
@pytest.mark.parametrize("site", _STRANGE_SITES)
@pytest.mark.parametrize(
    "path", ["/api/state?page=compare", "/onepager-compare", "/export/xlsx/onepager"]
)
def test_an_unknown_fetch_site_value_is_refused_like_a_foreign_one(
    live: Live, site: str, origin: str, path: str
) -> None:
    """LS-V2-G1: ``Sec-Fetch-Site`` of a value the gate does not know, on a fetch (no navigation):
    403, and the analyst's one-shot sentence still waits (it was TAKEN, answered 200)."""
    _leave_the_sentence(live)
    headers = [("Sec-Fetch-Site", site), ("Sec-Fetch-Mode", "cors"), ("Sec-Fetch-Dest", "empty")]
    if origin == "foreign":
        headers.append(("Origin", "http://evil.example"))
    got = request(live.port, "GET", path, headers=headers)
    assert got.status == 403, (got.status, got.body[:120])
    assert (live.state.onepager_compare_msg or "").startswith(_ONE_SHOT)


@pytest.mark.parametrize("site", _STRANGE_SITES)
def test_an_unknown_fetch_site_value_may_still_open_a_page_by_a_link(live: Live, site: str) -> None:
    """Judged like a foreign one — not more strictly: a top-level navigation to a PAGE is answered,
    as a link from another site is (the named limit, ``_may_get``)."""
    headers = [
        ("Sec-Fetch-Site", site),
        ("Sec-Fetch-Mode", "navigate"),
        ("Sec-Fetch-Dest", "document"),
    ]
    assert request(live.port, "GET", "/onepager", headers=headers).status == 200
    assert request(live.port, "GET", "/api/state?page=compare", headers=headers).status == 403


@pytest.mark.parametrize("site", ["same-origin", "none", "SAME-ORIGIN"])
def test_the_pages_own_fetch_metadata_is_still_answered(live: Live, site: str) -> None:
    """The controls: the page's own requests and an address typed are answered as before."""
    headers = [("Sec-Fetch-Site", site), ("Sec-Fetch-Mode", "cors"), ("Sec-Fetch-Dest", "empty")]
    assert request(live.port, "GET", "/api/state?page=timeline", headers=headers).status == 200


# ── LS-V2-E1: a format refusal never repeats the record's value whole ─────────────────────────


def _record() -> dict[str, object]:
    st = LodestarState()
    st.onepager = parse_numbered_workbook(
        {"Sheet1": [(n, [str(c) for c in row]) for n, row in enumerate(ROWS, 1)]}, "a.xlsx", None
    )
    return dict(json.loads(sp.payload_bytes(sp.build_payload(st, "timeline", program="t"))))


#: ``id -> a format value`` no export writes and no refusal may repeat.
_NOT_REPEATED = {
    "long-text": "Q" * 100_000,
    "marks": "<b>\"Area\" & 'Team'</b>",
    "a-word": "four",
    "a-list": [4],
    "an-object": {"format": 4},
    "a-huge-number": 10**30,
    "a-long-numeral": "4" * 40,
}


@pytest.mark.parametrize("value", list(_NOT_REPEATED))
def test_a_format_refusal_never_repeats_the_records_value(value: str) -> None:
    """LS-V2-E1 (LAW 1): refused by fixed words — none of the value's characters, a bounded
    sentence — at the record door every carrier's JSON goes through."""
    rec = _record()
    root = rec[sp.ROOT]
    assert isinstance(root, dict)
    root["format"] = _NOT_REPEATED[value]
    with pytest.raises(sp.PayloadError) as err:
        sp.parse_payload(json.dumps(rec).encode())
    said = str(err.value)
    # MOVED BY NAME (LODESTAR 2.7, build 2, item 9): format 5 is read too (a Timeline of
    # several schedules); the fixed words name it beside 1, 2 and 4 — still nothing of the value
    # MOVED BY NAME again (LODESTAR 2.8, item 11): WAS "… it reads formats 1, 2, 4 and 5" — 6 too
    # MOVED BY NAME again (LODESTAR 2.8.1, format 7): WAS "… 1, 2, 4, 5 and 6" — 7 is read too
    # lead note: LODESTAR 2.9 reads format 8: WAS "… 4, 5, 6 and 7"
    assert said == (
        # lead note: LODESTAR 2.10 reads format 9: WAS "… 5, 6, 7 and 8"
        "the record names no format this program reads; it reads formats 1, 2, 4, 5, 6, 7, 8 and 9"
    )


def test_a_format_refusal_through_the_restore_route_is_bounded(live: Live) -> None:
    """The same through the program: a PowerPoint whose record names 100,000 characters as its
    format, restored by the plain form — the banner is the fixed sentence, not the value."""
    assert upload(live.port, "/onepager/upload", ROWS, "a.xlsx").status == 303
    deck = request(live.port, "GET", "/export/pptx/onepager").body

    def edit(body: bytes) -> bytes:
        text = body.decode()
        found = re.search(r"(<lodestar[^>]*>)(.*)(</lodestar>)", text, re.S)
        assert found is not None
        rec = json.loads(html.unescape(found.group(2)))
        rec["lodestar"]["format"] = "Q" * 100_000
        new = html.escape(json.dumps(rec), quote=False)
        return (text[: found.start(2)] + new + text[found.end(2) :]).encode()

    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(deck)) as zin, zipfile.ZipFile(out, "w") as zout:
        for member in zin.namelist():
            body = zin.read(member)
            zout.writestr(member, edit(body) if member == "customXml/item1.xml" else body)
    body, ctype = multipart({}, "f.pptx", out.getvalue())
    got = request(
        live.port, "POST", "/onepager/restore/upload", body=body, headers=[("Content-Type", ctype)]
    )
    assert got.status == 303
    assert live.state.onepager_msg == (
        "Nothing restored from f.pptx: the record names no format this program reads; it reads "
        # MOVED BY NAME (LODESTAR 2.7, item 9): format 5 is read too
        # MOVED BY NAME again (LODESTAR 2.8, item 11): WAS "formats 1, 2, 4 and 5." — 6 too
        # MOVED BY NAME again (LODESTAR 2.8.1, format 7): WAS "1, 2, 4, 5 and 6."
        # lead note: LODESTAR 2.9 reads format 8: WAS "4, 5, 6 and 7."
        # lead note: LODESTAR 2.10 reads format 9: WAS "5, 6, 7 and 8."
        "formats 1, 2, 4, 5, 6, 7, 8 and 9."
    )
