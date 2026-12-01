"""The MATCHING never depends on the order of the rows (ADR-0545; the review of 2026-12-01).

The operator's rule is "matched by Unique ID regardless of row order". The adversarial review
shuffled both lists 24,000 times and found the one place the answer still followed the sheet: a
name that REPEATS under a swimlane, with more than one copy on ONE date — two prior rows that
differ only in their Unique ID, say, and one current row with no id. The matcher paired the
current row with the FIRST prior copy in the sheet, so:

* the row order decided WHICH Unique ID read REMOVED (and whether "1 item marked complete in
  the prior list is not in the current list" was said at all);
* with a copy that carries its own id on each side it decided the TOTALS (two unchanged, or one
  unchanged, one new and one removed);
* and a row typed twice under one id, spelled two ways, was quoted in ``renamed (was “…”)``
  in whichever spelling came first.

The rule pinned here, among the copies of a repeated name that carry one date:

1. the SAME ROW in both lists — its Unique-ID cell too — is one item (so a list compared with
   itself, in any order, is all unchanged);
2. of what is left, ONE prior and ONE current copy that may pair, do;
3. more than that is a TIE: nothing says which copy is which, so every copy of it is DUPLICATE
   NAME — named with its date, compared with nothing — never a guess the change log would print
   as a fact.

A list without the column compares exactly as LODESTAR 2.1 compared it: a digest over 2,000
random legacy pairs, DERIVED on the 2.1 tree, holds that.

Red-first (2026-12-01): every test here was run on the ``src`` before the fix (4ccde13d, the
stage note S4a2-fix-matching holds the record); the mutation twins restore the as-found rule
in memory and name what turns red.
"""

from __future__ import annotations

import collections
import dataclasses
import hashlib
import itertools
import json
import random
import sys
import types
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest

import schedule_forensics.reports.onepager as op
import schedule_forensics.reports.onepager_compare as oc

_Row = Sequence[str]
HEAD6: _Row = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
HEAD5: _Row = ("Swimlane Name", "Task", "Start", "Finish", "Complete")
FEB5 = ("2/5/2027", "2/5/2027")
MAR5 = ("3/5/2027", "3/5/2027")
APR5 = ("4/5/2027", "4/5/2027")
#: A matched row beside every case, so no comparison here is of the twins alone.
OTHER: _Row = ("L", "1", "Other", *MAR5, "")
TIE_END = (
    "compared with nothing (ambiguous): give each of these rows its own Unique ID in both "
    "lists and each is followed"
)


def review(uid: str, when: tuple[str, str] = FEB5, done: str = "") -> _Row:
    return ("L", uid, "Review", *when, done)


def _doc(rows: Sequence[_Row], source: str, head: _Row = HEAD6) -> op.OnePagerDoc:
    return op.parse_workbook({"S": [list(head), *(list(r) for r in rows)]}, source)


def _cmp(prior: Sequence[_Row], current: Sequence[_Row], head: _Row = HEAD6) -> oc.CompareDoc:
    return oc.compare_onepager_docs(
        _doc(prior, "prior.xlsx", head), _doc(current, "current.xlsx", head)
    )


def _seen(doc: oc.CompareDoc) -> list[tuple[str, str, str]]:
    """``(status, Unique ID, name)`` per row, sorted — what the slide draws, order aside."""
    return sorted((r.status, r.uid, r.name) for r in doc.rows)


def _orders(rows: Sequence[_Row]) -> list[tuple[_Row, ...]]:
    return list(itertools.permutations(rows))


# ── the reviewer's case: which Unique ID is removed ───────────────────────────────────────────


