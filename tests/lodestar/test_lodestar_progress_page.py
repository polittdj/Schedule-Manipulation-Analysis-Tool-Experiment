"""The page beside the slide says what the slide draws, and every printed sheet says where it came
from (LODESTAR 2.5, stage D2e — CONTRACT ruling 15, LAW 1; LEAD-RULINGS-A178 R-43, R-46, R-50).

Before this stage the studio's Compare page still said "the slide itself does not draw driving
slack yet" (it has since G1-G3), its help said nothing of the shading on a bar, and the studio's
printed sheets carried the two marking strips but NOT the source line every exported slide and
PDF page carries. What is held here:

* **The page line** — the driving-slack section's last sentence no longer says "yet", and what
  it now says is TRUE of the slide in every state the section can be in: a pair of schedules with
  the switches on and off, a mixed pair, a cleared target, a target in neither file, a task off
  the target's path, a task CURRENT added and one it removed — on one slide and on a deck of
  three. The expected runs are typed here, or worked from the page's own tables by the
  SENTENCE's rule; never from the layout.
* **The help** says what the shading on a bar is, on every page that shows the help.
* **``source``** — the studio's state (``/api/state``, the page's boot block, every studio
  call's answer) carries the SOURCE LINE of the slides it shows: the very string each export
  route hands its renderer, captured at the call site and compared with a line TYPED here. The
  clock is frozen and is another day than the data date; every date window leaves items off (the
  whole count is asserted beside the typed line that lacks it — for every session that HAS a
  window, whatever its id says); one slide and a deck; ONE item, both a list of one with all
  dates and the one a window leaves of three; an Excel list, a pair of lists, a schedule, a pair
  of schedules. No slide: no line.
* **The preview** answers the line of the slide IT lays out — a slide box that shows a preview
  when it is printed says the preview's line.
* **The five-painter judge, the studio's two** (the other three are in
  ``tests/reports/test_onepager_painters_render.py``, which builds the pair): the SCREEN — each
  slide of a pair of schedules that needs three, walked through the pager and judged against the
  page of the deck the exports lay out — and the PRINT — one sheet per slide on Letter and on
  A4, each with its slide, its two marking strips and ONE source line, the export's. LAW 1: a
  column nobody chose and a target that is not drawn are in neither; a file NAMED with the five
  marks reaches every sheet as text.
* **The line is for the print, and it prints** — on screen, while the print stands built behind
  the print dialog, no source line is laid out (one slide and a deck, both pages, fired by the
  event and by the studio's own Print button); under print media its ink is judged as it reaches
  the sheet (the fill's alpha and every opacity counted) and its own box is rasterised: a line
  that paints nothing is named.
* **A long line is WHOLE on its sheet** — under file names at the 120-character cap the line
  needs more than one line of type: on one slide and on a deck, on both pages, on Letter, A4, a
  wider sheet and one narrower than a name, every sheet's line is set in more than one line of
  type where it needs it, none of it clipped, its box inside the sheet, every character showing
  ink where it stands. A line kept on one line and clipped, held one line high, run off the
  sheet or painted in part is named, by both readers.

A print is read as the browser lays it out under print media after ``beforeprint`` (the event
``page.pdf()`` itself fires), and counted by the ``/Type /Page`` objects of the PDF — never
through poppler: this module launches a browser, so CI's ``browser`` job runs it and fails on
any skip. Where a test names a PAPER for the layout, the paper is stood in for by a viewport
the size of its printable box (:data:`PAPER`). The tests that need no browser keep it behind
the ``browser`` fixture, so the ``test`` and ``floor`` jobs (no playwright) run them all the
same.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import json
import re
import socketserver
import sys
import threading
from collections import Counter
from collections.abc import Iterator
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

import pytest
import test_lodestar_studio_browser as sb
import test_lodestar_studio_schedule_controls as cc
from lodestar_probe import multipart, request, twin_xlsx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reports"))
import page_space_painters as painters
import test_onepager_painters_render as pr
from test_onepager_schedule_tables import _chain, _doc, _pair

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.web import lodestar_actions as studio_actions
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.web.htmlkit import CUI_MARKING
from web.browser_chrome import chrome_kwargs

# ── the words, TYPED (the oracle: never read from the module under test) ──────────────────────

#: What the page said before this stage — false since the slide draws driving slack.
OLD_CLAUSE = "does not draw driving slack yet"
#: The driving-slack section's fine line: its first sentence (unchanged) and its second (D2e).
FIRST_SENTENCE = (
    "Driving-slack values are in the tables under the slide (DATA) and in the Excel export "
    "whenever a target is set."
)
SECOND_SENTENCE = (
    "The two switches are kept with the slides and their exports; while driving slack is shown "
    "and both slots hold a schedule, a task that has a CURRENT value carries it after its label "
    "on its slide (DS, in working days) — the target task marked as the target, any other with "
    "PRIOR's value and the change when the change is shown and PRIOR has a value."
)
#: The help's clause on the shading (after "a check beside a task at 100 % complete").
HELP_CLAUSE = (
    "a check beside a task at 100 % complete; the part of a task's bar done through its Stop "
    "date is shaded, to whole days (the whole bar once the task is complete; a summary's bar "
    "never is). "
    # lead note: LODESTAR 2.10 says here what the number after a name is, and that the two differ
    "A bar in progress, a summary's too, has the file's own % complete after its name. Both "
    "look the same in every swimlane. The two can "
    "differ: the shading ends at a date, and time in which the work stopped counts in it. “Hide % "
    "complete” in the Format menu takes both off the slide. A task is known by its Unique ID"
)
#: The words a schedule's page may not say of a schedule (the census's own stem, re-typed).
_STEM = re.compile(
    r"(?<![-\w])[Rr]ows?\b(?!-)|[Cc]olumn|(?<![-\w.])[Ss]heets?\b|no calendar|usable|list first"
    r"|[Ss]kipped|No list loaded|One list loaded"
)

# ── the clock, the data date and the lists (the source line's fixtures) ───────────────────────

#: The computer's date (the server's fixed clock) and the operator's data date — never the same
#: day, so a line dated by the wrong one is seen.
CLOCK = dt.date(2026, 3, 9)
DATA = dt.date(2026, 3, 4)
MB = 8 * 1024 * 1024
HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
#: Three items; under :data:`WINDOW` (8 March to 30 April 2026) ``Design`` (2 to 6 March) is
#: left off — 2 of the 3 stay.
ROWS: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Flight", 1, "Design", "3/2/2026", "3/6/2026", ""),
    ("Flight", 2, "Build", "3/9/2026", "3/20/2026", ""),
    ("Ground", 3, "Ship", "4/1/2026", "4/1/2026", ""),
)
#: The PRIOR list: ``Build`` finished a week earlier and there was no ``Ship`` — against
#: :data:`ROWS` three compared rows (Design the same, Build moved, Ship new); the window leaves
#: ``Design`` off on both sides: 2 of the 3.
PRIOR_ROWS: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Flight", 1, "Design", "3/2/2026", "3/6/2026", ""),
    ("Flight", 2, "Build", "3/9/2026", "3/13/2026", ""),
)
ONE_ROWS: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Flight", 2, "Build", "3/9/2026", "3/20/2026", ""),
)
ONE_PRIOR_ROWS: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Flight", 2, "Build", "3/9/2026", "3/13/2026", ""),
)
WINDOW = (dt.date(2026, 3, 8), dt.date(2026, 4, 30))
#: A later window (25 March to 30 April 2026) that leaves ONE item of :data:`ROWS`: ``Design``
#: (ends 6 March) and ``Build`` (ends 20 March) are off, ``Ship`` (1 April) stays — 1 of the 3.
#: The pair: ``Design`` and ``Build`` end by 20 March on BOTH sides, the new ``Ship`` stays — 1 of
#: the 3 compared rows.
LAST_WINDOW = (dt.date(2026, 3, 25), dt.date(2026, 4, 30))
#: LODESTAR's window for the two schedules (4 to 31 March 2026). The schedule ``_chain()`` holds
#: four one-day tasks — 1 on 3/2, 2 on 3/3, 3 on 3/5, 4 on 3/6: 1 and 2 end before the 4th, so 2
#: of the 4 stay. The pair ``_chain()`` -> ``_chain(4)`` moves task 2 from 3/3 to 3/4: row 1 is
#: off (3/2 on both sides), row 2 stays (its CURRENT day is the window's first), 3 and 4 are
#: inside — 3 of the 4 rows.
SCHEDULE_WINDOW = (dt.date(2026, 3, 4), dt.date(2026, 3, 31))
#: THE DECK'S LIST: 7 rows that end on 6 February (a month before the window opens) and 130 that
#: start on 10, 11 or 12 March and run 30 days, all in one swimlane — 137 in the list, 130 inside
#: the window, and 130 overlapping rows are more than one slide holds.
LONG_EARLY, LONG_INSIDE = 7, 130
MARKS = 'Area & "Team" <b>\'s'


def _long_rows() -> tuple[tuple[object, ...], ...]:
    out: list[tuple[object, ...]] = [HEAD]
    for i in range(LONG_EARLY):
        out.append(("Flight", 900 + i, f"Early {i:02d}", "2/2/2026", "2/6/2026", ""))
    for i in range(LONG_INSIDE):
        first = dt.date(2026, 3, 10) + dt.timedelta(days=i % 3)
        last = first + dt.timedelta(days=30)
        out.append(
            ("Flight", 1000 + i, f"Row {i:03d}", f"{first:%m/%d/%Y}", f"{last:%m/%d/%Y}", "")
        )
    return tuple(out)


def _list(rows: tuple[tuple[object, ...], ...], name: str) -> Any:
    """An Excel list as LODESTAR reads it, under the file name it arrived with."""
    doc = act.read_list(twin_xlsx(rows, omit_blank=True), name, max_bytes=MB)
    assert not isinstance(doc, str), doc
    return doc


def _lists(windowed: bool, kind: str, window: tuple[dt.date, dt.date] = WINDOW) -> LodestarState:
    """A session of Excel lists — ``kind``: ``short`` (three items, one slide), ``one`` (ONE item)
    or ``long`` (the deck's list) — on BOTH pages, the data date set, and ``window`` (when
    ``windowed``) or none."""
    rows, prior, stem = {
        "short": (ROWS, PRIOR_ROWS, ""),
        "one": (ONE_ROWS, ONE_PRIOR_ROWS, "one-"),
        "long": (_long_rows(), _long_rows(), "long-"),
    }[kind]
    held = window if windowed else None
    return LodestarState(
        onepager=_list(rows, f"{stem}list.xlsx"),
        onepager_prior=_list(prior, f"{stem}before.xlsx"),
        onepager_current=_list(rows, f"{stem}after.xlsx"),
        onepager_today=DATA,
        onepager_window=held,
        onepager_compare_window=held,
    )


def _schedules(windowed: bool) -> LodestarState:
    """A schedule on the Timeline and a pair of schedules on Compare (the committed builders'
    four-task chain), the data date set, and LODESTAR's window or none."""
    prior, current = _pair(_chain(), _chain(4), 4)
    window = SCHEDULE_WINDOW if windowed else None
    return LodestarState(
        onepager=_doc(_chain()),
        onepager_prior=prior,
        onepager_current=current,
        onepager_today=DATA,
        onepager_window=window,
        onepager_compare_window=window,
    )


