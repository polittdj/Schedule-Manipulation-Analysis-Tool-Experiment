"""The CHOSEN timeline rows as the layout sets them (LODESTAR 2.10; lead A195's rulings R-A195-1 to
-15), judged by a second calendar that walks day by day (``timescale_oracle``), by tables typed by
hand, and on every deck of the population (``test_onepager_deck`` builds those once and hands each
to ``timescale_population``).

* What each row says, where it stands, in which form and size, and what is left out.
* Nothing else of a slide moves: no bar, no swimlane, no size.
* A slide of 9,997 years is answered at once: no band of a unit that cannot fit is ever listed.
* What the notes promise is true: a slide as long as they say has room, whatever day it starts.
"""

from __future__ import annotations

import datetime as dt
import random
from collections.abc import Iterator
from dataclasses import replace
from functools import cache
from itertools import combinations
from typing import Any

import pytest

from reports import page_space_oracle as oracle
from reports import timescale_oracle as cal
from reports import timescale_population as tp
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import onepager_tiers as ot

D = dt.date
choice = tp.choice


@cache
def _base() -> Any:
    items = [
        op.OnePagerItem("Ops", "Kickoff", D(2027, 1, 4), D(2027, 1, 4), 2),
        op.OnePagerItem("Ops", "Work", D(2027, 5, 1), D(2027, 8, 1), 3),
    ]
    return op.build_layout(items, D(2027, 7, 2), "T")


def page(t0: D, last: D, *, today: D | None = None, x0: float = 112.0, x1: float = 944.0) -> Any:
    """A finished page whose axis runs from ``t0`` to the end of ``last``."""
    t1 = last + cal.DAY
    at = None if today is None else x0 + (today - t0).days / (t1 - t0).days * (x1 - x0)
    gaps = [(48.0, 60.0), (100.0, 110.0)]  # the usual year row's, which must go, and an item's
    span = {"t0": t0.isoformat(), "t1": t1.isoformat(), "x0": x0, "x1": x1, "today_x": at}
    return replace(
        _base(), **span, notes=["A note of its own."], today_gaps=gaps if at is not None else []
    )


def drawn(lay: Any, chosen: ot.Timescale) -> Any:
    (out,) = ot.timescaled((lay,), chosen)
    assert tp.page_problems(lay, out, chosen) == []
    return out


def said(lay: Any) -> list[list[str]]:
    return [[b.label for b in t.bands] for t in lay.tiers]


# ── typed by hand ─────────────────────────────────────────────────────────────────────────────

#: ``(first day, last day, the choice, what each row says)``. Typed from a wall calendar and the
#: lead's rulings, before the rows were built.
TABLE: dict[str, tuple[D, D, ot.Timescale, list[list[str]]]] = {
    "one fiscal year": (
        D(2026, 10, 1),
        D(2027, 9, 30),
        choice("years:long quarters:short months:short", True),
        [
            ["FY2027"],
            ["Q1", "Q2", "Q3", "Q4"],
            [x[:3] for x in (*cal.MONTHS[9:], *cal.MONTHS[:9])],
        ],
    ),
    "the same year, calendar": (
        D(2026, 10, 1),
        D(2027, 9, 30),
        choice("years:long quarters:long", False),
        [["2026", "2027"], ["Qtr 4", "Qtr 1", "Qtr 2", "Qtr 3"]],
    ),
    "a half year on top says its year": (
        D(2026, 10, 1),
        D(2027, 12, 31),
        choice("halves:long months:letter", True),
        [["1st Half FY2027", "2nd Half FY2027", "1st Half FY2028"], list("ONDJFMAMJJASOND")],
    ),
    "leap February by weeks and days": (
        D(2028, 2, 25),
        D(2028, 3, 5),
        choice("months:long weeks:long days:short"),
        [
            ["February 2028", "March 2028"],
            ["", "Feb 27", "Mar 5"],
            ["25", "26", "27", "28", "29", "1", "2", "3", "4", "5"],
        ],
    ),
    "days with no months row": (
        D(2027, 1, 3),
        D(2027, 1, 9),
        choice("weeks:short days:long"),
        [
            ["1/3/27"],
            ["", "Mon 1/4", "Tue 1/5", "Wed 1/6", "Thu 1/7", "Fri 1/8", "Sat 1/9"],
        ],
    ),
    "a year that two digits would not name": (
        D(2068, 7, 1),
        D(2069, 6, 30),
        choice("years:short quarters:short", True),
        [["FY2068", "FY2069"], ["Q4", "Q1", "Q2", "Q3"]],
    ),
    "the year 26": (
        D(26, 1, 1),
        D(26, 6, 30),
        choice("months:short"),
        [["Jan 0026", "Feb 0026", "Mar 0026", "Apr 0026", "May 0026", "Jun 0026"]],
    ),
    "one letter cannot carry a year": (
        D(2027, 1, 1),
        D(2027, 3, 31),
        choice("months:letter"),
        [["Jan '27", "Feb '27", "Mar '27"]],
    ),
}


