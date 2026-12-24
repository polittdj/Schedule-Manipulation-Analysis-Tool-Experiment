"""The instrument that judges the % complete after a bar's name (LODESTAR 2.10), proved before
anything draws one: ``percent_oracle`` reads the raw XML by itself, is silent on a slide built by
hand from the operator's rule, and names one planted fault at a time. The slides themselves are
judged in ``tests/lodestar/test_lodestar_percent_exports.py`` and ``..._percent_browser.py``."""

from __future__ import annotations

import ast
import datetime as dt
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

import pytest

from reports import percent_oracle as po

D = dt.date


def _task(uid: int, name: str, percent: str, first: str, last: str, more: str = "") -> str:
    return (
        f"<Task><UID>{uid}</UID><Name>{name}</Name>{percent}<Start>{first}T08:00:00</Start>"
        f"<Finish>{last}T17:00:00</Finish>{more}</Task>"
    )


XML = (
    '<Project xmlns="http://schemas.microsoft.com/project"><Tasks>'
    + _task(1, "Phase", "<PercentComplete>58</PercentComplete>", "2025-01-01", "2025-04-11",
            "<Summary>1</Summary>")
    + _task(2, "Dig 50%", "<PercentComplete>45</PercentComplete>", "2025-01-11", "2025-01-31",
            "<ExtendedAttribute><FieldID>7</FieldID><Value>1</Value></ExtendedAttribute>")
    + _task(3, "Pour", "<PercentComplete>100</PercentComplete>", "2025-01-31", "2025-02-20")
    + _task(4, "Cure", "", "2025-02-20", "2025-03-12", "<Active>0</Active>")
    + _task(5, "Gate", "<PercentComplete>50</PercentComplete>", "2025-03-12", "2025-03-12",
            "<Milestone>1</Milestone>")
    + _task(6, "Dig", "<PercentComplete>9</PercentComplete>", "2025-03-01", "2025-04-10")
    + "<Task><UID>7</UID><Name>No dates</Name></Task></Tasks></Project>"
).encode()  # fmt: skip
HELD = po.tasks(XML)


def _bar(first: D, last: D) -> tuple[float, float]:
    """Three points a day from 2025-01-01."""
    return tuple(100 + 3.0 * (d - D(2025, 1, 1)).days for d in (first, last))  # type: ignore[return-value]


def _slide() -> po.Slide:
    """What a right slide shows, typed: dates at the bar's ends, inside the label, on rows of the
    label's own; a word broken where the line ends."""
    return po.Slide(
        [
            po.Reading(("Phase 58%",), "1/1/25", "4/11/25", _bar(D(2025, 1, 1), D(2025, 4, 11)),
                       "Phase \u2014 2025-01-01 \u2192 2025-04-11 \u00b7 58% complete in the file"),
            po.Reading(("Di", "g 50% 45% (1/11/25 \u2013", "1/31/25)"), "", "",
                       _bar(D(2025, 1, 11), D(2025, 1, 31))),
            po.Reading(("Pour",), "1/31/25", "2/20/25", _bar(D(2025, 1, 31), D(2025, 2, 20)),
                       "Pour \u2014 2025-01-31 \u2192 2025-02-20 \u00b7 complete"),
            po.Reading(("Cure (2/20/25 \u2013 3/12/25)",), "", "",
                       _bar(D(2025, 2, 20), D(2025, 3, 12))),
            po.Reading(("Gate (3/12/25)",), "", "", (308.0, 312.0)),
            po.Reading(("Dig 9%",), "3/1/25", "4/10/25", _bar(D(2025, 3, 1), D(2025, 4, 10))),
        ],
        ["Activity", po.LEGEND],
    )  # fmt: skip


WANT = po.timeline(HELD, "123456")


def test_the_file_is_read_tag_by_tag() -> None:
    assert [(t.uid, t.percent, t.milestone, t.summary) for t in HELD.values()] == [
        ("1", 58, False, True),
        ("2", 45, False, False),
        ("3", 100, False, False),
        ("4", 0, False, False),
        ("5", 50, True, False),
        ("6", 9, False, False),
    ]
    assert (HELD["2"].start, HELD["2"].finish) == (D(2025, 1, 11), D(2025, 1, 31))
    assert po.flagged(XML, "7") == {"2"} and po.active(XML) == set("123567")
    assert [d.number for d in WANT] == ["58%", "45%", "", "", "", "9%"]