#: THE ORACLE: ``(session, page)`` -> the source line, TYPED BY HAND from the fixtures above, the
#: number of slides, and what the WHOLE list (the whole comparison) holds — the count a window's
#: line must NOT say. The day is the clock's (9 March), never the data date (4 March).
SOURCES: dict[str, tuple[Any, str, str, int, int]] = {
    "list, window": (
        lambda: _lists(True, "short"),
        "timeline",
        "Source: list.xlsx · 2 items · generated 2026-03-09 by LODESTAR",
        1,
        3,
    ),
    "list, all dates": (
        lambda: _lists(False, "short"),
        "timeline",
        "Source: list.xlsx · 3 items · generated 2026-03-09 by LODESTAR",
        1,
        3,
    ),
    "pair of lists, window": (
        lambda: _lists(True, "short"),
        "compare",
        "Prior: before.xlsx · Current: after.xlsx · 2 rows · moves in calendar days · "
        "generated 2026-03-09 by LODESTAR",
        1,
        3,
    ),
    "pair of lists, all dates": (
        lambda: _lists(False, "short"),
        "compare",
        "Prior: before.xlsx · Current: after.xlsx · 3 rows · moves in calendar days · "
        "generated 2026-03-09 by LODESTAR",
        1,
        3,
    ),
    "ONE item": (
        lambda: _lists(False, "one"),
        "timeline",
        "Source: one-list.xlsx · 1 items · generated 2026-03-09 by LODESTAR",
        1,
        1,
    ),
    "ONE compared row": (
        lambda: _lists(False, "one"),
        "compare",
        "Prior: one-before.xlsx · Current: one-after.xlsx · 1 rows · moves in calendar days · "
        "generated 2026-03-09 by LODESTAR",
        1,
        1,
    ),
    "ONE item left by a window": (
        lambda: _lists(True, "short", LAST_WINDOW),
        "timeline",
        "Source: list.xlsx · 1 items · generated 2026-03-09 by LODESTAR",
        1,
        3,
    ),
    "ONE compared row left by a window": (
        lambda: _lists(True, "short", LAST_WINDOW),
        "compare",
        "Prior: before.xlsx · Current: after.xlsx · 1 rows · moves in calendar days · "
        "generated 2026-03-09 by LODESTAR",
        1,
        3,
    ),
    "deck of a list, window": (
        lambda: _lists(True, "long"),
        "timeline",
        "Source: long-list.xlsx · 130 items · generated 2026-03-09 by LODESTAR",
        2,
        137,
    ),
    "deck of a list, all dates": (
        lambda: _lists(False, "long"),
        "timeline",
        "Source: long-list.xlsx · 137 items · generated 2026-03-09 by LODESTAR",
        2,
        137,
    ),
    "deck of a pair of lists, window": (
        lambda: _lists(True, "long"),
        "compare",
        "Prior: long-before.xlsx · Current: long-after.xlsx · 130 rows · moves in calendar days "
        "· generated 2026-03-09 by LODESTAR",
        2,
        137,
    ),
    "deck of a pair of lists, all dates": (
        lambda: _lists(False, "long"),
        "compare",
        "Prior: long-before.xlsx · Current: long-after.xlsx · 137 rows · moves in calendar days "
        "· generated 2026-03-09 by LODESTAR",
        2,
        137,
    ),
    "schedule, window": (
        lambda: _schedules(True),
        "timeline",
        "Source: plan.xml · 2 items · generated 2026-03-09 by LODESTAR",
        1,
        4,
    ),
    "schedule, all dates": (
        lambda: _schedules(False),
        "timeline",
        "Source: plan.xml · 4 items · generated 2026-03-09 by LODESTAR",
        1,
        4,
    ),
    "pair of schedules, window": (
        lambda: _schedules(True),
        "compare",
        "Prior: prior.xml · Current: current.xml · 3 rows · moves in calendar days · "
        "generated 2026-03-09 by LODESTAR",
        1,
        4,
    ),
    "pair of schedules, all dates": (
        lambda: _schedules(False),
        "compare",
        "Prior: prior.xml · Current: current.xml · 4 rows · moves in calendar days · "
        "generated 2026-03-09 by LODESTAR",
        1,
        4,
    ),
}
_STEMS = {"timeline": "onepager", "compare": "onepager-compare"}
#: The four call sites of ``web/onepager_actions.py``, by the renderer each one calls.
SITES = {
    "timeline": ("render_onepager_deck_pptx", "render_onepager_deck_pdf"),
    "compare": ("render_onepager_compare_deck_pptx", "render_onepager_compare_deck_pdf"),
}


# ── the instruments ───────────────────────────────────────────────────────────────────────────


@contextlib.contextmanager
def _serving(st: LodestarState, clock: dt.date = CLOCK) -> Iterator[cc.Live]:
    """LODESTAR serving ``st``, its clock fixed at ``clock``."""
    srv = LodestarServer(0, st, clock)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield cc.Live(srv, st, thread)
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


@pytest.fixture
def handed(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, str]]:
    """``(call site, the source= it handed)`` for every renderer call — each renderer patched
    where the export action looks it up, and still called, so the export is the real one."""
    seen: list[tuple[str, str]] = []

    def spy(site: str) -> Any:
        real = getattr(act, site)

        def render(*args: Any, **kwargs: Any) -> bytes:
            seen.append((site, kwargs["source"]))
            return bytes(real(*args, **kwargs))

        return render

    for sites in SITES.values():
        for site in sites:
            monkeypatch.setattr(act, site, spy(site))
    return seen


def _exported(live: cc.Live, page: str, handed: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """What the page's two export routes hand their renderers RIGHT NOW (PowerPoint, then PDF) —
    ``[]`` when both refuse (422: no slide)."""
    del handed[:]
    codes = [
        request(live.port, "GET", f"/export/{fmt}/{_STEMS[page]}").status for fmt in ("pptx", "pdf")
    ]
    assert codes in ([200, 200], [422, 422]), codes
    assert len(handed) == (2 if codes[0] == 200 else 0), (codes, handed)
    return list(handed)


def _boot(live: cc.Live, page: str) -> dict[str, Any]:
    """The state the page's own HTML boots its script from (the ``lsState`` JSON block)."""
    got = request(live.port, "GET", cc.PATH[page])
    assert got.status == 200
    m = re.search(r'<script type="application/json" id=lsState>(.*?)</script>', got.text, re.S)
    assert m is not None
    return dict(json.loads(m.group(1)))


def _call(live: cc.Live, verb: str, /, **fields: Any) -> dict[str, Any]:
    got = request(
        live.port,
        "POST",
        f"/api/{verb}",
        body=json.dumps(fields).encode(),
        headers=[cc.JSON_CT],
    )
    assert got.status == 200, (verb, got.status, got.body[:200])
    return dict(json.loads(got.body))


class _Tables(HTMLParser):
    """Every ``<table>`` of a page as rows of cell texts."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tables: list[list[list[str]]] = []
        self._cell: list[str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "table":
            self.tables.append([])
        elif tag == "tr" and self.tables:
            self.tables[-1].append([])
        elif tag in ("td", "th") and self.tables and self.tables[-1]:
            self._cell = []

    def handle_data(self, data: str) -> None:
        if self._cell is not None:
            self._cell.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag in ("td", "th") and self._cell is not None:
            self.tables[-1][-1].append(" ".join("".join(self._cell).split()))
            self._cell = None


PRIOR_DS = "Prior driving slack (working days)"
CURRENT_DS = "Current driving slack (working days)"
CHANGE_DS = "Driving slack change (working days)"


def _table_values(main: str) -> dict[str, tuple[str | None, str | None, str | None]]:
    """``Unique ID -> (PRIOR's value, CURRENT's value, the change)`` as the page's own compared-
    rows table says them — ``None`` for a cell that reads "—" and for a table that has no
    driving-slack fields at all (no target set)."""
    reader = _Tables()
    reader.feed(main)
    (table,) = [t for t in reader.tables if t and "Prior finish" in t[0] and "Unique ID" in t[0]]
    head = table[0]
    uid = head.index("Unique ID")
    out = {}
    for row in table[1:]:
        cells = []
        for name in (PRIOR_DS, CURRENT_DS, CHANGE_DS):
            cell = row[head.index(name)] if name in head else "—"
            cells.append(None if cell == "—" else cell)
        out[row[uid]] = (cells[0], cells[1], cells[2])
    return out


def _said(
    values: tuple[str | None, str | None, str | None],
    *,
    is_target: bool,
    shown: bool,
    both: bool,
    change_shown: bool,
) -> str:
    """The run :data:`SECOND_SENTENCE` SAYS a drawn task carries — its clauses, one by one:
    nothing unless driving slack is shown and both slots hold a schedule; nothing without a
    CURRENT value; the target marked as the target; any other with PRIOR's value and the change
    when the change is shown and PRIOR has a value; else the value alone."""
    prior, current, change = values
    if not (shown and both) or current is None:
        return ""
    if is_target:
        return f"DS {current} d (target)"
    if change_shown and prior is not None and change is not None:
        return f"DS {current} d (was {prior} d, {change} d)"
    return f"DS {current} d"


def _slides(state: dict[str, Any]) -> list[dict[str, Any]]:
    """Every slide of a state: its ``pages``, or its one ``layout``."""
    return list(state["pages"] or [state["layout"]])


def _section(state: dict[str, Any]) -> str:
    """The driving-slack section's text, as the state's rail writes it."""
    # PAGE RE-HOMED (LODESTAR 2.8, item 12): Data ▸ Driving slack, a pane of the menu bar.
    # Was: state["regions"]["rail"]
    m = re.search(r"<section\b[^>]*\bid=lsSlack\b.*?</section>", state["regions"]["bar"], re.S)
    assert m is not None, "no driving-slack section"
    return cc._text(m.group(0))


def _agreement(
    state: dict[str, Any], *, target: int | None, shown: bool, both: bool, change_shown: bool
) -> tuple[list[tuple[str, str]], list[str]]:
    """``(name, run)`` of every item of every slide, and what DISAGREES with the page line: an
    item whose run is not the one the sentence says for its values in the page's own table."""
    values = _table_values(state["regions"]["main"])
    runs, wrong = [], []
    for k, slide in enumerate(_slides(state), start=1):
        for it in slide["items"]:
            want = _said(
                values[str(it["uid"])],
                is_target=str(it["uid"]) == str(target),
                shown=shown,
                both=both,
                change_shown=change_shown,
            )
            runs.append((str(it["name"]), str(it["slack"])))
            if it["slack"] != want:
                wrong.append(f"slide {k}, {it['name']}: {it['slack']!r}, the line says {want!r}")
    return runs, wrong


# ── T1 / T2: the page line ────────────────────────────────────────────────────────────────────


def _added_and_removed(*, current: bool) -> bytes:
    """A five-task plan for the line's two edge clauses. PRIOR: 1 Design (Mon) -> 2 Build (Tue)
    -> 3 Test (Thu) -> 4 Ship (Fri), and 8 Old (Wed) after 1 and before 4. CURRENT: Build slips
    to Wednesday, ``Old`` is GONE and 6 Extra (Thu) is NEW, after 1 and before 4."""
    tasks = [
        cc._task(0, cc.TITLE, (cc.MON[0], cc.FRI[1]), "Program"),
        cc._task(1, "Design", cc.MON, "Engineering"),
        cc._task(2, "Build", cc.WED if current else cc.TUE, "Engineering", cc._link(1)),
        cc._task(3, "Test", cc.THU, "Verification", cc._link(2)),
        cc._task(4, "Ship", cc.FRI, "Verification", cc._link(3), cc._link(6 if current else 8)),
        cc._task(6, "Extra", cc.THU, "Verification", cc._link(1))
        if current
        else cc._task(8, "Old", cc.WED, "Verification", cc._link(1)),
    ]
    defs = [
        (cc.TEXT1, "Text1", "Swimlane"),
        (cc.TEXT2, "Text2", "Phase"),
        (cc.TEXT3, "Text3", "Area"),
        (cc.TEXT4, "Text4", "Owner"),
        (cc.FLAG1, "Flag1", "One Pager"),
        (cc.FLAG2, "Flag2", "Wider"),
    ]
    head = "".join(
        f"<ExtendedAttribute><FieldID>{fid}</FieldID><FieldName>{raw}</FieldName>"
        f"<Alias>{alias}</Alias></ExtendedAttribute>"
        for fid, raw, alias in defs
    )
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {cc.NS}><Name>{cc.TITLE}</Name>'
        f"<StartDate>{cc.MON[0]}</StartDate><CalendarUID>1</CalendarUID>"
        f"<ExtendedAttributes>{head}</ExtendedAttributes><Calendars>{cc._CALENDAR}</Calendars>"
        f"<Tasks>{''.join(tasks)}</Tasks></Project>"
    ).encode()