@pytest.mark.parametrize("name", TABLE)
def test_what_each_row_says_is_the_table(name: str) -> None:
    first, last, chosen, want = TABLE[name]
    assert said(drawn(page(first, last), chosen)) == want


def test_a_quarter_under_a_year_with_no_room_for_its_name_is_blank() -> None:
    """The slide of the plan's attack: December 2017 to May 2029. FY2017 is not on it; FY2018's
    first quarter is one month wide. Cut to September 2017, FY2017 is a sliver, and its Q4 would
    be a bare one."""
    chosen = choice("years:long quarters:short", True)
    lay = drawn(page(D(2017, 7, 1), D(2029, 5, 31)), chosen)
    years, quarters = said(lay)
    assert years[:3] == ["", "FY2018", "FY2019"] and quarters[:5] == ["", "Q1", "Q2", "Q3", "Q4"]
    named = drawn(page(D(2017, 1, 1), D(2027, 5, 31)), chosen)
    assert said(named)[0][0] == "FY2017" and said(named)[1][:3] == ["Q2", "Q3", "Q4"]


def test_the_data_date_takes_no_years_name() -> None:
    """The marker on FY2025's middle, where neither side has room for ``FY2025``: every year is
    written ``FY25`` (R-A195, Design rule 5), and the name stands beside the marker. In a band
    with room the long name moves aside."""
    chosen = choice("years:long quarters:short", True)
    first, last = D(2017, 12, 1), D(2029, 5, 31)
    calm = drawn(page(first, last), chosen)
    assert calm.tiers[0].form == "long"
    tight = drawn(page(first, last, today=D(2025, 4, 1), x0=214.0), chosen)
    assert tight.tiers[0].form == "short" and "FY25" in said(tight)[0]
    assert all(said(tight)[0])
    wide = drawn(page(D(2024, 10, 1), D(2026, 9, 30), today=D(2025, 4, 2)), chosen)
    assert said(wide)[0] == ["FY2025", "FY2026"]
    label = wide.tiers[0].bands[0]
    assert abs(label.label_x - wide.today_x) == pytest.approx(label.label_w / 2 + 5.0)


def test_the_data_date_line_is_broken_at_the_labels_it_crosses_and_its_body_gaps_are_kept() -> None:
    lay = page(D(2027, 1, 15), D(2027, 3, 20), today=D(2027, 2, 3))
    out = drawn(lay, choice("months:long weeks:long days:short"))
    assert out.today_gaps[-1] == (100.0, 110.0)
    # the 3rd's own label stands on the line; the week's is "Jan 31", to its right
    assert (64.0, 72.0) in out.today_gaps


# ── the strip ─────────────────────────────────────────────────────────────────────────────────


def test_one_row_two_rows_and_three_share_the_usual_strip() -> None:
    """R-A195-1, typed: each row's top, foot, page size, export size and weight; the first row's
    top is where the data-date marker stands, the last row's where CHANGE SUMMARY does."""
    lay = page(D(2026, 10, 1), D(2028, 9, 30))
    want = {
        "years:long": [(60, 72, 7.0, 8.0, True)],
        "years:long halves:short": [(48, 60, 7.0, 8.0, True), (60, 72, 6.5, 6.5, False)],
        "years:long halves:short months:short": [
            (48, 56, 6.0, 6.0, True),
            (56, 64, 6.0, 6.0, False),
            (64, 72, 6.0, 6.0, False),
        ],
    }
    for rows, places in want.items():
        out = drawn(lay, choice(rows, True))
        assert [(t.y0, t.y1, t.pt, t.export_pt, t.bold) for t in out.tiers] == places
        assert (out.year_y0, out.year_y1, out.mon_y1) == (places[0][0], places[-1][0], 72.0)
        assert [t.base for t in out.tiers] == [
            pytest.approx((a + b) / 2 + 0.35 * pt) for a, b, pt, _e, _b in places
        ]
        assert [t.rule for t in out.tiers] == [None] + [
            (out.x0, out.x1, a) for a, *_rest in places[1:]
        ]


