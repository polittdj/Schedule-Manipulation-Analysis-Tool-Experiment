"""LODESTAR 2.5, sub-stage D2a: the record carries each task's FINISHED PART (CONTRACT D6; PLAN-R
1.1; the lead's rulings A176 L-1 / L-4 / L-15).

A schedule's values row is eleven cells, and a twelfth — the done part, as ``repr`` writes the
float — only on a row whose item carries one: a task in progress whose Stop rounds to at least one
whole drawn day, and every COMPLETE task that is no milestone, at ``1.0`` (a summary too since
3.1.0; in progress it has one by ADR-0598's rule). Every
door gives it back exactly; an eleven-cell row (a 2.4.0 record) restores with no done part — its
complete tasks draw NOTHING, as 2.4.0 drew them. A cell no export writes is refused by name, never
repaired: a percent complete outside 0 to 100 or not written as an export writes it, a done part
that is not a number in ``(0, 1]``, is not written as an export writes it, stands on a row not in
progress or complete, is not ``1.0`` on a complete row, or stands on a milestone.

The oracle is never the writer: the live documents are lodestar_schedule's, built from a schedule
written here in memory; every expected done part is worked by hand beside it (L-15).

Each test was seen red first on the tree before D2a, or under the mutant its docstring names; the
commands and summary lines are in the builder's notes.
"""

from __future__ import annotations

import dataclasses
from collections.abc import Callable
from typing import Any

import pytest

from reports.test_session_payload_schedule import (
    MAP6,
    TODAY,
    Session,
    _as_restored,
    _at,
    _doc,
    _export,
    _json,
    _json_restore,
    _link_of,
    _plan,
    _restore,
    _task,
    _timeline,
)
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.onepager import OnePagerDoc
from schedule_forensics.web import lodestar_schedule as ls

DOORS = ["pptx", "pdf", "xlsx"]


def _stop(data: bytes) -> bytes:
    """A ``_plan`` file with Build (UID 2, 50 %) storing a Stop at 12:00 on 3/4. In the CURRENT
    file (3/3 08:00 to 3/5 17:00, 2 drawn days) by hand: 100800 s of 205200 s, times 2, is 0.98 —
    k 1 of 2: 0.5. In the PRIOR (3/3 08:00 to 3/4 17:00, 1 drawn day): 100800 s of 118800 s is
    0.85 — k 1 of 1: the whole bar, 1.0."""
    out = data.replace(b"<Name>Build</Name>", b"<Name>Build</Name><Stop>2026-03-04T12:00:00</Stop>")
    assert out != data
    return out


def _summaries(data: bytes) -> bytes:
    """Two FLAGGED summaries added to a ``_plan`` file, each 3/2 08:00 to 3/6 17:00 (4 drawn
    days): UID 13 COMPLETE (100 %) and UID 14 in progress (40 %) storing a Stop at 12:00 on 3/4.
    13 is the whole bar, 1.0; 14 has none: the file has no status date and nothing under it (lead
    note, 2026-12-28, ADR-0598: to 3.0.0 13 had none either, A176's L-1). Were 14 a task, by hand:
    187200 s of 378000 s, times 4,
    is 1.98 — k 2 of 4: 0.5."""
    summary = "<Summary>1</Summary>"
    kids = _task(
        13, _at(2), _at(6, 17), summary, "<PercentComplete>100</PercentComplete>", name="Phase done"
    ) + _task(
        14,
        _at(2),
        _at(6, 17),
        summary,
        "<PercentComplete>40</PercentComplete>",
        "<Stop>2026-03-04T12:00:00</Stop>",
        name="Phase going",
    )
    out = data.replace(b"</Tasks>", kids.encode() + b"</Tasks>")
    assert out != data
    return out


def _stopped_timeline(*, summaries: bool = False) -> Session:
    data = _stop(_plan(1))
    return _timeline(_doc(_summaries(data) if summaries else data))


def _stopped_pair(*, summaries: bool = False) -> Session:
    """``_pair()`` of the session-payload tests, both files storing Build's Stop (and, with
    ``summaries``, both carrying :func:`_summaries`')."""
    add = _summaries if summaries else (lambda data: data)
    prior = ls.adopt(_doc(add(_stop(_plan(0, undated=False))), MAP6, "prior.xml"), None)
    current = ls.adopt(_doc(add(_stop(_plan(1, undated=False))), MAP6, "current.xml"), prior)
    p, c = ls.switch(*ls.retarget(prior, current, 4), show=True, change=False)
    assert p is not None and c is not None
    st = Session(onepager_prior=p, onepager_current=c, onepager_compare_title="Pair")
    st.onepager_compare_links = (_link_of(c, 0, 1),)
    return st