def test_the_page_no_longer_says_the_slide_draws_no_driving_slack(live: cc.Live) -> None:
    """Ruling 15: the page says nothing the program does not do. A pair of schedules, on ONE
    slide and on a deck of three: the driving-slack section is on the page — as the server
    writes it with scripting off, and in the state's menu bar (item 12; was its rail) — and
    nowhere says the slide "does not draw driving slack yet". Red on 7c0fed12: it says so on
    both."""
    cc._mapped_pair(live)
    with pr.pair_served() as deck:
        for one, slides in ((live, 1), (deck, 3)):
            state = one.api("compare")
            assert len(_slides(state)) == slides
            for where, text in (
                ("the page", cc._text(one.page("compare").text)),
                # PAGE RE-HOMED (LODESTAR 2.8, item 12): the section is Data ▸ Driving slack, a
                # pane of the menu bar. Was ("the state's rail", …["regions"]["rail"])
                ("the state's menu bar", cc._text(state["regions"]["bar"])),
            ):
                assert FIRST_SENTENCE in text, (slides, where)  # the section IS there
                assert OLD_CLAUSE not in text and " yet." not in _section(state), (slides, where)


#: A change below zero is written with the real minus sign (U+2212), as the tables write it.
MINUS = "\N{MINUS SIGN}"
#: The cc pair's runs with target 4 (Ship) and both switches on, BY HAND (one-day tasks; Design
#: Mon, Build Tue in PRIOR and Wed in CURRENT, Test Thu, Ship Fri; 1 -> 2 -> 3 -> 4): Test ends
#: Thursday and Ship starts Friday — it cannot slip: 0. Build: PRIOR Tue -> Test Thu leaves
#: Wednesday free: 1; CURRENT Wed -> Thu: 0; the change 0 - 1 = -1. Design: PRIOR Mon -> Build
#: Tue: 0 of its own plus Build's 1 = 1; CURRENT Mon -> Build Wed leaves Tuesday free: 1 plus
#: Build's 0 = 1; the change 0. Ship is the target.
A1_RUNS = [
    ("Design", "DS 1.00 d (was 1.00 d, +0.00 d)"),
    ("Build", f"DS 0.00 d (was 1.00 d, {MINUS}1.00 d)"),
    ("Test", "DS 0.00 d (was 0.00 d, +0.00 d)"),
    ("Ship", "DS 0.00 d (target)"),
]
#: Target 3 (Test) with the change NOT shown: Design and Build as above, CURRENT's values alone;
#: Test is the target; Ship comes AFTER the target — it has no value, and carries nothing.
D_RUNS = [("Design", "DS 1.00 d"), ("Build", "DS 0.00 d"), ("Test", "DS 0.00 d (target)")]
D_RUNS.append(("Ship", ""))
#: The added-and-removed pair, target 4, both switches on. Extra (NEW: Thursday, then Ship on
#: Friday) cannot slip: CURRENT's 0, and PRIOR has no value for it — the value alone. Old
#: (REMOVED) has no CURRENT value: nothing. Design: CURRENT Mon -> Build Wed (Tuesday free) 1 +
#: 0, or Mon -> Extra Thu (Tue, Wed free) 2 + 0: the least, 1; PRIOR Mon -> Build Tue 0 + 1, or
#: Mon -> Old Wed (Tuesday free) 1 + Old's 1 (Thursday free before Ship): the least, 1.
EDGE_RUNS = Counter(
    {
        ("Design", "DS 1.00 d (was 1.00 d, +0.00 d)"): 1,
        ("Build", f"DS 0.00 d (was 1.00 d, {MINUS}1.00 d)"): 1,
        ("Test", "DS 0.00 d (was 0.00 d, +0.00 d)"): 1,
        ("Ship", "DS 0.00 d (target)"): 1,
        ("Extra", "DS 0.00 d"): 1,
        ("Old", ""): 1,
    }
)


def test_the_page_says_what_the_slide_draws_while_driving_slack_is_shown(live: cc.Live) -> None:
    """The line, byte for byte, and its TRUTH: in every state the section can be in, each drawn
    task carries exactly the run the sentence says for the values the page's own table shows —
    and the runs are the ones typed above by hand. Walked on ONE server (each step a form a
    browser would post): no switch on; both on; a task off the target's path; a target in
    neither file; the target cleared with the switch left on; an Excel list over PRIOR (a task
    HAS a CURRENT value there and the slide carries none: "both slots hold a schedule"). Then a
    task CURRENT added and one it removed; then the deck of three. Red on 7c0fed12: the line."""

    def held(one: cc.Live, **state: Any) -> list[tuple[str, str]]:
        api = one.api("compare")
        text = _section(api)
        assert text.endswith(f"{FIRST_SENTENCE} {SECOND_SENTENCE}"), text[-420:]
        assert ("Driving slack: shown" in text) == state["shown"], text
        runs, wrong = _agreement(api, **state)
        assert wrong == [], wrong
        return runs

    assert _STEM.findall(SECOND_SENTENCE) == []
    cc._mapped_pair(live)
    live.press("/onepager-compare/target", {"target": "4"})
    # the target set and NO switch on: every task has a value in the table, the slide none
    off = held(live, target=4, shown=False, both=True, change_shown=False)
    assert [run for _name, run in off] == ["", "", "", ""]
    assert _table_values(live.api("compare")["regions"]["main"])["1"] == ("1.00", "1.00", "+0.00")
    live.press("/onepager-compare/slack", {"show": "on"})
    live.press("/onepager-compare/slack", {"change": "on"})
    assert held(live, target=4, shown=True, both=True, change_shown=True) == A1_RUNS
    live.press("/onepager-compare/slack", {"change": "off"})
    live.press("/onepager-compare/target", {"target": "3"})
    assert held(live, target=3, shown=True, both=True, change_shown=False) == D_RUNS
    live.press("/onepager-compare/target", {"target": "99"})
    assert cc._slack(live) == (99, True, False)
    none = held(live, target=99, shown=True, both=True, change_shown=False)
    assert [run for _name, run in none] == ["", "", "", ""]
    live.press("/onepager-compare/target", {"action": "clear"})
    assert cc._slack(live) == (None, True, False)
    assert [r for _n, r in held(live, target=None, shown=True, both=True, change_shown=False)] == [
        "",
        "",
        "",
        "",
    ]
    # an Excel list over PRIOR: CURRENT still has its values — the table says so — and the slide
    # carries none, as the line says ("and both slots hold a schedule")
    live.press("/onepager-compare/target", {"target": "4"})
    live.press("/onepager-compare/slack", {"change": "on"})
    cc._drop(live, "prior.xlsx", twin_xlsx(list(cc.LIST_ROWS)), "prior")
    mixed = live.api("compare")
    assert _table_values(mixed["regions"]["main"])["1"] == (None, "1.00", None)
    assert "Driving slack: shown" in _section(mixed) and cc.MIXED_LINE in _section(mixed)
    assert [r for _n, r in held(live, target=4, shown=True, both=False, change_shown=True)] == [
        "",
        "",
        "",
        "",
    ]
    # a task CURRENT added, and one it removed
    with _serving(LodestarState(onepager_today=None), cc.TODAY) as edge:
        cc._drop(edge, "March.xml", _added_and_removed(current=False), "prior")
        cc._drop(edge, "April.xml", _added_and_removed(current=True), "current")
        cc._choose(edge, "prior")
        cc._choose(edge, "current")
        edge.press("/onepager-compare/target", {"target": "4"})
        edge.press("/onepager-compare/slack", {"show": "on"})
        edge.press("/onepager-compare/slack", {"change": "on"})
        got = Counter(held(edge, target=4, shown=True, both=True, change_shown=True))
        assert got == EDGE_RUNS, got
    # the deck of three: every slide's runs are the ones the line says — 121 of them
    with pr.pair_served() as deck:
        runs = held(deck, target=pr.PAIR_TARGET, shown=True, both=True, change_shown=True)
        assert len(_slides(deck.api("compare"))) == 3
        assert sum(1 for _name, run in runs if run) == len(runs) == 121


# ── T3: the help ──────────────────────────────────────────────────────────────────────────────


def test_the_help_says_how_a_bar_is_shaded(live: cc.Live) -> None:
    """ "What a schedule gives" says what the shading on a bar is — the part done through the
    Stop date, to whole days, the whole bar of a complete task, never a summary's — wherever the
    help shows: both EMPTY pages, and both pages while a schedule WAITS for its fields (its file
    dropped, nothing chosen yet). Red on 7c0fed12: the help says nothing of shading."""
    assert _STEM.findall(HELP_CLAUSE) == []
    for page in ("timeline", "compare"):
        assert HELP_CLAUSE in cc._text(live.page(page).text), ("empty", page)
    cc._drop(live, "March.xml", cc.PRIOR_XML)
    cc._drop(live, "March.xml", cc.PRIOR_XML, "prior")
    for page in ("timeline", "compare"):
        text = cc._text(live.page(page).text)
        assert "What a schedule gives" in text and HELP_CLAUSE in text, ("waiting", page)


@pytest.fixture
def live() -> Iterator[cc.Live]:
    with _serving(LodestarState(onepager_today=None), cc.TODAY) as one:
        yield one


# ── ``source``: the studio's state says the line the export routes hand their renderers ───────


@pytest.mark.parametrize("ident", list(SOURCES))
def test_the_state_says_the_line_each_export_route_hands_its_renderer(
    ident: str, handed: list[tuple[str, str]]
) -> None:
    """``source`` in ``/api/state`` AND in the page's own boot block IS the string the page's
    PowerPoint and PDF routes hand their renderers — and the line typed here: the WINDOW's count
    (never the whole list's, asserted beside it), the clock's day (never the data date), on one
    slide and on a deck, at ONE item (a list of one; the one a window leaves of three), for lists
    and for schedules. It sits just before the three pages keys. Red on 7c0fed12: the state has
    no such key."""
    make, page, typed, slides, whole = SOURCES[ident]
    st = make()
    # the controls: what the WHOLE list (the whole comparison) holds, and the two dates
    if page == "timeline":
        assert st.onepager is not None and len(st.onepager.items) == whole
        window = st.onepager_window
    else:
        log = act.onepager_compare_doc(st)
        assert log is not None and len(log.rows) == whole
        window = st.onepager_compare_window
    # the SESSION's own window decides, never a word of the id — which must say what is so
    assert ("window" in ident) == (window is not None), "the id and its session disagree"
    if window is not None:
        assert f"· {whole} " not in typed, "the window leaves nothing off: the case proves nothing"
    assert DATA != CLOCK and DATA.isoformat() not in typed and CLOCK.isoformat() in typed
    with _serving(st) as live:
        state = live.api(page)
        assert (len(state["pages"]) if state["pages"] else 1) >= slides
        assert (state["pages"] is None) == (slides == 1), ident
        assert state["dataDate"] == DATA.isoformat()
        assert state["source"] == typed
        keys = list(state)
        assert keys[keys.index("source") + 1 :] == ["pages", "continued", "more", "regions"]
        boot = _boot(live, page)
        assert boot["source"] == typed and "pages" not in boot
        assert _exported(live, page, handed) == [(site, typed) for site in SITES[page]]


def test_a_deck_of_a_pair_of_schedules_says_its_windows_count(
    handed: list[tuple[str, str]],
) -> None:
    """THE PAIR (three slides): with no window its line is the pair's own typed one ("121
    rows"), and under a date window that leaves 56 of its 121 rows off it still needs a deck and
    says the window's count. BY HAND, window 16 to 31 March 2026 (a row stays when its PRIOR or its
    CURRENT bar touches the window): task i starts on working day ``i % 10`` and ends five
    working days on — it ends on or after the 16th (working day 10) when ``i % 10`` is 5 to 9:
    12 x 5 = 60 tasks; in CURRENT every third task ends a day later, which brings in the tasks
    with ``i % 10 == 4`` and ``i % 3 == 0`` — 24, 54, 84, 114: 4 more; and the target (30
    March). 60 + 4 + 1 = 65 of the 121 rows."""
    typed = (
        "Prior: March.xml · Current: April.xml · 65 rows · moves in calendar days · "
        "generated 2026-09-01 by LODESTAR"
    )
    with pr.pair_served() as live:
        live.state.onepager_today = dt.date(2026, 3, 20)
        # first with NO window: the three slides, all 121 rows, the pair's own typed line
        whole = live.api("compare")
        assert len(whole["pages"]) == 3 and sum(len(p["items"]) for p in whole["pages"]) == 121
        assert whole["source"] == pr.PAIR_SOURCE[True] and "· 121 rows ·" in pr.PAIR_SOURCE[True]
        assert whole["dataDate"] == "2026-03-20"
        assert _boot(live, "compare")["source"] == pr.PAIR_SOURCE[True]
        assert _exported(live, "compare", handed) == [
            (site, pr.PAIR_SOURCE[True]) for site in SITES["compare"]
        ]
        live.state.onepager_compare_window = (dt.date(2026, 3, 16), dt.date(2026, 3, 31))
        state = live.api("compare")
        assert state["pages"] is not None and len(state["pages"]) >= 2
        assert sum(len(p["items"]) for p in state["pages"]) == 65
        assert state["source"] == typed != pr.PAIR_SOURCE[True]
        assert state["dataDate"] == "2026-03-20" and "2026-03-20" not in typed
        assert _boot(live, "compare")["source"] == typed
        assert _exported(live, "compare", handed) == [(site, typed) for site in SITES["compare"]]


