"""The data-date scrubber on a slide of a year below 100 (R34-V2 P2, lead ruling R-195; NUMBERS).

``Date.UTC(y, m, d)`` reads a year from 0 to 99 as 1900 + y (ECMAScript's own rule). The studio's
``addDays`` built the scrubbed date with it, so ONE ArrowLeft on the slider of a slide of 0050-01 …
0050-02 committed the data date 1950-02-27 — 1,900 years off — and the slide's ``days`` (the red
line's place while the slider moves) measured a span across 0099 / 0100 as 1999 … 0100. Measured
in chromium 158 on LODESTAR 2.5's tree before SRC-FIX (R34-V2 p07): year 0050 -> 1950-02-27,
year 0002 -> 1902-02-27, 0099 / 0100 -> 2000-01-30; year 0150 and 2026 right.

THE ORACLE is Python's own calendar: the day the slider stands on (its ``data-first`` plus its
value, in days) and the day before it, worked out with ``datetime`` — never read off the script
under test. Each check has a ``test_mutation_*`` twin that puts ``Date.UTC`` back in the served
script (in memory, never on disk) and asserts the SAME check goes red by name.
"""

from __future__ import annotations

import datetime as dt
import socketserver
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import pytest
from lodestar_probe import multipart, request

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import onepager as op
from web.browser_chrome import chrome_kwargs
from web.onepager_twin import twin_xlsx

TODAY = dt.date(2026, 9, 30)
HEAD = ("Swimlane Name", "Task", "Start", "Finish", "Complete")
#: ``(case, first, last)``: two rows on these dates (ISO cells: ``m/d/yyyy`` read a year below 100
#: as 20yy until LODESTAR 2.7's debt B); the controls 0150 and 2026 were right on the tree before
#: SRC-FIX too
SLIDES = [
    ("year-0050", "0050-01-04", "0050-02-26"),
    ("year-0002", "0002-01-01", "0002-02-26"),
    ("years-0099-0100", "0099-12-04", "0100-01-26"),
    ("year-0150", "0150-01-04", "0150-02-26"),
    ("year-2026", "2026-06-04", "2026-08-26"),
]
#: the served scripts as they were before SRC-FIX (each: the fixed text -> the old text)
OLD_ADD_DAYS = {
    "lodestar_studio.js": (
        'var p = iso.split("-"), d = new Date(0);\n'
        "    d.setUTCFullYear(+p[0], +p[1] - 1, +p[2] + n);",
        'var p = iso.split("-"), d = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2] + n));',
    )
}
OLD_DAYS = {
    "lodestar_slide.js": (
        "var t = new Date(0);\n    t.setUTCFullYear(y, m, d);\n    return t.getTime();",
        "return Date.UTC(y, m, d);",
    )
}


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


@contextmanager
def _studio(
    browser: Any, first: str, last: str, patch: dict[str, tuple[str, str]] | None = None
) -> Iterator[tuple[LodestarState, Any]]:
    """A fresh server whose Timeline holds two rows ``first`` … ``last``, and a page on it.
    ``patch`` rewrites a served asset IN MEMORY (``name -> (new, old)``)."""
    state = LodestarState()
    srv = LodestarServer(0, state, TODAY)
    for name, (new, old) in (patch or {}).items():
        data, ct = srv.assets[name]
        assert new.encode() in data, f"the mutation's anchor moved in {name}: {new!r}"
        srv.assets[name] = (data.replace(new.encode(), old.encode()), ct)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    port = int(srv.server_port)
    book = twin_xlsx((HEAD, ("A", "one", first, last, ""), ("B", "two", first, last, "")))
    body, ctype = multipart({}, "l.xlsx", book)
    got = request(
        port, "POST", "/onepager/upload", body=body, headers=[("Content-Type", ctype)], timeout=60
    )
    assert got.status == 303, got.status
    assert state.onepager is not None and len(state.onepager.items) == 2
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
    ctx.add_init_script("try { sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}")
    page = ctx.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    try:
        page.goto(f"http://127.0.0.1:{port}/onepager")
        page.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
        yield state, page
        assert errors == [], errors
    finally:
        ctx.close()
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def _one_arrow_left(state: LodestarState, page: Any) -> tuple[dt.date, dt.date | None, str]:
    """``(the day the slider stands on, by Python's calendar; the data date committed after ONE
    ArrowLeft and leaving the slider; the date box's text)``."""
    first = page.get_attribute("#lsScrubRange", "data-first")
    value = page.get_attribute("#lsScrubRange", "value")
    assert first and value is not None
    on = dt.date.fromisoformat(first) + dt.timedelta(days=int(value))
    page.focus("#lsScrubRange")
    page.keyboard.press("ArrowLeft")
    box = str(page.evaluate("() => document.getElementById('lsToday').value"))
    page.keyboard.press("Tab")  # leaving the slider commits at once
    page.wait_for_function(
        "() => !LSStudio.view.busy && LSStudio.view.pendingToday === null", timeout=10_000
    )
    page.wait_for_timeout(300)
    return on, state.onepager_today, box


