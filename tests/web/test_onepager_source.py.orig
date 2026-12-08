"""The One-Pager pages carry the EXPORTS' source line (LODESTAR 2.5, stage Ps — ruling R-42).

LAW 1 wants the source line on every exported slide, page and printed sheet. The exported slides
and PDF pages had it — ``Source: <file> · <n> items · generated <date> by <program>`` (the Excel
and Word exports carry no such line) — but the string was four
local f-strings in ``web/onepager_actions.py`` and no page could say it (the provenance chip is a
DIFFERENT string: it carries the data date, not the day the slide was made). Ps gives the string
ONE home, ``onepager_common.timeline_source`` / ``compare_source``; the four export actions call
it, and Polaris²'s two pages write it on the slide's host (``#opHost`` / ``#opcHost``,
``data-source``) at every K — the word the print of stage G5 (Pj, R-44) is to read; LODESTAR's
studio (D2e, R-43) is to call the same two functions. When stage Ps ends nothing reads the
attribute yet and no printed sheet says the line.

What is held here, each claim against something the code under test did not write:

* **The page's word is the export's.** The ``source=`` each export route hands its renderer is
  captured AT THE CALL SITE (the renderer patched in ``onepager_actions``' own namespace, one per
  call site) and compared with the page's attribute — and with a literal typed here, so the two
  cannot agree on a wrong string. The clock is FROZEN and differs from the data date: the line
  says the day the slide was made. A date window is on at EVERY K: the count is the window's
  (the document the slides are drawn from; every slide of a deck says the same count), not the
  list's — the deck's lists too hold rows the window leaves off (137 in the list, 130 on the
  slides), and the whole list's count is asserted beside the typed line that lacks it.
* **All four call sites.** Polaris² serves no PDF route, so the two PDF sites are reached through
  LODESTAR's routes — on a SCHEDULE and a pair of schedules, with LODESTAR's own name, and under
  a date window of their own that leaves two items and one compared row off: each of the four
  sites is held to the WINDOW's count, typed by hand, so a site that counts the whole list (or
  the whole comparison, which the change log reads) is seen.
* **All four call sites ON A DECK.** A site may treat a deck of several slides apart from one
  slide, and the schedule above is ONE slide. So the four sites are reached through LODESTAR's
  routes once more on the deck's own list and pair (137 in the list, 130 on its slides; K >= 2
  read from the deck AND counted in the exported bytes): each is held to the window's count
  and to the computer's date, typed by hand — a site that on a deck only counts the whole list
  (the whole comparison) or says the data date is seen, the PDF sites as well as PowerPoint's.
* **ONE item, ONE row.** The exported slides and PDF pages of 584fba9b say ``1 items`` and
  ``1 rows`` — the plural is not bent to the count, and those bytes are frozen (R-42: "EVERY
  export byte unchanged"). So the boundary is held BY NAME: a list of ONE item and a comparison
  of ONE row, the lines typed by hand in those words, on both Polaris² pages against the string
  captured at the PowerPoint route, and at each of the four call sites through LODESTAR's
  routes. A second, private wording of the line — one that "corrects" the plural at one call
  site or on one page and agrees at every other count — is seen there and nowhere else.
* **LAW 1.** A file NAMED with the five marks reaches the attribute as text, on one slide AND on
  a deck of several: the page's elements and attribute names are those of the same page under
  a plain name, and the attribute reads back whole. A sentinel in a column nobody selected is
  not in it.

Red first (the notes of Ps, Ps-v1, Ps-fix-v1, Ps-v1-r1, Ps-fix-v1-r1, Ps-fix-v2 and
Ps-fix-v2-r1, ``wip`` build dir): on 584fba9b the pages carry no ``data-source`` and
``onepager_common`` has neither function, and twenty-four of the twenty-five tests fail there.
The twenty-fifth,
``test_a_page_with_no_slide_carries_no_source_word``, is a CONTROL: it holds on 584fba9b by
design and goes red when a page with no slide is given a source word.
Each of the two PDF call sites handing the shared function the WHOLE list instead of the
window's view turns its own id of
``test_each_export_route_of_lodestar_hands_its_renderer_the_shared_source`` red.
A page that counts the whole list on a DECK only (``view if k < 2 else doc``; Compare:
``cdoc if k < 2 else change_log_doc(st)``) turns ``[timeline-2]`` / ``[compare-2]`` of
``test_the_page_carries_the_source_the_export_route_hands_the_renderer`` red, and a host that
escapes its attribute on ONE slide only (``_e(source) if k < 2 else source``) turns the same id
of ``test_law_1_a_file_named_with_the_five_marks_reaches_the_attribute_as_text`` red.
A private wording for ONE item or ONE row (``"1 item"`` / ``"1 row"``, every other count word
for word) turns red, by name: at ``onepager_pptx`` / ``compare_pptx``, the page's id of
``test_one_item_and_one_row_are_said_on_the_page_in_the_exports_frozen_words`` and the site's id
of ``test_each_export_route_of_lodestar_says_one_item_and_one_row_in_the_frozen_words``; at
``onepager_pdf`` / ``compare_pdf``, the site's id of the latter; on the Timeline page or the
Compare page, the page's id of the former.
A PDF call site that goes wrong ON A DECK ONLY turns its own id of
``test_on_a_deck_each_export_route_of_lodestar_hands_the_windows_count_and_the_computers_date``
red and no other test of this file: ``onepager_pdf`` counting the whole list
(``doc if len(deck.pages) < 2 else st.onepager``) or dated by the data date
(``made if len(deck.pages) < 2 else today``) turns ``[render_onepager_deck_pdf]`` red;
``compare_pdf`` counting the whole comparison (``… else change_log_doc(st)``) or dated by the
data date turns ``[render_onepager_compare_deck_pdf]`` red.
"""

