"""The % complete after a bar's name as the LAYOUTS place it (LODESTAR 2.10; rulings R-A195-18, 20,
22, 23 and 25). What the painters draw of real schedules is ``tests/lodestar/
test_lodestar_percent_exports.py``'s and ``..._percent_browser.py``'s.

* The number is the file's, written as it is, on a schedule's bar in progress and nowhere else.
* It is part of the name's text: it is measured with it, wrapped with it, never alone on a line.
* One constant, :data:`~.onepager.PERCENT_NUMBERS`, writes none; the analyst's ``show_percent``
  takes the shading too.
* Of the 761 deck cases it changes the 29 typed here, and costs none of them a slide."""

from __future__ import annotations

import datetime as dt
from dataclasses import replace
from typing import Any

import pytest

from reports import deck_population as pop
from reports import page_space_oracle as po
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.web.onepager import onepager_deck
from schedule_forensics.web.onepager_compare import onepager_compare_deck

D = dt.date
TODAY = D(2026, 12, 20)
FIRST, LAST = D(2026, 1, 5), D(2026, 6, 30)
SCHEDULE = op.FROM_SCHEDULE


def _item(
    name: str,
    percent: float | None = 58.0,
    uid: str = "1",
    *,
    shape: str = "task",
    first: D = FIRST,
    last: D = LAST,
    part: float | None = 0.5,
) -> op.OnePagerItem:
    return op.OnePagerItem(
        "Lane", name, first, last, int(uid) + 1, None, f"u{uid}", uid,
        percent=percent, shape=shape, done_part=part,
    )  # fmt: skip


def _slide(*items: op.OnePagerItem, **how: Any) -> op.Layout:
    lay = op.build_layout(list(items), TODAY, "T", derived=SCHEDULE, **how)
    assert not po.faults(lay), po.faults(lay)
    return lay


def _said(p: Any) -> list[str]:
    """The lines of a placed label."""
    return list(p.lines) or [p.label]


# ── the number ────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("percent", "want"),
    [
        (0, ""), (0.4, "0.4%"), (1, "1%"), (58.0, "58%"), (99, "99%"), (99.6, "99.6%"),
        (100, ""), (None, ""),
    ],
)  # fmt: skip
def test_the_number_is_the_files_own_and_is_never_rounded(percent: Any, want: str) -> None:
    """99.6 rounded would say 100 % of a bar that has no check."""
    assert op.percent_text(False, percent, True) == want
    assert op.percent_text(True, percent, True) == ""  # a milestone
    assert op.percent_text(False, percent, False) == ""  # an Excel list's, a hand item's
    (p,) = _slide(_item("Pumps", percent)).items
    assert p.percent_label == want and _said(p) == [f"Pumps {want}".rstrip()]


def test_a_milestone_and_a_bar_from_no_schedule_have_none() -> None:
    dot = _item("Gate", 50.0, "2", shape="milestone", first=D(2026, 3, 1), last=D(2026, 3, 1))
    by_hand = replace(_item("By hand", 50.0, "3"), shape="", manual=True)
    lay = _slide(_item("Pumps"), dot, by_hand)
    assert {p.name: p.percent_label for p in lay.items} == {
        "Pumps": "58%", "Gate": "", "By hand": "",
    }  # fmt: skip
    plain = {i["name"]: "percent_label" in i for i in op.layout_json(lay)["items"]}
    assert plain == {"Pumps": True, "Gate": False, "By hand": False}


def test_the_legend_says_whose_number_it_is_only_where_there_is_one() -> None:
    entry = ("percent", "The file's own % complete")
    assert op.PERCENT_KEY == "%"  # never a sample number (R-A195-20)

    def entries(lay: Any) -> list[tuple[str, str]]:
        return [(e.kind, e.label) for e in lay.legend if e.kind == "percent"]

    assert entries(_slide(_item("Pumps"))) == [entry]
    assert entries(_slide(_item("Pipes", 0.0, "2"), _item("Pumps"))) == [entry]  # not the first
    assert entries(_slide(_item("Pumps", 100.0), _item("Pipes", 0.0, "2"))) == []


# ── a part of the name's text ─────────────────────────────────────────────────────────────────

LONG = "Install and commission the secondary cooling water pumps in the north basin "


def test_the_label_is_measured_with_its_number() -> None:
    """The room a label reserves is its whole text's, the number's too."""
    name = "Pumps for the north basin"
    for percent, text in ((58.0, f"{name} 58%"), (0.0, name)):
        lay = _slide(_item(name, percent))
        (p,) = lay.items
        assert p.label == text
        assert (
            p.label_w >= op.label_width(text, lay.label_pt) > op.label_width(name, lay.label_pt) - 1
        )