@pytest.mark.parametrize("prior", _orders([review("7", done="Complete"), review("9"), OTHER]))
def test_two_prior_twins_and_one_current_copy_without_an_id_are_a_tie_in_every_row_order(
    prior: tuple[_Row, ...],
) -> None:
    """The review's p10: PRIOR holds "Review" on 2/5 twice — ids 7 (complete) and 9 — and
    CURRENT once, with no id. Nothing says which prior row the current one is: as found, the
    change log read "9 removed" in one order and "7 removed" in the other."""
    doc = _cmp(prior, [review(""), OTHER])
    assert _seen(doc) == [
        (oc.AMBIGUOUS, "", "Review"),
        (oc.AMBIGUOUS, "7", "Review"),
        (oc.AMBIGUOUS, "9", "Review"),
        (oc.UNCHANGED, "1", "Other"),
    ]
    t = doc.totals
    assert (t.unchanged, t.ambiguous, t.removed, t.new) == (1, 3, 0, 0)
    # no id is reported removed, and no completion is reported lost
    assert (
        sorted(e.text for e in oc.change_log(doc)) == ["duplicate name — compared with nothing"] * 3
    )
    assert not any("marked complete in the prior list" in n for n in doc.notes)
    rows = sorted(1 + prior.index(r) + 1 for r in prior if r[2] == "Review")
    assert doc.problems == (
        f"prior.xlsx rows {rows[0]}, {rows[1]} and current.xlsx row 2 (L · Review · 2/5/27): "
        "2 prior and 1 current row(s) carry this swimlane, name and date, and no Unique ID "
        f"says which is which — {TIE_END}",
    )
    assert doc.notes == (
        "“Review” (L) appears 2 time(s) in the prior list and 1 in the current: 3 left "
        "unpaired (DUPLICATE NAME)",
    )


@pytest.mark.parametrize("current", _orders([review("7"), review("9", done="Complete"), OTHER]))
def test_two_current_twins_and_one_prior_copy_without_an_id_are_a_tie_too(
    current: tuple[_Row, ...],
) -> None:
    """The mirror image: as found, the row order decided which id read NEW."""
    doc = _cmp([review(""), OTHER], current)
    assert _seen(doc) == [
        (oc.AMBIGUOUS, "", "Review"),
        (oc.AMBIGUOUS, "7", "Review"),
        (oc.AMBIGUOUS, "9", "Review"),
        (oc.UNCHANGED, "1", "Other"),
    ]
    assert doc.totals.new == doc.totals.removed == 0
    (problem,) = doc.problems
    assert "1 prior and 2 current row(s) carry this swimlane, name and date" in problem
    assert problem.endswith(TIE_END)


# ── the same row in both lists pairs first ────────────────────────────────────────────────────


@pytest.mark.parametrize("prior", _orders([review("7"), review(""), OTHER]))
def test_the_same_row_in_both_lists_is_one_item_before_any_tie_is_looked_for(
    prior: tuple[_Row, ...],
) -> None:
    """PRIOR holds the review with id 7 and without an id; CURRENT without. The row WITHOUT an
    id is in both lists, cell for cell: it is that row, and 7 is gone — as found, 7 came first
    in the sheet and was paired, and the row without an id read REMOVED."""
    doc = _cmp(prior, [review(""), OTHER])
    assert _seen(doc) == [
        (oc.REMOVED, "7", "Review"),
        (oc.UNCHANGED, "", "Review"),
        (oc.UNCHANGED, "1", "Other"),
    ]
    assert doc.problems == ()
    kept = next(r for r in doc.rows if r.name == "Review" and r.status == oc.UNCHANGED)
    assert kept.prior_row == 1 + prior.index(review("")) + 1


@pytest.mark.parametrize("prior", _orders([review("7"), review("")]))
@pytest.mark.parametrize("current", _orders([review(""), review("9")]))
def test_the_totals_do_not_depend_on_the_row_order(
    prior: tuple[_Row, ...], current: tuple[_Row, ...]
) -> None:
    """An id on each side: 7 in PRIOR, 9 in CURRENT, and the row without an id in both. As
    found the totals read "2 unchanged" in three row orders and "1 unchanged, 1 new, 1 removed"
    in the fourth. The row without an id is the same row; 7 and 9 are two tasks."""
    doc = _cmp([*prior, OTHER], [*current, OTHER])
    assert _seen(doc) == [
        (oc.ADDED, "9", "Review"),
        (oc.REMOVED, "7", "Review"),
        (oc.UNCHANGED, "", "Review"),
        (oc.UNCHANGED, "1", "Other"),
    ]
    assert doc.problems == () and doc.uid_pairs == 1


def test_one_copy_left_on_each_side_pairs_when_nothing_else_could_be_it() -> None:
    """CONTROL — not a tie: PRIOR 7 and a row without an id, CURRENT 9. Ids 7 and 9 are two
    tasks, so the one row that may be the current one is the row without an id."""
    for prior in _orders([review("7"), review("")]):
        doc = _cmp(prior, [review("9")])
        assert _seen(doc) == [(oc.REMOVED, "7", "Review"), (oc.UNCHANGED, "9", "Review")]
        assert doc.problems == ()


