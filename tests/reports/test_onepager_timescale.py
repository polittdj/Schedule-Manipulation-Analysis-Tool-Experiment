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
import re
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
    "years of one digit": (
        D(2006, 1, 1),
        D(2009, 12, 31),
        choice("years:short"),
        [["'06", "'07", "'08", "'09"]],
    ),
    "a slide begun before 2000": (
        D(1999, 1, 1),
        D(2001, 12, 31),
        choice("years:short"),
        [["1999", "2000", "2001"]],
    ),
    "the last day two digits name a year": (
        D(2067, 1, 1),
        D(2068, 12, 31),
        choice("years:short"),
        [["'67", "'68"]],
    ),
    "a fiscal year that two digits would not name, begun in 2068": (
        D(2068, 10, 1),
        D(2068, 12, 31),
        choice("years:short months:short", True),
        [["FY2069"], ["Oct", "Nov", "Dec"]],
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


#: R-A195-34, typed: ``(first, last, choice, data date) -> what the top row says, the first and the
#: last words of the row under it, the notes``. The slide's edge cuts the first and the last period.
AT_THE_EDGE: dict[str, tuple[D, D, ot.Timescale, D | None, list[str], list[str], list[str]]] = {
    "the operator's long list, no window": (
        D(2017, 12, 1),
        D(2029, 4, 30),
        choice("halves:short quarters:short", True),
        None,
        # December 2017 to March 2018; April 2029 alone has no room for "H2"
        ["H1", "H2 FY18", "H1 FY19", "H1 FY29", ""],
        ["", "Q2", "Q2", ""],
        [
            "Timeline: half years are shown, but one has no name: the slide's edge cuts it too "
            "short."
        ],
    ),
    "a window from March 2025 to April 2028": (
        D(2025, 3, 1),
        D(2028, 4, 25),
        choice("halves:short quarters:short", True),
        None,
        ["H1", "H2 FY25", "H1 FY26", "H1 FY28", "H2"],
        ["Q2", "Q3", "Q2", "Q3"],
        [],
    ),
    "the long form, cut": (
        D(2026, 9, 10),
        D(2027, 10, 10),
        choice("quarters:long months:long", False),
        None,
        ["Qtr 3", "Qtr 4 2026", "Qtr 1 2027", "Qtr 3 2027", "Q4"],
        ["September", "October", "September", ""],
        [],
    ),
    "months in one letter": (
        D(2027, 1, 28),
        D(2027, 4, 2),
        choice("months:long weeks:short"),
        None,
        ["January", "February 2027", "March 2027", "March 2027", "Apr"],
        ["", "1/31", "3/21", "3/28"],
        [],
    ),
    "too short on both sides": (
        D(2025, 3, 17),
        D(2028, 4, 15),
        choice("halves:short quarters:short", True),
        None,
        ["", "H2 FY25", "H1 FY26", "H1 FY28", ""],
        ["", "Q3", "Q2", ""],
        [
            "Timeline: half years are shown, but two have no name: the slide's edges cut them too "
            "short. The quarters under them have none either."
        ],
    ),
    "one by the line, one by the edge": (
        D(2017, 10, 1),
        D(2029, 11, 10),
        choice("halves:short quarters:short", True),
        D(2018, 4, 1),
        ["", "H2", "H1 FY19", "H2 FY29", ""],
        ["", "", "Q4", ""],
        [
            "Timeline: half years are shown, but one has no name: the red data-date line leaves no "
            "room for it. Another has no name: the slide's edge cuts it too short. The quarters "
            "under them have none either."
        ],
    ),
    "the line stands where the short name would": (
        D(2025, 3, 1),
        D(2028, 9, 30),
        choice("halves:short", True),
        D(2025, 3, 16),
        ["", "H2 FY25", "H1 FY26", "H1 FY28", "H2 FY28"],
        [],
        [
            "Timeline: half years are shown, but one has no name: the red data-date line leaves no "
            "room for it."
        ],
    ),
    "a year keeps its own rule": (  # 45 days have room for "FY25", which no other year says
        D(2025, 8, 17),
        D(2029, 9, 30),
        choice("years:long quarters:short", True),
        None,
        ["", "FY2026", "FY2027", "FY2028", "FY2029"],
        ["", "Q1", "Q3", "Q4"],
        [],
    ),
    "a year keeps its own rule beside the line too": (
        D(2025, 8, 10),
        D(2029, 9, 30),
        choice("years:long quarters:short", True),
        D(2025, 8, 12),  # ... and so do 51, right of the line
        ["", "FY2026", "FY2027", "FY2028", "FY2029"],
        ["", "Q1", "Q3", "Q4"],
        [],
    ),
    "a week cut on the right": (
        D(2027, 1, 3),
        D(2027, 3, 28),
        choice("weeks:short"),
        None,
        ["1/3/27", "1/10/27", "1/17/27", "3/21/27", ""],
        [],
        [],
    ),
}


@pytest.mark.parametrize("name", AT_THE_EDGE)
def test_a_period_the_slides_edge_cuts_is_named_without_its_year_or_said(name: str) -> None:
    """R-A195-34. Between nothing and "H2 FY25" an "H1" can only be H1 FY25."""
    first, last, chosen, today, top, under, want = AT_THE_EDGE[name]
    # the chart of a list with long swimlane names, where the line's own case is typed for one
    lay = page(first, last, today=today, x0=214.0 if "by the line" in name else 112.0)
    out = drawn(lay, chosen)
    rows = said(out)
    assert [*rows[0][:3], *rows[0][-2:]] == top
    assert [w for row in rows[1:] for w in (*row[:2], *row[-2:])] == under
    assert out.notes == [*lay.notes, *want]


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


def _reasons_wrong(lay: Any, chosen: ot.Timescale, notes: list[str]) -> list[str]:
    """What a note gives as the reason, put to the test: without the data date the longer form is
    drawn, a missing row too; and where the swimlane names are the reason, it changes nothing."""
    calm = ot.timescaled((replace(lay, today_x=None),), chosen)[0]
    forms = {t.unit: t.form for t in calm.tiers}
    units = {name.lower(): u for u, (name, _forms) in ot.UNITS.items()}
    out = []
    for note in notes:
        unit = units[next(n for n in units if note.startswith(f"Timeline: {n}"))]
        asked = forms.get(unit) == dict(chosen.rows)[unit]
        if "no room beside the red data-date line" in note and not asked:
            out.append(note)
        if "longer form would stand over the swimlane names" in note and asked:
            out.append(note)
        if "leaves no room for a name." in note and "The first day" not in note and not forms:
            out.append(note)
        beside = "A shorter name needs a year beside it"
        if beside in note and any(beside in n for n in calm.notes):
            out.append(note)
        if "has room for its name" in note:
            out.append(f"no true reason: {note}")
    return out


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
        assert _reasons_wrong(lay, chosen, notes) == [], (lay.t0, lay.t1, lay.today_x, chosen)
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
    # ... and that half year is a CUT one: three months wide, with no room for "H1 FY0001", it does
    # not cost the row. lead note: it stayed blank until R-A195-34, which names it without its year.
    out = drawn(page(D(1, 1, 1), D(6, 12, 31)), choice("halves:short", True))
    assert said(out)[0][:3] == ["H1", "H2 FY0001", "H1 FY0002"]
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


#: How many names stand without their year, and how many bands without a name, over all those data
#: dates: only a calendar quarter of 90 days on a slide of six years has no room even for "Q1".
#: Then the same of the two periods the slide's EDGE cuts too short for their whole name
#: (R-A195-34): April 2029 alone never has room even for "H2", and December 2017 to March 2018 has
#: its "H1" but where the marker took the year of the name beside it. Every blank one is said.
LONG_LIST = {
    ("halves", True): (2868, 0, 4023, 4315),
    ("halves", False): (3924, 0, 3949, 4389),
    ("quarters", True): (1696, 0, 4185, 197),
    ("quarters", False): (2234, 14, 2068, 2314),
    ("months", True): (506, 0, 0, 0),
    ("months", False): (506, 0, 0, 0),
}


@pytest.mark.parametrize("fiscal", [True, False], ids=["fiscal", "calendar"])
@pytest.mark.parametrize("top", ["halves", "quarters", "months"])
def test_every_data_date_on_the_long_list_leaves_each_period_its_name(
    top: str, fiscal: bool
) -> None:
    """R-A195-27 on the population: the operator's long list (12/2017 to 4/2029; quarters and
    months on top need a shorter slide, its first 6 and 2 years) with the data date on EVERY day of
    it. The second calendar judges each name of the top row: with its year, or without it beside
    one with its year. A band with no name is said, and the row under a name is named. Before:
    2,868 of the 4,169 data dates left a fiscal half year and both its quarters without a word."""
    chosen, last = {
        "halves": (choice("halves:short quarters:short", fiscal), D(2029, 4, 30)),
        "quarters": (choice("quarters:short months:letter", fiscal), D(2023, 11, 30)),
        "months": (choice("months:short weeks:short", fiscal), D(2019, 6, 30)),
    }[top]
    first = D(2017, 12, 1)
    lay = page(first, last, x0=112.0)
    mine = cal.periods(first, last + cal.DAY, top, fiscal)
    full = [cal.names(p, top, fiscal, top=True, months=False, two=True) for p in mine]
    bare = [cal.names(p, top, fiscal, top=False, months=False, two=True) for p in mine]
    size = tuple(
        getattr(drawn(lay, chosen).tiers[0], k) for k in ("pt", "track", "export_pt", "bold")
    )
    wide = [{f: cal.widest(text, size) for f, text in names.items()} for names in full]
    blank = short = cut_blank = cut_short = 0
    for n in range((last - first).days + 1):
        x = lay.x0 + n / ((last - first).days + 1) * (lay.x1 - lay.x0)
        out = ot.timescaled((replace(lay, today_x=x),), chosen)[0]
        row, form = out.tiers[0], out.tiers[0].form
        assert row.unit == top
        says = [b.label == f[form] for b, f in zip(row.bands, full, strict=True)]
        for k, (b, names) in enumerate(zip(row.bands, bare, strict=True)):
            if says[k]:
                continue
            if b.label:
                assert b.label in names.values() and any(says[max(0, k - 1) : k + 2]), (n, b)
                # lead note: a cut period could not have a name without its year before R-A195-34;
                # the numbers of the whole ones are what they were
                narrow = not mine[k].whole and b.x1 - b.x0 < wide[k][form] + 2
                cut_short += narrow
                short += not narrow
            elif not mine[k].whole and b.x1 - b.x0 < b.label_w + 2:
                assert any(" no name: " in s for s in out.notes), (n, k)
                cut_blank += 1
            elif b.x1 - b.x0 >= b.label_w + 2:
                assert any("has no name" in s for s in out.notes), (n, k)
                blank += 1
        under = out.tiers[1].bands if len(out.tiers) > 1 and top != "months" else ()
        for b in under:
            over = next(a for a in row.bands if a.x0 <= (b.x0 + b.x1) / 2 <= a.x1)
            assert bool(b.label) == bool(over.label) or b.x1 - b.x0 < 14, (n, over, b)
    assert (short, blank, cut_short, cut_blank) == LONG_LIST[top, fiscal]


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
        # lead note: R-A195-29: "None of the days on this slide has room for its name" was untrue
        # of a day 832 points wide.
        [
            "Timeline: days are not shown, so the usual timeline is drawn. The first day has no "
            "room for its name: it would stand over the swimlane names."
        ],
    ),
    "one letter": (
        D(2020, 10, 1),
        D(2028, 9, 30),
        choice("years:long quarters:short months:short", True),
        ["Timeline: months are written as one letter. “Jan” fits a slide of up to 5 years."],
    ),
    "quarters over months on nine years": (
        D(2018, 10, 1),
        D(2027, 9, 30),
        choice("quarters:short months:letter", True),
        [
            "Timeline: quarters and months are not shown, so the usual timeline is drawn. This "
            "slide covers 9 years. Quarters written “Q1 FY27” fit up to 7 years. Months written "
            "“J” fit up to 7 years. Half years fit. Quarters and months are missing only because "
            "no row above them carries the year. Show Years above them."
        ],
    ),
    "half years, quarters and months on eighteen": (
        D(2010, 10, 1),
        D(2028, 9, 30),
        choice("halves:short quarters:short months:letter", True),
        [
            "Timeline: half years, quarters and months are not shown, so the usual timeline is "
            "drawn. This slide covers 18 years. Half years written “H1 FY27” fit up to 15 years. "
            "Quarters written “Q1” fit up to 15 years. Months written “J” fit up to 10 years. "
            "Years fit. Half years and quarters are missing only because no row above them "
            "carries the year. Show Years above them, in place of months."
        ],
    ),
    "a limit shared with the row above": (
        D(2010, 10, 1),
        D(2028, 9, 30),
        choice("quarters:long months:short", True),
        [
            "Timeline: quarters and months are not shown, so the usual timeline is drawn. This "
            "slide covers 18 years. Quarters written “Qtr 1 FY2027” fit up to 4 years, and "
            "written “Q1 FY27” up to 7 years. Months written “Jan” fit up to 5 years, and written "
            "“J” up to 7 years. Years fit. Quarters are missing only because no row above "
            "them carries the year. Show Years above them."
        ],
    ),
    "days by name": (
        D(2027, 1, 4),
        D(2027, 1, 20),
        choice("months:long days:long"),
        [
            "Timeline: days are shown, but the first has no name: it would stand over the "
            "swimlane names."
        ],
    ),
    "one day by name": (
        D(2027, 1, 4),
        D(2027, 1, 4),
        choice("months:long days:long"),
        [
            "Timeline: days are written “4”. The longer form would stand over the swimlane names.",
        ],
    ),
}


