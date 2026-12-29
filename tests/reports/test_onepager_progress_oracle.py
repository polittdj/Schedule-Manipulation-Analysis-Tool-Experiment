"""LODESTAR 2.5, sub-stage D2b: the page oracle's teeth for THE FINISHED PART AND THE SLACK RUN.

``page_space_oracle.py`` judges the finished part of a bar (``progress`` / ``progress_x`` /
``done_part``), its legend entry, the driving-slack run and its legend entry with six fault kinds
(``PROGRESS_FAULT_KINDS``). ``test_onepager_page_space.py`` proves every schedule case of the
population CLEAN under them; this module proves each kind can FAIL: every twin below is one CLEAN
case of ``page_space_population.schedule_cases()`` with ONE item or legend entry changed by
``dataclasses.replace`` — the case is asserted clean first, so the fault is the change's.

Every expected x here is the TEST's own arithmetic on the slide's ``t0`` / ``t1`` / ``x0`` /
``x1`` and the item's dates (``x(d) = x0 + (d - t0).days / (t1 - t0).days * (x1 - x0)``), never a
call of the layout or of the oracle's rule. Each test was seen red first on the oracle before
D2b's rules (the kinds did not exist), and the six mutants of the builder's notes are red by the
names their docstrings give.
"""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import replace
from typing import Any

import pytest

from reports import page_space_oracle as oracle
from reports import page_space_population as pop
from reports.page_space_oracle import Expect, advisories, faults
from reports.page_space_painters import LODESTAR_ROLES, dom_scene
from schedule_forensics.reports import onepager as op

TWINS = ("progress_field", "progress_x", "progress_legend", "summary_shaded")
SLACK = ("slack_text", "slack_legend")
MINUS = "\u2212"


# ── reading a case ────────────────────────────────────────────────────────────────────────────


def _clean(ident: str) -> tuple[Any, Expect]:
    """A schedule case's layout and expectation — asserted CLEAN, so a twin's fault is its own."""
    (case,) = [c for c in pop.schedule_cases() if c.ident == ident]
    lay, expect = pop.build_schedule(case)
    assert faults(lay, expect=expect) == [], ident
    return lay, expect


def _item(lay: Any, uid: str) -> Any:
    (found,) = [p for p in lay.items if p.uid == uid]
    return found


def _twin(lay: Any, uid: str, **over: Any) -> Any:
    """``lay`` with the item ``uid`` changed — the one break a twin makes."""
    return replace(lay, items=[replace(p, **over) if p.uid == uid else p for p in lay.items])


def _kinds(lay: Any, expect: Expect | None = None) -> set[str]:
    return {f.kind for f in faults(lay, expect=expect)}


def _x(lay: Any, day: dt.date) -> float:
    """The TEST's own x of a day on the slide's scale."""
    t0, t1 = dt.date.fromisoformat(lay.t0), dt.date.fromisoformat(lay.t1)
    return float(lay.x0 + (day - t0).days / (t1 - t0).days * (lay.x1 - lay.x0))


def _legend(lay: Any, *, drop: str = "", kind_of: tuple[str, str] = ("", "")) -> Any:
    """``lay`` with the legend entries of kind ``drop`` taken out, or the first entry of kind
    ``kind_of[0]`` re-kinded ``kind_of[1]`` (in its own place: no new text to overlap)."""
    out, renamed = [], False
    for e in lay.legend:
        if e.kind == drop:
            continue
        if not renamed and e.kind == kind_of[0]:
            e, renamed = replace(e, kind=kind_of[1]), True
        out.append(e)
    return replace(lay, legend=out)


# ── the kinds ─────────────────────────────────────────────────────────────────────────────────


