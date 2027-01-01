"""The Compare page's CHANGE LOG is the complete record — and its slide's counts say what they
count (ADR-0545; adversarial review of 2026-12-01, findings V3-F2 and V3-F3).

Three sentences of the page call the change log complete ("it holds every change, drawn or
not"; "the complete record the slide's CHANGE SUMMARY column draws from"; the summary box's
``+N more in the change log``). Under a DATE WINDOW none of them was true: the page's table, the
Excel export's "Change log" sheet and the box's ``+N more`` were all read from the window's part
of the comparison, so a task renamed and slipped 92 days outside the window was in no record the
page offered. And over CAPACITY the slide's box counted only the rows it could draw.

RE-AIMED (ADR-0612): the page is Marco's, and its change log is in the ▦ DATA drawer.

Everything here goes through the real routes — two uploads, the window form, the page, the
Excel export — and compares what an operator reads on one surface with what they read on the
next:

* the log on the page and the "Change log" sheet list EVERY change between the two lists,
  window or not, cell for cell the engine's ``change_log`` of the whole comparison;
* the page says so where the window makes the difference (how many of the log's entries are for
  items the window leaves off the slide), in the panel and in the workbook's Notes;
* the slide's ``+N more in the change log`` + the lines its box shows = that swimlane's entries
  in the Excel sheet — under a window and over capacity;
* over capacity the box, the per-swimlane table, the takeaway and the Excel summary state the
  same counts and the same worst slip, though that slip's row is one the slide left off.

Red-first (2026-12-01): against d15cd034's ``src`` every test here fails by value except the two
marked CONTROL (the log short by three entries of four; ``57`` where the table says ``75``; no
``+2 more``); against 6559b153 (the layout fixed, the surfaces not yet) the window tests still
fail by value and the capacity test passes. The mutation twins put each as-found reading back in
memory and go red BY NAME.
"""

from __future__ import annotations

import datetime as dt
import html
import io
import re
import zipfile
from typing import Any

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports.xlsx_read import read_xlsx
from schedule_forensics.web import lodestar_studio as studio
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.lodestar_desk import LodestarState
from web.marco_kit import marco_of
from web.onepager_twin import twin_xlsx
from web.test_onepager_surface_uid import _table as _named_table

TODAY = dt.date(2027, 4, 15)
HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
#: Swimlane Payload: one slip INSIDE 2027, one unchanged milestone, and two changed rows wholly
#: in 2028 — a rename that also slipped 92 days (more than anything on the windowed slide) and a
#: new row. Swimlane Bus lies wholly in 2028.
PRIOR: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Payload", 1, "Sensor fit", "3/1/2027", "4/1/2027", ""),
    ("Payload", 2, "Sensor test", "5/1/2027", "5/1/2027", ""),
    ("Payload", 4, "Late delivery", "2/1/2028", "3/1/2028", ""),
    ("Bus", 3, "Harness", "4/1/2028", "5/1/2028", ""),
)
CURRENT: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Payload", 1, "Sensor fit", "3/1/2027", "4/20/2027", ""),
    ("Payload", 2, "Sensor test", "5/1/2027", "5/1/2027", ""),
    ("Payload", 4, "Late delivery (renamed)", "2/1/2028", "6/1/2028", ""),
    ("Payload", 5, "Late addition", "7/1/2028", "7/1/2028", ""),
    ("Bus", 3, "Harness", "4/1/2028", "5/9/2028", ""),
)
#: What changed between the two lists — the whole record, in the current sheet's order.
LOG = [
    ("1", "Payload", "Sensor fit", "finish +19 cal d (4/1/27 to 4/20/27)"),
    (
        "4",
        "Payload",
        "Late delivery (renamed)",
        "renamed (was “Late delivery”); finish +92 cal d (3/1/28 to 6/1/28)",
    ),
    ("5", "Payload", "Late addition", "new"),
    ("3", "Bus", "Harness", "finish +8 cal d (5/1/28 to 5/9/28)"),
]
SCOPE = (
    "The date window does not narrow the change log: of its 4 entries, 3 are for items the "
    "window leaves off the slide."
)


@pytest.fixture
def session() -> SessionState:
    return SessionState()


@pytest.fixture
def state(session: SessionState) -> LodestarState:
    """What the two pages hold: Marco's session, found on Polaris²'s."""
    st = marco_of(session)
    st.onepager_today = TODAY
    return st


