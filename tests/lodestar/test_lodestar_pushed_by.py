"""Where a slipped task's PUSHING predecessors show (LODESTAR 2.7, item 2): the Compare DATA
drawer, the Excel export's "Compared items" and its "Change log" — Unique IDs only. The slide, the
PowerPoint and the PDF say it in the slide's change box only while "Pushed by / Why" is on
(LODESTAR 2.8.1; off by default: ``test_lodestar_push_on_slide.py``) — with it off, nothing of it
is there (the PPTX / PDF byte pins are the negative check, run beside this module).

* **Appended, never inserted.** A pair of schedules' two tables end with "Prior schedule",
  "Current schedule" (LODESTAR 2.6) and then "Pushed by (Unique ID)" and "Why": every older
  column keeps its letter.
* **A pair with a list in it** (two Excel lists, or a list beside a schedule) has no logic: its
  workbook keeps the columns it had (``test_lodestar_uid_schedule_columns.py`` pins them), and
  the drawer says by name why there is nothing to trace.
* **Not restorable** (record format 4 unchanged): a Compare restored from its own export holds no
  schedule, so every slipped row says the files are needed again — never a guess, never a blank.

Built the way the schedule tests build a Compare: two TP4 files read, each derived as a schedule's
document (swimlane Outline Level, include Active), held in a session's two slots.

Red-first (2026-12-20): against this branch with ``PUSH_HEADERS`` left off the tables (the drawer
and ``compare_tableset``), every header and cell test fails by value; with ``push_cells``
returning ``{}`` the cell tests fail; the browser test fails on the missing heading.
"""

from __future__ import annotations

import datetime as dt
import html
import re
import socketserver
import threading
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports.schedule_push import NOT_HELD, NOT_SCHEDULES
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web import lodestar_studio as studio
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web.lodestar_history import History

TP4 = Path(__file__).resolve().parents[1] / "fixtures" / "test_projects"
TODAY = dt.date(2026, 5, 1)
MAPPING = sr.FieldMapping(lane="std:Outline Level", include="std:Active")
OWN_STARTED = (
    "Its own duration or progress: it had started by the earlier file, and no finish-to-finish or "
    "start-to-finish predecessor pushed it (its start is history)."
)
#: A pair of schedules' "Compared items" headers as LODESTAR 2.6 wrote them (no row columns).
OLD_COMPARED = (
    "Swimlane",
    "Item",
    "Status",
    "Prior type",
    "Prior start",
    "Prior finish",
    "Current type",
    "Current start",
    "Current finish",
    "Start delta (calendar days)",
    "Finish delta (calendar days)",
    "Prior complete",
    "Current complete",
    "Unique ID",
    "Prior name",
    "Prior swimlane",
    "Prior schedule",
    "Current schedule",
)
OLD_LOG = (
    "Unique ID",
    "Swimlane",
    "Item",
    "Status",
    "Change",
    "Prior schedule",
    "Current schedule",
)
PUSH = ("Pushed by (Unique ID)", "Why")
#: v3 → v4's slipped tasks: what pushed each (TP4 as tracked; ``test_schedule_push.py``). LEAD
#: NOTE (A188's started-at-PRIOR ruling, 2026-12-20): 17, 22 and 23 started BETWEEN v3 and v4,
#: so their FS links are judged — pushed by 15, 17 and 17 (the builder pinned "own" for each);
#: 15 was started in both files and stays "own".
V3_V4 = {
    "15": (None, OWN_STARTED),
    "17": ("15", None),
    "22": ("17", None),
    "23": ("17", None),
    "24": ("22, 23", None),
    "25": ("24", None),
    "26": ("25", None),
}


def _doc(version: int) -> Any:
    data = (TP4 / f"TP4_DataCenter_v{version}.xml").read_bytes()
    schedule = sr.read_mspdi(data, f"v{version}.xml")
    return ls.document(schedule, MAPPING, source=f"v{version}.xml", digest=ls.digest(data))


def _pair(prior: int = 3, current: int = 4) -> LodestarState:
    st = LodestarState()
    st.onepager_prior, st.onepager_current = _doc(prior), _doc(current)
    return st


def _table(ts: Any, title: str) -> Any:
    return next(t for t in ts.tables if t.title.startswith(title))


def _cells(table: Any, uid_at: int) -> dict[str, tuple[object, object]]:
    return {str(r[uid_at]): (r[-2], r[-1]) for r in table.rows}


# ── the Excel export ──────────────────────────────────────────────────────────────────────────