def test_the_progress_kinds_are_faults_not_advisories() -> None:
    """The six kinds are FAULTS (a slide carrying one fails), none an advisory; the two done
    glyphs are kinds of their own, which the overlap sweep skips."""
    assert (*TWINS, *SLACK) == oracle.PROGRESS_FAULT_KINDS
    assert set(oracle.PROGRESS_FAULT_KINDS) <= set(oracle.FAULT_KINDS)
    assert not set(oracle.PROGRESS_FAULT_KINDS) & set(oracle.ADVISORY_KINDS)
    # lead note: ``== 38 + 6`` until LODESTAR 2.9's four of a split bar (``SPLIT_FAULT_KINDS``)
    # lead note: ``== 38 + 6 + 4`` until LODESTAR 2.10's six of a chosen timeline
    assert len(oracle.FAULT_KINDS) == len(set(oracle.FAULT_KINDS)) == 38 + 6 + 4 + 6
    assert oracle.DONE_KINDS == ("done-span", "done-mark")


# ── progress_x: the oracle's own arithmetic from the done part ─────────────────────────────────


def test_progress_x_a_span_drawn_from_the_percent_is_named() -> None:
    """LAW 2 / ruling 24: S1's UID 1 is 60 % complete and its done part is 3 / 7 (Stop 3/5 17:00 on
    a 3/2-3/9 bar). A span ending at 60 % of the bar — percent x length, the rule that is NOT MS
    Project's — is named ``progress_x``, and nothing else."""
    lay, expect = _clean("s1-data-date-3-1")
    p = _item(lay, "1")
    assert p.progress == 60.0 and p.done_part == 0.428571
    a = _x(lay, dt.date(2026, 3, 2))
    b = max(_x(lay, dt.date(2026, 3, 9)), a + 3)
    assert _kinds(_twin(lay, "1", progress_x=a + 0.60 * (b - a)), expect) == {"progress_x"}


def test_progress_x_a_whole_bar_short_of_its_end_is_named() -> None:
    """S5: a complete bar 3/2-3/16 under a window from 3/16 is RELOCATED to ``(x0, x0 + 3)``.
    ``a + 1.0 * (b - a)`` is ``x(3/16)`` = the window's left edge = the drawn LEFT end, 3 pt short
    of the drawn right end: named (a whole bar ends EXACTLY at ``x1``)."""
    lay, expect = _clean("s5-complete-relocated")
    p = _item(lay, "1")
    assert p.done_part == 1.0 and p.progress_x == p.x1 == p.x0 + 3
    a = _x(lay, dt.date(2026, 3, 2))
    b = max(_x(lay, dt.date(2026, 3, 16)), a + 3)
    short = a + 1.0 * (b - a)
    assert short == p.x0 < p.x1
    assert _kinds(_twin(lay, "1", progress_x=short), expect) == {"progress_x"}


@pytest.mark.parametrize("slide", ["timeline", "compare"])
def test_progress_x_a_sliver_on_the_windows_first_day_is_named(slide: str) -> None:
    """S3, A176's L-16: a 3-day bar 3/2-3/5 done through day 2 (k 2 of 3, 0.666667) under a window
    opening on 3/4 — day 2: the done point IS the window's first day, so nothing is drawn. The
    sliver the sixth decimal would draw (0.666667 * 3 = 2.000001 days: 1.4e-5 pt) is named
    ``progress_x`` — on the Timeline and on the Compare slide's CURRENT bar. Red under M2 (``>=``)
    turned the other way: there it is the CLEAN case that fails."""
    lay, expect = _clean(f"s3-k-2-of-3-on-the-first-day-{slide}")
    p = _item(lay, "1")
    assert p.done_part == 0.666667 and p.progress_x is None
    twin = _twin(lay, "1", progress_x=p.x0 + 1.4e-5, progress=50.0)
    assert "progress_x" in _kinds(twin, expect) <= {"progress_x", "progress_legend"}


def test_progress_x_a_span_ignoring_the_floor_is_named() -> None:
    """S2, THE FLOOR: a 2-day bar on a 2-year slide is ~2.18 pt, drawn 3 pt; done 1 day of 2
    (0.5). The span ends at ``a + 0.5 * 3`` on the FLOORED bar; one that ignores the floor —
    ``a + 0.5 * (x(3/4) - a)`` — is named. Red under M1 (no floor) turned the other way."""
    lay, expect = _clean("s2-floor")
    p = _item(lay, "1")
    a, xf = _x(lay, dt.date(2026, 3, 2)), _x(lay, dt.date(2026, 3, 4))
    assert xf - a < 3 and p.x1 - p.x0 == pytest.approx(3.0) and p.done_part == 0.5
    assert abs(p.progress_x - (a + 0.5 * 3)) < 1e-9  # the clean case: the floored bar
    assert _kinds(_twin(lay, "1", progress_x=a + 0.5 * (xf - a)), expect) == {"progress_x"}


