"""Invariant P1 (ADR-0545, D6): nothing flows off the page, nothing overlaps — on EVERY slide.

The operator's fourth ask of 2026-11-30. A seeded population of 324 Timeline lists and 324
Compare pairs (``page_space_population.py`` — the product's own six-row template pair, long and
one-word swimlane names, all-capitals, dense lists, many swimlanes, edge clusters, full-span
bars, renames, long file names) goes through the real intake and the page's own layout, and
every slide is judged by the INDEPENDENT oracle (``page_space_oracle.py``), which reads only the
fields a layout emits and sizes every string from the committed advance tables.

RED ON PURPOSE when it was written (2026-11-30, on main's tree at f9b2a466): 314 of the 324
Timeline slides and 321 of the 324 Compare slides carried a fault — the counts per class are in
the stage's handover note and in ADR-0545. Nothing here is marked xfail: the layout stage turns
it green, class by class, and each class is its own test so the progress has names.

A check that has never failed has proven nothing, and ten of the fault classes are (correctly)
absent from the pristine population — so the second half of this module builds ONE slide by
hand that the oracle passes, breaks it one way at a time, and requires each break to be named:
an off-slide box, two crossing labels, an ellipsised swimlane line, a band below the legend, and
every other class the oracle knows.

THE PAGE (ADR-0546, LODESTAR 2.3 — stage S0a). The operator may ask for one of two pages, and
the plan attack found this module blind to which: with only the layout's ``W`` and ``H`` changed
to 1224 x 792 the 648 slides above had ZERO faults. The third part of this module is the proof
of the oracle's answer — nothing supplied (a layout that does not emit its page, a zone or a
size is ``field_missing``; an expectation cannot be built without the page that was asked for),
and six rules that tie a zone to the page the layout says it is on, R1 to R6
(``oracle.PAGE_KINDS``). Each rule has slides built BY HAND: a clean 16:9 slide, a clean
11 x 17 slide and a clean Timeline (green), and one break per rule that is red by that rule's
name. The population is judged at 16:9 (above) and, once the session carries the page size, at
11 x 17 — asked for the way the operator asks, by the session's setting, never by a patch.
"""

from __future__ import annotations

import ast
import copy
import dataclasses
import datetime as dt
import hashlib
import re
import string
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest

import schedule_forensics
from reports import deck_oracle as decks
from reports import page_space_oracle as oracle
from reports import page_space_painters as painters
from reports import page_space_population as pop
from reports.page_space_oracle import Expect, Fault, advisories, by_kind, faults, segmentation
from schedule_forensics.reports import onepager as product_layout
from schedule_forensics.web import onepager_actions as product_actions

SLIDES = ("timeline", "compare")
_N = {"timeline": pop.N_TIMELINE, "compare": pop.N_COMPARE}
#: What the 16:9 population ASKED for beyond its rows, tallied as it is judged (``found``).
ASKED: Counter[str] = Counter()

# ── the population itself ─────────────────────────────────────────────────────────────────────


def test_the_population_is_the_one_the_contract_asks_for() -> None:
    timeline, compare = pop.timeline_cases(), pop.compare_cases()
    assert len(timeline) >= 300 and len(compare) >= 300
    assert len({c.ident for c in (*timeline, *compare)}) == len(timeline) + len(compare)
    # the operator's own six rows, three swimlanes — as a list and as the example pair
    lanes = ["Flight Manifests", "Dallas", "Crew Life"]
    for cases in (timeline, compare):
        template = [c for c in cases if "template" in c.traits]
        assert len(template) >= 10, "one template case per profile round, at varied data dates"
        assert all(len(c.rows) == 6 for c in template)
        assert all(list(dict.fromkeys(r[1] for r in c.rows)) == lanes for c in template)
        assert len({c.today for c in template}) >= 10
    assert all(len(c.prior) == 6 for c in compare if "template" in c.traits)
    # the named hard cases are really in it
    assert len(pop.LANE_90) == 90 and [len(w) for w in pop.WORD_40] == [40, 40]
    assert all(" " not in w for w in pop.WORD_40)
    for cases in (timeline, compare):
        names = {r[1] for c in cases for r in c.rows}
        assert pop.LANE_90 in names and set(pop.WORD_40) <= names
        assert sum(1 for n in names if n.isupper() and len(n) > 12) >= 100  # all-capitals
        assert sum(1 for n in names if len(n) >= 60) >= 100
        assert sum(1 for n in names if " " not in n and len(n) >= 18) >= 30  # one long word
        assert max(len(c.rows) for c in cases) >= 150 and min(len(c.rows) for c in cases) <= 3
        assert max(len({r[1] for r in c.rows}) for c in cases) >= 40  # past 40 swimlanes
        assert sum(1 for c in cases if len(c.files[-1]) >= 60) >= 40  # long file names
        assert max(len(r[2]) for c in cases for r in c.rows) >= 100  # long task names
        edge = [c for c in cases if "edge" in c.traits]
        full = [c for c in cases if "full-span" in c.traits]
        assert len(edge) >= 40 and len(full) >= 40
        for c in full[:10]:
            t0, t1 = min(r[3] for r in c.rows), max(r[4] for r in c.rows)
            assert any(r[3] == t0 and r[4] == t1 for r in c.rows), c.ident
        assert sum(1 for c in cases if c.risks) >= 20 and sum(1 for c in cases if c.links) >= 20
    renamed = moved = reordered = 0
    for c in compare:
        prior = {r[0]: r for r in c.prior}
        renamed += sum(1 for r in c.rows if r[0] in prior and prior[r[0]][2] != r[2])
        moved += sum(1 for r in c.rows if r[0] in prior and prior[r[0]][1] != r[1])
        shared = [r[0] for r in c.prior if r[0] in {x[0] for x in c.rows}]
        reordered += shared != [r[0] for r in c.rows if r[0] in prior]
    assert renamed >= 1000 and moved >= 300 and reordered >= 100, (renamed, moved, reordered)


def test_the_population_is_a_pure_function_of_its_seed() -> None:
    pop.timeline_cases.cache_clear()
    pop.compare_cases.cache_clear()
    first = (pop.timeline_cases(), pop.compare_cases())
    pop.timeline_cases.cache_clear()
    pop.compare_cases.cache_clear()
    assert (pop.timeline_cases(), pop.compare_cases()) == first
    # two pinned cases: a change to the generator moves every verdict below, so it is deliberate
    assert first[0][1].ident == "timeline-001-typical+long-files"
    assert first[0][1].rows[0][:2] == ("106", "Integration Guidance the Subsystem")
    assert first[0][1].rows[0][2] == "Static Mechanism the Communications PDR"
    assert first[1][2].ident == "compare-002-long-lanes+full-span+renames"
    assert first[1][2].rows[0][1] == pop.LANE_90


# ── P1: the whole population, judged ──────────────────────────────────────────────────────────


@pytest.fixture(scope="module")
def found() -> dict[str, list[tuple[str, Fault]]]:
    """Every fault of every slide of the population: ``{slide: [(case, fault), ...]}``."""
    out: dict[str, list[tuple[str, Fault]]] = {}
    for slide, cases in zip(SLIDES, (pop.timeline_cases(), pop.compare_cases()), strict=True):
        hits = []
        for case in cases:
            layout, expect = pop.build(case)
            hits += [(case.ident, f) for f in faults(layout, expect=expect)]
            ASKED["cases"] += 1
            ASKED["risks"] += len(expect.risks)
            ASKED["links"] += len(expect.links)
            ASKED["cases with risks"] += bool(expect.risks)
            ASKED["cases with links"] += bool(expect.links)
        out[slide] = hits
    return out


def _report(hits: list[tuple[str, Fault]], total: int) -> str:
    slides = sorted({ident for ident, _f in hits})
    kinds = by_kind(f for _i, f in hits)
    lines = [f"{len(hits)} fault(s) on {len(slides)} of {total} slides: {kinds}"]
    seen: Counter[str] = Counter()
    for ident, fault in hits:
        seen[fault.kind] += 1
        if seen[fault.kind] <= 3:
            lines.append(f"  {ident}: {fault}")
    return "\n".join(lines)


@pytest.mark.parametrize("kind", oracle.FAULT_KINDS)
@pytest.mark.parametrize("slide", SLIDES)
def test_no_slide_of_the_population_has_this_fault(
    found: dict[str, list[tuple[str, Fault]]], slide: str, kind: str
) -> None:
    hits = [(ident, f) for ident, f in found[slide] if f.kind == kind]
    assert not hits, _report(hits, _N[slide])


@pytest.mark.parametrize("slide", SLIDES)
def test_every_slide_of_the_population_keeps_the_page(
    found: dict[str, list[tuple[str, Fault]]], slide: str
) -> None:
    """The invariant in one line: ZERO faults, of any class, on any slide."""
    assert not found[slide], _report(found[slide], _N[slide])


# ── P1 on the 11 x 17 page (ADR-0546): the same population, the page ASKED FOR ────────────────


@pytest.fixture(scope="module")
def found_11x17() -> dict[str, list[tuple[str, Fault]]]:
    """Every fault of every slide of the population on the 11 x 17 page. The page is asked for
    the way the operator asks — ``pop.build(case, "11x17")`` sets the session's
    ``onepager_page_size`` / ``onepager_compare_page_size`` before the page's own seam lays the
    slide out — and the expectation carries that page, so a seam that ignores the setting is
    ``page_not_asked`` on every slide (648 of 648 on the tree this was written on)."""
    pytest.skip("LODESTAR 2.3: deleted by S1b when the session carries the page size")
    out: dict[str, list[tuple[str, Fault]]] = {}
    for slide, cases in zip(SLIDES, (pop.timeline_cases(), pop.compare_cases()), strict=True):
        hits = []
        for case in cases:
            layout, expect = pop.build(case, "11x17")
            hits += [(case.ident, f) for f in faults(layout, expect=expect)]
        out[slide] = hits
    return out


@pytest.mark.parametrize("kind", oracle.FAULT_KINDS)
@pytest.mark.parametrize("slide", SLIDES)
def test_no_slide_of_the_population_has_this_fault_on_the_11x17_page(
    found_11x17: dict[str, list[tuple[str, Fault]]], slide: str, kind: str
) -> None:
    hits = [(ident, f) for ident, f in found_11x17[slide] if f.kind == kind]
    assert not hits, _report(hits, _N[slide])


@pytest.mark.parametrize("slide", SLIDES)
def test_every_slide_of_the_population_keeps_the_11x17_page(
    found_11x17: dict[str, list[tuple[str, Fault]]], slide: str
) -> None:
    """The invariant on the larger page: ZERO faults, of any class, on any slide."""
    assert not found_11x17[slide], _report(found_11x17[slide], _N[slide])


def test_the_population_asks_for_a_page_through_the_session_and_expects_that_page() -> None:
    """What the skipped tests above rest on, checked on today's tree: the default is 16:9 and
    sets nothing; another page is set on the session attribute the contract names, per page —
    and the expectation is the page that was ASKED, whatever the layout then says."""
    assert pop.DEFAULT_PAGE == "16x9" and oracle.PAGES["16x9"] == (960.0, 540.0)
    assert oracle.PAGES["11x17"] == (1224.0, 792.0) and len(oracle.PAGES) == 2
    assert pop.PAGE_SIZE_ATTR == {
        "timeline": "onepager_page_size",
        "compare": "onepager_compare_page_size",
    }
    for case in (pop.timeline_cases()[0], pop.compare_cases()[0]):
        seen: list[Any] = []
        real = pop.session

        def spy(c: pop.Case, real: Any = real, seen: list[Any] = seen) -> Any:
            seen.append(real(c))
            return seen[-1]

        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(pop, "session", spy)
            _lay, plain = pop.build(case)
            _lay, large = pop.build(case, "11x17")
        default, asked = seen
        attr = pop.PAGE_SIZE_ATTR[case.kind]
        assert getattr(asked, attr) == "11x17" and plain.page == (960.0, 540.0)
        assert large.page == (1224.0, 792.0) and large.items == plain.items
        # the default sets NOTHING: whatever the session carries by itself is the product's
        assert getattr(default, attr, "16x9") == "16x9"
        other = pop.PAGE_SIZE_ATTR["compare" if case.kind == "timeline" else "timeline"]
        assert getattr(asked, other, "16x9") == "16x9", "one page's setting, not the other's"


def test_every_fault_the_oracle_can_raise_is_a_class_this_module_asserts(
    found: dict[str, list[tuple[str, Fault]]],
) -> None:
    raised = {f.kind for hits in found.values() for _i, f in hits}
    assert raised <= set(oracle.FAULT_KINDS), raised - set(oracle.FAULT_KINDS)
    assert not set(oracle.FAULT_KINDS) & set(oracle.ADVISORY_KINDS)


def test_the_oracle_shares_no_code_with_the_layout_it_judges() -> None:
    """Independence, structurally: the oracle imports the advance tables and nothing else of the
    product — no layout, no painter, no width model of theirs."""
    tree = ast.parse(Path(oracle.__file__).read_text(encoding="utf-8"))
    product = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and (node.module or "").startswith(
            "schedule_forensics"
        ):
            product |= {f"{node.module}.{alias.name}" for alias in node.names}
        elif isinstance(node, ast.Import):
            product |= {a.name for a in node.names if a.name.startswith("schedule_forensics")}
    assert product == {"schedule_forensics.reports.onepager_metrics"}


def test_the_oracle_reads_a_layout_and_its_json_alike() -> None:
    """The browser receives ``asdict(layout)``; the verdict must not depend on the carrier."""
    for case in (pop.timeline_cases()[0], pop.compare_cases()[0], pop.compare_cases()[5]):
        layout, expect = pop.build(case)
        as_json = dataclasses.asdict(layout)
        assert faults(as_json, expect=expect) == faults(layout, expect=expect), case.ident
        assert advisories(as_json) == advisories(layout), case.ident


# ── ADR-0546 (S0c): the population is frozen, asks for more, and is appended to ───────────────

#: sha256 over the INPUTS of the first 648 cases (:func:`_inputs`) and over the profile table —
#: derived with the population module LODESTAR 2.2 shipped (``88fd0cf8``) and equal on this one.
FIRST_648 = "c42d7b04b67102a60cfa705f5aa48828dabe7b6c7e30b69580ae17e7d366ddb3"
PROFILES = "676c6395d168766586bd8f2e2317a5948c4297518d406f4072058443eaf2014b"
FLOOR_ROW, FLOOR_LABEL = 10.5, 7.0
#: A band is its rows and 5 pt of pads; bands stand 2 pt apart (the deck oracle's copies).
PADS, GAP = 2 * decks.LANE_PAD, decks.LANE_GAP
#: What an 11 x 17 page adds to a 16:9 slide's zones (ruling 3: the same furniture, in points).
TALLER = oracle.PAGES["11x17"][1] - oracle.PAGES["16x9"][1]
WIDER = oracle.PAGES["11x17"][0] - oracle.PAGES["16x9"][0]


