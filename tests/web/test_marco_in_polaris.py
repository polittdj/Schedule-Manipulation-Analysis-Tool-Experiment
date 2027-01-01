"""Marco inside Polaris² (ADR-0612): the two One-Pager pages are his, answer for answer.

The claim that carries the most weight is the first one: what Polaris² answers at Marco's addresses
is what Marco's own :class:`~schedule_forensics.web.lodestar_desk.Desk` answers, byte for byte. The
tests in ``tests/lodestar`` hold what the desk says; this file holds that Polaris² adds nothing to
it and loses nothing of it, and then everything that is Polaris²'s alone: one marking, the wipe, the
doors, the converter, the words.
"""

from __future__ import annotations

import datetime as dt
import html
import io
import json
import re
import zipfile
import zlib
from dataclasses import fields, replace
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.ai import Classification
from schedule_forensics.lodestar import intake
from schedule_forensics.web import lodestar_actions as acts
from schedule_forensics.web import lodestar_desk as desk_mod
from schedule_forensics.web import marco, routes_onepager
from schedule_forensics.web.app import create_app
from schedule_forensics.web.chrome import _bust_static
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING
from schedule_forensics.web.lodestar_desk import Desk, Host, LodestarState
from schedule_forensics.web.lodestar_shell import MARCO, Program
from schedule_forensics.web.state import SessionState

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
PLAN = FIXTURES / "golden" / "project2_5" / "Project2.mspdi.xml"
TODAY = dt.date(2027, 1, 1)
LIST, PRIOR = acts._workbook(acts.TEMPLATE_ROWS), acts._workbook(acts.EXAMPLE_PRIOR_ROWS)
EXPORTS = [f"/export/{k}/onepager{c}" for k in ("pptx", "pdf", "xlsx") for c in ("", "-compare")]


def _client() -> tuple[TestClient, SessionState]:
    st = SessionState()
    client = TestClient(create_app(st), follow_redirects=False)
    marco.desk_of(st).today = TODAY
    return client, st


def _multipart(fields: dict[str, str], name: str, data: bytes) -> tuple[bytes, str]:
    parts = b"".join(
        f'--xx\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        for k, v in fields.items()
    )
    head = f'--xx\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\n\r\n'
    return parts + head.encode() + data + b"\r\n--xx--\r\n", "multipart/form-data; boundary=xx"


# ── the same answers ──────────────────────────────────────────────────────────────────────────


class _Pair:
    """One script of requests, sent to Polaris² over HTTP and to a desk of Marco's own that says
    what Polaris² says (its :class:`Program`)."""

    def __init__(self) -> None:
        self.client, self.st = _client()
        host = Host(program=lambda: marco.program(self.st), read_schedule=marco._read_schedule)
        self.desk = Desk(LodestarState(), host=host, today=TODAY)
        self.seen: list[tuple[str, int]] = []

    def _same(self, label: str, got: Any, want: desk_mod._Reply) -> bytes:
        self.seen.append((label, want.status))
        assert got.status_code == want.status, label
        headers = dict(want.headers)
        assert got.headers.get("location") == headers.get("Location"), label
        assert got.headers.get("content-disposition") == headers.get("Content-Disposition"), label
        assert got.headers["cache-control"] == "no-store", label
        body = want.body
        if want.status != 303:
            assert got.headers["content-type"] == want.content_type, label
            if want.content_type.startswith("text/html"):
                body = _bust_static(body.decode()).encode()
        assert got.content == body, label
        return bytes(got.content)

    def get(self, path: str, query: str = "") -> bytes:
        served = path.replace("/api/", "/onepager/api/", 1)
        got = self.client.get(f"{served}?{query}" if query else served)
        return self._same(f"GET {path}", got, self.desk.get(path, query))

    def form(self, path: str, /, **given: str) -> None:
        at = f"/onepager{path}" if path in ("/undo", "/redo") else path
        head = {"Content-Type": "application/x-www-form-urlencoded"}
        got = self.client.post(at, content=urlencode(given), headers=head)
        self._same(f"POST {path}", got, self.desk.form(path, given))

    def call(self, action: str, /, **given: Any) -> dict[str, Any]:
        got = self.client.post(f"/onepager/api/{action}", json=given)
        raw = json.dumps(given).encode()
        answer = self.desk.call(
            f"/api/{action}", desk_mod.json_fields(raw, preview=action == "preview")
        )
        return dict(json.loads(self._same(f"api {action}", got, answer)))

    def upload(self, path: str, name: str, data: bytes, /, **given: str) -> None:
        for accept in ({"Accept": "application/json"}, {}):
            body, ctype = _multipart(given, name, data)
            got = self.client.post(path, content=body, headers={"Content-Type": ctype, **accept})
            taken = self.desk.begin_upload(path, ctype, len(body))
            try:
                fields_, name_, data_ = desk_mod.parse_upload(ctype, body)
                want = taken.land(fields_, name_, data_, wants_json=bool(accept))
            finally:
                taken.close()
            self._same(f"file {path} {name}", got, want)

    def sweep(self) -> None:
        for path in ("/onepager", "/onepager-compare", "/api/state", *EXPORTS[:4]):
            self.get(path)
        self.get("/api/state", "page=compare")