def test_a_top_rows_line_stops_for_a_week_and_a_day_it_would_strike() -> None:
    """R-A195-14: February's line crosses the week "Jan 31" and the day "1", and is drawn above
    them and below the strip only. A year's crosses nothing, and is whole."""
    out = drawn(page(D(2027, 1, 15), D(2027, 3, 20)), choice("months:long weeks:long days:short"))
    x = out.tiers[0].bands[1].x0
    assert [s for s in out.tiers[0].lines if s[0] == x] == [
        (x, 48.0, 56.0),
        (x, 72.0, out.lanes_y1),
    ]
    whole = drawn(page(D(2026, 10, 1), D(2028, 9, 30)), choice("years:long months:short", True))
    assert {(a, b) for _x, a, b in whole.tiers[0].lines} == {(48.0, whole.lanes_y1)}


def test_a_days_label_stands_where_the_bar_of_a_task_that_finishes_on_it_ends() -> None:
    """R-A195-6: every bar ends at the START of its finish day, so the bar of January 4 to 8 ends
    at the "8", and a milestone on the 12th stands on the "12"."""
    items = [
        op.OnePagerItem("Ops", "Dig", D(2027, 1, 4), D(2027, 1, 8), 2),
        op.OnePagerItem("Ops", "Pour", D(2027, 1, 12), D(2027, 1, 12), 3),
    ]
    lay = op.build_layout(items, D(2027, 1, 6), "T", window=(D(2027, 1, 3), D(2027, 1, 16)))
    out = drawn(lay, choice("months:long days:short"))
    at = {b.label: b.label_x for b in out.tiers[1].bands}
    dig, pour = out.items
    assert (dig.x0, dig.x1, pour.x0) == pytest.approx((at["4"], at["8"], at["12"]))
    assert out.today_x == pytest.approx(at["6"])


# ── every span, every choice, against the second calendar ─────────────────────────────────────

UNITS = tuple(ot.UNITS)
CHOICES = [
    c for k in (1, 2, 3) for c in combinations(UNITS, k)
]  # every set of one to three units: 41


def _spans(seed: int, n: int) -> Iterator[tuple[Any, ot.Timescale]]:
    rng = random.Random(seed)
    for _ in range(n):
        t0 = D(2019, 1, 1) + dt.timedelta(days=rng.randrange(4000))
        if rng.random() < 0.4:
            t0 = t0.replace(day=1)
        length = rng.choice([1, 3, 9, 14, 31, 75, 92, 120, 200, 365, 800, 1500, 3200, 4000, 4350])
        days = max(1, int(length * rng.uniform(0.8, 1.1)))
        x0, x1 = rng.choice([(112.0, 944.0), (214.0, 944.0), (112.0, 821.0), (214.0, 821.0)])
        today = t0 + dt.timedelta(days=rng.randrange(days)) if rng.random() < 0.6 else None
        lay = page(t0, t0 + dt.timedelta(days=days - 1), today=today, x0=x0, x1=x1)
        rows = tuple((u, rng.choice(list(ot.UNITS[u][1]))) for u in rng.choice(CHOICES))
        yield lay, ot.Timescale(rows, rng.random() < 0.5)


@pytest.mark.parametrize("seed", range(4))
def test_every_span_and_choice_draws_what_the_second_calendar_says(seed: int) -> None:
    """1,200 spans of one day to 12 years cut anywhere, on four chart widths, with and without a
    data date, in every set of units and both kinds of year: each row's form, size, edges, labels
    and strokes are the rulings', and what is not drawn is said."""
    rows = {0: 0, 1: 0, 2: 0, 3: 0}
    for lay, chosen in _spans(2027 + seed, 300):
        out = ot.timescaled((lay,), chosen)[0]
        assert tp.page_problems(lay, out, chosen) == [], (lay.t0, lay.t1, chosen)
        _want, left = cal.expected(lay, chosen.rows, chosen.fiscal)
        notes = out.notes[len(lay.notes) :]
        names = [ot.UNITS[u][0].lower() for u in left]
        assert all(any(n in s for s in notes) for n in names), (left, notes)
        rows[len(out.tiers)] += 1
    assert min(rows.values()) >= 20, rows  # every number of rows is really met