def _commits_the_day_before(state: LodestarState, page: Any, first: str, last: str) -> None:
    """THE check: one ArrowLeft commits the day before the slider's day, in the slide's years."""
    on, committed, box = _one_arrow_left(state, page)
    assert first[:4] <= on.isoformat()[:4] <= last[:4], on
    want = on - dt.timedelta(days=1)
    assert box == want.isoformat(), f"the date box says {box}, not {want}"
    assert committed == want, f"committed {committed}, not {want}"


@pytest.mark.parametrize(("case", "first", "last"), SLIDES, ids=[c for c, _a, _b in SLIDES])
def test_one_arrow_left_commits_the_day_before_in_the_slides_own_year(
    browser: Any, case: str, first: str, last: str
) -> None:
    """ONE ArrowLeft on the scrubber commits the day before the one it stood on — in the slide's
    own year (on the tree before SRC-FIX: 1950-02-27 for year 0050, 1902-02-27 for year 0002,
    2000-01-30 for 0099 / 0100), the date box saying the same."""
    with _studio(browser, first, last) as (state, page):
        _commits_the_day_before(state, page, first, last)


def _counts_as_the_calendar(page: Any, a: str, b: str) -> None:
    """THE check: ``LSSlide.days(a, b)`` is Python's count of days from ``a`` to ``b``."""
    want = (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days
    got = page.evaluate(f"() => LSSlide.days('{a}', '{b}')")
    assert got == want, f"LSSlide.days({a}, {b}) = {got}, not {want}"


@pytest.mark.parametrize(
    ("a", "b"),
    [("0099-12-01", "0100-02-01"), ("0002-01-01", "0003-01-01"), ("2026-01-01", "2026-03-01")],
)
def test_the_slides_day_count_is_the_calendars(browser: Any, a: str, b: str) -> None:
    """``LSSlide.days`` (the red line's place on the slide while the slider moves) counts the
    days between two ISO dates as Python's calendar does — across 0099 / 0100 too (on the tree
    before SRC-FIX: 1999-12-01 … 0100-02-01, about -693,000 days)."""
    with _studio(browser, "0099-12-04", "0100-01-26") as (_state, page):
        _counts_as_the_calendar(page, a, b)


@pytest.mark.parametrize(("case", "first", "last"), SLIDES[:2], ids=[c for c, _a, _b in SLIDES[:2]])
def test_mutation_date_utc_in_add_days_is_named(
    browser: Any, case: str, first: str, last: str
) -> None:
    """MUTATION: ``addDays`` built with ``Date.UTC`` again (the served script, in memory) — the
    same ArrowLeft commits a date of the 1900s, which the check above refuses by name."""
    with (
        _studio(browser, first, last, patch=OLD_ADD_DAYS) as (state, page),
        pytest.raises(AssertionError, match="the date box says 19"),
    ):
        _commits_the_day_before(state, page, first, last)


def test_mutation_date_utc_in_the_slides_days_is_named(browser: Any) -> None:
    """MUTATION: the slide's ``days`` built with ``Date.UTC`` again — the count across 0099 /
    0100 is no longer the calendar's, which the check above refuses by name."""
    with (
        _studio(browser, "0099-12-04", "0100-01-26", patch=OLD_DAYS) as (_state, page),
        pytest.raises(AssertionError, match=r"LSSlide.days\(0099-12-01, 0100-02-01\)"),
    ):
        _counts_as_the_calendar(page, "0099-12-01", "0100-02-01")


#: ISO dates either side of every edge of the label rule (LODESTAR 2.7, build 2, debt B)
LABEL_DAYS = (
    "0002-01-01",
    "0026-03-01",
    "0050-02-26",
    "0100-03-01",
    "0999-12-31",
    "1975-03-01",
    "1999-12-31",
    "2000-01-01",
    "2026-09-01",
    "2099-12-31",
    "2100-01-01",
    "9998-12-31",
    # verify F7: the two-digit window is the pivot's own, 2000-2068
    "2068-12-31",
    "2069-01-01",
    "2075-03-01",
)


def test_the_slides_moving_caption_writes_the_servers_label(browser: Any) -> None:
    """``LSSlide.mdy`` (the data-date caption while the slider moves, before the server's layout
    arrives) writes every date as ``reports.onepager.mdy`` does — four digits outside 2000-2068
    (debt B; on the tree before it ``0026-03-01`` was ``3/1/26`` on the page and the server;
    verify F7 moved the window's end from 2099 to 2068, Python and JS together)."""
    with _studio(browser, "0050-01-04", "0050-02-26") as (_state, page):
        got = page.evaluate("(days) => days.map((d) => LSSlide.mdy(d))", list(LABEL_DAYS))
        assert got == [op.mdy(dt.date.fromisoformat(d)) for d in LABEL_DAYS]
        assert got[1] == "3/1/0026" and got[8] == "9/1/26"
        assert got[-3:] == ["12/31/68", "1/1/2069", "3/1/2075"]