def _parts(doc: OnePagerDoc | None) -> dict[str, float | None]:
    assert doc is not None
    return {it.uid: it.done_part for it in doc.items}


def _timeline_layout(doc: OnePagerDoc | None) -> op.Layout:
    assert doc is not None
    return op.build_layout(list(doc.items), TODAY, "t", extra_fields=doc.extra_fields)


def _compare_layout(prior: OnePagerDoc | None, current: OnePagerDoc | None) -> Any:
    assert prior is not None and current is not None
    return oc.build_compare_layout(oc.compare_onepager_docs(prior, current), TODAY, "t")


# === every door gives the done part back =========================================================


@pytest.mark.parametrize("slide", ["timeline", "compare"])
@pytest.mark.parametrize("door", DOORS)
def test_the_record_carries_the_done_part_and_the_restored_slide_is_the_live_one(
    door: str, slide: str
) -> None:
    """Build (50 %, a Stop) carries 0.5 in the CURRENT file and 1.0 in the PRIOR (by hand:
    :func:`_stop`), Design (complete) 1.0, a COMPLETE summary 1.0, Review (a milestone), the 0 %
    tasks and a summary in progress its file says nothing of (:func:`_summaries`) none: the record
    writes the twelfth cell on exactly those rows, every door restores the documents EQUAL to the
    live ones, and the slide drawn from what came back — its ``progress_x`` on Build and the first
    summary among it, none on the second, live AND restored — is the live slide.

    Seen red on the tree before D2a (no done part, no twelfth cell); lead note
    (2026-12-28, ADR-0598): the summaries WERE both none, at any percent."""
    st = _stopped_timeline(summaries=True) if slide == "timeline" else _stopped_pair(summaries=True)
    live = st.onepager if slide == "timeline" else st.onepager_current
    assert _parts(live)["2"] == 0.5 and _parts(live)["1"] == 1.0  # the teeth: parts to carry
    assert _parts(live)["3"] is None  # the milestone
    assert live is not None
    percents = {it.uid: it.percent for it in live.items}
    assert (percents["13"], percents["14"]) == (100.0, 40.0)  # both summaries ARE items
    assert (_parts(live)["13"], _parts(live)["14"]) == (1.0, None)
    rec = _json(st, slide)
    lists = rec[sp.ROOT]["lists"]
    for slot in ("list",) if slide == "timeline" else ("prior", "current"):
        doc = getattr(st, "onepager" if slot == "list" else f"onepager_{slot}")
        parts = _parts(doc)
        for row in lists[slot]["values"]:
            part = parts[row[1]]
            assert row[11:] == ([] if part is None else [repr(part)]), (slot, row)
    back, got = _restore(_export(st, slide, door), door)
    assert not isinstance(got, str), got
    if slide == "timeline":
        assert back.onepager == _as_restored(st.onepager)
        lay, again = _timeline_layout(st.onepager), _timeline_layout(back.onepager)
        (build,) = [p for p in lay.items if p.uid == "2"]
    else:
        assert back.onepager_prior == _as_restored(st.onepager_prior)
        assert back.onepager_current == _as_restored(st.onepager_current)
        assert _parts(back.onepager_prior)["2"] == 1.0  # PRIOR's rows carry it too (L-4)
        lay = _compare_layout(st.onepager_prior, st.onepager_current)
        again = _compare_layout(back.onepager_prior, back.onepager_current)
        (build,) = [p for p in lay.items if p.uid == "2"]
    assert build.progress_x is not None and build.done_part == 0.5
    for drawn in (lay, again):  # the summaries, live AND restored
        whole, going = (next(p for p in drawn.items if p.uid == uid) for uid in ("13", "14"))
        assert whole.progress_x == whole.x1 and whole.done_part == 1.0, whole
        assert going.progress_x is None and going.done_part is None, going
    assert again == lay


def test_an_eleven_cell_record_restores_with_no_done_part_and_draws_nothing_shaded() -> None:
    """A record of 2.4.0 — every values row eleven cells — restores with NO done part on any task
    (the row is padded, never refused, never guessed): Build (in progress) draws no span, and
    neither does Design, COMPLETE — what 2.4.0 drew (A176's L-1); the live slide shaded both.

    Seen red under the mutant that restores a complete row's missing done part as 1.0."""
    st = _stopped_timeline()
    live = _timeline_layout(st.onepager)
    assert {p.uid for p in live.items if p.progress_x is not None} == {"1", "2"}
    rec = _json(st, "timeline")
    values = rec[sp.ROOT]["lists"]["list"]["values"]
    assert any(len(row) == 12 for row in values)
    rec[sp.ROOT]["lists"]["list"]["values"] = [row[:11] for row in values]
    back, got = _json_restore(rec)
    assert not isinstance(got, str), got
    assert back.onepager is not None
    assert all(part is None for part in _parts(back.onepager).values())
    (design,) = [it for it in back.onepager.items if it.uid == "1"]
    assert design.percent == 100.0
    lay = _timeline_layout(back.onepager)
    assert all(p.progress_x is None and p.done_part is None for p in lay.items)
    assert "progress" not in [e.kind for e in lay.legend]
    (done,) = [p for p in lay.items if p.uid == "1"]
    assert done.done is True  # its check is HEAD's, unchanged (L-1.6)