@pytest.fixture
def client(session: SessionState, state: LodestarState) -> TestClient:
    return TestClient(create_app(session))


def _load(client: TestClient, prior: tuple, current: tuple) -> None:
    for slot, rows, name in (("prior", prior, "March.xlsx"), ("current", current, "April.xlsx")):
        r = client.post(
            "/onepager-compare/upload",
            files={"file": (name, twin_xlsx(rows, omit_blank=True), "application/octet-stream")},
            data={"slot": slot},
            follow_redirects=False,
        )
        assert r.status_code == 303


def _window(client: TestClient, start: str = "2027-01-01", end: str = "2027-12-31") -> None:
    r = client.post(
        "/onepager-compare/window",
        data={"start": start, "end": end, "action": "apply"},
        follow_redirects=False,
    )
    assert r.status_code == 303


def _page(client: TestClient) -> str:
    return client.get("/onepager-compare").text


def _text(fragment: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def _table(page: str, name: str) -> list[list[str]]:
    """The body rows of the page's table named ``name``, as text."""
    return _named_table(page, name)[1]


def _log_caption(page: str) -> str:
    """What the page says of its change log, at the head of the table itself."""
    m = re.search(r"<table [^>]*id=lsChangeLog><caption>(.*?)</caption>", page)
    assert m, "no change log on the page"
    return _text(m.group(1))


def _state(client: TestClient) -> dict[str, Any]:
    """What the page's script paints from."""
    got = client.get("/onepager/api/state?page=compare")
    assert got.status_code == 200
    return dict(got.json())


def _layout(client: TestClient) -> dict[str, Any]:
    lay = _state(client)["layout"]
    assert lay, "no slide on the page"
    return dict(lay)


def _sheets(client: TestClient) -> dict[str, list[list[Any]]]:
    r = client.get("/export/xlsx/onepager-compare")
    assert r.status_code == 200
    return {name.split(" — ")[0]: rows for name, rows in read_xlsx(r.content).items()}


def _box(lay: dict[str, Any], lane: str) -> list[str]:
    return next(s["lines"] for s in lay["summaries"] if lay["lanes"][s["lane"]]["name"] == lane)


def _more(lines: list[str]) -> int:
    m = re.fullmatch(r"\+(\d+) more in the change log", lines[-1])
    return int(m.group(1)) if m else 0


def _page_log(page: str) -> list[tuple[str, ...]]:
    """The page's change log as ``(Unique ID, swimlane, item, change)``."""
    return [(r[0], r[1], r[2], r[4]) for r in _table(page, "Change log")]


def _sheet_log(sheets: dict[str, list[list[Any]]]) -> list[tuple[str, ...]]:
    return [(str(r[0]), r[1], r[2], r[4]) for r in sheets["Change log"][1:]]


# ── the guards (each is a named check the twins must turn red) ───────────────────────────────


def _the_page_log_is_whole(page: str) -> None:
    assert _page_log(page) == LOG, "the page's change log is not the whole record"


def _the_sheet_log_is_whole(sheets: dict[str, list[list[Any]]]) -> None:
    assert _sheet_log(sheets) == LOG, "the Excel change log is not the whole record"


def _more_agrees(client: TestClient, sheets: dict[str, list[list[Any]]]) -> None:
    lines = _box(_layout(client), "Payload")
    shown = [ln for ln in lines if ": finish " in ln or ln.endswith(": new")]
    in_log = sum(1 for r in sheets["Change log"][1:] if r[1] == "Payload")
    assert shown == ["Sensor fit: finish +19 cal d"] and in_log == 3
    assert _more(lines) + len(shown) == in_log, f"the box says +{_more(lines)} more"


# ── a date window ─────────────────────────────────────────────────────────────────────────────


def test_the_fixture_is_what_its_comment_says(client: TestClient, state: LodestarState) -> None:
    """CONTROL (green before and after): without a window the page's log is the whole record,
    the box needs no pointer, and nothing speaks of a window."""
    _load(client, PRIOR, CURRENT)
    page = _page(client)
    full = page_compare.onepager_compare_doc(state)
    assert full is not None
    assert [(e.uid, e.lane, e.name, e.text) for e in oc.change_log(full)] == LOG
    _the_page_log_is_whole(page)
    _the_sheet_log_is_whole(_sheets(client))
    lay = _layout(client)
    assert [ln["name"] for ln in lay["lanes"]] == ["Payload", "Bus"]
    assert all(_more(s["lines"]) == 0 for s in lay["summaries"])
    assert "does not narrow the change log" not in page


def test_under_a_date_window_the_page_lists_every_change(client: TestClient) -> None:
    _load(client, PRIOR, CURRENT)
    _window(client)
    page = _page(client)
    _the_page_log_is_whole(page)
    # what the window DOES narrow, as the page always said: the slide, DATA and the counts
    assert [r[1] for r in _table(page, "Compared rows")] == ["Sensor fit", "Sensor test"]
    summary = {r[0]: r for r in _table(page, "Per-swimlane summary")}
    assert set(summary) == {"Payload", "Total"} and summary["Payload"][1] == "1"
    assert "1 slipped, 0 pulled in, 1 unchanged, 0 new, 0 removed" in _text(page)
    assert "showing 2 of 5 item(s); 3 wholly outside it are left off the slide" in _text(page)


#: How the Date window notice ends on Compare, on both programs: it used to end "▦ DATA and the
#: Excel list:" — and LODESTAR's DATA drawer and the workbook now hold the whole change log.
#: RE-PINNED (lead note R-A197-1, LAW 1; LODESTAR 2.10.1, ADR-0584): it said that they are left off
#: "the PowerPoint" and "the Excel list" too, and every exported file holds them.
WINDOW_KEEPS = (
    "3 wholly outside it are left off the slide and the compared rows of ▦ DATA — the change log "
    "keeps every one that changed. An exported file still holds them, with their names and dates:"
)


def test_the_date_window_notice_says_the_change_log_keeps_what_the_window_leaves_off(
    client: TestClient,
) -> None:
    _load(client, PRIOR, CURRENT)
    _window(client)
    assert WINDOW_KEEPS in _text(_page(client))
    # a window that holds no item at all says the same of its five
    _window(client, "2030-01-01", "2030-12-31")
    assert WINDOW_KEEPS.replace("3 wholly", "5 wholly") in _text(_page(client))


def test_a_window_that_holds_no_item_still_shows_the_whole_change_log(client: TestClient) -> None:
    """Four items changed between the lists; a window on 2030 draws none of them. The page then
    had no change log at all — under rules that say "the whole log is the Change log table on
    the page" and a notice that says the change log keeps what the window leaves off."""
    _load(client, PRIOR, CURRENT)
    _window(client, "2030-01-01", "2030-12-31")
    page = _page(client)
    assert "No compared item of 5 falls inside the date window" in page
    assert _state(client)["layout"] is None  # no slide
    _the_page_log_is_whole(page)
    assert "of its 4 entries, 4 are for items the window leaves off the slide" in _log_caption(page)
    assert page_compare.NO_CHANGES not in page
    assert re.search(r'<a [^>]*href="/export/xlsx/onepager-compare"[^>]*download', page)
    _the_sheet_log_is_whole(_sheets(client))  # and the button it carries exports the same


def test_the_timeline_window_notice_names_no_change_log(client: TestClient) -> None:
    """A Timeline has no change log to keep anything. RE-PINNED with :data:`WINDOW_KEEPS` (was
    ``test_the_timeline_window_notice_is_the_sentence_it_was``)."""
    r = client.post(
        "/onepager/upload",
        files={"file": ("l.xlsx", twin_xlsx(CURRENT, omit_blank=True), "application/octet-stream")},
        follow_redirects=False,
    )
    assert r.status_code == 303
    r = client.post(
        "/onepager/window",
        data={"start": "2027-01-01", "end": "2027-12-31", "action": "apply"},
        follow_redirects=False,
    )
    assert r.status_code == 303
    said = _text(client.get("/onepager").text)
    assert "left off the slide and ▦ DATA. An exported file still holds them, with their" in said
    assert "change log keeps" not in said


def test_the_sentences_that_call_the_log_complete_are_true_under_a_window(
    client: TestClient, state: LodestarState
) -> None:
    _load(client, PRIOR, CURRENT)
    _window(client)
    page = _page(client)
    said = _text(page)
    assert "it holds every change, drawn or not" in said
    caption = _log_caption(page)
    assert "every compared item that is not plainly unchanged" in caption
    # ... and the page says what the window does not narrow, at the head of the log itself
    assert SCOPE in caption
    # the claim, executed: every compared item that is not plainly unchanged is in the table
    full = page_compare.onepager_compare_doc(state)
    assert full is not None
    changed = {r.name for r in full.rows if oc.row_changes(r)}
    assert changed == {r[2] for r in _table(page, "Change log")} and len(changed) == 4


def test_under_a_date_window_the_excel_change_log_is_the_whole_record(client: TestClient) -> None:
    _load(client, PRIOR, CURRENT)
    _window(client)
    sheets = _sheets(client)
    _the_sheet_log_is_whole(sheets)
    assert [r[1] for r in sheets["Compared items"][1:]] == ["Sensor fit", "Sensor test"]
    assert [r[0] for r in sheets["Per-swimlane summary"][1:]] == ["Payload", "Total"]
    notes = [r[0] for r in sheets["Notes"][1:]]
    assert SCOPE in notes
    head = next(n for n in notes if n.startswith("date window 2027-01-01 to 2027-12-31: 3 item"))
    assert "the Change log table is the whole comparison's and is not cut by the window" in head
    assert not any(n.endswith("left off the slide and this workbook") for n in notes)


def test_the_slides_plus_n_more_agrees_with_the_log_under_a_window(client: TestClient) -> None:
    _load(client, PRIOR, CURRENT)
    _window(client)
    _more_agrees(client, _sheets(client))
    lines = _box(_layout(client), "Payload")
    assert lines[-1] == "+2 more in the change log"
    assert lines[0].startswith("slipped 1 · unchanged 1")  # the counts stay the window's


def test_a_window_that_leaves_no_changed_item_off_says_nothing_more(client: TestClient) -> None:
    """CONTROL (green before and after): a window that holds every changed item has nothing to
    reconcile — no scope sentence, no pointer."""
    _load(client, PRIOR, CURRENT)
    _window(client, "2027-01-01", "2028-12-31")
    page = _page(client)
    _the_page_log_is_whole(page)
    assert "does not narrow the change log" not in page
    assert all(_more(s["lines"]) == 0 for s in _layout(client)["summaries"])


def test_mutation_a_log_read_from_the_windows_part_is_three_entries_short(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    def windows_part(st: Any) -> Any:
        return page_compare.onepager_compare_view(st)[0]

    # one patch per call site: the drawer's, then the workbook's
    monkeypatch.setattr(studio, "change_log_doc", windows_part)
    monkeypatch.setattr(actions, "change_log_doc", windows_part)
    _load(client, PRIOR, CURRENT)
    _window(client)
    page, sheets = _page(client), _sheets(client)
    assert _page_log(page) == LOG[:1] == _sheet_log(sheets)
    with pytest.raises(AssertionError, match="the page's change log is not the whole record"):
        _the_page_log_is_whole(page)
    with pytest.raises(AssertionError, match="the Excel change log is not the whole record"):
        _the_sheet_log_is_whole(sheets)


def test_mutation_a_slide_laid_out_without_the_whole_comparison_points_at_nothing(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    # RE-AIMED PER CALL SITE (LODESTAR 2.5, stage Pq): the page lays out the DECK, so the slide's
    # layout call is ``page_compare.build_compare_deck`` (``_onepager_compare_deck``) — a patch of
    # ``build_compare_layout`` no longer reaches the page and went inert
    real = page_compare.build_compare_deck

    def without_full(*a: Any, **kw: Any) -> Any:
        kw.pop("full")
        return real(*a, **kw)

    monkeypatch.setattr(page_compare, "build_compare_deck", without_full)
    _load(client, PRIOR, CURRENT)
    _window(client)
    with pytest.raises(AssertionError, match=r"the box says \+0 more"):
        _more_agrees(client, _sheets(client))


# ── rows left off at capacity ─────────────────────────────────────────────────────────────────

WORST = {"Guidance": "Flight software release", "Structures": "Primary structure delivery"}


def _capacity_pair() -> tuple[tuple, tuple]:
    """150 rows in two swimlanes, all slipped 7 days — the LAST two sheet rows 403."""
    lanes = ("Guidance", "Structures")
    cur: list[tuple[object, ...]] = [
        (lanes[i % 2], 5000 + i, f"Work package {i:03d}", "2/1/2027", "11/30/2027", "")
        for i in range(148)
    ]
    cur += [(ln, 9001 + k, WORST[ln], "2/1/2027", "12/30/2028", "") for k, ln in enumerate(lanes)]
    prior = [(r[0], r[1], r[2], "2/1/2027", "11/23/2027", "") for r in cur]
    return (HEAD, *prior), (HEAD, *cur)


def _pages(client: TestClient) -> dict[str, Any]:
    """Every slide of a deck of two or more, as the page's script pages through them."""
    state = _state(client)
    assert state["pages"], "one slide, no pages"
    return state


def _parts(pages: dict[str, Any], lane: str) -> list[list[str]]:
    """Every part's CHANGE SUMMARY box of swimlane ``lane``, over the pages — a later part's lane
    read bare by the deck's ``continued`` positions."""
    out = []
    for k, pg in enumerate(pages["pages"]):
        for s in pg["summaries"]:
            name = pg["lanes"][s["lane"]]["name"]
            if s["lane"] in pages["continued"][k] and name.endswith(" (continued)"):
                name = name[: -len(" (continued)")]
            if name == lane:
                out.append(s["lines"])
    return out


def test_over_capacity_every_surface_states_the_same_counts_and_the_same_worst_slip(
    client: TestClient,
) -> None:
    """RE-PINNED BY NAME (LODESTAR 2.5, stage Pq): the page lays out the DECK — nothing is left
    off for space (ruling 23) — so each worst slip is DRAWN on some page, and every part of a
    swimlane continued across slides carries a box with the same counts."""
    _load(client, *_capacity_pair())
    page = _page(client)
    lay, pages, sheets = _layout(client), _pages(client), _sheets(client)
    assert not lay["left_off"] and lay == pages["pages"][0] and len(pages["pages"]) >= 2
    drawn = [p["name"] for pg in pages["pages"] for p in pg["items"]]
    assert len(drawn) == 150
    table = {r[0]: r for r in _table(page, "Per-swimlane summary")}
    excel = {r[0]: r for r in sheets["Per-swimlane summary"][1:]}
    for lane, worst in WORST.items():
        assert drawn.count(worst) == 1  # the worst slip's row is drawn, once, on some page
        parts = _parts(pages, lane)
        assert len(parts) >= 2, (lane, len(parts))  # this list continues each swimlane
        # R-35: stage E decides the disclosure — each part's box counts its WHOLE swimlane (75)
        # and lists rows drawn on other slides (PLAN-R b.4 LP6); no sentence says so (below)
        for lines in parts:
            text = " ".join(lines)
            slipped = int(re.match(r"slipped (\d+)", lines[0]).group(1))  # type: ignore[union-attr]
            assert slipped == int(table[lane][1]) == int(excel[lane][1]) == 75
            # LODESTAR 2.6 (the operator's request of 2026-12-18): the worst slip IS its own line,
            # after "worst slip:", and the box names it ONCE (was "worst slip: X (+403 cal d)" AND
            # a line "X: finish +403 cal d" — the second assertion is inverted, not deleted)
            assert f"worst slip: {worst}: finish +403 cal d" in text
            assert text.count(worst) == 1, text[:160]
            # a box line may wrap (a part's narrower box): count the entries in the joined text
            shown = text.count(": finish +")
            in_log = sum(1 for r in sheets["Change log"][1:] if r[1] == lane)
            assert _more(lines) + shown == in_log == 75, (lane, _more(lines), shown)
        assert (table[lane][9], table[lane][10]) == (worst, "+403")
        assert (excel[lane][9], int(excel[lane][10])) == (worst, 403)
    assert "Worst slip: Flight software release +403 cal d" in _text(page)
    assert "150 slipped" in _text(page) and "150 slipped" in lay["subtitle"]
    # no left-off warning, so no sentence of it (R-35: stage E decides the disclosure)
    assert "left off the slide" not in page.lower() and oc.SUMMARY_COUNTS_ALL not in page
    # the EXPORT leaves no row off (LODESTAR 2.5, stage Px): the workbook's Notes carry no such
    # caveat (Pa's deck has no variant of it: every row is drawn, its box counts what it shows),
    # and say once how many slides the export's deck takes
    notes = [str(r[0]) for r in sheets["Notes"][1:]]
    assert not any(oc.SUMMARY_COUNTS_ALL in x or "left off" in x for x in notes), notes
    deck = client.get("/export/pptx/onepager-compare")
    assert deck.status_code == 200
    names = zipfile.ZipFile(io.BytesIO(deck.content)).namelist()
    k = sum(1 for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n))
    said = (
        f"This comparison needs {k} slides so that its labels stay readable (at least 5.0 pt): "
        "every compared row is drawn once."
    )
    assert k >= 2 and notes.count(said) == 1, (k, notes)
