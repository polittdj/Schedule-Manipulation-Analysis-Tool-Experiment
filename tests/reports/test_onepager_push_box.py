"""Compare's CHANGE SUMMARY boxes with "Pushed by / Why" on (LODESTAR 2.8.1), at the layout.

The operator's request of 2026-12-21, their choice from the pictures (2026-12-22), and lead A192's
rulings R-A192-4 and -5:

* **Words.** A slipped row's own line ends ``; pushed by UID 22, 23`` — never a bare number, which
  would read as days — or ``; `` and the reason. "UID" and the first number never part at a
  line's end. One SHORT form per reason, in :func:`~.schedule_push.reason_sentence`'s own words; a
  constraint's is its ``detail`` phrase.
* **The box.** Every slipped line it shows carries its reason. Whole sentences when ALL its lines
  then fit at 4.5 pt or more with nothing left to the log; else the short forms, fitted as any box
  is. ``+N more in the change log`` stays exact.
* **Off** (``pushed`` not handed): the box is the box it was.

Every figure is typed here or counted off the box's own text; nothing is read off the function that
wrote it. Seen red against the tree before the option (``build_compare_layout`` takes no
``pushed``; ``schedule_push`` has no ``reason_short``) and against the mutants named per test.
"""

from __future__ import annotations

import datetime as dt
import gzip
import re
from collections.abc import Mapping
from pathlib import Path

import pytest

from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import schedule_push as push
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports.onepager import OnePagerDoc, OnePagerItem
from schedule_forensics.web import lodestar_schedule as ls

D = dt.date
TODAY = D(2027, 4, 15)
HARD = Path(__file__).resolve().parents[1] / "fixtures" / "golden" / "fuse_hardfile"
MAPPING = sr.FieldMapping(lane="std:Outline Level", include="std:Active")

SNET = "Start No Earlier Than constraint dated on its start"
MFO = "Must Finish On constraint dated on its finish"
#: Every reason and every variant of its sentence — ``(reason, named, count, detail) -> short``,
#: typed: the words the lead ruled (R-A192-5).
SHORT = {
    ("summary-task", (), 0, ""): "a summary task",
    ("lag", (), 1, ""): "not traced: the lag on 1 logic link",
    ("lag", (), 3, ""): "not traced: the lag on 3 logic links",
    ("window", (), 2, ""): "not traced: a calendar with one working block",
    ("window", (), 0, "Must Start On"): (
        "not traced: the date of its Must Start On constraint or its start"
    ),
    ("inactive", (), 0, ""): "an inactive task",
    ("constraint", (), 0, SNET): SNET,
    ("constraint", (), 0, MFO): MFO,
    ("leveling", (), 0, ""): "a leveling delay",
    ("summary", (4,), 1, ""): "logic through a summary",
    ("sequence", (21,), 0, ""): "out of sequence",
    ("own", (21, 22), 0, ""): "its own duration or progress",
    ("own", (), 0, ""): "its own duration or progress",
    ("own", (), 0, "started since"): (
        "its own duration or progress: it started since the earlier file"
    ),
    ("own", (), 0, MFO): f"its own duration or progress: the same {MFO} in both files",
    ("none", (), 0, ""): "no predecessor",
    ("undriven", (), 0, ""): "not driven by its predecessors",
}