# === a cell no export writes is refused by name ==================================================


def _cells(rec: dict[str, Any], uid: str) -> list[str]:
    (row,) = [r for r in rec[sp.ROOT]["lists"]["list"]["values"] if r[1] == uid]
    row.extend([""] * (sp.VALUES_WIDTH - len(row)))
    return row  # type: ignore[no-any-return]


def _set(uid: str, **cells: str) -> Callable[[dict[str, Any]], str]:
    """An edit of ``uid``'s values row — ``percent`` (cell 3), ``shape`` (4), ``part`` (12) — that
    returns the row's own words for the sentence."""
    at = {"percent": 2, "shape": 3, "part": 11}

    def edit(rec: dict[str, Any]) -> str:
        row = _cells(rec, uid)
        for name, text in cells.items():
            row[at[name]] = text
        return f"the values of row {row[0]} of the record's list schedule carry"

    return edit


#: (an edit, the end of the sentence): Build is UID 2 (50 %, 0.5), Design UID 1 (100 %, 1.0),
#: Review UID 3 (a milestone, 0 %), Ship UID 4 (0 %).
REFUSED: dict[str, tuple[Callable[[dict[str, Any]], str], str]] = {
    "percent 150": (_set("2", percent="150"), "a percent complete outside 0 to 100"),
    "percent -5": (_set("2", percent="-5"), "a percent complete outside 0 to 100"),
    "percent 1e3": (_set("2", percent="1e3"), "a percent complete outside 0 to 100"),
    "percent 100.0001": (_set("2", percent="100.0001"), "a percent complete outside 0 to 100"),
    **{
        f"percent {text}": (_set("2", percent=text), "a percent complete no export writes")
        for text in ("-0", "-0.0", "0.0", "100.0", "050", "1e2", "5e-1")
    },
    **{
        f"part {text}": (_set("2", part=text), "a done part that is not a number between 0 and 1")
        for text in ("abc", "nan", "0", "-0.1", "1.5")
    },
    **{
        f"part {text}": (_set("2", part=text), "a done part no export writes")
        for text in ("0.50", ".5", "0.1234567", "1E-06")
    },
    "part on a 0 % row": (
        _set("4", part="0.5"),
        "a done part, but no percent complete above 0 and up to 100",
    ),
    "part 0.5 on a complete row": (_set("1", part="0.5"), "a done part no export writes"),
    "part on a milestone": (_set("3", percent="50", part="0.5"), "a done part on a milestone"),
}


@pytest.mark.parametrize("case", list(REFUSED))
def test_a_cell_no_export_writes_is_refused_by_name(case: str) -> None:
    """Each cell no export writes is refused BY NAME, never repaired or read as something else: a
    percent outside 0 to 100 (it would draw past the bar), a percent written as no export writes
    it (``_percent_text`` writes ``0``, ``100``, ``50``, ``0.5``), a done part that is not a
    number in ``(0, 1]``, one not written as ``repr`` writes it, one on a row not in progress or
    complete, one other than ``1.0`` on a complete row (A176's L-1), and one on a milestone.

    Seen red on the tree before D2a (none of these was refused: the percents restored, the twelfth
    cell was "wider than eleven cells")."""
    edit, end = REFUSED[case]
    rec = _json(_stopped_timeline(), "timeline")
    said = edit(rec)
    assert _json_restore(rec)[1] == f"{said} {end}"


def test_a_row_of_thirteen_cells_is_refused_by_name() -> None:
    """A values row one cell past the twelve is refused, never read as an extra's value."""
    rec = _json(_stopped_timeline(), "timeline")
    row = _cells(rec, "2")
    row.append("0.5")
    assert _json_restore(rec)[1] == (
        "a values row of the record's list schedule is wider than twelve cells"
    )


# === what every door gives back exactly ==========================================================

PERCENTS = ("37.5", "33.333333333333336", "0.30000000000000004", "1e-07", "99.99999999999999")


def _percented(text: str) -> Session:
    data = _plan(1).replace(
        b"<PercentComplete>50</PercentComplete>",
        f"<PercentComplete>{text}</PercentComplete>".encode(),
    )
    assert data != _plan(1)
    return _timeline(_doc(data))