def test_polaris_answers_what_marco_answers() -> None:
    """Every page, state, slide, PDF, form, studio call and file, through the lists, the pair, a
    schedule, a restore, undo and redo, and what each refuses."""
    both = _Pair()
    both.sweep()
    both.upload("/onepager/upload", "list.xlsx", LIST)
    both.upload("/onepager-compare/upload", "p.xlsx", PRIOR, slot="prior")
    both.upload("/onepager-compare/upload", "c.xlsx", LIST, slot="current")
    both.upload("/onepager/upload", "junk.bin", b"junk")
    both.sweep()
    slide = both.get("/export/pptx/onepager")
    state = both.call("title", page="timeline", title="A <b> & c")
    keys = [row["key"] for row in state["linkable"]]
    both.call("links", page="timeline", action="add", pred=keys[0], succ=keys[1], kind="FS")
    both.call("preview", page="timeline", today="2027-03-01")
    both.call("preview", page="compare", window=["2027-01-01", "2027-06-30"])
    both.call("no-such-thing", page="timeline")
    both.call("marking", page="timeline", marking="unclassified")
    for page, base in (("timeline", "/onepager"), ("compare", "/onepager-compare")):
        for path, (action, where) in desk_mod._FORM_ROUTES.items():
            if where != page or action in ("clear", "example"):
                continue
            both.form(path)
            both.form(path, action="clear", start="x", today="2027-02-02", title="t", name="n")
        both.get(base)
    both.form("/onepager/manual", action="add", name="Hand", lane="Dallas", start="2027-05-01")
    both.form("/undo", next="/onepager-compare")
    both.form("/redo", next="/elsewhere")
    both.sweep()
    both.form("/onepager/clear")
    both.upload("/onepager/restore/upload", "old.pptx", slide)
    both.upload("/onepager/upload", "plan.xml", PLAN.read_bytes())
    both.upload("/onepager/upload", "more.xml", PLAN.read_bytes(), add="1")
    both.sweep()
    both.upload("/onepager-compare/upload", "plan.xml", PLAN.read_bytes(), slot="prior")
    both.upload("/onepager-compare/upload", "plan.xml", PLAN.read_bytes(), slot="current")
    both.call("target", page="compare", target="2")
    both.sweep()
    statuses = {status for _label, status in both.seen}
    assert {200, 303, 404, 422} <= statuses  # the script reached real answers and refusals
    assert len(both.seen) >= 120, len(both.seen)
    loaded = both.desk.state.history.labels()
    assert any("plan.xml" in label for label in loaded), loaded


# ── one marking (LAW 1) ───────────────────────────────────────────────────────────────────────


def _mark(st: SessionState, cls: Classification) -> None:
    st.ai_config = replace(st.ai_config, classification=cls)


def _marks_on(page: str) -> set[str]:
    return set(re.findall(r"data-ls-mark[^>]*>([^<]+)<", page))


def _cui_slide(client: TestClient) -> bytes:
    """A PowerPoint made while the session was CUI."""
    client.post("/onepager/example")
    return client.get("/export/pptx/onepager").content