def test_progress_x_a_span_off_by_more_than_a_millionth_of_a_point_is_named() -> None:
    """NUMBERS, the 1e-6-pt tolerance from BOTH sides (D2b-fix-v2, defect 1). S1's UID 1 (3/2-3/9
    on a 3/1-4/1 slide, x 112..944, done part 0.428571) ends its span at the TEST's
    ``a + 0.428571 * (b - a)`` = 138.838710 + 0.428571 * 187.870968 = 219.354758. A span 1e-5 pt
    past it is named ``progress_x`` (silent under a 0.01-pt tolerance, mutant O1); one 5e-7 pt past
    it is clean (named under a 1e-7-pt tolerance, mutant O1b)."""
    lay, expect = _clean("s1-data-date-3-1")
    p = _item(lay, "1")
    a = _x(lay, dt.date(2026, 3, 2))  # 112 + 1/31 * 832 = 138.838710
    b = max(_x(lay, dt.date(2026, 3, 9)), a + 3)  # 112 + 8/31 * 832 = 326.709677
    want = a + 0.428571 * (b - a)
    assert abs(want - 219.354758) < 1e-6 and abs(p.progress_x - want) < 1e-9
    assert _kinds(_twin(lay, "1", progress_x=want + 1e-5), expect) == {"progress_x"}
    assert _kinds(_twin(lay, "1", progress_x=want - 1e-5), expect) == {"progress_x"}
    assert _kinds(_twin(lay, "1", progress_x=want + 5e-7), expect) == set()


@pytest.mark.parametrize(
    ("ident", "uid"), [("s5-complete-relocated", "1"), ("s1-data-date-3-1", "4")]
)
def test_progress_x_a_whole_bar_a_billionth_short_of_its_end_is_named(ident: str, uid: str) -> None:
    """NUMBERS (D2b-fix-v2, defect 2): a done part of 1 ends EXACTLY at the drawn right end
    ``x1`` (``==``), not within the 1e-6-pt tolerance. S5's relocated complete bar (x 112..115) and
    S1's complete UID 4 (3/23-3/27, x 702.451613..809.806452) with ``progress_x = x1 - 1e-9`` —
    inside every tolerance, short of the end — are named ``progress_x`` (silent when the exactness
    test is dropped, mutant O2)."""
    lay, expect = _clean(ident)
    p = _item(lay, uid)
    assert p.done_part == 1.0 and p.progress_x == p.x1
    short = p.x1 - 1e-9
    assert short != p.x1 and p.x1 - short < 1e-6
    assert _kinds(_twin(lay, uid, progress_x=short), expect) == {"progress_x"}


# ── progress_field ────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("what", ["milestone", "risk", "removed"])
def test_progress_field_a_span_on_a_milestone_a_risk_or_a_removed_row_is_named(what: str) -> None:
    """C1: a finished part on its CURRENT milestone (UID 5), on a risk (UID 1 re-kinded), or on its
    REMOVED row (UID 4: no current bar — only its ghost) is ``progress_field``."""
    lay, expect = _clean("c1-shaded-pair")
    if what == "milestone":
        p = _item(lay, "5")
        assert p.milestone and p.done_part is None
        twin = _twin(lay, "5", progress=50.0, progress_x=p.x0, done_part=0.5)
    elif what == "risk":
        assert _item(lay, "1").progress_x is not None
        twin = _twin(lay, "1", kind="risk")
    else:
        p = _item(lay, "4")
        assert p.status == "removed" and p.x0 is None and p.ghost_x1 is not None
        twin = _twin(lay, "4", progress=40.0, progress_x=p.ghost_x1)
    assert "progress_field" in _kinds(twin, expect)