#: A list with every kind of twin: two ids on one date, a row without an id on that date, and
#: an id (R1) that sits on two different rows, so it identifies neither.
TWINS: tuple[_Row, ...] = (
    review("7", done="Complete"),
    review("9"),
    review(""),
    review("R1"),
    ("L", "R1", "Other review", *MAR5, ""),
    review("11", MAR5),
    review("", APR5),
)


@pytest.mark.parametrize("seed", range(6))
def test_a_list_compared_with_itself_is_all_unchanged_in_any_row_order(seed: int) -> None:
    rnd = random.Random(seed)
    shuffled = list(TWINS)
    rnd.shuffle(shuffled)
    doc = _cmp(TWINS, shuffled)
    assert [r.status for r in doc.rows] == [oc.UNCHANGED] * len(TWINS)
    assert all(r.matched for r in doc.rows) and doc.uid_pairs == 3
    duplicates, _repeated_ids = oc.split_problems(doc.problems)
    assert duplicates == () and oc.change_log(doc) == ()
    # every row found ITSELF: the completion column says so (only 7 is complete, in both lists)
    assert [(r.uid, r.prior_complete) for r in doc.rows if r.current_complete] == [("7", True)]
    assert sum(1 for r in doc.rows if r.prior_complete) == 1


# ── a tie beside copies whose dates match nothing ─────────────────────────────────────────────


def test_a_tie_is_named_by_its_date_apart_from_the_copies_whose_dates_match_none() -> None:
    prior = [review("7"), review("9"), review("", MAR5), OTHER]
    current = [review(""), review("", APR5), OTHER]
    doc = _cmp(prior, current)
    assert doc.totals.ambiguous == 5 and doc.totals.unchanged == 1
    assert doc.problems == (
        "prior.xlsx rows 2, 3 and current.xlsx row 2 (L · Review · 2/5/27): 2 prior and 1 "
        "current row(s) carry this swimlane, name and date, and no Unique ID says which is "
        f"which — {TIE_END}",
        "prior.xlsx row 4 and current.xlsx row 3 (L · Review): the name repeats under this "
        "swimlane and these copies carry dates that match no copy in the other list — compared "
        "with nothing (ambiguous)",
    )
    # a loose copy on ONE side only is still a duplicate name beside the tie — and is named alone
    doc = _cmp(prior, [review(""), OTHER])
    assert doc.totals.ambiguous == 4
    assert doc.problems[1] == (
        "prior.xlsx row 4 (L · Review): the name repeats under this swimlane and these copies "
        "carry dates that match no copy in the other list — compared with nothing (ambiguous)"
    )


def test_a_tie_is_listed_with_the_duplicate_names_never_with_the_repeated_ids() -> None:
    doc = _cmp([review("7"), review("9")], [review("")])
    assert oc.TIE_PROBLEM_END == TIE_END
    assert oc.split_problems(doc.problems) == (doc.problems, ())
    assert len(doc.problems) == 1 and not doc.problems[0].endswith(oc.UID_PROBLEM_END)


# ── a row typed twice under one id: which spelling ────────────────────────────────────────────


@pytest.mark.parametrize("prior", _orders([("M", "2", "x", *MAR5, ""), ("M", "2", "X", *MAR5, "")]))
def test_a_row_typed_twice_under_one_id_is_quoted_in_one_spelling_whatever_its_order(
    prior: tuple[_Row, ...],
) -> None:
    """The review's one "cosmetic" case: the prior task typed twice, "x" and "X", and renamed.
    As found the change log quoted whichever spelling came first in the sheet."""
    doc = _cmp(prior, [("L", "2", "Y", *MAR5, "")])
    (entry,) = oc.change_log(doc)
    assert entry.changes == ("renamed (was “X”)", "swimlane was “M”")
    assert any("the same swimlane, item and date 2 times — drawn once" in n for n in doc.notes)