#: ...and beside the data date, typed: ``(first, last, choice, data date) -> the notes``.
AT_THE_LINE: dict[str, tuple[D, D, ot.Timescale, D, list[str]]] = {
    "every day's line is the data date's": (
        D(2027, 1, 4),
        D(2027, 1, 14),
        choice("days:short"),
        D(2027, 1, 7),
        [
            "Timeline: days are shown, but one has no name: the red data-date line leaves no room "
            "for it. The first has no name: it would stand over the swimlane names."
        ],
    ),
    "a data date on a Sunday": (
        D(2027, 1, 1),
        D(2027, 3, 31),
        choice("weeks:long"),
        D(2027, 2, 7),
        [
            "Timeline: weeks are shown, but one has no name: the red data-date line leaves no room "
            "for it."
        ],
    ),
    "one by the line, and two more by both edges": (
        D(2017, 9, 10),
        D(2029, 11, 10),
        choice("halves:short quarters:short", True),
        D(2018, 4, 1),
        [
            "Timeline: half years are shown, but one has no name: the red data-date line leaves no "
            "room for it. Two more have no name: the slide's edges cut them too short. The "
            "quarters under them have none either."
        ],
    ),
    # April has room for "Apr", but not for "Apr '24"; and "May" beside it stands at the line
    # without its year, so that nothing would say which April it is
    "a short name the edge leaves room for, beside a name without its year": (
        D(2024, 4, 16),
        D(2025, 11, 28),
        choice("months:short weeks:short"),
        D(2024, 5, 14),
        [
            "Timeline: months are shown, but one has no name: the slide's edge cuts it too short. "
            "A shorter name needs a year beside it, and the red data-date line has taken that "
            "year.",
            "Timeline: weeks are not shown. This slide covers 20 months. Weeks written “1/3” fit "
            "up to 9 months. Months fit.",
        ],
    ),
    "the only week": (
        D(2027, 1, 1),
        D(2027, 1, 8),
        choice("weeks:long"),
        D(2027, 1, 3),
        [
            "Timeline: weeks are not shown, so the usual timeline is drawn. The red data-date line "
            "leaves no room for a name."
        ],
    ),
    "two days": (
        D(2027, 1, 4),
        D(2027, 1, 5),
        choice("days:short"),
        D(2027, 1, 5),
        [
            "Timeline: days are not shown, so the usual timeline is drawn. The first day has no "
            "room for its name: it would stand over the swimlane names. The red data-date line "
            "leaves no room for a name."
        ],
    ),
    "a half year whose neighbour says no year": (
        D(2017, 10, 1),
        D(2029, 11, 30),
        choice("halves:short quarters:short", True),
        D(2018, 4, 1),
        [
            "Timeline: half years are shown, but one has no name: the red data-date line leaves no "
            "room for it. The quarters under it have none either."
        ],
    ),
    "two years, and the half years under them": (
        D(2010, 10, 1),
        D(2050, 9, 30),
        choice("years:short halves:short", True),
        D(2030, 10, 1),
        [
            "Timeline: years are shown, but two have no name: the red data-date line leaves no "
            "room for them. The half years under them have none either."
        ],
    ),
    # 35 years, 23.8 points each: right of the line "FY30" would have room and "FY31" would not, so
    # the row keeps its long names, and no year of it is written shorter by itself
    "two years, one of which would have room for its short name": (
        D(2020, 10, 1),
        D(2055, 9, 30),
        choice("years:long halves:short", True),
        D(2030, 11, 25),
        [
            "Timeline: years are shown, but two have no name: the red data-date line leaves no "
            "room for them. The half years under them have none either."
        ],
    ),
    "the first name has no year, the form is said by one that has": (
        D(2017, 10, 1),
        D(2029, 9, 30),
        choice("halves:long", True),
        D(2017, 12, 31),
        [
            "Timeline: half years are written “H2 FY18”. “1st Half FY2027” fits a slide of up to "
            "6 years."
        ],
    ),
    "every year in two digits": (
        D(2017, 10, 1),
        D(2029, 9, 30),
        choice("years:long quarters:short", True),
        D(2025, 4, 1),
        ["Timeline: years are written “FY18”. The longer form has no room beside the red "
         "data-date line."],
    ),
}  # fmt: skip