@pytest.mark.parametrize("months", [103, 104, 114, 121, 128, 129, 137, 143])
def test_the_long_lists_between_eight_and_twelve_years(months: int) -> None:
    """Where the population has no deck: month letters go at 10 years, quarters stay."""
    at = 2017 * 12 + 11
    last = D((at + months) // 12, (at + months) % 12 + 1, 1) - cal.DAY
    for rows in ("years:long quarters:short months:short", "months:letter", "years:long"):
        for today in (None, D(2025, 3, 10)):
            drawn(page(D(2017, 12, 1), last, today=today), choice(rows, True))
    out = drawn(page(D(2017, 12, 1), last), choice("years:long quarters:short months:short", True))
    assert [t.unit for t in out.tiers][:2] == ["years", "quarters"]
    assert (len(out.tiers) == 3) == (months <= 128)


@pytest.mark.parametrize("years", [12, 30, 41, 60, 90])
def test_a_slide_of_many_years(years: int) -> None:
    for rows, fiscal in (("years:long halves:short", True), ("years:short", False)):
        drawn(page(D(1990, 5, 1), D(1990 + years, 4, 30)), choice(rows, fiscal))


def test_a_slide_may_begin_with_the_calendar_itself() -> None:
    """Year 1: a fiscal year, a half year and a week that began before there was a day."""
    for rows in ("years:long quarters:short weeks:short", "halves:long", "weeks:long days:short"):
        out = drawn(page(D(1, 1, 1), D(1, 1, 31)), choice(rows, True))
        assert out.tiers
    # ... and that half year is a CUT one: three months wide, with no room for "H1 FY0001", it stays
    # blank and does not cost the row
    out = drawn(page(D(1, 1, 1), D(6, 12, 31)), choice("halves:short", True))
    assert said(out)[0][:3] == ["", "H2 FY0001", "H1 FY0002"]
    out = drawn(page(D(1, 1, 1), D(1, 1, 31)), choice("weeks:short"))
    assert said(out) == [["", "1/7/0001", "1/14/0001", "1/21/0001", "1/28/0001"]]


def test_a_unit_that_cannot_fit_is_never_listed(monkeypatch: pytest.MonkeyPatch) -> None:
    """Years 2 to 9998 hold 3.6 million days. The width answers first: no band of any unit is
    asked for on such a slide's own axis, and the usual timeline stays."""
    real = ot.unit_bands

    def refused(t0: D, t1: D, unit: str, fiscal: bool) -> Any:
        assert t0.year != 2, f"the {unit} of the whole slide are listed"
        return real(t0, t1, unit, fiscal)

    monkeypatch.setattr(ot, "unit_bands", refused)
    lay = replace(_base(), t0="0002-01-01", t1="9999-01-01", today_x=None, today_gaps=[])
    for rows in ("years:short quarters:short days:short", "months:letter weeks:short", "days:long"):
        out = ot.timescaled((lay,), choice(rows, True))[0]
        assert out.tiers == [] and len(out.notes) == len(lay.notes) + 1
        assert replace(out, notes=lay.notes) == lay


# ── what is said ──────────────────────────────────────────────────────────────────────────────

LTF2 = (D(2017, 12, 1), D(2029, 5, 31))  # the operator's long list: 11 years and 6 months
#: The sentences, typed: ``(first, last, choice, data date) -> the notes``.
NOTES: dict[str, tuple[D, D, ot.Timescale, list[str]]] = {
    "all as asked": (*TABLE["one fiscal year"][:3], []),
    "months on the long list": (
        *LTF2,
        choice("years:long quarters:short months:short", True),
        [
            "Timeline: months are not shown. This slide covers 11 years and 6 months. Months "
            "written “Jan” fit up to 5 years, and written “J” up to 10 years. Quarters fit."
        ],
    ),
    "days on the long list": (
        *LTF2,
        choice("months:long weeks:long days:short"),
        [
            "Timeline: months, weeks and days are not shown, so the usual timeline is drawn. This "
            "slide covers 11 years and 6 months. Months written “January 2027” fit up to 15 "
            "months, and written “Jan '27” up to 2 years. Weeks written “Jan 3” fit up to 8 "
            "months, and written “1/3” up to 10 months. Days written “4” fit up to 96 days. Half "
            "years fit."
        ],
    ),
    "written shorter": (
        D(2025, 10, 1),
        D(2029, 9, 30),
        choice("years:long quarters:long months:long", True),
        ["Timeline: months are written “Oct”. “January” fits a slide of up to 2 years."],
    ),
    "no Sunday on it": (
        D(2027, 1, 4),
        D(2027, 1, 8),
        choice("months:long weeks:long days:short"),
        ["Timeline: weeks are not shown. No week starts on this slide: a week starts on Sunday."],
    ),
    "one day": (
        D(2027, 1, 4),
        D(2027, 1, 4),
        choice("days:long"),
        [
            "Timeline: days are not shown, so the usual timeline is drawn. None of the days on "
            "this slide has room for its name."
        ],
    ),
}


@pytest.mark.parametrize("name", NOTES)
def test_the_notes_say_what_is_shorter_what_is_missing_and_what_fits(name: str) -> None:
    first, last, chosen, want = NOTES[name]
    lay = page(first, last)
    out = drawn(lay, chosen)
    assert out.notes == [*lay.notes, *want]
    # the one function the box calls says the same of the slide before the choice and after it
    # (lead note: a list until the box, which says each under its own row, asked for them by unit)
    by_unit = ot.timescale_notes(lay, chosen)
    assert by_unit == ot.timescale_notes(out, chosen) and list(by_unit.values()) == want
    for unit, said in by_unit.items():  # each by a row that was chosen, which it speaks of first
        assert said.startswith(f"Timeline: {ot.UNITS[unit][0].lower()}")
        assert unit in dict(chosen.rows)
    assert ot.timescale_notes(lay, None) == {}


def _end_of(limit: str, start: D) -> D:
    """The last day of a slide that is ``limit`` long from ``start``."""
    n, unit = int(limit.split()[0]), limit.split()[1]
    if unit.startswith("day"):
        return start + dt.timedelta(days=n - 1)
    at = start.year * 12 + start.month - 1 + n * (12 if unit.startswith("year") else 1)
    return D(at // 12, at % 12 + 1, min(start.day, 28)) - cal.DAY


@pytest.mark.parametrize("width", [832.0, 730.0, 709.0, 607.0])
def test_a_slide_as_long_as_a_note_says_has_room_whatever_day_it_starts(width: float) -> None:
    """The promise ("fit up to 10 years") kept end to end: from 14 first days, a slide that long
    draws the row in the form named, whatever else of the choice is left out. And it is not idle:
    a slide a third longer never draws that form."""
    for rows, unit in (
        ("months:long weeks:long days:short", "days"),
        ("months:long weeks:long days:short", "weeks"),
        ("months:short weeks:long days:short", "months"),
        ("years:long quarters:short months:short", "months"),
        ("years:long quarters:long", "quarters"),
        ("halves:long months:short", "halves"),
        ("months:long", "months"),
    ):
        chosen = choice(rows, True)
        for form in ot.UNITS[unit][1]:
            asked = replace(
                chosen, rows=tuple((u, form if u == unit else f) for u, f in chosen.rows)
            )
            axis = ot.axis_of(page(D(2025, 1, 1), D(2060, 1, 1), x1=112.0 + width))
            axis = replace(axis, t1=D(2030, 1, 1))  # two digits name its years
            most, _example = ot._longest(axis, asked, unit, form)
            limit = ot._limit(most)
            for off in range(0, 400, 29):
                start = D(2025, 1, 1) + dt.timedelta(days=off)
                fits = page(start, _end_of(limit, start), x1=112.0 + width)
                (out,) = ot.timescaled((fits,), asked)
                forms = {t.unit: t.form for t in out.tiers}
                want = "short" if (rows.split(":")[0], form) == (unit, "letter") else form
                assert forms.get(unit) == want, (rows, unit, form, limit, start, forms)
            longer = page(start, start + dt.timedelta(days=most * 4 // 3), x1=112.0 + width)
            (out,) = ot.timescaled((longer,), asked)
            assert {t.unit: t.form for t in out.tiers}.get(unit) != want


def test_a_row_left_out_never_pushes_out_the_one_above_it() -> None:
    """Months, weeks and days over 22 months: the weeks and the days go, and the months, which had
    room beside them at 6 points, stay at 6 points. In the usual 7 and 8 they would not fit."""
    out = drawn(page(D(2025, 10, 1), D(2027, 7, 31)), choice("months:short weeks:short days:short"))
    assert [(t.unit, t.pt, t.export_pt, t.bold) for t in out.tiers] == [("months", 6.0, 6.0, True)]
    assert said(out)[0][:2] == ["Oct '25", "Nov '25"]


def test_the_length_said_is_never_within_the_limit_said() -> None:
    """Rounded up to a month against rounded down: "covers 10 years ... fit up to 10 years" can
    never be read. Every length of 1 to 30 years a day apart, against every limit."""
    axis = ot.axis_of(page(D(2020, 1, 31), D(2020, 2, 1)))

    def months(words: str) -> float:
        parts = words.replace(" and ", " ").split()
        per = {"day": 1 / 31, "month": 1.0, "year": 12.0}
        return sum(
            int(n) * per[u.rstrip("s")] for n, u in zip(parts[::2], parts[1::2], strict=True)
        )

    for start in (D(2020, 1, 31), D(2023, 2, 28), D(2024, 3, 1)):
        for days in range(200, 10_900, 7):
            covers = ot._covers(replace(axis, t0=start, t1=start + dt.timedelta(days=days)))
            assert months(covers) > months(ot._limit(days - 1)), (start, days, covers)
    assert ot._limit(199) == "199 days" and ot._limit(200) == "6 months"
    assert ot._covers(replace(axis, t0=D(2027, 1, 1), t1=D(2037, 1, 1))) == "10 years"


def test_the_exported_foot_names_the_rows_drawn_and_says_october_once() -> None:
    for rows, fiscal, want in (
        (
            "years:long quarters:short months:short",
            True,
            "fiscal years (October to September), quarters and months",
        ),
        ("years:long months:letter", False, "years and months"),
        (
            "halves:short quarters:short",
            True,
            "half years of the fiscal year (October to September) and quarters",
        ),
        ("quarters:short", True, "quarters of the fiscal year (October to September)"),
        ("months:short weeks:short", True, "months"),  # the weeks do not fit two years
    ):
        lay = page(D(2026, 10, 1), D(2028, 9, 30))
        assert ot.rows_said(drawn(lay, choice(rows, fiscal)).tiers) == want


def test_the_headline_gives_months() -> None:
    assert ot.months_said(page(D(2025, 10, 9), D(2029, 3, 31))) == "October 2025 to March 2029"
    assert ot.months_said(page(D(2027, 3, 2), D(2027, 3, 9))) == "March 2027"


# ── the layout's own keys ─────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("slide", ["timeline", "compare"])
def test_no_choice_is_the_page_itself_and_no_key_of_its_json(slide: str) -> None:
    lay, to_json = _base(), op.layout_json
    if slide == "compare":
        rows = tuple(op.keyed([op.OnePagerItem("Ops", "Dig", D(2027, 1, 4), D(2027, 8, 1), 2)]))
        doc = op.OnePagerDoc("list.xlsx", "S", rows, (), ())
        lay = oc.build_compare_layout(oc.compare_onepager_docs(doc, doc), D(2027, 7, 2), "T")
        to_json = oc.compare_layout_json
    assert ot.timescaled((lay,), None) == (lay,)
    assert ot.timescaled((lay,), None)[0] is lay
    assert "tiers" not in to_json(lay)
    chosen = ot.timescaled((lay,), choice("years:long quarters:short", True))[0]
    as_json = to_json(chosen)
    assert [t["unit"] for t in as_json["tiers"]] == ["years", "quarters"]
    # everything but the five fields is the JSON it was
    plain = to_json(lay)
    assert {k: v for k, v in as_json.items() if k not in tp.MAY_CHANGE} == {
        k: v for k, v in plain.items() if k not in tp.MAY_CHANGE
    }
    # a choice that draws no row leaves no key either
    none = ot.timescaled((lay,), choice("days:long"))[0]
    assert none.tiers == [] and "tiers" not in to_json(none)
    assert oracle.faults(as_json) == oracle.faults(chosen) == []