@pytest.mark.parametrize("ids", [("07", "7"), ("7", "07")])
def test_an_id_typed_two_ways_on_a_row_typed_twice_prints_one_way(ids: tuple[str, str]) -> None:
    """7 and 07 are one id (``uid_key``); the row typed twice with both is one row, and the id
    the change log prints for it is not whichever was typed first."""
    doc = _cmp([("M", uid, "Z", *MAR5, "") for uid in ids] + [OTHER], [OTHER])
    assert _seen(doc) == [(oc.REMOVED, "07", "Z"), (oc.UNCHANGED, "1", "Other")]


def test_a_row_typed_twice_without_an_id_keeps_the_first_rows_spelling_as_2_1_drew_it() -> None:
    """CONTROL: a list without the column compares exactly as LODESTAR 2.1 compared it."""
    for first, second in (("x", "X"), ("X", "x")):
        rows = [("M", first, *MAR5, ""), ("M", second, *MAR5, "")]
        doc = _cmp(rows, rows, HEAD5)
        assert [r.name for r in doc.rows] == [first]


# ── the property, on a seeded population ──────────────────────────────────────────────────────

_IDS = ("", "", "1", "2", "3", "01", "A", "a", "B")
_NAMES = ("X", "Y", "Z", "x", "Y  ")
_DATES = ("1/5/2027", "2/5/2027", "3/5/2027")


def _random_rows(rnd: random.Random, ids: bool) -> list[_Row]:
    rows: list[_Row] = []
    for _ in range(rnd.randint(1, 7)):
        row = [
            rnd.choice(("L", "M")),
            rnd.choice(_IDS),
            rnd.choice(_NAMES),
            rnd.choice(_DATES),
            rnd.choice(_DATES),
            rnd.choice(("", "Complete")),
        ]
        rows.append(row if ids else [row[0], *row[2:]])
    return rows


def _order_free(doc: oc.CompareDoc) -> tuple[Any, ...]:
    """Everything a comparison says that a row's POSITION is no part of, as multisets: every
    row's facts (a row that carries a Unique ID with its printed spelling — an id-less row's
    name and swimlane folded, as 2.1 keeps the first row's spelling of a row typed twice), the
    totals and every swimlane's counts, the change log sentence for sentence, and how many
    problems of each kind.

    NOT in it, on purpose: ``worst_slip_name``. When two items tie for the worst slip the
    summary names the first of them in the CURRENT sheet's order — the order the rows are
    listed in — exactly as LODESTAR 2.1 did (:data:`PRISTINE_LEGACY_DIGEST` holds that name),
    so which of two equal slips is NAMED follows the sheet. The slip itself (its days) is in."""

    def said(uid: str, text: str) -> str:
        return text if uid else oc.lane_key(text) + "\x1f" + oc._name_key(text)

    rows = collections.Counter(
        (
            said(r.uid, r.lane),
            said(r.uid, r.name),
            r.uid,
            r.status,
            r.prior_name,
            r.prior_lane,
            r.prior_start,
            r.prior_finish,
            r.current_start,
            r.current_finish,
            r.prior_complete,
            r.current_complete,
        )
        for r in doc.rows
    )
    log = collections.Counter(
        (e.uid, e.status, said(e.uid, e.name), e.changes) for e in oc.change_log(doc)
    )
    duplicates, repeated = oc.split_problems(doc.problems)
    kinds = (
        sum(1 for p in duplicates if p.endswith(TIE_END)),
        sum(1 for p in duplicates if not p.endswith(TIE_END)),
        len(repeated),
    )
    lanes = collections.Counter(
        dataclasses.replace(s, lane=oc.lane_key(s.lane), worst_slip_name=None) for s in doc.lanes
    )
    totals = dataclasses.replace(doc.totals, worst_slip_name=None)
    return rows, totals, lanes, doc.uid_pairs, log, kinds


def _order_dependent(pairs: int, seed: int) -> list[tuple[list[_Row], list[_Row]]]:
    """The pairs of ``pairs`` random ones whose comparison changes when their rows are shuffled
    (three shuffles each) — the review's own experiment, on its own pools."""
    rnd = random.Random(seed)
    found = []
    for _ in range(pairs):
        mode = rnd.choice(("both", "both", "both", "prior only", "current only"))
        heads = (
            HEAD5 if mode == "current only" else HEAD6,
            HEAD5 if mode == "prior only" else HEAD6,
        )
        p = _random_rows(rnd, heads[0] is HEAD6)
        c = _random_rows(rnd, heads[1] is HEAD6)

        def view(p_rows: list[_Row], c_rows: list[_Row], heads: tuple[_Row, _Row] = heads) -> Any:
            return _order_free(
                oc.compare_onepager_docs(
                    _doc(p_rows, "prior.xlsx", heads[0]), _doc(c_rows, "current.xlsx", heads[1])
                )
            )

        base = view(p, c)
        for _shuffle in range(3):
            p2, c2 = p[:], c[:]
            rnd.shuffle(p2)
            rnd.shuffle(c2)
            if view(p2, c2) != base:
                found.append((p, c))
                break
    return found