def test_a_deck_of_a_schedule_says_its_count_with_a_window_and_without(
    handed: list[tuple[str, str]],
) -> None:
    """A SCHEDULE that needs a deck on the Timeline — the pair's PRIOR file alone (120 tasks and
    the target, one swimlane), dropped and its fields chosen through the forms, the data date and
    the window set through the studio's own calls. BY HAND: with all dates 120 + 1 = 121 items;
    under the window 16 to 31 March 2026 task i (working days ``i % 10`` to ``i % 10 + 5``) ends
    on or after the 16th (working day 10) when ``i % 10`` is 5 to 9 — 12 x 5 = 60 tasks — and
    the target is on the 30th: 61 of the 121, still more than one slide holds."""
    whole = "Source: March.xml · 121 items · generated 2026-03-09 by LODESTAR"
    windowed = "Source: March.xml · 61 items · generated 2026-03-09 by LODESTAR"
    t = "timeline"
    with _serving(LodestarState(onepager_today=None)) as live:
        cc._drop(live, "March.xml", pr.pair_xml(slipped=False))
        cc._choose(live, "list")
        dated = _call(live, "today", page=t, today=DATA.isoformat())
        assert dated["dataDate"] == DATA.isoformat() != CLOCK.isoformat()
        for typed, count, change in (
            (whole, 121, None),
            (windowed, 61, {"start": "2026-03-16", "end": "2026-03-31"}),
        ):
            answer = dated if change is None else _call(live, "window", page=t, **change)
            state = live.api(t)
            assert state["pages"] is not None and len(state["pages"]) >= 2, count
            assert sum(len(p["items"]) for p in state["pages"]) == count
            assert answer["source"] == state["source"] == _boot(live, t)["source"] == typed
            assert _exported(live, t, handed) == [(site, typed) for site in SITES[t]]


def test_with_no_slide_the_state_says_no_line(handed: list[tuple[str, str]]) -> None:
    """No slide, no line — ``source`` is ``null`` (the key is still there) and the exports
    refuse: nothing loaded, on both pages; a date window that holds nothing; a schedule that
    waits for its fields."""
    far = (dt.date(2031, 1, 1), dt.date(2031, 12, 31))
    empty_window = _lists(True, "short")
    empty_window.onepager_window = empty_window.onepager_compare_window = far
    with _serving(LodestarState(onepager_today=DATA)) as live:
        cc._drop(live, "March.xml", cc.PRIOR_XML)  # dropped; its fields not chosen
        waiting = live.api("timeline")
        assert waiting["layout"] is None and waiting["source"] is None
        assert _exported(live, "timeline", handed) == []
    for st in (LodestarState(onepager_today=DATA), empty_window):
        with _serving(st) as live:
            for page in ("timeline", "compare"):
                state = live.api(page)
                assert state["layout"] is None and "source" in state, page
                assert state["source"] is None and _boot(live, page)["source"] is None, page
                assert _exported(live, page, handed) == [], page


def test_every_studio_call_answers_the_line_the_exports_would_hand_right_now(
    handed: list[tuple[str, str]],
) -> None:
    """After EVERY state-changing route the studio has, the answer's ``source`` is what the two
    export routes hand their renderers at that moment (or ``null`` while they refuse) — walked
    through every action of ``lodestar_actions.ACTIONS`` and undo / redo, on the Timeline with
    an Excel list and on Compare with a pair of schedules; typed where the line moves."""
    done: set[str] = set()

    def after(live: cc.Live, page: str, answer: dict[str, Any], verb: str) -> str | None:
        done.add(verb)
        assert answer["page"] == page
        routes = _exported(live, page, handed)
        want = [(site, answer["source"]) for site in SITES[page]] if routes else []
        assert routes == want and (answer["source"] is None) == (routes == []), (verb, routes)
        return None if answer["source"] is None else str(answer["source"])

    def upload(live: cc.Live, name: str, data: bytes, **fields: str) -> dict[str, Any]:
        route = "/onepager-compare/upload" if fields.get("slot") else "/onepager/upload"
        body, ctype = multipart(fields, name, data)
        got = request(
            live.port,
            "POST",
            route,
            body=body,
            headers=[("Content-Type", ctype), ("Accept", "application/json")],
        )
        assert got.status == 200, (name, got.status, got.body[:200])
        return dict(json.loads(got.body))

    with _serving(LodestarState(onepager_today=None)) as live:
        t = "timeline"
        book = twin_xlsx(ROWS, omit_blank=True)
        line = after(live, t, upload(live, "list.xlsx", book), "upload")
        assert line == "Source: list.xlsx · 3 items · generated 2026-03-09 by LODESTAR"
        assert after(live, t, _call(live, "title", page=t, title="Renamed"), "title") == line
        windowed = _call(live, "window", page=t, start="2026-03-08", end="2026-04-30")
        line = after(live, t, windowed, "window")
        assert line == "Source: list.xlsx · 2 items · generated 2026-03-09 by LODESTAR"
        # the data date is the operator's; the line's day stays the clock's
        dated = _call(live, "today", page=t, today="2026-03-20")
        assert dated["dataDate"] == "2026-03-20" and after(live, t, dated, "today") == line
        keys = [x["key"] for x in dated["linkable"]]
        linked = _call(live, "links", page=t, action="add", pred=keys[0], succ=keys[1], kind="FS")
        assert len(linked["links"]) == 1 and after(live, t, linked, "links") == line
        assert after(live, t, _call(live, "marking", page=t), "marking") == line
        assert after(live, t, _call(live, "risks", page=t), "risks") == line
        assert after(live, t, _call(live, "undo", page=t), "undo") == line
        assert after(live, t, _call(live, "redo", page=t), "redo") == line
        assert after(live, t, _call(live, "clear", page=t), "clear") is None
        line = after(live, t, _call(live, "example", page=t), "example")
        assert line == "Source: example-list.xlsx · 6 items · generated 2026-03-09 by LODESTAR"
        # LODESTAR 2.8 (build 3, item 11): a swimlane's colour changes no word of the line
        coloured = _call(live, "colours", page=t, lane1="Dallas", colour1="Rose")
        assert after(live, t, coloured, "colours") == line
        grounded = _call(live, "grounds", page=t, lane1="Dallas", ground1="Grey")  # 2.8.1
        assert after(live, t, grounded, "grounds") == line
        # LODESTAR 2.10: nor does the timeline's rows
        scaled = _call(live, "timescale", page=t, row3="quarters:short")
        assert after(live, t, scaled, "timescale") == line
        # ...nor whether the % complete is shown
        assert after(live, t, _call(live, "percent", page=t, percent="off"), "percent") == line
        # LODESTAR 2.8 (build 3, item 8): an item added by hand is counted, and said
        handed_in = _call(
            live,
            "manual",
            page=t,
            name="By hand",
            kind="milestone",
            start="2026-04-01",
            lane="Dallas",
        )
        assert after(live, t, handed_in, "manual") == (
            "Source: example-list.xlsx · 7 items (1 added by hand) · generated 2026-03-09 by "
            "LODESTAR"
        )
        # ... said while the mark is ON only: with it OFF the line counts the item and says no
        # "added by hand" (lead ruling R-A190-2 on V-A190-5) — and says it again once it is on
        hidden = _call(live, "manual", page=t, action="mark", mark="off")
        assert after(live, t, hidden, "manual") == (
            "Source: example-list.xlsx · 7 items · generated 2026-03-09 by LODESTAR"
        )
        shown = _call(live, "manual", page=t, action="mark", mark="on")
        assert after(live, t, shown, "manual") == (
            "Source: example-list.xlsx · 7 items (1 added by hand) · generated 2026-03-09 by "
            "LODESTAR"
        )
        assert after(live, t, _call(live, "manual", page=t, action="clear"), "manual") == line
        # LODESTAR 2.7 (build 2, item 9): a Timeline of TWO schedules names both files, and the
        # line goes back to one file when one is removed (``parts``)
        upload(live, "March.xml", cc.PRIOR_XML)
        _call(live, "mapping", page=t, lane=cc.LANE, include=cc.FLAG)
        line = after(live, t, upload(live, "April.xml", cc.CURRENT_XML, add="1"), "upload")
        assert line == (
            "Sources: March.xml + April.xml · 8 items · generated 2026-03-09 by LODESTAR"
        )
        line = after(live, t, _call(live, "parts", page=t, action="remove", part="2"), "parts")
        assert line == "Source: March.xml · 4 items · generated 2026-03-09 by LODESTAR"
        # Compare: a pair of schedules through the forms' API twins
        c = "compare"
        assert (
            after(live, c, upload(live, "March.xml", cc.PRIOR_XML, slot="prior"), "upload") is None
        )
        upload(live, "April.xml", cc.CURRENT_XML, slot="current")
        for slot in ("prior", "current"):
            mapped = _call(live, "mapping", page=c, slot=slot, lane=cc.LANE, include=cc.FLAG)
            line = after(live, c, mapped, "mapping")
        assert line == (
            "Prior: March.xml · Current: April.xml · 4 rows · moves in calendar days · "
            "generated 2026-03-09 by LODESTAR"
        )
        assert after(live, c, _call(live, "target", page=c, target="4"), "target") == line
        assert after(live, c, _call(live, "slack", page=c, show="on"), "slack") == line
        # LODESTAR 2.8.1: "Pushed by / Why" changes no word of the line
        assert after(live, c, _call(live, "push", page=c, push="on"), "push") == line
        swapped = after(live, c, _call(live, "swap", page=c), "swap")
        assert swapped == (
            "Prior: April.xml · Current: March.xml · 4 rows · moves in calendar days · "
            "generated 2026-03-09 by LODESTAR"
        )
    assert done == set(studio_actions.ACTIONS) | {"undo", "redo"}, sorted(
        done ^ (set(studio_actions.ACTIONS) | {"undo", "redo"})
    )


# ── the preview answers the line of the slide IT lays out ─────────────────────────────────────


def test_a_preview_answers_the_previewed_slides_own_line() -> None:
    """``POST /api/preview`` lays out a COPY of the session with a proposed change, and its
    answer's ``source`` is that copy's line (R-50): a window that leaves ``Design`` off says "2
    items" while the session still says 3; a proposed data date leaves the line's day the
    clock's; an empty page's example says the example's; a deck's preview and Compare's say
    theirs — and the session is untouched. Red on 7c0fed12: the answer has no such key."""
    with _serving(_lists(False, "short")) as live:
        t = "timeline"
        before = live.api(t)["source"]
        assert before == "Source: list.xlsx · 3 items · generated 2026-03-09 by LODESTAR"
        got = _call(live, "preview", page=t, window=["2026-03-08", "2026-04-30"])
        assert got["source"] == "Source: list.xlsx · 2 items · generated 2026-03-09 by LODESTAR"
        assert len(got["layout"]["items"]) == 2
        keys = list(got)
        assert keys[keys.index("source") + 1 :] == ["pages", "continued", "more"]
        dated = _call(live, "preview", page=t, today="2026-04-01")
        assert dated["dataDate"] == "2026-04-01" and dated["source"] == before
        pair = _call(live, "preview", page="compare", window=["2026-03-08", "2026-04-30"])
        assert pair["source"] == (
            "Prior: before.xlsx · Current: after.xlsx · 2 rows · moves in calendar days · "
            "generated 2026-03-09 by LODESTAR"
        )
        far = _call(live, "preview", page=t, window=["2031-01-01", "2031-12-31"])
        assert far["layout"] is None and far["source"] is None
        assert live.api(t)["source"] == before and live.state.onepager_window is None
    with _serving(LodestarState(onepager_today=None)) as live:
        got = _call(live, "preview", page="timeline", example=True)
        assert got["source"] == (
            "Source: example-list.xlsx · 6 items · generated 2026-03-09 by LODESTAR"
        )
        assert live.state.onepager is None and live.api("timeline")["source"] is None
    with _serving(_lists(False, "long")) as live:
        got = _call(live, "preview", page="timeline", window=["2026-03-08", "2026-04-30"])
        assert len(got["pages"]) >= 2 and got["source"] == (
            "Source: long-list.xlsx · 130 items · generated 2026-03-09 by LODESTAR"
        )
        assert live.api("timeline")["source"] == (
            "Source: long-list.xlsx · 137 items · generated 2026-03-09 by LODESTAR"
        )