def _pdf_strings(data: bytes) -> bytes:
    """Every string the PDF draws, its streams inflated."""
    out = b""
    for found in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        try:
            out += zlib.decompress(found[1])
        except zlib.error:
            out += found[1]
    return b"\n".join(re.findall(rb"\(((?:\\.|[^\\)])*)\) Tj", out))


def _restore(client: TestClient, data: bytes) -> dict[str, Any]:
    body, ctype = _multipart({}, "old.pptx", data)
    head = {"Content-Type": ctype, "Accept": "application/json"}
    return dict(client.post("/onepager/restore/upload", content=body, headers=head).json())


@pytest.mark.parametrize("cls", list(Classification))
def test_pages_and_exports_carry_the_marking_of_ai_settings(cls: Classification) -> None:
    client, st = _client()
    client.post("/onepager/example")
    _mark(st, cls)
    want, other = CUI_MARKING, UNCLASSIFIED_MARKING
    if cls is Classification.UNCLASSIFIED:
        want, other = other, want
    for path in ("/onepager", "/onepager-compare"):
        assert _marks_on(client.get(path).text) == {html.escape(want)}, path
    assert json.loads(client.get("/onepager/api/state").text)["marking"]["text"] == want
    slide = zipfile.ZipFile(io.BytesIO(client.get("/export/pptx/onepager").content))
    drawn = slide.read("ppt/slides/slide1.xml").decode()
    assert html.escape(want) in drawn and html.escape(other) not in drawn
    shown = _pdf_strings(client.get("/export/pdf/onepager").content).replace(b"\\225", "•".encode())
    assert want.encode() in shown and other.encode() not in shown
    book = zipfile.ZipFile(io.BytesIO(client.get("/export/xlsx/onepager").content))
    header = re.search(
        "<oddHeader>(.*?)</oddHeader>", book.read("xl/worksheets/sheet1.xml").decode()
    )
    assert header is not None
    assert ("UNCLASSIFIED •" in header[1].upper()) == (cls is Classification.UNCLASSIFIED), header[
        1
    ]


def test_no_request_of_marcos_lowers_the_marking() -> None:
    client, st = _client()
    client.post("/onepager/example")
    for action in ("marking", "upload"):
        got = client.post(f"/onepager/api/{action}", json={"marking": "unclassified"})
        assert got.status_code == 404, action
    for path in ("/marking", "/onepager/marking", "/onepager-compare/marking"):
        assert client.post(path, data={"marking": "unclassified"}).status_code == 404, path
    assert st.ai_config.classification is Classification.CLASSIFIED


def test_a_cui_slide_marks_the_whole_session_cui_and_nothing_steps_back_from_it() -> None:
    """Opened in an Unclassified session: every page of Polaris² is CUI then, and undo, redo and a
    lowered marking in between never leave its list under an Unclassified bar."""
    client, st = _client()
    slide = _cui_slide(client)
    client.post("/onepager/clear")
    _mark(st, Classification.UNCLASSIFIED)
    st.backend_cache = st.second_cache = ("x",)  # type: ignore[assignment]
    before = st.ai_config
    assert _restore(client, slide)["marking"]["cls"] == "cui"
    assert st.ai_config == replace(before, classification=Classification.CLASSIFIED)
    assert (st.backend_cache, st.second_cache) == (None, None)
    assert CUI_MARKING in client.get("/help").text
    client.post("/onepager/undo")
    assert st.ai_config.classification is Classification.CLASSIFIED
    _mark(st, Classification.UNCLASSIFIED)
    client.post("/onepager/redo")
    assert marco.desk_of(st).state.onepager is not None
    assert st.ai_config.classification is Classification.CLASSIFIED


def test_a_cleared_cui_list_comes_back_cui() -> None:
    client, st = _client()
    client.post("/onepager/example")
    client.post("/onepager/clear")
    _mark(st, Classification.UNCLASSIFIED)
    client.post("/onepager/undo")
    assert marco.desk_of(st).state.onepager is not None
    assert st.ai_config.classification is Classification.CLASSIFIED


def test_an_unclassified_file_leaves_a_cui_session_cui_and_says_where_the_marking_is_set() -> None:
    client, st = _client()
    _mark(st, Classification.UNCLASSIFIED)
    slide = _cui_slide(client)
    _mark(st, Classification.CLASSIFIED)
    answer = _restore(client, slide)
    assert answer["marking"]["cls"] == "cui"
    assert "AI Settings" in answer["toast"]["text"] and "switch" not in answer["toast"]["text"]


