"""The One-Pager Timeline and the One-Pager Compare: Marco's pages, served by Polaris² (ADR-0612).

Since Marco 3.1.3 the two addresses answer with Marco himself: his frame, his studio, his actions.
What a request is answered with is :class:`~schedule_forensics.web.lodestar_desk.Desk`'s, the same
file Marco runs on as a program of his own; what differs here is in
:mod:`schedule_forensics.web.marco`. This module is the wire: it reads what came and hands it on.

* **Every address of his starts with** ``/onepager``, ``/onepager-compare`` **or** ``/export/``: on
  his own he also answers ``/undo`` and ``/api/title``, names a program of 160 addresses cannot
  spare.
* **His stricter doors come along.** A size is checked before a byte is read, a body has a deadline
  and is never spooled to a file on disk, every answer is ``no-store``, another site's page may only
  link to the two pages, and an unexpected error says nothing of what it was about.
* **An answer is never older than the marking.** A slide can take seconds to lay out; if the
  session's marking changed or the session was wiped meanwhile, the answer is made again
  (:func:`_fresh`).
"""

from __future__ import annotations

import asyncio
import re
from collections.abc import Awaitable, Callable
from typing import Any
from urllib.parse import parse_qs

from fastapi import FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response

from schedule_forensics.reports.onepager_risks import risk_template
from schedule_forensics.reports.tableset import TableSet
from schedule_forensics.web import onepager_actions as op_actions
from schedule_forensics.web.chrome import _bust_static, _cui_marking
from schedule_forensics.web.lodestar_desk import (
    _FORM_ROUTES,
    _UPLOAD_KINDS,
    Desk,
    Upload,
    _json_error,
    _Refused,
    _Reply,
    _same_origin,
    check_json_type,
    json_fields,
    may_get,
    parse_upload,
)
from schedule_forensics.web.marco import MAKER, desk_of
from schedule_forensics.web.onepager import onepager_template
from schedule_forensics.web.routekit import RouteKit, logger
from schedule_forensics.web.state import SessionState

#: A form or a studio call is small (a title, two dates, a link's two keys).
MAX_FORM_BYTES = 64 * 1024
#: A body that has not arrived in full by then is refused.
BODY_DEADLINE_S = 60.0
#: The pages a page of another site may still open with a link, and nothing else of his.
PAGE_PATHS = frozenset({"/onepager", "/onepager-compare"})
#: How often an answer is made again when the marking or the session changed under it.
TRIES = 3
_WIPED = "The session was wiped while this was being done. Nothing was kept."


def _response(reply: _Reply) -> Response:
    """The desk's answer as Polaris² sends one: never stored, a page's files version-stamped."""
    headers = {"Cache-Control": "no-store", **dict(reply.headers)}
    if reply.status == 303:
        return RedirectResponse(headers.pop("Location"), status_code=303, headers=headers)
    body = reply.body
    if reply.content_type.startswith("text/html"):
        body = _bust_static(body.decode("utf-8")).encode("utf-8")
    return Response(body, reply.status, {**headers, "Content-Type": reply.content_type})


def _door(request: Request) -> None:
    """Marco's own doors, over Polaris²'s (``app.py``'s middleware: the Host, the cross-site POST):
    an exact origin, and another site's page may only link to the two pages."""
    hosts = frozenset({request.headers.get("host", "").strip().lower()})
    if request.method == "POST":
        site, origin = request.headers.get("sec-fetch-site"), request.headers.get("origin")
        if not _same_origin(site, origin, hosts):
            raise _Refused(403, "cross-site request refused")
    elif not may_get(request.headers.get, request.url.path, hosts, PAGE_PATHS):
        raise _Refused(403, "cross-site request refused")


