"""The One-Pager pages carry the EXPORTS' source line (LODESTAR 2.5, stage Ps — ruling R-42).

RE-AIMED (ADR-0612). Polaris²'s two pages are Marco's now, and what was written below of
``#opHost`` / ``#opcHost`` and its ``data-source`` is held of what HIS page carries: ``source`` in
the state his script boots from (the ``lsState`` block of the page's own HTML) and takes again from
``/onepager/api/state``; the script writes it on every sheet it prints
(``tests/lodestar/test_lodestar_progress_page.py``; ``tests/web/test_onepager_deck_render.py``). The
one place either page makes it is ``lodestar_studio.source_line``, so that function is the pages'
site in the holds of the second half. Polaris² serves the PDF too since the swap, so each page's
word is compared with BOTH exports' of its own routes. The data date and the computer's date are
still two days, and the program's name is still POLARIS².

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
* **All four call sites.** They are reached through Marco's own routes as well — on a SCHEDULE and
  a pair of schedules, with LODESTAR's own name, and under a date window of their own that leaves
  two items and one compared row off: each of the four sites is held to the WINDOW's count, typed
  by hand, so a site that counts the whole list (or the whole comparison, which the
  change log reads) is seen.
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
``test_a_page_with_no_slide_carries_no_source_word``, was a CONTROL there and goes red when a page
with no slide is given a source word.
Each of the two PDF call sites handing the shared function the WHOLE list instead of the
window's view turns its own id of
``test_each_export_route_of_lodestar_hands_its_renderer_the_shared_source`` red.
A page that counts the whole list on a DECK only (``view if k < 2 else doc``; Compare:
``cdoc if k < 2 else change_log_doc(st)``) turns ``[timeline-2]`` / ``[compare-2]`` of
``test_the_page_carries_the_source_the_export_route_hands_the_renderer`` red, and a boot block that
is not escaped (``json_block`` without its ``\\u003c``) turns every id of
``test_law_1_a_file_named_with_the_five_marks_reaches_the_page_as_text`` red.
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
import itertools
import json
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
from schedule_forensics.web import lodestar_desk, marco
from schedule_forensics.web import lodestar_studio as studio
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.web import onepager_common as common
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.app import SessionState, create_app
from web.marco_kit import marco_of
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
LODESTAR_LONG_TIMELINE = "Source: long.xlsx · 130 items · generated 2026-03-09 by Marco"
LODESTAR_LONG_COMPARE = (
    "Prior: long-before.xlsx · Current: long-after.xlsx · 130 rows · moves in calendar days · "
    "generated 2026-03-09 by Marco"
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
LODESTAR_TIMELINE = "Source: plan.xml · 2 items · generated 2026-03-09 by Marco"
LODESTAR_COMPARE = (
    "Prior: prior.xml · Current: current.xml · 3 rows · moves in calendar days · "
    "generated 2026-03-09 by Marco"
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
LODESTAR_ONE_TIMELINE = "Source: one.xlsx · 1 items · generated 2026-03-09 by Marco"
LODESTAR_ONE_COMPARE = (
    "Prior: one-before.xlsx · Current: one-after.xlsx · 1 rows · moves in calendar days · "
    "generated 2026-03-09 by Marco"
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
    """``web.lodestar_desk``'s ``dt`` with the computer's date frozen (every other name is the
    module's): the day the two pages and their exports say a slide was made is read there."""

    date = _FrozenDate

    def __getattr__(self, name: str) -> Any:
        return getattr(dt, name)


class _Read(HTMLParser):
    """A page as a browser parses it: every element by its tag and attribute NAMES, and the text of
    each block of data its script boots from."""

    def __init__(self) -> None:
        super().__init__()
        self.census: Counter[tuple[str, tuple[str, ...]]] = Counter()
        self.blocks: dict[str, list[str]] = {}
        self._inside: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.census[(tag, tuple(name for name, _value in attrs))] += 1
        if tag == "script" and ("type", "application/json") in attrs:
            self._inside = str(dict(attrs)["id"])
            self.blocks.setdefault(self._inside, []).append("")

    def handle_endtag(self, tag: str) -> None:
        if tag == "script":
            self._inside = None

    def handle_data(self, data: str) -> None:
        if self._inside is not None:
            self.blocks[self._inside][-1] += data


def _read(page: str) -> _Read:
    reader = _Read()
    reader.feed(page)
    return reader


def _boot(page: str) -> dict[str, Any]:
    """The state the page's own HTML starts its script from: its ONE ``lsState`` block."""
    blocks = _read(page).blocks["lsState"]
    assert len(blocks) == 1, len(blocks)
    return dict(json.loads(blocks[0]))


def _asked(client: TestClient, kind: str) -> dict[str, Any]:
    """The same page's state as its script asks for it, and after every change."""
    got = client.get("/onepager/api/state", params={"page": kind})
    assert got.status_code == 200
    return dict(got.json())


def _source_word(page: str, client: TestClient, kind: str) -> str:
    """The page's ONE source word: what its script boots with IS what the script is then told."""
    word, told = _boot(page)["source"], _asked(client, kind)["source"]
    assert word == told, (word, told)
    assert isinstance(word, str) and word
    return word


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
    session = SessionState()
    st = marco_of(session)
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
    return session


def _polaris(
    session: SessionState, kind: str, monkeypatch: pytest.MonkeyPatch
) -> tuple[str, TestClient]:
    """The page Polaris² serves for ``session`` with the computer's date frozen, and its client."""
    client = TestClient(create_app(session))
    monkeypatch.setattr(lodestar_desk, "dt", _FrozenClock())
    # the freeze took, and the data date is another day: (data date, the computer's date)
    assert marco.desk_of(session).dates(kind) == (DATA, CLOCK)
    got = client.get("/onepager" if kind == "timeline" else "/onepager-compare")
    assert got.status_code == 200
    return got.text, client


def _export(client: TestClient, kind: str) -> None:
    """Both files of the page's slides, by its own routes: the PowerPoint, then the PDF."""
    stem = "onepager" if kind == "timeline" else "onepager-compare"
    for fmt, magic in (("pptx", b"PK"), ("pdf", b"%P")):
        got = client.get(f"/export/{fmt}/{stem}")
        assert got.status_code == 200 and got.content[:2] == magic, (fmt, got.text[:200])


def _both(kind: str, line: str) -> list[tuple[str, str]]:
    """What :func:`_export` must have handed the two renderers of the page's slides: ``line``."""
    sites = [site for site in SITES if ("compare" in site) == (kind == "compare")]
    assert [site[-4:] for site in sites] == ["pptx", "_pdf"]
    return [(site, line) for site in sites]


def _is_deck(page: str) -> bool:
    """Whether the page is a DECK's (K >= 2): its boot block says how the slides go on (``null`` on
    one slide, ruling R-28)."""
    return _boot(page)["continued"] is not None


def _whole(session: SessionState, kind: str) -> int:
    """How many items the WHOLE list holds, or how many rows the WHOLE comparison (what the
    change log reads) — the count a date window's slide must NOT say."""
    st = marco_of(session)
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
    """Polaris², one slide and a deck of several: the page's ``source`` IS the string each of
    the two export routes hands its renderer — the typed line, the computer's date (not the data
    date), the window's count (3 in the list, 2 on the slide; on the deck 137 in the list, 130 on
    its slides) and never the whole list's."""
    rows, prior, names, typed, whole = _POLARIS[(kind, slides)]
    st = _session(kind, rows, prior, names)
    # the control: the window DOES leave rows off — the whole list (the whole comparison, what
    # the change log reads) holds ``whole``, and no typed line says that count
    assert _whole(st, kind) == whole, (kind, slides, _whole(st, kind))
    assert f"· {whole} " not in typed
    page, client = _polaris(st, kind, monkeypatch)
    # the control: this IS the K the case claims (a deck hands the pager its pages)
    assert _is_deck(page) == (slides > 1), (kind, slides)
    word = _source_word(page, client, kind)
    _export(client, kind)
    assert handed == _both(kind, typed), handed
    assert word == typed
    # the data date is on the chip, not in this line
    assert DATA.isoformat() not in word and DATA.isoformat() in _boot(page)["prov"]


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_with_no_prepared_date_the_exports_say_the_date_they_were_given(
    kind: str, handed: list[tuple[str, str]]
) -> None:
    """The actions' rule for the day a slide was made — ``prepared``, else ``today``: called with no
    ``prepared``, all four say ``today``. (The pages are always given both days: the test above.)"""
    names = ("list.xlsx",) if kind == "timeline" else ("a", "b")
    st = marco_of(_session(kind, ROWS, PRIOR_ROWS, names))
    if kind == "timeline":
        made = [
            f(st, DATA, "UNCLASSIFIED", "POLARIS²") for f in (act.onepager_pptx, act.onepager_pdf)
        ]
        typed = "Source: list.xlsx · 2 items · generated 2026-03-04 by POLARIS²"
    else:
        made = [
            f(st, DATA, "UNCLASSIFIED", "POLARIS²") for f in (act.compare_pptx, act.compare_pdf)
        ]
        typed = (
            "Prior: a · Current: b · 2 rows · moves in calendar days · "
            "generated 2026-03-04 by POLARIS²"
        )
    assert not any(isinstance(got, str) for got in made), made
    assert handed == _both(kind, typed), handed


def test_a_page_with_no_slide_carries_no_source_word(monkeypatch: pytest.MonkeyPatch) -> None:
    """No slide, no source word — nothing loaded, and a date window that holds nothing (the exports
    refuse both)."""
    for kind in ("timeline", "compare"):
        names = ("list.xlsx",) if kind == "timeline" else ("a", "b")
        stem = "onepager" if kind == "timeline" else "onepager-compare"
        empty, narrowed = SessionState(), _session(kind, ROWS, PRIOR_ROWS, names)
        marco_of(empty).onepager_today = DATA
        far = (dt.date(2031, 1, 1), dt.date(2031, 12, 31))
        st = marco_of(narrowed)
        st.onepager_window = st.onepager_compare_window = far
        for session in (empty, narrowed):
            page, client = _polaris(session, kind, monkeypatch)
            for state in (_boot(page), _asked(client, kind)):
                assert (state["layout"], state["source"]) == (None, None), kind
            assert "generated 2026-03-09" not in page, kind
            for fmt in ("pptx", "pdf"):
                assert client.get(f"/export/{fmt}/{stem}").status_code == 422, (kind, fmt)


#: ``kind`` → the file names and the TYPED line.
_POLARIS_ONE = {
    "timeline": (("one.xlsx",), POLARIS_ONE_TIMELINE),
    "compare": (("one-before.xlsx", "one-after.xlsx"), POLARIS_ONE_COMPARE),
}


@pytest.mark.parametrize("kind", sorted(_POLARIS_ONE))
def test_one_item_and_one_row_are_said_on_the_page_in_the_exports_frozen_words(
    kind: str, handed: list[tuple[str, str]], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Polaris², a list of ONE item and a comparison of ONE row: the page's word and the string
    each export route hands its renderer are the SAME line, and it is the line typed here in
    the words 584fba9b's slides say — ``1 items``, ``1 rows``. A page or a call site with a
    wording of its own for one (the count every other test of this file is blind at) is seen."""
    names, typed = _POLARIS_ONE[kind]
    session = _session(kind, ONE_ROWS, ONE_PRIOR_ROWS, names)
    st = marco_of(session)
    # the control: this IS one item (one compared row) — in the whole list, and on the slide
    assert _whole(session, kind) == 1, (kind, _whole(session, kind))
    if kind == "timeline":
        view, _omitted = page_timeline.onepager_view(st)
        assert view is not None and len(view.items) == 1
    else:
        pair, _omitted = page_compare.onepager_compare_view(st)
        assert pair is not None and len(pair.rows) == 1
    page, client = _polaris(session, kind, monkeypatch)
    assert not _is_deck(page)
    word = _source_word(page, client, kind)
    _export(client, kind)
    assert handed == _both(kind, typed), handed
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
        assert common.compare_source(pair, CLOCK, "Marco") == typed
    else:
        view, _omitted = page_timeline.onepager_view(st)
        assert view is not None
        assert common.timeline_source(view, CLOCK, "Marco") == typed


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
        assert common.compare_source(pair, CLOCK, "Marco") == typed
    else:
        view, _omitted = page_timeline.onepager_view(st)
        assert view is not None and len(view.items) == 1
        assert common.timeline_source(view, CLOCK, "Marco") == typed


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
        assert common.compare_source(pair, CLOCK, "Marco") == typed
    else:
        view, _omitted = page_timeline.onepager_view(st)
        assert view is not None and len(view.items) == LONG_INSIDE
        assert common.timeline_source(view, CLOCK, "Marco") == typed


# ── LAW 1 ─────────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(("kind", "slides"), sorted(_POLARIS))
def test_law_1_a_file_named_with_the_five_marks_reaches_the_page_as_text(
    kind: str, slides: int, handed: list[tuple[str, str]], monkeypatch: pytest.MonkeyPatch
) -> None:
    """LAW 1, on ONE slide and on a DECK of several: the source line is FILE NAMES and counts.
    A file named with the five marks makes no element and no attribute of the page — its
    elements and their attribute names are those of the same lists under plain names — the page's
    word reads back whole (it is the exports' string, marks and all), and is written escaped. A
    sentinel in an UNSELECTED column (G, "Owner") of every row is not in it, nor in any other byte
    of the page or of its state."""
    rows, prior, _names, _typed, _count = _POLARIS[(kind, slides)]
    owner = [(*HEAD, "Owner")] + [(*row, SENTINEL) for row in rows[1:]]
    before = [(*HEAD, "Owner")] + [(*row, SENTINEL) for row in prior[1:]]
    plain = ("plain.xlsx",) if kind == "timeline" else ("plain old.xlsx", "plain new.xlsx")
    marked = tuple(name.replace("plain", MARKS) for name in plain)
    control, _client = _polaris(
        _session(kind, tuple(owner), tuple(before), plain), kind, monkeypatch
    )
    session = _session(kind, tuple(owner), tuple(before), marked)
    st = marco_of(session)
    # the marks DID reach the document: the name the page and the exports are given
    doc = st.onepager if kind == "timeline" else st.onepager_current
    assert doc is not None and doc.source == marked[-1] and MARKS in doc.source
    page, client = _polaris(session, kind, monkeypatch)
    # the control: this IS the K the case claims, under the plain names and under the marks
    assert _is_deck(control) == _is_deck(page) == (slides > 1), (kind, slides)
    # no element and no attribute made by the data
    assert _read(page).census == _read(control).census
    assert "<b>'s" not in page
    # ... and the page's word is the exports' string, whole
    word = _source_word(page, client, kind)
    _export(client, kind)
    assert handed == _both(kind, word), handed
    assert word.count(MARKS) == len(marked)
    written = json.dumps(word, ensure_ascii=False).replace("<", "\\u003c")
    assert page.count(f'"source": {written}') == 1
    assert SENTINEL not in word and "S1" not in word
    state = json.dumps(_asked(client, kind), ensure_ascii=False)
    forms = {
        SENTINEL,
        html.escape(SENTINEL),
        html.escape(SENTINEL, quote=False),
        json.dumps(SENTINEL)[1:-1],
        json.dumps(SENTINEL)[1:-1].replace("<", "\\u003c"),
    }
    assert [form for form in forms if form in page or form in state] == []


# ── every producer of the line: the SIX sites, each held to the shared function ───────────────
#
# The line has SIX producer sites: the ``source`` the four export actions hand their renderer
# (``onepager_pptx``, ``onepager_pdf``, ``compare_pptx``, ``compare_pdf``) and the ``source`` of the
# two pages' states, each made in its own branch of ``lodestar_studio.source_line``. The tests
# above hold each to a line TYPED at a handful of counts — so a site that keeps a PRIVATE wording
# which agrees with the shared function at those counts passes every one of them (Ps-v1-r2's
# mutant X2: ``onepager_pptx`` on a copy that wrote "1 item" for one item moved an export byte and,
# with no test at one item, went unseen). Two holds close it, each site by test ids of its own —
# and two more, the last two parts of this file, hold a site that departs from the shared line only
# where no list of these reaches: THE SITE'S OWN CODE and THE FAR LINE. Every module-level name
# below starts ``X2`` / ``_x2`` / ``x2``: the block reads the file above it, and redefines nothing
# of it.
#
# * THE SHARED-FUNCTION HOLD, three things at each site.
#   IDENTITY: the name the site's own code calls is, in its module's namespace, the VERY OBJECT
#   ``onepager_common`` holds — looked at before anything is stood in, so a same-named private
#   copy in the site's module (PsX2-v's mutant V3, which a stand-in set "on whatever the module
#   calls by that name" replaced and so passed) is red.
#   AS IT IS: with the shared functions untouched the site says the line typed by hand, at one
#   slide AND on a deck — so what the site HANDS the shared function is held where the stand-in
#   (which reads no argument) cannot see it (V8: a PDF site handing the whole list on a deck).
#   STOOD IN: with a stand-in under that name the site says the stand-in's return, WHOLE — over
#   300 characters, longer than any line these lists make, spaces at both ends and doubled
#   inside, the five marks and the real lines' own words in it — so a private line, a cut, a
#   trim or a rewrite after the call is red (V2: ``[:160]`` left every typed line alone).
# * THE ONE-ITEM HOLD. One item and one compared row, the line TYPED BY HAND in the words the
#   exports have always written — "1 items", "1 rows": frozen (ruling R-42: no export byte
#   moves), not ours to make grammatical. A site that says "1 item" / "1 row" is red.
#
# Red first (the notes of PsX2, PsX2-v and PsX2-fix-r1, ``wip`` build dir): on 584fba9b all
# twenty-four ids of these two holds fail — the pages carry no word and ``onepager_common`` has
# neither function; the four ids of
# ``test_each_export_site_says_one_item_in_the_exports_frozen_words``
# fail there on their LAST assertion only, the shared function's (584fba9b's own f-strings ARE
# the frozen words: that test's teeth are the "1 item" / "1 row" mutants). On the build, twelve
# mutants, each red by the ids of its own site (or sites) while the fifteen tests of stage Ps's
# first cut stay green: a private "1 item" / "1 row" f-string at each of the six sites (its
# stood-in ids and its one-item ids); a same-named copy in the exports' EXACT words in
# ``onepager_actions`` (under either name), in ``onepager`` and in ``onepager_compare`` (the
# identity alone: stood in, such a copy says the stand-in's line); both PDF sites handing the
# whole list on a deck (the deck's as-it-is line: 137, not 130); and ``[:160]`` after the call
# at all six sites (the stood-in ids: the cut leaves every typed line whole).

#: The SIX sites: its id → the module whose code writes the line, the function that writes it,
#: and the shared function it must take the line from. The four export sites go by the renderer
#: each one calls (:data:`SITES`), the two pages by their kind.
_X2_SITES: dict[str, tuple[Any, str, str]] = {
    "render_onepager_deck_pptx": (act, "onepager_pptx", "timeline_source"),
    "render_onepager_deck_pdf": (act, "onepager_pdf", "timeline_source"),
    "render_onepager_compare_deck_pptx": (act, "compare_pptx", "compare_source"),
    "render_onepager_compare_deck_pdf": (act, "compare_pdf", "compare_source"),
    "timeline": (studio, "source_line", "timeline_source"),
    "compare": (studio, "source_line", "compare_source"),
}
#: What the STAND-IN for each shared function returns — typed whole, no part of it built. No
#: f-string of the product writes it; each function has a line of its own (a Compare site that
#: asks the Timeline's function is seen); it is OVER 300 CHARACTERS, longer than any line the
#: lists of this file make (the longest is under 350), so a site that cuts what it was handed
#: is seen; it begins and ends with two spaces and holds a doubled space, so a trim is seen; it
#: holds the real lines' own words ("1 items", "1000 rows", the date, both programs), so a
#: rewrite of any of them after the call is seen; and it holds the five marks — the page must
#: escape it as it escapes the real line.
X2_SHARED_RETURNS: dict[str, str] = {
    "timeline_source": (
        "  A STAND-IN'S LINE for a Timeline, no line of the product:  the shared function's own "
        'return, to be said whole.  Source: Area & "Team" <b>\'s.xlsx · 1 items · 1000 items · '
        "generated 2026-03-09 by POLARIS² · by Marco · and it runs on, past the length of any "
        "line a page or an export of these lists writes, so that a site which cuts, trims or "
        "rewrites what it was handed says another line than this · THE STAND-IN'S LAST WORDS  "
    ),
    "compare_source": (
        "  A STAND-IN'S LINE for a Compare, no line of the product:  the shared function's own "
        'return, to be said whole.  Prior: Area & "Team" <b>\'s.xlsx · Current: after.xlsx · '
        "1 rows · 1000 rows · moves in calendar days · generated 2026-03-09 by POLARIS² · by "
        "Marco · and it runs on, past the length of any line a page or an export of these "
        "lists writes, so that a site which cuts, trims or rewrites what it was handed says "
        "another line than this · THE STAND-IN'S LAST WORDS  "
    ),
}

#: ONE item, ONE compared row — typed by hand, in the exports' frozen words ("1 items", "1 rows").
#: Polaris²: a list that holds ``Build`` alone (inside :data:`WINDOW`), against a prior list that
#: holds ``Build`` alone — one item on the slide, one compared row.
X2_ONE_ROWS: tuple[tuple[object, ...], ...] = (HEAD, ROWS[2])
X2_ONE_PRIOR_ROWS: tuple[tuple[object, ...], ...] = (HEAD, PRIOR_ROWS[2])
X2_ONE_TIMELINE = "Source: one.xlsx · 1 items · generated 2026-03-09 by POLARIS²"
X2_ONE_COMPARE = (
    "Prior: one-before.xlsx · Current: one-after.xlsx · 1 rows · moves in calendar days · "
    "generated 2026-03-09 by POLARIS²"
)
#: LODESTAR: the schedule and the pair of :func:`lodestar` under a window that opens on Friday
#: 6 March — BY HAND from the dates the builders write. The SCHEDULE: 1 on 3/2, 2 on 3/3, 3 on
#: 3/5, 4 on 3/6 — only 4 touches the window: 1 of the 4 items. The PAIR: row 1 on 3/2 and row 3
#: on 3/5 on both sides, row 2 on 3/3 → 3/4 — all three before the window on BOTH sides; row 4 on
#: 3/6 on both: 1 of the 4 rows.
X2_LODESTAR_ONE_WINDOW = (dt.date(2026, 3, 6), dt.date(2026, 3, 31))
X2_LODESTAR_ONE_TIMELINE = "Source: plan.xml · 1 items · generated 2026-03-09 by Marco"
X2_LODESTAR_ONE_COMPARE = (
    "Prior: prior.xml · Current: current.xml · 1 rows · moves in calendar days · "
    "generated 2026-03-09 by Marco"
)


def _x2_says(line: str) -> Any:
    def shared(*_args: Any, **_kwargs: Any) -> str:
        return line

    return shared


def _x2_the_shared_function(site: str) -> str:
    """THE IDENTITY HOLD, to be taken BEFORE anything is stood in: the name ``site``'s own code
    calls — looked up where that code looks it up, in the namespace of the function that writes
    the line — is the VERY OBJECT ``onepager_common`` holds under that name. A module that keeps
    a function of its own under the shared function's name (a private wording, whatever its
    words) is red here; so is one that imports the shared function under another name. Returns
    the name."""
    module, writer, name = _X2_SITES[site]
    shared = vars(common)[name]
    called = getattr(module, writer).__globals__.get(name)
    assert called is shared, (
        f"{site}: {module.__name__}.{writer} must take its line from "
        f"{common.__name__}.{name} itself, imported under that name — it finds {called!r}"
    )
    return name


def _x2_stand_ins(monkeypatch: pytest.MonkeyPatch, site: str) -> str:
    """THE IDENTITY HOLD first; then BOTH shared functions are replaced by stand-ins that return
    :data:`X2_SHARED_RETURNS` in their home, ``onepager_common`` (where a site that reads them
    through that module finds them), and ``site``'s own under the name its module imported —
    which must be there to replace. Returns the line ``site`` must now say: the stand-in's, whole.
    A site that formats a line of its own is reached by neither, and says its own words."""
    name = _x2_the_shared_function(site)
    line = X2_SHARED_RETURNS[name]
    for shared, returned in X2_SHARED_RETURNS.items():
        monkeypatch.setattr(common, shared, _x2_says(returned))
    monkeypatch.setattr(_X2_SITES[site][0], name, _x2_says(line))
    return line


def _x2_longer_than(line: str, typed: str) -> None:
    """The control of the stand-in's line: over 300 characters and longer than the real line it
    stands in for, spaces at both ends, and the five marks in it."""
    assert len(line) > 300 and len(line) > len(typed), (len(line), len(typed))
    assert line != line.strip() and "  " in line.strip() and MARKS in line


# ── the shared-function hold ──────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("site", sorted(_X2_SITES))
def test_the_name_each_site_calls_is_the_shared_function_itself(site: str) -> None:
    """Each of the SIX sites: the ``timeline_source`` / ``compare_source`` its code calls is the
    one object ``onepager_common`` holds — not a function of the same name that the site's own
    module defines. (The three tests below take the same hold before they stand anything in.)"""
    assert _x2_the_shared_function(site) == _X2_SITES[site][2]


@pytest.mark.parametrize("site", SITES)
def test_each_export_site_hands_its_renderer_the_shared_functions_own_return(
    site: str,
    lodestar: tuple[int, LodestarState],
    handed: list[tuple[str, str]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Each of the four export sites, through LODESTAR's own route: with the shared functions as
    they are the renderer is handed the typed line (the control), and with stand-ins in their
    place it is handed the STAND-IN's return, whole — the site's line is the shared function's,
    not a copy of its words, and nothing is done to it after the call."""
    port, _st = lodestar
    path, typed = _ROUTES[site]
    as_it_is = request(port, "GET", path)
    line = _x2_stand_ins(monkeypatch, site)
    _x2_longer_than(line, typed)
    stood_in = request(port, "GET", path)
    for got in (as_it_is, stood_in):
        assert got.status == 200 and got.body[:2] in (b"PK", b"%P"), (got.status, got.body[:200])
    assert handed == [(site, typed), (site, line)], handed


@pytest.mark.parametrize("site", SITES)
def test_on_a_deck_each_export_site_hands_its_renderer_the_shared_functions_own_return(
    site: str, handed: list[tuple[str, str]], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The same hold on a DECK of several slides (the 137-row list of the tests above under its
    window; the action called as Polaris²'s route calls it, the PDF actions too). As it is, each
    of the four sites hands its renderer the line typed by hand — 130, the window's count and
    not the list's 137; the computer's date and not the data date; the program — so a site that
    hands the shared function another document on a deck is seen. Stood in, it hands the
    stand-in's return, whole: a site that reads the shared function for one slide and writes a
    line of its own for a deck is seen."""
    kind = "compare" if "compare" in site else "timeline"
    rows, prior, names, _typed, _whole_count = _POLARIS[(kind, 2)]
    typed = POLARIS_LONG_COMPARE if kind == "compare" else POLARIS_LONG_TIMELINE
    session = _session(kind, rows, prior, names)
    st = marco_of(session)
    # the controls: the window DOES leave rows off (137 in the list, and the typed line does not
    # say 137), and a deck it IS
    assert _whole(session, kind) == LONG_WHOLE and f"· {LONG_WHOLE} " not in typed, (kind, typed)
    build = (
        page_timeline.onepager_deck if kind == "timeline" else page_compare.onepager_compare_deck
    )
    deck = build(st, DATA, CLOCK)
    assert deck is not None and len(deck.pages) > 1, (kind, deck)
    export = getattr(act, _X2_SITES[site][1])
    as_it_is = export(st, DATA, "UNCLASSIFIED", "POLARIS²", CLOCK)
    line = _x2_stand_ins(monkeypatch, site)
    _x2_longer_than(line, typed)
    stood_in = export(st, DATA, "UNCLASSIFIED", "POLARIS²", CLOCK)
    assert not isinstance(as_it_is, str) and not isinstance(stood_in, str), (as_it_is, stood_in)
    assert handed == [(site, typed), (site, line)], handed


@pytest.mark.parametrize(("kind", "slides"), sorted(_POLARIS))
def test_each_page_says_the_shared_functions_own_return(
    kind: str, slides: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each of the two pages, on one slide and on a deck: as it is the page says the typed line
    (the control); with stand-ins in place of the shared functions it says the STAND-IN's return,
    whole — its outer spaces too — and written escaped as the page escapes the real line: its
    five marks make no element. The page's word is the shared function's, not a copy of its
    words, and nothing is done to it after the call but the escaping."""
    rows, prior, names, typed, _whole_count = _POLARIS[(kind, slides)]
    page, client = _polaris(_session(kind, rows, prior, names), kind, monkeypatch)
    assert _is_deck(page) == (slides > 1), (kind, slides)
    assert _source_word(page, client, kind) == typed
    line = _x2_stand_ins(monkeypatch, kind)
    _x2_longer_than(line, typed)
    page, client = _polaris(_session(kind, rows, prior, names), kind, monkeypatch)
    assert _is_deck(page) == (slides > 1), (kind, slides)
    assert _source_word(page, client, kind) == line
    written = json.dumps(line, ensure_ascii=False).replace("<", "\\u003c")
    assert page.count(f'"source": {written}') == 1
    assert "<b>'s" not in page


# ── the one-item hold ─────────────────────────────────────────────────────────────────────────

#: The line each export site hands its renderer under :data:`X2_LODESTAR_ONE_WINDOW`.
_X2_ONE_LINES = {
    "render_onepager_deck_pptx": X2_LODESTAR_ONE_TIMELINE,
    "render_onepager_deck_pdf": X2_LODESTAR_ONE_TIMELINE,
    "render_onepager_compare_deck_pptx": X2_LODESTAR_ONE_COMPARE,
    "render_onepager_compare_deck_pdf": X2_LODESTAR_ONE_COMPARE,
}


@pytest.mark.parametrize("site", SITES)
def test_each_export_site_says_one_item_in_the_exports_frozen_words(
    site: str, lodestar: tuple[int, LodestarState], handed: list[tuple[str, str]]
) -> None:
    """Each of the four export sites, through LODESTAR's own route, under a window that leaves
    ONE item on the Timeline and ONE row on the Compare: the renderer is handed the line typed
    by hand — "1 items", "1 rows", the words every export has written — and the shared function
    returns that very line for the session's view."""
    port, st = lodestar
    st.onepager_window = st.onepager_compare_window = X2_LODESTAR_ONE_WINDOW
    typed = _X2_ONE_LINES[site]
    assert " · 1 items · " in typed or " · 1 rows · " in typed
    # the control: the schedule and the comparison still hold 4 — the window leaves the 1
    whole = page_compare.change_log_doc(st)
    assert st.onepager is not None and whole is not None
    assert (len(st.onepager.items), len(whole.rows)) == (LODESTAR_WHOLE, LODESTAR_WHOLE)
    got = request(port, "GET", _ROUTES[site][0])
    assert got.status == 200 and got.body[:2] in (b"PK", b"%P"), (got.status, got.body[:200])
    assert handed == [(site, typed)], handed
    if "compare" in site:
        pair, _omitted = page_compare.onepager_compare_view(st)
        assert pair is not None
        assert common.compare_source(pair, CLOCK, "Marco") == typed
    else:
        view, _omitted = page_timeline.onepager_view(st)
        assert view is not None
        assert common.timeline_source(view, CLOCK, "Marco") == typed


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_each_page_says_one_item_in_the_exports_frozen_words(
    kind: str, handed: list[tuple[str, str]], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each of the two pages on a list of ONE item (a comparison of ONE row): the page says the
    line typed by hand — "1 items", "1 rows" — and so do the list's own exports: Polaris²'s
    PowerPoint and PDF routes, each handing its renderer the page's very word."""
    names = ("one.xlsx",) if kind == "timeline" else ("one-before.xlsx", "one-after.xlsx")
    typed = X2_ONE_TIMELINE if kind == "timeline" else X2_ONE_COMPARE
    assert " · 1 items · " in typed or " · 1 rows · " in typed
    session = _session(kind, X2_ONE_ROWS, X2_ONE_PRIOR_ROWS, names)
    assert _whole(session, kind) == 1, (kind, _whole(session, kind))  # the control: ONE it is
    page, client = _polaris(session, kind, monkeypatch)
    assert _source_word(page, client, kind) == typed
    _export(client, kind)
    assert handed == _both(kind, typed), handed


# ── the site's own code ───────────────────────────────────────────────────────────────────────
#
# The holds above feed a site lists of 1, 2, 3 and 130 items under file names of at most 28
# characters, and a stand-in that reads no argument. A site that departs from the shared line
# ONLY on an input none of them feeds — a count from 1000, a longer file name — passes them all
# (PsX2-v-r1's mutants: R1 ``onepager_pptx`` and R8 the Timeline page call the shared function and
# then rewrite its count with a thousands comma; R7 ``onepager_pdf`` asks it under 1000 items only;
# R2 the Compare page hands it the view with both file names cut at 30). No list closes that: a line
# typed at 1000 leaves the same branch at 5000. So each site is held where the departure has to
# be written — IN ITS OWN CODE, read as Python reads it (``inspect`` → ``ast``; comments, layout
# and the docstring do not count):
#
# * of an EXPORT, the statements typed in :data:`_X2_CODE` are statements of the function's BODY —
#   not inside an ``if``, a loop or a ``try`` — once each, and nothing else in the function binds
#   the names they bind: the VIEW (``doc``, from the session's own view function), the DAY
#   (``made``) and the LINE, ``source = <shared>(<view>, <day>, <program>)``; the parameters those
#   statements read (``st``, ``today``, ``prepared``, ``generator``) are bound nowhere else in it;
#   and ``source`` is READ once, bare, in what the body returns LAST:
#   ``return Download(<renderer>(…, source=source, …), …)`` — the one ``Download`` and the one
#   renderer its body names;
# * of a PAGE, whose line is made by a function that makes nothing else
#   (``lodestar_studio.source_line``), the WHOLE body is the one typed in :data:`_X2_PAGE_CODE`,
#   statement for statement; and ``studio_state`` puts what that function returns into the state,
#   untouched, and says ``"source"`` nowhere else (the last test of this part);
# * every name those statements call — the shared function, the view function, the renderer, the
#   program's — is, in the site's module, the object its home module holds, and is bound nowhere
#   inside the function; and the function uses nothing that reaches behind a name
#   (:data:`_X2_REFLECTION`).
#
# The tests write eleven departures into each site's code, one at a time, and require the hold to
# name each for its own reason: the hold is seen to fail every time it runs.
#
# The price, known: a refactor of one of the six sites turns its id red though it may say the
# same line — re-type the statement here, and say why, when a site is rewritten on purpose. The
# limit, known: this reads the site's own statements. What the shared function, the view
# function and the renderer do inside themselves, what a helper the site might call does, what an
# export does to the SESSION before it asks for the view (a store into ``st`` is not refused) and
# what a caller does with the page afterwards are not read here — the typed lines hold those,
# THE FAR LINE of the last test among them.
#
# Red first (the notes of PsX2-fix-r2, ``wip`` build dir): on 584fba9b all twelve ids of the two
# tests below fail — the six of the far line's test as the one-item ids do (a page has no word;
# an export site hands the typed line and fails on the shared function's assertion, its last).
# On the build, PsX2-v-r1's four survivors — green under every test above — are each red at the
# two ids of their own site, and a private f-string at any of the six sites, in "1 item" /
# "1 row" grammar or in the exports' exact words, is red at its site's id of the code hold.

# (the block is appended whole, so the imports only it needs stay with it)
import ast  # noqa: E402
import inspect  # noqa: E402
import textwrap  # noqa: E402

from schedule_forensics.reports import pdf as x2_pdf  # noqa: E402
from schedule_forensics.reports import pptx as x2_pptx  # noqa: E402
from schedule_forensics.web import lodestar_shell as x2_shell  # noqa: E402

#: An export site's DAY, typed by hand (the actions' rule: ``prepared``, else ``today``).
_X2_MADE = "made = today if prepared is None else prepared"
#: THE STATEMENTS, typed by hand — export site → the parameters the line is made from, then the
#: name each statement binds → the statement, then the renderer that reads the line.
_X2_CODE: dict[str, tuple[tuple[str, ...], dict[str, str], str]] = {
    "render_onepager_deck_pptx": (
        ("st", "today", "generator", "prepared"),
        {
            "doc": "doc, _omitted = onepager_view(st)",
            "made": _X2_MADE,
            # LODESTAR 2.8 (lead ruling R-A190-2 on V-A190-5): the session's added-by-hand
            # switch rides along — still ONE direct call, on the session's own view
            "source": "source = timeline_source(doc, made, generator, mark=hand_mark(st))",
        },
        "render_onepager_deck_pptx",
    ),
    "render_onepager_deck_pdf": (
        ("st", "today", "generator", "prepared"),
        {
            "doc": "doc, _omitted = onepager_view(st)",
            "made": _X2_MADE,
            # LODESTAR 2.8 (lead ruling R-A190-2 on V-A190-5): the session's added-by-hand
            # switch rides along — still ONE direct call, on the session's own view
            "source": "source = timeline_source(doc, made, generator, mark=hand_mark(st))",
        },
        "render_onepager_deck_pdf",
    ),
    "render_onepager_compare_deck_pptx": (
        ("st", "today", "generator", "prepared"),
        {
            "doc": "doc, _omitted = onepager_compare_view(st)",
            "made": _X2_MADE,
            "source": "source = compare_source(doc, made, generator)",
        },
        "render_onepager_compare_deck_pptx",
    ),
    "render_onepager_compare_deck_pdf": (
        ("st", "today", "generator", "prepared"),
        {
            "doc": "doc, _omitted = onepager_compare_view(st)",
            "made": _X2_MADE,
            "source": "source = compare_source(doc, made, generator)",
        },
        "render_onepager_compare_deck_pdf",
    ),
}
#: THE PAGES' ONE FUNCTION, typed by hand: no slide, no line; else the shared function called on the
#: session's own view, the day and the program's name, and returned as it is.
_X2_PAGE_PARAMS = ("st", "page", "deck", "made")
_X2_PAGE_CODE = """
if deck is None:
    return None
if page == "compare":
    pair = onepager_compare_view(st)[0]
    return None if pair is None else compare_source(pair, made, program_of(st).maker)
view = onepager_view(st)[0]
maker = program_of(st).maker
return None if view is None else timeline_source(view, made, maker, mark=hand_mark(st))
"""
#: Site → every name its typed statements CALL or read from its module, and the module that
#: owns it (looked up when a test runs: 584fba9b's ``onepager_common`` has no shared function).
_X2_HOMES: dict[str, dict[str, Any]] = {
    "render_onepager_deck_pptx": {
        "timeline_source": common,
        "hand_mark": common,
        "onepager_view": page_timeline,
        "render_onepager_deck_pptx": x2_pptx,
    },
    "render_onepager_deck_pdf": {
        "timeline_source": common,
        "hand_mark": common,
        "onepager_view": page_timeline,
        "render_onepager_deck_pdf": x2_pdf,
    },
    "render_onepager_compare_deck_pptx": {
        "compare_source": common,
        "onepager_compare_view": page_compare,
        "render_onepager_compare_deck_pptx": x2_pptx,
    },
    "render_onepager_compare_deck_pdf": {
        "compare_source": common,
        "onepager_compare_view": page_compare,
        "render_onepager_compare_deck_pdf": x2_pdf,
    },
    "timeline": {
        "timeline_source": common,
        "hand_mark": common,
        "onepager_view": page_timeline,
        "program_of": x2_shell,
    },
    "compare": {
        "compare_source": common,
        "onepager_compare_view": page_compare,
        "program_of": x2_shell,
    },
}


def _x2_binds(tree: ast.AST, name: str) -> list[ast.AST]:
    """Every place the code under ``tree`` BINDS ``name``: an assignment of any kind (a walrus,
    an augmented one, the target of a loop, a ``with`` or a comprehension, a ``del``), a
    parameter, a ``def`` or a ``class``, an import, an ``except … as``, a ``match`` capture, a
    ``global`` / ``nonlocal`` — in the function itself or in any function nested in it."""
    out: list[ast.AST] = []
    for node in ast.walk(tree):
        bound: object = None
        if isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
            bound = node.id
        elif isinstance(node, ast.arg):
            bound = node.arg
        elif isinstance(
            node,
            (
                ast.FunctionDef,
                ast.AsyncFunctionDef,
                ast.ClassDef,
                ast.ExceptHandler,
                ast.MatchAs,
                ast.MatchStar,
            ),
        ):
            bound = node.name
        elif isinstance(node, ast.alias):
            bound = node.asname or node.name.split(".")[0]
        elif isinstance(node, ast.MatchMapping):
            bound = node.rest
        elif isinstance(node, (ast.Global, ast.Nonlocal)) and name in node.names:
            bound = name
        if bound == name:
            out.append(node)
    return out


def _x2_reads(tree: ast.AST, name: str) -> list[ast.Name]:
    """Every place the code under ``tree`` READS the plain name ``name``."""
    return [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Name) and node.id == name and isinstance(node.ctx, ast.Load)
    ]


def _x2_stated(body: list[ast.stmt], typed: str) -> list[ast.stmt]:
    """The statements of ``body`` ITSELF (nothing nested in them) that are ``typed`` — the same
    Python, whatever its layout."""
    want = ast.dump(ast.parse(typed).body[0])
    return [statement for statement in body if ast.dump(statement) == want]


def _x2_own_code(site: str) -> str:
    """The code of ``site``'s function as the module holds it — and the first part of the hold:
    it is the module's own plain function (no wrapper round it), and each name its typed
    statements call is, where the function looks it up, the object its home module holds."""
    module, writer, _name = _X2_SITES[site]
    function = getattr(module, writer)
    assert inspect.isfunction(function) and function.__name__ == writer, (site, function)
    assert not hasattr(function, "__wrapped__") and function.__globals__ is vars(module), site
    for name, home in _X2_HOMES[site].items():
        real = getattr(home, name, None)
        assert real is not None and function.__globals__.get(name) is real, (
            f"{site}: {module.__name__}.{writer} must find {home.__name__}.{name} itself under "
            f"the name {name} — it finds {function.__globals__.get(name)!r}"
        )
    return textwrap.dedent(inspect.getsource(function))


#: What a site's code may not use — with any of these a name is no longer what it reads as (a
#: global swapped while the function runs, a field of the view set behind its name).
_X2_REFLECTION = frozenset(
    {
        "exec",
        "eval",
        "compile",
        "globals",
        "locals",
        "vars",
        "setattr",
        "delattr",
        "__setattr__",
        "__dict__",
        "__globals__",
    }
)


def _x2_departures(site: str, code: str) -> list[str]:
    """How ``code`` — the text of ``site``'s function — departs from the ONE way a site takes
    its line (the comment above): ``[]`` when it does not. Reads ``code`` alone, so a control can
    hand it the site's code with a departure written in."""
    _module, writer, _name = _X2_SITES[site]
    tree = ast.parse(code)
    function = tree.body[0] if len(tree.body) == 1 else None
    if not (
        isinstance(function, ast.FunctionDef)
        and function.name == writer
        and not function.decorator_list
    ):
        return [f"the code is not the one undecorated function {writer}"]
    out: list[str] = []
    for name in _X2_HOMES[site]:
        if _x2_binds(function, name):
            out.append(f"{name} is bound inside {writer}")
    used = {node.id for node in ast.walk(function) if isinstance(node, ast.Name)}
    used |= {node.attr for node in ast.walk(function) if isinstance(node, ast.Attribute)}
    if used & _X2_REFLECTION:
        out.append(f"{writer} reaches behind its names: {sorted(used & _X2_REFLECTION)}")
    if site not in SITES:
        return out + _x2_page_departures(function)
    params, statements, reader = _X2_CODE[site]
    for name in params:
        bound = _x2_binds(function, name)
        if not (len(bound) == 1 and any(bound[0] is arg for arg in function.args.args)):
            out.append(f"the parameter {name} is bound {len(bound)} times in {writer}")
    for name, typed in statements.items():
        stated, bound = _x2_stated(function.body, typed), _x2_binds(function, name)
        if not (len(stated) == 1 and len(bound) == 1):
            out.append(
                f"`{typed}` must be ONE statement of {writer}'s body and the only place {name} "
                f"is bound: it is stated {len(stated)} times and {name} is bound {len(bound)} times"
            )
    return out + _x2_export_read(function, reader, _x2_reads(function, "source"))


def _x2_export_read(function: ast.FunctionDef, reader: str, reads: list[ast.Name]) -> list[str]:
    """How an EXPORT site's code departs in what it does with the line: its body must END by
    returning ``Download(<renderer>(…, source=source, …), …)`` — the one ``Download`` and the one
    renderer the body names, the renderer handed the bare ``source``, the one read of it."""
    inside = [node for statement in function.body for node in ast.walk(statement)]
    named = [node for node in inside if isinstance(node, ast.Name) and node.id == reader]
    wraps = [node for node in inside if isinstance(node, ast.Name) and node.id == "Download"]
    last = function.body[-1]
    way_out = last.value if isinstance(last, ast.Return) else None
    call = way_out.args[0] if isinstance(way_out, ast.Call) and way_out.args else None
    if not (
        isinstance(way_out, ast.Call)
        and isinstance(call, ast.Call)
        and len(wraps) == 1
        and way_out.func is wraps[0]
        and len(named) == 1
        and call.func is named[0]
    ):
        return [
            f"{function.name} must end `return Download({reader}(…), …)`, its one Download and "
            f"its one {reader}: it names Download {len(wraps)} times and {reader} {len(named)}"
        ]
    handed = [keyword.value for keyword in call.keywords if keyword.arg == "source"]
    spread = [keyword for keyword in call.keywords if keyword.arg is None]
    spread += [arg for arg in call.args if isinstance(arg, ast.Starred)]
    if not (len(handed) == 1 and len(reads) == 1 and handed[0] is reads[0] and not spread):
        return [
            f"{reader} must be handed source=source, the one read of `source`: it is read "
            f"{len(reads)} times, handed as source= {len(handed)} times, {len(spread)} spread"
        ]
    return []


def _x2_page_departures(function: ast.FunctionDef) -> list[str]:
    """How the PAGES' function departs from the one typed (:data:`_X2_PAGE_CODE`): its parameters,
    then its body, its docstring apart, statement for statement — each that differs, as it reads."""
    takes = function.args
    plain = not (takes.posonlyargs or takes.vararg or takes.kwonlyargs or takes.kwarg)
    out: list[str] = []
    if not plain or takes.defaults or tuple(arg.arg for arg in takes.args) != _X2_PAGE_PARAMS:
        out.append(f"{function.name} must take {_X2_PAGE_PARAMS}: {ast.unparse(takes)}")
    body = function.body[1 if ast.get_docstring(function) is not None else 0 :]
    for n, (found, typed) in enumerate(
        itertools.zip_longest(body, ast.parse(_X2_PAGE_CODE).body), start=1
    ):
        if found is None or typed is None or ast.dump(found) != ast.dump(typed):
            reads = "missing" if found is None else f"`{ast.unparse(found)}`"
            wanted = "none" if typed is None else f"`{ast.unparse(typed)}`"
            out.append(f"statement {n} of {function.name} is {reads}, not {wanted}")
    return out


def _x2_written_in(site: str, code: str) -> dict[str, tuple[str, str]]:
    """THE CONTROLS of the code hold: the name of a departure → ``site``'s code with that ONE
    departure written in, and words of the reason the hold must give for it. The first four are
    the shapes that passed every list (R1 and R8, R7, R2) and the one the first cut of this
    hold would have passed (the line bound once, read once — and altered where it is read)."""
    if site not in SITES:
        return _x2_written_in_a_page(site, code)
    _module, _writer, shared = _X2_SITES[site]
    _params, statements, reader = _X2_CODE[site]
    function = ast.parse(code).body[0]
    assert isinstance(function, ast.FunctionDef)
    texts: dict[str, str] = {}
    for name, typed in statements.items():
        (statement,) = _x2_stated(function.body, typed)
        text = ast.get_source_segment(code, statement)
        # the statement's text is in the code once: an edit of it is ONE edit
        assert text is not None and code.count(text) == 1, (site, name)
        texts[name] = text
    line = texts["source"]
    view = next(name for name in statements if name not in ("made", "source"))
    assert line.startswith(f"source = {shared}({view}, "), (site, line)
    read, altered = "source=source", "source=source.strip()"
    assert code.count(read) == 1, (site, read, code.count(read))
    day, program = "made", "generator"
    aside = "if st is None:\n        return "
    return {
        "the line rewritten after the call (R1, R8)": (
            code.replace(line, f'{line}\n    source = source.replace("· 1000 ", "· 1,000 ")'),
            "source is bound 2 times",
        ),
        "the shared function asked on a branch only (R7)": (
            code.replace(
                line, line.replace("source = ", 'source = "a line of its own" if st else ', 1)
            ),
            "it is stated 0 times and source is bound 1 times",
        ),
        "the shared function handed an altered view (R2)": (
            code.replace(line, line.replace(f"{shared}({view}, ", f"{shared}(replace({view}), ")),
            "it is stated 0 times and source is bound 1 times",
        ),
        "the line altered where it is read": (
            code.replace(read, altered),
            "the one read of `source`: it is read 1 times",
        ),
        "the view bound a second time": (
            code.replace(texts[view], f"{texts[view]}\n    {view} = replace({view})"),
            f"{view} is bound 2 times",
        ),
        "the view altered behind its name": (
            code.replace(line, f'object.__setattr__({view}, "source", "a name")\n    {line}'),
            "reaches behind its names: ['__setattr__']",
        ),
        "the day bound a second time": (
            code.replace(line, f"{day} = {day}\n    {line}"),
            f"{day} is bound 2 times",
        ),
        "the program bound a second time": (
            code.replace(line, f"{program} = {program}\n    {line}"),
            f"the parameter {program} is bound 2 times",
        ),
        "a second way out, with a line of its own": (
            code.replace(
                line, f'{aside}Download(x2.{reader}(deck, source="a line of its own"))\n    {line}'
            ),
            "it names Download 2 times",
        ),
        "the shared function defined again inside the site": (
            code.replace(line, f"def {shared}() -> str:\n        return ''\n\n    {line}"),
            f"{shared} is bound inside",
        ),
        "the shared function swapped while the site runs": (
            code.replace(line, f'globals()["{shared}"] = str\n    {line}'),
            "reaches behind its names: ['globals']",
        ),
    }


def _x2_written_in_a_page(site: str, code: str) -> dict[str, tuple[str, str]]:
    """:func:`_x2_written_in` for a page: the same departures, written into ``site``'s own branch of
    the pages' one function."""
    _module, writer, shared = _X2_SITES[site]
    compare = site == "compare"
    view, pad = ("pair", " " * 8) if compare else ("view", " " * 4)
    call = (
        "compare_source(pair, made, program_of(st).maker)"
        if compare
        else "timeline_source(view, made, maker, mark=hand_mark(st))"
    )
    line = f"return None if {view} is None else {call}"
    assert code.count(line) == 1, (site, code.count(line))

    def before(statement: str) -> str:
        return code.replace(line, f"{statement}\n{pad}{line}")

    def instead(changed: str) -> str:
        return code.replace(call, changed)

    return {
        "the line rewritten after the call (R1, R8)": (
            instead(f'{call}.replace("· 1000 ", "· 1,000 ")'),
            "'· 1,000 '",
        ),
        "the shared function asked on a branch only (R7)": (
            instead(f'({call} if made else "a line of its own")'),
            "if made else 'a line of its own'",
        ),
        "the shared function handed an altered view (R2)": (
            instead(call.replace(f"{shared}({view}, ", f"{shared}(replace({view}), ")),
            f"{shared}(replace({view}), ",
        ),
        "the line altered where it is returned": (instead(f"{call}.strip()"), ".strip()`"),
        "the view bound a second time": (
            before(f"{view} = replace({view})"),
            f"{view} = replace({view})",
        ),
        "the view altered behind its name": (
            before(f'object.__setattr__({view}, "source", "a name")'),
            "reaches behind its names: ['__setattr__']",
        ),
        "the day bound a second time": (before("made = made"), "made = made"),
        "the program bound a second time": (before('maker = "a program"'), "maker = 'a program'"),
        "a second way out, with a line of its own": (
            before(f'if st is None:\n{pad}    return "a line of its own"'),
            "return 'a line of its own'",
        ),
        "the shared function defined again inside the site": (
            before(f"def {shared}() -> str:\n{pad}    return ''\n"),
            f"{shared} is bound inside {writer}",
        ),
        "the shared function swapped while the site runs": (
            before(f'globals()["{shared}"] = str'),
            "reaches behind its names: ['globals']",
        ),
    }


@pytest.mark.parametrize("site", sorted(_X2_SITES))
def test_each_site_takes_its_line_from_one_direct_call_of_the_shared_function(site: str) -> None:
    """Each of the SIX sites, in its own code: the line is bound once, by ONE statement of the
    function's body — the shared function called on the session's own view, the day and the
    program — and read once, untouched: by the renderer's ``source=`` in what the function returns
    last, or as the page function's own return. A site that rewrites the line after the call, asks
    the shared function on a branch only, hands it an altered view, or alters the line where it
    reads it is red at its own id — at whatever count and whatever file name the departure
    waits for."""
    code = _x2_own_code(site)
    departures = _x2_departures(site, code)
    assert departures == [], (
        f"{site}: its line must be ONE direct call of the shared function, handed on untouched "
        f"— {departures}"
    )
    # the controls: the same code with ONE departure written in is not passed — each for the
    # reason that is its own
    for departure, (changed, reason) in _x2_written_in(site, code).items():
        assert changed != code, (site, departure)
        seen = _x2_departures(site, changed)
        assert any(reason in why for why in seen), (
            f"{site}: the code hold does not see {departure} — it says {seen}"
        )


def _x2_state_departures(code: str) -> list[str]:
    """How ``studio_state`` departs from handing the pages' line on as it is: its state names
    ``"source"`` once, and the value is ``source_line`` called on the session, the page, the page's
    deck and the day — the function's own parameters, bound nowhere else in it."""
    function = ast.parse(code).body[0]
    assert isinstance(function, ast.FunctionDef)
    out = [
        f"{name} is bound {len(_x2_binds(function, name))} times"
        for name, times in (("source_line", 0), ("st", 1), ("page", 1), ("made", 1), ("model", 1))
        if len(_x2_binds(function, name)) != times
    ]
    named = [n for n in ast.walk(function) if isinstance(n, ast.Constant) and n.value == "source"]
    held = [
        value
        for node in ast.walk(function)
        if isinstance(node, ast.Dict)
        for key, value in zip(node.keys, node.values, strict=True)
        if any(key is name for name in named)
    ]
    if len(named) != 1 or len(held) != 1:
        out.append(f'"source" is named {len(named)} times, {len(held)} of them as a key')
    typed = ast.dump(ast.parse("source_line(st, page, model.deck, made)", mode="eval").body)
    out += [f"the state's source is `{ast.unparse(x)}`" for x in held if ast.dump(x) != typed]
    return out


def test_the_state_hands_the_pages_line_on_as_it_is() -> None:
    """Between ``source_line`` and the page there is ``studio_state`` alone (``studio_page`` boots
    the script with that very state: each test above reads both). Five departures, one at a time,
    are each named."""
    code = textwrap.dedent(inspect.getsource(studio.studio_state))
    assert studio.studio_state.__globals__["source_line"] is studio.source_line
    assert _x2_state_departures(code) == []
    line = '"source": source_line(st, page, model.deck, made),'
    last = "    return state\n"
    assert code.count(line) == 1 and code.count(last) == 1
    for changed, reason in (
        (code.replace(line, line[:-1] + " or None,"), "the state's source is `source_line("),
        (code.replace(line, line.replace("made", "today")), "model.deck, today)`"),
        (code.replace(line, f"{line} {line}"), '"source" is named 2 times'),
        (
            code.replace(last, f'    state["source"] = "a line"\n{last}'),
            '"source" is named 2 times',
        ),
        (code.replace(last, f"    made = today\n{last}"), "made is bound 2 times"),
    ):
        seen = _x2_state_departures(changed)
        assert any(reason in why for why in seen), (reason, seen)


# ── the far line: a thousand items, file names at the cap ─────────────────────────────────────

#: The lists no test above makes: 1007 rows — 7 ``Early`` rows that end before :data:`WINDOW`
#: opens and 1000 inside it (``_capacity_rows``, counted as :data:`LONG_INSIDE` is) — so the
#: slides hold a THOUSAND items, the first count a thousands comma would touch; the comparison
#: of that list with itself holds 1007 rows, 1000 of them on the slides.
X2_FAR_INSIDE = 1000
X2_FAR_EARLY = 7
#: What the whole list and the whole comparison hold — NOT what the lines below say.
X2_FAR_WHOLE = 1007
#: File names AT the cap: 120 characters each (``onepager_actions.SOURCE_NAME_MAX``, the longest
#: name a list keeps), typed by hand, each with an ending of its own.
X2_FAR_NAME = (
    "FY2028 Integrated Master Schedule - Flight and Ground Segments - "
    "Status Update for the March Program Review - Rev C.xlsx"
)
X2_FAR_PRIOR_NAME = (
    "FY2028 Integrated Master Schedule - Flight and Ground Segments - "
    "PRIOR Status Update for the Program Review - Rev B.xlsx"
)
X2_FAR_CURRENT_NAME = (
    "FY2028 Integrated Master Schedule - Flight and Ground Segments - "
    "CURRENT Status Update for a Program Review - Rev C.xlsx"
)
#: THE ORACLE, typed by hand in the exports' frozen words: every name whole, "1000" as the
#: exports have always written it — no comma — the computer's date, the program.
X2_FAR_TIMELINE = (
    "Source: FY2028 Integrated Master Schedule - Flight and Ground Segments - "
    "Status Update for the March Program Review - Rev C.xlsx · 1000 items · "
    "generated 2026-03-09 by POLARIS²"
)
X2_FAR_COMPARE = (
    "Prior: FY2028 Integrated Master Schedule - Flight and Ground Segments - "
    "PRIOR Status Update for the Program Review - Rev B.xlsx · "
    "Current: FY2028 Integrated Master Schedule - Flight and Ground Segments - "
    "CURRENT Status Update for a Program Review - Rev C.xlsx · 1000 rows · "
    "moves in calendar days · generated 2026-03-09 by POLARIS²"
)


@pytest.fixture(scope="module")
def x2_far() -> dict[str, SessionState]:
    """The two FAR sessions, by kind — made by the first id that asks (:func:`_x2_far_session`)
    and kept for the rest: laying out a deck of a thousand rows takes seconds, and the three
    sites of a kind read the one session."""
    return {}


def _x2_far_session(made: dict[str, SessionState], kind: str) -> SessionState:
    if kind not in made:
        rows = _capacity_rows(X2_FAR_INSIDE, X2_FAR_EARLY)
        names = (X2_FAR_NAME,) if kind == "timeline" else (X2_FAR_PRIOR_NAME, X2_FAR_CURRENT_NAME)
        made[kind] = _session(kind, rows, rows, names)
    return made[kind]


@pytest.mark.parametrize("site", sorted(_X2_SITES))
def test_each_site_says_a_thousand_items_and_whole_file_names_in_the_exports_frozen_words(
    site: str,
    x2_far: dict[str, SessionState],
    handed: list[tuple[str, str]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Each of the SIX sites on the lists no other test makes — a thousand items on the slides,
    file names at the 120-character cap: the export action hands its renderer, and the page
    says, the line typed by hand — every name whole, "1000 items" / "1000 rows"
    with no comma, the window's count and not the list's 1007 — and the shared function returns
    that very line for the session's view."""
    kind = "compare" if "compare" in site else "timeline"
    typed = X2_FAR_COMPARE if kind == "compare" else X2_FAR_TIMELINE
    names = (X2_FAR_NAME,) if kind == "timeline" else (X2_FAR_PRIOR_NAME, X2_FAR_CURRENT_NAME)
    session = _x2_far_session(x2_far, kind)
    st = marco_of(session)
    # the controls: each name is AT the cap, the list kept it whole, and the typed line has it
    docs = (st.onepager,) if kind == "timeline" else (st.onepager_prior, st.onepager_current)
    assert [len(name) for name in names] == [act.SOURCE_NAME_MAX] * len(names) == [120] * len(names)
    assert [doc.source for doc in docs if doc is not None] == list(names)
    assert all(typed.count(name) == 1 for name in names) and len(set(names)) == len(names)
    # ... and the window DOES leave rows off: 1007 in the list, a thousand — typed "1000" — on
    # the slides
    assert _whole(session, kind) == X2_FAR_WHOLE == X2_FAR_INSIDE + X2_FAR_EARLY
    assert typed.count(" · 1000 items · ") + typed.count(" · 1000 rows · ") == 1
    assert "1,000" not in typed and f"· {X2_FAR_WHOLE} " not in typed
    if site in SITES:
        export = getattr(act, _X2_SITES[site][1])
        got = export(st, DATA, "UNCLASSIFIED", "POLARIS²", CLOCK)
        assert not isinstance(got, str), got
        assert handed == [(site, typed)], handed
    else:
        page, client = _polaris(session, kind, monkeypatch)
        assert _is_deck(page), kind
        assert _source_word(page, client, kind) == typed
        assert handed == []
    if kind == "compare":
        pair, _omitted = page_compare.onepager_compare_view(st)
        assert pair is not None and len(pair.rows) == X2_FAR_INSIDE
        assert common.compare_source(pair, CLOCK, "POLARIS²") == typed
    else:
        view, _omitted = page_timeline.onepager_view(st)
        assert view is not None and len(view.items) == X2_FAR_INSIDE
        assert common.timeline_source(view, CLOCK, "POLARIS²") == typed
