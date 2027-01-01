"""POLARIS² reads the workbook's marking on EVERY request, not once (LAW 1; R-77 (2), R-92, R-97).

The workbook's printed header and footer follow the session's marking: ADR-0113's
``CONTROLLED UNCLASSIFIED INFORMATION (CUI)`` while the session is CLASSIFIED, the page's own
UNCLASSIFIED sentence once the operator asserts UNCLASSIFIED.
``tests/reports/test_workbook_marking.py`` holds that for a session marked BEFORE ``create_app``
and never changed — so a ``_export_response`` that read the marking ONCE, when the app was built,
passed it (lane X's first verifier, T1: the mutant survived every test that could see it). The
operator changes the marking while the program runs, through AI Settings (``POST /settings``),
so here the marking is flipped by that real route AFTER ``create_app``, in BOTH directions, and
every workbook is read back on each step:

* from the default CLASSIFIED launch: CUI -> UNCLASSIFIED -> CUI (the CUI bytes come back);
* from a launch that LOADS a saved UNCLASSIFIED setting (ADR-0404: ``create_app()`` with no
  injected state reads the settings file) -> CLASSIFIED -> UNCLASSIFIED. Its middle step is the
  dangerous direction: a stale read there prints "Unclassified" on a CUI workbook.

On each step the page's own strip and the workbook's header must agree. Every oracle is typed by
hand (the two sentences, Excel's ``&C`` centring code); nothing here is a value the code under
test printed. The settings file goes to the per-test ``SF_SETTINGS_DIR`` the autouse fixture in
``tests/conftest.py`` sets — never the operator's real settings.

The two tests above fetch only the One-Pager's workbooks. Lane X's second verifier (T-W1, R-108)
showed that left 38 of the 41 workbook routes through ``_export_response`` held by no test: a
``_export_response`` that printed "Unclassified" in a CUI session on every route but the
One-Pager's three (W1b), or kept the original defect there (W1a), passed every test. So the last
test here reaches EVERY route of the app's own route table whose endpoint calls
``_export_response`` — enumerated from ``app.routes``, never a hand list, and cross-checked
against the table's ``/export/`` paths — in both markings, flipped by ``POST /settings``.
"""

from __future__ import annotations

import io
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from schedule_forensics.engine.metrics.ribbon import ribbon_offender_map
from schedule_forensics.engine.resources import compute_resource_loading
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web.app import create_app
from schedule_forensics.web.state import SessionState

#: ADR-0113's words: every sheet of a CUI session's workbook (typed here).
ADR0113 = "CONTROLLED UNCLASSIFIED INFORMATION (CUI)"
#: The UNCLASSIFIED sentence the page's strip and the slide's strips carry (typed here).
UNC = "Unclassified • no CUI controls asserted"
#: The page strip's CUI sentence (typed here) — what the page says while the session is CUI.
CUI_STRIP = "Controlled Unclassified Information • CUI"
_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"

#: A list export (6 sheets) and the template (1 sheet): both through ``_export_response``.
_EXPORTS = ("/export/xlsx/onepager", "/export/xlsx/onepager-template")


def _headers(data: bytes) -> set[tuple[str, str]]:
    """Every worksheet's (oddHeader, oddFooter), read through an XML parser."""
    out: set[tuple[str, str]] = set()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = [n for n in z.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)]
        assert names, "a workbook with no worksheet"
        for name in names:
            hf = ET.fromstring(z.read(name)).find(f"{_NS}headerFooter")
            assert hf is not None, name
            out.add((hf.findtext(f"{_NS}oddHeader") or "", hf.findtext(f"{_NS}oddFooter") or ""))
    return out


def _list_book() -> bytes:
    head = ("Swimlane", "Task", "Start", "Finish")
    rows = (("Lane A", "Pour slab", "03/02/2026", "03/20/2026"),)
    return render_xlsx(TableSet("list", (Table("Sheet1", head, rows),)))