def test_no_comparison_of_a_thousand_random_pairs_changes_when_its_rows_are_shuffled() -> None:
    """The review's fuzz as a standing guard (its 6,000 pairs x 4 shuffles, seeds 20261201, 99
    and 7, are the stage's record: 169 order-dependent pairs as found, 0 now)."""
    assert _order_dependent(1000, 20261201) == []


# ── a list without the column: LODESTAR 2.1's comparison, pair for pair ───────────────────────

#: ... with a typographic twin: "Re\u2013view" (an en dash) against "Re-view".
_LEGACY_NAMES = ("X", "Y", "Z", "x", "Y  ", "Re\u2013view", "Re-view", "7", "101")
_LEGACY_DATES = ("1/5/2027", "2/5/2027", "3/5/2027", "Mar 2027", "")
_ROW_FIELDS = (
    "lane",
    "name",
    "status",
    "prior_start",
    "prior_finish",
    "current_start",
    "current_finish",
    "start_delta_days",
    "finish_delta_days",
    "prior_row",
    "current_row",
    "prior_milestone",
    "current_milestone",
    "prior_complete",
    "current_complete",
    "key",
)
_LANE_FIELDS = (
    "lane",
    "slipped",
    "pulled_in",
    "start_moved",
    "unchanged",
    "new",
    "removed",
    "ambiguous",
    "worst_slip_name",
    "worst_slip_days",
    "complete",
)


def _legacy_digest(pairs: int, seed: int) -> str:
    """One digest over everything LODESTAR 2.1's matcher said about ``pairs`` random pairs of
    lists WITHOUT the column — rows, per-swimlane counts, problems, notes, flags, each list's
    notes — field by field, so what 2.2 added is not in it and this same function runs on the
    2.1 tree (where :data:`PRISTINE_LEGACY_DIGEST` was derived)."""
    rnd = random.Random(seed)
    sha = hashlib.sha256()
    for _ in range(pairs):
        docs = []
        for source in ("p.xlsx", "c.xlsx"):
            rows = [
                [
                    rnd.choice(("L", "M", "l ", "UID")),
                    rnd.choice(_LEGACY_NAMES),
                    rnd.choice(_LEGACY_DATES),
                    rnd.choice(_LEGACY_DATES),
                    rnd.choice(("", "Complete", "50%")),
                ]
                for _ in range(rnd.randint(1, 8))
            ]
            docs.append(op.parse_workbook({"S": [list(HEAD5), *rows]}, source))
        doc = oc.compare_onepager_docs(*docs)
        seen = [
            [[getattr(r, f) for f in _ROW_FIELDS] for r in doc.rows],
            [[getattr(s, f) for f in _LANE_FIELDS] for s in (*doc.lanes, doc.totals)],
            list(doc.problems),
            list(doc.notes),
            list(doc.flags),
            list(doc.sheet_notes),
        ]
        sha.update(json.dumps(seen, default=str, ensure_ascii=False).encode("utf-8"))
    return sha.hexdigest()[:16]


#: DERIVED 2026-12-01 on the pristine tree f9b2a466 (LODESTAR 2.1.0) by running
#: :func:`_legacy_digest` there (2,000 pairs, seed 3) — the oracle is the 2.1 matcher itself.
PRISTINE_LEGACY_DIGEST = "834fc3369bdc7386"


def test_two_thousand_random_pairs_without_the_column_compare_as_lodestar_2_1_compared_them() -> (
    None
):
    assert _legacy_digest(2000, 3) == PRISTINE_LEGACY_DIGEST


# ── mutation twins: the as-found rules, restored in memory ────────────────────────────────────