@pytest.mark.parametrize("door", DOORS)
@pytest.mark.parametrize("text", PERCENTS)
def test_every_percent_the_reader_takes_restores_exactly(text: str, door: str) -> None:
    """Build's percent complete written as the shortest exact text (``repr``) restores to the very
    float at every door — the range and "no export writes" checks refuse none of them.

    Seen red under the mutant that writes a percent to one decimal."""
    st = _percented(text)
    assert st.onepager is not None
    (build,) = [it for it in st.onepager.items if it.uid == "2"]
    assert build.percent == float(text) and repr(float(text)) == text
    back, got = _restore(_export(st, "timeline", door), door)
    assert not isinstance(got, str), got
    assert back.onepager == _as_restored(st.onepager)


#: Done parts the record can hold: the smallest it writes, an L-15 value (3 of 7 days), a half and
#: the whole bar.
PARTS = (1e-06, 0.428571, 0.5, 1.0)


@pytest.mark.parametrize("door", DOORS)
@pytest.mark.parametrize("part", PARTS)
def test_every_done_part_restores_exactly(part: float, door: str) -> None:
    """A done part — Build's, set on the live item — is written as ``repr`` writes it and restores
    to the very float at every door (``1e-06`` as ``1e-06``, never cut).

    Seen red under the mutant that writes the part with ``str(round(part, 4))``."""
    st = _stopped_timeline()
    assert st.onepager is not None
    items = tuple(
        dataclasses.replace(it, done_part=part) if it.uid == "2" else it for it in st.onepager.items
    )
    st.onepager = dataclasses.replace(st.onepager, items=items)
    back, got = _restore(_export(st, "timeline", door), door)
    assert not isinstance(got, str), got
    assert _parts(back.onepager)["2"] == part
    assert back.onepager == _as_restored(st.onepager)


# === a part that rounds to nothing is no part (A176's L-15a) =====================================


def _ancient_build() -> Session:
    """``_plan(1)`` with Build (UID 2, 50 %) running 1990-01-01 08:00 to 9000-01-01 08:00, its
    Stop one day in. Drawn days by hand: 7010 years (1990 to 8999) of 365 days = 2558650, plus
    the leap years among them (1752 by 4, less 70 by 100, plus 18 by 400 = 1700): 2560350. num =
    1 day, den = 2560350 days: k = floor(1 + 1/2) = 1, and 1 / 2560350 = 3.9057e-07 rounds to
    0.0 at six places — so Build carries NO done part."""
    data = _plan(1)
    out = data.replace(
        b"<Start>2026-03-03T08:00:00</Start><Finish>2026-03-05T17:00:00</Finish>",
        b"<Start>1990-01-01T08:00:00</Start><Finish>9000-01-01T08:00:00</Finish>"
        b"<Stop>1990-01-02T08:00:00</Stop>",
    )
    assert out != data
    return _timeline(_doc(out))


@pytest.mark.parametrize("door", ["json", *DOORS])
def test_a_part_that_rounds_to_nothing_is_no_part_and_the_export_restores(door: str) -> None:
    """DEFECT B of the second D2a verify: one day of a bar of 2,560,350 days rounded to a part of
    ``0.0`` — a zero-width span, a "Shaded" legend entry, and a twelfth cell ``"0.0"`` that every
    door then refused ("... carry a done part that is not a number between 0 and 1"): the program
    refused its own export. Now Build carries no done part: no span (the slide shades only Design,
    complete), no legend entry when laid out alone, its row is ELEVEN cells, and the export
    restores at every door to the live document.

    Red on the tree before this fix (a part of 0.0, the cell, the refusal) and under the mutant
    that drops ``if part > 0``."""
    st = _ancient_build()
    assert st.onepager is not None
    rec = _json(st, "timeline")  # the restore first: before this fix it refused its own export
    if door == "json":
        back, got = _json_restore(rec)
    else:
        back, got = _restore(_export(st, "timeline", door), door)
    assert not isinstance(got, str), got
    assert back.onepager == _as_restored(st.onepager)
    (row,) = [r for r in rec[sp.ROOT]["lists"]["list"]["values"] if r[1] == "2"]
    assert len(row) == 11, row
    (build,) = [it for it in st.onepager.items if it.uid == "2"]
    assert build.percent == 50.0 and build.done_part is None
    lay = _timeline_layout(st.onepager)
    (p,) = [p for p in lay.items if p.uid == "2"]
    assert p.progress_x is None and p.progress is None and p.done_part is None
    assert {q.uid for q in lay.items if q.progress_x is not None} == {"1"}  # Design, complete
    alone = op.build_layout([build], TODAY, "t")  # Build alone: no span, no legend entry
    assert alone.items[0].progress_x is None
    assert "progress" not in [e.kind for e in alone.legend]
