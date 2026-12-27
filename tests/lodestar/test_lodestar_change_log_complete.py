"""LODESTAR's change log is the complete record under a date window too (ADR-0545; adversarial
review of 2026-12-01, finding V3-F2).

The studio's DATA drawer lists the CHANGE LOG after the compared rows, and its Excel export
carries it as a sheet. Both read the comparison the date window had already narrowed: a task
renamed and slipped 92 days outside the window was in neither, and with a window that held no
item at all the drawer said "No item changed between the two lists." of two lists in which four
items had. The log is read from the WHOLE comparison; the compared rows above it stay the
window's, and the log's caption says what the window keeps off the slide.

Red-first (2026-12-01, against d15cd034's ``src``): every test here fails by value except the
one marked CONTROL — one entry where the lists hold four; the false "No item changed" sentence.
The mutation twin puts the window's part back in memory and goes red BY NAME.
"""

from __future__ import annotations

import datetime as dt
import html
import re
from typing import Any

import pytest

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.reports.xlsx_read import read_xlsx
from schedule_forensics.web import lodestar_studio as studio
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.lodestar_history import History
from web.onepager_twin import twin_xlsx

TODAY = dt.date(2027, 4, 15)
HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
#: The pair of ``tests/web/test_onepager_change_log_complete.py``: swimlane Payload has one slip
#: inside 2027 and two changed rows wholly in 2028 (a rename that slipped 92 days, a new row);
#: swimlane Bus lies wholly in 2028.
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


def _pair(window: tuple[str, str] | None = ("2027-01-01", "2027-12-31")) -> LodestarState:
    st = LodestarState()
    for slot, rows, name in (("prior", PRIOR, "March.xlsx"), ("current", CURRENT, "April.xlsx")):
        actions.load_compare(st, slot, name, twin_xlsx(rows, omit_blank=True), max_bytes=10**7)
    if window is not None:
        actions.set_compare_window(st, window[0], window[1], "apply")
        assert st.onepager_compare_window is not None
    return st


def _text(fragment: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def _main(st: LodestarState) -> str:
    main: str = studio.studio_state(st, History(), "compare", TODAY, TODAY)["regions"]["main"]
    return main


def _drawer_tables(main: str) -> dict[str, tuple[str, list[list[str]]]]:
    """Every table of the DATA drawer by the first words of its caption: ``(caption, rows)``."""
    start = main.index("id=lsData")
    drawer = main[start : main.index("</table></div>", start) + len("</table></div>")]
    out = {}
    for table in re.findall(r"<table[^>]*>.*?</table>", drawer, re.S):
        caption = _text(re.search(r"<caption>(.*?)</caption>", table, re.S).group(1))  # type: ignore[union-attr]
        rows = [
            [_text(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
            for row in re.findall(r"<tr[^>]*>(.*?)</tr>", table.split("<tbody>")[1], re.S)
        ]
        out[caption.split(" — ")[0]] = (caption, rows)
    return out


def _drawer_log(main: str) -> list[tuple[str, ...]]:
    return [(r[0], r[1], r[2], r[4]) for r in _drawer_tables(main)["Change log"][1]]


def _the_drawer_log_is_whole(main: str) -> None:
    assert _drawer_log(main) == LOG, "the drawer's change log is not the whole record"


def _sheet_log(st: LodestarState) -> list[tuple[str, ...]]:
    ts = actions.compare_workbook(st, TODAY)
    assert not isinstance(ts, str)
    sheets = {k.split(" — ")[0]: v for k, v in read_xlsx(render_xlsx(ts)).items()}
    return [(str(r[0]), r[1], r[2], r[4]) for r in sheets["Change log"][1:]]


def test_control_without_a_window_the_drawer_lists_the_whole_log() -> None:
    """CONTROL (green before and after)."""
    st = _pair(window=None)
    main = _main(st)
    _the_drawer_log_is_whole(main)
    full = page_compare.onepager_compare_doc(st)
    assert full is not None
    assert [(e.uid, e.lane, e.name, e.text) for e in oc.change_log(full)] == LOG
    assert "does not narrow the change log" not in main


def test_under_a_date_window_the_drawer_lists_every_change() -> None:
    main = _main(_pair())
    _the_drawer_log_is_whole(main)
    tables = _drawer_tables(main)
    # the compared rows above it stay the window's, as the Date window notice says
    assert [r[1] for r in tables["Compared rows"][1]] == ["Sensor fit", "Sensor test"]
    assert SCOPE in tables["Change log"][0]
    assert "showing 2 of 5 item(s); 3 wholly outside it are left off the slide" in _text(main)
    # ... and the notice no longer says ▦ DATA leaves them off: the drawer's change log has them
    # (re-pinned, lead note R-A197-1, LAW 1; LODESTAR 2.10.1: nor that an exported file does)
    assert (
        "3 wholly outside it are left off the slide and the compared rows of ▦ DATA — the change "
        "log keeps every one that changed. An exported file still holds them, with their names and "
        "dates:"
    ) in _text(main)


def test_under_a_date_window_the_studios_excel_change_log_is_the_whole_record() -> None:
    assert _sheet_log(_pair()) == LOG


def test_a_window_that_holds_no_item_does_not_say_nothing_changed() -> None:
    """Four items changed between the lists; a window on 2030 shows none of them. The drawer
    said "No item changed between the two lists." — it lists the four."""
    st = _pair(window=("2030-01-01", "2030-12-31"))
    assert studio.studio_state(st, History(), "compare", TODAY, TODAY)["kind"] == "window"
    main = _main(st)
    assert "No compared item of 5 falls inside the date window" in _text(main)
    assert page_compare.NO_CHANGES not in _text(main)
    assert "of its 4 entries, 4 are for items the window leaves off the slide" in _text(main)
    _the_drawer_log_is_whole(main)
    assert _sheet_log(st) == LOG


def test_the_slides_plus_n_more_agrees_with_the_drawers_log() -> None:
    st = _pair()
    lay: Any = studio.studio_state(st, History(), "compare", TODAY, TODAY)["layout"]
    lines = next(
        s["lines"] for s in lay["summaries"] if lay["lanes"][s["lane"]]["name"] == "Payload"
    )
    in_log = sum(1 for row in _drawer_log(_main(st)) if row[1] == "Payload")
    assert lines[-1] == "+2 more in the change log" and in_log == 3
    assert [ln for ln in lines if ": finish " in ln] == ["Sensor fit: finish +19 cal d"]


def test_mutation_a_drawer_fed_the_windows_part_is_three_entries_short(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(studio, "change_log_doc", lambda st: studio.onepager_compare_view(st)[0])
    main = _main(_pair())
    assert _drawer_log(main) == LOG[:1]
    with pytest.raises(AssertionError, match="the drawer's change log is not the whole record"):
        _the_drawer_log_is_whole(main)