def _upload(client: TestClient) -> None:
    got = client.post(
        "/onepager/upload", files={"file": ("list.xlsx", _list_book())}, follow_redirects=False
    )
    assert got.status_code in (200, 303), got.status_code


def _mark(client: TestClient, classification: str) -> None:
    """The operator's own road: AI Settings' form, posted to the real route."""
    got = client.post(
        "/settings",
        data={"classification": classification, "backend": "null"},
        follow_redirects=False,
    )
    assert got.status_code == 303, got.status_code


def _step(client: TestClient, unclassified: bool) -> dict[str, bytes]:
    """The page's strip and every workbook say the SAME marking; returns the workbooks."""
    page = client.get("/settings").text
    strip, other = (UNC, CUI_STRIP) if unclassified else (CUI_STRIP, UNC)
    assert strip in page and other not in page, f"the page's strip is not {strip!r}"
    words = "&C" + (UNC if unclassified else ADR0113)
    books: dict[str, bytes] = {}
    for path in _EXPORTS:
        got = client.get(path)
        assert got.status_code == 200, path
        assert _headers(got.content) == {(words, words)}, (path, unclassified)
        books[path] = got.content
    return books


def test_the_workbook_follows_post_settings_from_a_classified_launch() -> None:
    """CUI at launch, UNCLASSIFIED by ``POST /settings``, CUI again by ``POST /settings`` — each
    workbook follows on the next request, and the CUI bytes are the first CUI bytes again."""
    client = TestClient(create_app(SessionState()))
    _upload(client)
    first = _step(client, unclassified=False)
    _mark(client, "UNCLASSIFIED")
    _step(client, unclassified=True)
    _mark(client, "CLASSIFIED")
    assert _step(client, unclassified=False) == first


def test_the_workbook_follows_post_settings_from_a_saved_unclassified_launch(
    tmp_path: Path,
) -> None:
    """A launch that LOADS a saved UNCLASSIFIED setting (no injected state), then CLASSIFIED by
    ``POST /settings`` — the under-marking direction — then UNCLASSIFIED again."""
    saver = TestClient(create_app(SessionState()))
    _mark(saver, "UNCLASSIFIED")
    saved = list((tmp_path / "sf-state").glob("*.json"))
    assert saved, "POST /settings saved no settings file under the test's SF_SETTINGS_DIR"
    client = TestClient(create_app())  # reads the saved setting, as the next launch does
    _upload(client)
    _step(client, unclassified=True)
    _mark(client, "CLASSIFIED")
    _step(client, unclassified=False)
    _mark(client, "UNCLASSIFIED")
    _step(client, unclassified=True)


#: The golden pair (two versions of one schedule): every analysis, trend, compare and what-if
#: route has something to export once both are loaded.
_GOLDEN = Path(__file__).resolve().parents[1] / "fixtures" / "golden" / "project2_5"
#: How many workbook routes pass through ``_export_response`` at this head: 46 ``/export/`` paths,
#: four of them a slide's (41 and two before ADR-0612). A FLOOR, so the enumeration below can never
#: quietly come back empty; a new route raises the count by itself.
_ROUTES_AT_LEAST = 42
#: Slides, not workbooks: ``tests/web/test_marco_in_polaris.py`` holds the marking of each.
_SLIDES = ("/export/pptx/", "/export/pdf/")


def _workbook_routes(app: FastAPI) -> list[str]:
    """Every path of the app's own route table whose endpoint calls ``_export_response`` (it
    closes over it), checked against a second reading of the same table: every ``/export/``
    path that is not a slide's. A route that writes a workbook some other way, or a
    ``_export_response`` route outside ``/export/``, makes the two disagree."""
    via: set[str] = set()
    under_export: set[str] = set()
    for route in app.routes:
        path = str(getattr(route, "path", ""))
        code = getattr(getattr(route, "endpoint", None), "__code__", None)
        if code is not None and "_export_response" in code.co_freevars:
            via.add(path)
        if path.startswith("/export/") and not path.startswith(_SLIDES):
            under_export.add(path)
    assert via == under_export, (sorted(via - under_export), sorted(under_export - via))
    assert len(via) >= _ROUTES_AT_LEAST, sorted(via)
    return sorted(via)