def test_the_rows_of_a_compare_carry_the_current_number_alone() -> None:
    now = {**HELD, "1": replace(HELD["1"], percent=70), "2": replace(HELD["2"], percent=0)}
    now["6"] = replace(HELD["6"], start=D(2025, 6, 1), finish=D(2025, 7, 1))
    rows = {d.uid: d for d in po.compare(HELD, now, "1236", "126")}
    assert {u: d.number for u, d in rows.items()} == {"1": "70%", "2": "", "3": "", "6": "9%"}
    spring = (D(2025, 3, 15), D(2025, 4, 30))
    rows = {d.uid: d for d in po.compare(HELD, now, "1236", "126", spring)}
    assert {u: d.number for u, d in rows.items()} == {"1": "70%", "6": ""}  # 6 by its outline
    assert [d.uid for d in po.timeline(HELD, "123456", spring)] == ["1", "6"]


def test_a_right_slide_is_silent_and_a_bar_from_no_schedule_may_stand_on_it() -> None:
    slide = _slide()
    assert po.problems([slide], WANT) == []
    slide.readings.append(po.Reading(("By hand",), "3/1/25", "3/9/25"))
    assert po.rules(po.problems([slide], WANT)) == {"unknown"}
    assert po.problems([slide], WANT, others=["By hand"]) == []


def _lines(at: int, *lines: str) -> Callable[[po.Slide], None]:
    def plant(slide: po.Slide) -> None:
        slide.readings[at] = replace(slide.readings[at], lines=lines)

    return plant


def _swap(slide: po.Slide) -> None:
    """Two labels change places, their dates and bars stay."""
    a, b = slide.readings[0], slide.readings[5]
    slide.readings[0], slide.readings[5] = replace(a, lines=b.lines), replace(b, lines=a.lines)


def _moved(slide: po.Slide) -> None:
    slide.readings[5] = replace(slide.readings[5], bar=(280.0, 397.0))


PLANTS: dict[str, tuple[Callable[[po.Slide], None], str]] = {
    "a point off": (_lines(0, "Phase 57%"), "wrong"),
    "another bar's number": (_lines(5, "Dig 45%"), "wrong"),
    "none on a summary": (_lines(0, "Phase"), "missing"),
    "none on a task": (_lines(5, "Dig"), "missing"),
    "one on a finished bar": (_lines(2, "Pour 100%"), "extra"),
    "one on a bar not begun": (_lines(3, "Cure 0% (2/20/25 \u2013 3/12/25)"), "extra"),
    "one on a milestone": (_lines(4, "Gate 50% (3/12/25)"), "extra"),
    "alone on a line": (_lines(0, "Phase", "58%"), "alone"),
    "at the head of a line": (_lines(1, "Dig 50%", "45% (1/11/25 \u2013 1/31/25)"), "alone"),
    "cut from the name": (_lines(0, "Pha\u2026 58%"), "unknown"),
    "twice": (_lines(0, "Phase 58% 58%"), "unknown"),
    "two labels change places": (_swap, "unknown"),
    "a bar painted twice": (lambda s: s.readings.append(s.readings[0]), "twice"),
    "a bar left out": (lambda s: s.readings.pop(0) and None, "absent"),
    "a bar off its dates": (_moved, "place"),
    "no legend": (lambda s: s.legend.remove(po.LEGEND), "legend"),
    "the legend twice": (lambda s: s.legend.append(po.LEGEND), "legend"),
    "a hover without it": (
        lambda s: s.readings.__setitem__(0, replace(s.readings[0], hover="Phase")),
        "hover",
    ),
    "a hover that says it of a finished bar": (
        lambda s: s.readings.__setitem__(
            2, replace(s.readings[2], hover="Pour \u00b7 100% complete in the file")
        ),
        "hover",
    ),
}


@pytest.mark.parametrize("what", list(PLANTS))
def test_each_planted_fault_is_named(what: str) -> None:
    plant, rule = PLANTS[what]
    slide = _slide()
    plant(slide)
    assert rule in po.rules(po.problems([slide], WANT)), po.problems([slide], WANT)


def test_with_the_switch_off_every_number_is_one_too_many() -> None:
    said = po.problems([_slide()], WANT, numbers=False)
    assert [s for s in said if s.startswith("extra")] == [
        "extra: Unique ID 1 says 58%, the file says nothing",
        "extra: Unique ID 2 says 45%, the file says nothing",
        "extra: Unique ID 6 says 9%, the file says nothing",
    ]


def test_the_oracle_imports_nothing_of_the_program() -> None:
    tree = ast.parse(Path(po.__file__).read_text(encoding="utf-8"))
    names = [n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
    names += [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
    assert not [n for n in names if n.startswith("schedule_forensics")]