@pytest.mark.parametrize("name", AT_THE_LINE)
def test_the_notes_say_which_names_the_data_date_takes(name: str) -> None:
    first, last, chosen, today, want = AT_THE_LINE[name]
    lay = page(first, last, today=today, x0=112.0 if "one of which" in name else 214.0)
    assert drawn(lay, chosen).notes == [*lay.notes, *want]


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


def _end_of(limit: str, start: D, longer: int = 0) -> D:
    """The last day of a slide that is ``limit`` long from ``start``, or that many units more."""
    n, unit = int(limit.split()[0]) + longer, limit.split()[1]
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


_LIMIT = re.compile(r"written “([^”]+)” (?:fit )?up to (\d+ \w+)")


@pytest.mark.parametrize("width", [832.0, 730.0, 709.0, 607.0])
def test_every_limit_a_note_gives_is_true_for_the_rows_as_chosen(
    width: float, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R-A195-28, the sentence taken at its word: for every pair and triple of rows (and each row
    alone), written long and written short, the note of a slide of 66 years says how long each may
    be. On a slide of exactly that length, from 100 first days a set and width (400 a set, and
    every one of them for each limit in ``fix/lim28.py.txt``), the row is drawn, as it was picked
    where the picked form's limit is meant; one unit longer it is not, from one day at least."""
    monkeypatch.setattr(ot, "label_w", cache(ot.label_w))
    loose, runs = [], 0
    for n, units in enumerate(CHOICES):
        fiscal = n % 2 == 0
        said: list[tuple[ot.Timescale, str, str, str]] = []
        for end in (0, -1):
            chosen = ot.Timescale(tuple((u, list(ot.UNITS[u][1])[end]) for u in units), fiscal)
            lay = page(D(2002, 1, 1), D(2067, 12, 31), x1=112.0 + width)
            (note,) = ot.timescale_notes(lay, chosen).values()
            for unit in units:
                name = ot.UNITS[unit][0]
                (part,) = re.findall(rf"{name} written .*?\.(?= |$)", note)
                forms = [dict(chosen.rows)[unit], list(ot.UNITS[unit][1])[-1]]
                said += [
                    (chosen, unit, f, limit)
                    for f, (_e, limit) in zip(forms, _LIMIT.findall(part), strict=False)
                ]
        assert len(said) >= 2 * len(units)
        kept: dict[int, bool] = {}
        for i in range(max(100, 2 * len(said))):
            k = i % len(said)
            chosen, unit, form, limit = said[k]
            years = int(limit.split()[0]) if "year" in limit else 2
            start = D(2001, 1, 1) + dt.timedelta(days=(i * 53 + n * 7) % ((66 - years) * 365))
            forms = list(ot.UNITS[unit][1])
            for longer in (False, True):
                if longer and k in kept:
                    continue
                last = _end_of(limit, start, 1 if longer else 0)
                rows, _left = ot._drawn(ot.axis_of(page(start, last, x1=112.0 + width)), chosen)
                got = {t.unit: forms.index(t.form) for t in rows if t.unit == unit}
                asked = forms.index("short" if form == "letter" and units[0] == unit else form)
                fits = got.get(unit, 9) <= asked
                if longer and not fits:
                    kept[k] = True
                elif not longer:
                    runs += 1
                    assert fits, (chosen, unit, form, limit, start, got)
        loose += [said[k] for k in range(len(said)) if k not in kept]
    assert runs >= 100 * len(CHOICES)
    assert loose == []


@pytest.mark.parametrize("name", [n for n in NOTES if "Show Years above" in "".join(NOTES[n][3])])
def test_the_cure_a_note_names_draws_the_rows_it_speaks_of(name: str) -> None:
    """ "Show Years above them": done as said, on the same slide, those rows are there."""
    first, last, chosen, (note,) = NOTES[name]
    who, place = re.findall(
        r"([^.]+) are missing only because .*? Show Years above them(.*?)\.$", note
    )[0]
    names = {n.lower(): u for u, (n, _forms) in ot.UNITS.items()}
    gone = names.get(place.removeprefix(", in place of "))
    rows = [("years", "long"), *(r for r in chosen.rows if r[0] != gone)]
    out = drawn(page(first, last), ot.Timescale(tuple(rows), chosen.fiscal))
    cured = {names[w] for w in re.split(r", | and ", who.strip().lower())}
    assert cured and cured <= {t.unit for t in out.tiers}


def test_each_page_of_a_deck_keeps_its_own_foot_and_its_own_gaps_of_the_data_date_line() -> None:
    """Two pages whose swimlanes end at different heights, with the data-date line broken at
    different items: the rows are one answer, the strokes' foot and the line's gaps each page's."""
    one = page(D(2027, 1, 15), D(2027, 3, 20), today=D(2027, 2, 3))
    two = replace(one, lanes_y1=one.lanes_y1 - 40.0, today_gaps=[(48.0, 60.0), (210.0, 222.0)])
    first, second = ot.timescaled((one, two), choice("months:long days:short"))
    assert [g for g in first.today_gaps if g[1] > 72.0] == [(100.0, 110.0)]
    assert [g for g in second.today_gaps if g[1] > 72.0] == [(210.0, 222.0)]
    assert [max(b for _x, _a, b in p.tiers[-1].lines) for p in (first, second)] == [
        one.lanes_y1,
        two.lanes_y1,
    ]
    assert [t.bands for t in first.tiers] == [t.bands for t in second.tiers]


def test_a_row_left_out_never_pushes_out_the_one_above_it() -> None:
    """Months, weeks and days over 22 months: the weeks and the days go, and the months, which had
    room beside them at 6 points, stay at 6 points. In the usual 7 and 8 they would not fit."""
    out = drawn(page(D(2025, 10, 1), D(2027, 7, 31)), choice("months:short weeks:short days:short"))
    assert [(t.unit, t.pt, t.export_pt, t.bold) for t in out.tiers] == [("months", 6.0, 6.0, True)]
    assert said(out)[0][:2] == ["Oct '25", "Nov '25"]


def test_a_limit_in_days_is_the_last_length_with_room_to_the_last_digit() -> None:
    """R-A195-29: on a chart exactly as wide as ``k`` days need, the limit is ``k`` days, whatever
    the last digit of the division says, and a slide that long draws the row from any day."""
    for rows, unit in (("weeks:long", "weeks"), ("days:long", "days"), ("days:short", "days")):
        chosen, form = choice(rows), rows.split(":")[1]
        voice = ot._Voice(False, True, False, True)
        points = ot._points_a_day(unit, form, ot.SLOTS[1][0].sizes[-1], voice)
        for k in range(20, 199):
            axis = ot.Axis(D(2027, 1, 1), D(2028, 1, 1), 112.0, 112.0 + k * points, None)
            assert ot._longest(axis, chosen, unit, form)[0] == k, (rows, k)
            start = D(2026, 12, 1) + dt.timedelta(days=k)
            (row,) = ot._drawn(replace(axis, t0=start, t1=start + dt.timedelta(days=k)), chosen)[0]
            assert row.form == form, (rows, k)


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
    assert ot._covers(replace(axis, t0=D(2017, 12, 1), t1=D(2029, 1, 1))) == "11 years and 1 month"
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