def _inputs(cases: Sequence[pop.Case]) -> str:
    """One digest of what the generator DREW for ``cases``: ident, kind, traits, data date,
    file names, rows, prior rows, risks and how many links. A template case's rows are the
    product's own six (they follow its template wherever it goes) and are left out."""
    digest = hashlib.sha256()
    for c in cases:
        rows = () if "template" in c.traits else (c.rows, c.prior)
        said = repr((c.ident, c.kind, c.traits, c.today, c.files, rows, c.risks, c.links))
        digest.update(said.encode("utf-8"))
    return digest.hexdigest()


def test_the_first_648_cases_have_not_moved_and_the_new_ones_are_appended() -> None:
    """Thirty tests name a case by its index or its ident, and ``_PROFILES`` is keyed by index:
    the first 648 are FROZEN. A digest of their inputs is pinned — and it is a pin that can
    fail: one character of one name is another digest."""
    first = (*pop.timeline_cases(), *pop.compare_cases())
    assert (pop.N_TIMELINE, pop.N_COMPARE, len(first)) == (324, 324, 648)
    assert _inputs(first) == FIRST_648
    table = repr((pop._PROFILES, pop._EXTRA)).encode("utf-8")
    assert hashlib.sha256(table).hexdigest() == PROFILES and len(pop._PROFILES) == 18
    one = first[1]
    renamed = (*one.rows[0][:2], f"{one.rows[0][2]}!", *one.rows[0][3:])
    moved = dataclasses.replace(one, rows=(renamed, *one.rows[1:]))
    assert _inputs((first[0], moved, *first[2:])) != FIRST_648
    assert _inputs(first[:-1]) != FIRST_648 and _inputs((*first[1:], first[0])) != FIRST_648
    # appended, never inserted: a new case is told from an old one by its ident's form
    appended = pop.appended_cases()
    assert all(re.fullmatch(r"(timeline|compare)-\d{3}-.+", c.ident) for c in first)
    assert all(re.fullmatch(r"(timeline|compare)-A\d{2}-.+", c.ident) for c in appended)
    assert len({c.ident for c in (*first, *appended)}) == 648 + len(appended)
    assert all(c.link_pairs == () for c in first), "a named link is the appended cases' alone"
    for kind, cases in (("timeline", pop.timeline_cases()), ("compare", pop.compare_cases())):
        every = pop.deck_cases(kind, full=True)
        assert every[:324] == cases and set(every[324:]) == {c for c in appended if c.kind == kind}
        sample = pop.deck_cases(kind, full=False)
        assert pop.SAMPLE_STRIDE == 11 and len(cases[::11]) == 30
        assert sample[:30] == cases[::11] and sample[30:] == every[324:]
        # the default sample holds every profile of the first 324 and every appended case
        assert {c.traits[0] for c in sample[:30]} == {p[0] for p in pop._PROFILES}
        assert {i % 18 for i in range(0, 324, 11)} == set(range(18))


def test_an_expectation_carries_every_risk_and_every_link_of_its_case(
    found: dict[str, list[tuple[str, Fault]]],
) -> None:
    """The plan attack removed every risk, or every link, from a layout and the oracle found
    nothing (A10): an expectation carried neither. Now each case's expectation states both —
    the risks from the register this module wrote, the links from the session's own record —
    and the 648 slides judged above (``found``) were judged WITH them."""
    assert set(found) == set(SLIDES) and ASKED["cases"] == 648
    cases = (*pop.timeline_cases(), *pop.compare_cases())
    assert ASKED["risks"] == sum(len(c.risks) for c in cases) == 189
    assert ASKED["cases with risks"] == sum(1 for c in cases if c.risks) == 54
    # a link is made through the page's own action, which refuses a duplicate and a loop
    assert 150 <= ASKED["links"] <= sum(c.links for c in cases) == 173
    assert 50 <= ASKED["cases with links"] <= sum(1 for c in cases if c.links) == 60


@pytest.mark.parametrize("slide", SLIDES)
def test_mutation_a_risk_or_a_link_dropped_from_a_real_slide_is_named(slide: str) -> None:
    """The teeth, on real slides of the population: one risk taken off a slide is
    ``risk_missing``, one logic link ``link_missing`` — and with the expectation as it was
    before 2.3 (no risks, no links) the same broken slides have no fault at all."""
    cases = pop.timeline_cases() if slide == "timeline" else pop.compare_cases()
    case = next(c for c in cases if c.risks)
    layout, expect = pop.build(case)
    lay = dataclasses.asdict(layout)
    assert faults(lay, expect=expect) == []
    assert len(expect.risks) == len(case.risks) >= 2
    assert {r[:2] for r in case.risks} == set(expect.risks)
    at = next(i for i, item in enumerate(lay["items"]) if item["kind"] == "risk")
    gone = lay["items"].pop(at)
    found_now = faults(lay, expect=expect)
    assert {f.kind for f in found_now} == {"risk_missing"} and gone["name"] in str(found_now[0])
    assert faults(lay, expect=dataclasses.replace(expect, risks=())) == []
    drawn = (pop.build(c) for c in cases if c.links)
    layout, expect = next((lay2, ex) for lay2, ex in drawn if lay2.links)
    lay = dataclasses.asdict(layout)
    assert faults(lay, expect=expect) == [] and expect.links
    del lay["links"][0]
    assert {f.kind for f in faults(lay, expect=expect)} == {"link_missing"}
    assert faults(lay, expect=dataclasses.replace(expect, links=())) == []


class _Slides(dict[str, dict[str, Any]]):
    """An appended case's ONE slide, laid out when first asked for (a case the intake will
    not take must not cost every other family its proof)."""

    def __missing__(self, ident: str) -> dict[str, Any]:
        layout, _expect = pop.build(pop.named(ident))
        self[ident] = dataclasses.asdict(layout)
        return self[ident]


@pytest.fixture(scope="module")
def appended_slides() -> dict[str, dict[str, Any]]:
    """Every appended case through the real intake, laid out on ONE slide by the page's own
    seam, as the JSON the browser receives. What is read off it below is its GEOMETRY — the
    zone the swimlanes have, the time scale's bands, a box's height — and never what the
    layout decided to do about the list: that is the deck's to get right, and the deck
    tests' to judge."""
    return _Slides()


def test_the_appended_cases_are_the_families_the_contract_names() -> None:
    cases = pop.appended_cases()
    pop.appended_cases.cache_clear()
    assert pop.appended_cases() == cases, "a pure function of the new seed"
    families = Counter((c.traits[0], c.kind) for c in cases)
    assert {family for family, _kind in families} == set(pop.ADDED_FOR)
    # a change log, and two file names, are a Compare's; every other family is on both pages
    assert {kind for family, kind in families if family in ("log", "files")} == {"compare"}
    both = {"tall", "half", "one-row", "years", "links", "limits"}
    assert all(families[(f, "timeline")] and families[(f, "compare")] for f in both)
    assert pop.SEED_0546 == "ADR-0546" and (pop.ROW_FLOOR, pop.LABEL_FLOOR) == (10.5, 7.0)
    assert pop.named("timeline-001") is pop.timeline_cases()[1]
    assert pop.named("compare-A00-tall-stack-40").traits == ("tall", "stack-40")