def test_every_reason_and_every_variant_has_a_short_form_in_its_sentences_own_words() -> None:
    """The typed table covers :data:`~.schedule_push.REASONS` and each variant
    :func:`~.schedule_push.reason_sentence` writes; every word of a short form is a word of its own
    sentence; a reason outside the list is refused, and no reason has no words."""
    assert {reason for reason, *_rest in SHORT} == set(push.REASONS)
    for (reason, named, count, detail), short in SHORT.items():
        got = push.Push(1, reason=reason, named=named, count=count, detail=detail)
        assert (got.short, push.reason_short(reason, count, detail)) == (short, short)
        sentence = re.findall(r"[\w'-]+", got.why.lower())
        spare = [w for w in re.findall(r"[\w'-]+", short.lower()) if w not in sentence]
        assert spare == [], (reason, detail, spare, got.why)
        assert not short.endswith(".") and len(short) < len(got.why)
    # every variant of the sentence is in the table: as many sentences as the table has keys but
    # for the two that differ by a number or a name alone (the second lag, the second constraint)
    said = {push.reason_sentence(r, n, c, d) for r, n, c, d in SHORT}
    assert len(said) == len(SHORT) == 17
    assert push.reason_short("") == "" and push.Push(1, pushed=(2,)).short == ""
    for unknown in ("guess", "Own", "constraint "):
        with pytest.raises(ValueError, match="A slipped task's reason is one of"):
            push.reason_short(unknown)


def test_a_reasons_detail_phrases_are_the_ones_the_rule_can_write() -> None:
    """The variants of ``detail`` are read off the module's SOURCE — every ``detail=`` it hands a
    :class:`~.schedule_push.Push` — so a new kind of detail cannot arrive without a short form."""
    text = Path(push.__file__).read_text(encoding="utf-8")
    handed = set(re.findall(r'reason="([a-z-]+)", detail=(\w+)\)', text))
    assert handed == {
        ("window", "unmeasured_start"),
        ("constraint", "held"),
        ("own", "_STARTED_SINCE"),
        ("own", "held"),
    }
    assert text.count("detail=") == len(re.findall(r"detail=\w+\)", text)) == 4


# ── the box ───────────────────────────────────────────────────────────────────────────────────

BY = "pushed by UID 1041, 1042 (logic added)"
WHY = push.reason_sentence("undriven")[:1].lower() + push.reason_sentence("undriven")[1:-1]


def _doc(items: list[OnePagerItem], source: str) -> OnePagerDoc:
    return OnePagerDoc(source, "S", tuple(op.keyed(items)), (), (), uid_column="B")


def _pair(slips: int, pulls: int = 0, lane: str = "Lane") -> oc.CompareDoc:
    """One swimlane of ``slips`` slipped rows and ``pulls`` pulled in; each name holds a token of
    its own (``T007``), Unique IDs 7, 8, …"""
    was, now = [], []
    for n in range(slips + pulls):
        name = f"T{n:03d} integration of the vehicle"
        days = 60 - n % 50 if n < slips else -(1 + n % 20)
        start = D(2027, 3, 1)
        was.append(OnePagerItem(lane, name, start, D(2027, 6, 1), n + 2, uid=str(n + 7)))
        end = D(2027, 6, 1) + dt.timedelta(days=days)
        now.append(OnePagerItem(lane, name, start, end, n + 2, uid=str(n + 7)))
    return oc.compare_onepager_docs(_doc(was, "March.xml"), _doc(now, "April.xml"))


def _words(doc: oc.CompareDoc) -> dict[str, tuple[str, str]]:
    """What each slipped row's line ends with: every other one pushed, the rest not driven."""
    slipped = [r.uid for r in doc.rows if r.status == oc.SLIPPED]
    short = push.reason_short("undriven")
    return {uid: (BY, BY) if i % 2 else (WHY, short) for i, uid in enumerate(slipped)}


def _box(
    doc: oc.CompareDoc, tall: float, pushed: Mapping[str, tuple[str, str]] | None
) -> oc.SummaryBox:
    lane = doc.lanes[0]
    rows = [r for r in doc.rows if r.lane == lane.lane]
    return oc._summary_box(lane, rows, 0, 0.0, tall, len(oc.change_log(doc)), pushed)


def _named(text: str) -> list[str]:
    return re.findall(r"\bT\d{3}\b", text)