def test_making_marcos_session_never_touches_the_marking() -> None:
    for cls in Classification:
        st = SessionState()
        _mark(st, cls)
        state = marco.desk_of(st).state
        assert state.unclassified == (cls is Classification.UNCLASSIFIED)
        assert replace(state).unclassified == state.unclassified  # the preview's copy
        assert st.ai_config.classification is cls


def test_a_slide_is_made_again_when_the_marking_changed_under_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The marking becomes CUI while an Unclassified slide is being laid out: what leaves is CUI."""
    client, st = _client()
    _mark(st, Classification.UNCLASSIFIED)
    client.post("/onepager/example")
    real, made = Desk.get, []

    def slow(self: Desk, path: str, query: str) -> desk_mod._Reply:
        reply = real(self, path, query)
        made.append(path)
        if len(made) == 1:
            _mark(st, Classification.CLASSIFIED)
        return reply

    monkeypatch.setattr(Desk, "get", slow)
    got = client.get("/export/pptx/onepager").content
    assert len(made) == 2
    drawn = zipfile.ZipFile(io.BytesIO(got)).read("ppt/slides/slide1.xml").decode()
    assert html.escape(CUI_MARKING) in drawn and UNCLASSIFIED_MARKING not in drawn


def test_an_answer_whose_marking_never_settles_is_not_sent(monkeypatch: pytest.MonkeyPatch) -> None:
    client, st = _client()
    real = Desk.get

    def restless(self: Desk, path: str, query: str) -> desk_mod._Reply:
        reply = real(self, path, query)
        now = st.ai_config.classification is Classification.CLASSIFIED
        _mark(st, Classification.UNCLASSIFIED if now else Classification.CLASSIFIED)
        return reply

    monkeypatch.setattr(Desk, "get", restless)
    assert client.get("/onepager").status_code == 503


def test_an_old_settings_page_does_not_lower_the_marking(monkeypatch: pytest.MonkeyPatch) -> None:
    """Settings opened while the session was Unclassified, the session marked CUI since, and some
    OTHER setting saved there. Choosing Unclassified on a page that showed CUI still lowers it."""
    monkeypatch.setattr("schedule_forensics.web.routes_ai.save_ai_config", lambda _cfg: None)
    client, st = _client()
    _mark(st, Classification.UNCLASSIFIED)
    page = client.get("/settings").text
    assert 'name=classification_was value="UNCLASSIFIED"' in page
    _mark(st, Classification.CLASSIFIED)
    old = {
        "classification": "UNCLASSIFIED",
        "classification_was": "UNCLASSIFIED",
        "backend": "null",
    }
    client.post("/settings", data={**old, "gen_timeout": "60"})
    assert (st.ai_config.classification, st.ai_config.gen_timeout) == (
        Classification.CLASSIFIED,
        60,
    )
    client.post("/settings", data={**old, "classification_was": "CLASSIFIED"})
    assert st.ai_config.classification is Classification.UNCLASSIFIED


def test_the_heartbeat_says_the_marking_and_the_script_knows_the_cui_words() -> None:
    client, st = _client()
    assert client.post("/api/heartbeat").json()["marking"]["text"] == CUI_MARKING
    _mark(st, Classification.UNCLASSIFIED)
    assert client.post("/api/heartbeat").json()["marking"]["text"] == UNCLASSIFIED_MARKING
    script = client.get("/static/marking.js").text
    assert f'text: "{CUI_MARKING}"' in script and "@@" not in script
    page = client.get("/onepager").text
    assert page.index("/static/heartbeat.js") < page.index("/static/marking.js")


# ── the wipe ──────────────────────────────────────────────────────────────────────────────────


def test_a_wipe_leaves_nothing_of_marcos(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("schedule_forensics.web.routes_session.save_ai_config", lambda _cfg: None)
    client, st = _client()
    for path in ("/onepager/example", "/onepager-compare/example"):
        client.post(path)
    client.post("/onepager/title", data={"title": "Secret"})
    client.post("/session/wipe")
    assert st.marco is None
    fresh, now = LodestarState(), marco.desk_of(st).state
    held = [f.name for f in fields(LodestarState) if f.name not in ("lock", "program", "history")]
    assert [n for n in held if getattr(now, n) != getattr(fresh, n)] == []
    for path in ("/onepager", "/onepager-compare", "/onepager/api/state"):
        text = client.get(path).text
        assert "Secret" not in text and "example-" not in text, path
    client.post("/onepager/undo")
    assert marco.desk_of(st).state is now and now.onepager is None
    assert (now.history.past, now.history.future) == ([], [])


def test_a_file_read_while_the_session_is_wiped_lands_nowhere(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client, st = _client()
    real = marco._read_schedule

    def wiped_meanwhile(data: bytes, name: str | None, sniffed: intake.Sniffed) -> Any:
        st.reset()
        return real(data, name, sniffed)

    marco.desk_of(st).host = replace(marco.desk_of(st).host, read_schedule=wiped_meanwhile)
    body, ctype = _multipart({}, "plan.xml", PLAN.read_bytes())
    got = client.post("/onepager/upload", content=body, headers={"Content-Type": ctype})
    assert got.status_code == 409 and "plan" not in got.text
    assert marco.desk_of(st).state.onepager is None


def test_a_wipe_does_not_wait_for_a_slide(monkeypatch: pytest.MonkeyPatch) -> None:
    """A slide can take seconds to lay out under Marco's own lock; the wipe takes the session's."""
    import threading

    client, st = _client()
    done = threading.Event()
    with marco.desk_of(st).state.lock:
        worker = threading.Thread(target=lambda: (st.reset(), done.set()), daemon=True)
        worker.start()
        assert done.wait(5)
    del client


# ── the doors ─────────────────────────────────────────────────────────────────────────────────


def test_another_sites_page_may_only_link_to_the_two_pages() -> None:
    client, _st = _client()
    client.post("/onepager/example")
    foreign = {"Sec-Fetch-Site": "cross-site"}
    link = {**foreign, "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document"}
    for path in ("/onepager", "/onepager-compare"):
        assert client.get(path, headers=link).status_code == 200, path
        assert client.get(path, headers=foreign).status_code == 403, path
    for path in ("/onepager/api/state", *EXPORTS, "/export/xlsx/risks-template"):
        assert client.get(path, headers=link).status_code == 403, path
    elsewhere = {"Origin": "http://127.0.0.1:1"}
    got = client.post("/onepager/title", data={"title": "x"}, headers=elsewhere)
    assert got.status_code == 403
    assert client.get("/onepager/api/state", headers=elsewhere).status_code == 403


def test_a_size_is_refused_before_a_byte_is_read(monkeypatch: pytest.MonkeyPatch) -> None:
    client, _st = _client()

    async def unread(self: object) -> Any:
        raise AssertionError("the body was read")
        yield b""

    monkeypatch.setattr("starlette.requests.Request.stream", unread)
    ctype = "multipart/form-data; boundary=xx"
    for path, cap in (("/onepager/upload", 64), ("/onepager/risks/upload", 20)):
        size = (cap + 1) << 20
        head = {"Content-Type": ctype, "Content-Length": str(size), "Accept": "application/json"}
        got = client.post(path, content=b"x", headers=head)
        assert got.status_code == 413 and f"over the {cap} MB cap" in got.json()["error"], path
    head = {"Content-Type": "application/x-www-form-urlencoded", "Content-Length": "70000"}
    assert client.post("/onepager/title", content=b"title=x", headers=head).status_code == 413


def test_an_upload_is_never_spooled_to_disk(monkeypatch: pytest.MonkeyPatch) -> None:
    """Starlette's own form reader writes a file over 1 MB to a temporary file."""
    import tempfile

    def no_disk(*_a: object, **_k: object) -> Any:
        raise AssertionError("a temporary file was made")

    for name in ("SpooledTemporaryFile", "TemporaryFile", "NamedTemporaryFile", "mkstemp"):
        monkeypatch.setattr(tempfile, name, no_disk)
    monkeypatch.setattr("starlette.formparsers.SpooledTemporaryFile", no_disk)
    client, st = _client()
    book = io.BytesIO(LIST)
    with zipfile.ZipFile(book, "a", zipfile.ZIP_STORED) as z:
        z.writestr("docProps/filler.bin", b"0" * (3 << 20))
    body, ctype = _multipart({}, "list.xlsx", book.getvalue())
    got = client.post("/onepager/upload", content=body, headers={"Content-Type": ctype})
    assert got.status_code == 303
    assert marco.desk_of(st).state.onepager is not None