def test_a_slide_holds_39_rows_of_one_swimlane_at_the_floor_pair_and_an_11x17_page_63(
    appended_slides: dict[str, dict[str, Any]],
) -> None:
    """The contract's A6, re-measured on the slide's own zone: a band is its rows at 10.5 pt
    and 5 pt of pads, so the zone between the time scale and the caption (421.5 pt when this
    was written) holds 39 rows of ONE swimlane — and an 11 x 17 page, 252 pt taller with the
    same furniture, 63. Three swimlanes: 38 and 62; eight: 35 and 59."""
    lay = appended_slides[pop.named("timeline-A00-tall-stack-39").ident]
    zone = lay["lanes_y1"] - lay["lanes_y0"]
    assert TALLER == 252.0 and PADS == 5.0 and GAP == 2.0
    assert int((zone - PADS) // FLOOR_ROW) == 39 == pop.ROWS_A_SLIDE["16x9"]
    held = [
        int((page - n * PADS - (n - 1) * GAP) // FLOOR_ROW)
        for page in (zone, zone + TALLER)
        for n in (1, 3, 8)
    ]
    assert held == [39, 38, 35, 63, 62, 59]
    assert int((zone + TALLER - PADS) // FLOOR_ROW) == 63 == pop.ROWS_A_SLIDE["11x17"]
    assert (pop.ROW_FLOOR, pop.LABEL_FLOOR) == (FLOOR_ROW, FLOOR_LABEL)
    assert FLOOR_ROW == decks.PITCH_F * oracle.FLOOR_PT and FLOOR_LABEL == oracle.FLOOR_PT


def _stacks(case: pop.Case) -> dict[str, int]:
    return {lane: pop.stack_of(case, lane) for lane in pop.lanes_of(case)}


def test_stack_of_counts_the_rows_no_two_of_which_can_share_a_row() -> None:
    """The bound every proof below rests on, on lists written here: rows that all cover one
    day are that many rows; a row that ends the day before another begins shares its row."""
    day = dt.date(2026, 3, 1)

    def case(*spans: tuple[int, int]) -> pop.Case:
        rows = tuple(
            (str(i), "A", f"T{i}", day + dt.timedelta(days=a), day + dt.timedelta(days=b), "")
            for i, (a, b) in enumerate(spans)
        )
        return pop.Case(
            "x", "timeline", (), day, ("x.xlsx",), (*rows, ("9", "B", "U", day, day, ""))
        )

    assert pop.stack_of(case((0, 9), (0, 9), (0, 9)), "A") == 3
    assert pop.stack_of(case((0, 4), (5, 9), (10, 14)), "A") == 1
    assert pop.stack_of(case((0, 5), (5, 9), (9, 9)), "A") == 2  # two share a DAY: two rows
    assert pop.stack_of(case((0, 0), (0, 0)), "A") == 2  # two milestones on one day
    assert pop.stack_of(case((0, 9)), "B") == 1 and pop.stack_of(case((0, 9)), "C") == 0
    mixed = case((0, 9), (0, 9))
    assert pop.lanes_of(mixed) == ("A", "B")
    assert pop.rows_between(mixed, 0, 2) == 0, "nothing stands between neighbouring swimlanes"


def test_a_named_link_the_action_refuses_is_never_passed_over() -> None:
    """A case NAMES its links, and each is made through the page's own action — which may
    refuse one (an item linked to itself, a link drawn twice, a loop). A refused link would
    leave the case without the thing it was added for, so the session is not built at all."""
    day = dt.date(2026, 3, 1)
    rows = tuple(
        (str(i), "A", f"Task {i}", day, day + dt.timedelta(days=9 + i), "") for i in (1, 2, 3)
    )

    def case(*pairs: tuple[int, int, str]) -> pop.Case:
        return pop.Case("named", "timeline", (), day, ("named.xlsx",), rows, link_pairs=pairs)

    taken = pop.session(case((0, 1, "FS"), (1, 2, "SS")))
    assert [
        (ln.pred_label.split(" (")[0], ln.succ_label.split(" (")[0], ln.kind)
        for ln in taken.onepager_links
    ] == [
        ("A \u00b7 Task 1", "A \u00b7 Task 2", "FS"),
        ("A \u00b7 Task 2", "A \u00b7 Task 3", "SS"),
    ]
    for refused in (((0, 0, "FS"),), ((0, 1, "FS"), (0, 1, "FS")), ((0, 1, "FS"), (1, 0, "FS"))):
        with pytest.raises(AssertionError, match="named"):
            pop.session(case(*refused))


@pytest.mark.parametrize("case", pop.appended("tall"), ids=lambda c: c.ident)
def test_a_tall_case_has_a_swimlane_of_more_rows_than_a_slide_holds(
    appended_slides: dict[str, dict[str, Any]], case: pop.Case
) -> None:
    """``tall``: its tallest swimlane has more rows that cover ONE day than the swimlanes' zone
    holds at the floor pair — it cannot be drawn whole on any 16:9 slide, at any label size.
    Two controls keep the bound honest: 39 rows are the LAST that fit a 16:9 slide, 63 an
    11 x 17 page."""
    lay = appended_slides[case.ident]
    zone = lay["lanes_y1"] - lay["lanes_y0"]
    lane, tall = max(_stacks(case).items(), key=lambda kv: kv[1])
    held = {"16x9": (zone - PADS) // FLOOR_ROW, "11x17": (zone + TALLER - PADS) // FLOOR_ROW}
    if case.traits[1] == "stack-39":
        assert tall == 39 == held["16x9"], "the last swimlane that fits a 16:9 slide whole"
        return
    assert tall > held["16x9"], (lane, tall, zone)
    assert 40 <= tall <= 200
    if case.traits[1] == "stack-63":
        assert tall == 63 == held["11x17"], "the last swimlane that fits an 11 x 17 page whole"


def test_the_tall_cases_cover_both_pages_and_the_range_the_contract_names() -> None:
    """Swimlanes of 40 to 200 rows: one just past a 16:9 slide, one just past an 11 x 17
    page, the largest 200 — on a Timeline and on a Compare, alone and between others."""
    tallest = {c.ident: max(_stacks(c).values()) for c in pop.appended("tall")}
    assert {39, 40, 63, 64, 200} <= set(tallest.values()) and max(tallest.values()) == 200
    for kind in ("timeline", "compare"):
        own = [max(_stacks(c).values()) for c in pop.appended("tall", kind)]
        assert any(40 <= t <= 63 for t in own), "split on 16:9, whole on an 11 x 17 page"
        assert any(t > 63 for t in own), "split on both pages"
    between = pop.named("timeline-A06")
    assert list(_stacks(between).values())[1] == 120 and len(_stacks(between)) == 3
    two = _stacks(pop.named("timeline-A08"))
    assert sorted(two.values()) == [41, 79]


@pytest.mark.parametrize("case", pop.appended("half"), ids=lambda c: c.ident)
def test_a_half_case_has_swimlanes_that_fit_a_slide_one_at_a_time(
    appended_slides: dict[str, dict[str, Any]], case: pop.Case
) -> None:
    """``half``: every swimlane fits an empty slide whole at the floor pair and no two of
    them fit one together — on the page the case was built for (33 rows: an 11 x 17 page)."""
    lay = appended_slides[case.ident]
    zone = lay["lanes_y1"] - lay["lanes_y0"] + (TALLER if case.traits[1] == "3x33" else 0.0)
    stacks = _stacks(case)
    assert len(stacks) >= 3 and len(set(stacks.values())) == 1
    rows = next(iter(stacks.values()))
    band = rows * FLOOR_ROW + PADS
    assert band <= zone < 2 * band + GAP, (rows, band, zone)
    assert f"{len(stacks)}x{rows}" == case.traits[1]


def _lines(text: str, room: float, pt: float) -> int:
    """How many lines a greedy wrap of whole words takes in ``room``, in the WIDER of the two
    faces a swimlane's name is set in."""

    def wide(run: str) -> float:
        return max(oracle.om.text_width(run, pt, face) for face in oracle.NAME_FACES)

    lines, here = 1, ""
    for word in text.split():
        longer = f"{here} {word}".strip()
        if here and wide(longer) > room:
            lines, here = lines + 1, word
        else:
            here = longer
    return lines


@pytest.mark.parametrize("case", pop.appended("one-row"), ids=lambda c: c.ident)
def test_a_one_row_case_is_thirty_to_sixty_swimlanes_of_one_row_and_a_two_line_name(
    appended_slides: dict[str, dict[str, Any]], case: pop.Case
) -> None:
    """``one-row``: every swimlane holds ONE row, and its name takes two lines at 7 pt in the
    WIDEST name column (more in a narrower one, never one) — so every band is as tall as its
    name, not as its rows: the case A7 fell on."""
    lay = appended_slides[case.ident]
    stacks = _stacks(case)
    assert 30 <= len(stacks) <= 60 and len(case.rows) == len(stacks) == int(case.traits[1])
    assert set(stacks.values()) == {1}
    cell_x0 = lay["lane_col_x0"] + oracle.LANE_TEXT_DX
    for column in oracle.NAME_COLUMNS:
        room = column - oracle.LANE_CELL_INSET - cell_x0 - oracle.NAME_WRAP_INSET
        needs = {_lines(lane, room, FLOOR_LABEL) for lane in stacks}
        assert min(needs) >= 2, (column, room)
        if column == oracle.NAME_COLUMNS[-1]:
            assert needs == {2} and room == pop.NAME_ROOM
    # two lines of a 7-pt name are taller than one row at the floor pitch and its pads
    assert 2 * oracle.LINE_PITCH * FLOOR_LABEL + 1.0 > FLOOR_ROW + PADS


def test_the_far_row_cases_are_one_list_and_the_same_list_with_one_row_more(
    appended_slides: dict[str, dict[str, Any]],
) -> None:
    """``far-row``: the same rows, and ONE more — dated more than a year past the last finish
    (the whole time scale moves under every other row), or inside the span (it does not)."""
    base, far, inside = pop.appended("far-row")
    assert far.rows[:-1] == base.rows == inside.rows[:-1]
    for more in (far, inside):
        assert more.rows[-1][1] == base.rows[-1][1], "in the list's last swimlane"
        assert (
            more.rows[-1][2] == "Final Acceptance Review" and more.rows[-1][0] != base.rows[-1][0]
        )
    first, last = min(r[3] for r in base.rows), max(r[4] for r in base.rows)
    assert (far.rows[-1][3] - last).days >= 365 and first < inside.rows[-1][3] < last
    scale = {c.ident: appended_slides[c.ident] for c in (base, far, inside)}
    t1 = {ident: dt.date.fromisoformat(lay["t1"]) for ident, lay in scale.items()}
    assert (t1[far.ident] - t1[base.ident]).days >= 365
    assert (scale[inside.ident]["t0"], scale[inside.ident]["t1"]) == (
        scale[base.ident]["t0"],
        scale[base.ident]["t1"],
    )
    # under the far row every other row is re-placed: nothing but the first day keeps its x
    at = {
        ident: {(p["name"], p["start"], p["finish"]): p["x0"] for p in lay["items"]}
        for ident, lay in scale.items()
    }
    moved = [k for k, x in at[base.ident].items() if abs(at[far.ident][k] - x) > 0.5]
    assert len(moved) >= len(base.rows) - 2
    assert all(abs(at[inside.ident][k] - x) < 0.01 for k, x in at[base.ident].items())


@pytest.mark.parametrize("case", pop.appended("years"), ids=lambda c: c.ident)
def test_a_years_case_has_a_time_scale_of_forty_years_or_more(
    appended_slides: dict[str, dict[str, Any]], case: pop.Case
) -> None:
    """``years``: the scale is 38 to 90 years of one band each. What a year label needs is
    measured the oracle's way (7 pt, tracked: 20 pt), and each case is held to the pages on
    which it was built to fit (``pop.YEARS_THAT_FIT``): a 40-year Timeline holds every label
    on both pages (by under a point on 16:9); 44 years, and a Compare of 38 or 40, only on an
    11 x 17 page; 60 and 90 years on neither — there a MIDDLE band is narrower than its own
    label (ruling 6's tier)."""
    lay = appended_slides[case.ident]
    years = int(case.traits[1])
    first, last = min(r[3] for r in case.rows), max(r[4] for r in case.rows)
    assert (first, last) == (dt.date(2026, 1, 1), dt.date(2026 + years - 1, 12, 31))
    bands = lay["years"]
    assert len(bands) >= years and len({b["label"] for b in bands}) == len(bands)
    need = max(
        oracle.om.text_width(b["label"], oracle.YEAR_PT, oracle.om.MONO, track=oracle.YEAR_TRACK)
        for b in bands
    )
    assert need == pytest.approx(20.0)
    middle = [b["x1"] - b["x0"] for b in bands[1:-1]]
    chart = lay["x1"] - lay["x0"]
    widths = {"16x9": middle, "11x17": [w * (chart + WIDER) / chart for w in middle]}
    fit = tuple(page for page, wide in widths.items() if min(wide) >= need)
    assert fit == pop.YEARS_THAT_FIT.get((case.kind, years), ()), (min(middle), need)
    # where a case does not fit, EVERY middle band is narrower than its label (no mixture)
    assert all(max(wide) < need for page, wide in widths.items() if page not in fit)
    if (case.kind, years) == ("timeline", 40):
        assert min(middle) < need + 1.0, "every year fits a 16:9 Timeline by under a point"
    if (case.kind, years) in (("timeline", 44), ("compare", 38)):
        # the class LODESTAR 2.2 writes on its neighbour: wider than its 18 pt, under the label
        assert oracle.YEAR_MIN_BAND < min(middle) <= max(middle) < need


def test_the_years_cases_cover_every_way_a_year_band_meets_its_label() -> None:
    """40 to 90 years on a Timeline and a Compare; a case that fits both pages, cases that
    fit only the larger, cases that fit neither."""
    cases = {(c.kind, int(c.traits[1])) for c in pop.appended("years")}
    assert cases == {
        ("timeline", 40),
        ("timeline", 44),
        ("timeline", 60),
        ("timeline", 90),
        ("compare", 38),
        ("compare", 40),
        ("compare", 60),
    }
    assert set(pop.YEARS_THAT_FIT) <= cases
    fits = set(pop.YEARS_THAT_FIT.values())
    assert fits == {("16x9", "11x17"), ("11x17",)} and cases - set(pop.YEARS_THAT_FIT)


@pytest.mark.parametrize("case", pop.appended("links"), ids=lambda c: c.ident)
def test_a_links_case_has_links_whose_ends_no_one_slide_can_hold(case: pop.Case) -> None:
    """``links``: between the two ends of its crossing links stand more rows than a slide
    holds — the stacks of the swimlanes strictly between theirs, which a deck draws in the
    list's own order. 45 are more than a 16:9 slide's 39; 70 more than an 11 x 17 page's 63.
    And the session TOOK every link the case names (the action refuses none)."""
    st = pop.session(case)
    made = pop.asked_links(case, st)
    assert len(made) == len(case.link_pairs) + case.links >= 6
    # each NAMED link joins the two rows the case names: the session's record of it carries
    # both ends' own names (found by name here, by sheet row when it was made)
    record = st.onepager_compare_links if case.kind == "compare" else st.onepager_links
    for link, (a, b, kind) in zip(record[case.links :], case.link_pairs, strict=True):
        assert link.kind == kind and case.rows[a][2] in link.pred_label, (a, link.pred_label)
        assert case.rows[b][2] in link.succ_label, (b, link.succ_label)
    if case.traits[1].startswith("in-split"):
        (stack,) = _stacks(case).values()
        assert stack == 100 > pop.ROWS_A_SLIDE["11x17"] and len(set(made)) == len(made)
        return
    between = int(case.traits[1].split("-")[1])
    crossing = [pair for pair in case.link_pairs if pop.rows_between(case, pair[0], pair[1])]
    assert len(crossing) == 3 and {kind for _a, _b, kind in crossing} == {"FS", "SS", "FF"}
    assert all(pop.rows_between(case, a, b) == between for a, b, _kind in crossing)
    assert between > pop.ROWS_A_SLIDE["16x9"]
    assert (between > pop.ROWS_A_SLIDE["11x17"]) == (between == 70)
    # one of them runs BACK (its successor stands in an earlier swimlane), and the case also
    # names links whose ends CAN share a slide: in one small swimlane, in the tall one
    order = pop.lanes_of(case)
    back = [
        1 for a, b, _k in crossing if order.index(case.rows[a][1]) > order.index(case.rows[b][1])
    ]
    assert len(back) == 1
    near = [pair for pair in case.link_pairs if pair not in crossing]
    assert len(near) == 3 and all(pop.rows_between(case, a, b) == 0 for a, b, _k in near)
    assert {(case.rows[a][1] == case.rows[b][1]) for a, b, _k in near} == {True, False}


def _log(case: pop.Case) -> dict[str, int]:
    """How many entries the whole comparison's change log holds, per swimlane."""
    ask = pop.deck_expect(case, pop.session(case))
    assert ask.changes is not None
    return dict(Counter(lane for lane, _uid, _name, _text in ask.changes))


@pytest.mark.parametrize("case", pop.appended("log"), ids=lambda c: c.ident)
def test_a_log_case_has_a_change_log_that_overflows_its_boxes_or_is_named_for_why_not(
    appended_slides: dict[str, dict[str, Any]], case: pop.Case
) -> None:
    """``log``: on a slide that holds the WHOLE swimlane — the most room its box can have —
    the swimlane's change-log entries outnumber the 7-pt lines the box holds (one line an
    entry at the very least, and a line of counts). The two controls: a comparison with no
    change at all, and one whose few changes fit their boxes with room to spare."""
    lay = appended_slides[case.ident]
    entries = _log(case)
    lines = {
        lay["lanes"][box["lane"]]["name"]: int(
            (box["y1"] - box["y0"]) // (oracle.SUMMARY_PITCH * FLOOR_LABEL)
        )
        for box in lay["summaries"]
    }
    over = {lane: n for lane, n in entries.items() if n + 1 > lines[lane]}
    if case.traits[1] == "none":
        assert entries == {} and case.prior == case.rows
    elif case.traits[1] == "fits":
        assert entries and not over and max(entries.values()) <= 3
        assert all(n + 6 <= lines[lane] for lane, n in entries.items())
    else:
        assert over, (entries, lines)
        assert sum(entries.values()) >= 40
    if case.traits[1] == "one-lane-160":
        assert entries == {"Verification Events": 160}
    if case.traits[1] == "split-80":
        assert pop.stack_of(case, "Integration and Test") == 80 and "Integration and Test" in over


@pytest.mark.parametrize("case", pop.appended("files"), ids=lambda c: c.ident)
def test_a_files_case_has_both_file_names_at_the_cap(
    appended_slides: dict[str, dict[str, Any]], case: pop.Case
) -> None:
    """``files``: both names are exactly 120 characters — the intake's cap, so neither is cut
    — and the two of them, whole, are wider at 7 pt than a 16:9 slide's header in the face
    LODESTAR sets a subtitle in (a line fits when it fits in EVERY painter's face): a subtitle
    that carries both names cannot stand on one line at the floor."""
    lay = appended_slides[case.ident]
    assert [len(name) for name in case.files] == [pop.FILE_NAME_CAP] * 2 == [120, 120]
    assert pop.FILE_NAME_CAP == product_actions.SOURCE_NAME_MAX
    assert all(product_actions.name_cut_notice(name) == "" for name in case.files)
    assert all(product_actions.source_name(name) == name for name in case.files)
    assert (lay["prior_source"], lay["current_source"]) == case.files
    one_word = case.traits[1].endswith("one-word")
    assert all(("_" not in name) == one_word for name in case.files)
    both = " ".join(case.files)
    wide = max(oracle.om.text_width(both, FLOOR_LABEL * f, face) for face, f in oracle.SUB_SET)
    header = lay["w"] - oracle.PAGE_RIGHT - lay["lane_col_x0"]
    assert header == 930.0 and wide > header
    # and the list is no one-slide list: more rows than a slide holds of eight swimlanes
    assert len(case.rows) > 2 * pop.ROWS_A_SLIDE["16x9"] and len(pop.lanes_of(case)) == 8


@pytest.mark.parametrize("case", pop.appended("limits"), ids=lambda c: c.ident)
def test_a_limits_case_is_at_ruling_fours_limits_and_the_intake_takes_it_whole(
    appended_slides: dict[str, dict[str, Any]], case: pop.Case
) -> None:
    """``limits``: the longest swimlane name is exactly 500 characters and the longest item
    name exactly 1,000 — AT the limits, which the intake takes, and whole. ``widest``: each is
    ONE unbroken word of the widest letter of every face it is set in, and the long-named
    swimlane is itself taller than a slide (a split included)."""
    lay = appended_slides[case.ident]
    assert (pop.LANE_NAME_LIMIT, pop.ITEM_NAME_LIMIT) == (500, 1000)
    assert max(len(r[1]) for r in case.rows) == 500 and max(len(r[2]) for r in case.rows) == 1000
    assert max(len(band["name"]) for band in lay["lanes"]) == 500
    assert max(len(item["name"]) for item in lay["items"]) == 1000
    lane = max(pop.lanes_of(case), key=len)
    if case.traits[1] == "widest":
        assert set(lane) == {pop.WIDEST} and {pop.WIDEST * 1000} <= {r[2] for r in case.rows}
        letters = string.ascii_letters + string.digits
        for face in (*oracle.NAME_FACES, *oracle.LABEL_FACES):
            widest = max(letters, key=lambda ch: oracle.om.text_width(ch, 1.0, face))
            assert widest == pop.WIDEST, face
        assert pop.stack_of(case, lane) > pop.ROWS_A_SLIDE["16x9"]
    else:
        assert " " in lane and not lane.endswith(" ") and len(lane.split()) > 30
        assert [len(r[1]) for r in case.risks] == [1000], "a risk's name is an item name too"


@pytest.mark.parametrize("ref", pop.refused_cases(), ids=lambda r: r.ident)
def test_a_refused_case_is_one_character_past_one_limit_in_one_cell(ref: pop.Refusal) -> None:
    """The lists the intake must REFUSE from S2b on (ruling 4): one name is one character past
    its limit — in a cell that is not the first data row's — and every other name is short."""
    case = ref.case
    lanes = sorted((len(r[1]) for r in (*case.rows, *case.prior)), reverse=True)
    items = sorted((len(r[2]) for r in (*case.rows, *case.prior)), reverse=True)
    risks = sorted((len(r[1]) for r in case.risks), reverse=True)
    assert (ref.length, ref.limit) in ((501, 500), (1001, 1000))
    long = {"swimlane": lanes, "item": items, "risk": risks}[ref.what]
    assert long[0] == ref.length == ref.limit + 1 and all(n <= 120 for n in long[1:])
    for what, others in (("swimlane", lanes), ("item", items), ("risk", risks)):
        if what != ref.what:
            assert all(n <= 120 for n in others)
    assert re.fullmatch(r"[A-F][3-9]", ref.cell), "a cell below the first data row"
    row = int(ref.cell[1:])
    sheet = case.risks if ref.what == "risk" else case.rows
    held = sheet[row - 2][1] if ref.what in ("swimlane", "risk") else sheet[row - 2][2]
    assert len(held) == ref.length
    head = pop.RISK_TEMPLATE_HEADER if ref.what == "risk" else pop.page_timeline.TEMPLATE_HEADER
    column = head[ord(ref.cell[0]) - ord("A")].casefold()
    assert {"swimlane": "swimlane name", "item": "task"}.get(ref.what, "risk") in column
    assert {r.slot for r in pop.refused_cases()} == {"list", "current", "risks"}
    assert {r.what for r in pop.refused_cases()} == {"swimlane", "item", "risk"}


# ── one slide built by hand, and every way to break it ────────────────────────────────────────


def _item(**over: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "name": "",
        "lane": 0,
        "row": 0,
        "milestone": False,
        "x0": None,
        "x1": None,
        "ghost_milestone": None,
        "ghost_x0": None,
        "ghost_x1": None,
        "arrow_x0": None,
        "arrow_x1": None,
        "arrow_y": 0.0,
        "y": 0.0,
        "label": "",
        "delta": "",
        "badge": "",
        "label_x": 0.0,
        "label_anchor": "start",
        "label_w": 400.0,
        "badge_x": 0.0,
        "badge_w": 0.0,
        "inside": False,
        "done": False,
        "done_x": None,
        "done_r": 5.5,
        "ms": 0.0,
        "ghost_ms": 0.0,
        "kind": "item",
        "prob": "",
        "impact": "",
    }
    return {**base, **over}


def clean() -> dict[str, Any]:
    """A Compare slide laid out by hand, in the JSON the browser receives: two swimlanes, a bar
    with its label to the right, a milestone, a slipped bar with its ghost, connector, delta and
    check, a removed milestone with its tag — and nothing touching anything."""
    return {
        "w": 960.0,
        "h": 540.0,
        "title": "Program review",
        "subtitle": "Prior a.xlsx \u2192 current b.xlsx \u00b7 prepared 2026-11-30",
        "title_y": 24.0,
        "title_pt": 15.0,
        "sub_y": 35.0,
        "sub_pt": 6.2,
        "x0": 112.0,
        "x1": 821.0,
        "year_y0": 48.0,
        "year_y1": 60.0,
        "mon_y1": 72.0,
        "lanes_y0": 75.0,
        "lanes_y1": 496.5,
        "lane_col_x0": 14.0,
        "lane_col_x1": 108.0,
        "summary_x0": 826.0,
        "summary_x1": 944.0,
        "row_h": 60.0,
        "bar_h": 24.0,
        "ms": 20.0,
        "label_pt": 10.0,
        "month_pt": 6.5,
        "arrow_head": 1.8,
        "lanes": [
            {
                "name": "Flight Manifests",
                "lines": ["Flight", "Manifests"],
                "name_pt": 10.0,
                "index": 0,
                "y0": 75.0,
                "y1": 280.0,
            },
            {
                "name": "Crew Life",
                "lines": ["Crew Life"],
                "name_pt": 10.0,
                "index": 1,
                "y0": 282.0,
                "y1": 496.5,
            },
        ],
        "items": [
            _item(
                name="Boots 1",
                x0=200.0,
                x1=400.0,
                y=130.0,
                label="Boots 1 (6/1/27 \u2013 6/27/27)",
                label_x=404.0,
            ),
            _item(
                name="CDR",
                milestone=True,
                x0=600.0,
                x1=600.0,
                y=220.0,
                ms=20.0,
                label="CDR (9/25/27)",
                label_x=614.0,
            ),
            _item(
                name="MET Testing",
                lane=1,
                x0=200.0,
                x1=380.0,
                ghost_milestone=False,
                ghost_x0=200.0,
                ghost_x1=300.0,
                arrow_x0=300.0,
                arrow_x1=380.0,
                arrow_y=312.0,
                y=330.0,
                label="MET Testing (12/1/26 \u2013 4/30/27)",
                label_x=398.0,
                done=True,
                done_x=389.0,
            ),
            _item(
                name="Crew Readiness Review",
                lane=1,
                row=1,
                milestone=None,
                ghost_milestone=True,
                ghost_x0=300.0,
                ghost_ms=20.0,
                y=430.0,
                label="Crew Readiness Review (2/1/27)",
                label_x=314.0,
                badge="REMOVED",
                badge_x=470.0,
                badge_w=50.0,
            ),
        ],
        "summaries": [
            {"lane": 0, "x0": 826.0, "x1": 944.0, "y0": 75.0, "y1": 280.0, "pt": 6.0}
            | {"lines": ["unchanged 2 \u00b7 no slip"]},
            {"lane": 1, "x0": 826.0, "x1": 944.0, "y0": 282.0, "y1": 496.5, "pt": 6.0}
            | {"lines": ["slipped 1 \u00b7 removed 1", "MET Testing: finish +30 cal d"]},
        ],
        "months": [
            {"x": 112.0, "label": "Jan", "label_x": 140.0},
            {"x": 170.0, "label": "Feb", "label_x": 198.0},
        ],
        "years": [{"x0": 112.0, "x1": 821.0, "label": "2027", "shade": 0}],
        "today_iso": "2026-11-30",
        "today_x": 700.0,
        "today_label": "DATA DATE 11/30/26",
        "today_label_x": 703.0,
        "today_label_y": 502.0,
        "today_label_anchor": "start",
        "legend": [
            {"kind": "activity", "label": "Current (solid)", "x": 108.0, "y": 513.0, "w": 80.0},
            {"kind": "lane", "label": "Flight Manifests", "x": 190.0, "y": 513.0, "w": 80.0},
            {"kind": "lane", "label": "Crew Life", "x": 272.0, "y": 513.0, "w": 60.0},
        ],
        "legend_y0": 504.0,
        "legend_pt": 6.5,
        "links": [],
    }


EXPECT = Expect(
    lanes=("Flight Manifests", "Crew Life"),
    items=(
        ("Flight Manifests", "Boots 1"),
        ("Flight Manifests", "CDR"),
        ("Crew Life", "MET Testing"),
        ("Crew Life", "Crew Readiness Review"),
    ),
    title="Program review",
    page=(960.0, 540.0),
)


def kinds(layout: dict[str, Any], **kw: Any) -> set[str]:
    return {f.kind for f in faults(layout, **kw)}


def test_the_hand_built_slide_is_clean_so_every_break_below_is_the_break() -> None:
    assert faults(clean(), expect=EXPECT) == []
    assert advisories(clean()) == []
    # and it is not clean by being empty: 8 shapes of the items, 3 legend symbols, 21 texts —
    # and (RE-DERIVED 2026-12-01, ADR-0545, V2's F3 / F5: the oracle now models them) the
    # data-date marker's triangle and the legend's rule
    sc = oracle.scene(clean())
    assert Counter(g.kind for g in sc.glyphs) == {
        "bar": 2,
        "diamond": 1,
        "ghost": 2,
        "connector": 2,
        "check": 1,
        "legend": 3,
        "marker": 1,
        "rule": 1,
    }
    assert Counter(t.role for t in sc.texts) == {
        "title": 1,
        "subtitle": 1,
        "year": 1,
        "month": 2,
        "summary-head": 1,
        "lane-name": 3,
        "summary": 3,
        "label": 4,
        "badge": 1,
        "caption": 1,
        "legend": 3,
    }


def test_a_text_box_is_its_advance_wide_and_one_em_tall_about_its_baseline() -> None:
    """The INK box, not a browser's 1.25 to 1.45 em line box: 0.8 em above the baseline, 0.2
    below — which is why the two lines of "Flight Manifests", pitched 1.2 em, do not collide."""
    boxes = {(t.role, t.n): t for t in oracle.text_boxes(clean())}
    label = boxes[("label", 1)]  # "CDR (9/25/27)" at 10 pt, centred on y = 220
    assert (label.y0, label.y1) == pytest.approx((220 + 3.5 - 8.0, 220 + 3.5 + 2.0))
    # C 621 D 671 R 640, space 236, ( 335, 9 600, / 383, 2 600, 5 600, / 383, 2 600, 7 600, ) 335
    assert label.x1 - label.x0 == pytest.approx(6604 * 0.010)
    first, second = boxes[("lane-name", 0)], boxes[("lane-name", 1)]
    assert second.y0 - first.y1 == pytest.approx(0.2 * 10.0)  # pitch 1.2 em, box 1 em
    assert second.y1 - first.y0 == pytest.approx(2.2 * 10.0)
    # a label and its delta are ONE run: the name's face, then the mono face
    slipped = clean()
    slipped["items"][2]["delta"] = "+30 cal d"
    wide = {(t.role, t.n): t for t in oracle.text_boxes(slipped)}[("label", 2)]
    plain = boxes[("label", 2)]
    assert (wide.x1 - wide.x0) - (plain.x1 - plain.x0) == pytest.approx(10 * 6.0)


def test_mutation_an_off_slide_box_is_named() -> None:
    lay = clean()
    lay["title"] = "Program review " * 12  # 180 characters at 15 pt
    # RE-DERIVED 2026-12-02 (ADR-0546, S0-fix, V0-12): a header line its zone does not hold is
    # a line a painter must squeeze - R6 names it too (1,494 pt of title in a 930-pt zone)
    assert kinds(lay) == {"off_slide", "header_short_of_edge"}
    lay = clean()
    lay["items"][1]["label_x"] = 900.0  # a label that starts 60 pt from the slide's right edge
    assert "off_slide" in kinds(lay)
    lay = clean()
    lay["legend"][2]["y"] = 541.0
    # the entry's text, and its symbol — and (RE-DERIVED 2026-12-01, ADR-0546: the rule is new)
    # a legend whose ink runs past the floor of its zone, 17.5 pt above the page's foot
    # - and (RE-DERIVED 2026-12-02, ADR-0546 ruling 13) an entry dropped to a row of its own
    # although the row above holds it: a legend wrapped short of the content's right edge
    assert kinds(lay) == {
        "off_slide",
        "shape_off_slide",
        "legend_not_at_foot",
        "legend_wrapped_short",
    }


def test_mutation_two_crossing_labels_are_named() -> None:
    lay = clean()
    lay["items"][1].update(y=131.0, x0=500.0, x1=500.0, label_x=514.0)  # onto Boots 1's label
    found = faults(lay)
    # RE-DERIVED (ADR-0545, review of 2026-12-01): the diamond that lands ON Boots 1's label is
    # also nearer that label than Boots 1's own bar — the rule added that day names it too
    assert {f.kind for f in found} == {"text_on_text", "label_on_glyph", "label_not_by_own_shape"}
    (cross,) = [f for f in found if f.kind == "text_on_text"]
    assert "Boots 1" in cross.detail and "CDR (9/25/27)" in cross.detail
    # a label on its own tag is text on text too
    lay = clean()
    lay["items"][3]["badge_x"] = 440.0
    assert kinds(lay) == {"text_on_text"}
    # and abutting is not crossing: the second label may start where the first ends
    lay = clean()
    end = next(t for t in oracle.text_boxes(lay) if t.role == "label" and t.n == 0).x1
    lay["items"][1].update(y=130.0, x0=None, x1=None, label_x=end)
    assert "text_on_text" not in kinds(lay)


def test_mutation_an_ellipsised_swimlane_line_is_named() -> None:
    lay = clean()
    lay["lanes"][0]["lines"] = ["Flight", "Manif\u2026"]
    assert kinds(lay) == {"lane_name_cut", "ellipsis"}
    lay = clean()
    lay["lanes"][0]["lines"] = ["Flight"]  # a dropped line, no mark at all
    assert kinds(lay) == {"lane_name_cut"}
    lay = clean()
    lay["lanes"][0]["lines"] = ["Flight", "Mani-", "fests"]  # a hyphen nobody typed
    assert kinds(lay) == {"lane_name_cut"}
    lay = clean()
    lay["lanes"][0]["lines"] = ["Manifests", "Flight"]  # every word, out of order
    assert kinds(lay) == {"lane_name_cut"}


def test_mutation_a_band_below_the_legend_is_named() -> None:
    lay = clean()
    lay["lanes"][1]["y1"] = 512.0
    # RE-DERIVED 2026-12-02 (ADR-0546, S0-fix, V0-03): the band was moved and ``lanes_y1`` was
    # not - R5 now holds that field to the bands as DRAWN, so the stale field is named too
    assert kinds(lay) == {"band_below_legend", "lanes_short_of_caption"}
    lay["lanes_y1"] = 512.0  # the field moved with the band: the band alone is the fault
    assert kinds(lay) == {"band_below_legend"}
    lay = clean()
    lay["summaries"][1]["y1"] = 512.0
    assert kinds(lay) == {"band_below_legend"}


def test_mutation_a_label_on_a_foreign_shape_is_named_and_its_own_bar_is_not() -> None:
    lay = clean()
    lay["items"][1].update(y=130.0, x0=None, x1=None, label_x=250.0)  # on Boots 1's bar
    assert kinds(lay) == {"label_on_glyph"}
    # a label INSIDE its own bar is the design, not an overlap
    lay = clean()
    lay["items"][0].update(label="Boots 1 (6/27/27)", label_x=204.0, inside=True)
    assert faults(lay) == [] and advisories(lay) == []
    # ... unless it is wider than the bar: reported, and a fault as soon as it reaches a neighbour
    lay["items"][0]["label"] = "Boots 1, the long form of its name (6/1/27 \u2013 6/27/27)"
    assert faults(lay) == [] and by_kind(advisories(lay)) == {"inside_overflow": 1}
    # an outside label on its own ghost is reported, never silently accepted
    lay = clean()
    lay["items"][2]["label_x"] = 250.0
    assert "label_on_own_glyph" in by_kind(advisories(lay))


def test_a_diamonds_empty_corner_is_not_its_ink_and_its_tip_is() -> None:
    lay = clean()
    # CDR's diamond: centre (600, 220), half-diagonal 10. A label ending 3 pt inside the box's
    # corner, 7.5 pt above the centre line, is 0.5 pt clear of the rhombus ...
    lay["items"][0].update(y=205.0, x0=None, x1=None, label_x=593.0, label_anchor="end")
    assert faults(lay) == []
    # ... and one that reaches the vertical through the tip is on it
    lay["items"][0]["label_x"] = 601.0
    assert kinds(lay) == {"label_on_glyph"}


def test_mutation_a_shape_off_the_slide_or_out_of_its_band_is_named() -> None:
    lay = clean()
    lay["items"][0]["x1"] = 985.0
    assert "shape_off_slide" in kinds(lay)
    lay = clean()
    lay["items"][1]["y"] = 276.0  # the diamond's lower half is in the next swimlane's band
    assert kinds(lay) == {"shape_outside_band"}


def test_mutation_a_swimlane_line_past_its_cell_or_a_block_past_its_band_is_named() -> None:
    lay = clean()
    lay["lanes"][0].update(
        name="Flight Manifests Integration", lines=["Flight Manifests", "Integration"]
    )
    lay["legend"][1]["label"] = "Flight Manifests Integration"
    lay["legend"][1]["w"], lay["legend"][2]["x"] = 110.0, 302.0
    assert faults(lay) == []  # 16 characters at 10 pt: 74.1 pt in an 86-pt cell
    lay["lanes"][0]["name_pt"] = 12.0  # the same line at 12 pt is 88.9 pt
    assert kinds(lay) == {"lane_line_outside_gutter"}
    lay = clean()
    lay["lanes"][0].update(y0=75.0, y1=96.0)  # two 10-pt lines need 22 pt
    lay["items"][0]["y"], lay["items"][1]["y"] = 85.0, 85.0
    lay["summaries"][0]["y1"] = 96.0
    assert "lane_block_outside_band" in kinds(lay)


def test_mutation_a_word_broken_although_it_fits_is_named_and_a_word_too_long_may_break() -> None:
    lay = clean()
    lay["lanes"][0]["lines"] = ["Flight Mani", "fests"]
    assert kinds(lay) == {"lane_name_broken_word"}
    assert segmentation("Flight Manifests", ["Flight Mani", "fests"]) == (True, ["Manifests"])
    assert segmentation("Flight  Manifests", ["Flight", "Manifests"]) == (True, [])
    assert segmentation("Flight Manifests", ["Flight", "Manifest"])[0] is False
    assert segmentation("Flight Manifests", ["Flight", "", "Manifests"])[0] is False
    # a single word no line can hold MUST break, and no mark is added (D5, rule 5)
    word = "Electrohydrodynamicmagnetoplasmatronics"
    lay = clean()
    lay["lanes"][0].update(name=word, lines=[word[:13], word[13:26], word[26:]])
    lay["legend"][1]["label"] = word
    lay["legend"][1]["w"], lay["legend"][2]["x"] = 150.0, 342.0
    assert faults(lay) == []
    lay["lanes"][0]["lines"] = [word[:13], word[13:26], word[26:] + "\u2026"]
    assert {"lane_name_cut", "ellipsis"} <= kinds(lay)


def test_mutation_overlapping_bands_and_a_legend_above_its_rule_are_named() -> None:
    lay = clean()
    lay["lanes"][1]["y0"] = 270.0
    assert kinds(lay) == {"bands_overlap"}
    lay = clean()
    lay["legend"][2]["y"] = 508.0  # its text box now starts above the rule at 504
    assert kinds(lay) == {"legend_above_rule"}


def test_mutation_a_cut_legend_chip_label_or_summary_line_is_named() -> None:
    lay = clean()
    lay["legend"][1]["label"] = "Flight Manif"
    assert kinds(lay) == {"legend_lane_cut"}
    lay = clean()
    lay["items"][3]["label"] = "Crew Readiness (2/1/27)"
    assert kinds(lay) == {"label_cut"}
    lay = clean()
    lay["summaries"][1]["lines"][1] = "worst slip: MET Tes\u2026"
    assert kinds(lay) == {"ellipsis"}
    lay = clean()
    lay["items"][0]["label"] = "Boots 1... (6/27/27)"
    assert kinds(lay) == {"ellipsis"}
    # an ellipsis the OPERATOR typed is their data, not a cut
    lay = clean()
    lay["items"][0].update(name="Boots 1\u2026", label="Boots 1\u2026 (6/27/27)")
    assert faults(lay) == []


def test_mutation_a_wrapped_label_must_spell_its_label() -> None:
    lay = clean()
    # RE-DERIVED (ADR-0545, review of 2026-12-01): the wrapped label used to be set BESIDE its
    # ghost (from x 314, about the row's centre line) — where no layout puts one, and where the
    # rule added that day names it. It now stands where a layout sets it: under its shape.
    lay["items"][3].update(
        lines=["Crew Readiness", "Review (2/1/27)"], badge="", label_x=290.0, label_y=452.0
    )
    assert faults(lay) == []
    boxes = [t for t in oracle.text_boxes(lay) if t.owner == "item:3"]
    assert [t.text for t in boxes] == ["Crew Readiness", "Review (2/1/27)"]
    assert boxes[1].y0 - boxes[0].y0 == pytest.approx(12.0)  # 1.2 em at 10 pt
    lay["items"][3]["lines"] = ["Crew Readiness", "(2/1/27)"]
    assert kinds(lay) == {"label_cut"}


#: Where a hand-built label on a row of its own is centred under the CDR's row (y 220).
#: RE-DERIVED 2026-12-01 (ADR-0545, the lead's finding): these slides set it at y 250 — 13.5 pt
#: of empty slide under the row's ink, itself the fault ``label_far_under_shape`` now names. At
#: 242 its ink begins at 237.5, 5.5 pt under the tallest shape a row of this slide holds (the
#: 24-pt bars: 220 + 12 = 232) — within the 4 pt of air and the 10-pt label's 2.1-pt halo.
OWN_ROW_Y = 242.0


def _slipped_cdr(lay: dict[str, Any], ghost_x: float, **label: Any) -> dict[str, Any]:
    """``clean()`` with its CDR slipped: the solid diamond stays at x 600, its ghost stands at
    ``ghost_x`` and the move's connector runs between them, 15 pt above the row's centre."""
    lay["items"][1].update(
        ghost_milestone=True,
        ghost_x0=ghost_x,
        ghost_x1=ghost_x,
        ghost_ms=20.0,
        arrow_x0=ghost_x,
        arrow_x1=600.0,
        arrow_y=205.0,
        **label,
    )
    return lay


def test_mutation_a_label_beside_its_prior_ghost_is_named() -> None:
    """Review of 2026-12-01 (the operator's six rows, "Boots 2"): every box apart, and the label
    — which states the CURRENT date — standing 3 pt from the ghost, the solid diamond beyond it."""
    lay = _slipped_cdr(clean(), 540.0)  # the label still right of the solid diamond: its own
    assert faults(lay) == [] and advisories(lay) == []
    lay = _slipped_cdr(clean(), 540.0, label_x=527.0, label_anchor="end")  # left of the ghost
    (found,) = faults(lay)
    assert found.kind == "label_not_by_own_shape" and found.where == "item:1"
    assert "3.0 pt from its own PRIOR ghost" in found.detail and "CDR (9/25/27)" in found.detail
    assert "63.0 pt from its own shape" in found.detail
    # BETWEEN the two, beside the solid diamond, is the label's own side again
    lay = _slipped_cdr(clean(), 400.0, label_x=587.0, label_anchor="end")
    assert faults(lay) == [] and advisories(lay) == []
    # ... and equally near both is not "nearer the ghost": the solid shape is drawn over it
    lay = _slipped_cdr(clean(), 600.0)
    assert faults(lay) == []
    # a row with NO current shape has only its ghost: clean()'s REMOVED milestone stands by it
    removed = clean()["items"][3]
    assert removed["x0"] is None and removed["ghost_x0"] == 300.0 and removed["label_x"] == 314.0
    # a pulled-in bar: the ghost's tail runs on past the solid bar, and the check and the label
    # stand after the tail. The check is part of the label's run — it does not make the ghost's
    # side the label's own
    lay = clean()
    end = lay["items"][2]["x1"]
    lay["items"][2].update(ghost_x1=end + 40.0, arrow_x0=end + 40.0, arrow_x1=end)
    lay["items"][2].update(done_x=end + 49.0, label_x=end + 58.0)
    (found,) = faults(lay)
    assert found.kind == "label_not_by_own_shape" and found.where == "item:2"
    assert "3.5 pt from its own PRIOR ghost" in found.detail
    assert "43.5 pt from its own shape" in found.detail
    lay["items"][2].update(done=False, done_x=None, label_x=end + 43.0)  # and without a check
    (found,) = faults(lay)
    assert "3.0 pt from its own PRIOR ghost" in found.detail and "43.0 pt from its" in found.detail


def test_mutation_a_label_nearer_another_items_shape_than_its_own_is_named() -> None:
    lay = clean()
    end = next(t for t in oracle.text_boxes(lay) if (t.role, t.n) == ("label", 0)).x1
    # the CDR's diamond 2 pt after Boots 1's label, which stands 4 pt after Boots 1's own bar
    lay["items"][1].update(y=130.0, x0=end + 12.0, x1=end + 12.0, label_x=end + 26.0)
    (found,) = faults(lay)
    assert found.kind == "label_not_by_own_shape" and found.where == "item:0"
    assert "2.0 pt from the diamond of item:1" in found.detail
    assert "4.0 pt from its own shape" in found.detail
    lay["items"][1].update(x0=end + 14.5, x1=end + 14.5)  # 4.5 pt: its own bar is the nearer
    assert faults(lay) == []
    # the label and its tag are one run: the tag between the text and the shape is not a gap
    lay = clean()
    box = {(t.role, t.n): t for t in oracle.text_boxes(lay)}[("label", 3)]
    lay["items"][3].update(label_anchor="end", label_x=287.0, badge_x=235.0)  # text, tag, ghost
    assert faults(lay) == []
    assert box.x1 - box.x0 > 100  # (the text alone would stand 54 pt from its ghost)


def test_mutation_a_label_on_rows_of_its_own_under_its_ghost_is_named() -> None:
    """Review of 2026-12-01 ("Short one"): the label on a row of its own, set under the PRIOR
    ghost — 540 pt from the solid diamond it names."""
    own = {"lines": ["CDR (9/25/27)"], "label_y": OWN_ROW_Y}
    lay = _slipped_cdr(clean(), 400.0, label_x=590.0, **own)  # under the solid diamond
    assert faults(lay) == [] and advisories(lay) == []
    lay = _slipped_cdr(clean(), 400.0, label_x=390.0, **own)  # under the ghost
    (found,) = faults(lay)
    assert found.kind == "label_not_by_own_shape" and found.where == "item:1"
    assert "it stands under its PRIOR ghost" in found.detail and "134.0 pt from its" in found.detail
    lay = _slipped_cdr(clean(), 400.0, label_x=470.0, **own)  # under neither
    (found,) = faults(lay)
    assert found.kind == "label_not_by_own_shape" and "PRIOR ghost" not in found.detail
    # a label wider than the two are apart stands under both: under its own shape is enough
    wide = "CDR, the critical design review of the whole vehicle (9/25/27)"
    lay = _slipped_cdr(clean(), 400.0, label_x=380.0, label_y=OWN_ROW_Y, lines=[wide], label=wide)
    assert faults(lay) == []
    # START-anchored and set in a wider face by the PDF: held to the chart's right edge it ends
    # short of that edge in this face. "Under" is judged to where the WIDEST face ends it.
    caps = "CDR CRITICAL DESIGN REVIEW OF THE WHOLE VEHICLE (9/25/27)"
    plex = oracle.om.text_width(caps, 10.0, oracle.om.SANS_400)
    helv = oracle.om.text_width(caps, 10.0, oracle.om.HELVETICA)
    assert helv - plex > 5.0, "an all-capitals label is wider in Helvetica"
    start = 590.0 - (plex + helv) / 2  # Plex ends short of the diamond's tip, Helvetica past it
    lay = _slipped_cdr(clean(), 300.0, label_x=start, label_y=OWN_ROW_Y, lines=[caps], label=caps)
    lay["items"][1]["name"] = "CDR"
    assert faults(lay) == []
    lay["items"][1]["label_x"] = start - (helv - plex)  # short of it in every face
    assert [f.kind for f in faults(lay)] == ["label_not_by_own_shape"]


def test_mutation_under_a_date_window_the_connectors_end_stands_for_the_shape() -> None:
    """A row whose current side lies beyond a date window's edge is drawn as its ghost and a
    connector to that edge. The label states where the item now IS: by the connector's end."""

    def out_of_window(**label: Any) -> dict[str, Any]:
        lay = _slipped_cdr(clean(), 540.0, **label)  # the ghost at 540, the connector to x 821
        lay["items"][1].update(x0=None, x1=None, milestone=None, arrow_x1=821.0)
        return lay

    lay = out_of_window(label_x=818.0, label_anchor="end")  # ends 3 pt short of the edge
    assert faults(lay) == [] and advisories(lay) == []
    lay = out_of_window(label_x=527.0, label_anchor="end")  # left of the ghost it left
    (found,) = faults(lay)
    assert found.kind == "label_not_by_own_shape" and "its own PRIOR ghost" in found.detail
    lay = out_of_window(label_x=553.0)  # right of the ghost, 200 pt from the edge
    assert [f.kind for f in faults(lay)] == ["label_not_by_own_shape"]
    # on a row of its own: under the connector's last em, not under the ghost
    own = {"lines": ["CDR (9/25/27)"], "label_y": OWN_ROW_Y}
    assert faults(out_of_window(label_x=754.0, **own)) == []  # its box ends 820, 1 pt inside
    (found,) = faults(out_of_window(label_x=530.0, **own))
    assert "from its connector end" in found.detail and "under its PRIOR ghost" in found.detail
    # a REMOVED row has no connector: its ghost IS its shape (clean()'s fourth item, unchanged)
    lay = out_of_window(label_x=818.0, label_anchor="end")
    assert lay["items"][3]["arrow_x0"] is None and lay["items"][3]["x0"] is None


def test_mutation_a_shape_at_the_height_of_anothers_label_row_is_named() -> None:
    """Review of 2026-12-01: a label's own rows hold no shape of another item — a label 80 pt
    from a foreign diamond on ITS row intersects nothing and still reads as that diamond's."""
    own = {"lines": ["CDR (9/25/27)"], "label_x": 590.0, "label_y": OWN_ROW_Y}
    lay = clean()
    lay["items"][1].update(**own)
    assert faults(lay) == []
    lay["items"][0].update(y=250.0)  # Boots 1's bar now stands on the CDR label's row, x 200..400
    (found,) = faults(lay)
    assert found.kind == "label_row_shared" and found.where == "item:1"
    assert "at the height of the bar of item:0" in found.detail
    lay["items"][0].update(y=236.0)  # half on that row: its lower edge is inside the line's box
    assert [f.kind for f in faults(lay)] == ["label_row_shared"]
    # RE-DERIVED 2026-12-01 with OWN_ROW_Y (the bar at y 232 ended 244, under a line at 245.5)
    lay["items"][0].update(y=225.0)  # the bar ends 237, the line's ink starts 237.5
    assert faults(lay) == []
    # a second line has its row too; the shape's OWN row may hold other items' shapes
    lay = clean()
    lay["items"][1].update(lines=["CDR", "(9/25/27)"], label_x=590.0, label_y=240.0)
    assert faults(lay) == []
    lay["items"][0].update(y=252.0)  # at the SECOND line's height (ink 247.5..257.5)
    assert [f.kind for f in faults(lay)] == ["label_row_shared"]
    lay = clean()
    lay["items"][1].update(**own)
    lay["items"][0].update(y=220.0)  # beside the CDR's diamond, on the SHAPE's row: allowed
    assert faults(lay) == []


def test_mutation_a_label_on_rows_of_its_own_far_under_its_shape_is_named() -> None:
    """Lead's finding of 2026-12-01: the rows fill the slide, so a label set one row PITCH under
    its shape stood 70 pt under its diamond on a list of six rows (138.8 pt in the population) —
    every box apart, under the right shape, and nobody's. It BEGINS just under its shape's row."""
    own = {"lines": ["CDR (9/25/27)"], "label_x": 590.0}
    lay = clean()
    # the row's ink is the tallest shape a row of the SLIDE holds — its 24-pt bars — not the
    # label's own 20-pt diamond: a label line clears every shape of the row above it
    assert oracle.scene(lay).row_ink == 12.0 and lay["items"][1]["ms"] == 20.0
    lay["items"][1].update(**own, label_y=OWN_ROW_Y)  # ink from 237.5: 5.5 pt under y 232
    assert faults(lay) == [] and advisories(lay) == []
    # one row pitch under its diamond (this slide's rows are 60 pt apart): where each one stood
    lay["items"][1].update(label_y=220.0 + lay["row_h"])
    (found,) = faults(lay)
    assert found.kind == "label_far_under_shape" and found.where == "item:1"
    assert "'CDR (9/25/27)'" in found.detail
    assert "begins 43.5 pt under the ink of its shape's row (which ends y 232.0)" in found.detail
    assert "at most 6.1 pt of empty slide" in found.detail
    # the bound: 4 pt of air and the label's own halo (0.21 em of a 10-pt label), to the tenth
    lay["items"][1].update(label_y=232.0 + 6.1 + 4.5)
    assert faults(lay) == []
    lay["items"][1].update(label_y=232.0 + 6.2 + 4.5)
    assert [f.kind for f in faults(lay)] == ["label_far_under_shape"]
    # a WRAPPED label is held by its first line; the lines after it follow at their pitch
    lay["items"][1].update(lines=["CDR", "(9/25/27)"], label_y=OWN_ROW_Y)
    assert faults(lay) == []
    lay["items"][1].update(label_y=260.0)
    assert [f.kind for f in faults(lay)] == ["label_far_under_shape"]
    # a shape DRAWN taller than the slide's sizes is the row's ink too: under a 34-pt diamond
    # the same label may begin 5 pt lower, and no further
    lay = clean()
    lay["items"][1].update(**{**own, "label_x": 583.0}, ms=34.0, label_y=OWN_ROW_Y + 5.0)
    assert oracle.scene(lay).row_ink == 17.0
    assert faults(lay) == []
    lay["items"][1].update(label_y=OWN_ROW_Y + 6.0)
    assert [f.kind for f in faults(lay)] == ["label_far_under_shape"]
    # a REMOVED row has only its ghost, and the rule is the same under it (its tag stays on the
    # shape's row): clean()'s fourth item, on a row of its own
    lay = clean()
    gone = lay["items"][3]
    gone.update(lines=[gone["label"]], label_x=290.0, label_y=430.0 + 22.0, badge_x=314.0)
    assert faults(lay) == []
    gone.update(label_y=430.0 + 40.0)
    (found,) = faults(lay)
    assert found.kind == "label_far_under_shape" and found.where == "item:3"
    # ... and a label BESIDE its shape is not this rule's business, wherever it stands
    assert not oracle.scene(clean()).wrapped


def test_mutation_a_summary_line_past_its_box_is_named() -> None:
    lay = clean()
    lay["summaries"][1]["lines"][1] = "MET Testing: finish +30 cal d (3/31/27 to 4/30/27)"
    assert kinds(lay) == {"summary_outside_box", "off_slide"}  # 50 x 3.6 = 180 pt from x 828.5
    lay = clean()
    lay["summaries"][0].update(y0=75.0, y1=79.0)
    assert kinds(lay) == {"summary_outside_box"}


def test_mutation_the_data_date_line_on_a_label_is_named_unless_a_gap_is_declared() -> None:
    lay = clean()
    lay["today_x"], lay["today_label_x"] = 520.0, 523.0  # through two labels, 10 pt each
    found = faults(lay)
    assert [f.kind for f in found] == ["today_line_on_label", "today_line_on_label"]
    assert "MET Testing" in found[1].detail and "Boots 1" in found[0].detail
    lay["today_gaps"] = [(125.0, 136.0), (325.0, 336.0)]  # the two labels' boxes, to the tenth
    assert faults(lay) == []
    lay["today_gaps"] = [{"y0": 126.4, "y1": 134.6}, (325.0, 336.0)]
    assert faults(lay) == []  # a tenth of an em short at each end still covers the ink
    lay["today_gaps"] = [(125.0, 136.0), (331.0, 336.0)]  # the second covers half its label
    assert [f.detail for f in faults(lay)] == [found[1].detail]
    # a tag is part of its row's text
    lay = clean()
    lay["today_x"], lay["today_label_x"] = 490.0, 493.0
    assert kinds(lay) == {"today_line_on_label"}


def test_mutation_the_data_date_line_on_a_month_label_follows_the_flag(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    lay = clean()
    lay["today_x"], lay["today_label_x"] = 198.0, 201.0  # through "Feb"
    assert kinds(lay) == {"today_line_on_text"}
    lay["today_gaps"] = [(63.0, 70.0)]
    assert faults(lay) == []
    del lay["today_gaps"]
    monkeypatch.setattr(oracle, "TODAY_LINE_ON_HEADER_IS_FAULT", False)
    assert faults(lay) == [] and by_kind(advisories(lay)) == {"today_line_on_header": 1}


def test_mutation_a_row_neither_drawn_nor_named_is_missing() -> None:
    lay = clean()
    del lay["items"][1]  # the CDR is not on the slide
    assert kinds(lay, expect=EXPECT) == {"item_missing"}
    assert faults(lay) == []  # ... which only the operator's list can tell
    lay["left_off"] = ["Flight Manifests \u00b7 CDR (row 3)"]
    assert faults(lay, expect=EXPECT) == []
    lay["left_off"] = [{"name": "CDR", "lane": "Flight Manifests"}]
    assert faults(lay, expect=EXPECT) == []
    # drawn in ANOTHER swimlane is not drawn
    lay = clean()
    lay["items"][1].update(lane=1, y=380.0)
    assert "item_missing" in kinds(lay, expect=EXPECT)


def test_mutation_a_band_or_title_that_is_not_the_operators_is_named() -> None:
    lay = clean()
    lay["lanes"][1].update(name="Crew", lines=["Crew"])  # whole per its own fields; not theirs
    lay["legend"][2]["label"] = "Crew"
    assert faults(lay) == []
    assert kinds(lay, expect=EXPECT) == {"item_missing"}  # its rows are in no swimlane they named
    lay = clean()
    lay["lanes"][1].update(name="CREW LIFE", lines=["CREW LIFE"])
    lay["legend"][2]["label"] = "CREW LIFE"
    assert kinds(lay, expect=EXPECT) == {"lane_not_operators"}
    spelled = dataclasses.replace(EXPECT, lanes=("Flight Manifests", "CREW LIFE", "Crew Life"))
    assert faults(lay, expect=spelled) == []  # a spelling the list carries is the operator's
    lay = clean()
    lay["title"] = "Program rev"
    assert kinds(lay, expect=EXPECT) == {"title_cut"}
    # a title that wraps is whole — and its second line needs the room the subtitle had.
    # RE-DERIVED 2026-12-01 (ADR-0546): this used to wrap "Program review" itself, which the
    # header zone holds on one line — the unforced break R6 now names (its own test is below).
    # The title here is one the zone CANNOT hold on a line at 9 pt.
    long, first = LONG_TITLE, LONG_TITLE_HEAD
    assert oracle._fits(first, 9.0, oracle.TITLE_SET, 930.0)
    assert not oracle._fits(f"{first} Program", 9.0, oracle.TITLE_SET, 930.0)
    asked = dataclasses.replace(EXPECT, title=long)
    lay.update(title=long, title_lines=[first, long[len(first) + 1 :]], title_pt=9.0)
    assert kinds(lay, expect=asked) == {"text_on_text"}
    lay["sub_y"] = 44.0
    assert faults(lay, expect=asked) == []
    assert [t.pt for t in oracle.text_boxes(lay) if t.role == "title"] == [9.0, 9.0]


def test_logic_links_are_counted_and_reported_never_failed() -> None:
    """Flag F5: shafts, heads and type tags stay exempt (the operator's ruling of 2026-10-01)
    until that ruling is confirmed against the new ask — so the oracle REPORTS them."""
    lay = clean()
    lay["links"] = [
        {
            "pred": "a",
            "succ": "b",
            "kind": "SS",
            "shaft": [[400.0, 130.0], [450.0, 130.0], [450.0, 330.0]],  # along Boots 1's label
            "head": [[452.0, 330.0], [447.8, 327.9], [447.8, 332.1]],  # on MET Testing's label
            "tag": "SS",
            "tag_x": 452.0,
            "tag_y": 133.0,  # on Boots 1's label
            "tag_anchor": "start",
            "tag_pt": 5.0,
        }
    ]
    assert faults(lay) == []
    assert by_kind(advisories(lay)) == {
        "link_shaft_on_text": 2,
        "link_head_on_text": 1,
        "link_tag_on_text": 1,
    }
    lay["links"][0].update(tag_x=250.0, tag_y=131.0)  # the tag on Boots 1's bar
    assert "link_tag_on_glyph" in by_kind(advisories(lay)) and faults(lay) == []
    lay["today_x"], lay["today_label_x"] = 252.0, 255.0  # the data-date line through that tag
    assert "today_line_on_link_tag" in by_kind(advisories(lay)) and faults(lay) == []
    lay["links"][0].update(tag_x=958.0)
    assert "link_tag_off_slide" in by_kind(advisories(lay)) and faults(lay) == []


def test_the_layouts_own_reserves_are_compared_with_the_ink_and_reported() -> None:
    lay = clean()
    lay["items"][0]["label_w"] = 60.0  # the label is 133.6 pt in IBM Plex Sans 400
    assert faults(lay) == []  # a short reserve is not itself an overlap ...
    assert by_kind(advisories(lay)) == {"reserve_short": 1}  # ... but a painter will squeeze it


def test_measured_boxes_replace_the_models_widths_one_text_at_a_time() -> None:
    """The browser hook: ``measured[(role, n)] = (x0, x1)`` — a later stage feeds what Chromium
    painted, and the same rules judge it."""
    lay = clean()
    box = next(t for t in oracle.text_boxes(lay) if (t.role, t.n) == ("label", 3))
    assert faults(lay, measured={("label", 3): (box.x0, box.x1)}) == []
    assert kinds(lay, measured={("label", 3): (box.x0, 480.0)}) == {"text_on_text"}  # onto its tag
    assert kinds(lay, measured={("title", 0): (14.0, 1228.3)}) == {"off_slide"}
    # furniture a painter adds (a deck's source line) is held to the same page
    line = oracle.Box("furniture", 0, "Source: a.xlsx", 14.0, 507.0, 300.0, 514.0, "deck", 5.5, "")
    assert kinds(lay, furniture=[line]) == {"text_on_text", "label_on_glyph"}
    assert faults(copy.deepcopy(clean())) == []  # and none of the above left a mark on the slide


# ── the page (ADR-0546): nothing supplied, and six rules that tie a zone to its page ──────────

#: A title the 16:9 header zone (930 pt, x 14 to 944) cannot hold on one line at 9 pt:
#: "Program review" fifteen times. Twelve of them are a line of 893.7 pt at 9 pt in the widest
#: face a painter sets a title in (Helvetica-Bold at 16/15), and one more word passes the edge.
LONG_TITLE = " ".join(["Program review"] * 15)
LONG_TITLE_HEAD = " ".join(["Program review"] * 12)
#: Nine of them: 1,116 pt at the title's full 15 pt — too wide for the 16:9 zone, which holds it
#: at 12 pt (892.8) and not at 13 (967.2); the 11 x 17 zone (1,194 pt) holds it at 15.
MID_TITLE = " ".join(["Program review"] * 9)

EXPECT_11X17 = dataclasses.replace(EXPECT, page=(1224.0, 792.0))


def clean_11x17() -> dict[str, Any]:
    """The slide of :func:`clean` laid out BY HAND on the 11 x 17 page (1224 x 792 pt). The
    furniture is the 16:9 slide's, in points (ruling 3): the name column, the header and the
    timescale stand where they stood; the content runs to x 1208 (16 pt inside the page), the
    CHANGE SUMMARY column is the same 118 pt, 5 pt right of a chart that now ends 1085; the
    legend's rule stands at y 756 (36 above the foot) and the swimlanes run down to 748.5,
    the 7.5-pt caption strip above it."""
    lay = clean()
    lay.update(w=1224.0, h=792.0, x1=1085.0, summary_x0=1090.0, summary_x1=1208.0)
    lay.update(lanes_y1=748.5, legend_y0=756.0, today_label_y=754.0, row_h=110.0)
    lay["lanes"][0].update(y0=75.0, y1=410.0)
    lay["lanes"][1].update(y0=412.0, y1=748.5)
    for item, y in zip(lay["items"], (190.0, 320.0, 520.0, 660.0), strict=True):
        item["y"] = y
    lay["items"][2]["arrow_y"] = 502.0
    lay["summaries"][0].update(x0=1090.0, x1=1208.0, y0=75.0, y1=410.0)
    lay["summaries"][1].update(x0=1090.0, x1=1208.0, y0=412.0, y1=748.5)
    lay["years"] = [{"x0": 112.0, "x1": 1085.0, "label": "2027", "shade": 0}]
    for entry in lay["legend"]:
        entry["y"] = 765.0
    return lay


def clean_timeline() -> dict[str, Any]:
    """:func:`clean` as a TIMELINE slide: no CHANGE SUMMARY column, the chart itself running to
    the content's right edge (x 944 on the 16:9 page)."""
    lay = clean()
    for key in ("summaries", "summary_x0", "summary_x1"):
        del lay[key]
    lay["x1"] = 944.0
    lay["years"] = [{"x0": 112.0, "x1": 944.0, "label": "2027", "shade": 0}]
    return lay


def test_the_hand_built_pages_are_clean_and_are_not_one_slide_under_two_names() -> None:
    assert faults(clean(), expect=EXPECT) == []
    assert faults(clean_11x17(), expect=EXPECT_11X17) == [] and advisories(clean_11x17()) == []
    assert faults(clean_timeline(), expect=EXPECT) == [] and advisories(clean_timeline()) == []
    small, large, line = oracle.scene(clean()), oracle.scene(clean_11x17()), clean_timeline()
    assert (small.w, small.h, large.w, large.h) == (960.0, 540.0, 1224.0, 792.0)
    assert (small.summary_x, large.summary_x) == ((826.0, 944.0), (1090.0, 1208.0))
    assert (small.chart_x1, large.chart_x1) == (821.0, 1085.0)
    assert (small.legend_y0, large.legend_y0) == (504.0, 756.0)
    assert (small.lanes_y1, large.lanes_y1) == (496.5, 748.5)
    assert oracle.scene(line).summary_x is None and oracle.scene(line).chart_x1 == 944.0
    assert "summary-head" not in {t.role for t in oracle.text_boxes(line)}
    # the same 21 texts and 13 shapes on the larger page — laid out again, not scaled and not
    # copied: the title, the subtitle and the month labels stand where the 16:9 slide has them
    # (its furniture, in points), and every text of every other role has moved
    assert len(large.texts) == len(small.texts) == 21 and len(large.glyphs) == 13
    pairs = list(zip(small.texts, large.texts, strict=True))
    assert all(a.role == c.role and a.text == c.text for a, c in pairs)
    still = {a.role for a, c in pairs if (a.x0, a.y0) == (c.x0, c.y0)}
    moved = {a.role for a, c in pairs if (a.x0, a.y0) != (c.x0, c.y0)}
    assert still == {"title", "subtitle", "month"}
    assert moved == {
        "year",
        "summary-head",
        "lane-name",
        "summary",
        "label",
        "badge",
        "caption",
        "legend",
    }


def test_mutation_a_slide_on_a_page_that_was_not_asked_for_is_named() -> None:
    """R1. The Compare that STAYED 960 x 540 when 11 x 17 was asked for is, by every other
    rule, a correct slide: only the ask can name it."""
    (found,) = faults(clean(), expect=EXPECT_11X17)
    assert found.kind == "page_not_asked" and found.where == "page"
    assert found.detail == "the layout says 960 x 540; 1224 x 792 was asked for"
    assert kinds(clean_11x17(), expect=EXPECT) == {"page_not_asked"}
    assert kinds(clean(), expect=dataclasses.replace(EXPECT, page=(960.0, 792.0))) == {
        "page_not_asked"
    }
    assert faults(clean()) == []  # with no ask there is nothing to hold the page to ...
    with pytest.raises(TypeError, match="page"):  # ... and no ask can leave the page out
        Expect(lanes=EXPECT.lanes, items=EXPECT.items, title=EXPECT.title)  # type: ignore[call-arg]
    with pytest.raises(TypeError):  # by keyword only: a fourth positional is not a page
        Expect(EXPECT.lanes, EXPECT.items, EXPECT.title, (960.0, 540.0))  # type: ignore[misc]


def test_mutation_a_16_9_slide_that_only_says_it_is_11x17_is_named() -> None:
    """The plan attack's finding, by hand: ``w`` and ``h`` changed and nothing else. The slide
    is drawn in the top-left 960 x 540 of the page it names — 0 faults until 2.3."""
    for build in (clean, clean_timeline):
        lay = build()
        lay.update(w=1224.0, h=792.0)
        found = faults(lay, expect=EXPECT_11X17)
        assert {f.kind for f in found} == {"content_right", "legend_not_at_foot"}, build.__name__
        right = next(f for f in found if f.kind == "content_right")
        assert "is 944.0: on a page 1224 wide the content ends 1208.0" in right.detail
        foot = next(f for f in found if f.kind == "legend_not_at_foot")
        assert "the legend's rule is 504.0, above its place" in foot.detail
        assert "on a page 792 tall the rule stands 756.0 and the ink ends by 774.5" in foot.detail


def test_mutation_content_that_does_not_end_16_pt_inside_the_page_is_named() -> None:
    """R2, on the field that IS the content's edge: a Compare's ``summary_x1``, a Timeline's
    ``x1``."""
    lay = clean()  # the whole content moved 10 pt left: scale, chart, column and boxes in step
    lay.update(x1=811.0, summary_x0=816.0, summary_x1=934.0)
    lay["years"][0]["x1"] = 811.0
    for box in lay["summaries"]:
        box.update(x0=816.0, x1=934.0)
    (found,) = faults(lay, expect=EXPECT)
    assert (found.kind, found.where) == ("content_right", "summary_x1")
    assert found.detail == "summary_x1 is 934.0: on a page 960 wide the content ends 944.0"
    lay = clean_timeline()  # the chart and its scale 14 pt short of the edge
    lay["x1"] = lay["years"][0]["x1"] = 930.0
    (found,) = faults(lay, expect=EXPECT)
    assert (found.kind, found.where) == ("content_right", "x1")
    lay["x1"] = lay["years"][0]["x1"] = 950.0  # past the edge is not the content's edge either
    assert kinds(lay) == {"content_right"}
    lay["x1"] = lay["years"][0]["x1"] = 944.04  # float dust is not a zone
    assert faults(lay) == []
    # the FIELD right and the DRAWING not: a chart stated to the page's edge whose time scale
    # still ends where the 16:9 chart ends — what a field alone could never show
    lay = clean_11x17()
    lay["years"][0]["x1"] = 821.0
    (found,) = faults(lay, expect=EXPECT_11X17)
    assert (found.kind, found.where) == ("content_right", "years")
    assert found.detail == (
        "the time scale's bands end 821.0; the chart is stated to end 1085.0 (x1)"
    )
    lay["years"] = [
        {"x0": 112.0, "x1": 600.0, "label": "2027", "shade": 0},
        {"x0": 600.0, "x1": 1085.0, "label": "2028", "shade": 1},
    ]
    assert faults(lay, expect=EXPECT_11X17) == []  # the LAST band's end is the scale's
    # the 16:9 content edge left on the 11 x 17 page: chart, column and boxes where they were
    lay = clean_11x17()
    lay.update(x1=821.0, summary_x0=826.0, summary_x1=944.0)
    for box in lay["summaries"]:
        box.update(x0=826.0, x1=944.0)
    lay["years"][0]["x1"] = 821.0
    assert kinds(lay, expect=EXPECT_11X17) == {"content_right"}


def test_mutation_a_chart_that_does_not_meet_the_summary_column_is_named() -> None:
    """R3. The attack's ``X1`` left at 821 on the 11 x 17 page: the column where it belongs and
    a dead band of 269 pt between it and the chart — 0 faults until 2.3."""
    lay = clean_11x17()
    lay["x1"] = 821.0
    lay["years"][0]["x1"] = 821.0
    (found,) = faults(lay, expect=EXPECT_11X17)
    assert (found.kind, found.where) == ("chart_meets_summary", "summary")
    assert "the chart ends 821.0, the column spans 1090.0..1208.0" in found.detail
    assert "269.0 pt apart and 118.0 wide, not 5 and 118" in found.detail
    lay = clean()  # a column 3 pt narrower, from its left (its lines still inside their boxes)
    lay["summary_x0"] = 829.0
    for box in lay["summaries"]:
        box["x0"] = 829.0
    (found,) = faults(lay, expect=EXPECT)
    assert found.kind == "chart_meets_summary" and "8.0 pt apart and 115.0 wide" in found.detail
    lay = clean()  # the chart (and its scale) running INTO the column
    lay["x1"] = 830.0
    lay["years"][0]["x1"] = 830.0
    assert kinds(lay, expect=EXPECT) == {"chart_meets_summary"}
    # a BOX that is not in the column the layout states (a box built with the other page's
    # edges while the fields moved): named by box
    lay = clean_11x17()
    lay["summaries"][1].update(x0=826.0, x1=944.0)
    found = [f for f in faults(lay, expect=EXPECT_11X17) if f.kind == "chart_meets_summary"]
    assert [(f.where, f.detail) for f in found] == [
        ("summary:1", "box x 826.0..944.0 is not the column 1090.0..1208.0")
    ]
    assert "chart_meets_summary" not in kinds(clean_timeline())  # a Timeline has no column


def _legend_at(lay: dict[str, Any], rule: float, *rows: float) -> dict[str, Any]:
    """``lay`` with its legend's rule at ``rule``, its swimlanes ending the caption strip above
    it, and one legend entry on each of ``rows`` (baselines) — the first three are clean()'s."""
    lay.update(legend_y0=rule, lanes_y1=rule - 7.5, today_label_y=rule - 2.0)
    lay["lanes"][-1]["y1"] = rule - 7.5
    if "summaries" in lay:
        lay["summaries"][-1]["y1"] = rule - 7.5
    first = lay["legend"]
    lay["legend"] = [dict(first[i % 3], y=y, x=first[i % 3]["x"]) for i, y in enumerate(rows)]
    for i, entry in enumerate(lay["legend"]):
        if i >= 3:  # a further row: entries of the two swimlanes again would be a second chip
            # (2026-12-02, ADR-0546 ruling 13: a row wraps only when its next entry does not
            # fit - so a further row's entry is one the row before cannot hold: 662 pt of text)
            entry.update(kind="milestone", label=f"Milestone {i} " + "review " * 30, x=108.0)
    return lay


def test_mutation_a_legend_that_is_not_at_the_foot_of_its_page_is_named() -> None:
    """R4. The legend's rule stands 36 pt above the foot and its ink ends by 17.5 pt above it;
    a legend that needs more lines grows UPWARD and its last line still ends AT that floor."""
    # the 16:9 legend on a taller page: everything else of the slide is as the page is wide
    lay = clean()
    lay["h"] = 792.0
    (found,) = faults(lay)
    assert (found.kind, found.where) == ("legend_not_at_foot", "legend")
    assert "the legend's rule is 504.0, above its place, and its last line's ink ends 514.3" in (
        found.detail
    )
    # a rule BELOW its place
    lay = _legend_at(clean(), 510.0, 519.0, 519.0, 519.0)
    (found,) = faults(lay, expect=EXPECT)
    assert found.kind == "legend_not_at_foot" and "is 510.0, below its place" in found.detail
    # the rule in place and a third line under it: the rows run toward the page's foot
    lay = _legend_at(clean(), 504.0, 513.0, 513.0, 513.0, 524.0)
    (found,) = faults(lay, expect=EXPECT)
    assert found.kind == "legend_not_at_foot" and "ink ends 525.3, past the floor" in found.detail
    # GROWN upward for three lines, the last one's ink at the floor (522.5): the design
    lay = _legend_at(clean(), 493.2, 499.2, 499.2, 499.2, 510.2, 521.2)
    assert faults(lay, expect=EXPECT) == [] and oracle.scene(lay).legend_low == pytest.approx(522.5)
    # ... and risen WITHOUT filling down to the floor: page the swimlanes should have had
    lay = _legend_at(clean(), 493.2, 499.2, 499.2, 499.2, 510.2)
    assert kinds(lay, expect=EXPECT) == {"legend_not_at_foot"}
    # a legend with no entry has only its rule to place
    lay = clean()
    lay["legend"] = []
    assert faults(lay, expect=EXPECT) == []
    lay = _legend_at(clean(), 493.2)
    assert kinds(lay, expect=EXPECT) == {"legend_not_at_foot"}
    # the 11 x 17 page with its legend where the 16:9 page has it (the swimlanes following it)
    lay = _legend_at(clean_11x17(), 504.0, 513.0, 513.0, 513.0)
    lay["lanes"][1]["y0"], lay["summaries"][1]["y0"] = 300.0, 300.0
    lay["lanes"][0]["y1"], lay["summaries"][0]["y1"] = 298.0, 298.0
    for item, y in zip(lay["items"], (130.0, 220.0, 380.0, 450.0), strict=True):
        item["y"] = y
    lay["items"][2]["arrow_y"] = 362.0
    assert kinds(lay, expect=EXPECT_11X17) == {"legend_not_at_foot"}


def test_mutation_swimlanes_that_end_short_of_the_caption_strip_are_named() -> None:
    """R5. Between the last band and the legend's rule stands one caption line and at most two
    points of air: 2.2's strip is 7.5 pt."""
    assert oracle.CAPTION_PT + oracle.CAPTION_AIR == 8.0

    def lanes_to(lay: dict[str, Any], y: float) -> dict[str, Any]:
        lay.update(lanes_y1=y, today_label_y=y + 5.5)
        lay["lanes"][-1]["y1"] = y
        lay["summaries"][-1]["y1"] = y
        return lay

    lay = lanes_to(clean(), 470.0)
    (found,) = faults(lay, expect=EXPECT)
    assert (found.kind, found.where) == ("lanes_short_of_caption", "lanes")
    assert found.detail == (
        "the swimlanes end 470.0, 34.0 pt above the legend's rule (504.0):"
        " the caption's strip is at most 8 pt"
    )
    assert faults(lanes_to(clean(), 496.0), expect=EXPECT) == []  # 8.0: the bound itself
    assert kinds(lanes_to(clean(), 495.9), expect=EXPECT) == {"lanes_short_of_caption"}
    # the 16:9 swimlanes on a taller page whose legend IS at its foot
    lay = clean()
    lay.update(h=792.0, legend_y0=756.0)
    for entry in lay["legend"]:
        entry["y"] = 765.0
    (found,) = faults(lay)
    assert found.kind == "lanes_short_of_caption" and "259.5 pt above the legend's" in found.detail


def test_mutation_a_header_fitted_to_a_narrower_zone_than_its_pages_is_named() -> None:
    """R6. The header zone runs from the name column's left edge to the content's right edge
    (930 pt on the 16:9 page, 1,194 on 11 x 17): a line breaks only where the next word would
    pass that edge, in every face a painter sets it in at that painter's scale."""
    lay = clean()  # a break nothing forced: "Program review" is 72 pt of a 930-pt zone
    lay.update(title_lines=["Program", "review"], title_pt=9.0, sub_y=44.0)
    (found,) = faults(lay, expect=EXPECT)
    assert (found.kind, found.where) == ("header_short_of_edge", "title")
    assert found.detail == (
        "line 1 'Program' breaks before 'review', which still fits the 930.0-pt zone"
        " (to x 944.0) at 9 pt"
    )
    # ... and a break the zone DOES force is the design (the same slide as the title test above)
    lay.update(
        title=LONG_TITLE, title_lines=[LONG_TITLE_HEAD, LONG_TITLE[len(LONG_TITLE_HEAD) + 1 :]]
    )
    assert faults(lay) == []
    # the subtitle is held to the same zone, in its own faces
    lay = clean()
    lay["subtitle_lines"] = ["Prior a.xlsx → current b.xlsx ·", "prepared 2026-11-30"]
    (found,) = faults(lay, expect=EXPECT)
    assert (found.kind, found.where) == ("header_short_of_edge", "subtitle")
    # a WORD broken although a line of the zone holds it whole
    lay = clean()
    lay.update(title_lines=["Program rev", "iew"], title_pt=9.0, sub_y=44.0)
    (found,) = faults(lay, expect=EXPECT)
    assert (
        found.kind == "header_short_of_edge" and "'review' is broken after line 1" in found.detail
    )
    # a word NO line holds must break, wherever: a file name of 295 characters at 9 pt ...
    word = "list_012_" + "Avionics_Propulsion_" * 14 + "x.xlsx"
    assert not oracle._fits(word, 9.0, oracle.TITLE_SET, 930.0) and " " not in word
    lay.update(title=word, title_lines=[word[:100], word[100:200], word[200:]])
    lay.update(title_y=16.0, sub_y=45.0)
    assert faults(lay) == []
    # ... and the same three lines at 5 pt, where ONE line of the zone holds the whole name
    lay["title_pt"] = 5.0
    assert oracle._fits(word, 5.0, oracle.TITLE_SET, 930.0)
    assert kinds(lay) == {"header_short_of_edge"}
    # a word no line holds may also START on a line of its own, short as the line before it is:
    # WHERE such a word is broken is the layout's own business
    lay = clean()
    lay.update(title=f"Report {word}", title_pt=7.0, title_y=14.0, sub_y=46.0)
    lay["title_lines"] = ["Report", word[:100], word[100:200], word[200:]]
    assert not oracle._fits(word, 7.0, oracle.TITLE_SET, 930.0)
    assert oracle._fits(f"Report {word[:100]}", 7.0, oracle.TITLE_SET, 930.0)
    assert "header_short_of_edge" not in kinds(lay)


def test_mutation_a_title_stepped_down_further_than_its_page_forces_is_named() -> None:
    """R6, the size: a one-line title under its full 15 pt could not be a point larger. The
    SAME header is right on the 16:9 page and short of the edge on the 11 x 17 page — which is
    the forgotten header zone (``HEAD_X1``) of the attack, by hand."""
    fits = oracle._fits
    assert fits(MID_TITLE, 12.0, oracle.TITLE_SET, 930.0)
    assert not fits(MID_TITLE, 13.0, oracle.TITLE_SET, 930.0)
    assert fits(MID_TITLE, 15.0, oracle.TITLE_SET, 1194.0)
    asked = dataclasses.replace(EXPECT, title=MID_TITLE)
    lay = clean()
    lay.update(title=MID_TITLE, title_pt=12.0)
    assert faults(lay, expect=asked) == []  # stepped down because the 930-pt zone forces it
    lay = clean_11x17()
    lay.update(title=MID_TITLE, title_pt=12.0)
    (found,) = faults(lay, expect=dataclasses.replace(asked, page=(1224.0, 792.0)))
    assert (found.kind, found.where) == ("header_short_of_edge", "title")
    assert "is set at 12 pt and fits the 1194.0-pt zone at 13 pt" in found.detail
    lay["title_pt"] = 15.0  # at its full size it is nobody's fault that it is short
    assert faults(lay) == []
    # a SHORT title under its full size, on either page
    lay = clean()
    lay["title_pt"] = 12.0
    assert kinds(lay, expect=EXPECT) == {"header_short_of_edge"}
    lay["title_pt"] = 14.5  # within a point of full: the step a ladder may leave
    assert kinds(lay, expect=EXPECT) == {"header_short_of_edge"}
    assert oracle.TITLE_FULL_PT == 15.0 and oracle.HEADER_SLACK_PT == 1.0


def test_a_deck_slides_header_is_refused_until_its_deck_states_the_room_its_marks_take() -> None:
    """R6's stated limit, made loud. A slide of a deck carries its slide tag and continuation
    notes at the header's right edge (``deck_marks``), and the header is fitted with room for
    their widest form on ANY slide — an edge no single slide can state. Until the deck's oracle
    supplies it (S0b), such a slide is NAMED: never passed against the whole width, never
    skipped. A one-slide deck carries no mark and is judged as before."""
    lay = clean()
    lay["deck_marks"] = []
    assert faults(lay, expect=EXPECT) == []
    mark = {"kind": "slide", "lines": ["slide 1 of 2"], "x": 944.0, "y": 24.0, "size": 7.0}
    lay["deck_marks"] = [mark | {"anchor": "end"}]
    (found,) = faults(lay, expect=EXPECT)
    assert (found.kind, found.where) == ("header_short_of_edge", "deck_marks")
    assert "carries 1 deck mark(s)" in found.detail and "refused, not judged" in found.detail


#: What clean() owes: it is a Compare, and it draws a data date.
REQUIRED_OF_A_COMPARE = (*oracle.REQUIRED, *oracle.REQUIRED_COMPARE, *oracle.REQUIRED_DATED)


@pytest.mark.parametrize("name", REQUIRED_OF_A_COMPARE)
@pytest.mark.parametrize("gone", ["absent", "null", "a string", "a flag", "not finite"])
def test_mutation_a_layout_that_does_not_state_a_required_field_is_refused(
    name: str, gone: str
) -> None:
    """Nothing is supplied: the page, a zone or a size the layout does not state — absent, or
    present and not a finite number — is ``field_missing`` by its name, and nothing else is
    judged. A missing field is a fault, never a pass."""
    lay = clean()
    if gone == "absent":
        del lay[name]
    else:
        lay[name] = {"null": None, "a string": "960", "a flag": True, "not finite": float("nan")}[
            gone
        ]
    found = faults(lay, expect=EXPECT)
    assert [(f.kind, f.where) for f in found] == [("field_missing", name)]
    assert "the oracle supplies none" in found[0].detail
    with pytest.raises(oracle.FieldMissing) as refused:
        oracle.scene(lay)
    assert refused.value.fields == (name,) and repr(name) in str(refused.value)
    with pytest.raises(oracle.FieldMissing):
        advisories(lay)
    with pytest.raises(oracle.FieldMissing):
        oracle.text_boxes(lay)


def test_mutation_a_layout_that_states_nothing_is_refused_field_by_field() -> None:
    # (2026-12-02, ADR-0546, S0-fix, V0-05: ``lanes_y0`` joined - the count rule read it and
    # passed in silence without it)
    assert len(oracle.REQUIRED) == 19 and oracle.REQUIRED[:2] == ("w", "h")
    assert [(f.kind, f.where) for f in faults({})] == [
        ("field_missing", name) for name in sorted(oracle.REQUIRED, key=FIELD_ORDER.index)
    ]
    # a page nothing can be on is not a page: zero or negative
    for name in ("w", "h"):
        for size in (0.0, -540.0):
            lay = clean()
            lay[name] = size
            assert [(f.kind, f.where) for f in faults(lay)] == [("field_missing", name)]
    # a Timeline owes no column; a layout with ANY of the column's three fields owes both edges
    assert faults(clean_timeline()) == []
    lay = clean_timeline()
    lay["summary_x1"] = 944.0
    assert [(f.kind, f.where) for f in faults(lay)] == [("field_missing", "summary_x0")]
    lay = clean_timeline()
    lay["summaries"] = []
    assert {f.where for f in faults(lay)} == {"summary_x0", "summary_x1"}
    # a logic link that draws a tag states its size; one that draws none owes none
    lay = clean()
    lay["links"] = [{"shaft": [[400.0, 30.0], [450.0, 30.0]], "head": [], "tag": "SS"}]
    lay["links"][0].update(tag_x=700.0, tag_y=40.0, tag_anchor="start")
    assert [(f.kind, f.where) for f in faults(lay)] == [("field_missing", "links[0].tag_pt")]
    lay["links"][0]["tag_pt"] = 5.0
    assert faults(lay) == []
    lay["links"][0].update(tag="", tag_pt=None)
    assert faults(lay) == []
    # every swimlane states the size of its name, every summary box the size of its lines: a
    # text of no stated size was a box nothing wide, which overlaps nothing
    lay = clean()
    del lay["lanes"][1]["name_pt"]
    lay["summaries"][0]["pt"] = None
    assert [(f.kind, f.where) for f in faults(lay, expect=EXPECT)] == [
        ("field_missing", "lanes[1].name_pt"),
        ("field_missing", "summaries[0].pt"),
    ]
    # a slide that draws a data date states where its caption stands; one that draws none owes
    # neither
    lay = clean()
    del lay["today_label_x"], lay["today_label_y"]
    assert {f.where for f in faults(lay)} == set(oracle.REQUIRED_DATED)
    lay["today_x"] = None
    assert faults(lay) == []


#: The order :func:`oracle.scene` asks for the required fields in (the page first).
FIELD_ORDER = (
    "w",
    "h",
    "lane_col_x0",
    "lane_col_x1",
    "label_pt",
    "bar_h",
    "ms",
    "year_y0",
    "mon_y1",
    "lanes_y1",
    "lanes_y0",
    "legend_y0",
    "x1",
    "title_pt",
    "sub_pt",
    "title_y",
    "sub_y",
    "month_pt",
    "legend_pt",
)


def _page_numbers(tree: ast.AST) -> list[tuple[int, float]]:
    """``(line, value)`` of every numeric literal in ``tree`` that is a dimension of one of the
    two pages, or a zone edge of the 16:9 slide derived from one (the content's right edge, the
    legend's rule and floor, the swimlanes' end, the chart and column edges of a Compare)."""
    page = {960.0, 540.0, 1224.0, 792.0, 944.0, 504.0, 522.5, 496.5, 821.0, 826.0}
    return [
        (node.lineno, float(node.value))
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant)
        and isinstance(node.value, (int, float))
        and not isinstance(node.value, bool)
        and float(node.value) in page
    ]


def test_the_oracle_supplies_no_page_no_zone_and_no_size_of_its_own() -> None:
    """Structurally: the only page dimensions written in the oracle are the two pages an ask is
    compared with (``PAGES``), and no required field is ever read with a fallback."""
    source = Path(oracle.__file__).read_text(encoding="utf-8")
    tree = ast.parse(source)
    (pages,) = [
        node
        for node in tree.body
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", "") == "PAGES"
    ]
    inside = range(pages.lineno, (pages.end_lineno or pages.lineno) + 1)
    numbers = _page_numbers(tree)
    assert sorted(v for _line, v in numbers) == [540.0, 792.0, 960.0, 1224.0]
    assert all(line in inside for line, _v in numbers), numbers
    # ... and the check can see one: the 2.2 oracle's own line, and a zone edge
    old = ast.parse('sc = Scene(w=_num(layout, "w", 960.0), h=_num(layout, "h", 540.0))')
    assert [v for _line, v in _page_numbers(old)] == [960.0, 540.0]
    assert _page_numbers(ast.parse("right = 944.0\nfloor = h - 17.5")) == [(1, 944.0)]
    # no required field is read by a function that takes a default
    needed = set(REQUIRED_OF_A_COMPARE)
    lax = [
        (node.lineno, node.args[1].value)
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and getattr(node.func, "id", "") in ("_num", "_get")
        and len(node.args) >= 2
        and getattr(node.args[0], "id", "") in ("lay", "layout")
        and isinstance(node.args[1], ast.Constant)
        and node.args[1].value in needed
    ]
    assert lax == [], lax
    held = {
        node.args[0].value
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and getattr(node.func, "attr", "") == "need"
        and node.args
        and isinstance(node.args[0], ast.Constant)
        and not any(kw.arg == "of" for kw in node.keywords)
    }
    assert held == needed


def test_the_sizes_no_layout_field_carries_are_the_painters_own() -> None:
    """The year label, the CHANGE SUMMARY head and the data-date caption are sized by the
    painter alone, so the oracle's sizes for them are COPIES. Each is held to the rule of
    LODESTAR's stylesheet it was read off: a painter that changes one turns this red by name
    instead of leaving the model a size behind. (The header's export scales are copies too —
    held to the painters' proof module and to the two Polaris² scripts.)"""
    static = Path(schedule_forensics.__file__).parent / "web" / "static"
    css = (static / "lodestar_studio.css").read_text(encoding="utf-8")
    assert dict(oracle.PAINTER_SIZES) == {
        ".lss-year-label": oracle.YEAR_PT,
        ".lss-sum-head": oracle.SUM_HEAD_PT,
        ".lss-dd text": oracle.CAPTION_PT,
    }
    for selector, size in oracle.PAINTER_SIZES.items():
        (rule,) = re.findall(r"^" + re.escape(selector) + r"\{([^}]*)\}", css, flags=re.M)
        (px,) = re.findall(r"font-size:([0-9.]+)px", rule)
        assert float(px) == size, f"{selector}: the painter sets {px}px, the oracle models {size}"
    # the title's FULL size (R6) is a copy of the size every slide sets a title that fits
    assert oracle.TITLE_FULL_PT == product_layout.TITLE_PT
    title_f, sub_f = oracle.TITLE_SET[1][1], oracle.SUB_SET[1][1]
    assert oracle.TITLE_SET[0][1] == oracle.SUB_SET[0][1] == 1.0
    assert dict(painters.EXPORT_SCALE) == {"title": title_f, "subtitle": sub_f}
    for script in ("onepager.js", "onepager_compare.js"):
        js = (static / script).read_text(encoding="utf-8")
        (found,) = re.findall(
            r"var TITLE_F = ([0-9.]+) / ([0-9.]+), SUB_F = ([0-9.]+) / ([0-9.]+);", js
        )
        a, b, c, d = (float(v) for v in found)
        assert (a / b, c / d) == (title_f, sub_f), script
