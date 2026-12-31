"""The One-Pager Timeline and the One-Pager Compare.

Moved out of ``create_app()`` word for word (ADR-0599): :func:`register_onepager` holds the routes
as closures over the app and the shared kit, as ``create_app()`` did.
"""

from __future__ import annotations

import datetime as dt

from fastapi import FastAPI, Form, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response

from schedule_forensics.web import onepager_actions as op_actions
from schedule_forensics.web.chrome import _cui_marking, _page
from schedule_forensics.web.onepager import _onepager_body, onepager_template
from schedule_forensics.web.onepager_compare import _onepager_compare_body
from schedule_forensics.web.routekit import _MAX_UPLOAD_BYTES, RouteKit
from schedule_forensics.web.state import SessionState


def _onepager_dates(st: SessionState) -> tuple[dt.date, dt.date]:
    """``(data date, prepared)`` for the One-Pager pages (ADR-0541): the data date is the
    operator's when the session holds one, else the computer's date; ``prepared`` is always the
    computer's date — the day the slide, the deck or the workbook is made."""
    clock = dt.date.today()
    return st.onepager_today or clock, clock


def register_onepager(app: FastAPI, kit: RouteKit) -> None:
    """Add this family's routes to ``app``."""
    session = kit.session
    _export_response = kit.export_response
    _bad_format = kit.bad_format

    def _download(got: op_actions.Download | str) -> Response:
        if isinstance(got, str):
            return JSONResponse({"error": got}, status_code=422)
        return Response(
            content=got.content,
            media_type=got.media_type,
            headers={"Content-Disposition": got.disposition},
        )

    # ── /onepager: an Excel list as a swimlane one-pager + a PowerPoint slide (ADR-0446), with
    # the operator's logic links (ADR-0539). The page module lays the slide out and the SHARED
    # actions (web/onepager_actions.py — LODESTAR runs the same ones) decide what each route
    # does; these routes only move bytes and state. ──

    @app.get("/onepager", response_class=HTMLResponse)
    def onepager() -> HTMLResponse:
        st = session()
        return _page(st, "One-Pager Timeline", _onepager_body(st, *_onepager_dates(st)))

    @app.post("/onepager/upload")
    def onepager_upload(file: UploadFile, layout: str = Form("auto")) -> RedirectResponse:
        """Parse the list and redirect to the page with a one-shot summary. A bad workbook, an
        over-cap upload or a list with no usable rows is reported by name, never silently."""
        data = file.file.read(_MAX_UPLOAD_BYTES + 1)
        op_actions.load_list(
            session(), file.filename, data, max_bytes=_MAX_UPLOAD_BYTES, layout=layout
        )
        return RedirectResponse(url="/onepager", status_code=303)

    @app.post("/onepager/title")
    def onepager_set_title(title: str = Form("")) -> RedirectResponse:
        op_actions.set_title(session(), title)
        return RedirectResponse(url="/onepager", status_code=303)

    @app.post("/onepager/window")
    def onepager_set_window(
        start: str = Form(""), end: str = Form(""), action: str = Form("apply")
    ) -> RedirectResponse:
        """Set or clear the slide's date window (ADR-0527) — a refusal is reported, never a
        silently half-applied window."""
        op_actions.set_window(session(), start, end, action)
        return RedirectResponse(url="/onepager", status_code=303)

    @app.post("/onepager/today")
    def onepager_set_today(today: str = Form(""), action: str = Form("apply")) -> RedirectResponse:
        """Set or clear the data date both One-Pager slides draw (ADR-0541) — a refusal is
        reported by name, never a silently kept guess."""
        op_actions.set_today(session(), "onepager", today, action)
        return RedirectResponse(url="/onepager", status_code=303)

    @app.post("/onepager/links")
    def onepager_links(
        action: str = Form("add"),
        pred: str = Form(""),
        succ: str = Form(""),
        kind: str = Form("FS"),
    ) -> RedirectResponse:
        """Add, remove or clear a logic link (ADR-0539) and return to the slide."""
        op_actions.edit_links(session(), "onepager", action, pred, succ, kind)
        return RedirectResponse(url="/onepager#opLinks", status_code=303)

    @app.post("/onepager/clear")
    def onepager_clear() -> RedirectResponse:
        op_actions.clear_list(session())
        return RedirectResponse(url="/onepager", status_code=303)

    @app.get("/export/{fmt}/onepager-template")
    def export_onepager_template(fmt: str) -> Response:
        """A fill-in workbook in the intake's shape (swimlane · task · start · finish · complete)."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        return _export_response(fmt, onepager_template(), "one-pager-template")

    @app.get("/export/pptx/onepager")
    def export_onepager_pptx() -> Response:
        """The slide the page previews, as native PowerPoint shapes — refused, not blank, with
        nothing loaded."""
        st = session()
        _cls, marking = _cui_marking(st)
        return _download(
            op_actions.onepager_pptx(
                st, *_onepager_dates(st)[:1], marking, "POLARIS²", _onepager_dates(st)[1]
            )
        )

    @app.get("/export/{fmt}/onepager")
    def export_onepager(fmt: str) -> Response:
        """The parsed list — swimlane, item, type, dates, sheet row — plus every skipped row and
        the operator's logic links."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        got = op_actions.onepager_workbook(st, *_onepager_dates(st))
        if isinstance(got, str):
            return JSONResponse({"error": got}, status_code=422)
        return _export_response(fmt, got, "one-pager-list")

    # ── /onepager-compare: two One-Pager lists — PRIOR and CURRENT — matched on the (swimlane,
    # item) pair, every move in calendar days (ADR-0465). Same intake and the same shared actions
    # as /onepager; the page module compares and lays out. ──

    @app.get("/onepager-compare", response_class=HTMLResponse)
    def onepager_compare() -> HTMLResponse:
        st = session()
        return _page(st, "One-Pager Compare", _onepager_compare_body(st, *_onepager_dates(st)))

    @app.post("/onepager-compare/upload")
    def onepager_compare_upload(
        file: UploadFile, slot: str = Form("current"), layout: str = Form("auto")
    ) -> RedirectResponse:
        """Parse the list into the slot it was dropped on and redirect with a one-shot summary.
        The slot is the operator's statement of which list is PRIOR — never inferred."""
        data = file.file.read(_MAX_UPLOAD_BYTES + 1)
        op_actions.load_compare(
            session(), slot, file.filename, data, max_bytes=_MAX_UPLOAD_BYTES, layout=layout
        )
        return RedirectResponse(url="/onepager-compare", status_code=303)

    @app.post("/onepager-compare/swap")
    def onepager_compare_swap() -> RedirectResponse:
        op_actions.swap_compare(session())
        return RedirectResponse(url="/onepager-compare", status_code=303)

    @app.post("/onepager-compare/title")
    def onepager_compare_set_title(title: str = Form("")) -> RedirectResponse:
        op_actions.set_compare_title(session(), title)
        return RedirectResponse(url="/onepager-compare", status_code=303)

    @app.post("/onepager-compare/window")
    def onepager_compare_set_window(
        start: str = Form(""), end: str = Form(""), action: str = Form("apply")
    ) -> RedirectResponse:
        """Set or clear the compare slide's date window (ADR-0527), as /onepager/window."""
        op_actions.set_compare_window(session(), start, end, action)
        return RedirectResponse(url="/onepager-compare", status_code=303)

    @app.post("/onepager-compare/today")
    def onepager_compare_set_today(
        today: str = Form(""), action: str = Form("apply")
    ) -> RedirectResponse:
        """The same data date as /onepager/today (one setting for both pages), the message on
        this page."""
        op_actions.set_today(session(), "compare", today, action)
        return RedirectResponse(url="/onepager-compare", status_code=303)

    @app.post("/onepager-compare/links")
    def onepager_compare_links(
        action: str = Form("add"),
        pred: str = Form(""),
        succ: str = Form(""),
        kind: str = Form("FS"),
    ) -> RedirectResponse:
        """Add, remove or clear a logic link between current positions (ADR-0539)."""
        op_actions.edit_links(session(), "compare", action, pred, succ, kind)
        return RedirectResponse(url="/onepager-compare#opcLinks", status_code=303)

    @app.post("/onepager-compare/clear")
    def onepager_compare_clear() -> RedirectResponse:
        op_actions.clear_compare(session())
        return RedirectResponse(url="/onepager-compare", status_code=303)

    @app.get("/export/pptx/onepager-compare")
    def export_onepager_compare_pptx() -> Response:
        """The compare slide the page previews, as native PowerPoint shapes — refused, not blank,
        until both lists are loaded."""
        st = session()
        _cls, marking = _cui_marking(st)
        return _download(
            op_actions.compare_pptx(
                st, *_onepager_dates(st)[:1], marking, "POLARIS²", _onepager_dates(st)[1]
            )
        )

    @app.get("/export/{fmt}/onepager-compare")
    def export_onepager_compare(fmt: str) -> Response:
        """The compared rows — prior, current and delta columns — plus the per-swimlane summary,
        the collisions, the notes and the operator's logic links."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        got = op_actions.compare_workbook(st, *_onepager_dates(st))
        if isinstance(got, str):
            return JSONResponse({"error": got}, status_code=422)
        return _export_response(fmt, got, "one-pager-compare")