from __future__ import annotations

import datetime as dt
import html
import io
import re
import socketserver
import threading
import zipfile
from collections import Counter
from collections.abc import Iterator
from contextlib import contextmanager
from html.parser import HTMLParser
from typing import Any

import pytest
from fastapi.testclient import TestClient

from lodestar.lodestar_probe import request
from reports.test_onepager_schedule_tables import _chain, _doc, _pair
from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports.onepager import OnePagerDoc
from schedule_forensics.web import app as app_mod
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.web import onepager_common as common
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.app import SessionState, create_app
from web.onepager_twin import twin_xlsx

#: The computer's date (frozen) and the operator's data date — never the same day, so a line
#: built from the wrong one is seen.
CLOCK = dt.date(2026, 3, 9)
DATA = dt.date(2026, 3, 4)
#: The date window: ``Design`` (3/2 to 3/6) lies before it, so the slide holds 2 of the 3.
WINDOW = (dt.date(2026, 3, 8), dt.date(2026, 4, 30))
MB = 8 * 1024 * 1024

HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
ROWS: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Flight", 1, "Design", "3/2/2026", "3/6/2026", ""),
    ("Flight", 2, "Build", "3/9/2026", "3/20/2026", ""),
    ("Ground", 3, "Ship", "4/1/2026", "4/1/2026", ""),
)
#: The PRIOR list: ``Build`` finished a week earlier, no ``Ship`` yet.
PRIOR_ROWS: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Flight", 1, "Design", "3/2/2026", "3/6/2026", ""),
    ("Flight", 2, "Build", "3/9/2026", "3/13/2026", ""),
)

#: The five marks markup is made of (LAW 1) and a value in a column nobody selected.
MARKS = 'Area & "Team" <b>\'s'
SENTINEL = "S1<b>&\"'"