def test_progress_field_progress_without_its_x_and_above_100_are_named() -> None:
    """S1's UID 1: a percent stated with no span (``progress`` set, ``progress_x`` None) and a
    percent over 100 are ``progress_field``; the second alone (its x is right) is nothing else."""
    lay, expect = _clean("s1-data-date-3-1")
    assert "progress_field" in _kinds(_twin(lay, "1", progress_x=None), expect)
    assert _kinds(_twin(lay, "1", progress=150.0), expect) == {"progress_field"}


@pytest.mark.parametrize("part", [0.0, 1.000001], ids=["zero", "past-one"])
def test_progress_field_a_done_part_of_zero_or_past_one_is_named(part: float) -> None:
    """A done part lies in ``(0, 1]`` — BOTH bounds pinned. S1's UID 1 (bar 3/2-3/9, part
    0.428571) is given a part of ``0.0`` with its span at ``x0`` (``a + 0 * (b - a)`` = x(3/2):
    A176's addendum defect B, a zero-width span) and a part of ``1.000001`` with its span at
    ``x1`` (what any part ``>= 1`` draws). Each is CONSISTENT for ``progress_x``, so only
    ``progress_field`` names it. The bounds themselves are legal: UID 4 of the same clean case
    carries exactly ``1.0``. Red under OB10 (``0 <= done_part``) by ``[zero]``, under OB10b (no
    ``<= 1``) by ``[past-one]``."""
    lay, expect = _clean("s1-data-date-3-1")
    p = _item(lay, "1")
    assert p.done_part == 0.428571 and abs(p.x0 - _x(lay, dt.date(2026, 3, 2))) < 1e-9
    assert _item(lay, "4").done_part == 1.0
    twin = _twin(lay, "1", done_part=part, progress_x=p.x0 if part == 0.0 else p.x1)
    assert _kinds(twin, expect) == {"progress_field"}


# ── summary_shaded (ADR-0598) ───────────────────────────────────────────────────────────────


def test_summary_shaded_a_shaded_summary_is_named() -> None:
    """C1's UID 6 ("Activity 6") is a COMPLETE SUMMARY: dark whole. Given a done part of a half, or
    none, with the span and the percent that go with it — CONSISTENT for ``progress_x`` — only
    ``summary_shaded`` names it, and only with the expectation that says what the FILE gives.

    Lead note (2026-12-28, ADR-0598): WAS "never shaded" (A176's L-1), and the twin a whole bar."""
    lay, expect = _clean("c1-shaded-pair")
    p = _item(lay, "6")
    assert p.name == "Activity 6" and p.done_part == 1.0 and expect.summaries == (("6", 1.0),)
    for part, end, percent in ((0.5, (p.x0 + p.x1) / 2, 100.0), (None, None, None)):
        twin = _twin(lay, "6", done_part=part, progress_x=end, progress=percent)
        assert _kinds(twin, expect) == {"summary_shaded"}
        assert faults(twin) == []


# ── progress_legend ───────────────────────────────────────────────────────────────────────────


def test_legend_a_shaded_bar_with_no_entry_and_an_entry_with_nothing_shaded_are_named() -> None:
    """S1 shades four bars: without its "Shaded" legend entry it is ``progress_legend``. S7 shades
    nothing: an entry of that kind there is ``progress_legend`` too. (The entry's WORDS are the
    operator's one constant and are not checked.)"""
    lay, expect = _clean("s1-data-date-3-1")
    assert [e.kind for e in lay.legend].count("progress") == 1
    assert _kinds(_legend(lay, drop="progress"), expect) == {"progress_legend"}
    lay, expect = _clean("s7-extras")
    assert all(p.progress_x is None for p in lay.items)
    twin = _legend(lay, kind_of=("activity", "progress"))
    assert _kinds(twin, expect) == {"progress_legend"}


# ── the data date (plan10 [P10T-02]) ──────────────────────────────────────────────────────────