def _left(text: str) -> int:
    """The entries the box says it leaves to the log. ``+N more`` is N beside the ones it names;
    a box with room for its counts and worst slip alone ends ``+N in the change log`` — no "more":
    N is then the log's WHOLE count for the swimlane (as before the option), so the one it names
    comes off here."""
    found = re.search(r"\+(\d+)( more)? in the change log$", text)
    if found is None:
        return 0
    return int(found.group(1)) - (0 if found.group(2) else len(_named(text)))


#: Boxes from one line to a page tall, over a few rows and over many.
HEIGHTS = [6.0 + 3.7 * k for k in range(110)]


@pytest.mark.parametrize("slips,pulls", [(1, 0), (2, 1), (6, 4), (30, 11)])
def test_whole_sentences_at_4_5_points_or_more_with_nothing_left_else_short_forms(
    slips: int, pulls: int
) -> None:
    """R-A192-4 over 110 box heights: a box with a whole sentence is at 4.5 pt or more and leaves
    nothing to the log; a box with a short form is one whose lines in full would have been under
    4.5 pt or left something. Never both in one box. Red with the size at 4.0 and at 5.0, and with
    either half of the condition dropped."""
    doc = _pair(slips, pulls)
    words = _words(doc)
    whole = {uid: (full, full) for uid, (full, _short) in words.items()}
    short = push.reason_short("undriven")
    seen = {"full": 0, "short": 0}
    for tall in HEIGHTS:
        box = _box(doc, tall, words)
        text = " ".join(box.lines)
        if not _named(text):
            continue  # a box of one line: its counts and the pointer
        in_full, in_short = WHY in text, re.search(rf"; {short}(?!:)", text) is not None
        assert not (in_full and in_short), (tall, text)
        full = _box(doc, tall, whole)
        fits = full.pt >= 4.5 and _left(" ".join(full.lines)) == 0
        if in_full:
            assert fits and box.pt >= 4.5, (tall, box.pt, text)
        elif in_short:
            assert not fits, (tall, box.pt, full.pt, full.lines)
        seen["full"] += in_full
        seen["short"] += in_short
    assert seen["short"], seen
    assert seen["full"] or slips == 30, seen


@pytest.mark.parametrize("slips,pulls", [(1, 0), (2, 1), (6, 4), (30, 11)])
def test_every_slipped_line_shown_says_why_and_the_pointer_is_exact(slips: int, pulls: int) -> None:
    """Each slipped row the box names is followed by its own words before the next name, no other
    row is; ``+N`` is the log's entries minus the rows named; each row is named at most once (the
    worst slip's line and the list's are ONE line: ``entries.remove`` would raise). Red with the
    pointer one short and with the worst slip's line composed without its words."""
    doc = _pair(slips, pulls)
    words = _words(doc)
    status = {_named(r.name)[0]: r for r in doc.rows}
    for tall in HEIGHTS:
        box = _box(doc, tall, words)
        text = " ".join(box.lines)
        names = _named(text)
        assert len(names) == len(set(names)), (tall, text)
        if names:
            pointer = _left(text)
            assert pointer == slips + pulls - len(names), (tall, pointer, len(names))
        for part in re.split(r"(?=\bT\d{3}\b)", text)[1:]:
            row = status[part[:4]]
            full, short = words.get(row.uid, ("", ""))
            if row.status == oc.SLIPPED:
                assert f"cal d; {full}" in part or f"cal d; {short}" in part, (tall, part)
            else:
                assert ";" not in part, (tall, part)
        fits = box.pt * oc.SUMMARY_PITCH * len(box.lines) <= tall + 0.01
        assert fits or (box.pt == oc.SUMMARY_MIN and not names), (tall, box)