async def _body(request: Request, cap: int) -> bytes:
    """The request's body, in memory: its size asked before a byte is read, under a deadline."""
    raw = request.headers.get("content-length")
    if raw is None or not raw.strip().isdecimal():
        raise _Refused(411, "a POST needs a Content-Length")
    if int(raw) > cap:
        limit = f"{cap // (1024 * 1024)} MB" if cap >= 1024 * 1024 else f"{cap // 1024} KB"
        raise _Refused(413, f"request too large (over {limit})")
    got = bytearray()
    try:
        async with asyncio.timeout(BODY_DEADLINE_S):
            async for chunk in request.stream():
                got += chunk
                if len(got) > cap:  # a length that was not the body's
                    raise _Refused(413, "the request body is longer than it said")
    except TimeoutError:
        raise _Refused(408, "the request body took too long to arrive") from None
    return bytes(got)


def _wants_json(request: Request) -> bool:
    return "application/json" in request.headers.get("accept", "")


def register_onepager(app: FastAPI, kit: RouteKit) -> None:
    """Add this family's routes to ``app``."""
    session = kit.session
    _export_response = kit.export_response
    _bad_format = kit.bad_format

    def _refusal(request: Request, refused: _Refused) -> Response:
        path = request.url.path
        return _response(desk_of(session()).refusal(refused, path, wants_json=_wants_json(request)))

    async def _guarded(request: Request, answer: Callable[[], Awaitable[Response]]) -> Response:
        """``answer`` behind the doors. An unexpected error is a plain 500 and its type in the log:
        its text could carry a task's name (the CUI log rule)."""
        try:
            _door(request)
            return await answer()
        except _Refused as refused:
            return _refusal(request, refused)
        except Exception as exc:
            logger.error("a One-Pager request failed: %s", type(exc).__name__)
            return _response(_Reply(500, b"Marco hit an unexpected error.", "text/plain"))

    def _fresh(make: Callable[[SessionState, Desk], Response]) -> Response:
        """``make``'s answer, made again if the marking changed or the session was wiped while it
        was being made: a slide never leaves under a marking the session no longer has."""
        for _ in range(TRIES):
            st = session()
            desk, before = desk_of(st), _cui_marking(st)
            answer = make(st, desk)
            if _cui_marking(st) == before and st.marco is desk:
                return answer
        raise _Refused(503, "the session changed while this was being made; ask again")

    def _asks(path: str) -> Callable[[Request], Awaitable[Response]]:
        """A GET the desk answers."""

        async def ask(request: Request) -> Response:
            async def answer() -> Response:
                query = request.url.query
                return await run_in_threadpool(
                    _fresh, lambda _st, desk: _response(desk.get(path, query))
                )

            return await _guarded(request, answer)

        return ask

    def _posts(path: str) -> Callable[[Request], Awaitable[Response]]:
        """A form: its fields, each name's first value, and the desk's redirect."""

        async def post(request: Request) -> Response:
            async def answer() -> Response:
                text = (await _body(request, MAX_FORM_BYTES)).decode("utf-8", "replace")
                fields = {k: v[0] for k, v in parse_qs(text, keep_blank_values=True).items()}
                desk = desk_of(session())
                reply = await run_in_threadpool(desk.form, path, fields)
                return _response(_kept(desk, reply))

            return await _guarded(request, answer)

        return post

    def _kept(desk: Desk, reply: _Reply) -> _Reply:
        """``reply``, unless the session was wiped meanwhile: the change went into the object that
        was thrown away, and its answer would show what the wipe has cleared."""
        return reply if session().marco is desk else _json_error(_WIPED, 409)

    def _land(upload: Upload, ctype: str, body: bytes, wants_json: bool) -> _Reply:
        fields, name, data = parse_upload(ctype, body)
        return _kept(upload.desk, upload.land(fields, name, data, wants_json=wants_json))

    def _takes_a_file(path: str) -> Callable[[Request], Awaitable[Response]]:
        """A list, a schedule, a risk register or an export to restore."""

        async def take(request: Request) -> Response:
            async def answer() -> Response:
                ctype = request.headers.get("content-type", "")
                raw = request.headers.get("content-length", "")
                declared = int(raw) if raw.strip().isdecimal() else 0
                desk, wants_json = desk_of(session()), _wants_json(request)
                upload = await run_in_threadpool(desk.begin_upload, path, ctype, declared)
                try:
                    body = await _body(request, upload.cap)
                    return _response(
                        await run_in_threadpool(_land, upload, ctype, body, wants_json)
                    )
                finally:
                    upload.close()

            return await _guarded(request, answer)

        return take

    def _add(method: str, at: str, endpoint: Callable[[Request], Awaitable[Response]]) -> None:
        """One address, its function named after it (``/onepager/title`` -> ``onepager_title``). A
        page is declared as one: the air-gap and the control census find the pages by that."""
        endpoint.__name__ = re.sub(r"[^a-z]+", "_", at.strip("/"))
        kind = HTMLResponse if at in PAGE_PATHS else JSONResponse  # FastAPI's own default
        app.add_api_route(at, endpoint, methods=[method], response_class=kind)

    for page in sorted(PAGE_PATHS):
        _add("GET", page, _asks(page))
        for kind in ("pptx", "pdf"):  # before the any-format twins below, which would refuse them
            _add("GET", f"/export/{kind}{page}", _asks(f"/export/{kind}{page}"))
    _add("GET", "/onepager/api/state", _asks("/api/state"))
    for path in _FORM_ROUTES:
        _add("POST", path, _posts(path))
    for path in ("/undo", "/redo"):
        _add("POST", f"/onepager{path}", _posts(path))
    for path in _UPLOAD_KINDS:
        _add("POST", path, _takes_a_file(path))

    @app.post("/onepager/api/{action}")
    async def onepager_api(request: Request, action: str) -> Response:
        """A change the studio makes, or a preview of one, answered with the page's whole state."""

        async def answer() -> Response:
            check_json_type(request.headers.get("content-type", ""))
            raw = await _body(request, MAX_FORM_BYTES)
            fields: dict[str, Any] = json_fields(raw, preview=action == "preview")
            desk = desk_of(session())
            reply = await run_in_threadpool(desk.call, f"/api/{action}", fields)
            return _response(_kept(desk, reply))

        return await _guarded(request, answer)

    # ── the workbooks and their Word twins: Polaris²'s own writer, which marks each as the session
    # is marked (ADR-0113), from Marco's tables ──

    async def _tables(
        request: Request,
        make: Callable[[Desk], TableSet | str],
        write: Callable[[TableSet], Response],
    ) -> Response:
        """``make``'s tables under Marco's lock, as ``write`` writes them; or his refusal."""

        def book(_st: SessionState, desk: Desk) -> Response:
            with desk.state.lock:
                got = make(desk)
            return JSONResponse({"error": got}, 422) if isinstance(got, str) else write(got)

        async def answer() -> Response:
            return await run_in_threadpool(_fresh, book)

        made = await _guarded(request, answer)
        made.headers["Cache-Control"] = "no-store"
        return made

    @app.get("/export/xlsx/risks-template")
    async def export_onepager_risks_template(request: Request) -> Response:
        """The risk register's fill-in workbook (ADR-0544) — not the SRA's, which has other
        columns and another name."""
        return await _tables(
            request,
            lambda _desk: risk_template(),
            lambda tables: _export_response("xlsx", tables, "one-pager-risks-template"),
        )

    @app.get("/export/{fmt}/onepager-template")
    async def export_onepager_template(request: Request, fmt: str) -> Response:
        """A fill-in workbook in the intake's shape (swimlane, Unique ID, task, dates, status)."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        return await _tables(
            request,
            lambda _desk: onepager_template(),
            lambda tables: _export_response(fmt, tables, "one-pager-template"),
        )

    @app.get("/export/{fmt}/onepager")
    async def export_onepager(request: Request, fmt: str) -> Response:
        """The Timeline's list, every row it skipped and why, and the operator's logic links."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        return await _tables(
            request,
            lambda desk: op_actions.onepager_workbook(desk.state, *desk.dates("timeline"), MAKER),
            lambda tables: _export_response(fmt, tables, "one-pager-list"),
        )

    @app.get("/export/{fmt}/onepager-compare")
    async def export_onepager_compare(request: Request, fmt: str) -> Response:
        """The compared rows, the per-swimlane summary, the change log and the notes."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        return await _tables(
            request,
            lambda desk: op_actions.compare_workbook(desk.state, *desk.dates("compare"), MAKER),
            lambda tables: _export_response(fmt, tables, "one-pager-compare"),
        )