@pytest.mark.parametrize("ident", ["s1-data-date-3-1", "s1-data-date-3-10"])
def test_shading_past_the_data_date_is_no_fault(ident: str) -> None:
    """A finished part past the data date is what the file says (a Stop after the status date —
    three such tasks on each side of the committed SSI pair): NO rule reads the data date against
    the span. S1 at 3/1 has every span right of the data-date line (``today_x`` is the chart's
    left edge); at 3/10 UID 1's span ends before it and UID 2's past it. Both slides are clean.
    Red under M6 (a rule ``progress_x > today_x``)."""
    lay, expect = _clean(ident)
    assert lay.today_x is not None
    past = [p.uid for p in lay.items if p.progress_x is not None and p.progress_x > lay.today_x]
    assert past  # non-vacuous: something IS shaded past the data date
    if ident.endswith("3-10"):
        assert _item(lay, "1").progress_x < lay.today_x < _item(lay, "2").progress_x
    assert faults(lay, expect=expect) == []


# ── the slack run (NUMBERS, LAW 1) ────────────────────────────────────────────────────────────


def test_slack_text_an_ascii_minus_is_named() -> None:
    """C2 negative's runs carry U+2212; the same run with the ASCII hyphen is ``slack_text`` (the
    two are one advance wide in the mono face: nothing else moves). Red under M4."""
    lay, expect = _clean("c2-negative")
    p = _item(lay, "3")
    assert p.slack == f"DS {MINUS}2.00 d (was 0.00 d, {MINUS}2.00 d)"
    twin = _twin(lay, "3", slack=p.slack.replace(MINUS, "-"))
    assert _kinds(twin, expect) == {"slack_text"}


def test_slack_text_was_plus_change_off_by_two_cents_is_named() -> None:
    """C2 change's UID 2 reads ``DS 2.00 d (was 1.00 d, +1.00 d)``. Each figure is rounded alone, so
    ``was + change`` may miss ``now`` by 0.01 (3 minutes against 1 on an 8-hour day: ``0.01 d (was
    0.00 d, +0.00 d)``) — NOT named; by 0.02 it is."""
    lay, expect = _clean("c2-change")
    assert _item(lay, "2").slack == "DS 2.00 d (was 1.00 d, +1.00 d)"
    off_by_one = _twin(lay, "2", slack="DS 2.00 d (was 1.00 d, +1.01 d)")
    assert faults(off_by_one, expect=expect) == []
    off_by_two = _twin(lay, "2", slack="DS 2.00 d (was 1.00 d, +1.02 d)")
    assert _kinds(off_by_two, expect) == {"slack_text"}


def test_slack_text_two_targets_are_named() -> None:
    """One target per slide: C2 change's UID 3 also reading ``DS 0.00 d (target)`` is named."""
    lay, expect = _clean("c2-change")
    assert [p.slack.endswith("(target)") for p in lay.items].count(True) == 1
    assert _kinds(_twin(lay, "3", slack="DS 0.00 d (target)"), expect) == {"slack_text"}


def test_slack_text_a_run_on_a_removed_row_a_risk_or_a_timeline_item_is_named() -> None:
    """A run only on a Compare row with a CURRENT side that is not a risk: on C1's REMOVED row, on
    a C2 row re-kinded a risk and on a Timeline item (S1) it is ``slack_text``."""
    lay, expect = _clean("c1-shaded-pair")
    assert "slack_text" in _kinds(_twin(lay, "4", slack="DS 1.00 d"), expect)
    lay, expect = _clean("c2-change")
    assert "slack_text" in _kinds(_twin(lay, "2", kind="risk"), expect)
    lay, expect = _clean("s1-data-date-3-1")
    assert "slack_text" in _kinds(_twin(lay, "1", slack="DS 1.00 d"), expect)


def test_slack_legend_a_run_with_no_legend_entry_is_named() -> None:
    """C2 change draws runs: without its ``DS: driving slack to …`` entry it is ``slack_legend``."""
    lay, expect = _clean("c2-change")
    assert _kinds(_legend(lay, drop="slack"), expect) == {"slack_legend"}


def test_slack_legend_an_entry_with_no_name_is_named() -> None:
    """LAW 1 / RA-04: the entry names the target — by its name while drawn, else ``Unique ID N``;
    ``DS: driving slack to  (working days)`` (an undrawn target's empty name) is named."""
    lay, expect = _clean("c2-change")
    blank = "DS: driving slack to  (working days)"
    legend = [replace(e, label=blank) if e.kind == "slack" else e for e in lay.legend]
    assert _kinds(replace(lay, legend=legend), expect) == {"slack_legend"}
    lay, expect = _clean("c2-target-unflagged")
    (entry,) = [e.label for e in lay.legend if e.kind == "slack"]
    assert entry == "DS: driving slack to Unique ID 4 (working days)"  # and clean, above