def test_uid_and_the_first_number_never_part_at_a_lines_end() -> None:
    """Over every height and 24 name lengths, so the wrap falls everywhere in the line: no line
    ends "UID", and "UID" is always followed by its number on that line. The control: the same
    words without the hold do break there. Red with the placeholder left out."""
    parted = 0
    for extra in range(24):
        doc = _pair(1)
        row = doc.rows[0]
        items = [
            OnePagerItem(row.lane, "x" * (extra + 3), start, end, 2, uid="7")
            for start, end in ((D(2027, 3, 1), D(2027, 6, 1)), (D(2027, 3, 4), D(2027, 7, 1)))
        ]
        doc = oc.compare_onepager_docs(_doc(items[:1], "a.xml"), _doc(items[1:], "b.xml"))
        for tall in HEIGHTS[4:60:5]:
            box = _box(doc, tall, {"7": (BY, BY)})
            assert BY in " ".join(box.lines), box.lines
            for line in box.lines:
                assert not line.endswith("UID") and "\ue000" not in line, box.lines
                assert ("UID" in line) == ("UID 1041," in line), box.lines
            # the control: a spelling the hold does not know
            loose = _box(doc, tall, {"7": (BY.replace("pushed by", "driven by"),) * 2})
            parted += any(line.endswith("UID") for line in loose.lines)
    assert parted, "the sweep never put a line's end between the two: it proves nothing"


def test_off_and_a_box_with_no_slipped_row_are_the_boxes_they_were() -> None:
    """``None``, ``{}``, and words for rows that did not slip: the same box, line for line."""
    doc = _pair(6, 4)
    stray = {r.uid: (BY, BY) for r in doc.rows if r.status != oc.SLIPPED}
    assert len(stray) == 4
    pulled = _pair(0, 5)
    for tall in HEIGHTS:
        off = _box(doc, tall, None)
        assert off == _box(doc, tall, {}) == _box(doc, tall, stray)
        assert "pushed by" not in " ".join(off.lines)
        every = {r.uid: (BY, BY) for r in pulled.rows}
        assert _box(pulled, tall, None) == _box(pulled, tall, every)


def _slides(
    doc: oc.CompareDoc,
    pushed: Mapping[str, tuple[str, str]] | None,
    window: op.Window | None = None,
    full: oc.CompareDoc | None = None,
) -> op.Deck:
    return oc.build_compare_deck(doc, TODAY, "Pushed", "", window=window, full=full, pushed=pushed)


def test_a_renamed_slipped_row_says_what_it_was_called_and_what_pushed_it() -> None:
    was = [OnePagerItem("Lane", "Old name", D(2027, 3, 1), D(2027, 6, 1), 2, uid="7")]
    now = [OnePagerItem("Lane", "New name", D(2027, 3, 1), D(2027, 6, 9), 2, uid="7")]
    doc = oc.compare_onepager_docs(_doc(was, "a.xml"), _doc(now, "b.xml"))
    text = " ".join(_slides(doc, {"7": (BY, BY)}).pages[0].summaries[0].lines)
    assert f"New name (was “Old name”): finish +8 cal d; {BY}" in text, text


def test_a_swimlane_that_continues_says_it_on_every_slide_and_the_rest_does_not_move() -> None:
    """A deck of several slides, one swimlane on all of them: every part's box names pushes, its
    pointer is exact for that box, and nothing of the deck but the boxes' lines and size differs
    from the switch off. The deck's own one-page trial agrees with it either way."""
    doc = _pair(170, 40)
    words = _words(doc)
    off, on = _slides(doc, None), _slides(doc, words)
    assert len(on.pages) == len(off.pages) >= 2
    assert sum(bool(c) for c in on.continued) >= 1
    for a, b in zip(off.pages, on.pages, strict=True):
        one, two = oc.compare_layout_json(a), oc.compare_layout_json(b)
        boxes = two.pop("summaries")
        assert one.pop("summaries") != boxes and one == two
        for box in boxes:
            text = " ".join(box["lines"])
            assert "pushed by UID" in text
            assert _left(text) == 210 - len(_named(text)) > 0, text
    trials = [
        oc.compare_deck_trial(d, doc, TODAY, "Pushed", "", pushed=p)(
            [it.key for page in d.pages[:2] for it in page.items]
        )
        for d, p in ((off, None), (on, words))
    ]
    assert trials[0] == trials[1]