def test_a_body_that_never_ends_is_dropped(monkeypatch: pytest.MonkeyPatch) -> None:
    import asyncio

    async def trickle(self: object) -> Any:
        yield b"title="
        await asyncio.sleep(30)

    monkeypatch.setattr(routes_onepager, "BODY_DEADLINE_S", 0.05)
    monkeypatch.setattr("starlette.requests.Request.stream", trickle)
    client, _st = _client()
    assert client.post("/onepager/title", data={"title": "x"}).status_code == 408


def test_the_schedule_gate_is_given_back_when_the_body_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client, st = _client()

    async def torn(self: object) -> Any:
        assert marco.desk_of(st).gate.locked()  # a body this large takes it before it is read
        raise RuntimeError("SECRET")
        yield b""

    monkeypatch.setattr("starlette.requests.Request.stream", torn)
    size = str(30 << 20)
    head = {"Content-Type": "multipart/form-data; boundary=xx", "Content-Length": size}
    assert client.post("/onepager/upload", content=b"x", headers=head).status_code == 500
    assert not marco.desk_of(st).gate.locked()


def test_an_unexpected_error_says_nothing_of_what_it_was_about(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    client, _st = _client()
    written: list[str] = []
    monkeypatch.setattr(routes_onepager.logger, "error", lambda text, *a: written.append(text % a))

    def boom(self: Desk, path: str, query: str) -> desk_mod._Reply:
        raise ValueError("SECRET TASK")

    monkeypatch.setattr(Desk, "get", boom)
    got = client.get("/onepager")
    assert got.status_code == 500 and "SECRET" not in got.text
    assert written == ["a One-Pager request failed: ValueError"]


def test_a_field_named_twice_is_refused_and_a_call_must_be_json() -> None:
    client, st = _client()
    twice = b'{"title": "a", "title": "b"}'
    head = {"Content-Type": "application/json"}
    assert client.post("/onepager/api/title", content=twice, headers=head).status_code == 400
    plain = {"Content-Type": "text/plain"}
    assert client.post("/onepager/api/title", content=b"{}", headers=plain).status_code == 415
    assert marco.desk_of(st).state.onepager_title == ""


# ── the converter ─────────────────────────────────────────────────────────────────────────────


def test_a_mpp_goes_through_the_import_pages_converter(monkeypatch: pytest.MonkeyPatch) -> None:
    """Never through Marco's own, which refuses any copy but the one he was built with."""
    from schedule_forensics.lodestar import mpp_bridge

    def never(*_a: object, **_k: object) -> Any:
        raise AssertionError("Marco's own converter was asked")

    given: list[tuple[int, str]] = []

    def converter(data: bytes, shown: str) -> bytes:
        given.append((len(data), shown))
        return PLAN.read_bytes()

    monkeypatch.setattr(mpp_bridge, "convert_named", never)
    monkeypatch.setattr(marco, "mspdi_of_mpp", converter)
    sniffed = intake.Sniffed(intake.MPP)
    got = marco._read_schedule(b"12345", "a/b/Plan.mpp", sniffed)
    want = intake.read(PLAN.read_bytes(), "Plan.mpp", intake.Sniffed(intake.XML))
    assert got == want and not isinstance(got, str)
    assert given == [(5, "Plan.mpp")]


def test_a_converter_that_cannot_run_is_told_by_the_files_name(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from schedule_forensics.importers import ImporterError

    def refuses(_data: bytes, _shown: str) -> bytes:
        raise ImporterError("Java runtime not found")

    monkeypatch.setattr(marco, "mspdi_of_mpp", refuses)
    got = marco._read_schedule(b"x", "Plan.mpp", intake.Sniffed(intake.MPP))
    assert got == "Plan.mpp was not loaded: Java runtime not found"


# ── true words ────────────────────────────────────────────────────────────────────────────────

#: What is true of Marco as a program of his own, and false here.
FALSE_HERE = (
    "Quit",
    "Stop Marco",
    '"/quit"',
    '"/marking"',
    "/launch",
    "marking switch",
    "until you switch it",
    "NO AI<",
    "there is no AI in it",
    "Nothing you load leaves this computer",
    "nothing you load ever leaves",
    "Marco's converter folder",
    "its window still open",
    "Marco.pyz",
    "Marco.bat",
)


def _every_page() -> list[tuple[str, str]]:
    client, _st = _client()
    out = []

    def look(stage: str) -> None:
        for path in ("/onepager", "/onepager-compare", "/onepager/api/state"):
            out.append((f"{stage} {path}", html.unescape(client.get(path).text)))

    look("empty")
    for path in ("/onepager/example", "/onepager-compare/example"):
        client.post(path)
    look("lists")
    for path, given in (
        ("/onepager/upload", {}),
        ("/onepager-compare/upload", {"slot": "prior"}),
        ("/onepager-compare/upload", {"slot": "current"}),
    ):
        body, ctype = _multipart(given, "plan.xml", PLAN.read_bytes())
        client.post(path, content=body, headers={"Content-Type": ctype})
    look("schedules")
    return out


def test_no_page_says_what_is_only_true_of_marco_alone() -> None:
    said = [
        (where, words) for where, text in _every_page() for words in FALSE_HERE if words in text
    ]
    assert said == []


def test_the_list_of_false_words_would_be_found_on_marcos_own_pages() -> None:
    """The control: each of them IS on his own pages, in his script or in his messages."""
    own = Desk(LodestarState(), today=TODAY)
    own.form("/onepager/example", {})
    text = "".join(own.get(p, "").body.decode() for p in ("/onepager", "/onepager-compare"))
    root = Path(desk_mod.__file__).resolve().parents[1]
    text += "".join(
        (root / name).read_text(encoding="utf-8")
        for name in ("web/lodestar_shell.py", "lodestar/mpp_bridge.py", "web/htmlkit.py")
    )
    text = html.unescape(text)
    assert [words for words in FALSE_HERE if words.casefold() not in text.casefold()] == []


def test_the_program_says_something_else_wherever_it_must() -> None:
    here = marco.program(SessionState())
    same = {f.name for f in fields(Program) if getattr(here, f.name) == getattr(MARCO, f.name)}
    assert same == {"warning"}  # no AI but a local one is set up: nothing to warn of


def test_an_ai_that_is_not_local_is_warned_of_on_marcos_pages_too() -> None:
    client, st = _client()
    assert "GATEWAY MODE" not in client.get("/onepager").text
    st.ai_config = replace(st.ai_config, backend="gateway")
    for path in ("/onepager", "/onepager-compare"):
        assert "GATEWAY MODE" in client.get(path).text, path


def test_the_way_in_and_the_way_back() -> None:
    client, _st = _client()
    home = client.get("/help").text
    for path in ("/onepager", "/onepager-compare"):
        assert f'href="{path}"' in home
        page = client.get(path).text
        assert re.search(r'<a [^>]*id=lsBack href="/"[^>]*>', page), path
        assert 'href="/settings"' in page, path


def test_the_exports_say_polaris_made_them() -> None:
    client, _st = _client()
    client.post("/onepager/example")
    state = client.get("/onepager/api/state").json()
    assert state["source"].endswith("by POLARIS²")
    slide = zipfile.ZipFile(io.BytesIO(client.get("/export/pptx/onepager").content))
    drawn = slide.read("ppt/slides/slide1.xml").decode()
    assert "by POLARIS²" in drawn and "by Marco" not in drawn


def test_word_is_still_served_and_the_two_risk_templates_have_two_names() -> None:
    client, _st = _client()
    client.post("/onepager/example")
    client.post("/onepager-compare/example")
    for stem in ("onepager", "onepager-compare", "onepager-template"):
        got = client.get(f"/export/docx/{stem}")
        assert got.status_code == 200 and got.content[:2] == b"PK", stem
        assert client.get(f"/export/odt/{stem}").status_code == 404
    name = client.get("/export/xlsx/risks-template").headers["content-disposition"]
    assert "one-pager-risks-template" in name  # the SRA's is risk-register-template