def test_slack_legend_an_entry_naming_only_spaces_is_named() -> None:
    """LAW 1 / RA-04, the NON-BLANK test (D2b-fix-v2, defect 3): ``DS: driving slack to    (working
    days)`` — a name of three spaces — passes the entry's pattern (checked here with the TEST's own
    copy of it), so only the blank-name check can name it: ``slack_legend`` (silent when that check
    is dropped, mutant O4)."""
    lay, expect = _clean("c2-change")
    spaces = "DS: driving slack to " + "   " + " (working days)"
    m = re.match(r"^DS: driving slack to (.+) \(working days\)$", spaces)
    assert m is not None and m.group(1) == "   "
    legend = [replace(e, label=spaces) if e.kind == "slack" else e for e in lay.legend]
    assert _kinds(replace(lay, legend=legend), expect) == {"slack_legend"}


def test_slack_text_a_slack_run_that_crosses_the_next_item_is_named(two_per_row: None) -> None:
    """The run is part of its label's box. C1, two tasks a row (lead note: a slide this small draws
    one since LODESTAR 2.9, and has no neighbour to cross), holds on row 0 UID 1 (its label from
    x 347) and, to its right, the milestone UID 5 at x 615 with its label: a 59-character run —
    REGEX-VALID, with
    ``was + change == now``, so ``slack_text`` cannot be what names it — reaches them, and a BOX
    kind names it. Red under M5 (the box ignores the run). (C2's rows hold one item each: no
    neighbour beside any label.)"""
    lay, expect = _clean("c1-shaded-pair")
    one, five = _item(lay, "1"), _item(lay, "5")
    assert one.row == five.row == 0 and one.label_x < five.x0
    run = "DS 100000000000000.00 d (was 100000000000000.00 d, +0.00 d)"
    assert len(run) == 59
    found = _kinds(_twin(lay, "1", slack=run), expect)
    assert found & {"text_on_text", "label_on_glyph"} and "slack_text" not in found


def _painted_texts(lay: Any, *, with_slack: bool = True) -> list[dict[str, Any]]:
    """What a LODESTAR painter's ``<text>`` elements would report (``SVG_TEXTS``' shape): boxes and
    classes from the oracle's scene, but each LABEL's text COMPOSED from the layout's own fields
    as a painter writes it — its line(s), then ``" " + delta``, then ``" " + slack`` after the
    last line — never copied from the model (a copy agrees with any model)."""
    cls_of = {role: cls for cls, role in LODESTAR_ROLES.items()}
    lines_of: dict[str, list[str]] = {}
    for i, p in enumerate(lay.items):
        lines = list(p.lines) or [p.label]
        if p.delta:
            lines[-1] += " " + p.delta
        if p.slack and with_slack:
            lines[-1] += " " + p.slack
        lines_of[f"item:{i}"] = lines
    seen: dict[str, int] = {}
    out = []
    for b in oracle.scene(lay).texts:
        text = b.text
        if b.role == "label":
            n = seen.get(b.owner, 0)
            seen[b.owner] = n + 1
            text = lines_of[b.owner][n]
        group = ["lss-dd"] if b.role == "caption" else []
        cls = [] if b.role == "caption" else [cls_of[b.role]]
        baseline = b.y1 - oracle.DESCENT * b.pt
        out.append(
            {
                "cls": cls,
                "group": group,
                "text": text,
                "x0": b.x0,
                "x1": b.x1,
                "y": baseline,
                "pt": b.pt,
                "squeezed": False,
                "nat": b.x1 - b.x0,
                "rotated": False,
                "box": [b.x0, b.y0, b.x1, b.y1],
                "face": "",
                "weight": "",
                "shown": True,
            }
        )
    return out


