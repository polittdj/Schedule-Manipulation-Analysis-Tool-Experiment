"""LODESTAR 2.7, build 2, debt B — the page names a list's rows whose year is before 1000.

A year before 1000 is LEGAL in a list (ADR-0570: a slide draws 0002-01-01 … 9998-12-31, and a list
of early years is real data — ``test_lodestar_scrub_years_browser.py`` drives one), so it is drawn
as written, never refused. Since 2.7 a year token of four digits is read as written in every
spelling (``3/1/0026`` is the year 26, as ``0026-03-01`` always was), so the page — and only the
page — names each such row under "Years before 1000", by row, swimlane, name and dates, using the
typed data date's bound (``onepager_actions.TYPED_YEAR_FROM``). No export, record or document
gains a word of it.

Seen red first on the tree before debt B (``abc21c37``): no such notice, and ``3/1/0026`` read as
2026-03-01.
"""

from __future__ import annotations

import datetime as dt
import html
import re

from schedule_page import Server
from test_lodestar_stopped_tasks import _members

from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web.onepager_actions import TYPED_YEAR_FROM
from web.onepager_twin import twin_xlsx

HEAD = ("Swimlane Name", "Task", "Start", "Finish", "Complete")
#: rows of the year 26 in three spellings, and one of 0999 (a milestone)
EARLY = [
    HEAD,
    ("Lane A", "Slash four digits", "3/1/0026", "3/31/0026", ""),
    ("Lane A", "ISO", "0026-04-01", "0026-04-30", ""),
    ("Lane B", "Spelled", "Mar 1, 0026", "Mar 20, 0026", ""),
]
#: the same list in the 20th and 21st centuries: two-digit years either side of the pivot
LATE = [
    HEAD,
    ("Lane A", "Seventy-five", "3/1/75", "3/31/75", ""),
    ("Lane A", "Twenty-six", "3/1/26", "3/31/26", ""),
]


def _notice(markup: str) -> str:
    found = re.search(
        r'<div class="aismat-caveat[^"]*" role=alert data-notice="early-year">.*?</ul>',
        markup,
        re.S,
    )
    return html.unescape(found.group(0)) if found else ""


def test_the_bound_is_the_typed_data_dates() -> None:
    assert TYPED_YEAR_FROM == 1000


def test_a_list_of_the_year_26_is_drawn_in_it_and_each_row_is_named_on_the_page_only() -> None:
    """``3/1/0026`` reads as the year 26 (it read 2026 before 2.7), like the ISO and the spelled
    cells; the page names the three rows and says why; no export carries a word of the notice."""
    s = Server.start()
    try:
        s.drop("early.xlsx", twin_xlsx(EARLY))
        doc = s.state.onepager
        assert doc is not None
        assert [(it.name, it.start.year, it.finish.year) for it in doc.items] == [
            ("Slash four digits", 26, 26),
            ("ISO", 26, 26),
            ("Spelled", 26, 26),
        ]
        notice = _notice(s.page("timeline").text)
        assert "YEARS BEFORE 1000" in notice, notice
        assert "3 rows carry a date in a year before 1000." in notice, notice
        assert re.findall(r"<li>(.*?)</li>", notice, re.S) == [
            "row 2 (Lane A · Slash four digits): 0026-03-01 to 0026-03-31",
            "row 3 (Lane A · ISO): 0026-04-01 to 0026-04-30",
            "row 4 (Lane B · Spelled): 0026-03-01 to 0026-03-20",
        ]
        for fmt in ("pptx", "pdf", "xlsx"):
            text = _members(s.export(fmt, "timeline"))
            assert b"Slash four digits" in text, fmt  # the grep sees the list's words
            assert b"before 1000" not in text and b"Years before" not in text, fmt
        assert not [n for n in doc.notes if "1000" in n]
    finally:
        s.close()


def test_two_digit_years_pivot_at_1969_and_no_row_is_named() -> None:
    """``3/1/75`` is 1975 (it read 2075 before 2.7) and ``3/1/26`` 2026: neither is before 1000,
    so the page has no such notice."""
    s = Server.start()
    try:
        s.drop("late.xlsx", twin_xlsx(LATE))
        doc = s.state.onepager
        assert doc is not None
        assert [it.start.year for it in doc.items] == [1975, 2026]
        assert _notice(s.page("timeline").text) == ""
    finally:
        s.close()


def test_compare_names_each_sides_rows_by_its_slot() -> None:
    """On Compare each side's early rows are named with the slot they are in."""
    s = Server.start()
    try:
        s.drop("March.xlsx", twin_xlsx(EARLY), "prior")
        s.drop("April.xlsx", twin_xlsx(EARLY[:2]), "current")
        notice = _notice(s.page("compare").text)
        named = re.findall(r"<li>(.*?)</li>", notice, re.S)
        assert [n.split(" (")[0] for n in named] == [
            "PRIOR: row 2",
            "PRIOR: row 3",
            "PRIOR: row 4",
            "CURRENT: row 2",
        ]
        assert "4 rows carry" in notice
    finally:
        s.close()


def test_the_typed_data_dates_year_rule_sees_the_list_as_read() -> None:
    """Build 1's F1 rule beside debt B: a TYPED data date in a year before 1000 is refused unless
    a loaded document holds such a year (``holds_early_year``). A list typed ``3/1/0026`` read
    as 2026 until 2.7, so it held no early year and a typed ``3/1/0026`` (also 2026 then) was
    taken as 2026; now the list holds the year 26 — so the same typed date is taken as the year
    26 — while beside a list of 2026 it is refused by name, the date in force kept."""
    for rows, early in ((EARLY, True), (LATE, False)):
        s = Server.start()
        try:
            s.drop("list.xlsx", twin_xlsx(rows))
            assert actions.holds_early_year(s.state) is early
            actions.set_today(s.state, "onepager", "3/1/0026", "set")
            if early:
                assert s.state.onepager_today == dt.date(26, 3, 1), s.state.onepager_msg
            else:
                assert s.state.onepager_today is None
                assert s.state.onepager_msg == (
                    "Data date not applied — 0026-03-01 has a year before 1000: type the year "
                    "with four digits (1000 or later)."
                )
        finally:
            s.close()
