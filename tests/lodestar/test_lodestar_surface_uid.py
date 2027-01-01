"""What LODESTAR 2.2's studio SAYS and LISTS since the Unique-ID column (ADR-0545).

The studio renders its sentences once, in Python (``web/lodestar_studio.py``), from the pieces
the two Polaris² pages share. This module pins what an operator reads there against the
behaviour it describes:

* **the tour, the column help and the teaching animation** show the template's SIX columns
  (A swimlane · B Unique ID · C task · D start · E finish · F complete) — and the animation's
  sixth column is INSIDE its sheet (at the old pitch it would have left it: an overflow of the
  very kind the operator asked to be rid of);
* **the DATA drawer** lists each task's Unique ID and, on Compare, the CHANGE LOG — cell for
  cell the engine's ``change_log`` — after the compared rows;
* **the notices**: how the two lists were matched; rows whose Unique ID repeats, apart from
  DUPLICATE NAME rows; the rows a full slide leaves off, in a warning of their own;
* **"PowerPoint is unverified"** is gone from the program and its README: the operator verified
  a PowerPoint re-save on 2026-10-02, and the copy says who and when;
* **the version** the program reports is 2.8.0 (2.7.0 until LODESTAR 2.8 build 3;
  2.6.0 until LODESTAR 2.7 build 2;
  2.5.0 until LODESTAR 2.6 build 1;
  2.4.0 until LODESTAR 2.5, ADR-0569 … ADR-0574;
  2.2.0 until ADR-0546 re-packed the archive,
  2.2.1 until ADR-0552 re-packed it again, 2.2.2 until ADR-0555 set each bar's dates at the bar;
  no 2.3 was ever released — the operator shelved that unit on 2026-12-03),
  and the README says what LODESTAR 2.1 does with a 2.2 export;
* **what LibreOffice does to a deck is said BY VERSION** (ADR-0546): "LibreOffice's export keeps
  the record and drops the alt text" was the measurement of the one version measured when it
  was written, 24.2, said as if it were LibreOffice; 26.2 keeps both. The sentence now names
  the versions — the two ``tests/reports/test_pptx_libreoffice_interop.py`` pins the behaviour
  to, READ from that module, so a re-measurement that moves a bound turns the sentence red —
  and it is the only thing either the studio or the README says of LibreOffice.

Red-first (2026-11-30): against the tree before this stage (2298d423) every test here fails —
by value where the studio said something else (five columns, the unverified sentence, 2.1.0, the
repeated id under "Duplicate names"), on a missing name where it said nothing at all; each
load-bearing check has a ``test_mutation_*`` twin that breaks the product in memory and goes
red BY NAME.

Red-first (2026-12-01, ADR-0546): against the studio and the README as LODESTAR 2.2.0 shipped
them (``main`` @ 88fd0cf8) six tests of this module fail and the other twenty pass. BY VALUE:
the assertion re-derived in place on the studio's sentence — and, with the studio alone
reworded, the one beside it on the README's; the census (it names all five places that say the
unversioned sentence; README alone once the studio is reworded); the 2.1 mutant's new assertion
(five places named for four); the README twin (no measured sentence there to replace: 0 for 1)
and the moved-measurement twin (no "26.2 kept it" in what the five places say). On a MISSING
NAME: the studio twin (``LIBREOFFICE_MEASURED`` does not exist to break).
"""

from __future__ import annotations

import datetime as dt
import html
import itertools
import re
from pathlib import Path
from typing import Any

import pytest

from reports import test_pptx_libreoffice_interop as interop
from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.web import lodestar_actions, lodestar_shell
from schedule_forensics.web import lodestar_studio as studio
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.lodestar_history import History
from web.onepager_twin import twin_xlsx

ROOT = Path(__file__).resolve().parents[2]
TODAY = dt.date(2027, 5, 1)
HEAD6 = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
#: The pair of ``tests/web/test_onepager_surface_uid.py``: a rename (2), a swimlane move (1), a
#: pull-in (3), a new row (4), a removed one (7), an id on two prior rows (5), a row with no id.
PRIOR6: tuple[tuple[object, ...], ...] = (
    HEAD6,
    ("Flight", 1, "Boots 1", "6/1/2027", "6/1/2027", ""),
    ("Flight", 2, "Boots 2", "3/28/2028", "3/28/2028", ""),
    ("Dallas", 3, "Lander Campaign", "4/20/2027", "7/15/2027", ""),
    ("Crew", 5, "MET Testing", "12/1/2026", "3/31/2027", ""),
    ("Crew", 5, "MET Again", "12/1/2026", "3/31/2027", ""),
    ("Crew", 7, "Readiness", "2/1/2027", "2/1/2027", ""),
)
CURRENT6: tuple[tuple[object, ...], ...] = (
    HEAD6,
    ("Crew", 5, "MET Testing", "12/1/2026", "4/30/2027", "Complete"),
    ("Flight", 2, "Boots Two", "5/15/2028", "5/15/2028", ""),
    ("Dallas", 1, "Boots 1", "6/27/2027", "6/27/2027", ""),
    ("Dallas", 3, "Lander Campaign", "4/20/2027", "6/20/2027", ""),
    ("Dallas", "", "No id here", "4/20/2027", "6/20/2027", ""),
    ("Dallas", 4, "CDR", "9/25/2027", "9/25/2027", ""),
)