def test_the_export_appends_pushed_by_and_why_after_the_file_columns() -> None:
    """The real export door (``compare_workbook``): both tables are their LODESTAR 2.6 selves,
    column for column, then the two new columns — and the slipped rows carry the Unique IDs or
    the reason; every other row is empty there."""
    ts = actions.compare_workbook(_pair(), TODAY)
    assert not isinstance(ts, str)
    rows = _table(ts, "Compared items")
    assert rows.headers == (*OLD_COMPARED, *PUSH)
    assert rows.headers[-4:-2] == oc.SCHEDULE_HEADERS and rows.headers[-2:] == oc.PUSH_HEADERS
    by_uid = _cells(rows, OLD_COMPARED.index("Unique ID"))
    slipped = {str(r[13]) for r in rows.rows if r[2] == oc.SLIPPED}
    assert {u: by_uid[u] for u in slipped} == V3_V4
    assert {by_uid[u] for u in by_uid if u not in slipped} == {(None, None)}
    log = _table(ts, "Change log")
    assert log.headers == (*OLD_LOG, *PUSH)
    logged = _cells(log, 0)
    assert {u: logged[u] for u in V3_V4} == V3_V4
    assert {logged[u] for u in logged if u not in V3_V4} <= {(None, None)}


def test_a_tie_lists_every_pushing_predecessor_and_names_no_task() -> None:
    """v3 → v4 UID 24 was pushed by 22 AND 23 (both drive at 0, both moved): both listed, by
    Unique ID only — no task's name is in either new column (G49)."""
    st = _pair()
    ts = actions.compare_workbook(st, TODAY)
    assert not isinstance(ts, str)
    rows = _table(ts, "Compared items")
    names = {value(t) for t in st.onepager_current.schedule.tasks}  # type: ignore[union-attr]
    for r in rows.rows:
        for cell in r[-2:]:
            assert cell is None or not any(n and n in str(cell) for n in names)


def value(task: sr.SchedTask) -> str:
    return sr.value(task, "std:Name")


def test_a_restored_compare_says_the_files_are_needed_again() -> None:
    """Record format 4 carries no logic: the pair dropped, mapped and exported through the real
    routes, then its own export restored, holds no schedule — so every SLIPPED row's "Why" is the
    sentence asking for the files (never a blank, never a guess) and no Unique ID is given; the
    page's drawer says so too."""
    from schedule_page import Server

    s = Server.start()
    try:
        for slot, version in (("prior", 3), ("current", 4)):
            name = f"TP4_DataCenter_v{version}.xml"
            s.drop(name, (TP4 / name).read_bytes(), slot)
        for slot in ("prior", "current"):
            s.press(
                "/onepager-compare/mapping",
                {"slot": slot, "lane": MAPPING.lane, "include": MAPPING.include},
            )
        live = actions.compare_workbook(s.state, TODAY)
        assert not isinstance(live, str)
        assert _cells(_table(live, "Compared items"), 13)["24"] == ("22, 23", None)
        blob = s.export("xlsx", "compare")
        s.press("/onepager-compare/clear", {})
        s.drop("export.xlsx", blob, "prior", kind="restore")
        back = s.state
        assert back.onepager_prior is not None and back.onepager_prior.schedule is None
        assert back.onepager_current is not None and back.onepager_current.schedule is None
        again = actions.compare_workbook(back, TODAY)
        assert not isinstance(again, str)
        rows = _table(again, "Compared items")
        assert rows.headers[-2:] == PUSH
        by_uid = _cells(rows, OLD_COMPARED.index("Unique ID"))
        assert {u: by_uid[u] for u in V3_V4} == dict.fromkeys(V3_V4, (None, NOT_HELD))
        _caption, _head, drawn = _drawer(back)["Compared tasks"]
        assert {r[-1] for r in drawn if r[2] == oc.SLIPPED} == {NOT_HELD}
    finally:
        s.close()


def test_a_pair_with_a_list_in_it_has_no_push_columns() -> None:
    """A schedule beside an Excel-derived document (a list carries no logic): no new column."""
    st = _pair()
    st.onepager_prior = replace(st.onepager_prior, derived="")  # type: ignore[type-var]
    doc = actions.onepager_compare_doc(st)
    assert doc is not None and not oc.traces_pushes(doc) and oc.push_cells(doc) == {}
    ts = oc.compare_tableset(doc)
    assert _table(ts, "Compared items").headers[-2:] == oc.SCHEDULE_HEADERS
    assert _table(ts, "Change log").headers[-2:] == oc.SCHEDULE_HEADERS


