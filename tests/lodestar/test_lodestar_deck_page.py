"""A DECK goes ROUND LODESTAR's studio over real HTTP (LODESTAR 2.5, stage Pe — PLAN-R G6).

What the studio's state holds of a deck is pinned function-level elsewhere
(``test_lodestar_deck_studio.py``: ``pages``, K, the union, LAW 1 of the pages); the exports'
pages are pinned at the actions (``tests/reports/test_onepager_deck_exports.py``). This module
takes ONE deck round the program the way an operator's browser does, every step a request to a
live ``LodestarServer`` on a free port, its clock fixed:

* the list uploaded by ``/onepager/upload`` (``/onepager-compare/upload`` per slot; the population's
  own workbook — ``pop.workbook``), a schedule dropped the same way and its fields chosen by the
  card's own form; ``GET /api/state`` answers K pages holding the items typed below;
* each export route — PowerPoint, PDF, Excel — answers the deck: K slides, K PDF pages (no logic
  link, so no annex: equality, not "at least");
* ``/marking`` switched to UNCLASSIFIED: every slide and every PDF page of the next exports says
  so in both strips — and switched back to CUI, they say that (the program's route reads its
  session's marking on every export: the CUI sentence is never a constant there; the other
  program's routes and LODESTAR's pages are judged the same way in ``tests/reports/
  test_onepager_deck_render.py`` and the browser module);
* ``/onepager/clear`` (Timeline; the Compare case posts ``/onepager-compare/clear``), then EACH
  export (made before the switch) dropped on ``/…/restore/upload`` (the page's own prefix): the
  state's ``pages`` come back equal to what they were, K included; and ``/undo`` takes the
  restore back off (no slide).

NUMBERS — the lead's model checks this: K and the items on each page, typed with their provenance
(the builder's probes at H6 ``2668bf89``). LAW 1 — the lead's model checks this: the strips of
every slide and page after the marking switch.
"""

from __future__ import annotations

import datetime as dt
import io
import json
import re
import sys
import threading
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest
from lodestar_probe import form, multipart, request

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reports"))
import test_lodestar_studio_schedule_controls as cc
import test_onepager_deck_exports as dx
import test_onepager_painters_render as pr

from reports import page_space_population as pop
from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING

#: The clock the server runs on (any fixed day; each case carries its own data date).
CLOCK = dt.date(2027, 9, 1)
FORBIDDEN = frozenset({*range(8797, 8814), 47931})
#: The decks, TYPED (NUMBERS): ``(page, K, items on each page)``. The two lists: printed by the
#: builder's probe ``p1`` at H6 (the population's own cases, the same deck on both programs).
#: D2e's PRIOR schedule ALONE on the Timeline (``test_onepager_painters_render.pair_xml``,
#: swimlane Text1, include Flag1, no extra field, its data date D2e's clock 2026-09-01): printed
#: by this module's builder at H6 (probe ``p6``: K 3, continued [[], [0], [0]], 6.0 pt) — NOT
#: D2e's number (D2e typed the PAIR — A178 ATK-Pe AMEND 13).
CASES = {
    "timeline": ("timeline", 2, [36, 33]),
    "compare": ("compare", 3, [35, 30, 32]),
    "schedule": ("timeline", 3, [41, 41, 39]),
}
IDENTS = {"timeline": "timeline-006-many-lanes", "compare": "compare-068-many-lanes+long-lanes"}
_PATH = {"timeline": "/onepager", "compare": "/onepager-compare"}


@contextmanager
def _served(state: LodestarState) -> Iterator[int]:
    """A live LODESTAR on a free port the operator's programs do not hold — re-bound until it is
    (an assertion on a port-0 bind would be a random red)."""
    held: list[LodestarServer] = []
    srv = LodestarServer(0, state, CLOCK)
    while srv.server_port in FORBIDDEN:  # pragma: no cover - the kernel's pick, rarely there
        held.append(srv)
        srv = LodestarServer(0, state, CLOCK)
    for other in held:  # pragma: no cover
        other.server_close()
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield srv.server_port
    finally:
        srv.shutdown()
        srv.server_close()
        thread.join(timeout=10)


def _upload(port: int, path: str, name: str, data: bytes, **fields: str) -> None:
    body, ctype = multipart(fields, name, data)
    got = request(port, "POST", path, body=body, headers=[("Content-Type", ctype)])
    assert got.status == 303, (path, name, got.status, got.text[:200])


def _pressed(port: int, path: str, fields: dict[str, str]) -> None:
    got = form(port, path, fields)
    assert got.status == 303, (path, got.status, got.text[:200])