# ══ in a browser ══════════════════════════════════════════════════════════════════════════════


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


@contextlib.contextmanager
def _on(
    browser: Any,
    live: cc.Live,
    path: str,
    *,
    view: str = "dark",
    patch: dict[str, tuple[str, str]] | None = None,
) -> Iterator[Any]:
    """A fresh browser page on ``live``'s ``path`` — the studio in ``view``, the tour seen.
    ``patch`` rewrites a served asset IN MEMORY (``name -> (old, new)``): a mutation of the
    product the browser runs, never of the file on disk. No page error may be left behind."""
    for name, (old, new) in (patch or {}).items():
        data, ct = live.server.assets[name]
        assert old.encode() in data, f"the mutation's anchor moved in {name}: {old!r}"
        live.server.assets[name] = (data.replace(old.encode(), new.encode()), ct)
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
    ctx.add_init_script(
        f"try {{ localStorage.setItem('lodestar-view', '{view}');"
        " sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
    )
    page = ctx.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    try:
        page.goto(f"http://127.0.0.1:{live.port}{path}")
        page.wait_for_function("() => window.LSStudio && document.querySelector('#lsSlide svg')")
        yield page
        assert errors == [], errors
    finally:
        ctx.close()


#: One slide as the studio painted it: its finished parts, their marks, its driving-slack runs
#: (each a ``tspan`` INSIDE its label's own text) and the pager's words.
_PAINTED = """() => ({
  spans: document.querySelectorAll('#lsSlide .lss-done-span').length,
  marks: document.querySelectorAll('#lsSlide .lss-done-mark').length,
  runs: [...document.querySelectorAll('#lsSlide text.lss-label tspan.lss-slack')]
    .map(t => t.textContent.trim()),
  groups: document.querySelectorAll('#lsSlide [data-key]').length,
  of: document.getElementById('lsPageOf').textContent,
  text: document.querySelector('#lsSlide svg').textContent,
  markup: document.documentElement.outerHTML})"""

#: Fire the print as ``page.pdf()`` and the browser's own print do (``beforeprint``).
_BEFORE_PRINT = "() => { dispatchEvent(new Event('beforeprint')); }"
_AFTER_PRINT = "() => { dispatchEvent(new Event('afterprint')); }"

#: Every printed sheet AS LAID OUT UNDER PRINT MEDIA — a deck's ``.ls-print-page`` sheets, or the
#: ONE slide's print zone: its children's classes in order, its marking strips, its source
#: line(s) with what makes a line SEEN (a box, displayed, visible, PLACED inside its sheet between
#: the slide and the second strip, its ink AS IT REACHES the white sheet as a WCAG contrast ratio
#: — the fill's alpha and every opacity counted, ``sb._INK_JS`` — and that it holds text only),
#: and what its slide draws. :func:`_printed` adds each line's own box as laid out and painted.
_SHEETS = (
    r"""() => {
"""
    + sb._INK_JS
    + r"""
  const visible = (el) => getComputedStyle(el).visibility === 'visible'
    && getComputedStyle(el).display !== 'none' && el.getClientRects().length > 0;
  const deck = [...document.querySelectorAll('#lsPrintPages .ls-print-page')];
  const sheets = deck.length ? deck : [...document.querySelectorAll('.ls-print-zone')];
  return sheets.map(p => ({
    kids: [...p.children].filter(c => getComputedStyle(c).display !== 'none')
      .map(c => c.id === 'lsSlide' || c.classList.contains('ls-print-host') ? 'slide'
        : c.classList.contains('ls-print-source') ? 'source'
        : c.classList.contains('ls-print-mark') ? 'mark' : c.className),
    marks: [...p.querySelectorAll('.ls-print-mark')].map(m => [visible(m), m.textContent.trim()]),
    source: [...p.querySelectorAll('.ls-print-source')].map(n => ({
      seen: visible(n) && n.getBoundingClientRect().height > 0, text: n.textContent,
      placed: placed(n, p), elements: n.childElementCount, contrast: ink(n),
      ground: getComputedStyle(n).backgroundColor})),
    slide: !!p.querySelector('svg') && visible(p.querySelector('svg')),
    keys: [...p.querySelectorAll('[data-key]')].map(g => g.getAttribute('data-key')),
    spans: p.querySelectorAll('.lss-done-span').length,
    marksDrawn: p.querySelectorAll('.lss-done-mark').length,
    runs: [...p.querySelectorAll('text.lss-label tspan.lss-slack')].map(t => t.textContent.trim()),
    text: p.textContent, b: p.querySelectorAll('b').length}));
}"""
)
_LINES_LEFT = "() => document.querySelectorAll('.ls-print-source, #lsPrintPages').length"


def _printed(page: Any) -> list[dict[str, Any]]:
    """The sheets a print would give right now: ``beforeprint`` fired (twice — the builder must
    build ONCE), read under print media, then the screen's media back. Each source line that is
    seen and placed also carries ``whole``: its own box as the browser LAYS IT OUT AND PAINTS it
    under print media (``sb._line_whole``: its scroll sizes, its rows of type, its dark, white
    and all pixels, the characters that show no ink where they stand). And every time, before the
    print medium is set: the lines just built are NOT laid out on screen (the line is for the
    print alone)."""
    page.evaluate(_BEFORE_PRINT)
    page.evaluate(_BEFORE_PRINT)
    assert sb._screen_problems(page) == []
    page.emulate_media(media="print")
    try:
        sheets = list(page.evaluate(_SHEETS))
        for n, sheet in enumerate(sheets):
            for j, line in enumerate(sheet["source"]):
                shown = line["seen"] and line["placed"]
                line["whole"] = sb._line_whole(page, n, j) if shown else None
        return sheets
    finally:
        page.emulate_media(media="null")  # the emulation OFF again (``None`` would keep it)


def _line_problems(sheets: list[dict[str, Any]], line: str) -> list[str]:
    """What is wrong with the printed sheets' SOURCE LINES against ``line``: each sheet must
    carry exactly ONE, seen, inside the sheet between its slide and its second marking strip, its
    text the line and nothing but text, in an ink that reads on the white sheet (WCAG AA,
    4.5 : 1, the ink's alpha and every opacity counted) — that ink really painted in the line's
    own box, and the line WHOLE there: nothing of it clipped, every character showing ink where
    it stands (``sb._whole_problem``)."""
    problems = []
    for n, sheet in enumerate(sheets, start=1):
        if sheet["kids"] != ["mark", "slide", "source", "mark"]:
            problems.append(f"sheet {n}: laid out as {sheet['kids']}")
        if len(sheet["source"]) != 1:
            problems.append(f"sheet {n}: {len(sheet['source'])} source line(s)")
            continue
        (got,) = sheet["source"]
        if got["text"] != line:
            problems.append(f"sheet {n}: the line reads {got['text']!r}")
        if not got["seen"]:
            problems.append(f"sheet {n}: the line is not seen under print media")
        elif not got["placed"]:
            problems.append(f"sheet {n}: the line is not {sb._PLACED}")
        elif painted := sb._ink_problem(got["text"], tuple(got["whole"]["ink"])):
            problems.append(f"sheet {n}: the line's box shows {painted}")
        elif cut := sb._whole_problem(got["whole"]):
            problems.append(f"sheet {n}: {cut}")
        if got["elements"]:
            problems.append(f"sheet {n}: the line holds {got['elements']} element(s)")
        if got["contrast"] < 4.5 or got["ground"] != "rgb(255, 255, 255)":
            problems.append(f"sheet {n}: ink {got['contrast']:.2f} : 1 on {got['ground']}")
    return problems


def _pdf_pages(page: Any, fmt: str) -> int:
    pdf = page.pdf(landscape=True, format=fmt, print_background=True, prefer_css_page_size=True)
    return len(re.findall(rb"/Type\s*/Page[^s]", pdf))


def _walk(page: Any, slides: int) -> Iterator[tuple[int, dict[str, Any]]]:
    """Each slide of the deck as the studio paints it, reached through the pager's Next."""
    page.wait_for_selector("#lsPager")
    for k in range(1, slides + 1):
        got = page.evaluate(_PAINTED)
        assert got["of"] == f"Slide {k} of {slides}", got["of"]
        yield k, got
        if k < slides:
            page.click("#lsPageNext")


# ── T4: the SCREEN paints each slide of the pair as its deck page ─────────────────────────────


@pytest.mark.parametrize("flagged", [True, False], ids=["target-drawn", "target-not"])
def test_the_studio_paints_each_slide_of_the_pair_as_its_deck_page(
    browser: Any, flagged: bool
) -> None:
    """THE PAIR in the studio, each of its three slides reached through the pager: what is
    painted is page k of the deck the EXPORTS lay out — every text of the page found where the
    page puts it (the labels — since LODESTAR 2.7 without their two chosen fields), the page's
    driving-slack runs word
    for word, its finished parts and their marks, by count; the recorded per-slide counts.
    LAW 1: the column nobody chose is nowhere in the document, and a target that is not drawn is
    named on no slide (its name IS on a slide once it is drawn — the search has teeth)."""
    deck = pr.pair(flagged)
    problems: list[str] = []
    with pr.pair_served(flagged=flagged) as live, _on(browser, live, "/onepager-compare") as page:
        page.wait_for_selector("#lsPager")
        pages = sb._state(page)["pages"]
        assert json.loads(json.dumps(pages)) == list(deck.pages), "not the deck the exports draw"
        named = False
        for k, got in _walk(page, 3):
            lay = pages[k - 1]
            items, runs, spans, marks = pr.PAIR_PAGES[flagged][k - 1]
            painted = painters.dom_scene(
                lay, page.evaluate(painters.SVG_TEXTS, "#lsSlide svg"), painters.LODESTAR_ROLES
            )
            problems += [f"slide {k}: {p}" for p in painted.problems]
            problems += [f"slide {k}: {p}" for p in painters.unplaced(painted, lay)]
            if (got["groups"], got["spans"], got["marks"]) != (items, spans, marks):
                problems.append(
                    f"slide {k}: painted {got['groups']} items, {got['spans']} finished parts, "
                    f"{got['marks']} marks — the page holds {items}, {spans}, {marks}"
                )
            if Counter(got["runs"]) != Counter(it["slack"] for it in lay["items"] if it["slack"]):
                problems.append(f"slide {k}: {len(got['runs'])} runs, not the page's {runs}")
            if len(got["runs"]) != runs:
                problems.append(f"slide {k}: {len(got['runs'])} runs painted, {runs} recorded")
            # LAW 1, per slide
            assert not any(f in got["markup"] for f in pr._sentinel_forms()), k
            named = named or pr.PAIR_TARGET_NAME in got["text"]
            # LEAD NOTE (anti-weakening, ADR-0564): this asserted the first item's chosen Phase
            # was painted (2.5 / 2.6); LODESTAR 2.7's item 10 (no extras on a slide) INVERTS it
            assert "Phase (Text2)" not in got["text"], k
            assert f"Phase {lay['items'][0]['name'][5:].lstrip('0')}" not in got["text"], k
        assert named == flagged
    assert problems == []