WHOLE, SHORT = (FIRST, LAST), D(2026, 1, 7)


def _on_timeline(name: str, last: D) -> Any:
    lay = _slide(_item(name, last=last), _item("Ruler", 0.0, "2"), window=WHOLE)
    return next(p for p in lay.items if p.uid == "1")


def _on_compare(name: str, last: D) -> Any:
    was, now = (
        op.OnePagerDoc(
            f"{percent}.xml", "Schedule",
            (_item(name, percent, last=last), _item("Ruler", 0.0, "2")),
            (), (), derived=SCHEDULE, uid_column="B",
        )
        for percent in (20.0, 58.0)
    )  # fmt: skip
    doc = oc.compare_onepager_docs(was, now)
    lay = oc.build_compare_layout(doc, TODAY, "T", "", window=WHOLE)
    assert not po.faults(lay), po.faults(lay)
    return next(p for p in lay.items if p.uid == "1")


@pytest.mark.parametrize("place", [_on_timeline, _on_compare])
@pytest.mark.parametrize("last", [LAST, SHORT], ids=["dates at its ends", "dates in it"])
def test_the_number_is_never_alone_on_a_line(place: Any, last: D) -> None:
    """Names of every length up to five of the chart's widths, on a bar with its dates at its ends
    and on one at the chart's edge with room for neither, whose dates follow the name: wherever a
    line ends, the last word of the name is on the number's line; nothing of the name is lost."""
    at_the_end = 0
    for size in range(60, 700, 7):
        name = (LONG * 10)[:size].strip()
        p = place(name, last)
        lines = _said(p)
        assert bool(p.start_label) == (last == LAST), "the premise: where its dates stand"
        assert " ".join(lines).startswith(f"{name} 58%"), lines
        (at,) = [line for line in lines if "58%" in line]
        assert not at.startswith("58%"), lines
        at_the_end += len(at.split("58%")[0].split()) == 1
    assert at_the_end, "the control: the number has drawn a word down with it"


def test_a_name_of_one_word_wider_than_the_chart_keeps_a_letter_with_its_number() -> None:
    for n in range(100, 420, 7):
        (p,) = _slide(_item("W" * n)).items
        lines = _said(p)
        assert "".join(lines).replace(" ", "").startswith("W" * n + "58%"), n
        (at,) = [line for line in lines if "58%" in line]
        assert at.startswith("W") and " 58%" in at, (n, lines)


def test_a_name_that_ends_in_blanks_or_is_none_has_one_blank_or_the_number_alone() -> None:
    assert op.with_percent("Pumps  ", "58%") == ("Pumps 58%", 5)
    assert op.with_percent("Pumps  ", "") == ("Pumps  ", 0)
    assert op.with_percent("", "58%") == ("58%", 0)


# ── the two switches ──────────────────────────────────────────────────────────────────────────


def _pair(**how: Any) -> Any:
    """A task on both sides, one PRIOR alone had, one CURRENT alone has."""
    was = [_item("Pumps", 20.0), _item("Pipes", 30.0, "2")]
    now = [_item("Pumps", 58.0, last=D(2026, 7, 31)), _item("Valves", 40.0, "3")]
    docs = [
        op.OnePagerDoc(
            f"{n}.xml", "Schedule", tuple(items), (), (), derived=SCHEDULE, uid_column="B"
        )
        for n, items in (("was", was), ("now", now))
    ]
    return oc.build_compare_layout(oc.compare_onepager_docs(*docs), TODAY, "T", "", **how)