def _load(port: int, which: str) -> dt.date:
    """Load ``which`` through the upload routes (and a schedule's card form); its data date."""
    if which == "schedule":
        _upload(port, "/onepager/upload", pr.PAIR_FILES[0], pr.pair_xml(slipped=False))
        _pressed(port, "/onepager/mapping", {"lane": cc.LANE, "include": cc.FLAG})
        return pr.PAIR_CLOCK
    case = next(
        c for c in (*pop.timeline_cases(), *pop.compare_cases()) if c.ident == IDENTS[which]
    )
    if case.kind == "timeline":
        _upload(port, "/onepager/upload", case.files[0], pop.workbook(case.rows))
    else:
        _upload(
            port, "/onepager-compare/upload", case.files[0], pop.workbook(case.prior), slot="prior"
        )
        _upload(
            port, "/onepager-compare/upload", case.files[1], pop.workbook(case.rows), slot="current"
        )
    return case.today


def _state(port: int, page: str) -> dict[str, Any]:
    got = request(port, "GET", f"/api/state?page={page}")
    assert got.status == 200, got.status
    return dict(json.loads(got.body))


def _strips_pptx(data: bytes) -> list[list[str]]:
    """Each slide's two marking strips' texts."""
    out = []
    for slide in dx._slides(data):
        named = {n: t for n, _d, t in dx._shapes(slide)}
        out.append([named.get("CUI marking (top)", ""), named.get("CUI marking (bottom)", "")])
    return out


def _strips_pdf(data: bytes) -> list[list[str]]:
    """Each PDF page's marking strips' texts."""
    return [
        [t for n, t in blocks if n.startswith("CUI marking (")] for blocks in dx._pdf_pages(data)
    ]


@pytest.mark.parametrize("which", list(CASES))
def test_a_deck_goes_round_the_studio_over_http(which: str) -> None:
    """Upload → state (K pages, the items typed) → the three exports (K slides, K PDF pages, a
    workbook) → the marking switched (every strip of the next exports says Unclassified) →
    clear → each export restored by its route (``pages`` as before, K included) → undo (no
    slide). Every step over HTTP."""
    page, k, per_page = CASES[which]
    path = _PATH[page]
    stem = path.lstrip("/")
    with _served(LodestarState()) as port:
        today = _load(port, which)
        _pressed(port, f"{path}/today", {"today": today.isoformat()})
        before = _state(port, page)
        pages = before["pages"]
        assert pages is not None and len(pages) == k, (which, None if pages is None else len(pages))
        assert [len(one["items"]) for one in pages] == per_page, which
        assert before["layout"] == pages[0] and len(before["continued"]) == k
        assert not any(one.get("links") for one in pages), "a link would add the PDF's annex"
        exports: dict[str, bytes] = {}
        for fmt in ("pptx", "pdf", "xlsx"):
            got = request(port, "GET", f"/export/{fmt}/{stem}")
            assert got.status == 200, (fmt, got.status, got.text[:200])
            exports[fmt] = got.body
        assert _strips_pptx(exports["pptx"]) == [[CUI_MARKING] * 2] * k
        assert _strips_pdf(exports["pdf"]) == [[CUI_MARKING] * 2] * k  # K pages: no annex
        with zipfile.ZipFile(io.BytesIO(exports["xlsx"])) as z:
            assert any(re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n) for n in z.namelist())
        # the marking, switched by the header's own form (UNCLASSIFIED, then back to CUI)
        _pressed(port, "/marking", {"marking": "unclassified", "next": path})
        marked = {
            fmt: request(port, "GET", f"/export/{fmt}/{stem}").body for fmt in ("pptx", "pdf")
        }
        assert _strips_pptx(marked["pptx"]) == [[UNCLASSIFIED_MARKING] * 2] * k
        assert _strips_pdf(marked["pdf"]) == [[UNCLASSIFIED_MARKING] * 2] * k
        # and back: the same form switched to CUI is CUI on every strip again (LAW 1: a route
        # that kept the last marking it was told, or wrote one sentence always, goes red here
        # or above)
        _pressed(port, "/marking", {"marking": "cui", "next": path})
        back_to_cui = {
            fmt: request(port, "GET", f"/export/{fmt}/{stem}").body for fmt in ("pptx", "pdf")
        }
        assert _strips_pptx(back_to_cui["pptx"]) == [[CUI_MARKING] * 2] * k
        assert _strips_pdf(back_to_cui["pdf"]) == [[CUI_MARKING] * 2] * k
        # cleared, then each export dropped back on the page's restore route
        _pressed(port, f"{path}/clear", {})
        assert _state(port, page)["layout"] is None
        for fmt, data in exports.items():
            _upload(port, f"{path}/restore/upload", f"deck.{fmt}", data)
            back = _state(port, page)
            assert back["pages"] is not None and len(back["pages"]) == k, (which, fmt)
            assert back["pages"] == pages, (which, fmt, "the restored deck is not the deck")
            _pressed(port, "/undo", {"next": path})
            assert _state(port, page)["layout"] is None, (which, fmt, "undo left the restore")