def test_nothing_of_it_reaches_the_slide_or_its_change_box() -> None:
    """With "Pushed by / Why" OFF — the default (LODESTAR 2.8.1; its twin with the switch on is
    ``test_lodestar_push_on_slide.py::test_on_it_reaches_the_slide_the_powerpoint_and_the_pdf``) —
    NOT on the slide, in the PDF or in the slide's change box: the pair's PowerPoint (every
    slide's XML) says nothing of what pushed a task — no "pushed", no reason sentence — though
    seven of its tasks slipped. (The byte-level twin — PPTX and PDF of v3 → v4 and v4 → v5
    identical to the pristine tree's — is the builder's negative check; the PPTX / PDF byte
    pins in the suite hold it.) Red on a mutant that adds "pushed by …" to ``row_changes``."""
    import io
    import zipfile

    from schedule_page import Server

    doc = actions.onepager_compare_doc(_pair())
    assert doc is not None and sum(r.status == oc.SLIPPED for r in doc.rows) == 7
    for r in doc.rows:
        assert not any("push" in change.lower() for change in oc.row_changes(r))
    s = Server.start()
    try:
        for slot, version in (("prior", 3), ("current", 4)):
            name = f"TP4_DataCenter_v{version}.xml"
            s.drop(name, (TP4 / name).read_bytes(), slot)
        for slot in ("prior", "current"):
            s.press(
                "/onepager-compare/mapping",
                {"slot": slot, "lane": MAPPING.lane, "include": MAPPING.include},
            )
        blob = s.export("pptx", "compare")
    finally:
        s.close()
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        xml = " ".join(
            z.read(n).decode("utf-8", "replace") for n in z.namelist() if n.endswith(".xml")
        )
    assert "ushed" not in xml and "duration or progress" not in xml and NOT_HELD not in xml


# ── the DATA drawer ───────────────────────────────────────────────────────────────────────────


def _text(fragment: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", fragment))


def _drawer(st: LodestarState) -> dict[str, tuple[str, list[str], list[list[str]]]]:
    main = studio.studio_state(st, History(), "compare", TODAY, TODAY)["regions"]["main"]
    start = main.index("id=lsData")
    drawer = main[start : main.index("</table></div>", start) + len("</table></div>")]
    out = {}
    for table in re.findall(r"<table[^>]*>.*?</table>", drawer, re.S):
        caption = _text(re.search(r"<caption>(.*?)</caption>", table, re.S).group(1))  # type: ignore[union-attr]
        head = [_text(c) for c in re.findall(r"<th>(.*?)</th>", table)]
        body = table.split("<tbody>")[1]
        rows = [
            [_text(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
            for row in re.findall(r"<tr>(.*?)</tr>", body, re.S)
        ]
        out[caption.split(" — ")[0]] = (caption, head, rows)
    return out


def test_the_drawer_ends_both_tables_with_pushed_by_and_why() -> None:
    tables = _drawer(_pair())
    caption, head, rows = tables["Compared tasks"]
    assert head[-4:] == ["Prior schedule", "Current schedule", *PUSH]
    uid_at = head.index("Unique ID")
    got = {r[uid_at]: (r[-2], r[-1]) for r in rows}
    # LEAD NOTE: 23 started between v3 and v4 (pushed by 17, A188's ruling); the started-in-both
    # witness of the "own" sentence moves to 15 (the builder's assert was 23 → "own").
    assert got["24"] == ("22, 23", "—") and got["23"] == ("17", "—")
    assert got["15"] == ("—", OWN_STARTED)
    assert "the Unique IDs of the predecessors that pushed it" in caption
    caption, head, rows = tables["Change log"]
    assert head[-4:] == ["Prior schedule", "Current schedule", *PUSH]
    assert {r[0]: r[-2] for r in rows}["24"] == "22, 23"


def test_the_drawer_of_a_pair_with_a_list_says_why_nothing_is_traced() -> None:
    st = _pair()
    st.onepager_prior = replace(st.onepager_prior, derived="")  # type: ignore[type-var]
    caption, head, _rows = next(v for k, v in _drawer(st).items() if k.startswith("Compared"))
    assert head[-2:] == ["Prior schedule", "Current schedule"]
    assert NOT_SCHEDULES in caption


# ── in a real browser, the default view ─────────────────────────────────────────────────────


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    from web.browser_chrome import chrome_kwargs

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


def test_the_compare_drawer_shows_the_columns_in_the_default_view(browser: Any) -> None:
    """The DATA drawer of a pair of schedules, opened in a real browser in the DEFAULT view (no
    view chosen: Bright): both new headings render visible, and UID 24's row reads "22, 23"."""
    state = _pair()
    srv = LodestarServer(0, state, TODAY)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    ctx.add_init_script("try { sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}")
    page = ctx.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    try:
        page.goto(f"http://127.0.0.1:{srv.server_port}/onepager-compare")
        assert page.evaluate("document.documentElement.dataset.theme") == "bright"
        page.click("[data-ls-data]")
        assert page.is_visible("#lsData")
        for heading in PUSH:
            th = page.locator("#lsData table").first.locator("th", has_text=heading)
            assert th.count() == 1 and th.is_visible(), heading
        row = page.locator("#lsData table").first.locator(
            "tr", has=page.locator("td", has_text="22, 23")
        )
        assert row.count() == 1
        assert errors == [], errors
    finally:
        ctx.close()
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)