#: The four call sites of ``web/onepager_actions.py``, by the renderer each one calls.
SITES = (
    "render_onepager_deck_pptx",
    "render_onepager_deck_pdf",
    "render_onepager_compare_deck_pptx",
    "render_onepager_compare_deck_pdf",
)
#: THE ORACLE — typed here, never built by the code under test: what each export has always
#: said (ruling R-42: "EXACTLY the string each export action hands today").
POLARIS_TIMELINE = "Source: list.xlsx · 2 items · generated 2026-03-09 by POLARIS²"
POLARIS_COMPARE = (
    "Prior: before.xlsx · Current: after.xlsx · 2 rows · moves in calendar days · "
    "generated 2026-03-09 by POLARIS²"
)
#: What the whole one-slide list and the whole one-slide comparison hold (``ROWS``: Design,
#: Build, Ship; against ``PRIOR_ROWS``: Design the same, Build moved, Ship new) — 3, and
#: :data:`WINDOW` leaves ``Design`` off both: the lines above say 2.
SHORT_WHOLE = 3
#: THE DECK'S LIST (K >= 2), counted BY HAND — ``_capacity_rows(LONG_INSIDE, LONG_EARLY)``:
#: 7 ``Early`` rows on 2/2 to 2/6, every one ended a month before :data:`WINDOW`'s first day
#: (3/8), then 130 rows that start 3/10, 3/11 or 3/12 and run 30 days — inside it. 7 + 130 = 137
#: rows in the list; the window leaves the 7 off; the slides hold 137 - 7 = 130. The comparison
#: of that list with itself holds 137 rows, and its 7 ``Early`` rows lie before the window on
#: BOTH sides: 130 compared rows on the slides.
LONG_INSIDE = 130
LONG_EARLY = 7
#: What the deck's whole list and whole comparison hold — NOT what the lines below say.
LONG_WHOLE = 137
POLARIS_LONG_TIMELINE = "Source: long.xlsx · 130 items · generated 2026-03-09 by POLARIS²"
POLARIS_LONG_COMPARE = (
    "Prior: long-before.xlsx · Current: long-after.xlsx · 130 rows · moves in calendar days · "
    "generated 2026-03-09 by POLARIS²"
)
#: THE SAME DECK THROUGH LODESTAR — the list and the pair above as LODESTAR reads them, under
#: :data:`WINDOW`: the 7 ``Early`` rows are off, 130 items (130 compared rows) are on the slides,
#: and 137 is what the whole list (the whole comparison) holds. The computer's date (9 March),
#: not the data date (4 March); LODESTAR's own name. TYPED BY HAND, as every line here.
LODESTAR_LONG_TIMELINE = "Source: long.xlsx · 130 items · generated 2026-03-09 by LODESTAR"
LODESTAR_LONG_COMPARE = (
    "Prior: long-before.xlsx · Current: long-after.xlsx · 130 rows · moves in calendar days · "
    "generated 2026-03-09 by LODESTAR"
)
#: LODESTAR's date window, on BOTH slots — 4 March to 31 March 2026 — and what it leaves, worked
#: BY HAND from the dates the builders write (``_chain_tasks``: four one-day activities).
#: The SCHEDULE ``_chain()``: 1 on 3/2, 2 on 3/3, 3 on 3/5, 4 on 3/6. 1 and 2 end before 3/4, so
#: the slide holds 2 of the 4 items.
#: The PAIR ``_chain()`` → ``_chain(4)``: only task 2 moves, 3/3 → 3/4. Row 1 (3/2 on both sides)
#: is off; row 2 STAYS — its current position is the window's first day, and a row stays when its
#: prior OR its current position touches the window; rows 3 and 4 are inside: 3 of the 4 rows.
LODESTAR_WINDOW = (dt.date(2026, 3, 4), dt.date(2026, 3, 31))
#: What the whole schedule and the whole comparison hold — NOT what the lines below say.
LODESTAR_WHOLE = 4
LODESTAR_TIMELINE = "Source: plan.xml · 2 items · generated 2026-03-09 by LODESTAR"
LODESTAR_COMPARE = (
    "Prior: prior.xml · Current: current.xml · 3 rows · moves in calendar days · "
    "generated 2026-03-09 by LODESTAR"
)

#: ONE ITEM, ONE ROW — the list holds ``Build`` alone (3/9 to 3/20, inside :data:`WINDOW`: the
#: slide holds the 1 item the list holds); the prior list holds the same Unique ID finishing a
#: week earlier, so the comparison is ONE row, moved. THE LINES ARE H's FROZEN WORDS, typed by
#: hand: every exported slide and PDF page of 584fba9b says ``1 items`` and ``1 rows`` (the
#: plural does not follow the count), and no export byte may move (R-42) — a line that reads
#: better is a line that moved.
ONE_ROWS: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Flight", 2, "Build", "3/9/2026", "3/20/2026", ""),
)
ONE_PRIOR_ROWS: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Flight", 2, "Build", "3/9/2026", "3/13/2026", ""),
)
POLARIS_ONE_TIMELINE = "Source: one.xlsx · 1 items · generated 2026-03-09 by POLARIS²"
POLARIS_ONE_COMPARE = (
    "Prior: one-before.xlsx · Current: one-after.xlsx · 1 rows · moves in calendar days · "
    "generated 2026-03-09 by POLARIS²"
)
LODESTAR_ONE_TIMELINE = "Source: one.xlsx · 1 items · generated 2026-03-09 by LODESTAR"
LODESTAR_ONE_COMPARE = (
    "Prior: one-before.xlsx · Current: one-after.xlsx · 1 rows · moves in calendar days · "
    "generated 2026-03-09 by LODESTAR"
)


# ── the instruments ───────────────────────────────────────────────────────────────────────────


class _FrozenMeta(type):
    def __instancecheck__(cls, obj: object) -> bool:
        return isinstance(obj, dt.date)


class _FrozenDate(dt.date, metaclass=_FrozenMeta):
    """``datetime.date`` whose ``today()`` is :data:`CLOCK` — and nothing else changed."""

    @classmethod
    def today(cls) -> _FrozenDate:
        return cls(CLOCK.year, CLOCK.month, CLOCK.day)


class _FrozenClock:
    """``web.app``'s ``dt`` with the computer's date frozen (every other name is the module's)."""

    date = _FrozenDate

    def __getattr__(self, name: str) -> Any:
        return getattr(dt, name)