def test_a_painter_that_drops_the_slack_run_is_named_by_dom_scene() -> None:
    """``dom_scene`` holds a painted label to the model's box text, run included: C2 change's
    labels as a painter composes them from the layout's fields agree with the model; a painter
    that draws each label WITHOUT its slack run is named once per run. Red under M5 in BOTH
    halves (the model's box then lacks the run the composed label carries)."""
    lay, _expect = _clean("c2-change")
    runs = [p.uid for p in lay.items if p.slack]
    assert len(runs) == 4
    assert dom_scene(lay, _painted_texts(lay), LODESTAR_ROLES).problems == []
    problems = dom_scene(lay, _painted_texts(lay, with_slack=False), LODESTAR_ROLES).problems
    assert len(problems) == len(runs) and all(s.startswith("('label', ") for s in problems)
    assert all(" DS " in s for s in problems)


# ── the done glyphs ───────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    "ident", ["s1-data-date-3-1", "c1-shaded-pair", "s4-inside-the-window-timeline"]
)
def test_the_done_glyphs_are_inside_their_bar_and_skipped_by_the_sweep(ident: str) -> None:
    """One ``done-span`` per shaded item, from its bar's left end to ``progress_x``; a ``done-mark``
    (1 pt, ending at ``progress_x``) exactly when the span stops short of the bar's right end; both
    the bar's height, inside it, and right after it among the item's shapes (so no fault that
    names an item's FIRST shape changes). S4's label stands INSIDE its bar, over its span: no
    ``label_on_own_glyph`` — and the same scene with the span re-kinded an ordinary shape of its
    own does raise it (the overlap is real; the sweep's skip is what keeps it quiet)."""
    lay, _expect = _clean(ident)
    sc = oracle.scene(lay)
    for i, p in enumerate(lay.items):
        mine = [g for g in sc.glyphs if g.owner == f"item:{i}"]
        spans = [g for g in mine if g.kind == "done-span"]
        marks = [g for g in mine if g.kind == "done-mark"]
        if p.progress_x is None:
            assert not spans and not marks
            continue
        bars = [g for g in mine if g.kind == "bar"]
        assert len(bars) == len(spans) == 1
        bar, span = bars[0], spans[0]
        assert mine.index(span) == mine.index(bar) + 1
        assert (span.x0, span.y0, span.x1, span.y1) == (bar.x0, bar.y0, p.progress_x, bar.y1)
        assert len(marks) == (1 if p.progress_x < p.x1 else 0)
        for m in marks:
            assert (m.x0, m.x1) == (max(bar.x0, p.progress_x - 1.0), p.progress_x)
            assert (m.y0, m.y1) == (bar.y0, bar.y1) and mine.index(m) == mine.index(span) + 1
    assert "label_on_own_glyph" not in {f.kind for f in advisories(lay)}
    if ident.startswith("s4"):
        (p,) = lay.items
        assert p.inside and p.label_x < p.progress_x
        plain = [replace(g, kind="ghost") if g.kind == "done-span" else g for g in sc.glyphs]
        notes = oracle.judge(replace(sc, glyphs=plain))[1]
        assert "label_on_own_glyph" in {f.kind for f in notes}


# ── the hand corner (S6): no file can carry it ────────────────────────────────────────────────


def test_the_hand_corner_is_judged_clean_in_whole_days() -> None:
    """THE ONE CORNER [RA-07] (A176's L-2 / L-16): a 3-pt-floored bar cut at the window's LEFT
    edge. Two calendar days 3/1-3/2 under a 365-day window from 3/2 (the cut: 1 day), done part
    0.9 — built by hand: under L-15 a file's part of a bar this short is 0 or 1 at whole days, so
    no MSPDI carries it. In days its done point is ``0.9 * 1`` -> day 1 (half up), NOT past the
    window's first day (1): nothing shaded, no legend entry — and the oracle, deciding in whole
    days from ``t0``, finds the slide clean. Red under M2 (``>=`` at the cut) by this name."""
    window: op.Window = (dt.date(2026, 3, 2), dt.date(2027, 3, 1))  # 365 days
    it = op.OnePagerItem(
        "Lane A",
        "Corner",
        dt.date(2026, 3, 1),
        dt.date(2026, 3, 2),
        2,
        uid="7",
        percent=50.0,
        shape="task",
        done_part=0.9,
    )
    lay = op.build_layout([it], dt.date(2026, 6, 1), "t", window=window)
    (p,) = lay.items
    a, b = _x(lay, it.start), _x(lay, it.finish)
    assert b - a < 3 and it.start < window[0] and lay.t0 == "2026-03-02"
    assert p.done_part == 0.9 and p.progress_x is None
    assert "progress" not in [e.kind for e in lay.legend]
    assert faults(lay, expect=Expect(("Lane A",), (("Lane A", "Corner"),), "t")) == []