def _load_everything(client: TestClient, app: FastAPI) -> tuple[str, dict[str, dict[str, str]]]:
    """Load what every workbook route exports from — the golden pair, a One-Pager list, a
    Compare pair, one asked question — and return the newer schedule's key and the query each
    drill route needs (chosen from the loaded schedule; an input, never an oracle)."""
    for name in ("Project2", "Project5"):
        data = (_GOLDEN / f"{name}.mspdi.xml").read_bytes()
        got = client.post("/upload", files={"files": (f"{name}.mspdi.xml", data, "text/xml")})
        assert got.status_code == 200, (name, got.status_code)
    _upload(client)
    for slot in ("prior", "current"):
        got = client.post(
            "/onepager-compare/upload",
            data={"slot": slot},
            files={"file": (f"{slot}.xlsx", _list_book())},
            follow_redirects=False,
        )
        assert got.status_code in (200, 303), (slot, got.status_code)
    asked = client.post("/api/ask", data={"question": "Is the project improving over time?"})
    assert asked.status_code == 200, asked.status_code
    st = app.state.session
    key = next(k for k in st.schedules if "5" in k)
    labels = [s.source_file or s.name for s in st.schedules.values()]
    a = st.analysis_for(key, st.schedules[key])
    res = next(r for r in compute_resource_loading(a.scoped, a.cpm, "month").resources if r.series)
    metric = next(m for m, uids in ribbon_offender_map(a.scoped, a.cpm, a.audit).items() if uids)
    pair = {"a": labels[0], "b": labels[1]}
    params = {
        "/export/{fmt}/driving-tiers/{name}": {"target": "143"},
        "/export/{fmt}/path/{name}": {"target": "143"},
        "/export/{fmt}/field-forecast": {"field": "Resource"},
        "/export/{fmt}/float-band/{name}": {"band": "1"},
        "/export/{fmt}/ribbon-drill/{name}": {"metric": metric},
        "/export/{fmt}/workbench-drill/{name}": {"metric": "DCMA06"},
        "/export/{fmt}/resource-drill": {
            "resource": str(res.resource_id),
            "period": res.series[0].period,
            "bucket": "month",
        },
        "/export/{fmt}/whatif": pair,
        "/export/{fmt}/whatif-added": pair,
    }
    return key, params


def test_every_workbook_route_follows_post_settings() -> None:
    """EVERY route through ``_export_response`` (from the route table): CUI at launch, then
    UNCLASSIFIED, then CUI again, each by the real ``POST /settings``; every sheet of every
    workbook says the session's words on each step — never "Unclassified" in a CUI session
    (W1b), never ADR-0113's CUI words left in an UNCLASSIFIED one (W1a)."""
    app = create_app(SessionState())
    client = TestClient(app)
    routes = _workbook_routes(app)
    key, params = _load_everything(client, app)
    wrong: list[tuple[str, str, object]] = []
    for word in ("", "UNCLASSIFIED", "CLASSIFIED"):
        if word:
            _mark(client, word)
        unclassified = word == "UNCLASSIFIED"
        page = client.get("/settings").text
        strip, other = (UNC, CUI_STRIP) if unclassified else (CUI_STRIP, UNC)
        assert strip in page and other not in page, f"the page's strip is not {strip!r}"
        words = "&C" + (UNC if unclassified else ADR0113)
        for path in routes:
            url = path.replace("{fmt}", "xlsx").replace("{name}", key)
            got = client.get(url, params=params.get(path, {}))
            if got.status_code != 200:
                wrong.append((word or "launch", path, got.status_code))
            elif _headers(got.content) != {(words, words)}:
                wrong.append((word or "launch", path, sorted(_headers(got.content))))
    assert wrong == [], wrong