def _five(rows: tuple[tuple[object, ...], ...]) -> tuple[tuple[object, ...], ...]:
    return tuple((r[0], *r[2:]) for r in rows)


def _book(rows: tuple[tuple[object, ...], ...]) -> bytes:
    return twin_xlsx(rows, omit_blank=True)


def _pair(prior: tuple = PRIOR6, current: tuple = CURRENT6) -> LodestarState:
    st = LodestarState()
    actions.load_compare(st, "prior", "prior.xlsx", _book(prior), max_bytes=10**7)
    actions.load_compare(st, "current", "current.xlsx", _book(current), max_bytes=10**7)
    return st


def _list(rows: tuple = CURRENT6, name: str = "list.xlsx") -> LodestarState:
    st = LodestarState()
    actions.load_list(st, name, _book(rows), max_bytes=10**7)
    return st


def _state(st: LodestarState, page: str) -> dict[str, Any]:
    return studio.studio_state(st, History(), page, TODAY, TODAY)


def _text(fragment: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", fragment))


def _tables(main: str) -> dict[str, tuple[list[str], list[list[str]]]]:
    """Every table of the DATA drawer, by the first words of its caption: ``(head, rows)``."""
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
        out[caption.split(" — ")[0]] = (head, rows)
    return out


def _notices(state: dict[str, Any]) -> dict[str, dict[str, Any]]:
    keys = [n["key"] for n in state["notices"]]
    assert len(keys) == len(set(keys)), keys
    return {n["key"]: n for n in state["notices"]}


# ── six columns: the tour, the help, the animation ────────────────────────────────────────────

SIX = "A swimlane · B Unique ID · C task · D start · E finish · F complete"


def test_the_tours_first_step_names_the_six_columns_of_the_template() -> None:
    target, title, body = studio.TOUR[0]
    assert (target, title) == ("drop", "Start with your list") and len(studio.TOUR) == 7
    assert SIX in body and "A list without that column is still read." in body
    assert "B item · C start" not in body
    # the script reads the very same step
    assert studio.studio_config(studio.MARCO)["tour"][0]["body"] == body
    # ... and it is the template the program itself hands out, column for column
    assert page_timeline.TEMPLATE_HEADER == HEAD6
    words = [w.split(" ", 1)[1] for w in SIX.split(" · ")]
    assert words == ["swimlane", "Unique ID", "task", "start", "finish", "complete"]
    for word, heading in zip(words, page_timeline.TEMPLATE_HEADER, strict=True):
        assert word.lower() in heading.lower(), (word, heading)


def test_the_empty_studio_explains_the_six_columns_and_offers_layouts_without_letters() -> None:
    main = _state(LodestarState(), "timeline")["regions"]["main"]
    assert "What the Excel list holds" in main
    assert "<b>B</b> the task's <b>Unique ID</b>" in main and "<b>F</b> complete" in main
    # PAGE RE-HOMED (LODESTAR 2.8, item 12): an empty Compare's two slots stay in the side panel
    # (required); the controls are read from the panel AND the menu bar. Was: ["rail"] alone
    regions = _state(LodestarState(), "compare")["regions"]
    rail = regions["rail"] + regions["bar"]
    options = re.findall(r'<option value="(auto|start-finish|date-status)"[^>]*>([^<]*)<', rail)
    assert len(options) == 6  # the two slots' layout choice
    for _value, label in options:
        assert not re.search(r"\b[A-F]\b", html.unescape(label)), label


def _sheet_boxes(svg: str) -> tuple[tuple[float, float], list[str], list[tuple[float, float]]]:
    """The animation's sheet: ``((x0, x1) of its rectangle, its column letters, every cell's
    (x0, x1))`` — the cells being every rect drawn before the slide's own rectangle."""
    sheet = re.search(r"<rect class=ls-l2s-sheet x=([\d.]+) y=\S+ width=([\d.]+)", svg)
    assert sheet
    x0 = float(sheet.group(1))
    letters = re.findall(r"<text class=ls-l2s-col [^>]*>(.)</text>", svg)
    left = svg[: svg.index("<rect class=ls-l2s-slide")]
    cells = [
        (float(x), float(x) + float(w))
        for x, w in re.findall(
            r'<rect class="?(?:ls-l2s-cell|ls-v\d)"? x="?([\d.]+)"? y="[\d.]+" width="?([\d.]+)"?',
            left,
        )
    ]
    return (x0, x0 + float(sheet.group(2))), letters, cells


def test_the_teaching_animation_shows_six_columns_inside_its_sheet() -> None:
    (x0, x1), letters, cells = _sheet_boxes(studio.list_to_slide())
    assert letters == list("ABCDEF")
    assert len(cells) == 6 * 6  # six rows of six cells
    assert all(x0 + 2 <= a < b <= x1 - 2 for a, b in cells), [c for c in cells if c[1] > x1 - 2]
    # the columns do not overlap one another
    row = sorted(set(cells))
    assert len(row) == 6 and all(a[1] < b[0] for a, b in itertools.pairwise(row)), row
    # the cell that flies to the slide starts on column C — the task's name
    fly = re.findall(r'<rect class="ls-l2s-fly ls-v\d" x=(\d+) ', studio.list_to_slide())
    assert set(fly) == {str(int(row[2][0]))} and len(fly) == 6


def test_mutation_a_sixth_column_at_the_old_pitch_leaves_the_sheet(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: six columns at LODESTAR 2.1's 22-px pitch — the recon's finding, as a failing
    measurement: the sixth column's cell ends outside the sheet's rectangle."""
    old = tuple((c, 12 + i * 22, 16 if i == 1 else 12) for i, c in enumerate("ABCDEF"))
    monkeypatch.setattr(studio, "_L2S_COLS", old)
    (_x0, x1), letters, cells = _sheet_boxes(studio.list_to_slide())
    assert letters == list("ABCDEF")
    outside = sorted({c for c in cells if c[1] > x1 - 2})
    assert outside == [(122.0, 134.0)] and x1 == 124.0


# ── the DATA drawer ───────────────────────────────────────────────────────────────────────────


def test_the_compare_drawer_lists_the_change_log_after_the_compared_rows() -> None:
    st = _pair()
    tables = _tables(_state(st, "compare")["regions"]["main"])
    assert list(tables) == ["Compared rows", "Change log"]
    doc = page_compare.onepager_compare_doc(st)
    assert doc is not None
    head, rows = tables["Change log"]
    # LODESTAR 2.6 (the operator's request of 2026-12-18): each entry ENDS with the file each side
    # of its task is in (was: the table ended at "Current row")
    assert head == [
        "Unique ID",
        "Swimlane",
        "Item",
        "Status",
        "Change",
        "Prior row",
        "Current row",
        "Prior schedule",
        "Current schedule",
    ]
    assert rows == [
        [
            e.uid or "—",
            e.lane,
            e.name,
            e.status,
            e.text,
            str(e.prior_row or "—"),
            str(e.current_row or "—"),
            "prior.xlsx" if e.status != "new" else "—",
            "current.xlsx" if e.status != "removed" else "—",
        ]
        for e in oc.change_log(doc)
    ]
    by_name = {r[2]: r[4] for r in rows}
    assert by_name["Boots Two"] == "renamed (was “Boots 2”); moved +48 cal d (3/28/28 to 5/15/28)"
    assert by_name["Boots 1"] == "swimlane was “Flight”; moved +26 cal d (6/1/27 to 6/27/27)"
    assert by_name["Readiness"] == "removed" and by_name["CDR"] == "new"
    # the compared rows carry each row's id and what a matched task was called / where it sat
    head, rows = tables["Compared rows"]
    # ... then (LODESTAR 2.6) the file each side is in, last
    assert head[-5:] == [
        "Unique ID",
        "Prior name",
        "Prior swimlane",
        "Prior schedule",
        "Current schedule",
    ]
    assert len(rows) == len(doc.rows)
    extra = {r[1]: r[-5:-2] for r in rows}
    assert extra["Boots Two"] == ["2", "Boots 2", "—"] and extra["Boots 1"] == ["1", "—", "Flight"]
    # the DATA button says what the drawer holds on this page
    main = _state(st, "compare")["regions"]["main"]
    assert 'aria-label="Data grid — the compared rows and the change log"' in main


def test_the_drawer_of_a_pair_without_the_column_is_the_tables_it_always_was() -> None:
    tables = _tables(_state(_pair(_five(PRIOR6), _five(CURRENT6)), "compare")["regions"]["main"])
    head, _rows = tables["Compared rows"]
    assert head == [
        "Swimlane",
        "Item",
        "Status",
        "Prior start",
        "Prior finish",
        "Current start",
        "Current finish",
        "Start Δ",
        "Finish Δ",
        "Prior row",
        "Current row",
        "Prior done",
        "Current done",
        # LODESTAR 2.6: the file each side is in, appended (the tables it always was, then these)
        "Prior schedule",
        "Current schedule",
    ]
    head, rows = tables["Change log"]
    assert head == [
        "Swimlane",
        "Item",
        "Status",
        "Change",
        "Prior row",
        "Current row",
        "Prior schedule",
        "Current schedule",
    ]
    assert any(r[:3] == ["Dallas", "Lander Campaign", "pulled in"] for r in rows)


def test_an_unchanged_pair_has_a_change_log_that_says_so() -> None:
    _head, rows = _tables(_state(_pair(PRIOR6, PRIOR6), "compare")["regions"]["main"])["Change log"]
    assert rows == [[page_compare.NO_CHANGES]]


def test_the_timeline_drawer_shows_the_unique_id_where_the_sheet_has_it() -> None:
    head, rows = _tables(_state(_list(), "timeline")["regions"]["main"])["Parsed rows"]
    # LODESTAR 2.6: then the file the task came from, last (was: the table ended at "Row")
    assert head == [
        "Swimlane",
        "Unique ID",
        "Item",
        "Type",
        "Start",
        "Finish",
        "Complete",
        "Row",
        "Schedule",
    ]
    assert [r[1] for r in rows] == ["5", "2", "1", "3", "—", "4"]
    head, rows = _tables(_state(_list(_five(CURRENT6)), "timeline")["regions"]["main"])[
        "Parsed rows"
    ]
    assert head == ["Swimlane", "Item", "Type", "Start", "Finish", "Complete", "Row", "Schedule"]
    assert [r[1] for r in rows][:2] == ["MET Testing", "Boots Two"]


def test_mutation_a_drawer_without_the_change_log_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    """MUTATION: the drawer as it was — the compared rows alone."""
    # Re-aimed on purpose (ADR-0545, review finding V3-F2, 2026-12-01): ``_change_log`` now takes
    # the whole comparison AND the date window's part of it (the log is never the window's —
    # tests/lodestar/test_lodestar_change_log_complete.py), so the one-argument stand-in raised
    # a TypeError instead of removing the table. The mutation is the one it was.
    monkeypatch.setattr(studio, "_change_log", lambda *_docs: "")
    tables = _tables(_state(_pair(), "compare")["regions"]["main"])
    assert list(tables) == ["Compared rows"]


# ── the notices ───────────────────────────────────────────────────────────────────────────────


def test_the_studio_says_how_the_lists_were_matched_in_each_mode() -> None:
    both = _notices(_state(_pair(), "compare"))["matching"]
    assert (both["status"], both["title"]) == ("info", "How the lists were matched")
    assert both["text"].startswith("By Unique ID: 3 of the 4 matched item(s)")
    one = _notices(_state(_pair(_five(PRIOR6), CURRENT6), "compare"))["matching"]
    assert one["text"].startswith("By swimlane and name: only the CURRENT list carries Unique IDs")
    neither = _notices(_state(_pair(_five(PRIOR6), _five(CURRENT6)), "compare"))["matching"]
    assert neither["text"].startswith("By swimlane and name: neither list has a Unique ID column")
    # the slots say which list carries the column
    # PAGE RE-HOMED (item 12): both slots loaded, their forms are in File ▸ Open (the bar's pane).
    # Was: ["regions"]["rail"]
    rail = _state(_pair(_five(PRIOR6), CURRENT6), "compare")["regions"]["bar"]
    info = [_text(x) for x in re.findall(r"<div class=ls-slot-info[^>]*>(.*?)</div>", rail)]
    assert info == [
        "Loaded prior.xlsx · 6 item(s) · no status column.",
        "Loaded current.xlsx · 6 item(s) · Unique IDs in column B · column F: 1 complete.",
    ]
    card = _state(_list(), "timeline")["regions"]["bar"]  # item 12: File ▸ Open. Was: ["rail"]
    assert "6 items · 3 swimlanes · Unique IDs in column B" in card


def test_a_repeated_unique_id_has_a_notice_of_its_own_not_the_duplicate_names() -> None:
    notices = _notices(_state(_pair(), "compare"))
    assert "dup" not in notices
    repeat = notices["uid-repeat"]
    assert repeat["status"] == "warn"
    assert repeat["title"] == "Repeated Unique IDs — matched by swimlane and name"
    assert repeat["items"] == [
        "prior.xlsx rows 5, 6: the Unique ID “5” is on 2 rows that are not the same row — it "
        "identifies none of them, so each is matched by its swimlane and name"
    ]
    # the claim the heading makes — "matched by swimlane and name" — is what happened to row 5
    doc = page_compare.onepager_compare_doc(_pair())
    assert doc is not None
    met = next(r for r in doc.rows if r.name == "MET Testing")
    assert met.matched and met.status == "slipped" and met.finish_delta_days == 30
    # a real DUPLICATE NAME pair keeps the old notice, and gets no repeated-id one
    head5 = HEAD6[:1] + HEAD6[2:]
    dup = _pair(
        (
            head5,
            ("F", "Review", "3/1/2027", "3/1/2027", ""),
            ("F", "Review", "6/1/2027", "6/1/2027", ""),
        ),
        (
            head5,
            ("F", "Review", "3/9/2027", "3/9/2027", ""),
            ("F", "Review", "6/20/2027", "6/20/2027", ""),
        ),
    )
    notices = _notices(_state(dup, "compare"))
    assert notices["dup"]["title"] == "Duplicate names — compared with nothing"
    assert "uid-repeat" not in notices


def test_mutation_unsplit_problems_put_the_repeated_id_under_duplicate_names(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: every problem treated as a duplicate name (as before this stage) — the
    repeated id lands under "compared with nothing", which the same test above forbids."""
    monkeypatch.setattr(studio, "split_problems", lambda problems: (tuple(problems), ()))
    notices = _notices(_state(_pair(), "compare"))
    assert "uid-repeat" not in notices
    assert notices["dup"]["title"] == "Duplicate names — compared with nothing"
    assert "the Unique ID “5”" in notices["dup"]["items"][0]


def _capacity_rows(n: int) -> tuple[tuple[object, ...], ...]:
    """``n`` activities in ONE swimlane that all overlap — each needs a row of its own, and 130
    of them are more rows than one slide holds at the smallest size."""
    start = dt.date(2027, 1, 4)
    out: list[tuple[object, ...]] = [HEAD6]
    for i in range(n):
        first = start + dt.timedelta(days=i % 3)
        last = first + dt.timedelta(days=60)
        out.append(
            ("Flight", 1000 + i, f"Row {i:03d}", f"{first:%m/%d/%Y}", f"{last:%m/%d/%Y}", "")
        )
    return tuple(out)


def _left_off_reads(state: dict[str, Any], total: int) -> list[str]:
    """What the studio's state says of a list past one slide, as faults: every page of the deck
    handed over, ``layout`` its page 1, each row once over the pages, none left off and no
    left-off notice anywhere."""
    out: list[str] = []
    pages = state["pages"] or [state["layout"]]
    if state["layout"] != pages[0]:
        out.append("layout is not page 1")
    gone = [g for lay in pages for g in lay["left_off"]]
    if gone:
        out.append(f"{len(gone)} rows left off")
    names = [p["name"] for lay in pages for p in lay["items"] if p["kind"] == "item"]
    if sorted(names) != [f"Row {i:03d}" for i in range(total)]:
        out.append(f"{len(names)} rows drawn of {total}")
    if "left-off" in _notices(state):
        out.append("a left-off notice")
    return out


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_list_past_one_slide_is_drawn_on_every_slide_and_nothing_is_left_off(page: str) -> None:
    """Re-pinned by stage Pb (G4; was ``test_rows_left_off_a_full_slide_are_a_warning_of_their_
    own``): "nothing is left off the studio's slide" (ruling 23). The 130 overlapping rows are
    drawn on K slides — every one, once — the state hands the studio every page, no notice says
    a row is left off, and the deck's sentence opens "Read with an assumption" (never an
    omission); the drawer still holds every row."""
    rows = _capacity_rows(130)
    st = _list(rows, "long.xlsx") if page == "timeline" else _pair(rows, rows)
    state = _state(st, page)
    k = len(state["pages"])
    assert k >= 2 and _left_off_reads(state, 130) == []
    assumed = _notices(state)["assumed"]["items"]
    what, every = (
        ("list", "every row of the list")
        if page == "timeline"
        else ("comparison", "every compared row")
    )
    assert assumed[0] == (
        f"This {what} needs {k} slides so that its labels stay readable (at least 5.0 pt): "
        f"{every} is drawn once."
    ), assumed
    assert not any("left off" in a for a in assumed), assumed
    assert all(
        lay["subtitle"].endswith(f" · slide {n} of {k}") for n, lay in enumerate(state["pages"], 1)
    )
    first = "Parsed rows" if page == "timeline" else "Compared rows"
    assert len(_tables(state["regions"]["main"])[first][1]) == 130
    # ... and a list that fits one slide is handed no pages at all
    small = _state(_list() if page == "timeline" else _pair(), page)
    assert small["pages"] is None and small["layout"]["left_off"] == []
    assert "left-off" not in _notices(small)


def test_mutation_the_studio_on_the_old_slide_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    """MUTATION (re-aimed by stage Pb): the studio handed H's ONE slide as a one-page deck — the
    same reads name it: 15 rows left off, 115 of 130 drawn."""
    from schedule_forensics.reports.onepager import Deck
    from schedule_forensics.web.onepager import onepager_layout

    def old(st: Any, today: dt.date, made: dt.date | None = None) -> Deck | None:
        lay = onepager_layout(st, today, made)
        return None if lay is None else Deck((lay,), (lay.row_h, lay.label_pt), ((),), ((),))

    monkeypatch.setattr(studio, "onepager_deck", old)
    state = _state(_list(_capacity_rows(130), "long.xlsx"), "timeline")
    assert _left_off_reads(state, 130) == ["15 rows left off", "115 rows drawn of 130"]


# ── the link picker ───────────────────────────────────────────────────────────────────────────

LONG_LANE = "INTEGRATED PROPULSION AND CRYOGENIC FLUID MANAGEMENT QUALIFICATION CAMPAIGN (STAGE 2)"
LONG_ITEM = "Integrated vehicle stack qualification test campaign, acoustic and thermal"


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_rails_link_picker_never_cuts_the_swimlanes_name(page: str) -> None:
    rows = (
        HEAD6,
        (LONG_LANE, 1, LONG_ITEM, "2/1/2027", "4/15/2027", ""),
        (LONG_LANE, 2, "Ship", "7/15/2027", "7/15/2027", ""),
    )
    st = _list(rows) if page == "timeline" else _pair(rows, rows)
    rail = _state(st, page)["regions"]["bar"]  # item 12: Edit ▸ Logic links. Was: ["rail"]
    options = [
        html.unescape(t) for t in re.findall(r'<option value="[0-9a-f]{16}"[^>]*>([^<]*)<', rail)
    ]
    assert len(options) == 4 and all(t.startswith(f"{LONG_LANE} · ") for t in options), options
    assert sum("…" in t for t in options) == 2  # the long ITEM is cut; the swimlane never


# ── the copy that was stale ───────────────────────────────────────────────────────────────────


def _lodestar_corpus() -> dict[str, str]:
    """Every sentence LODESTAR itself authors about restoring: both pages' regions (empty and
    loaded), the studio's config, and the README shipped beside the archive."""
    out = {"README": (ROOT / "marco" / "README.md").read_text(encoding="utf-8")}
    for page in ("timeline", "compare"):
        for name, st in (
            ("empty", LodestarState()),
            ("loaded", _pair() if page == "compare" else _list()),
        ):
            regions = _state(st, page)["regions"]
            # PAGE RE-HOMED (item 12): + the menu bar (the restore pane). Was: main + rail
            out[f"{page}/{name}"] = _text(regions["main"] + regions["rail"] + regions["bar"])
    out["config"] = str(studio.studio_config(studio.MARCO))
    return out


#: The four studio renders of the corpus — every one carries the restore section's fine print.
STUDIO_PAGES = ("timeline/empty", "timeline/loaded", "compare/empty", "compare/loaded")
#: The LibreOffice sentence as LODESTAR 2.2.0 shipped it (ADR-0545) — the studio's and the
#: README's — typed here so the mutants below can put each back where it stood.
STUDIO_2_2_0 = "LibreOffice's export keeps the record and drops the alt text"
README_2_2_0 = "LibreOffice's export was measured keeping the record and dropping the alt text"


def _libreoffice_said() -> str:
    """The one sentence LODESTAR says of LibreOffice (ADR-0546), built from the two versions
    whose export the interop module MEASURED — read from its pins at call time, never typed
    here: the day a re-measurement moves a bound, this sentence moves with it and the copy that
    still names the old version is red by the place it stands."""
    dropped, kept = (
        f"{major}.{minor}"
        for major, minor in (interop._ALT_TEXT_DROPPED_UP_TO, interop._ALT_TEXT_KEPT_FROM)
    )
    return (
        f"LibreOffice's export, measured in versions {dropped} and {kept}, kept the record in "
        f"both; {dropped} dropped the alt text and {kept} kept it"
    )


def _libreoffice_runs(text: str) -> list[str]:
    """Everything a text says of LibreOffice: each run from the word to the end of its
    sentence (a full stop that is not a version's decimal point), white space collapsed."""
    return re.findall(r"LibreOffice(?:[^.]|\.(?=\d))*", " ".join(text.split()))


def _libreoffice_strays(corpus: dict[str, str], said: str) -> dict[str, list[str]]:
    """Where LODESTAR says something of LibreOffice that is NOT the measured sentence —
    ``place -> what it says there`` — so a claim with no version on it is named, not counted."""
    out: dict[str, list[str]] = {}
    for where, text in corpus.items():
        strays = [run for run in _libreoffice_runs(text) if not run.startswith(said)]
        if strays:
            out[where] = strays
    return out


def test_no_lodestar_sentence_calls_powerpoint_unverified_any_more() -> None:
    """The operator verified it on their own machine, in real PowerPoint, on 2026-10-02 (the
    handoff and ADR-0544's addendum record it): an export re-saved by PowerPoint restores."""
    corpus = _lodestar_corpus()
    assert len(corpus) == 6
    for where, text in corpus.items():
        assert "unverified" not in text.lower(), where
    said = (
        "An export re-saved by PowerPoint restores "
        "(verified by the operator in PowerPoint, 2026-10-02)."
    )
    for where in ("timeline/empty", "timeline/loaded", "compare/empty", "compare/loaded"):
        assert said in corpus[where], where
    readme = " ".join(corpus["README"].split())
    assert (
        "re-saved by **PowerPoint** restores (verified by the operator in PowerPoint on 2026-10-02)"
        in readme
    )
    # what was measured of LibreOffice is still said, and said as measured.
    # RE-DERIVED 2026-12-01 (ADR-0546): these two read "LibreOffice's export keeps the record
    # and drops the alt text" / "was measured keeping the record and dropping the alt text" —
    # the measurement of 24.2, the one version measured then. CI's runner moved to 26.2, which
    # keeps both, so the sentence names the versions (the census below holds it to them).
    libreoffice = _libreoffice_said()
    assert f"({libreoffice})" in corpus["compare/empty"]
    assert f"— {libreoffice}." in readme


def test_mutation_the_stale_sentence_is_named_by_the_place_it_stands(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the restore section's fine print as LODESTAR 2.1 had it."""
    stale = lambda page, program: (  # noqa: E731
        "<section class=ls-sec><div class=ls-fine>LibreOffice's export drops the alt text; "
        "PowerPoint is unverified.</div></section>"
    )
    monkeypatch.setattr(studio, "_restore_section", stale)
    found = [w for w, text in _lodestar_corpus().items() if "unverified" in text.lower()]
    assert found == ["timeline/empty", "timeline/loaded", "compare/empty", "compare/loaded"]
    # ... and its LibreOffice clause is caught a second way since ADR-0546: it says what
    # LibreOffice does with no version on it, and the census names the same four places
    assert _libreoffice_strays(_lodestar_corpus(), _libreoffice_said()) == {
        where: ["LibreOffice's export drops the alt text; PowerPoint is unverified"]
        for where in STUDIO_PAGES
    }


def test_what_lodestar_says_of_libreoffice_is_the_measurement_and_names_its_versions() -> None:
    """ADR-0546 (ADR-0545's open item 18). What LibreOffice's export does to a LODESTAR deck is
    a MEASUREMENT of the versions measured — 24.2 kept the record and dropped the alt text, 26.2
    kept both (``tests/reports/test_pptx_libreoffice_interop.py``) — and LODESTAR 2.2.0 said
    the first as if it were LibreOffice. The studio's four renders and the README now carry ONE
    sentence, it names the two versions that module pins, and neither says anything else of
    LibreOffice: an unversioned claim is named by the place it stands."""
    corpus = _lodestar_corpus()
    said = _libreoffice_said()
    # the census is not vacuous: these five places speak of LibreOffice, once each ...
    spoken = {where: len(_libreoffice_runs(text)) for where, text in corpus.items()}
    assert {w: n for w, n in spoken.items() if n} == dict.fromkeys(("README", *STUDIO_PAGES), 1)
    # ... and what each says is the measured sentence, versions and all
    assert _libreoffice_strays(corpus, said) == {}
    # where it stands: after the condition it explains, in the studio and in the README
    for where in STUDIO_PAGES:
        assert f"or the alt text on its shapes ({said}). A PDF saved from" in corpus[where], where
    readme = " ".join(corpus["README"].split())
    assert f"or the alt text on its shapes — {said}. A slide rebuilt from alt text" in readme
    # one sentence, one home: the studio renders the program's own constant
    program = getattr(studio, "LIBREOFFICE_MEASURED", None)
    assert program == said
    # each version the PROGRAM names stands beside what the interop pin expects of that version
    # — by the pin's own rule, the one a LibreOffice run asserts by, not by this module's
    # reading of two constant names: the first is a version that drops, the second one that keeps
    claims = re.fullmatch(
        r"LibreOffice's export, measured in versions (\d+\.\d+) and (\d+\.\d+), kept the record "
        r"in both; (\d+\.\d+) dropped the alt text and (\d+\.\d+) kept it",
        program,
    )
    assert claims is not None, program
    first, second, dropper, keeper = (
        (int(major), int(minor)) for major, minor in (v.split(".") for v in claims.groups())
    )
    assert (first, second) == (dropper, keeper)
    assert interop._resave_keeps_alt_text(dropper) is False
    assert interop._resave_keeps_alt_text(keeper) is True
    # the sentence it replaces is nowhere LODESTAR speaks
    for where, text in corpus.items():
        flat = " ".join(text.split())
        assert STUDIO_2_2_0 not in flat and README_2_2_0 not in flat, where


def test_mutation_the_2_2_0_sentence_back_in_the_studio_is_named_on_its_four_pages(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the studio says what LODESTAR 2.2.0 said — the 24.2 measurement, unversioned."""
    monkeypatch.setattr(studio, "LIBREOFFICE_MEASURED", STUDIO_2_2_0)
    strays = _libreoffice_strays(_lodestar_corpus(), _libreoffice_said())
    assert strays == {where: [f"{STUDIO_2_2_0})"] for where in STUDIO_PAGES}


def test_mutation_the_2_2_0_sentence_back_in_the_readme_is_named_there() -> None:
    """MUTATION: the README says what LODESTAR 2.2.0's said (the file is not touched: its text
    is replaced in the corpus the census reads)."""
    corpus = _lodestar_corpus()
    said = _libreoffice_said()
    flat = " ".join(corpus["README"].split())
    assert flat.count(said) == 1
    corpus["README"] = flat.replace(said, README_2_2_0)
    assert _libreoffice_strays(corpus, said) == {"README": [README_2_2_0]}


def test_mutation_a_moved_measurement_names_every_place_the_old_version_is_still_said(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: a later session measures another LibreOffice and moves a bound of the interop
    pin (here: the alt text found kept from 25.8). The copy still says 26.2 — and all five
    places are named until the sentence is re-written, which is the link item 18 lacked."""
    monkeypatch.setattr(interop, "_ALT_TEXT_KEPT_FROM", (25, 8))
    said = _libreoffice_said()
    assert "measured in versions 24.2 and 25.8" in said and "26.2" not in said
    strays = _libreoffice_strays(_lodestar_corpus(), said)
    assert sorted(strays) == sorted(("README", *STUDIO_PAGES))
    assert all(len(runs) == 1 and "26.2 kept it" in runs[0] for runs in strays.values())


def test_the_program_is_2_4_0_and_its_readme_says_what_2_1_does_with_its_exports() -> None:
    # RE-DERIVED 2026-12-01 (ADR-0546; was 2.2.0, and the test's name said so): the archive's
    # bytes changed — the LibreOffice sentence — and two different files must not both answer
    # "LODESTAR 2.2.0" (the operator's ruling; every release that changed the archive moved it).
    # RE-DERIVED 2026-12-02 (ADR-0552; was 2.2.1): the bytes changed again — both readers' XML
    # guard moved into the parser — so the number moved again, by the same ruling.
    # RE-DERIVED 2026-12-03 (ADR-0555; was 2.2.2): LODESTAR 2.4 — a bar's dates stand at the bar,
    # so every slide and every export changed. 2.3 is skipped on purpose: that unit was built
    # on another branch and shelved by the operator (2026-12-03) without ever being released,
    # and a number that named two different programs would be the very thing this pin forbids.
    # RE-DERIVED 2026-12-18 (ADR-0569 … ADR-0574; was 2.4.0): LODESTAR 2.5 — it reads a schedule
    # (.mpp / MS Project XML), draws the data date at the file's status date, prints every sheet
    # marked, bounds what it reads and restores, and carries a compass icon: a different program.
    # was: assert lodestar_shell.VERSION == "2.4.0"
    # RE-DERIVED 2026-12-19 (LODESTAR 2.6 build 1; was 2.5.0): the CHANGE SUMMARY names each task
    # once, the CUI marking is 9 pt, the tables carry the file, the bright view is the default —
    # different exports, so a different number.
    # was: assert lodestar_shell.VERSION == "2.5.0"
    # RE-DERIVED 2026-12-20 (LODESTAR 2.7 build 2; was 2.6.0): the driving predecessors of each
    # slipped task, one Timeline from several schedules (record format 5), added fields in Excel
    # only — different exports and a new record format, so a different number.
    # was: assert lodestar_shell.VERSION == "2.6.0"
    # RE-DERIVED 2026-12-21 (LODESTAR 2.8 build 3; was 2.7.0): items added by hand, swimlane
    # colours the user chooses (record format 6), and the title bar's menus — a new page and a
    # new record format, so a different number.
    # was: assert lodestar_shell.VERSION == "2.7.0"
    # RE-DERIVED 2026-12-24 (LODESTAR 2.9, ADR-0582; was 2.8.1): swimlanes in finish order, a line
    # between them, split tasks drawn in pieces (record format 8) — every slide and a new record
    # format, so a different number.
    # was: assert lodestar_shell.VERSION == "2.8.1"
    # lead note: RE-DERIVED 2026-12-26 (LODESTAR 2.10, ADR-0583; was 2.9.0): up to three timeline
    # rows, the file's % complete in one look (record format 9), so a different number.
    # was: assert lodestar_shell.VERSION == "2.9.0"
    # RE-DERIVED 2026-12-28 (ADR-0597; was 2.10.1): the program is Marco — other file names, another
    # shortcut, the robot on the launch page — so a different number, and a first one of its own.
    # was: assert lodestar_shell.VERSION == "2.10.1"
    assert (lodestar_shell.NAME, lodestar_shell.VERSION) == ("Marco", "3.1.2")
    readme = " ".join((ROOT / "marco" / "README.md").read_text(encoding="utf-8").split())
    # was: assert "Version 2.4.0." in readme
    # was: assert "Version 2.5.0." in readme
    # was: assert "Version 2.6.0." in readme
    # was: assert "Version 2.7.0." in readme
    # was: assert "Version 2.8.1." in readme
    # was: assert "Version 2.9.0." in readme
    # was: assert "Version 2.10.1." in readme
    assert "Version 3.1.2." in readme
    assert all(old not in readme for old in ("2.2.2", "2.2.1", "2.2.0", "2.1.0"))
    # the note the data stage asked for: what a 2.1 program does with a 2.2 export
    assert "**Opening a 2.2 export in LODESTAR 2.1.**" in readme
    assert "2.1 opens a 2.2 Excel export of a Unique-ID list as an **empty slide**" in readme
    assert "the record is format 2; this program reads format 1" in readme
    # the matching rule, and the column table's six rows
    assert "matched by its **Unique ID** — whatever row it sits on" in readme
    table = re.findall(
        r"^\| \*\*([A-F])\*\* \|", (ROOT / "marco" / "README.md").read_text("utf-8"), re.M
    )
    assert table == list("ABCDEF")


def test_the_readmes_claim_about_a_record_without_the_column_is_what_is_written() -> None:
    """README: "A slide whose lists have no Unique ID column is recorded exactly as 2.1 recorded
    it" — the record's format is 1 for such a slide and 2 only when a list carries the column."""
    from schedule_forensics.reports import session_payload as sp

    readme = " ".join((ROOT / "marco" / "README.md").read_text(encoding="utf-8").split())
    assert (
        "A slide whose lists have no Unique ID column is recorded exactly as 2.1 recorded it, "
        "and 2.1 restores it." in readme
    )
    legacy, with_ids = _list(_five(CURRENT6)), _list()
    assert sp.record_format([legacy.onepager]) == 1
    assert sp.record_format([with_ids.onepager]) == 2
    # MOVED BY NAME (LODESTAR 2.5, stage B4, CONTRACT G24): FORMATS was (1, 2); a schedule's
    # record is format 4. The README sentence read above stays true and is left as it is: the
    # README's words about format 4 are stage F's
    # MOVED BY NAME again (LODESTAR 2.7, build 2, item 9): a Timeline of several schedules is
    # format 5, written only for two schedules or more
    # MOVED BY NAME again (LODESTAR 2.8, build 3, item 11): WAS ``(1, 2, 4, 5)``; an extended
    # record (swimlane colours) is format 6, written only when used
    # MOVED BY NAME again (LODESTAR 2.8.1, format 7): WAS ``(1, 2, 4, 5, 6)``; a record
    # with a swimlane background or Compare's "Pushed by / Why" is format 7, written only when used
    # lead note: WAS ``(1, 2, 4, 5, 6, 7)``; since LODESTAR 2.9 a schedule's record whose tasks say
    # where work stopped is format 8, written only when one does
    # lead note: WAS ``(1, 2, 4, 5, 6, 7, 8)``; since LODESTAR 2.10 a slide whose timeline rows were
    # chosen is format 9, written only when they were
    assert sp.FORMATS == (1, 2, 4, 5, 6, 7, 8, 9)


def test_the_example_pair_is_matched_by_unique_id_and_the_studio_says_so() -> None:
    """The first thing a newcomer sees on Compare: the example pair, matched by Unique ID."""
    st = LodestarState()
    history = History()
    out = lodestar_actions.perform(st, history, "example", {"page": "compare"}, max_bytes=10**7)
    assert out.label is not None
    state = studio.studio_state(st, history, "compare", TODAY, TODAY)
    matching = _notices(state)["matching"]
    assert matching["text"].startswith("By Unique ID: 5 of the 5 matched item(s)")
    assert "Items are matched by Unique ID" in state["sub"]
    _head, rows = _tables(state["regions"]["main"])["Change log"]
    assert sorted(r[2] for r in rows) == [
        "Boots 1",
        "CDR",
        "Crew Readiness Review",
        "MET Testing",
        "Uncrewed Lander Campaign",
    ]