def test_under_a_date_window_the_pointer_counts_the_whole_log() -> None:
    """A window that keeps a changed row of the swimlane off the slide: its box still ends with
    the pointer to it — so, something being left to the log, it gives the short forms."""
    was = [OnePagerItem("Lane", "T000 near", D(2027, 3, 1), D(2027, 4, 1), 2, uid="7")]
    was += [OnePagerItem("Lane", "T001 far", D(2028, 3, 1), D(2028, 4, 1), 3, uid="8")]
    now = [OnePagerItem("Lane", "T000 near", D(2027, 3, 1), D(2027, 4, 9), 2, uid="7")]
    now += [OnePagerItem("Lane", "T001 far", D(2028, 3, 1), D(2028, 5, 1), 3, uid="8")]
    full = oc.compare_onepager_docs(_doc(was, "a.xml"), _doc(now, "b.xml"))
    window = (D(2027, 2, 1), D(2027, 8, 1))
    view, _omitted = oc.window_compare(full, window)
    words = {uid: (WHY, push.reason_short("undriven")) for uid in ("7", "8")}
    text = " ".join(_slides(view, words, window, full).pages[0].summaries[0].lines)
    assert "T000 near: finish +8 cal d; not driven by its predecessors +1 more in" in text, text
    assert _left(text) == 1 and "T001" not in text
    # the control: with no window the same two rows are given in full
    text = " ".join(_slides(full, words).pages[0].summaries[0].lines)
    assert text.count(WHY) == 2 and _left(text) == 0, text


# ── a real schedule: the Hard_File chain ──────────────────────────────────────────────────────


def _hard(name: str) -> OnePagerDoc:
    data = gzip.decompress((HARD / f"{name}.mspdi.xml.gz").read_bytes())
    return ls.document(sr.read_mspdi(data, name), MAPPING, source=name, digest=ls.digest(data))


@pytest.mark.parametrize(
    "update", [("", "_updated"), ("_updated", "_updated2"), ("_updated2", "_updated3")]
)
def test_the_hard_file_chain_says_the_tables_answer_and_no_other_tasks_name(
    update: tuple[str, str],
) -> None:
    """Three real updates, summary tasks among the slipped: what a slipped line ends with is the
    DATA table's own answer for that Unique ID (:func:`push_cells`) or the reason's short form; a
    summary task says it is one; no task's name is in any of it (G49: a predecessor is a Unique ID
    only). In the boxes, no slipped line stands without it and no line ends "UID"."""
    doc = oc.compare_onepager_docs(*(_hard(f"Hard_File{part}") for part in update))
    cells, words = oc.push_cells(doc), oc.push_words(doc)
    rows = {r.uid: r for r in doc.rows if r.status == oc.SLIPPED}
    assert set(cells) == set(words) == set(rows)
    assert doc.prior_schedule is not None and doc.current_schedule is not None
    summaries = {str(t.uid) for t in doc.current_schedule.tasks if t.summary}
    assert summaries & set(cells)
    names = {
        name
        for schedule in (doc.prior_schedule, doc.current_schedule)
        for t in schedule.tasks
        if len(name := sr.value(t, "std:Name").strip()) > 3
    }
    for uid, (by, why) in cells.items():
        full, short = words[uid]
        assert full == (f"pushed by UID {by}" if by else why[0].lower() + why[1:-1])
        assert (short == full) if by else (short != full)
        assert (short == "a summary task") == (uid in summaries)
        assert [n for n in names if n in full or n in short] == []
    said = 0
    for page in _slides(doc, words).pages:
        for box in page.summaries:
            text = " ".join(box.lines)
            assert not any(line.endswith("UID") for line in box.lines), box.lines
            for uid, row in rows.items():
                line = oc.summary_line(row)
                given = sum(text.count(f"{line}; {form}") for form in set(words[uid]))
                assert text.count(f"{line} ") == 0, (uid, text)
                said += given
    assert said >= 10