# ── L-16's tie: a done point exactly half a day past the cut rounds UP ─────────────────────────


@pytest.mark.parametrize(
    ("part", "days", "cut", "span"),
    [(0.625, 4, 2, 364), (0.7, 15, 10, 356)],
    ids=["0.625-of-4-days-cut-2", "0.7-of-15-days-cut-10"],
)
def test_progress_x_a_done_point_half_a_day_past_the_cut_rounds_up(
    part: float, days: int, cut: int, span: int
) -> None:
    """A176's L-16: a left-cut bar's done point is decided at its NEAREST whole day, HALF UP. A bar
    from 3/1 of ``days`` days under a window opening ``cut`` days later (to 2027-03-01, so
    ``t1`` 2027-03-02 and ``span`` days on the slide) carries a hand part whose done point is
    EXACTLY half a day past the cut:

    - ``0.625 * 4 = 2.5`` days — 0.625 is 5/8, exact in binary, so the float product is 2.5 too;
      half up -> day 3 > cut 2: SHOWN.
    - ``0.7 * 15 = 10.5`` days in decimal — half up -> day 11 > cut 10: SHOWN. The float 0.7 is
      0.69999999999999995559...; times 15 it is 10.49999999999999933387..., 6.7e-16 below 10.5,
      under half the spacing of doubles there (2**-49 / 2 = 8.9e-16), so the float product
      ``0.7 * 15`` is exactly 10.5 and the product's ``int(10.5 + 0.5)`` is 11. Judged on the
      binary value (``Decimal(0.7)``) it would be 10.4999... -> day 10 -> nothing.

    Either way the span ends at ``a + part * (b - a)`` = ``X0 + (part * days - cut) / span *
    (X1 - X0)`` = ``112 + 0.5 / span * 832`` (``112 + 416/364`` = 113.142857...,
    ``112 + 416/356`` = 113.168539...). The slide is CLEAN; the same slide drawing NOTHING there
    (no span, no legend entry) is named ``progress_x``.

    Only a HAND-MADE record reaches a tie: a file's part is ``round(k / days, 6)`` (L-15a), so
    ``part * days`` lies within ``5e-7 * days`` of the whole day k — never half a day off for a
    bar under 1,000,000 days (L-16's stated limit) — while the reader checks no part against its
    dates (brief item 8). Red under OB3 (``ROUND_HALF_EVEN``: 2.5 -> 2, 10.5 -> 10) by both ids,
    and under OB3b (``Decimal(part)``, the binary value) by ``[0.7-of-15-days-cut-10]``."""
    start = dt.date(2026, 3, 1)
    window: op.Window = (start + dt.timedelta(days=cut), dt.date(2027, 3, 1))
    it = op.OnePagerItem(
        "Lane A",
        "Tie",
        start,
        start + dt.timedelta(days=days),
        2,
        uid="7",
        percent=50.0,
        shape="task",
        done_part=part,
    )
    lay = op.build_layout([it], dt.date(2026, 6, 1), "t", window=window)
    (p,) = lay.items
    t0, t1 = dt.date.fromisoformat(lay.t0), dt.date.fromisoformat(lay.t1)
    assert (t0, (t1 - t0).days, lay.x0, lay.x1) == (window[0], span, 112.0, 944.0)
    assert p.done_part == part and p.progress_x is not None
    assert abs(p.progress_x - (112 + 0.5 / span * 832)) < 1e-9
    expect = Expect(("Lane A",), (("Lane A", "Tie"),), "t")
    assert faults(lay, expect=expect) == []
    bare = _legend(_twin(lay, "7", progress_x=None, progress=None), drop="progress")
    assert _kinds(bare, expect) == {"progress_x"}