def test_mutation_a_painter_that_drops_the_slack_run_is_named_on_every_slide(browser: Any) -> None:
    """MUTATION: the slide painter served WITHOUT the driving-slack run (the label's ``tspan``
    never appended) — the same per-slide count names each of the three slides."""
    anchor = "if (p.slack && j === lines.length - 1) t.appendChild("
    patch = {"lodestar_slide.js": (anchor, "if (false && p.slack) t.appendChild(")}
    lost = []
    with (
        pr.pair_served() as live,
        _on(browser, live, "/onepager-compare", patch=patch) as page,
    ):
        for k, got in _walk(page, 3):
            if len(got["runs"]) != pr.PAIR_PAGES[True][k - 1][1]:
                lost.append(k)
    assert lost == [1, 2, 3]


# ── T5: the PRINT — one sheet per slide, its strips, its source line ──────────────────────────


@pytest.mark.parametrize("fmt", ["Letter", "A4"])
def test_each_printed_sheet_carries_its_slide_its_strips_and_its_source(
    browser: Any, fmt: str, handed: list[tuple[str, str]]
) -> None:
    """THE PAIR printed from the studio (LAW 1): one landscape sheet per slide on ``fmt`` — each
    with ITS slide (page k's items, driving-slack runs, finished parts and marks), both marking
    strips, and exactly ONE source line, seen under print media: the state's ``source``, which is
    the line the PowerPoint and PDF routes hand their renderers, typed in the pair's module. Gone
    after the print. Red on 7c0fed12: no sheet carries a source line."""
    typed = pr.PAIR_SOURCE[True]
    with pr.pair_served() as live, _on(browser, live, "/onepager-compare") as page:
        page.wait_for_selector("#lsPager")
        state = sb._state(page)
        assert state["source"] == typed
        assert _exported(live, "compare", handed) == [(site, typed) for site in SITES["compare"]]
        sheets = _printed(page)
        assert len(sheets) == 3
        assert _line_problems(sheets, typed) == []
        for k, sheet in enumerate(sheets, start=1):
            lay = state["pages"][k - 1]
            items, runs, spans, marks = pr.PAIR_PAGES[True][k - 1]
            assert sheet["marks"] == [[True, CUI_MARKING], [True, CUI_MARKING]], k
            assert sheet["slide"] and sheet["keys"] == [it["key"] for it in lay["items"]], k
            assert (len(sheet["keys"]), sheet["spans"], sheet["marksDrawn"]) == (
                items,
                spans,
                marks,
            ), k
            assert Counter(sheet["runs"]) == Counter(it["slack"] for it in lay["items"]), k
            assert len(sheet["runs"]) == runs, k
        assert _pdf_pages(page, fmt) == 3
        page.evaluate(_AFTER_PRINT)
        assert page.evaluate(_LINES_LEFT) == 0


def test_mutation_a_sheet_without_its_source_line_is_named_by_sheet(browser: Any) -> None:
    """MUTATION: the print builder served so that only the FIRST sheet of a deck gets its
    source line — the same check names sheets 2 and 3."""
    anchor = "if (i) { sheet.appendChild(host); if (text) sheet.appendChild(sourceLine(text)); }"
    mutant = (
        "if (i) { sheet.appendChild(host);"
        " if (text && !all.children.length) sheet.appendChild(sourceLine(text)); }"
    )
    with pr.pair_served() as live:
        patch = {"lodestar_studio.js": (anchor, mutant)}
        with _on(browser, live, "/onepager-compare", patch=patch) as page:
            page.wait_for_selector("#lsPager")
            problems = _line_problems(_printed(page), pr.PAIR_SOURCE[True])
            page.evaluate(_AFTER_PRINT)
    assert problems == [
        "sheet 2: laid out as ['mark', 'slide', 'mark']",
        "sheet 2: 0 source line(s)",
        "sheet 3: laid out as ['mark', 'slide', 'mark']",
        "sheet 3: 0 source line(s)",
    ]


def test_an_undrawn_targets_name_is_on_no_printed_sheet(browser: Any) -> None:
    """LAW 1 on the printed sheets (R-L1 (7), on K sheets): with the target NOT flagged its name
    is on the PAGE (the section names the one typed task) and on NO sheet — each sheet's slack
    key says "Unique ID 999" instead; the column nobody chose is on none either, and since
    LODESTAR 2.7 (item 10) nor are the columns chosen. Once the target IS drawn its name is on a
    sheet and in the key: the search has teeth."""
    seen = {}
    for flagged in (False, True):
        with (
            pr.pair_served(flagged=flagged) as live,
            _on(browser, live, "/onepager-compare") as page,
        ):
            page.wait_for_selector("#lsPager")
            # PAGE RE-HOMED (item 12): the section is a pane of the menu bar. Was: #lsRail
            on_page = page.evaluate("() => document.getElementById('lsBar').textContent")
            assert pr.PAIR_TARGET_NAME in on_page, "the section names the typed target"
            sheets = _printed(page)
            assert len(sheets) == 3 and _line_problems(sheets, pr.PAIR_SOURCE[flagged]) == []
            seen[flagged] = [
                (
                    pr.PAIR_TARGET_NAME in s["text"],
                    "driving slack to Unique ID 999 (working days)" in s["text"],
                    any(f in s["text"] for f in pr._sentinel_forms()),
                    "Phase " in s["text"],
                )
                for s in sheets
            ]
            page.evaluate(_AFTER_PRINT)
    # LEAD NOTE (anti-weakening, ADR-0564): the fourth fact — a chosen field's value ("Phase ")
    # on the sheet — was True on every sheet (2.5 / 2.6, its teeth for "the search sees a
    # field"); LODESTAR 2.7's item 10 takes every chosen field off the slide, so it is False on
    # every sheet now (the inverse guard); the target's name stays the search's positive witness
    assert seen[False] == [(False, True, False, False)] * 3
    assert seen[True] == [(True, False, False, False)] * 3


# ── a slide printed while it shows a preview says the PREVIEW's line ──────────────────────────


def test_a_slide_printed_while_it_shows_a_preview_says_the_previews_line(browser: Any) -> None:
    """ONE slide, printed in the middle of the "window" demo (R-50): the slide box shows the
    PREVIEWED slide — two of the list's three items — and its sheet says the preview's own line,
    "2 items", as the preview's answer carries it; the committed state still says 3. Once the demo
    is over the sheet says the state's line again. BY HAND: the demo proposes the window from 15 %
    to 60 % of the slide's span; whatever the span, the test holds the proposed window to start
    after ``Design`` ends (6 March) and to take in ``Build`` (9 to 20 March) and ``Ship`` (1
    April), so the previewed slide draws those two. Red on 7c0fed12: no line at all."""
    state_line = "Source: list.xlsx · 3 items · generated 2026-03-09 by LODESTAR"
    preview_line = "Source: list.xlsx · 2 items · generated 2026-03-09 by LODESTAR"
    with _serving(_lists(False, "short")) as live, _on(browser, live, "/onepager") as page:
        assert sb._state(page)["source"] == state_line
        with page.expect_response(
            lambda r: r.url.endswith("/api/preview") and "window" in (r.request.post_data or "")
        ) as answer:
            page.evaluate("() => { LSStudio.runDemo('window'); }")
        proposed = json.loads(answer.value.request.post_data)["window"]
        assert "2026-03-06" < proposed[0] <= "2026-03-20" and proposed[1] >= "2026-04-01", proposed
        assert answer.value.json()["source"] == preview_line
        page.wait_for_function(
            "() => document.querySelectorAll('#lsSlide [data-key]').length === 2"
        )
        sheets = _printed(page)
        assert len(sheets) == 1 and len(sheets[0]["keys"]) == 2
        assert _line_problems(sheets, preview_line) == []
        page.evaluate(_AFTER_PRINT)
        assert page.evaluate(_LINES_LEFT) == 0
        page.click("[data-ls-demo-stop]")
        page.wait_for_function(
            "() => document.querySelectorAll('#lsSlide [data-key]').length === 3"
        )
        sheets = _printed(page)
        assert len(sheets[0]["keys"]) == 3 and _line_problems(sheets, state_line) == []
        page.evaluate(_AFTER_PRINT)
        assert sb._state(page)["source"] == state_line and live.state.onepager_window is None


def test_a_deck_printed_while_its_slide_box_shows_a_preview_prints_the_states_slides_and_line(
    browser: Any,
) -> None:
    """A DECK's sheets are built from the committed state's pages even while the slide box shows
    a preview (stage Pb's print) — so they say the STATE's line, the line of the slides they
    show: mid "window" demo the preview counts fewer items (its own answer says so), and every
    sheet still draws its state page and says "137 items"."""
    state_line = "Source: long-list.xlsx · 137 items · generated 2026-03-09 by LODESTAR"
    with _serving(_lists(False, "long")) as live, _on(browser, live, "/onepager") as page:
        page.wait_for_selector("#lsPager")
        pages = sb._state(page)["pages"]
        assert len(pages) >= 2 and sum(len(p["items"]) for p in pages) == 137
        with page.expect_response(
            lambda r: r.url.endswith("/api/preview") and "window" in (r.request.post_data or "")
        ) as answer:
            page.evaluate("() => { LSStudio.runDemo('window'); }")
        previewed = answer.value.json()
        assert previewed["source"] not in (None, state_line), previewed["source"]
        page.wait_for_timeout(250)
        sheets = _printed(page)
        assert [s["keys"] for s in sheets] == [[it["key"] for it in p["items"]] for p in pages]
        assert _line_problems(sheets, state_line) == []
        page.evaluate(_AFTER_PRINT)
        page.click("[data-ls-demo-stop]")


#: The moment, LATE in the "window" demo, when it has put the COMMITTED slide back in the slide
#: box (its last step but one: "Show all dates restores the whole list.") and has not yet stopped:
#: the demo is still running, the box shows the state's own page (the very object, not a copy a
#: preview answered) and says so. In that same turn the demo's pending steps — only its stop is
#: left — are cancelled, so the print below meets this moment however slow the machine is (the
#: demo would stop 1.2 s later on its own); the test stops it itself after the print.
_HELD_AT_THE_COMMITTED_SLIDE = """() => {
  const v = LSStudio.view, S = LSStudio.state();
  const shown = S.pages && S.pages.length >= 2 ? S.pages[Math.min(v.at, S.pages.length - 1)]
    : S.layout;
  const said = document.getElementById('lsDemoText').textContent;
  if (!v.demo || v.demo.id !== 'window' || !v.slide || v.slide.L !== shown
      || said !== 'Show all dates restores the whole list.') return false;
  v.timers.forEach(clearTimeout);
  v.timers = [];
  return true;
}"""
#: The "window" demo started, its five steps taken off the clock and kept in their own order (by
#: their own times, handed back) as ``lsSteps``. All in one turn, so none has run yet.
_DEMO_BY_HAND = """async () => {
  const real = window.setTimeout, held = new Map();
  window.setTimeout = (fn, ms, ...more) => {
    const id = real(fn, ms, ...more);
    held.set(id, {fn, ms});
    return id;
  };
  LSStudio.runDemo('window');
  for (let i = 0; i < 20 && LSStudio.view.timers.length < 5; i++) await Promise.resolve();
  window.setTimeout = real;
  const ids = LSStudio.view.timers;
  ids.forEach(clearTimeout);
  window.lsSteps = ids.map(id => held.get(id)).sort((a, b) => a.ms - b.ms);
  return window.lsSteps.map(s => s.ms);
}"""
#: The demo is still running and its slide box still shows the committed page.
_STILL_HELD = """() => {
  const v = LSStudio.view, S = LSStudio.state();
  const shown = S.pages && S.pages.length >= 2 ? S.pages[Math.min(v.at, S.pages.length - 1)]
    : S.layout;
  return !!v.demo && !!v.slide && v.slide.L === shown;
}"""
#: The sessions printed late in the demo, by their :data:`SOURCES` id: one slide with all dates
#: and under a window that leaves an item off, a schedule, and a deck. (A schedule under its
#: window is not one of them: both previews the demo asks for there answer no slide and no
#: line, so the demo shows no preview and there is no other line to tell the state's from.)
LATE = ("list, all dates", "list, window", "schedule, all dates", "deck of a list, all dates")