def test_the_constant_writes_no_number_and_leaves_the_shading(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """R-A195-23: the byte proof's one constant."""
    assert op.PERCENT_NUMBERS is True
    shown = [_slide(_item("Pumps")), _pair()]
    monkeypatch.setattr(op, "PERCENT_NUMBERS", False)
    for on, off in zip(shown, [_slide(_item("Pumps")), _pair()], strict=True):
        assert [p.percent_label for p in on.items if p.uid == "1"] == ["58%"]
        assert not any(p.percent_label or "%" in p.label for p in off.items)
        assert {e.kind for e in on.legend} - {e.kind for e in off.legend} == {"percent"}
        assert [p.progress for p in off.items] == [p.progress for p in on.items]
        assert any(p.progress is not None for p in off.items)


def test_the_analysts_switch_takes_the_shading_too_and_keeps_the_check() -> None:
    done = _item("Pipes", 100.0, "2", part=1.0)
    for on, off in (
        (_slide(_item("Pumps"), done), _slide(_item("Pumps"), done, show_percent=False)),
        (_pair(), _pair(show_percent=False)),
    ):
        assert any(p.progress is not None for p in on.items)
        assert all(p.progress is None and p.progress_x is None for p in off.items)
        assert not any(p.percent_label for p in off.items)
        gone = {e.kind for e in on.legend} - {e.kind for e in off.legend}
        assert gone == {"progress", "percent"}
        assert [p.done for p in on.items] == [p.done for p in off.items]


def test_a_compared_row_has_its_current_number_and_a_removed_one_none() -> None:
    said = {p.name: (p.status, p.percent_label) for p in _pair().items}
    assert said == {
        "Pumps": (oc.SLIPPED, "58%"),
        "Pipes": (oc.REMOVED, ""),
        "Valves": (oc.ADDED, "40%"),
    }


def test_a_row_in_the_window_by_its_prior_outline_alone_has_no_number() -> None:
    """Its number is the current bar's, which is not on the slide."""
    was = _item("Pumps", 20.0, first=D(2026, 1, 5), last=D(2026, 2, 1))
    now = replace(was, start=D(2026, 9, 1), finish=D(2026, 10, 1), percent=58.0)
    docs = [
        op.OnePagerDoc("a.xml", "Schedule", (one,), (), (), derived=SCHEDULE, uid_column="B")
        for one in (was, now)
    ]
    window = (D(2026, 1, 1), D(2026, 3, 1))
    (p,) = oc.build_compare_layout(
        oc.compare_onepager_docs(*docs), TODAY, "T", "", window=window
    ).items
    assert p.x0 is None and p.percent_label == "" and "%" not in " ".join(_said(p))


# ── the deck cases ────────────────────────────────────────────────────────────────────────────

#: Every one of the 761 deck cases that the number changes: each holds a schedule's bar in progress.
CHANGED = {
    "c1-shaded-pair", "c2-change", "c2-negative", "c2-show-off", "c2-target-1000", "c2-target-255",
    "c2-target-unflagged", "c2-two-day-lengths", "c3-ssi-compare-window", "s1-data-date-3-1",
    "s1-data-date-3-10", "s2-floor", "s3-k-1-of-3-on-the-first-day-compare",
    "s3-k-1-of-3-on-the-first-day-timeline", "s3-k-2-of-3-a-day-past-the-first-day-compare",
    "s3-k-2-of-3-a-day-past-the-first-day-timeline", "s3-k-2-of-3-on-the-first-day-compare",
    "s3-k-2-of-3-on-the-first-day-timeline", "s3-k-2-of-4-on-the-first-day-compare",
    "s3-k-2-of-4-on-the-first-day-timeline",
    "s3-k-2-of-6-rounds-down-a-day-past-the-first-day-compare",
    "s3-k-2-of-6-rounds-down-a-day-past-the-first-day-timeline", "s4-before-the-window-compare",
    "s4-before-the-window-timeline", "s4-inside-the-window-compare",
    "s4-inside-the-window-timeline",
    "s4-past-the-window-compare", "s4-past-the-window-timeline", "t3-ssi-timeline-window",
}  # fmt: skip


def _in_progress(st: Any, page: str) -> bool:
    doc = st.onepager_current if page == "compare" else st.onepager
    return doc is not None and any(
        i.shape and i.percent is not None and 0 < i.percent < 100 for i in doc.items
    )


def test_only_the_deck_cases_that_hold_a_bar_in_progress_change_and_none_gains_a_slide(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """...and in those that do, no item is lost, no date moves and every bar keeps its length in
    days: what differs is the name's text, where things stand and the legend."""
    found = set()
    for case in pop.deck_cases():
        page = "compare" if case.kind == "compare" else "timeline"
        if not _in_progress(pop.session(case), page):
            continue
        found.add(case.ident)
        read = onepager_compare_deck if page == "compare" else onepager_deck
        decks = []
        for on in (True, False):
            monkeypatch.setattr(op, "PERCENT_NUMBERS", on)
            decks.append(read(pop.session(case), pop.today(case)))
        with_it, without = decks
        assert with_it is not None and without is not None
        assert len(with_it.pages) == len(without.pages), case.ident

        def facts(deck: Any) -> list[tuple[Any, ...]]:
            keys = ("uid", "name", "start", "finish", "current_start", "current_finish", "status")
            return sorted(
                tuple(str(getattr(p, k, "")) for k in keys) for lay in deck.pages for p in lay.items
            )

        assert facts(with_it) == facts(without), case.ident
        assert any(p.percent_label for lay in with_it.pages for p in lay.items), case.ident
        assert not any(p.percent_label for lay in without.pages for p in lay.items), case.ident
    assert found == CHANGED and len(found) == 29
