"""LODESTAR 2.7, build 2, debt B — a list date's year, in every spelling the One-Pager reads.

The operator's ruling (2026-12-20): two-digit years pivot at 1969-2068 in EVERY spelling. The
rules (``reports.onepager.parse_date`` and ``mdy``):

1. a century is added ONLY to a year token of exactly two digits — ``0026`` is the year 26 in every
   spelling (``3/1/0026`` was read as 2026 while ``0026-03-01`` and ``Mar 1, 0026`` were year 26);
2. every two-digit year, in every spelling, reads 00-68 as 2000-2068 and 69-99 as 1969-1999
   (``3/1/75`` was 2075 while ``1-Mar-75`` was 1975);
3. ``mdy`` — every m/d/yy label on the slide, the page and the exports — writes FOUR digits for a
   year outside 2000-2099 (``3/1/0026``, ``3/1/1975``, ``3/1/0100``); 2000-2099 keep two.

``parse_date`` is shared with POLARIS² (its One-Pager list and risk register, the date window and
the data date): the same rules reach it.

THE ORACLE is the table below, written by hand from the three rules — each year token's value and
its label's year — and each spelling's accepted token lengths (a four-digit-only form does not read
a two-digit year; ``%y`` forms read two digits; ``d-Mon-y`` reads both). It is never computed by the
module under test. Seen red first on the tree before debt B (``abc21c37``): the cells that change
are every ``m/d/yyyy`` year below 100, the ``m/d/yy`` years 69-99, and every label of a year outside
2000-2099.
"""

from __future__ import annotations

import datetime as dt

import pytest

from schedule_forensics.reports import onepager as op

#: year token -> (the year it reads as, the year its label writes) — the three rules, by hand
YEARS: dict[str, tuple[int, str]] = {
    "0002": (2, "0002"),
    "0026": (26, "0026"),
    "0069": (69, "0069"),
    "0075": (75, "0075"),
    "0099": (99, "0099"),
    "0100": (100, "0100"),
    "0999": (999, "0999"),
    "1899": (1899, "1899"),
    "2026": (2026, "26"),
    "00": (2000, "00"),
    "26": (2026, "26"),
    "68": (2068, "68"),
    "69": (1969, "1969"),
    "75": (1975, "1975"),
    "99": (1999, "1999"),
}

#: spelling (March 1st, ``{y}`` the year token) -> (the token lengths it reads, month-only?)
SPELLINGS: dict[str, tuple[frozenset[int], bool]] = {
    "3/1/{y}": (frozenset({2, 4}), False),
    "{y}-03-01": (frozenset({4}), False),
    "{y}-3-1": (frozenset({4}), False),
    "1-Mar-{y}": (frozenset({2, 4}), False),
    "Mar 1, {y}": (frozenset({4}), False),
    "Mar 1 {y}": (frozenset({4}), False),
    "1 Mar {y}": (frozenset({4}), False),
    "March 1, {y}": (frozenset({4}), False),
    "1 March {y}": (frozenset({4}), False),
    "3/{y}": (frozenset({4}), True),
    "Mar-{y}": (frozenset({2}), True),
    "Mar {y}": (frozenset({4}), True),
    "March {y}": (frozenset({4}), True),
}

CASES = [(spelling, token) for spelling in SPELLINGS for token in YEARS]


@pytest.mark.parametrize(("spelling", "token"), CASES, ids=[s.format(y=t) for s, t in CASES])
def test_every_spelling_reads_the_year_by_the_three_rules(spelling: str, token: str) -> None:
    """Value AND label: each accepted cell reads March 1st (a month-only cell all of March) of
    the year the table gives, and ``mdy`` labels its first day ``3/1/<the table's label year>``;
    a cell the spelling does not read is ``None``."""
    lengths, month_only = SPELLINGS[spelling]
    cell = spelling.format(y=token)
    got = op.parse_date(cell)
    if len(token) not in lengths:
        assert got is None, cell
        return
    year, label = YEARS[token]
    first = dt.date(year, 3, 1)
    assert got == (first, dt.date(year, 3, 31) if month_only else first), cell
    assert op.mdy(got[0]) == f"3/1/{label}", cell


@pytest.mark.parametrize(
    ("day", "label"),
    [
        (dt.date(1, 1, 1), "1/1/0001"),
        (dt.date(26, 3, 1), "3/1/0026"),
        (dt.date(100, 3, 1), "3/1/0100"),
        (dt.date(1975, 3, 1), "3/1/1975"),
        (dt.date(1999, 12, 31), "12/31/1999"),
        (dt.date(2000, 1, 1), "1/1/00"),
        (dt.date(2026, 9, 1), "9/1/26"),
        (dt.date(2099, 12, 31), "12/31/99"),
        (dt.date(2100, 1, 1), "1/1/2100"),
        (dt.date(9998, 12, 31), "12/31/9998"),
    ],
)
def test_a_label_writes_four_digits_outside_2000_to_2099(day: dt.date, label: str) -> None:
    """Rule 3 at its edges: two digits for 2000-2099 exactly, four everywhere else."""
    assert op.mdy(day) == label


def test_a_range_reads_each_end_by_the_same_rules() -> None:
    """A range cell (``A - B``) reads each end as a date of its own: the rules hold at both."""
    assert op.parse_span("3/1/75 - 3/1/0075") == (dt.date(1975, 3, 1), dt.date(75, 3, 1))
    assert op.parse_span("1-Mar-69 - 3/1/68") == (dt.date(1969, 3, 1), dt.date(2068, 3, 1))