@pytest.mark.parametrize("case", LATE)
def test_a_slide_printed_after_the_demo_restored_it_says_the_states_line(
    browser: Any, case: str
) -> None:
    """Printed while the "window" demo is STILL RUNNING but has already put the committed slide
    back in the slide box (its "Show all dates" step), the sheets show the state's slides, so
    their ONE line each is the STATE's line, typed in :data:`SOURCES` — never the line of the
    preview the demo showed before it. The demo's two previews are answered and seen first, and
    the test holds that the line of the last one that drew a slide DIFFERS from the state's (else
    a sheet saying the preview's line could not be told from one saying the state's). One slide
    with all dates and under a window, a schedule, and a deck.

    lead note: the demo's own clock gave the second preview 2.4 s, and the long list takes about
    2.2 s of processor time: on a busy machine its answer came after "Show all dates", stood in the
    slide box, and the moment waited for never came. The test now runs the demo's own steps in
    their own order, each when the one before it has been shown; every assert is as it was."""
    make, page_name, state_line, slides, _whole = SOURCES[case]
    assert page_name == "timeline"  # the "window" demo runs on the Timeline
    with _serving(make()) as live, _on(browser, live, "/onepager") as page:
        assert sb._state(page)["source"] == state_line
        k = _slides_of(page)
        assert k >= slides and (k == 1) == (slides == 1), k
        lines: list[str | None] = []
        assert page.evaluate(_DEMO_BY_HAND) == [100, 1200, 3600, 6000, 7200]
        page.evaluate("() => lsSteps[0].fn()")
        for step, said in ((1, "re-scales"), (2, "three months")):  # it proposes two windows
            with page.expect_response(
                lambda r: (
                    r.url.endswith("/api/preview") and "window" in (r.request.post_data or "")
                ),
                timeout=60_000,
            ) as answer:
                page.evaluate("(n) => lsSteps[n].fn()", step)
            lines.append(answer.value.json()["source"])
            page.wait_for_function(
                "(w) => document.getElementById('lsDemoText').textContent.includes(w)", arg=said
            )
        drew = [line for line in lines if line is not None]  # a preview with no slide says none
        assert drew and drew[-1] != state_line, lines
        page.evaluate("() => lsSteps[3].fn()")
        page.wait_for_function(_HELD_AT_THE_COMMITTED_SLIDE, timeout=15_000)
        state = sb._state(page)
        drawn = state.get("pages") or [state["layout"]]
        sheets = _printed(page)
        assert page.evaluate(_STILL_HELD), "the demo stopped before the print"
        assert [s["keys"] for s in sheets] == [[it["key"] for it in p["items"]] for p in drawn]
        assert _line_problems(sheets, state_line) == []
        page.evaluate(_AFTER_PRINT)
        page.click("[data-ls-demo-stop]")
        page.wait_for_function("() => !LSStudio.view.demo")
        assert sb._state(page)["source"] == state_line


# ── the line is for the PRINT alone, and on the sheet it is INK ───────────────────────────────

#: One slide and a deck, on both pages: ``(the session, the page's path)``.
PRINT_ONLY = {
    "one-slide": (lambda: _lists(False, "short"), "/onepager"),
    "one-compared-slide": (lambda: _lists(False, "short"), "/onepager-compare"),
    "deck": (lambda: _lists(False, "long"), "/onepager"),
    "deck-of-a-pair": (lambda: _lists(False, "long"), "/onepager-compare"),
}
#: The print-only furniture as the SCREEN lays it out: every source line and every print-only
#: marking strip — its computed ``display`` and how many boxes it has — and the medium.
_FURNITURE = """() => ({print: matchMedia('print').matches,
  lines: document.querySelectorAll('.ls-print-source').length,
  strips: [...document.querySelectorAll('.ls-print-mark')]
    .map(n => [getComputedStyle(n).display, n.getClientRects().length])})"""
#: The stylesheet's SCREEN rule for the print-only furniture, and its print rule's ink — the
#: anchors of the mutations below (served rewritten in memory, never on disk).
SCREEN_RULE = ".ls-print-mark,.ls-print-source{display:none}"
PRINT_INK = "font:500 9px var(--font-mono);color:var(--text-secondary);background:var(--bg-panel)"


def _slides_of(page: Any) -> int:
    """How many slides the page shows (a page of ONE slide boots with no ``pages`` at all)."""
    pages = sb._state(page).get("pages")
    return len(pages) if pages else 1


@pytest.mark.parametrize("which", list(PRINT_ONLY))
def test_the_source_line_is_laid_out_for_the_print_alone(browser: Any, which: str) -> None:
    """PRINT-ONLY (LAW 1's line is the SHEET's, R-32 / R-43): between ``beforeprint`` and
    ``afterprint`` the page stays on screen behind the print dialog, and there no source line
    is laid out — under SCREEN media every one computes ``display: none`` and has no box, on one
    slide and on every sheet of a deck, on both pages, and so does every print-only marking
    strip. The default state holds no line at all; the lines are built by the print EVENT and by
    the studio's own Print button (which builds before it asks the browser to print), and none
    is left after ``afterprint``."""
    make, path = PRINT_ONLY[which]
    with _serving(make()) as live, _on(browser, live, path) as page:
        if which.startswith("deck"):
            page.wait_for_selector("#lsPager")
        k = _slides_of(page)
        assert (k >= 2) == which.startswith("deck")
        strips = 2 if k == 1 else 2 + 2 * k  # the slide box's two; a deck's sheets add two each
        idle = page.evaluate(_FURNITURE)
        assert idle["lines"] == 0 and not idle["print"], "no line stands before a print"
        assert idle["strips"] == [["none", 0]] * 2, "the slide box's two strips: for the print"
        # the studio's own Print button: the print is BUILT, then the browser is asked — the
        # stand-in for the browser's print notes how many lines stand when it is asked
        page.evaluate(
            "() => { window.asked = []; window.print = () => {"
            " window.asked.push(document.querySelectorAll('.ls-print-source').length); }; }"
        )
        for fire in (
            "() => { document.querySelector('[data-ls-print]').click(); }",
            _BEFORE_PRINT,
        ):
            page.evaluate(fire)
            page.wait_for_function(
                f"() => document.querySelectorAll('.ls-print-source').length === {k}",
                timeout=5000,
            )
            assert sb._screen_problems(page, k) == [], fire
            built = page.evaluate(_FURNITURE)
            assert not built["print"] and built["strips"] == [["none", 0]] * strips, built
            page.evaluate(_AFTER_PRINT)
            assert page.evaluate(_LINES_LEFT) == 0
        assert page.evaluate("() => window.asked") == [k]


@pytest.mark.parametrize("which", ["one-slide", "deck"])
@pytest.mark.parametrize(
    ("rule", "display", "boxes"),
    [
        (".ls-print-mark{display:none}", "block", 1),
        (".ls-print-mark{display:none}.ls-print-source{visibility:hidden}", "block", 1),
        (".ls-print-mark{display:none}.ls-print-zone .ls-print-source{display:none}", None, None),
    ],
    ids=["no-screen-rule", "hidden-not-gone", "the-zone-alone"],
)
def test_mutation_a_source_line_laid_out_on_screen_is_named(
    browser: Any, which: str, rule: str, display: str | None, boxes: int | None
) -> None:
    """MUTATION: the stylesheet served WITHOUT its screen rule for the line — or with one that
    only hides it (the box stays), or one that reaches the slide box and not a deck's sheets —
    and the same check names every line it leaves laid out on screen."""
    make, path = PRINT_ONLY[which]
    patch = {"lodestar_studio.css": (SCREEN_RULE, rule)}
    with _serving(make()) as live, _on(browser, live, path, patch=patch) as page:
        if which == "deck":
            page.wait_for_selector("#lsPager")
        k = _slides_of(page)
        page.evaluate(_BEFORE_PRINT)
        problems = sb._screen_problems(page, k)
        page.evaluate(_AFTER_PRINT)
    if display is None:  # the zone alone: one slide is still right, a deck's sheets are not
        display, boxes, named = "block", 1, (k if which == "deck" else 0)
    else:
        named = k
    assert problems == [
        f"line {n}: on screen as display {display} with {boxes} box(es)"
        for n in range(1, named + 1)
    ]


@pytest.mark.parametrize("which", ["one-slide", "deck"])
@pytest.mark.parametrize(
    ("ink", "problem"),
    [
        (PRINT_INK.replace("color:var(--text-secondary)", "color:transparent"), "ink 1.00 : 1"),
        (PRINT_INK + ";opacity:0", "ink 1.00 : 1"),
        # BY HAND (WCAG): a quarter of rgb(56, 70, 88) over white is rgb(205.25, 208.75, 213.25),
        # relative luminance 0.6331: (1 + 0.05) / (0.6331 + 0.05) = 1.54 (the whole ink: 9.61)
        (PRINT_INK.replace("color:var(--text-secondary)", "color:rgba(56,70,88,.25)"), "ink 1.54"),
        (PRINT_INK + ";-webkit-text-fill-color:transparent", "ink 1.00 : 1"),
        (PRINT_INK.replace("500 9px", "500 0px"), "the line's box shows 0 dark"),
        (PRINT_INK + ";text-indent:-200vw", "the line's box shows 0 dark"),
        (PRINT_INK + ";position:fixed;top:0", f"the line is not {sb._PLACED}"),
    ],
    ids=["transparent", "opacity", "alpha", "fill", "no-size", "indented-away", "moved"],
)
def test_mutation_a_source_line_that_puts_no_ink_on_its_sheet_is_named(
    browser: Any, which: str, ink: str, problem: str
) -> None:
    """MUTATION: the print rule served with the line's ink TRANSPARENT, the line faded out, its
    ink mostly see-through, its text's fill transparent, its type of no size, its text pushed
    off the sheet, or its box moved over the slide — a line that is "there" and prints nothing
    where it belongs. Both readers (this file's, and the two print pins' in
    ``test_lodestar_studio_browser.py``) name every sheet."""
    make, path = PRINT_ONLY[which]
    typed = "Source: {} · {} items · generated 2026-03-09 by LODESTAR".format(
        *(("list.xlsx", 3) if which == "one-slide" else ("long-list.xlsx", 137))
    )
    patch = {"lodestar_studio.css": (PRINT_INK, ink)}
    with _serving(make()) as live, _on(browser, live, path, patch=patch) as page:
        if which == "deck":
            page.wait_for_selector("#lsPager")
        k = _slides_of(page)
        assert sb._state(page)["source"] == typed
        mine = _line_problems(_printed(page), typed)
        page.emulate_media(media="print")
        pins = sb._source_problems(page, typed, k)
        page.emulate_media(media="null")
        page.evaluate(_AFTER_PRINT)
    sheets = [f"sheet {n}" for n in range(1, k + 1)]
    # this file's reader: every sheet is named, and each of them for THIS reason
    assert sorted({found.split(":")[0] for found in mine}) == sheets, mine
    assert [
        n for n in sheets if not any(f.startswith(f"{n}:") and problem in f for f in mine)
    ] == []
    # the print pins' reader: one problem a sheet
    assert [found.split(":")[0] for found in pins] == sheets, pins


# ── a line longer than one line of type is WHOLE on its sheet ─────────────────────────────────