def _mutate(monkeypatch: pytest.MonkeyPatch, old: str, new: str) -> None:
    """Swap the matcher for a MUTANT of itself: its module's source with ``old`` (which must
    occur exactly once) replaced by ``new``, compiled in memory — the tree is never touched."""
    src = Path(oc.__file__).read_text(encoding="utf-8")
    assert src.count(old) == 1, old
    mutant = types.ModuleType(f"{oc.__name__}_mutant")
    mutant.__file__ = oc.__file__
    monkeypatch.setitem(sys.modules, mutant.__name__, mutant)
    exec(compile(src.replace(old, new), oc.__file__, "exec"), mutant.__dict__)
    monkeypatch.setattr(oc, "compare_onepager_docs", mutant.compare_onepager_docs)


def test_mutation_a_tie_broken_by_the_first_row_reports_an_id_removed_by_its_position(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the as-found rule — of several copies on one date the FIRST in the sheet is
    paired. The two row orders of the review's case then disagree on which id is removed, and
    the standing fuzz finds order-dependent pairs again."""
    _mutate(
        monkeypatch,
        "            elif may_p and may_c:\n                ties.append((may_p, may_c))\n",
        "            elif may_p and may_c:\n                partner[id(may_c[0])] = may_p[0]\n"
        "                met.add(id(may_p[0]))\n",
    )
    removed = set()
    done, open_ = review("7", done="Complete"), review("9")
    for prior in ([done, open_, OTHER], [open_, done, OTHER]):
        doc = _cmp(prior, [review(""), OTHER])
        removed |= {r.uid for r in doc.rows if r.status == oc.REMOVED}
        with pytest.raises(AssertionError):
            test_two_prior_twins_and_one_current_copy_without_an_id_are_a_tie_in_every_row_order(
                tuple(prior)
            )
    assert removed == {"7", "9"}  # the finding itself: each order names another id
    assert _order_dependent(300, 20261201) != []


def test_mutation_without_the_same_row_rule_a_list_no_longer_matches_itself(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: step 1 removed — every copy on one date is a candidate for every other. A list
    compared with itself then reads its own twins as duplicate names."""
    _mutate(
        monkeypatch,
        "                twin = cell.get(uid_key(c.uid))\n",
        "                twin = None\n",
    )
    with pytest.raises(AssertionError):
        test_a_list_compared_with_itself_is_all_unchanged_in_any_row_order(0)
    with pytest.raises(AssertionError):
        test_the_same_row_in_both_lists_is_one_item_before_any_tie_is_looked_for(
            (review("7"), review(""), OTHER)
        )


def test_mutation_a_typed_twice_row_spelled_as_its_first_copy_is_quoted_by_its_position(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the collapsed row keeps its FIRST copy's spelling whether or not it carries an
    id (2.1's rule, right for a list without the column)."""
    _mutate(
        monkeypatch,
        "            if it.uid:\n                # one task typed twice",
        "            if False:\n                # one task typed twice",
    )
    with pytest.raises(AssertionError):
        test_a_row_typed_twice_under_one_id_is_quoted_in_one_spelling_whatever_its_order(
            (("M", "2", "x", *MAR5, ""), ("M", "2", "X", *MAR5, ""))
        )
    # the control is untouched by this mutant, and so is 2.1's own comparison
    test_a_row_typed_twice_without_an_id_keeps_the_first_rows_spelling_as_2_1_drew_it()


def test_mutation_copies_grouped_by_their_start_alone_break_the_2_1_pin(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the rewritten rule groups a repeated name's copies by their START, not by both
    dates — two copies with one start and two finishes then pair, or tie. The digest LODESTAR
    2.1 gave is red: the pin reads the rule this stage rewrote, on lists without the column."""
    _mutate(
        monkeypatch,
        "            dated.setdefault((p.start, p.finish), ([], []))[0].append(p)\n"
        "        for c in cs:\n"
        "            dated.setdefault((c.start, c.finish), ([], []))[1].append(c)\n",
        "            dated.setdefault((p.start, p.start), ([], []))[0].append(p)\n"
        "        for c in cs:\n"
        "            dated.setdefault((c.start, c.start), ([], []))[1].append(c)\n",
    )
    with pytest.raises(AssertionError):
        test_two_thousand_random_pairs_without_the_column_compare_as_lodestar_2_1_compared_them()