class _Read(HTMLParser):
    """A page as a browser parses it: every element by its tag and attribute NAMES, and the
    attributes of the slide's host."""

    def __init__(self) -> None:
        super().__init__()
        self.census: Counter[tuple[str, tuple[str, ...]]] = Counter()
        self.hosts: list[list[tuple[str, str | None]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.census[(tag, tuple(name for name, _value in attrs))] += 1
        if dict(attrs).get("id") in ("opHost", "opcHost"):
            self.hosts.append(attrs)


def _read(page: str) -> _Read:
    reader = _Read()
    reader.feed(page)
    return reader


def _source_word(page: str) -> str:
    """The page's ONE source word: the ``data-source`` of its one slide host."""
    reader = _read(page)
    assert len(reader.hosts) == 1, [dict(h).get("id") for h in reader.hosts]
    words = [value for name, value in reader.hosts[0] if name == "data-source"]
    assert len(words) == 1 and page.count("data-source") == 1, (words, page.count("data-source"))
    assert words[0] is not None
    return words[0]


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

    for site in SITES:
        monkeypatch.setattr(act, site, spy(site))
    return seen


def _capacity_rows(n: int, early: int) -> tuple[tuple[object, ...], ...]:
    """``early`` activities that END before :data:`WINDOW` opens (2 to 6 February 2026: the
    window leaves each off the slide), then ``n`` overlapping activities in ONE swimlane inside
    the window: each needs a row of its own, and 130 are more rows than one slide holds at
    5.0 pt — a deck of two or more."""
    out: list[tuple[object, ...]] = [HEAD]
    for i in range(early):
        out.append(("Flight", 900 + i, f"Early {i:02d}", "2/2/2026", "2/6/2026", ""))
    for i in range(n):
        first = dt.date(2026, 3, 10) + dt.timedelta(days=i % 3)
        last = first + dt.timedelta(days=30)
        out.append(
            ("Flight", 1000 + i, f"Row {i:03d}", f"{first:%m/%d/%Y}", f"{last:%m/%d/%Y}", "")
        )
    return tuple(out)


def _session(
    kind: str,
    rows: tuple[tuple[object, ...], ...],
    prior: tuple[tuple[object, ...], ...],
    names: tuple[str, ...],
) -> SessionState:
    """A Polaris² session after the uploads, through the product's own actions (the file's NAME
    arrives as the action is handed it), the data date and the date window set."""
    st = SessionState()
    st.onepager_today = DATA
    if kind == "timeline":
        act.load_list(st, names[0], twin_xlsx(rows, omit_blank=True), max_bytes=MB)
        assert st.onepager is not None and not st.onepager_is_error, st.onepager_msg
        st.onepager_window = WINDOW
    else:
        act.load_compare(st, "prior", names[0], twin_xlsx(prior, omit_blank=True), max_bytes=MB)
        act.load_compare(st, "current", names[1], twin_xlsx(rows, omit_blank=True), max_bytes=MB)
        assert st.onepager_prior is not None and st.onepager_current is not None
        assert not st.onepager_compare_is_error, st.onepager_compare_msg
        st.onepager_compare_window = WINDOW
    return st


def _polaris(
    st: SessionState, kind: str, monkeypatch: pytest.MonkeyPatch
) -> tuple[str, TestClient]:
    """The page Polaris² serves for ``st`` with the computer's date frozen, and its client."""
    client = TestClient(create_app(st))
    monkeypatch.setattr(app_mod, "dt", _FrozenClock())
    # the freeze took, and the data date is another day: (data date, the computer's date)
    assert app_mod._onepager_dates(st) == (DATA, CLOCK)
    got = client.get("/onepager" if kind == "timeline" else "/onepager-compare")
    assert got.status_code == 200
    return got.text, client


def _export(client: TestClient, kind: str) -> None:
    stem = "onepager" if kind == "timeline" else "onepager-compare"
    got = client.get(f"/export/pptx/{stem}")
    assert got.status_code == 200 and got.content[:2] == b"PK", got.text[:200]


def _is_deck(page: str, kind: str) -> bool:
    """Whether the page is a DECK's (K >= 2): it hands the pager every page (``#opPages`` /
    ``#opcPages`` — absent on one slide, ruling R-28)."""
    return ("id=opPages" if kind == "timeline" else "id=opcPages") in page


def _whole(st: SessionState, kind: str) -> int:
    """How many items the WHOLE list holds, or how many rows the WHOLE comparison (what the
    change log reads) — the count a date window's slide must NOT say."""
    if kind == "timeline":
        assert st.onepager is not None
        return len(st.onepager.items)
    log = page_compare.change_log_doc(st)
    assert log is not None
    return len(log.rows)


# ── the page's word is the export's ───────────────────────────────────────────────────────────

_LONG = _capacity_rows(LONG_INSIDE, LONG_EARLY)
#: ``(kind, slides)`` → the current rows, the prior rows, the file names, the TYPED line and
#: what the whole list (the whole comparison) holds.
_POLARIS = {
    ("timeline", 1): (ROWS, PRIOR_ROWS, ("list.xlsx",), POLARIS_TIMELINE, SHORT_WHOLE),
    ("compare", 1): (ROWS, PRIOR_ROWS, ("before.xlsx", "after.xlsx"), POLARIS_COMPARE, SHORT_WHOLE),
    ("timeline", 2): (_LONG, _LONG, ("long.xlsx",), POLARIS_LONG_TIMELINE, LONG_WHOLE),
    ("compare", 2): (
        _LONG,
        _LONG,
        ("long-before.xlsx", "long-after.xlsx"),
        POLARIS_LONG_COMPARE,
        LONG_WHOLE,
    ),
}


@pytest.mark.parametrize(("kind", "slides"), sorted(_POLARIS))
def test_the_page_carries_the_source_the_export_route_hands_the_renderer(
    kind: str, slides: int, handed: list[tuple[str, str]], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Polaris², one slide and a deck of several: the host's ``data-source`` IS the string the
    export route hands its renderer — the typed line, the computer's date (not the data date),
    the window's count (3 in the list, 2 on the slide; on the deck 137 in the list, 130 on its
    slides) and never the whole list's."""
    rows, prior, names, typed, whole = _POLARIS[(kind, slides)]
    st = _session(kind, rows, prior, names)
    # the control: the window DOES leave rows off — the whole list (the whole comparison, what
    # the change log reads) holds ``whole``, and no typed line says that count
    assert _whole(st, kind) == whole, (kind, slides, _whole(st, kind))
    assert f"· {whole} " not in typed
    page, client = _polaris(st, kind, monkeypatch)
    # the control: this IS the K the case claims (a deck hands the pager its pages)
    assert _is_deck(page, kind) == (slides > 1), (kind, slides)
    word = _source_word(page)
    _export(client, kind)
    site = (
        "render_onepager_deck_pptx" if kind == "timeline" else "render_onepager_compare_deck_pptx"
    )
    assert handed == [(site, typed)], handed
    assert word == typed
    # a SERVED page (its route gives ``prepared``): the data date is on the chip, not in this line
    assert DATA.isoformat() not in word


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_with_no_prepared_date_the_page_and_the_export_say_the_date_they_were_given(
    kind: str, handed: list[tuple[str, str]]
) -> None:
    """The actions' rule for the day a slide was made — ``prepared``, else ``today`` — is the
    page's too: both called with no ``prepared``, both say ``today``."""
    st = _session(kind, ROWS, PRIOR_ROWS, ("list.xlsx",) if kind == "timeline" else ("a", "b"))
    if kind == "timeline":
        word = _source_word(page_timeline._onepager_body(st, DATA))
        got = act.onepager_pptx(st, DATA, "UNCLASSIFIED", "POLARIS²")
        typed = "Source: list.xlsx · 2 items · generated 2026-03-04 by POLARIS²"
    else:
        word = _source_word(page_compare._onepager_compare_body(st, DATA))
        got = act.compare_pptx(st, DATA, "UNCLASSIFIED", "POLARIS²")
        typed = (
            "Prior: a · Current: b · 2 rows · moves in calendar days · "
            "generated 2026-03-04 by POLARIS²"
        )
    assert not isinstance(got, str), got
    assert [source for _site, source in handed] == [typed]
    assert word == typed


def test_a_page_with_no_slide_carries_no_source_word(monkeypatch: pytest.MonkeyPatch) -> None:
    """No slide, no host — and no source word anywhere: nothing loaded, and a date window that
    holds nothing (the export refuses both)."""
    for kind in ("timeline", "compare"):
        empty = SessionState()
        empty.onepager_today = DATA
        page, client = _polaris(empty, kind, monkeypatch)
        assert "data-source" not in page and _read(page).hosts == []
        st = _session(kind, ROWS, PRIOR_ROWS, ("list.xlsx",) if kind == "timeline" else ("a", "b"))
        far = (dt.date(2031, 1, 1), dt.date(2031, 12, 31))
        st.onepager_window = st.onepager_compare_window = far
        page, client = _polaris(st, kind, monkeypatch)
        assert "data-source" not in page and _read(page).hosts == []
        stem = "onepager" if kind == "timeline" else "onepager-compare"
        assert client.get(f"/export/pptx/{stem}").status_code == 422


#: ``kind`` → the file names, the TYPED line and the PowerPoint call site.
_POLARIS_ONE = {
    "timeline": (("one.xlsx",), POLARIS_ONE_TIMELINE, "render_onepager_deck_pptx"),
    "compare": (
        ("one-before.xlsx", "one-after.xlsx"),
        POLARIS_ONE_COMPARE,
        "render_onepager_compare_deck_pptx",
    ),
}


@pytest.mark.parametrize("kind", sorted(_POLARIS_ONE))
def test_one_item_and_one_row_are_said_on_the_page_in_the_exports_frozen_words(
    kind: str, handed: list[tuple[str, str]], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Polaris², a list of ONE item and a comparison of ONE row: the page's word and the string
    the PowerPoint route hands its renderer are the SAME line, and it is the line typed here in
    the words 584fba9b's slides say — ``1 items``, ``1 rows``. A page or a call site with a
    wording of its own for one (the count every other test of this file is blind at) is seen."""
    names, typed, site = _POLARIS_ONE[kind]
    st = _session(kind, ONE_ROWS, ONE_PRIOR_ROWS, names)
    # the control: this IS one item (one compared row) — in the whole list, and on the slide
    assert _whole(st, kind) == 1, (kind, _whole(st, kind))
    if kind == "timeline":
        view, _omitted = page_timeline.onepager_view(st)
        assert view is not None and len(view.items) == 1
    else:
        pair, _omitted = page_compare.onepager_compare_view(st)
        assert pair is not None and len(pair.rows) == 1
    page, client = _polaris(st, kind, monkeypatch)
    assert not _is_deck(page, kind)
    word = _source_word(page)
    _export(client, kind)
    assert handed == [(site, typed)], handed
    assert word == typed


# ── all four call sites: LODESTAR's routes, on a schedule and a pair of schedules ─────────────


@contextmanager
def _serving(st: LodestarState) -> Iterator[int]:
    """LODESTAR serving ``st`` with its clock fixed at :data:`CLOCK`: the port it listens on."""
    srv = LodestarServer(0, st, CLOCK)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield int(srv.server_port)
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


@pytest.fixture
def lodestar() -> Iterator[tuple[int, LodestarState]]:
    """LODESTAR serving a SCHEDULE on the Timeline and a pair of schedules on Compare, its clock
    fixed at :data:`CLOCK`, the data date :data:`DATA` — and :data:`LODESTAR_WINDOW` on BOTH
    pages, so neither slide's document is its whole list."""
    prior, current = _pair(_chain(), _chain(4), 4)
    st = LodestarState(
        onepager=_doc(_chain()),
        onepager_prior=prior,
        onepager_current=current,
        onepager_today=DATA,
        onepager_window=LODESTAR_WINDOW,
        onepager_compare_window=LODESTAR_WINDOW,
    )
    with _serving(st) as port:
        yield port, st


def _list(rows: tuple[tuple[object, ...], ...], name: str) -> OnePagerDoc:
    """An Excel list as LODESTAR reads it, under the file name it arrived with."""
    doc = act.read_list(twin_xlsx(rows, omit_blank=True), name, max_bytes=MB)
    assert not isinstance(doc, str), doc
    return doc


@pytest.fixture
def lodestar_one() -> Iterator[tuple[int, LodestarState]]:
    """LODESTAR serving a list of ONE item on the Timeline and two lists that compare to ONE row
    on Compare (:data:`ONE_ROWS`, :data:`ONE_PRIOR_ROWS`), its clock fixed at :data:`CLOCK`, the
    data date :data:`DATA`, and :data:`WINDOW` — which holds that item — on both pages."""
    st = LodestarState(
        onepager=_list(ONE_ROWS, "one.xlsx"),
        onepager_prior=_list(ONE_PRIOR_ROWS, "one-before.xlsx"),
        onepager_current=_list(ONE_ROWS, "one-after.xlsx"),
        onepager_today=DATA,
        onepager_window=WINDOW,
        onepager_compare_window=WINDOW,
    )
    with _serving(st) as port:
        yield port, st


_ROUTES = {
    "render_onepager_deck_pptx": ("/export/pptx/onepager", LODESTAR_TIMELINE),
    "render_onepager_deck_pdf": ("/export/pdf/onepager", LODESTAR_TIMELINE),
    "render_onepager_compare_deck_pptx": ("/export/pptx/onepager-compare", LODESTAR_COMPARE),
    "render_onepager_compare_deck_pdf": ("/export/pdf/onepager-compare", LODESTAR_COMPARE),
}


@pytest.mark.parametrize("site", SITES)
def test_each_export_route_of_lodestar_hands_its_renderer_the_shared_source(
    site: str, lodestar: tuple[int, LodestarState], handed: list[tuple[str, str]]
) -> None:
    """Each of the four call sites, through LODESTAR's own route and under a date window: the
    renderer is handed the typed line (the computer's date, LODESTAR's name, the WINDOW's count
    — 2 of the 4 items, 3 of the 4 compared rows), and the shared function — what the studio's
    state will carry (R-43) — returns that very string for the session's view."""
    port, st = lodestar
    path, typed = _ROUTES[site]
    # the control: the window DID leave something off both slides — the whole schedule and the
    # whole comparison (what the change log reads) hold 4 each, and no typed line says 4
    whole = page_compare.change_log_doc(st)
    assert st.onepager is not None and whole is not None
    assert (len(st.onepager.items), len(whole.rows)) == (LODESTAR_WHOLE, LODESTAR_WHOLE)
    assert f"· {LODESTAR_WHOLE} " not in typed
    got = request(port, "GET", path)
    assert got.status == 200 and got.body[:2] in (b"PK", b"%P"), (got.status, got.body[:200])
    assert handed == [(site, typed)], handed
    if "compare" in site:
        pair, _omitted = page_compare.onepager_compare_view(st)
        assert pair is not None
        assert common.compare_source(pair, CLOCK, "LODESTAR") == typed
    else:
        view, _omitted = page_timeline.onepager_view(st)
        assert view is not None
        assert common.timeline_source(view, CLOCK, "LODESTAR") == typed


_ONE_ROUTES = {
    "render_onepager_deck_pptx": ("/export/pptx/onepager", LODESTAR_ONE_TIMELINE),
    "render_onepager_deck_pdf": ("/export/pdf/onepager", LODESTAR_ONE_TIMELINE),
    "render_onepager_compare_deck_pptx": ("/export/pptx/onepager-compare", LODESTAR_ONE_COMPARE),
    "render_onepager_compare_deck_pdf": ("/export/pdf/onepager-compare", LODESTAR_ONE_COMPARE),
}


@pytest.mark.parametrize("site", SITES)
def test_each_export_route_of_lodestar_says_one_item_and_one_row_in_the_frozen_words(
    site: str, lodestar_one: tuple[int, LodestarState], handed: list[tuple[str, str]]
) -> None:
    """Each of the four call sites, through LODESTAR's own route, on a list of ONE item and a
    comparison of ONE row: the renderer is handed the line typed here in the words 584fba9b's
    slides and PDF pages say (``1 items``, ``1 rows``), and the shared function returns that
    very string.
    A call site that keeps a wording of its own for one — PowerPoint or PDF, Timeline or Compare
    — turns its own id red."""
    port, st = lodestar_one
    path, typed = _ONE_ROUTES[site]
    # the control: ONE item in the whole list and ONE row in the whole comparison (what the
    # change log reads) — and on the slides, whose view the shared function is handed below
    whole = page_compare.change_log_doc(st)
    assert st.onepager is not None and whole is not None
    assert (len(st.onepager.items), len(whole.rows)) == (1, 1)
    got = request(port, "GET", path)
    assert got.status == 200 and got.body[:2] in (b"PK", b"%P"), (got.status, got.body[:200])
    assert handed == [(site, typed)], handed
    if "compare" in site:
        pair, _omitted = page_compare.onepager_compare_view(st)
        assert pair is not None and len(pair.rows) == 1
        assert common.compare_source(pair, CLOCK, "LODESTAR") == typed
    else:
        view, _omitted = page_timeline.onepager_view(st)
        assert view is not None and len(view.items) == 1
        assert common.timeline_source(view, CLOCK, "LODESTAR") == typed


# ── all four call sites ON A DECK (K >= 2): LODESTAR's routes, the deck's list and pair ───────


@pytest.fixture
def lodestar_deck() -> Iterator[tuple[int, LodestarState]]:
    """LODESTAR serving THE DECK'S LIST on the Timeline and that list against itself on Compare
    (:data:`_LONG`: 137 rows, 130 inside :data:`WINDOW` — more than one slide holds), its clock
    fixed at :data:`CLOCK`, the data date :data:`DATA`, and :data:`WINDOW` on both pages."""
    st = LodestarState(
        onepager=_list(_LONG, "long.xlsx"),
        onepager_prior=_list(_LONG, "long-before.xlsx"),
        onepager_current=_list(_LONG, "long-after.xlsx"),
        onepager_today=DATA,
        onepager_window=WINDOW,
        onepager_compare_window=WINDOW,
    )
    with _serving(st) as port:
        yield port, st


def _sheets(body: bytes) -> int:
    """How many slides a PowerPoint export holds, or how many pages a PDF export — counted in
    the exported BYTES (the package's slide parts; the PDF's page objects)."""
    if body[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(body)) as package:
            return sum(
                1 for name in package.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)
            )
    return len(re.findall(rb"/Type\s*/Page\b(?!s)", body))


_DECK_ROUTES = {
    "render_onepager_deck_pptx": ("/export/pptx/onepager", LODESTAR_LONG_TIMELINE),
    "render_onepager_deck_pdf": ("/export/pdf/onepager", LODESTAR_LONG_TIMELINE),
    "render_onepager_compare_deck_pptx": ("/export/pptx/onepager-compare", LODESTAR_LONG_COMPARE),
    "render_onepager_compare_deck_pdf": ("/export/pdf/onepager-compare", LODESTAR_LONG_COMPARE),
}


@pytest.mark.parametrize("site", SITES)
def test_on_a_deck_each_export_route_of_lodestar_hands_the_windows_count_and_the_computers_date(
    site: str, lodestar_deck: tuple[int, LodestarState], handed: list[tuple[str, str]]
) -> None:
    """Each of the four call sites, through LODESTAR's own route, ON A DECK of several slides
    and under a date window that leaves rows off: the renderer is handed the line typed here —
    the WINDOW's count (130 of the 137 items, 130 of the 137 compared rows) and the COMPUTER'S
    date (9 March, the data date being 4 March) — and the shared function returns that very
    string for the session's view. Every other LODESTAR test of this file is ONE slide, so a
    PDF site that goes wrong on a deck only (the whole list's count, the whole comparison's, the
    data date) is seen here and nowhere else."""
    port, st = lodestar_deck
    path, typed = _DECK_ROUTES[site]
    # the control: the window DOES leave rows off — the whole list and the whole comparison
    # (what the change log reads) hold 137 each, and no typed line says 137, nor the data date
    whole = page_compare.change_log_doc(st)
    assert st.onepager is not None and whole is not None
    assert (len(st.onepager.items), len(whole.rows)) == (LONG_WHOLE, LONG_WHOLE)
    assert f"· {LONG_WHOLE} " not in typed and DATA.isoformat() not in typed
    got = request(port, "GET", path, timeout=120.0)
    assert got.status == 200 and got.body[:2] in (b"PK", b"%P"), (got.status, got.body[:200])
    # the control: this IS a deck (K >= 2) — by the deck the route draws from, and by the
    # slides (the pages) counted in the bytes it answered with
    deck = (
        page_compare.onepager_compare_deck(st, DATA, CLOCK)
        if "compare" in site
        else page_timeline.onepager_deck(st, DATA, CLOCK)
    )
    assert deck is not None and len(deck.pages) >= 2, deck
    assert _sheets(got.body) == len(deck.pages), (_sheets(got.body), len(deck.pages))
    assert handed == [(site, typed)], handed
    if "compare" in site:
        pair, _omitted = page_compare.onepager_compare_view(st)
        assert pair is not None and len(pair.rows) == LONG_INSIDE
        assert common.compare_source(pair, CLOCK, "LODESTAR") == typed
    else:
        view, _omitted = page_timeline.onepager_view(st)
        assert view is not None and len(view.items) == LONG_INSIDE
        assert common.timeline_source(view, CLOCK, "LODESTAR") == typed


# ── LAW 1 ─────────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(("kind", "slides"), sorted(_POLARIS))
def test_law_1_a_file_named_with_the_five_marks_reaches_the_attribute_as_text(
    kind: str, slides: int, handed: list[tuple[str, str]], monkeypatch: pytest.MonkeyPatch
) -> None:
    """LAW 1, on ONE slide and on a DECK of several: the source line is FILE NAMES and counts.
    A file named with the five marks makes no element and no attribute of the page — its
    elements and their attribute names are those of the same lists under plain names — the
    host's attribute reads back whole (it is the export's string, marks and all), and is written
    escaped. A sentinel in an UNSELECTED column (G, "Owner") of every row is not in it."""
    rows, prior, _names, _typed, _count = _POLARIS[(kind, slides)]
    owner = [(*HEAD, "Owner")] + [(*row, SENTINEL) for row in rows[1:]]
    before = [(*HEAD, "Owner")] + [(*row, SENTINEL) for row in prior[1:]]
    plain = ("plain.xlsx",) if kind == "timeline" else ("plain old.xlsx", "plain new.xlsx")
    marked = tuple(name.replace("plain", MARKS) for name in plain)
    control, _client = _polaris(
        _session(kind, tuple(owner), tuple(before), plain), kind, monkeypatch
    )
    st = _session(kind, tuple(owner), tuple(before), marked)
    # the marks DID reach the document: the name the page and the exports are given
    doc = st.onepager if kind == "timeline" else st.onepager_current
    assert doc is not None and doc.source == marked[-1] and MARKS in doc.source
    page, client = _polaris(st, kind, monkeypatch)
    # the control: this IS the K the case claims, under the plain names and under the marks
    assert _is_deck(control, kind) == _is_deck(page, kind) == (slides > 1), (kind, slides)
    # no element and no attribute made by the data
    assert _read(page).census == _read(control).census
    host = _read(page).hosts[0]
    assert [name for name, _value in host] == ["id", "class", "role", "aria-label", "data-source"]
    assert "<b>'s" not in page
    # ... and the attribute is the export's string, whole
    word = _source_word(page)
    _export(client, kind)
    assert [source for _site, source in handed] == [word]
    assert word.count(MARKS) == len(marked)
    assert f'data-source="{html.escape(word)}"' in page
    assert SENTINEL not in word and "S1" not in word