#: File names AT THE CAP (``act.SOURCE_NAME_MAX``, 120 characters — the upload cuts a longer name
#: to it) with no space inside: such a name breaks only where the stylesheet lets it.
LONG_PRIOR = "PRIOR-" + "p" * 109 + ".xlsx"
LONG_CURRENT = "CURRENT-" + "c" * 107 + ".xlsx"
LONG_LIST = "LIST-" + "l" * 110 + ".xlsx"
#: The sessions under those names — ``(the lists, the page, the line TYPED)``: three items / three
#: compared rows on ONE slide, and the deck's list (137) on both pages. BY HAND: the Compare line
#: is its 88 (90) fixed characters and two names of 120 — 328 (330) characters; the Timeline line
#: 53 (55) and one name — 173 (175).
WHOLE = {
    "one-compared-slide": (
        "short",
        "compare",
        f"Prior: {LONG_PRIOR} · Current: {LONG_CURRENT} · 3 rows · moves in calendar days"
        " · generated 2026-03-09 by LODESTAR",
    ),
    "deck-of-a-pair": (
        "long",
        "compare",
        f"Prior: {LONG_PRIOR} · Current: {LONG_CURRENT} · 137 rows · moves in calendar days"
        " · generated 2026-03-09 by LODESTAR",
    ),
    "one-slide": (
        "short",
        "timeline",
        f"Source: {LONG_LIST} · 3 items · generated 2026-03-09 by LODESTAR",
    ),
    "deck": (
        "long",
        "timeline",
        f"Source: {LONG_LIST} · 137 items · generated 2026-03-09 by LODESTAR",
    ),
}
#: THE PAPER, stood in for by a viewport: the printable box of a LANDSCAPE sheet under the
#: stylesheet's ``@page{size:landscape;margin:.4in}``, in CSS pixels (96 to the inch), BY HAND —
#: Letter 11 x 8.5 in less 0.8 in each way is 10.2 x 7.7 in = 979 x 739; A4 297 x 210 mm is
#: 11.693 x 8.268 in, less 0.8: 10.893 x 7.468 in = 1046 x 717; Legal 14 x 8.5 in, less 0.8:
#: 13.2 x 7.7 in = 1267 x 739; A6 148 x 105 mm is 5.827 x 4.134 in, less 0.8: 5.027 x 3.334 in =
#: 483 x 320. Legal is here as a WIDER sheet, A6 as a sheet NARROWER THAN ONE FILE NAME.
PAPER = {"Letter": (979, 739), "A4": (1046, 717), "Legal": (1267, 739), "A6": (483, 320)}
PAGE_RULE = b"@page{size:landscape;margin:.4in}"
#: On which papers each page's line NEEDS more than one line of type, BY HAND: the line is set
#: in 9-px IBM Plex Mono, 5.4 px a character, in its sheet's width less 12 px of padding — Letter
#: 967 px holds 179 characters, A4 1034 px 191, Legal 1255 px 232, A6 471 px 87. Compare's 328
#: need more everywhere; the Timeline's 175 fit one line of Letter, of A4 and of Legal, and not
#: A6's — where one 120-character name (648 px) is wider than the sheet, so the line must break
#: INSIDE the name.
NEEDS = {"compare": ("Letter", "A4", "Legal", "A6"), "timeline": ("A6",)}


def _long_named(kind: str) -> LodestarState:
    """A session of Excel lists under the file names at the cap, on BOTH pages — ``kind``
    ``short`` (ONE slide) or ``long`` (the deck's list), all dates, the data date set."""
    rows, prior = (ROWS, PRIOR_ROWS) if kind == "short" else (_long_rows(), _long_rows())
    return LodestarState(
        onepager=_list(rows, LONG_LIST),
        onepager_prior=_list(prior, LONG_PRIOR),
        onepager_current=_list(rows, LONG_CURRENT),
        onepager_today=DATA,
    )


@pytest.mark.parametrize("which", list(WHOLE))
def test_a_source_line_longer_than_one_line_of_type_is_whole_on_every_sheet(
    browser: Any, which: str, handed: list[tuple[str, str]]
) -> None:
    """LAW 1's line is on the sheet WHOLE, however long (R-32 / R-43): a session whose file names
    are at the 120-character cap, on ONE slide and on a deck, on both pages, printed on Letter,
    on A4, on a wider sheet (Legal) and on a sheet narrower than one file name (A6) —
    :data:`PAPER`, :data:`NEEDS`. The state's
    ``source`` is the line typed here, and both export routes hand their renderers that line.
    On every sheet of every paper the ONE line reads that text; where it needs more than one
    line of type — its width on one line, measured in its own font, passes its box's — it is SET
    in more than one (its characters stand in two rows or more, in a box at least a line and a
    half of type high), and where it does not, in one; nothing of it is clipped (its text is no
    wider and no taller than the box that shows it); the box lies inside the sheet, under the
    slide and over the second strip; and every character shows ink where it stands. The real
    ``page.pdf()`` holds one page a slide on Letter, on A4, on Legal and on the narrow sheet,
    for ONE slide and for a deck alike (a deck's sheet is the page area's height after the
    paper, the margins and the scale — lane P, E-04-F1 — so a deck prints K sheets on A6 too).

    The paper is a STAND-IN here — print media in a viewport of the paper's printable box,
    worked by hand from the stylesheet's ``@page`` rule (which is asserted): CI's workflow
    installs no poppler, so no test of this module reads the real PDF's text. Before this test
    every printed line fitted one line of type, and a print rule that kept the line on one line
    and clipped it passed every test."""
    kind, page_name, typed = WHOLE[which]
    for name in (LONG_PRIOR, LONG_CURRENT, LONG_LIST):
        assert len(name) == act.SOURCE_NAME_MAX and act._clean_name(name) == name
    with (
        _serving(_long_named(kind)) as live,
        _on(browser, live, f"/{_STEMS[page_name]}") as page,
    ):
        assert PAGE_RULE in live.server.assets["lodestar_studio.css"][0]
        if kind == "long":
            page.wait_for_selector("#lsPager")
        k = _slides_of(page)
        assert (k >= 2) == (kind == "long")
        assert sb._state(page)["source"] == typed
        assert _exported(live, page_name, handed) == [(site, typed) for site in SITES[page_name]]
        for paper, (width, height) in PAPER.items():
            page.set_viewport_size({"width": width, "height": height})
            sheets = _printed(page)
            assert len(sheets) == k, paper
            assert _line_problems(sheets, typed) == [], paper
            for n, sheet in enumerate(sheets, start=1):
                whole = sheet["source"][0]["whole"]
                needs = whole["natural"] > whole["inner"]
                assert needs == (paper in NEEDS[page_name]), (paper, n, whole)
                tall = whole["height"] - whole["pad"] >= 1.5 * whole["type"]
                assert (whole["rows"] >= 2, tall) == (needs, needs), (paper, n, whole)
            page.evaluate(_AFTER_PRINT)
            assert page.evaluate(_LINES_LEFT) == 0
            # TIGHTENED BY NAME (lane P, R-169; E-04-F1): a deck too prints one sheet a slide on
            # every paper, A6 included. Was:
            #     if k == 1 or paper != "A6":
            #         assert _pdf_pages(page, paper) == k, paper
            assert _pdf_pages(page, paper) == k, paper


#: The print rule's ink AND its wrapping, and the sheets' grid rows (the slide box's and a deck
#: sheet's: the same three) — the anchors of the mutations below.
PRINT_WRAP = PRINT_INK + ";overflow-wrap:anywhere"
SHEET_ROWS = "grid-template-rows:auto minmax(0,1fr) auto"
#: Ways a long line is CUT on its sheet — ``(anchor, served instead, the paper, what names it)``.
CUTS = {
    # the line kept on ONE line of type and clipped at the box's edge (the verifier's mutant)
    "one-line-clipped": (
        PRINT_WRAP,
        PRINT_INK + ";white-space:nowrap;overflow:hidden",
        "Letter",
        "the line is cut",
    ),
    # wrapped, in a box held one line high that clips the rest
    "one-line-high": (
        PRINT_WRAP,
        PRINT_WRAP + ";max-height:15px;overflow:hidden",
        "Letter",
        "the line is cut",
    ),
    # wrapped, in a box one line high that clips nothing: the rest lies over the strip below
    "spilling": (PRINT_WRAP, PRINT_WRAP + ";height:15px", "A4", "the line is cut"),
    # the same from the SHEET's side: its grid gives the line a track one line high
    "one-line-track": (
        SHEET_ROWS,
        "grid-template-rows:auto minmax(0,1fr) 15px auto",
        "Letter",
        "the line is cut",
    ),
    # kept on one line and NOT clipped: the box itself runs off the sheet's edge
    "one-line": (PRINT_WRAP, PRINT_INK + ";white-space:nowrap", "A4", f"not {sb._PLACED}"),
    # whole, under its slide and over its strip — and both pushed past the sheet's foot by a
    # slide that takes 7.3 in of a sheet 7.7 in high (the slide box and, since lane P, a deck's
    # sheet: both are the page area on Letter at the .4in margins)
    "under-the-foot": (
        SHEET_ROWS,
        "grid-template-rows:auto 7.3in auto",
        "Letter",
        f"not {sb._PLACED}",
    ),
    # laid out whole, and only its left half painted: every fact of the layout is the build's
    "half-painted": (
        PRINT_WRAP,
        PRINT_WRAP + ";clip-path:inset(0 50% 0 0)",
        "Letter",
        "of its characters show no ink where they stand",
    ),
    # no break allowed INSIDE a file name: the same layout as the build wherever a name fits the
    # sheet, and a box wider than the sheet where it does not
    "no-break-in-a-name": (
        PRINT_WRAP,
        PRINT_INK + ";overflow-wrap:normal",
        "A6",
        f"not {sb._PLACED}",
    ),
}


@pytest.mark.parametrize("which", ["one-compared-slide", "deck-of-a-pair"])
@pytest.mark.parametrize("cut", list(CUTS))
def test_mutation_a_source_line_cut_on_its_sheet_is_named(
    browser: Any, which: str, cut: str
) -> None:
    """MUTATION: the stylesheet served so that a line longer than one line of type is CUT — kept
    on one line and clipped, held one line high (by its own rule or by its sheet's grid, clipped
    or spilling over the strip), kept on one line so that its box runs off the sheet, pushed
    past the foot of the sheet by its slide, painted in part, or unbreakable inside a file name
    on a sheet narrower than the name. Both readers (this
    file's, and the two print pins' in ``test_lodestar_studio_browser.py``) name every sheet, on
    one slide and on a deck, each for ITS reason."""
    kind, page_name, typed = WHOLE[which]
    old, new, paper, problem = CUTS[cut]
    patch = {"lodestar_studio.css": (old, new)}
    with (
        _serving(_long_named(kind)) as live,
        _on(browser, live, f"/{_STEMS[page_name]}", patch=patch) as page,
    ):
        if kind == "long":
            page.wait_for_selector("#lsPager")
        k = _slides_of(page)
        assert sb._state(page)["source"] == typed
        width, height = PAPER[paper]
        page.set_viewport_size({"width": width, "height": height})
        mine = _line_problems(_printed(page), typed)
        page.emulate_media(media="print")
        pins = sb._source_problems(page, typed, k)
        page.emulate_media(media="null")
        page.evaluate(_AFTER_PRINT)
    sheets = [f"sheet {n}" for n in range(1, k + 1)]
    # this file's reader: every sheet is named ONCE, and for THIS reason
    assert [found.split(":")[0] for found in mine] == sheets, mine
    assert [found for found in mine if problem not in found] == [], mine
    # the print pins' reader: the same
    assert [found.split(":")[0] for found in pins] == sheets, pins
    assert [found for found in pins if problem not in found] == [], pins


# ── LAW 1: a file NAMED with the five marks reaches every sheet as text ───────────────────────


@pytest.mark.parametrize("kind", ["short", "long"], ids=["one-slide", "deck"])
def test_law_1_a_file_named_with_the_five_marks_reaches_every_sheet_as_text(
    browser: Any, kind: str
) -> None:
    """The source line's only data is FILE NAMES and counts. A list whose file is named with the
    five marks markup is made of (``Area & "Team" <b>'s.xlsx`` — the name cleaner keeps it whole;
    a slash would be cut as a path) reaches every printed sheet AS TEXT, whole: the line reads
    the typed string, holds no element, and each sheet has as many ``<b>`` as the same list's
    under a plain name — on one slide and on a deck."""
    name = f"{MARKS}.xlsx"
    assert act._clean_name(name) == name
    count = 3 if kind == "short" else 137
    rows = ROWS if kind == "short" else _long_rows()
    bold = {}
    for file in ("plain.xlsx", name):
        st = LodestarState(onepager=_list(rows, file), onepager_today=DATA)
        typed = f"Source: {file} · {count} items · generated 2026-03-09 by LODESTAR"
        with _serving(st) as live, _on(browser, live, "/onepager") as page:
            if kind == "long":
                page.wait_for_selector("#lsPager")
            assert sb._state(page)["source"] == typed
            sheets = _printed(page)
            assert (len(sheets) >= 2) == (kind == "long")
            assert _line_problems(sheets, typed) == []
            bold[file] = [s["b"] for s in sheets]
            page.evaluate(_AFTER_PRINT)
    assert bold[name] == bold["plain.xlsx"] and MARKS in name
