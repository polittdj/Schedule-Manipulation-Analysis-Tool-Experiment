"""The One-Pager COMPARE: two three-column lists — a PRIOR and a CURRENT — matched and measured.

The operator keeps the ADR-0446 workbook (column A the swimlane, B the task or milestone, C the
date) and asked (2026-09-04) to drop TWO of them and see "perfectly clear which tasks have slipped
and by how much". The sheet decides what that can honestly mean:

* it carried **no unique id** (until round three, below — and a list without the column still
  carries none), so the only key is the normalised ``(swimlane, item)`` pair —
  :func:`item_key`, the swimlane half being the layout's own ADR-0446 merge key. A row with no
  partner is reported NEW or REMOVED **by name**, never guessed: a rename is one removed and one
  new, and so is a swimlane move (the page says both; :func:`compare_onepager_docs` counts the
  names that appear on both sides under different swimlanes and says so in its notes). A name
  that appears twice in one sheet under one swimlane is a **collision** — reported in
  ``problems`` by sheet and row, every row involved marked AMBIGUOUS and compared with nothing.
* it carries **no calendar**, so "how much" is the FINISH delta and the START delta in
  **calendar days** (``current - prior``, ``datetime.date`` subtraction) and every figure is
  labelled so. A working-day figure would be a fabrication (the CF-01 lesson: a number's unit is
  its provenance). A milestone's move is its date's move.

Which sheet is PRIOR is the operator's choice at the drop zone, never inferred from a file name.

Round two (operator, 2026-09-22; ADR-0524):

* **A repeated name is not a collision when its date did not change.** Identical rows in one sheet
  are drawn once (named); then, under a swimlane-and-name that repeats, every copy whose dates are
  IDENTICAL in both sheets pairs as UNCHANGED. What is left is never paired by elimination — a
  monthly review whose window rolled forward a month would read as a +90-day slip that never
  happened — so leftovers on one side only are NEW / REMOVED, and on both sides DUPLICATE NAME.
* **An unchanged item is drawn ONCE**: no ghost under its bar.
* **Column D** (a status word, :func:`schedule_forensics.reports.onepager.read_completion`) is
  carried on both sides of every row, counted per swimlane, drawn as a check beside the current
  shape, and a completion that went backwards — or a complete item whose date moved — is flagged.
* **Typographic twins** (an en dash for a hyphen, a curly apostrophe, a zero-width space) are the
  same name and the same swimlane (:func:`lane_key`), and the match is named.

Round three (operator, 2026-11-30; ADR-0545) — the list may now carry each task's **Unique ID**
(column B, declared by the header row), and then the id is the key:

* **Rows that carry the same Unique ID are one item**, whatever its row, its name or its swimlane
  — the CURRENT name and swimlane are drawn, and the row records what they were
  (``CompareRow.prior_name`` / ``prior_lane``; :func:`change_log` writes "renamed (was …)").
* **An id that sits on two different rows of one list identifies neither** (the answer must not
  depend on row order); identical rows collapse first, as they always did.
* **Every row no id matched goes through the name rule above, unchanged** — a blank id cell, a
  list without the column, a list whose column was added this month all still match by swimlane
  and name — with ONE exception: two rows that EACH carry their own Unique ID are two tasks, and
  never pair by name.
* **A list without the column compares exactly as it did** (LODESTAR 2.1).
* **No answer depends on the order of the rows** (the review of 2026-12-01). Under a repeated
  name the copies on one date pair only where nothing is left to choose: the same row in both
  lists (its id cell too), or one copy on each side. More than that is a TIE — two prior rows
  that differ only in their id and one current row with none — and every copy of it is
  DUPLICATE NAME, named with its date; pairing the first in the sheet let the row order decide
  which id read REMOVED.
* **The CHANGE SUMMARY is its swimlane's, and the change log is the lists'** (the review of
  2026-12-01). A summary box states its swimlane's counts, worst slip and changes for the
  comparison the slide was given — the rows a full slide leaves off INCLUDED (they are left off
  in sheet order, so the worst slip can be one of them). The log (:func:`change_log`) is read
  from the WHOLE comparison wherever it is shown or exported: a date window narrows the slide
  and its counts, never the record, and ``+N more in the change log`` counts that record
  (:func:`change_log_scope` says how many entries a window keeps off the slide).

Layering: ``reports.onepager_compare`` -> ``reports.onepager`` (the item and document types, the
lane key, the date form) and ``reports.schedule_slack`` (the one subtraction of two shown slack
values, ``delta_days``). Nothing here draws; :func:`build_compare_layout` places the result on
the ADR-0446 slide in logical points, and the two painters (``static/onepager_compare.js`` and
:func:`schedule_forensics.reports.pptx.render_onepager_compare_pptx`) paint those numbers.
"""

from __future__ import annotations

import datetime as dt
import math
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass, field, replace
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from schedule_forensics.reports import onepager_metrics as om
from schedule_forensics.reports.onepager import (
    _LINK_LEGEND_MAX,
    BAR_F,
    CAPTION_ZONE,
    CHART_GAP,
    CONTINUED,
    FROM_SCHEDULE,
    GLYPH_MAX,
    LABEL_HALO,
    LABEL_PITCH,
    LANE_COL_X0,
    LANE_COLORS,
    LANE_GAP,
    LANE_PAD,
    LANES_Y0,
    LEFT_OFF_REASON,
    LEFT_OFF_TASKS_REASON,
    LEGEND_SIZES,
    LEGEND_X0,
    MON_Y1,
    MONO_CHAR_W,
    MS_F,
    PERCENT_LEGEND,
    PROGRESS_LEGEND,
    RISK_LEGEND,
    RISK_PROBS,
    SPLIT_LEGEND,
    SUB_PT,
    TEXT_UP,
    TITLE_PT,
    TODAY_CAPTION_DY,
    YEAR_Y0,
    YEAR_Y1,
    Band,
    Deck,
    Frame,
    H,
    LabelSpot,
    Lane,
    LegendEntry,
    OnePagerDoc,
    OnePagerItem,
    RiskLike,
    RowsAt,
    SlackInfo,
    SplitRow,
    Tick,
    Turn,
    W,
    Window,
    Words,
    _Engine,
    _Pick,
    _Unit,
    _window_notes,
    colour_key,
    complete_legend,
    date_fields,
    date_runs_on,
    date_spans,
    diamond_half,
    diamond_reserve,
    fit_header,
    header_boxes,
    item_done,
    keyed,
    label_box,
    label_drop,
    label_width,
    lane_colour,
    lane_dividers,
    lane_ground,
    layout_notes,
    left_off_note,
    left_off_subtitle,
    legend_chips_note,
    legend_zone,
    line_gaps,
    link_legend,
    mdy,
    mono_width,
    one_slide,
    over_all,
    overlaps,
    pager_trial,
    paginate,
    percent_text,
    place_label,
    place_legend,
    place_runs,
    plain_items,
    plain_lanes,
    plain_slide,
    plot_window,
    progress_x,
    risk_label,
    risk_prob,
    row_ink,
    row_reach,
    settle_capacity,
    shade_part,
    shade_shows,
    size_notes,
    slide_label,
    split_fields,
    status_label,
    summaries_over,
    take_row,
    text_w,
    timescale,
    twin_lane_key,
    twin_name_key,
    uid_key,
    usable_uids,
    waterfall,
    when_drawn,
    window_text,
    with_percent,
    words,
    worked_dates,
    wrap_lines,
    year_labels,
)
from schedule_forensics.reports.onepager import EMERGENCY as EMERGENCY
from schedule_forensics.reports.onepager import FLOORS as FLOORS
from schedule_forensics.reports.onepager import LANES_Y1 as LANES_Y1
from schedule_forensics.reports.onepager import X0 as X0
from schedule_forensics.reports.onepager_links import (
    Anchor,
    Grid,
    Link,
    Obstacle,
    PlacedLink,
    route_links,
)
from schedule_forensics.reports.onepager_splits import (
    Pieces,
    Run,
    SplitBar,
    done_day,
    opens_on_resumed_work,
    split_x,
    stretches,
)
from schedule_forensics.reports.schedule_push import NOT_HELD, Push, pushes
from schedule_forensics.reports.schedule_read import Schedule
from schedule_forensics.reports.schedule_slack import (
    delta_days,
    format_signed_days,
    format_value_days,
)
from schedule_forensics.reports.tableset import Cell, Table, TableSet

if TYPE_CHECKING:  # for the checker only: no run-time import of it
    from schedule_forensics.reports.onepager_tiers import Tier

#: A driving slack that rounds to zero, as every table writes it (CONTRACT G40).
_ZERO = Decimal("0.00")

# ── the statuses ──────────────────────────────────────────────────────────────────────────────

#: A row's status is decided by its FINISH delta first (a milestone's move is its date's move);
#: a start that moves under an unchanged finish is its own status so the table never hides it.
UNCHANGED = "unchanged"
SLIPPED = "slipped"
PULLED_IN = "pulled in"
START_MOVED = "start moved"
ADDED = "new"
REMOVED = "removed"
AMBIGUOUS = "ambiguous"
STATUSES = (SLIPPED, PULLED_IN, START_MOVED, UNCHANGED, ADDED, REMOVED, AMBIGUOUS)
#: A row of the risk register placed on the compare slide (ADR-0544) — never a status of a
#: compared row, never counted in a summary: it lives only in the LAYOUT.
RISK = "risk"


# The typographic twins a paste from Word or PowerPoint brings (an en dash for a hyphen, a curly
# quote, a zero-width space) fold to one form — the table lives in ``reports.onepager`` since
# ADR-0545 (``twin_lane_key`` / ``twin_name_key``), where a Unique ID folds the same way.


def lane_key(lane: str) -> str:
    """The compare slide's swimlane key: the ADR-0446 merge key (whitespace removed, casefolded)
    over the typographically folded name, so one swimlane is never drawn as two bands."""
    return twin_lane_key(lane)


def _name_key(name: str) -> str:
    return twin_name_key(name)


def item_key(lane: str, name: str) -> tuple[str, str]:
    """The swimlane-and-name key — the ONLY key of a list without the Unique-ID column, and the
    key of every row no Unique ID matched (ADR-0545): the swimlane's key (:func:`lane_key` — the
    layout merges swimlanes on it, so the match must too) and the item name with its whitespace
    collapsed, its typographic twins folded and its case folded."""
    return (lane_key(lane), _name_key(name))


@dataclass(frozen=True)
class CompareRow:
    """One item across the two sheets. Dates a sheet did not carry are ``None`` — never a
    default — and a delta exists only when BOTH sides have the item, once each. The completion
    fields are each side's column D (``None``: that side has no row, or its sheet no column D)."""

    lane: str
    name: str
    status: str
    prior_start: dt.date | None
    prior_finish: dt.date | None
    current_start: dt.date | None
    current_finish: dt.date | None
    start_delta_days: int | None
    finish_delta_days: int | None
    prior_row: int | None
    current_row: int | None
    prior_milestone: bool | None
    current_milestone: bool | None
    prior_complete: bool | None
    current_complete: bool | None
    #: the CURRENT item's link key (ADR-0539) — ``""`` for a row with no current side (REMOVED,
    #: or the prior side of a collision), which a logic link cannot attach to
    key: str = ""
    #: the row's Unique ID as its sheet prints it (ADR-0545): the CURRENT list's when the row
    #: has a current side, else the prior list's; ``""`` when that row carries none
    uid: str = ""
    #: what a pair matched BY UNIQUE ID was called in the prior list, when its two name cells
    #: differ at all — ``name`` is always the CURRENT name; :attr:`renamed` / :attr:`respelled`
    #: say which kind of difference it is. ``""`` for every other row (a pair matched by name
    #: has, by construction, the same name)
    prior_name: str = ""
    #: the swimlane a pair matched by Unique ID sat under in the prior list, when it is a
    #: DIFFERENT swimlane (:func:`lane_key`) — ``lane`` is always the CURRENT one, where the row
    #: is drawn and counted
    prior_lane: str = ""
    #: What a SCHEDULE's task adds to its row (LODESTAR 2.5, CONTRACT G34; each default says
    #: nothing, so an Excel list's row is what it was): each side's driving slack AS SHOWN — its
    #: item's ``slack_days``, two decimals, ``None`` where that side has no row, is no schedule
    #: or is off the trace — and the CHANGE, the difference of those two SHOWN values (so prior
    #: + change = current wherever both are written), ``None`` unless both sides carry one in
    #: working days of the same length (:func:`slack_day_note`)
    prior_slack_days: Decimal | None = None
    current_slack_days: Decimal | None = None
    slack_change_days: Decimal | None = None
    #: each side's selected fields as its item carries them — ``(field KEY, shown value)``; a
    #: table pairs them by KEY under the CURRENT document's selection
    #: (:attr:`CompareDoc.extra_fields`)
    prior_extras: tuple[tuple[str, str], ...] = ()
    current_extras: tuple[tuple[str, str], ...] = ()
    #: the CURRENT item's percent complete and done part (``OnePagerItem.percent`` /
    #: ``done_part``) — what the slide shades on the CURRENT bar (:func:`current_shade`), the only
    #: bar a Compare slide shades; ``None`` with no current side. Never read for a status.
    current_percent: float | None = None
    current_done_part: float | None = None
    #: the flagged summaries this row stands under (LODESTAR 2.9, R-A193-22; schedules only), each
    #: as ``(0, its current row)`` or, a REMOVED one, ``(1, its prior row)``: those of the side
    #: whose dates order the row, and each summary only PRIOR still has that it stood under there.
    #: Never shown: the slide's order reads it (:func:`~.onepager.waterfall`)
    under: tuple[tuple[int, int], ...] = ()
    #: where each side's work was done, as its item has it (``OnePagerItem.pieces``; LODESTAR 2.9,
    #: R-A193-6): what the slide draws the current bar and the prior ghost in. Never read for a
    #: status: a stop that moved while the two dates did not leaves the row "unchanged" (R-A193-11)
    prior_pieces: Pieces = ()
    current_pieces: Pieces = ()

    @property
    def renamed(self) -> bool:
        """The task's name CHANGED between the lists (beyond case, spacing and dash/quote style)."""
        return bool(self.prior_name) and _name_key(self.prior_name) != _name_key(self.name)

    @property
    def respelled(self) -> bool:
        """The name's cells differ only in case, spacing or dash/quote style."""
        return bool(self.prior_name) and not self.renamed

    @property
    def rehomed(self) -> bool:
        """The task sits under a different swimlane than in the prior list."""
        return bool(self.prior_lane)

    @property
    def type_changed(self) -> bool:
        return (
            self.prior_milestone is not None
            and self.current_milestone is not None
            and self.prior_milestone != self.current_milestone
        )

    @property
    def matched(self) -> bool:
        return self.prior_row is not None and self.current_row is not None

    @property
    def in_prior(self) -> bool:
        """The row has a PRIOR side: its type is set from the prior item, ``None`` without one
        (:attr:`matched` asks the same of the row numbers)."""
        return self.prior_milestone is not None

    @property
    def in_current(self) -> bool:
        """The row has a CURRENT side (as :attr:`in_prior`)."""
        return self.current_milestone is not None


@dataclass(frozen=True)
class LaneSummary:
    """The per-swimlane strip: one count per status, the worst slip named, and how many of the
    CURRENT list's items column D marks complete (the checks the slide draws)."""

    lane: str
    slipped: int
    pulled_in: int
    start_moved: int
    unchanged: int
    new: int
    removed: int
    ambiguous: int
    worst_slip_name: str | None
    worst_slip_days: int | None
    complete: int = 0
    #: rows matched by Unique ID whose NAME changed (:attr:`CompareRow.renamed`), and rows that
    #: came from another swimlane (:attr:`CompareRow.rehomed`) — counted in the swimlane the row
    #: is in NOW, beside its date status, never instead of it (ADR-0545)
    renamed: int = 0
    rehomed: int = 0


@dataclass(frozen=True)
class CompareDoc:
    """The comparison: every row, the per-swimlane summaries, the totals, and every decision the
    matcher made, by name. ``flags`` are completion changes between the lists; ``sheet_notes``
    each list's own reading (an inherited swimlane, a column-D word it could not read), prefixed
    with its file name; ``completion`` whether either list carries a column D."""

    prior_source: str
    current_source: str
    rows: tuple[CompareRow, ...]
    lanes: tuple[LaneSummary, ...]
    totals: LaneSummary
    problems: tuple[str, ...]
    notes: tuple[str, ...]
    flags: tuple[str, ...] = ()
    sheet_notes: tuple[str, ...] = ()
    completion: bool = False
    #: the letter of each list's status column (E, D in the older layout, ``""`` none) — every
    #: sentence about completion names the column the lists actually used (ADR-0539)
    prior_status_column: str = ""
    current_status_column: str = ""
    #: how many rows were paired by their Unique ID (ADR-0545; 0 when either list has no ids —
    #: every pair is then a swimlane-and-name pair, as in LODESTAR 2.1)
    uid_pairs: int = 0
    #: What two SCHEDULE documents add (LODESTAR 2.5, CONTRACT G34; each default says nothing,
    #: so an Excel pair's comparison is what it was): each side's ``OnePagerDoc.derived``
    #: (``"schedule"``: that side has no sheet the operator saw, so no table shows its row
    #: column); the CURRENT document's selected fields, ``(key, label)`` in selection order —
    #: the extras' column pairs; and each side's driving-slack state (``OnePagerDoc.slack``)
    prior_derived: str = ""
    current_derived: str = ""
    extra_fields: tuple[tuple[str, str], ...] = ()
    prior_slack: SlackInfo | None = None
    current_slack: SlackInfo | None = None
    #: the PRIOR document's selected fields, ``(key, label)`` — the heading of each "Prior
    #: <label>" column is the PRIOR file's own label for that key (E-11-F1, lead ruling R-91)
    prior_extra_fields: tuple[tuple[str, str], ...] = ()
    #: LODESTAR 2.7 (item 2): the schedule each side was derived from, while its document holds
    #: it — what :func:`push_cells` traces a slipped task's predecessors in. Held, never compared,
    #: printed or written (``OnePagerDoc.schedule``'s rule): ``None`` for an Excel list and for a
    #: schedule's document that no longer holds its file (restored, rebuilt, let go)
    prior_schedule: Schedule | None = field(default=None, compare=False, repr=False)
    current_schedule: Schedule | None = field(default=None, compare=False, repr=False)

    @property
    def said(self) -> Words:
        """The words for a sentence about the PAIR (:func:`~.onepager.words`): two Excel lists,
        two schedules, or one of each."""
        return words(self.prior_derived, self.current_derived)

    @property
    def status_label(self) -> str:
        """The column the lists' completions were read from — ``""`` when none says, and for a
        pair with a schedule in it: a schedule's check is its task's own 100 %, so no one
        column is where "complete" was read, and the legend and the read-me say "Complete"."""
        if self.said.mixed:
            return ""
        return status_label([self.prior_status_column, self.current_status_column])


def complete_count(doc: CompareDoc, *, marked: bool = False) -> str:
    """How many of the pair's items are complete, and by what — the clause the subtitle
    (``4 complete (column F)``) and, with ``marked``, the takeaway (``4 marked complete in
    column F``) carry. An Excel pair names the status column its lists used (``the status
    column`` when they differ or none says); a schedule's task is complete at 100 %, so a pair
    of schedules says ``4 at 100 % complete`` and a mixed pair names both (CONTRACT G30)."""
    done, said = doc.totals.complete, doc.said
    column = status_label([doc.prior_status_column, doc.current_status_column])
    if said.schedule or (said.mixed and not column):
        return f"{done} at 100 % complete"
    if said.mixed:
        return (
            f"{done} marked complete in {column} or at 100 %"
            if marked
            else f"{done} complete ({column} or 100 %)"
        )
    if marked:
        return f"{done} marked complete in {column or 'the status column'}"
    return f"{done} complete ({column or 'status column'})"


def has_slack(doc: CompareDoc) -> bool:
    """Whether a driving-slack target is set — in either document: a pair that is one schedule
    and one Excel list keeps the state in its schedule (CONTRACT G39). Then the tables carry the
    three slack columns, filled, whether or not "show driving slack" is on (G38: the switch
    governs the painting alone); with no target, none (G39)."""
    return any(s is not None and s.target is not None for s in (doc.prior_slack, doc.current_slack))


def same_slack_day(prior: SlackInfo | None, current: SlackInfo | None) -> bool:
    """Whether both sides count driving slack in working days of ONE length — the only case a
    change between them is a number (CONTRACT G35: two units are never subtracted)."""
    return prior is not None and current is not None and prior.per_day == current.per_day


def slack_day_note(doc: CompareDoc) -> str:
    """The sentence saying that the slack change is not computed because the two schedules'
    project calendars count a day differently — naming both day lengths — or ``""``."""
    p, c = doc.prior_slack, doc.current_slack
    if not has_slack(doc) or p is None or c is None or not p.per_day or not c.per_day:
        return ""
    if same_slack_day(p, c):
        return ""
    return (
        "Driving slack change not computed: the prior schedule's project calendar works "
        f"{p.per_day} minutes a day and the current schedule's {c.per_day} minutes — a working "
        "day is not one length in the two files, so each side's slack is shown in its own days."
    )


def _slack_change(pri: OnePagerItem, cur: OnePagerItem, same_day: bool) -> Decimal | None:
    """``current - prior`` of the two SHOWN values (CONTRACT G34: was + change = now on the
    page), ``None`` unless both are there in days of one length; a zero is ``0.00``, never
    ``-0.00`` (G40)."""
    if not same_day:
        return None
    change = delta_days(cur.slack_days, pri.slack_days)
    return None if change is None else (_ZERO if change == 0 else change)


def _status(start_delta: int | None, finish_delta: int) -> str:
    """``start_delta`` ``None``: the row has no start to move — a file-marked milestone on
    either side is its finish (CONTRACT G42) — so it is never START_MOVED."""
    if finish_delta > 0:
        return SLIPPED
    if finish_delta < 0:
        return PULLED_IN
    return START_MOVED if start_delta else UNCHANGED


def _summary(lane: str, rows: list[CompareRow]) -> LaneSummary:
    counts = {s: 0 for s in STATUSES}
    for r in rows:
        counts[r.status] += 1
    worst = max(
        (r for r in rows if r.status == SLIPPED and r.finish_delta_days),
        key=lambda r: r.finish_delta_days or 0,
        default=None,
    )
    return LaneSummary(
        lane,
        counts[SLIPPED],
        counts[PULLED_IN],
        counts[START_MOVED],
        counts[UNCHANGED],
        counts[ADDED],
        counts[REMOVED],
        counts[AMBIGUOUS],
        worst.name if worst else None,
        worst.finish_delta_days if worst else None,
        sum(1 for r in rows if r.current_row is not None and r.current_complete),
        sum(1 for r in rows if r.renamed),
        sum(1 for r in rows if r.rehomed),
    )


def _when(it: OnePagerItem) -> str:
    return mdy(it.finish) if it.milestone else f"{mdy(it.start)} to {mdy(it.finish)}"


def _rows_of(doc: OnePagerDoc, items: list[OnePagerItem]) -> str:
    """``list.xlsx rows 4, 9`` — a schedule's tasks by their Unique IDs (:func:`words`)."""
    return f"{doc.source} {words(doc.derived).ats(items)}"


def _collapse(doc: OnePagerDoc, notes: list[str]) -> list[OnePagerItem]:
    """The same swimlane, item and dates twice in ONE sheet is one item, drawn once and named.
    This runs BEFORE the copies are counted — without it the second copy of an unchanged row
    would be left over and read REMOVED or NEW. Two rows that differ ONLY in their Unique ID are
    two items (ADR-0545): the id is part of what makes a row the same row."""

    def same(it: OnePagerItem) -> tuple[tuple[str, str], dt.date, dt.date, str]:
        return (item_key(it.lane, it.name), it.start, it.finish, uid_key(it.uid))

    groups: dict[tuple[tuple[str, str], dt.date, dt.date, str], list[OnePagerItem]] = {}
    for it in doc.items:
        groups.setdefault(same(it), []).append(it)
    kept: list[OnePagerItem] = []
    for it in doc.items:
        group = groups[same(it)]
        if group[0] is not it:
            continue
        if len(group) > 1:
            if it.uid:
                # one task typed twice under its Unique ID may be SPELLED two ways (case,
                # spacing, dash style — the id's own too: 7 and 07). Which spelling is drawn,
                # and quoted in "renamed (was …)", must not depend on which row comes first
                # (the review of 2026-12-01): the copy first in code-point order gives it. A
                # row WITHOUT an id keeps the first row's spelling, as LODESTAR 2.1 drew it.
                spelled = min(group, key=lambda g: (g.name, g.lane, g.uid))
                it = replace(it, name=spelled.name, lane=spelled.lane, uid=spelled.uid)
            known = {g.complete for g in group if g.complete is not None}
            extra = ""
            if len(known) > 1:
                it = replace(it, complete=False)
                col = status_label([doc.status_column]) or "the status column"
                extra = f" — {col} disagrees between them, so it is not marked complete"
            notes.append(
                f"{_rows_of(doc, group)} ({it.lane} · {it.name} · {_when(it)}): the same "
                f"swimlane, item and date {len(group)} times — drawn once{extra}"
            )
        kept.append(it)
    return kept


#: How the problem a REPEATED UNIQUE ID is reported with ends (:func:`_own_ids`) — constant
#: text that follows every name the sentence carries, so a page can tell it from a DUPLICATE
#: NAME problem by its END (:func:`split_problems`) whatever a file, a swimlane or an id is
#: called. The two are different facts: rows with a repeated id ARE compared (by swimlane and
#: name); DUPLICATE NAME rows are compared with nothing.
UID_PROBLEM_END = (
    "rows that are not the same row — it identifies none of them, so each is matched by "
    "its swimlane and name"
)


#: How the problem a TIE is reported with ends (:func:`compare_onepager_docs`, the name rule's
#: step 3): copies of one swimlane, name AND date on both sides, more of them than one pair, and
#: no Unique ID that says which is which. It is a DUPLICATE NAME problem (:func:`split_problems`
#: lists it with them — the rows are compared with nothing) with a remedy of its own.
TIE_PROBLEM_END = (
    "compared with nothing (ambiguous): give each of these rows its own Unique ID in both "
    "lists and each is followed"
)


def split_problems(problems: Sequence[str]) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """``(duplicate-name problems, repeated-Unique-ID problems)`` of a comparison's
    ``problems``, each in its own order — what lets a page head each kind truthfully
    (ADR-0545: both were once listed under "Duplicate names — compared with nothing")."""
    ids = tuple(p for p in problems if p.endswith(UID_PROBLEM_END))
    return tuple(p for p in problems if not p.endswith(UID_PROBLEM_END)), ids


def _own_ids(doc: OnePagerDoc, items: list[OnePagerItem], problems: list[str]) -> dict[int, str]:
    """``id(item) -> its Unique ID's key`` for every item of one list whose id identifies it
    (:func:`~schedule_forensics.reports.onepager.usable_uids`, over the rows left AFTER identical
    rows collapsed). An id on two different rows identifies neither — both are named in
    ``problems`` by sheet and row and fall to the name rule."""
    usable = usable_uids(items)
    own: dict[int, str] = {}
    repeated: dict[str, list[OnePagerItem]] = {}
    for it in items:
        u = uid_key(it.uid) if it.uid else ""
        if u in usable:
            own[id(it)] = u
        elif u:
            repeated.setdefault(u, []).append(it)
    for group in repeated.values():
        problems.append(
            f"{_rows_of(doc, group)}: the Unique ID “{group[0].uid}” is on {len(group)} "
            f"{UID_PROBLEM_END}"
        )
    return own


def compare_onepager_docs(prior: OnePagerDoc, current: OnePagerDoc) -> CompareDoc:
    """Match the two lists and measure every matched pair in calendar days.

    Each sheet's identical rows collapse first (:func:`_collapse`). Then:

    1. **The Unique-ID pass (ADR-0545).** A current row and a prior row that carry the same
       Unique ID — one that identifies its row in each list (:func:`_own_ids`) — are ONE item,
       whatever its row, name or swimlane. The row takes the CURRENT name and swimlane and
       records the prior ones where they differ.
    2. **The name rule (ADR-0446/0524), over every row the pass left**, on :func:`item_key`. A
       key with one copy per list pairs as it always did, whatever its dates. A key that REPEATS
       (in either whole list) pairs only copies whose (start, finish) are identical — UNCHANGED,
       drawn once — and only where nothing is left to choose: the same row in both lists, else
       one copy on each side; several candidates on one date are a TIE and stay unpaired, never
       settled by the order of the rows. The copies left over are never paired by elimination:
       NEW or REMOVED when only one side has leftovers, DUPLICATE NAME (``AMBIGUOUS``, named in
       ``problems``) when both do. The one exception: two rows that EACH carry their own Unique
       ID are two tasks — they never pair by name, and are never one another's duplicate.

    With no Unique ID in either list step 1 pairs nothing and the comparison is LODESTAR 2.1's,
    row for row. When only one list carries ids, the same — and the notes say so.

    Rows come out in the CURRENT sheet's order, then the prior-only rows (removed, and the prior
    side of a collision) in the prior sheet's order — the current picture first, what fell out
    of it after.
    """
    problems: list[str] = []
    notes: list[str] = []
    flags: list[str] = []
    # each side in its own words (LODESTAR 2.5, CONTRACT G30, G48): an Excel list's item stands on
    # a row of its sheet; a schedule's task has no row the operator ever saw — its Unique ID
    said_p, said_c = words(prior.derived), words(current.derived)
    both = words(prior.derived, current.derived)

    def here(it: OnePagerItem, *, uid: bool = False) -> str:
        """A CURRENT item, placed: ``row 5 (lane · name)`` — ``Unique ID 152 (lane · name)``."""
        also = f", Unique ID {it.uid}" if uid and not said_c.schedule else ""
        return f"{said_c.at(it.row, it.uid)} ({it.lane} · {it.name}{also})"

    def there(it: OnePagerItem, *, uid: bool = False) -> str:
        """A PRIOR item, placed: ``prior row 9`` — ``prior Unique ID 140``."""
        also = f" (Unique ID {it.uid})" if uid and not said_p.schedule else ""
        return f"prior {said_p.at(it.row, it.uid)}{also}"

    def was(it: OnePagerItem, cur: OnePagerItem) -> tuple[str, str]:
        """``(who, where)`` of a pair matched by Unique ID, for "<who> was … in the prior
        <where>": a list's row cites its id and the prior row; a schedule's place IS its id."""
        who = "it" if said_c.schedule else f"Unique ID {cur.uid}"
        where = said_p.list if said_p.schedule else f"list (row {it.row})"
        return who, where

    # every item keyed over its own WHOLE sheet (a parsed doc already is; a hand-built one is not)
    prior = replace(prior, items=tuple(keyed(prior.items)))
    current = replace(current, items=tuple(keyed(current.items)))
    prior_items = _collapse(prior, notes)
    current_items = _collapse(current, notes)
    own_p = _own_ids(prior, prior_items, problems)
    own_c = _own_ids(current, current_items, problems)

    partner: dict[int, OnePagerItem] = {}  # id(current item) -> its prior item
    unpaired: dict[int, str] = {}  # id(item) -> ADDED / REMOVED / AMBIGUOUS
    by_uid = {own_p[id(it)]: it for it in prior_items if id(it) in own_p}
    by_id: set[int] = set()  # id(current item) of every pair made by Unique ID
    for it in current_items:
        match = by_uid.get(own_c.get(id(it), ""))
        if match is not None:
            partner[id(it)] = match
            by_id.add(id(it))
    taken = {id(p) for p in partner.values()}

    def two_tasks(p: OnePagerItem, c: OnePagerItem) -> bool:
        # each row carries its OWN Unique ID (the same id would have paired them above)
        return id(p) in own_p and id(c) in own_c

    apart: list[tuple[OnePagerItem, OnePagerItem]] = []  # (prior, current) kept apart by ids

    by_prior: dict[tuple[str, str], list[OnePagerItem]] = {}
    by_current: dict[tuple[str, str], list[OnePagerItem]] = {}
    all_prior: dict[tuple[str, str], int] = {}
    all_current: dict[tuple[str, str], int] = {}
    for it in prior_items:
        key = item_key(it.lane, it.name)
        all_prior[key] = all_prior.get(key, 0) + 1
        if id(it) not in taken:
            by_prior.setdefault(key, []).append(it)
    for it in current_items:
        key = item_key(it.lane, it.name)
        all_current[key] = all_current.get(key, 0) + 1
        if id(it) not in by_id:
            by_current.setdefault(key, []).append(it)

    for key in dict.fromkeys([*by_current, *by_prior]):
        ps, cs = by_prior.get(key, []), by_current.get(key, [])
        n_prior, n_current = all_prior.get(key, 0), all_current.get(key, 0)
        if n_prior <= 1 and n_current <= 1:
            if ps and cs and two_tasks(ps[0], cs[0]):
                unpaired[id(cs[0])], unpaired[id(ps[0])] = ADDED, REMOVED
                apart.append((ps[0], cs[0]))
            elif ps and cs:
                partner[id(cs[0])] = ps[0]
            elif cs:
                unpaired[id(cs[0])] = ADDED
            elif ps:
                unpaired[id(ps[0])] = REMOVED
            continue
        # the name repeats under this swimlane: pair ONLY identical dates, never by elimination
        # — and never by the order of the rows (the review of 2026-12-01: with two prior copies
        # on one date under two Unique IDs and one current copy with none, the FIRST prior row
        # of the sheet was paired, so the row order decided which id read REMOVED, and with an
        # id on each side it decided the totals). Among the copies that carry one date:
        #   1. the SAME ROW in both lists — its Unique-ID cell too, :func:`_collapse`'s own
        #      "same row", so at most one copy per list — is one item;
        #   2. of what is left, ONE prior and ONE current copy that may pair, do;
        #   3. more than that is a TIE: nothing says which copy is which, so every copy of it
        #      stays unpaired and is named (DUPLICATE NAME below) — never a guess.
        dated: dict[tuple[dt.date, dt.date], tuple[list[OnePagerItem], list[OnePagerItem]]] = {}
        for p in ps:
            dated.setdefault((p.start, p.finish), ([], []))[0].append(p)
        for c in cs:
            dated.setdefault((c.start, c.finish), ([], []))[1].append(c)
        ties: list[tuple[list[OnePagerItem], list[OnePagerItem]]] = []
        met: set[int] = set()  # id(prior copy) of every pair made under this name
        for on_p, on_c in dated.values():
            cell = {uid_key(p.uid): p for p in on_p}
            for c in on_c:
                twin = cell.get(uid_key(c.uid))
                if twin is not None and not two_tasks(twin, c):
                    partner[id(c)] = twin
                    met.add(id(twin))
            rest_p = [p for p in on_p if id(p) not in met]
            rest_c = [c for c in on_c if id(c) not in partner]
            may_p = [p for p in rest_p if any(not two_tasks(p, c) for c in rest_c)]
            may_c = [c for c in rest_c if any(not two_tasks(p, c) for p in rest_p)]
            if len(may_p) == 1 and len(may_c) == 1:
                partner[id(may_c[0])] = may_p[0]
                met.add(id(may_p[0]))
            elif may_p and may_c:
                ties.append((may_p, may_c))
        left_p = [p for p in ps if id(p) not in met]
        left_c = [c for c in cs if id(c) not in partner]
        paired = len(cs) - len(left_c)
        first = (cs or ps)[0]
        by_uid_p, by_uid_c = n_prior - len(ps), n_current - len(cs)
        parts = []
        if by_uid_p or by_uid_c:
            parts.append(
                f"{by_uid_c} matched by Unique ID"
                if by_uid_p == by_uid_c
                else f"{by_uid_p} prior and {by_uid_c} current {both.row}(s) matched by Unique ID"
            )
        if paired:
            parts.append(f"{paired} paired on an identical date (unchanged)")
        # a leftover is a DUPLICATE NAME only beside a copy in the other list it could be
        amb_p = [p for p in left_p if any(not two_tasks(p, c) for c in left_c)]
        amb_c = [c for c in left_c if any(not two_tasks(p, c) for p in left_p)]
        if amb_p and amb_c:
            for one in (*amb_p, *amb_c):
                unpaired[id(one)] = AMBIGUOUS
            parts.append(f"{len(amb_p) + len(amb_c)} left unpaired (DUPLICATE NAME)")
            # a tie is its own fact — its copies DO share a date with copies in the other
            # list — so it is named by that date, apart from the copies whose dates match none
            tied = {id(one) for tie in ties for side in tie for one in side}
            for tie_p, tie_c in ties:
                one = tie_c[0]
                problems.append(
                    f"{_rows_of(prior, tie_p)} and {_rows_of(current, tie_c)} "
                    f"({one.lane} · {one.name} · {_when(one)}): {len(tie_p)} prior and "
                    f"{len(tie_c)} current row(s) carry this swimlane, name and date, and no "
                    f"Unique ID says which is which — {TIE_PROBLEM_END}"
                )
            rest = [
                _rows_of(doc, loose)
                for doc, loose in (
                    (prior, [p for p in amb_p if id(p) not in tied]),
                    (current, [c for c in amb_c if id(c) not in tied]),
                )
                if loose
            ]
            if rest:
                problems.append(
                    f"{' and '.join(rest)} ({first.lane} · {first.name}): the name repeats "
                    "under this swimlane and these copies carry dates that match no copy in the "
                    "other list — compared with nothing (ambiguous)"
                )
        new_c = [c for c in left_c if id(c) not in unpaired]
        gone_p = [p for p in left_p if id(p) not in unpaired]
        for one in new_c:
            unpaired[id(one)] = ADDED
        for one in gone_p:
            unpaired[id(one)] = REMOVED
        if new_c:
            parts.append(f"{len(new_c)} new")
        if gone_p:
            parts.append(f"{len(gone_p)} removed")
        notes.append(
            f"“{first.name}” ({first.lane}) appears {n_prior} time(s) in the prior "
            f"{said_p.list} and "
            f"{n_current} in the current: " + ", ".join(parts)
        )

    if len(apart) == 1:
        gone, came = apart[0]
        notes.append(
            f"{here(came, uid=True)} and {there(gone, uid=True)} share a swimlane and a name "
            "but not a Unique ID "
            "— two tasks: one new, one removed, never matched by name"
        )
    elif apart:
        pairs = "; ".join(
            f"{here(came, uid=True)} and {there(gone, uid=True)}" for gone, came in apart
        )
        # when it is most of the rows that carry an id, the two lists number their tasks apart
        # — two schedules have no column to remove: they are not versions of one project
        remedy = (
            " If the two schedules number the same tasks differently they are not versions of "
            "one project, and the Unique IDs cannot be followed."
            if both.schedule
            else " If the two lists number the same tasks differently, the ids cannot be "
            "followed: correct them, or remove the column from both lists to match by swimlane "
            "and name."
        )
        hint = remedy if len(apart) * 2 > len(own_c) else ""
        notes.append(
            f"{len(apart)} {said_c.row}s share a swimlane and a name with a prior {said_p.row} "
            "but not a Unique ID "
            f"— two tasks each: one new, one removed, never matched by name: {pairs}.{hint}"
        )

    # the flagged summaries over each row (R-A193-22): a prior summary the current list matched is
    # that current row, one it did not is a REMOVED row of its own
    kept_as = {id(pri): cur for cur in current_items if (pri := partner.get(id(cur))) is not None}
    over_now = {
        id(it): tuple((0, current_items[p].row) for p in over)
        for it, over in zip(current_items, summaries_over(current_items), strict=True)
    }
    over_then = {
        id(it): tuple(
            (0, kept_as[id(up)].row) if id(up) in kept_as else (1, up.row)
            for up in (prior_items[p] for p in over)
        )
        for it, over in zip(prior_items, summaries_over(prior_items), strict=True)
    }

    def from_current(it: OnePagerItem, status: str) -> CompareRow:
        return CompareRow(
            it.lane,
            it.name,
            status,
            None,
            None,
            it.start,
            it.finish,
            None,
            None,
            None,
            it.row,
            None,
            it.milestone,
            None,
            item_done(it),
            it.key,
            it.uid,
            current_slack_days=it.slack_days,
            current_extras=it.extras,
            current_percent=it.percent,
            current_done_part=it.done_part,
            under=over_now[id(it)],
            current_pieces=it.pieces,
        )

    def from_prior(it: OnePagerItem, status: str) -> CompareRow:
        return CompareRow(
            it.lane,
            it.name,
            status,
            it.start,
            it.finish,
            None,
            None,
            None,
            None,
            it.row,
            None,
            it.milestone,
            None,
            item_done(it),
            None,
            "",
            it.uid,
            prior_slack_days=it.slack_days,
            prior_extras=it.extras,
            under=over_then[id(it)],
            prior_pieces=it.pieces,
        )

    # the slack change is a number only between two sides counted in days of one length
    same_day = same_slack_day(prior.slack, current.slack)
    rows: list[CompareRow] = []
    for cur in current_items:
        pri = partner.get(id(cur))
        if pri is None:
            rows.append(from_current(cur, unpaired[id(cur)]))
            continue
        # a task the file marks Milestone, on EITHER side, is its finish: the row has no start
        # delta — finish only, missing in every table (CONTRACT G42)
        marked = "milestone" in (pri.shape, cur.shape)
        start_delta = None if marked else (cur.start - pri.start).days
        finish_delta = (cur.finish - pri.finish).days
        pri_done, cur_done = item_done(pri), item_done(cur)
        same_task = id(cur) in by_id
        was_name = pri.name if same_task and pri.name != cur.name else ""
        was_lane = pri.lane if same_task and lane_key(pri.lane) != lane_key(cur.lane) else ""
        rows.append(
            CompareRow(
                cur.lane,
                cur.name,
                _status(start_delta, finish_delta),
                pri.start,
                pri.finish,
                cur.start,
                cur.finish,
                start_delta,
                finish_delta,
                pri.row,
                cur.row,
                pri.milestone,
                cur.milestone,
                pri_done,
                cur_done,
                cur.key,
                cur.uid,
                was_name,
                was_lane,
                pri.slack_days,
                cur.slack_days,
                _slack_change(pri, cur, same_day),
                pri.extras,
                cur.extras,
                current_percent=cur.percent,
                current_done_part=cur.done_part,
                under=(*over_now[id(cur)], *(up for up in over_then[id(pri)] if up[0])),
                prior_pieces=pri.pieces,
                current_pieces=cur.pieces,
            )
        )
        placed = here(cur)
        if same_task:
            who, prior_where = was(pri, cur)
            # one task by its Unique ID: a different name is a RENAME, never a spelling twin
            if was_name and _name_key(pri.name) != _name_key(cur.name):
                notes.append(
                    f"{placed}: {who} was named “{pri.name}” in the prior {prior_where} "
                    "— one item, drawn under its current name"
                )
            elif was_name:
                notes.append(
                    f"{placed}: {who} was spelled “{pri.name}” in the prior {prior_where} "
                    "— same name, different spacing, case or punctuation"
                )
            if was_lane:
                notes.append(
                    f"{placed}: {who} was under the swimlane “{pri.lane}” in the "
                    f"prior {prior_where} — one item, drawn in its current swimlane"
                )
            elif pri.lane != cur.lane:
                notes.append(
                    f"{placed} matched {there(pri)} ({pri.lane} · {pri.name}) by Unique ID "
                    f"{cur.uid} — the swimlane is spelled differently (spacing, case or "
                    "punctuation)"
                )
        elif (pri.lane, pri.name) != (cur.lane, cur.name):
            notes.append(
                f"{placed} matched {there(pri)} "
                f"({pri.lane} · {pri.name}) on spelling — same name, different spacing, case or "
                "punctuation"
            )
        if pri.milestone != cur.milestone:
            once, now = ("milestone", "activity") if pri.milestone else ("activity", "milestone")
            notes.append(
                f"{placed}: a {once} in the prior {said_p.sheet}, an {now} "
                f"in the current — compared on its finish ({finish_delta:+d} calendar days)"
            )
        where = f"{placed}: {said_p.marked} in the prior {said_p.list}"
        if pri_done and cur_done is False:
            flags.append(f"{where}, not complete in the current")
        if pri_done and (start_delta or finish_delta):
            what, days = ("finish", finish_delta) if finish_delta else ("start", start_delta or 0)
            flags.append(f"{where}, yet its {what} moved {delta_text(days)} in the current")
    for pri in prior_items:
        if id(pri) in unpaired:
            rows.append(from_prior(pri, unpaired[id(pri)]))

    # a swimlane move cannot be told from a removal plus an addition — count the NAMES that
    # appear on both sides under different swimlanes and SAY so, never infer the move
    # (two rows that each carry their own Unique ID can now be one removed and one new under
    # the SAME swimlane — that is no swimlane move, so only different swimlanes count here)
    removed_names = {_name_key(r.name): r.name for r in rows if r.status == REMOVED}
    removed_lanes: dict[str, set[str]] = {}
    for r in rows:
        if r.status == REMOVED:
            removed_lanes.setdefault(_name_key(r.name), set()).add(lane_key(r.lane))
    moved = sorted(
        {
            removed_names[_name_key(r.name)]
            for r in rows
            if r.status == ADDED
            and removed_lanes.get(_name_key(r.name), set()) - {lane_key(r.lane)}
        }
    )
    if moved:
        names = ", ".join(f"“{n}”" for n in moved)
        sheets = "schedules" if both.schedule else "lists" if both.mixed else "sheets"
        notes.append(
            f"{len(moved)} item name(s) appear in both {sheets} under different swimlanes "
            f"({names}) "
            "— counted as one removed and one new each; a swimlane move is not inferred"
        )
    done_gone = [r.name for r in rows if r.status == REMOVED and r.prior_complete]
    if done_gone:
        names = ", ".join(f"“{n}”" for n in done_gone)
        notes.append(
            f"{len(done_gone)} item(s) {said_p.marked} in the prior {said_p.list} are not in the "
            f"current {said_c.list}: {names}"
        )
    has_ids = [any(it.uid for it in doc.items) for doc in (prior, current)]
    if has_ids[0] != has_ids[1]:
        which, other = ("PRIOR", "current") if has_ids[0] else ("CURRENT", "prior")
        with_ids, without = (said_p, said_c) if has_ids[0] else (said_c, said_p)
        if without.schedule:
            # a schedule always carries its Unique IDs: with none read, it draws no task at all
            reads = "REMOVED" if has_ids[0] else "NEW"
            notes.append(
                f"the {other.upper()} schedule draws no task, so nothing of the {which} "
                f"{with_ids.list} could be matched — every one of its items reads {reads}"
            )
        else:
            notes.append(
                f"only the {which} {with_ids.list} carries Unique IDs (the {other} list has "
                "none) — every row "
                "was matched by its swimlane and name"
            )
    renames = sum(1 for r in rows if r.renamed)
    if renames >= 2 and renames * 2 > len(by_id):
        doubt = (
            "the two files are not versions of one schedule: a Unique ID follows its task only "
            "within one project"
            if both.schedule
            else "column B holds something that does not stay with its "
            "task (a row number moves when a row is inserted): use the schedule's own Unique "
            "ID, or remove the column to match by swimlane and name"
        )
        notes.append(
            f"{renames} of the {len(by_id)} items matched by Unique ID changed their name — if "
            f"that is not what happened, {doubt}"
        )

    lane_order: list[str] = []
    lane_name: dict[str, str] = {}
    by_lane: dict[str, list[CompareRow]] = {}
    for r in rows:
        k = lane_key(r.lane)
        if k not in lane_name:
            lane_name[k] = r.lane
            lane_order.append(k)
        by_lane.setdefault(k, []).append(r)
    lanes = tuple(_summary(lane_name[k], by_lane[k]) for k in lane_order)
    sheet_notes = tuple(
        f"{doc.source}: {n}"
        for doc in (prior, current)
        for n in (*layout_notes(doc), *doc.notes, *doc.completion_notes)
    )
    return CompareDoc(
        prior.source,
        current.source,
        tuple(rows),
        lanes,
        _summary("Total", rows),
        tuple(problems),
        tuple(notes),
        tuple(flags),
        sheet_notes,
        # whether either list carries a completion: a status column, or a schedule's percent
        any(item_done(it) is not None for doc in (prior, current) for it in doc.items),
        prior.status_column,
        current.status_column,
        len(by_id),
        prior.derived,
        current.derived,
        current.extra_fields,
        prior.slack,
        current.slack,
        prior.extra_fields,
        prior.schedule if prior.derived == FROM_SCHEDULE else None,
        current.schedule if current.derived == FROM_SCHEDULE else None,
    )


def _row_spans(r: CompareRow) -> list[tuple[dt.date, dt.date]]:
    """Each side's dates as the layout reads them — a milestone is its finish
    (:func:`~.onepager.when_drawn`): the prior's, then the current's."""
    return [
        when_drawn(a, b, ms)
        for a, b, ms in (
            (r.prior_start, r.prior_finish, r.prior_milestone),
            (r.current_start, r.current_finish, r.current_milestone),
        )
        if a is not None and b is not None
    ]


def row_in_window(r: CompareRow, window: Window) -> bool:
    """A compared row is on a windowed slide when its PRIOR or its CURRENT position touches the
    window (operator ruling 2026-09-23) — so an item that slipped OUT of the window stays on it,
    its arrow running to the edge."""
    return any(overlaps(a, b, window) for a, b in _row_spans(r))


def window_compare(doc: CompareDoc, window: Window | None) -> tuple[CompareDoc, list[str]]:
    """``(doc, omitted)``: the comparison scoped to the window — its rows only those
    :func:`row_in_window` keeps, the per-swimlane summaries and the totals recounted over them —
    and one sentence per row left off. Without a window the comparison itself, unchanged. The
    matcher's own findings (collisions, completion changes, notes) are about the LISTS and are
    kept whole."""
    if window is None:
        return doc, []
    kept = [r for r in doc.rows if row_in_window(r, window)]
    omitted = [r for r in doc.rows if not row_in_window(r, window)]
    by_lane: dict[str, list[CompareRow]] = {}
    for r in kept:
        by_lane.setdefault(lane_key(r.lane), []).append(r)
    lanes = tuple(
        _summary(s.lane, by_lane[lane_key(s.lane)])
        for s in doc.lanes
        if lane_key(s.lane) in by_lane
    )

    return replace(doc, rows=tuple(kept), lanes=lanes, totals=_summary("Total", kept)), [
        f"{r.lane} · {r.name} — {r.status} ({_row_when(r)})" for r in omitted
    ]


@dataclass(frozen=True)
class ChangeEntry:
    """One entry of the CHANGE LOG (ADR-0545): a compared row that is not plainly unchanged, and
    what changed about it between the prior list and the current one, as short sentences
    (:func:`change_log`). ``name`` and ``lane`` are the CURRENT ones (the prior ones for a
    removed row); the deltas are calendar days, ``current - prior``, ``None`` where the row has
    only one side."""

    uid: str
    lane: str
    name: str
    status: str
    changes: tuple[str, ...]
    prior_name: str = ""
    prior_lane: str = ""
    start_delta_days: int | None = None
    finish_delta_days: int | None = None
    prior_row: int | None = None
    current_row: int | None = None
    #: whether the row has a prior / a current side (:attr:`CompareRow.in_prior`) — which of the
    #: two files the entry's task is in (LODESTAR 2.6: the "Prior schedule" / "Current schedule"
    #: columns)
    in_prior: bool = False
    in_current: bool = False

    @property
    def text(self) -> str:
        """The entry's sentences as one cell: ``renamed (was “Old”); finish +48 cal d (…)``."""
        return "; ".join(self.changes)


def _moved(what: str, days: int, was: dt.date, now: dt.date) -> str:
    return f"{what} {delta_text(days)} ({mdy(was)} to {mdy(now)})"


def row_changes(r: CompareRow) -> tuple[str, ...]:
    """What changed about one compared row, each fact a short sentence — ``()`` for a row that is
    plainly unchanged. In this order: a rename (``renamed (was “Old name”)``; ``respelled`` when
    only case, spacing or dash/quote style differs), a swimlane change (``swimlane was “Old”``),
    then the dates in calendar days with both dates written out — ``moved +46 cal d (9/25/27 to
    11/10/27)`` for a milestone (its one date), ``start …`` then ``finish …`` for an activity
    (the START first, as a task's dates read: the operator's request of 2026-12-18) — or the
    row's one word: ``new``, ``removed``, ``duplicate name — compared with nothing``. No arrow
    glyph: the summary strip's monospace face carries none."""
    if r.status == ADDED:
        return ("new",)
    if r.status == REMOVED:
        return ("removed",)
    if r.status == AMBIGUOUS:
        return ("duplicate name — compared with nothing",)
    out: list[str] = []
    if r.renamed:
        out.append(f"renamed (was “{r.prior_name}”)")
    elif r.respelled:
        out.append(f"respelled (was “{r.prior_name}”)")
    if r.rehomed:
        out.append(f"swimlane was “{r.prior_lane}”")
    ps, pf, cs, cf = r.prior_start, r.prior_finish, r.current_start, r.current_finish
    if ps is None or pf is None or cs is None or cf is None:
        return tuple(out)
    start, finish = r.start_delta_days or 0, r.finish_delta_days or 0
    if r.prior_milestone and r.current_milestone:
        if finish:
            out.append(_moved("moved", finish, pf, cf))
    else:
        if start:
            out.append(_moved("start", start, ps, cs))
        if finish:
            out.append(_moved("finish", finish, pf, cf))
    return tuple(out)


def change_log(doc: CompareDoc) -> tuple[ChangeEntry, ...]:
    """The CHANGE LOG: one :class:`ChangeEntry` per compared row that is not plainly unchanged —
    the row's Unique ID, its swimlane and name as the CURRENT list has them, and what changed
    (:func:`row_changes`). In the rows' own order (the current sheet's, then the rows only the
    prior list has), so it is the complete record the summary strip draws from: a row the strip
    has no room for is still here, and in the Excel export's "Change log" table.

    It is the complete record of the comparison it is GIVEN. Every surface that shows or exports
    "the change log" hands it the comparison of the WHOLE lists — never a date window's part
    (:func:`window_compare`): a window narrows the slide and its counts, not the record (the
    review of 2026-12-01 found the log of a windowed page one entry short under a sentence that
    called it complete). :func:`change_log_scope` says how many entries a window keeps off the
    slide."""
    out: list[ChangeEntry] = []
    for r in doc.rows:
        changes = row_changes(r)
        if not changes:
            continue
        out.append(
            ChangeEntry(
                r.uid,
                r.lane,
                r.name,
                r.status,
                changes,
                r.prior_name,
                r.prior_lane,
                r.start_delta_days,
                r.finish_delta_days,
                r.prior_row,
                r.current_row,
                r.in_prior,
                r.in_current,
            )
        )
    return tuple(out)


def change_log_scope(full: CompareDoc, view: CompareDoc) -> str:
    """What the change log holds that a date window's slide does not, as one sentence — ``""``
    when there is nothing to reconcile (no window, or no changed item outside it). ``full`` is
    the comparison of the whole lists, ``view`` the window's part of it (:func:`window_compare`:
    its rows are ``full``'s own). The log is ``full``'s; the slide, the compared rows and the
    per-swimlane counts are ``view``'s — so a windowed page whose takeaway says "1 slipped" over
    a log of two slips says, here, why."""
    total = len(change_log(full))
    off = total - len(change_log(view))
    if off <= 0:
        return ""
    return (
        f"The date window does not narrow the change log: of its {total} "
        f"entr{'y' if total == 1 else 'ies'}, {off} {'is' if off == 1 else 'are'} for "
        f"{'an item' if off == 1 else 'items'} the window leaves off the slide."
    )


def compare_json(doc: CompareDoc) -> dict[str, Any]:
    """The comparison as plain data (dates ISO; each driving slack a float as its Excel cell
    holds it, :func:`slack_cell`) — for the page's non-executable JSON block."""
    out = asdict(replace(doc, prior_schedule=None, current_schedule=None))
    del out["prior_schedule"], out["current_schedule"]  # held, never written (LODESTAR 2.7)
    for row in out["rows"]:
        for k in ("prior_start", "prior_finish", "current_start", "current_finish"):
            row[k] = row[k].isoformat() if row[k] else None
        for k in ("prior_slack_days", "current_slack_days", "slack_change_days"):
            row[k] = slack_cell(row[k])
        for k in ("prior_pieces", "current_pieces"):  # only on a split task's row
            pieces = [[a.isoformat(), b.isoformat()] for a, b in row.pop(k)]
            if pieces:
                row[k] = pieces
    return out


# ── layout ────────────────────────────────────────────────────────────────────────────────────

#: The per-swimlane summary column at the right of the slide; the timeline gives up this width.
SUMMARY_W = 118.0
SUMMARY_GAP = 5.0
X1 = 944.0 - SUMMARY_W - SUMMARY_GAP  # the chart area's right edge on the compare slide
SUMMARY_X0, SUMMARY_X1 = X1 + SUMMARY_GAP, 944.0
#: The slip / pull-in arrow: drawn just above the bar, this tall, with this head, its line this
#: thick (every painter's stroke). On a row too small to hold it there the layout lowers it onto
#: its own bar and shortens the head (``arrow_head``), so it never reaches the label of the row
#: above (ADR-0545).
ARROW_LIFT, ARROW_HEAD, MOVE_W = 1.1, 1.8, 0.9


def arrow_fit(row_h: float, bar_h: float, label_pt: float) -> tuple[float, float]:
    """``(head, lift)`` of a move's connector on rows ``row_h`` apart: its head's length and how
    far above its row's centre line it runs. It stays inside its own row — just above the bar
    where the row holds that, else lowered onto the bar under a shorter head. The rows are
    PACKED at one height and may be drawn further apart; a connector that clears a label on the
    packed rows clears it on the drawn ones (pinned over the grid of sizes — the lift itself can
    drop by half a head only where the row's reach is at its floor, and there nothing clears)."""
    head = min(ARROW_HEAD, max(MOVE_W, row_h * 0.3))
    lift = min(bar_h / 2 + ARROW_LIFT, row_reach(row_h, label_pt) - max(head, MOVE_W) / 2)
    return head, lift


#: A "NEW" / "REMOVED" tag sits after the label, on its own filled box — set in a monospace face
#: (:data:`MONO_CHAR_W`) tracked this much per glyph (``lodestar_studio.css``'s ``.lss-badge``).
BADGE_PAD, BADGE_TRACK = 1.6, 0.4
DELTA_UNIT = "cal d"
#: The summary strip's sizes: 6 pt down to this minimum (ADR-0544; :func:`_summary_box`).
#: ``SUMMARY_FLOOR`` is the ADR-0524 floor the strip stayed above before a monospace face
#: needed the room — kept as the name tests and notes still measure against.
SUMMARY_FLOOR, SUMMARY_MIN = 3.6, 3.2
SUMMARY_PITCH = 1.25
#: Column D's check (ADR-0524): a disc this fraction of the label size in radius, drawn BESIDE the
#: current shape on its label's side — never on the bar, where a --muted disc on an opaque lane
#: fill measured 1.04-1.94:1 — with this gap before the label text.
DONE_F, DONE_GAP = 0.55, 1.5
#: FLAG F1 (ADR-0545, D3): the per-item variance run — ``+30 cal d`` after a slipped item's
#: label — is OFF the labels. The operator asked for both dates on every task and the variance
#: in the CHANGE SUMMARY, where :func:`_summary_box` now writes it line by line (and the Excel
#: export's "Change log" table carries all of it). ``True`` puts the run back on the labels.
LABEL_VARIANCE = False
#: The legend's words for the two move arrows, by :data:`LABEL_VARIANCE`: with the variance run
#: on the labels the legend showed its form (``+N cal d``); without it, what the arrow means.
SLIP_LEGEND = {False: "Slipped (arrow to the later finish)", True: "Slipped \u2192 +N cal d"}
PULL_LEGEND = {
    False: "Pulled in (arrow to the earlier finish)",
    True: "Pulled in \u2190 \u2212N cal d",
}


def tag_width(badge: str, pt: float) -> float:
    """The width of a NEW / REMOVED / DUPLICATE NAME tag's box at ``pt``: its word in whichever
    of the painters' faces sets it WIDER — LODESTAR's tracked monospace, or the bold face the
    two exporters and the Polaris² page centre in the box (Helvetica-Bold's widths; "the larger
    wins", ADR-0545) — plus the pad either side. Sized for the monospace face alone a 14-pt NEW
    tag was 3 pt narrower than the word the PDF set in it: 273 tags of the seeded population
    were held to their boxes only by the PDF's squeeze (painter stage)."""
    mono = text_w(badge, pt, MONO_CHAR_W) + len(badge) * BADGE_TRACK
    return max(mono, om.text_width(badge, pt, om.HELVETICA_BOLD)) + 2 * BADGE_PAD


def delta_text(days: int) -> str:
    """``+30 cal d`` / ``-15 cal d`` — the sign always written, the unit always named (the minus
    is a real minus sign, U+2212, which the slide's Calibri carries)."""
    sign = "+" if days > 0 else "\u2212"
    return f"{sign}{abs(days)} {DELTA_UNIT}"


@dataclass(frozen=True)
class PlacedCompare:
    """One row on the compare slide. The CURRENT shape is solid at ``x0..x1``; the PRIOR shape is
    a ghost at ``ghost_x0..ghost_x1``; a moved finish draws an arrow ``arrow_x0 -> arrow_x1``.
    Any of the three is ``None`` when that side has nothing (a NEW row has no ghost, a REMOVED
    row no solid shape) or nothing moved (an UNCHANGED row has no ghost and no arrow — it is
    drawn ONCE, ADR-0524). ``done`` is column D's check, a disc of radius ``done_r`` centred at
    ``done_x`` beside the current shape. Never computed by a painter."""

    name: str
    lane: int
    row: int
    status: str
    milestone: bool
    x0: float | None
    x1: float | None
    ghost_milestone: bool | None
    ghost_x0: float | None
    ghost_x1: float | None
    arrow_x0: float | None
    arrow_x1: float | None
    arrow_y: float
    y: float
    label: str
    delta: str
    badge: str
    label_x: float
    label_anchor: str
    label_w: float
    badge_x: float
    badge_w: float
    inside: bool
    prior_start: str | None
    prior_finish: str | None
    current_start: str | None
    current_finish: str | None
    start_delta_days: int | None
    finish_delta_days: int | None
    done: bool
    done_x: float | None
    done_r: float
    #: the current item's link key (``""``: no current side to link)
    key: str = ""
    #: each diamond's own size — the slide's, clamped to the chart's edges (ADR-0540 review
    #: F1) and to its own row (ADR-0545); ``0`` for a bar or no such side
    ms: float = 0.0
    ghost_ms: float = 0.0
    #: ``"risk"`` for a row of the risk register (``status`` is :data:`RISK` too): a single
    #: moment drawn as a triangle in the colour of ``prob``, its ``impact`` text in ``delta``
    #: (ADR-0544; the Timeline's :class:`~.onepager.Placed` carries the same three fields)
    kind: str = "item"
    prob: str = ""
    impact: str = ""
    #: ADR-0545 — a label on ROWS OF ITS OWN directly under its shapes (it fits neither side
    #: of them nor inside the current bar): ``lines`` are then drawn INSTEAD of ``label``,
    #: start-anchored at ``label_x``, line ``j`` centred on ``label_y + j * 1.2 * label_pt``, the
    #: ``delta`` / ``impact`` run after the LAST line; the tag (``badge``) stays on the shape's
    #: row at ``y``. Empty for every other label — one run centred on ``label_y``, the row's
    #: own ``y``. Exactly as :class:`~.onepager.Placed` (the first line just under the ink of
    #: the shape's row: :func:`~.onepager.label_drop`).
    lines: list[str] = field(default_factory=list)
    label_y: float | None = None
    #: the row's Unique ID, and what a pair matched by it was called and where it sat in the
    #: prior list (``CompareRow.uid`` / ``prior_name`` / ``prior_lane``) — for a deck's alt-text
    #: record; ``""`` each when there is none
    uid: str = ""
    prior_name: str = ""
    prior_lane: str = ""
    #: LODESTAR 2.4 (:data:`~.onepager.DATE_RUNS`, :data:`~.onepager.ADDED_2_4`) — the two DATE
    #: RUNS of the row's CURRENT bar, exactly as :class:`~.onepager.Placed` carries them: the
    #: current start date at the bar's left end, the current finish date at its right end, each
    #: beside the bar or inside it, never beside or across the PRIOR ghost or the move's
    #: connector; ``label`` is then the name alone, and the ``delta`` run and the tag follow it.
    #: A REMOVED row's only shape is its ghost: its (prior) dates stand beside that. The
    #: defaults draw nothing — a milestone, a risk, and a bar with no place for a date (drawn as
    #: 2.2 drew it: ``label`` carries both dates).
    start_label: str = ""
    start_x: float | None = None
    start_anchor: str = ""
    start_inside: bool = False
    finish_label: str = ""
    finish_x: float | None = None
    finish_anchor: str = ""
    finish_inside: bool = False
    start_w: float = 0.0
    finish_w: float = 0.0
    #: LODESTAR 2.5 (:data:`~.onepager.ADDED_2_5_ITEMS`), as :class:`~.onepager.Placed` carries
    #: them, for the CURRENT bar only (a ghost is never shaded): ``progress`` / ``progress_x`` the
    #: shaded finished part (``None``: none drawn); ``slack`` the row's driving-slack run
    #: (:func:`slack_run`; ``""`` none — it follows the label after ``delta``, in the run's face);
    #: ``done_part`` the share of the current bar :func:`~.onepager.shade_part` gave, whether or
    #: not a window hides it (``None``: a milestone, a risk, a row with no current bar, none).
    progress: float | None = None
    progress_x: float | None = None
    slack: str = ""
    done_part: float | None = None
    #: LODESTAR 2.9 (:data:`~.onepager.ADDED_2_9_ITEMS`), as :class:`~.onepager.Placed` carries
    #: them, for the CURRENT bar; and ``ghost_pieces`` (:data:`~.onepager.ADDED_2_9_GHOST`), the
    #: PRIOR ghost's pieces, each an outline like the ghost's own, with nothing over its stops:
    #: ``None`` for a ghost that shows no stop (one outline, ``ghost_x0`` .. ``ghost_x1``), EMPTY
    #: where a date window lies wholly inside one (no outline). ``ghost_worked`` is its pieces'
    #: own dates, as ``worked`` is the current bar's.
    pieces: list[Run] | None = None
    dots: list[Run] = field(default_factory=list)
    shaded: list[Run] = field(default_factory=list)
    mark: Run | None = None
    worked: list[tuple[str, str]] = field(default_factory=list)
    ghost_pieces: list[Run] | None = None
    ghost_worked: list[tuple[str, str]] = field(default_factory=list)
    #: LODESTAR 2.10 (:data:`~.onepager.ADDED_2_10_ITEMS`): the CURRENT file's % complete, as
    #: ``label`` writes it after the name; ``""``: none (:func:`current_number`)
    percent_label: str = ""


@dataclass(frozen=True)
class SummaryBox:
    lane: int
    x0: float
    x1: float
    y0: float
    y1: float
    lines: list[str]
    pt: float


@dataclass(frozen=True)
class CompareLayout:
    """Everything either painter needs, in slide points (the ADR-0446 frame plus a summary
    column, a ghost per prior position and an arrow per moved finish)."""

    w: float
    h: float
    title: str
    subtitle: str
    title_y: float
    sub_y: float
    x0: float
    x1: float
    year_y0: float
    year_y1: float
    mon_y1: float
    lanes_y0: float
    lanes_y1: float
    lane_col_x0: float
    lane_col_x1: float
    summary_x0: float
    summary_x1: float
    t0: str
    t1: str
    row_h: float
    bar_h: float
    ms: float
    label_pt: float
    month_pt: float
    arrow_head: float
    lanes: list[Lane]
    items: list[PlacedCompare]
    summaries: list[SummaryBox]
    months: list[Tick]
    years: list[Band]
    today_iso: str
    today_x: float | None
    today_label: str
    today_label_x: float
    today_label_y: float
    today_label_anchor: str
    today_note: str
    legend: list[LegendEntry]
    legend_y0: float
    legend_pt: float
    prior_source: str
    current_source: str
    notes: list[str]
    #: the operator's logic links as drawn between CURRENT positions (ADR-0539), every one not
    #: drawn named in ``link_notes``, and the status column the legend's check names
    links: list[PlacedLink] = field(default_factory=list)
    link_notes: list[str] = field(default_factory=list)
    status_label: str = ""
    #: ADR-0545 — as :class:`~.onepager.Layout`: the title and subtitle as fitted (size and
    #: lines), the y-spans where the data-date line is broken, and the rows left off at capacity
    title_pt: float = TITLE_PT
    title_lines: list[str] = field(default_factory=list)
    sub_pt: float = SUB_PT
    subtitle_lines: list[str] = field(default_factory=list)
    today_gaps: list[tuple[float, float]] = field(default_factory=list)
    left_off: list[str] = field(default_factory=list)
    #: the sentence saying the legend left out the swimlane colour chips so that more rows fit
    #: (:func:`~.onepager.legend_chips_note`) — also among ``notes``; ``""`` when it has them
    legend_note: str = ""
    #: LODESTAR 2.4 — as :class:`~.onepager.Layout`: whether the slide was laid out with its
    #: dates at the bar (:data:`~.onepager.DATE_RUNS`, :data:`~.onepager.ADDED_2_4_SLIDE`)
    date_runs: bool = False
    #: LODESTAR 2.9 — as :class:`~.onepager.Layout`: the lines between the swimlanes
    #: (:func:`~.onepager.lane_dividers`), here drawn on to ``summary_x1``
    dividers: list[tuple[int, float]] = field(default_factory=list)
    #: LODESTAR 2.10 — as :class:`~.onepager.Layout`: the chosen timeline rows
    #: (:func:`~.onepager_tiers.timescaled`); empty: nothing chosen
    tiers: list[Tier] = field(default_factory=list)


def _first_of_month(d: dt.date) -> dt.date:
    return d.replace(day=1)


def _next_month(d: dt.date) -> dt.date:
    return dt.date(d.year + 1, 1, 1) if d.month == 12 else dt.date(d.year, d.month + 1, 1)


def _shown_dates(r: CompareRow) -> tuple[dt.date | None, dt.date | None]:
    """``(start, finish)`` as a row's label states them: the CURRENT dates — the PRIOR ones for
    a row with no current side (REMOVED, a duplicate name's prior copy) — a milestone's being
    its finish alone (:func:`~.onepager.when_drawn`)."""
    start, finish, milestone = r.current_start, r.current_finish, r.current_milestone
    if finish is None:
        start, finish, milestone = r.prior_start, r.prior_finish, r.prior_milestone
    if start is not None and finish is not None:
        start, finish = when_drawn(start, finish, milestone)
    return start or finish, finish


def _label_for(r: CompareRow, name: str) -> tuple[str, str, str]:
    """``(label, delta text, badge)`` — ``name`` (the row's, with its % complete where it has one:
    :func:`current_number`) and the CURRENT dates, both of them for an
    activity (the prior's for a removed row; :func:`~.onepager.slide_label`), and a NEW /
    REMOVED / DUPLICATE tag. The delta text — the signed calendar-day move of a moved finish, a
    start-only move spelled out — is BLANK unless :data:`LABEL_VARIANCE`: the variance is written
    in the CHANGE SUMMARY (ADR-0545, D3). (A bar that draws its two dates at its own ends —
    :func:`~.onepager.place_runs` — is labelled with its name alone: the pack asks
    :func:`~.onepager.slide_label` for that.)"""
    start, finish = _shown_dates(r)
    label = slide_label(name, start or finish, finish) if finish else name
    delta = ""
    badge = ""
    if r.status in (SLIPPED, PULLED_IN) and r.finish_delta_days:
        delta = delta_text(r.finish_delta_days)
    elif r.status == START_MOVED and r.start_delta_days:
        delta = f"start {delta_text(r.start_delta_days)}"
    elif r.status == ADDED:
        badge = "NEW"
    elif r.status == REMOVED:
        badge = "REMOVED"
    elif r.status == AMBIGUOUS:
        badge = "DUPLICATE NAME"
    return label, delta if LABEL_VARIANCE else "", badge


def _row_when(r: CompareRow) -> str:
    """``prior 3/1/27 to 4/1/27, current 4/15/27`` — the dates a row carries, by side (a
    milestone's its finish: :func:`~.onepager.when_drawn`)."""
    parts = []
    for side, a, b, ms in (
        ("prior", r.prior_start, r.prior_finish, r.prior_milestone),
        ("current", r.current_start, r.current_finish, r.current_milestone),
    ):
        if a is not None and b is not None:
            s, f = when_drawn(a, b, ms)
            parts.append(f"{side} {mdy(f) if s == f else f'{mdy(s)} to {mdy(f)}'}")
    return ", ".join(parts)


@dataclass(frozen=True)
class _Packed:
    """One row's packed placement, before the lane's y is known."""

    r: CompareRow
    row: int
    cur: tuple[float, float] | None
    ghost: tuple[float, float] | None
    spot: LabelSpot
    label: str
    delta: str
    badge: str
    bw: float
    done_r: float
    split: SplitBar | None = None
    was: SplitBar | None = None


@dataclass(frozen=True)
class _Scene:
    """One prefix of the comparison, ready to lay out (as the Timeline's)."""

    rows: list[CompareRow]
    risks: list[RiskLike]
    risk_of: dict[str, RiskLike]
    seq: list[CompareRow]
    lane_names: list[str]
    merged: dict[int, list[str]]
    by_lane: dict[int, list[int]]
    notes: list[str]
    head: list[tuple[str, str, int]]
    chips: list[tuple[str, str, int]]
    legend_pt: float
    legend_y0: float
    avail: float
    pack: Callable[[Sequence[int], float, float, float], tuple[list[_Packed], int]]
    rows_at: RowsAt
    #: the deck's explicit selection (``None``: the old seam's "first k"), and each lane
    #: position's DECK swimlane (its first-seen index over the whole comparison)
    pick: _Pick | None = None
    index: list[int] = field(default_factory=list)
    #: each lane position's COLOUR (LODESTAR 2.8, item 11), as the Timeline's
    colours: list[int] = field(default_factory=list)
    #: each lane position's BACKGROUND (LODESTAR 2.8.1), as the Timeline's
    grounds: list[str] = field(default_factory=list)


def current_part(r: CompareRow, schedule: bool) -> float | None:
    """The share of ``r``'s CURRENT bar the slide shades (:func:`~.onepager.shade_part`), or
    ``None``: a row with no current side, a current milestone, none. ``schedule``: the CURRENT
    list is a schedule (its items carry the file's shape — ``CompareDoc.current_derived``)."""
    if r.current_start is None or r.current_finish is None:
        return None
    return shade_part(bool(r.current_milestone), r.current_percent, r.current_done_part, schedule)


def current_shade(r: CompareRow, window: Window | None, schedule: bool) -> float | None:
    """The CURRENT bar's shaded share when the slide shows any of it
    (:func:`~.onepager.shade_shows`, in DAYS, on the current dates), else ``None`` — the ONE
    computation the legend (in ``scene``) and the span (in ``draw``) share."""
    part = current_part(r, schedule)
    if part is None or r.current_start is None or r.current_finish is None:
        return None
    start, finish = when_drawn(r.current_start, r.current_finish, r.current_milestone)
    return part if shade_shows(start, finish, part, window, r.current_pieces) else None


def current_number(r: CompareRow, window: Window | None, schedule: bool) -> str:
    """The % complete ``r``'s name is written with (:func:`~.onepager.percent_text`; LODESTAR 2.10,
    R-A195-22): its CURRENT bar's, so ``""`` where the slide draws none — a REMOVED row, a
    duplicate name's prior copy, a current bar wholly outside the date window, whose prior outline
    would seem to have it — and for a current milestone and a CURRENT Excel list."""
    if r.current_start is None or r.current_finish is None:
        return ""
    if window is not None and not overlaps(r.current_start, r.current_finish, window):
        return ""
    return percent_text(bool(r.current_milestone), r.current_percent, schedule)


def slack_run(r: CompareRow, doc: CompareDoc) -> str:
    """The row's DRIVING-SLACK run on the slide (CONTRACT G34, G38), ``""`` for none: only
    between two schedules, with CURRENT's target set and "show driving slack" on, on a row with a
    current side that carries a slack and is not a risk. The target's own row reads
    ``DS v (target)``; with "show the change" on and both sides' values and the change known,
    ``DS v (was p, ±c)``; otherwise ``DS v`` (an ADDED row, a prior refusal or off the prior's
    trace, two day lengths — no "was" in another day length is set beside it). A negative value
    is written with U+2212 (:func:`~.schedule_slack.format_value_days`)."""
    p, c = doc.prior_slack, doc.current_slack
    if p is None or c is None or c.target is None or not c.show_slack:
        return ""
    if r.status == RISK or r.current_finish is None or r.current_slack_days is None:
        return ""
    v = format_value_days(r.current_slack_days)
    if r.uid == str(c.target):
        return f"DS {v} (target)"
    if c.show_change and r.prior_slack_days is not None and r.slack_change_days is not None:
        was = format_value_days(r.prior_slack_days)
        return f"DS {v} (was {was}, {format_signed_days(r.slack_change_days)})"
    return f"DS {v}"


def slack_legend(doc: CompareDoc, x_right: float) -> str:
    """The legend's words for the slack run: ``DS: driving slack to <name> (working days)`` while
    CURRENT's target is a DRAWN row (its ``target_name`` non-empty — an undrawn target's name never
    leaves, G49) and the entry fits one legend row at the smallest normal size; otherwise
    ``DS: driving slack to Unique ID <n> (working days)`` — nothing cut. ``""`` with no target."""
    c = doc.current_slack
    if c is None or c.target is None:
        return ""
    entry = f"DS: driving slack to {c.target_name} (working days)"
    if c.target_name and 22 + label_width(entry, 1.0) * LEGEND_SIZES[-1] <= x_right - LEGEND_X0:
        return entry
    return f"DS: driving slack to Unique ID {c.target} (working days)"


def build_compare_layout(
    doc: CompareDoc,
    today: dt.date,
    title: str,
    subtitle: str = "",
    window: Window | None = None,
    links: Sequence[Link] = (),
    absent: Mapping[str, str] | None = None,
    risks: Sequence[RiskLike] = (),
    risk_impacts: Mapping[str, str] | None = None,
    full: CompareDoc | None = None,
    lane_colours: Mapping[str, int] | None = None,
    lane_grounds: Mapping[str, str] | None = None,
    pushed: Mapping[str, tuple[str, str]] | None = None,
    show_percent: bool = True,
) -> CompareLayout:
    """Place every compared row on the slide. Raises ``ValueError`` with nothing to place.

    ``full`` is the comparison of the WHOLE lists when ``doc`` is a date window's part of it
    (``None``: ``doc`` is the whole comparison). Only the change log is read from it — the
    number of entries it holds for each swimlane, which a CHANGE SUMMARY box's ``+N more in the
    change log`` must agree with (the log is never narrowed by a window).

    ``risks`` (ADR-0544) are the register's rows the caller scoped to the window: each is packed
    into its swimlane's rows as a CURRENT-side milestone at its date — a swimlane no compared row
    holds gets a band of its own (named in the notes, with no summary strip) — and drawn as a
    triangle in its probability's colour with ``risk_impacts[key]`` after its label. A risk is
    never a link's end and never counted in a summary.

    With a ``window`` (ADR-0527) the timescale is exactly that window and the caller has already
    scoped the rows to it (:func:`window_compare`): a shape that runs past an edge is cut at it, a
    shape wholly outside is not drawn, and an arrow runs to the edge its move crosses — its label
    and its move keep the true dates, and the notes name every such row.

    The rows FILL the slide and the slide is laid out ONCE: the logic links are routed between
    CURRENT positions by the Timeline's own Console rule (ADR-0543) and never move an item.

    NOTHING leaves the slide and nothing lies on anything else (ADR-0545) — the Timeline's own
    rules and helpers (:func:`~.onepager.build_layout`): whole swimlane names, labels never
    clipped, a fitted title, subtitle and legend, the data-date line broken where it would cross
    a text, and a comparison that does not fit one slide leaving its LAST rows off it by name
    (``left_off``). The CHANGE SUMMARY boxes are NOT recounted over the rows drawn: each states
    its swimlane's counts, worst slip and changes for the comparison given, the rows left off
    included (they are left off in sheet order, so the worst slip can be one of them), and the
    note that counts the rows left off says so (:data:`SUMMARY_COUNTS_ALL`).

    ``pushed`` (LODESTAR 2.8.1, :func:`push_words`) is "Pushed by / Why": what each SLIPPED row's
    own line in its CHANGE SUMMARY box ends with, by Unique ID. ``None`` — the switch is off, or
    the comparison cannot be traced — leaves every box as it was, byte for byte; nothing else on
    the slide reads it.

    ``show_percent`` (LODESTAR 2.10): the analyst's switch of the % complete, as
    :func:`~.onepager.build_layout`'s, of the CURRENT bars (:func:`current_number`)."""
    e = _compare(
        doc,
        today,
        title,
        subtitle,
        window,
        links,
        absent,
        risks,
        risk_impacts,
        full,
        lane_colours,
        lane_grounds,
        pushed,
        show_percent,
    )
    e = one_slide(e)
    # the whole list when the slide holds it; else the legend's swimlane chips give way before
    # a row does; else the last rows are left off, by name — the Timeline's own decision
    return settle_capacity(e.total, e.scene, e.draw)


def _compare(
    doc: CompareDoc,
    today: dt.date,
    title: str,
    subtitle: str = "",
    window: Window | None = None,
    links: Sequence[Link] = (),
    absent: Mapping[str, str] | None = None,
    risks: Sequence[RiskLike] = (),
    risk_impacts: Mapping[str, str] | None = None,
    full: CompareDoc | None = None,
    lane_colours: Mapping[str, int] | None = None,
    lane_grounds: Mapping[str, str] | None = None,
    pushed: Mapping[str, tuple[str, str]] | None = None,
    show_percent: bool = True,
) -> _Engine[_Scene, CompareLayout]:
    """:func:`build_compare_layout`'s comparison made ready to lay out — its ``scene`` and
    ``draw`` (the old seam's two, byte for byte on ``scene(k, …)``) and the DECK's units
    (:func:`build_compare_deck`): a compared row is ONE unit (its ghost, shape, arrow, label and
    slack run), a REMOVED row and a risk units of their swimlane."""
    if not doc.rows and not risks:
        raise ValueError("nothing to lay out")
    if window is not None and not all(row_in_window(r, window) for r in doc.rows):
        raise ValueError("a row lies wholly outside the window")
    if window is not None and any(not window[0] <= r.date <= window[1] for r in risks):
        raise ValueError("a risk lies outside the window")
    all_rows = list(doc.rows)
    all_risks = list(risks)
    total = len(all_rows) + len(all_risks)
    impacts = {f"risk:{k}": v for k, v in (risk_impacts or {}).items()}
    # the timescale is the WHOLE comparison's (a row left off at capacity moves no other) — over
    # each side's dates as drawn: a milestone is its finish (:func:`_row_spans`)
    dates = [
        *(d for r in all_rows for span in _row_spans(r) for d in span),
        *(r.date for r in all_risks),
    ]
    lo, hi = min(dates), max(dates)
    t0, t1, today_note = plot_window(lo, hi, today, window)
    days = (t1 - t0).days
    names = {r.key: row_label(r) for r in all_rows if r.key}
    x1 = X1

    def turn_of(r: CompareRow) -> Turn:
        # the tiebreak is sheet-aware: a current row's number and a prior-only row's number come
        # from different sheets and are never compared with each other. A row sorts by the side
        # it is labelled by, as drawn — a milestone by its finish (:func:`_shown_dates`)
        shown_start, shown_finish = _shown_dates(r)
        s, f = shown_start or t0, shown_finish or t0
        if r.current_row is not None:
            return (s, f, 0, r.current_row)
        return (s, f, 1, r.prior_row or 0)

    def x_of(d: dt.date, x0: float) -> float:
        return x0 + (d - t0).days / days * (x1 - x0)

    # the CURRENT list is a schedule: its items carry the file's shape (:func:`current_part`)
    schedule = bool(doc.current_derived)

    def part_of(r: CompareRow) -> float | None:
        return current_part(r, schedule) if show_percent else None

    def shows_part(r: CompareRow) -> bool:
        return show_percent and current_shade(r, window, schedule) is not None

    def number_of(r: CompareRow) -> str:
        return current_number(r, window, schedule) if show_percent else ""

    def slacked(rows: Sequence[CompareRow]) -> bool:
        return any(slack_run(r, doc) for r in rows)

    def shape(
        start: dt.date, finish: dt.date, milestone: bool | None, x0: float
    ) -> tuple[float, float] | None:
        """One side's shape in x: a milestone ``(x, x)`` at its FINISH (whatever its stored
        start: :func:`~.onepager.when_drawn`), a bar at least 3 pt wide — with a window, cut at
        its edges, and ``None`` when that side lies wholly outside it."""
        start, finish = when_drawn(start, finish, milestone)
        xs, xe = x_of(start, x0), x_of(finish, x0)
        if milestone:
            if window is not None and not overlaps(start, finish, window):
                return None
            return (xs, xs)
        xe = max(xe, xs + 3)
        if window is not None:
            if not overlaps(start, finish, window):
                return None
            xs, xe = max(xs, x0), min(xe, x1)
            if xe - xs < 3:  # keep the 3-pt floor INSIDE the chart
                xs, xe = (xs, xs + 3) if xs + 3 <= x1 else (xe - 3, xe)
        return (xs, xe)

    def _arrow(r: CompareRow, x0: float) -> tuple[float, float] | None:
        """The finish's move in x (``None`` when it did not move or a side is missing) —
        with a window, each end held to the chart's edges."""
        if not (r.matched and r.finish_delta_days and r.prior_finish and r.current_finish):
            return None
        a, b = x_of(r.prior_finish, x0), x_of(r.current_finish, x0)
        if window is not None:
            a, b = min(max(a, x0), x1), min(max(b, x0), x1)
        return None if window is not None and abs(b - a) < 0.5 else (a, b)

    def risk_row(r: RiskLike) -> CompareRow:
        # a risk packs as a current-side milestone of its lane: a synthetic row keyed by the
        # register's own key (prefixed, so it can never collide with a compared row's)
        return CompareRow(
            r.lane,
            r.name,
            RISK,
            None,
            None,
            r.date,
            r.date,
            None,
            None,
            None,
            None,
            None,
            True,
            None,
            None,
            f"risk:{r.key}",
        )

    # THE DECK's view of the WHOLE comparison (stage P): its swimlanes first-seen over the rows,
    # then the risks (Compare's own merge key, :func:`lane_key`), each named by its FIRST
    # spelling; its units in that order, inside a swimlane the waterfall's
    # (:func:`~.onepager.waterfall`), decided HERE for the whole swimlane
    whole = [*all_rows, *(risk_row(r) for r in all_risks)]
    deck_of: dict[str, int] = {}
    deck_names: list[str] = []
    deck_merged: dict[int, list[str]] = {}
    for r in whole:
        key = lane_key(r.lane)
        if key not in deck_of:
            deck_of[key] = len(deck_names)
            deck_names.append(r.lane)
        elif r.lane != deck_names[deck_of[key]] and r.lane not in deck_merged.setdefault(
            deck_of[key], []
        ):
            deck_merged[deck_of[key]].append(r.lane)
    compared_all = {lane_key(r.lane) for r in all_rows}
    n_rows = len(all_rows)
    at_row: dict[tuple[int, int], int] = {}
    for n, r in enumerate(all_rows):
        if r.current_row is not None:
            at_row.setdefault((0, r.current_row), n)
        elif r.prior_row is not None:
            at_row.setdefault((1, r.prior_row), n)
    over = over_all([[at_row[up] for up in r.under if up in at_row] for r in whole])
    turns = [turn_of(r) for r in whole]
    members: list[list[int]] = [[] for _ in deck_names]
    for n, r in enumerate(whole):
        members[deck_of[lane_key(r.lane)]].append(n)
    order = [s for lane in members for s in waterfall(lane, turns, over)]
    rank = {s: n for n, s in enumerate(order)}
    units = tuple(
        _Unit(deck_of[lane_key(whole[s].lane)], "item", s, whole[s].key)
        if s < n_rows
        else _Unit(deck_of[lane_key(whole[s].lane)], "risk", s - n_rows, "")
        for s in order
    )
    lane_cache: dict[tuple[tuple[int, ...], float, float, float, int], int] = {}

    def packed(per_row: int) -> Callable[[int | _Pick, bool], _Scene]:
        return lambda k, with_chips: scene(k, with_chips, per_row)

    def scene(k: int | _Pick, with_chips: bool, per_row: int) -> _Scene:
        """The first ``k`` rows — the compared rows, then the risks — ready to lay out;
        ``with_chips`` puts one colour chip per swimlane in the legend
        (:data:`~.onepager.LEGEND_CHIPS_YIELD`), ``per_row`` is the most rows of the comparison
        one row of the slide holds. A DECK's page passes its explicit selection (a
        :class:`~.onepager._Pick`): its swimlanes in deck order under the deck's names (a later
        part's with :data:`~.onepager.CONTINUED`) and colours, a swimlane named only in the risk
        register and a merge judged over the WHOLE comparison and said once, on its first part."""
        pick: _Pick | None = None
        if isinstance(k, _Pick):
            pick = k
            on = [units[u] for u in pick.units]
            places = [u.at for u in on if u.kind == "item"]
            places += [n_rows + u.at for u in on if u.kind == "risk"]
        else:  # the old seam: the first ``k``
            places = list(range(k))
        rows = [all_rows[s] for s in places if s < n_rows]
        risks_in = [all_risks[s - n_rows] for s in places if s >= n_rows]
        notes: list[str] = []
        risk_of: dict[str, RiskLike] = {f"risk:{r.key}": r for r in risks_in}
        seq: list[CompareRow] = [whole[s] for s in places]
        compared_lanes = {lane_key(r.lane) for r in rows}
        lane_of: dict[str, int] = {}
        lane_names: list[str] = []
        merged: dict[int, list[str]] = {}
        index: list[int] = []
        if pick is not None:
            index = sorted({units[u].lane for u in pick.units})
            for li, d in enumerate(index):
                lane_of[lane_key(deck_names[d])] = li
                lane_names.append(deck_names[d] + (CONTINUED if d in pick.continued else ""))
                if deck_merged.get(d):
                    merged[li] = list(deck_merged[d])
                if d in pick.continued:
                    continue
                if lane_key(deck_names[d]) not in compared_all:
                    notes.append(
                        f"swimlane “{deck_names[d]}” is named only in the risk register — drawn "
                        "as a band of its own, holding its risks alone"
                    )
                notes += [
                    f"swimlane “{v}” merged into “{deck_names[d]}” "
                    "(same name, different spacing, case or punctuation)"
                    for v in deck_merged.get(d, [])
                ]
        for r in seq if pick is None else ():
            key = lane_key(r.lane)
            if key not in lane_of:
                lane_of[key] = len(lane_names)
                lane_names.append(r.lane)
                if key not in compared_lanes:
                    notes.append(
                        f"swimlane “{r.lane}” is named only in the risk register — drawn as a "
                        "band of its own, holding its risks alone"
                    )
            elif r.lane != lane_names[lane_of[key]] and r.lane not in merged.setdefault(
                lane_of[key], []
            ):
                merged[lane_of[key]].append(r.lane)
                notes.append(
                    f"swimlane “{r.lane}” merged into “{lane_names[lane_of[key]]}” "
                    "(same name, different spacing, case or punctuation)"
                )
        if pick is None:
            index = list(range(len(lane_names)))
        # each lane's colour: the analyst's choice for its name (item 11), else its index's
        keys = [
            colour_key(deck_names[d]) if pick is not None else colour_key(lane_names[li])
            for li, d in enumerate(index)
        ]
        colours = [
            lane_colour(lane_colours, key, index[li] % LANE_COLORS) for li, key in enumerate(keys)
        ]
        grounds = [lane_ground(lane_grounds, key) for key in keys]
        if window is not None:
            cut = [r for r in rows if any(a < window[0] or b > window[1] for a, b in _row_spans(r))]
            if cut:
                notes.append(
                    f"{len(cut)} {doc.said.row}(s) run past the date window's edge — a shape is "
                    "cut at the edge, one wholly outside is not drawn and its arrow runs to the "
                    "edge; every label and move keeps its true dates: "
                    + "; ".join(f"{r.name} ({r.status})" for r in cut)
                )
        by_lane: dict[int, list[int]] = {}
        for s in sorted(places, key=rank.__getitem__):
            by_lane.setdefault(lane_of[lane_key(whole[s].lane)], []).append(s)
        n_lanes = len(lane_names)
        # the legend first: its rows are part of what the slide must hold (capacity). The
        # encoding leads: a solid shape is the current list (an UNCHANGED item is ONLY that — it
        # has no ghost), a ghost is where a MOVED item was; column D's check only with a column
        probs = {risk_prob(r.prob) for r in risks_in}
        head: list[tuple[str, str, int]] = [
            ("activity", "Current / unchanged (solid)", -1),
            ("ghost", "Prior (ghost)", -1),
            ("slip", SLIP_LEGEND[LABEL_VARIANCE], -1),
            ("pull", PULL_LEGEND[LABEL_VARIANCE], -1),
            ("new", "NEW", -1),
            ("removed", "REMOVED (ghost only)", -1),
            *([("done", complete_legend(doc.status_label), -1)] if doc.completion else []),
            # the CURRENT bars' finished part, decided in DAYS as ``draw`` decides each span
            *([("progress", PROGRESS_LEGEND, -1)] if any(shows_part(r) for r in seq) else []),
            # the % complete after a name: a CURRENT bar's, in view
            *([("percent", PERCENT_LEGEND, -1)] if any(number_of(r) for r in seq) else []),
            *([("slack", slack_legend(doc, SUMMARY_X1), -1)] if slacked(seq) else []),
            # a stop of a CURRENT bar, in view: a prior outline has nothing over its stops
            *(
                [("split", SPLIT_LEGEND, -1)]
                if any(stretches(r.current_pieces, window) for r in seq)
                else []
            ),
            ("today", f"Data date ({mdy(today)})", -1),
            *((f"risk-{p}", RISK_LEGEND[p], -1) for p in RISK_PROBS if p in probs),
        ]
        chips = [("lane", name, colours[li]) for li, name in enumerate(lane_names) if with_chips]
        handed = links if pick is None else pick.links
        reserve = [*head, *([("link", _LINK_LEGEND_MAX, -1)] if handed else []), *chips]
        legend_pt, legend_y0 = legend_zone(reserve, SUMMARY_X1)
        lanes_max = legend_y0 - CAPTION_ZONE
        avail = (lanes_max - LANES_Y0) - n_lanes * 2 * LANE_PAD - (n_lanes - 1) * LANE_GAP

        def pack(
            lane_rows: Sequence[int], label_pt: float, row_h: float, x0: float
        ) -> tuple[list[_Packed], int]:
            """One swimlane's rows, its items taken in the order given: each on the row
            :func:`~.onepager.take_row` finds for its FULL extent — ghost, solid shape, check,
            arrow, label and tag, and a bar's two date runs — under every summary bar of this
            page that sums it; the label goes where
            :func:`~.onepager.place_label` puts it, a bar's dates and name where
            :func:`~.onepager.place_runs` does."""
            out: list[_Packed] = []
            row_end: list[float] = []
            label_rows: set[int] = set()
            held: dict[int, int] = {}
            row_of: dict[int, int] = {}
            g = min(row_h, GLYPH_MAX)
            ms_w, bar_h = g * MS_F, g * BAR_F
            done_r = min(label_pt * DONE_F, row_reach(row_h, label_pt))
            # a label may stand BETWEEN a ghost and its current shape only where the move's
            # connector, which runs through that gap, clears the label and its halo; and INSIDE
            # a bar the connector runs over only where it clears the label there (no halo)
            head, lift = arrow_fit(row_h, bar_h, label_pt)
            shaft_clear = lift - MOVE_W / 2 >= (TEXT_UP + LABEL_HALO) * label_pt
            bar_clear = lift - max(head, MOVE_W) / 2 >= TEXT_UP * label_pt
            # ... and in a STOP of a split bar (R-A193-19) where the halo leaves at least half the
            # connector's line: it runs above the text there, not beside it
            stop_clear = lift >= (TEXT_UP + LABEL_HALO) * label_pt
            for s in lane_rows:
                r = whole[s]
                cur: tuple[float, float] | None = None
                ghost: tuple[float, float] | None = None
                if r.current_start and r.current_finish:
                    cur = shape(r.current_start, r.current_finish, r.current_milestone, x0)
                # an UNCHANGED row is drawn once: its ghost would sit exactly under its bar
                if r.prior_start and r.prior_finish and r.status != UNCHANGED:
                    ghost = shape(r.prior_start, r.prior_finish, r.prior_milestone, x0)
                half = diamond_reserve(ms_w, row_h, label_pt)
                ext = [
                    (
                        sh[0] - (half if sh[0] == sh[1] else 0),
                        sh[1] + (half if sh[0] == sh[1] else 0),
                    )
                    for sh in (cur, ghost)
                    if sh is not None
                ]
                # the label states the CURRENT dates: it is placed by the current shape (``own``)
                # and never beside the ghost — at most in the free span BETWEEN the two (``gap``)
                own = ext[0] if cur is not None else None
                gap: tuple[float, float] | None = None
                if cur is not None and ghost is not None:
                    was = ext[1]
                    if was[1] < ext[0][0]:
                        gap = (was[1], ext[0][0])
                    elif was[0] > ext[0][1]:
                        gap = (ext[0][1], was[0])
                # a windowed arrow's cut end (its shape outside the window) is part of the extent
                arrow_ends = _arrow(r, x0)
                if window is not None and arrow_ends is not None:
                    ext.append((min(arrow_ends), max(arrow_ends)))
                    if cur is None:
                        # the CURRENT side lies beyond the window's edge: the connector's cut end
                        # stands for it — the label goes there, not beside the ghost it left
                        own = (arrow_ends[1], arrow_ends[1])
                        if ghost is not None and ext[0][1] < own[0]:
                            gap = (ext[0][1], own[0])
                        elif ghost is not None and ext[0][0] > own[1]:
                            gap = (own[1], ext[0][0])
                shaft: tuple[float, float] | None = None
                if arrow_ends is not None:
                    if not shaft_clear:
                        gap = None  # the connector runs through the gap, too low for a label
                    if not bar_clear:
                        shaft = (min(arrow_ends), max(arrow_ends))
                left = min(e[0] for e in ext)
                right = max(e[1] for e in ext)
                # each side in its own pieces; a text in a stop of the current bar keeps clear of
                # what the ghost draws there, and of a connector too low for it
                split = was_split = None
                if cur is not None and cur[0] != cur[1]:
                    split = split_x(r.current_pieces, cur, lambda d: x_of(d, x0), window)
                if ghost is not None and ghost[0] != ghost[1]:
                    was_split = split_x(r.prior_pieces, ghost, lambda d: x_of(d, x0), window)
                on_split: SplitRow | None = None
                if split is not None:
                    seen = [] if ghost is None else [ext[1]]
                    on_split = SplitRow(
                        split,
                        label_pt,
                        tuple(seen if was_split is None else was_split.pieces),
                        shaft,
                        None
                        if stop_clear or arrow_ends is None
                        else (min(arrow_ends), max(arrow_ends)),
                    )
                risk = risk_of.get(r.key)
                named, tied = with_percent(r.name, number_of(r))
                if risk is not None:
                    label, delta, badge = risk_label(risk), impacts.get(r.key, ""), ""
                else:
                    label, delta, badge = _label_for(r, named)
                # the run after the label — the delta, then the driving-slack run — and the tag
                # are set in a monospace face on the page (ADR-0544); the label is sized glyph by
                # glyph (ADR-0545)
                run = " ".join(
                    x for x in (delta, "" if risk is not None else slack_run(r, doc)) if x
                )
                extra_w = text_w(f" {run}", label_pt, MONO_CHAR_W) if run else 0.0
                if risk is not None and extra_w > (x1 - x0) / 2:
                    label, delta, extra_w = f"{label} {delta}", "", 0.0  # no row ends with it
                bw = tag_width(badge, label_pt) if badge else 0.0
                done = bool(r.current_complete) and cur is not None
                bar = cur if cur is not None and cur[0] != cur[1] else None
                # a row with NO prior side has always carried its label inside its bar when it
                # fits (never a complete one — its check sits beside the bar); with a date
                # window, a row whose ghost and arrow are both off the slide too. Every OTHER
                # bar takes it inside only when neither side of the row has the room
                no_other = r.prior_start is None or (
                    window is not None and ghost is None and arrow_ends is None
                )
                check_r = done_r if done else 0.0
                inside_first = bar is not None and no_other and not done and bar_h >= label_pt
                # DATES AT THE BAR (DATE_RUNS): the CURRENT bar's two dates stand at its two
                # ends and the label is the name alone — the delta run and the tag still follow
                # the name. A row with NO current side (REMOVED, a duplicate name's prior copy)
                # has one shape, its ghost: its dates, the prior ones its label states, stand
                # beside that (nothing is set inside an outline)
                at, solid = bar, True
                if at is None and r.current_finish is None and ghost is not None:
                    at, solid = (ghost, False) if ghost[0] != ghost[1] else (None, True)
                starts, ends = _shown_dates(r)
                spot: LabelSpot | None = None
                mid_task = at is bar and opens_on_resumed_work(r.current_pieces, window)
                if at is not None and starts is not None and ends is not None and not mid_task:
                    name = slide_label(named, starts, ends, runs=True)
                    spot = place_runs(
                        name,
                        mdy(starts),
                        mdy(ends),
                        at,
                        (x0, x1),
                        label_pt,
                        solid=solid,
                        left=left,
                        right=right,
                        extra_w=extra_w,
                        tag_w=bw,
                        done_r=check_r,
                        inside_first=inside_first,
                        gap=gap,
                        shaft=shaft,
                        split=on_split,
                        tied=tied,
                    )
                    if spot is not None:
                        label = name
                # ... every other row ONE label, as 2.2 drew it: a milestone, a risk, a bar
                # with no place for a date, a row whose current side is beyond a date window's
                # edge — and every bar with the switch off. A BAR whose dates have no place
                # keeps that label beside it, never inside it (the operator's ruling 5)
                if spot is None:
                    spot = place_label(
                        label,
                        left,
                        right,
                        bar if on_split is None else None,
                        (x0, x1),
                        label_pt,
                        extra_w=extra_w,
                        tag_w=bw,
                        done_r=check_r,
                        inside_first=inside_first,
                        own=own,
                        gap=gap,
                        shaft=shaft,
                        # a REMOVED row's label stands under an outline, never under a stop
                        # before the first: nothing is drawn there
                        under=was_split.pieces[0][0]
                        if cur is None and own is None and was_split and was_split.pieces
                        else None,
                        inside=not (date_runs_on() and bar is not None),
                        tied=tied,
                    )
                    if on_split is not None:
                        spot = on_split.settle(
                            spot,
                            label,
                            left,
                            right,
                            (left, right) if own is None else own,
                            (x0, x1),
                            extra_w=extra_w,
                            tag_w=bw,
                            done_r=check_r,
                            gap=gap,
                            pieces=not date_runs_on(),
                        )
                floor = max((row_of[p] + 1 for p in over[s] if p in row_of), default=0)
                row = take_row(row_end, label_rows, spot, label_pt, row_h, held, per_row, floor)
                row_of[s] = row
                out.append(
                    _Packed(
                        r, row, cur, ghost, spot, label, delta, badge, bw, done_r, split, was_split
                    )
                )
            return out, len(row_end)

        cache: dict[tuple[float, float, float], dict[int, int]] = {}
        # each swimlane part's rows kept across the trials (the same items pack the same rows at
        # the same sizes, whatever else the page holds)
        parts = {li: tuple(by_lane[li]) for li in range(n_lanes)}

        def rows_at(gutter: float, label_pt: float, row_h: float) -> dict[int, int]:
            at = (gutter, label_pt, row_h)
            if at not in cache:
                got: dict[int, int] = {}
                for li, items in parts.items():
                    part = (items, gutter, label_pt, row_h, per_row)
                    if part not in lane_cache:
                        lane_cache[part] = pack(items, label_pt, row_h, gutter + CHART_GAP)[1]
                    got[li] = lane_cache[part]
                cache[at] = got
            return cache[at]

        return _Scene(
            rows,
            risks_in,
            risk_of,
            seq,
            lane_names,
            merged,
            by_lane,
            notes,
            head,
            chips,
            legend_pt,
            legend_y0,
            avail,
            pack,
            rows_at,
            pick,
            index,
            colours,
            grounds,
        )

    def draw(sc: _Scene, frame: Frame, chips_saved: int) -> CompareLayout:
        row_h, label_pt, x0 = frame.row_h, frame.label_pt, frame.gutter + CHART_GAP
        legend_note = legend_chips_note(chips_saved, doc.said) if chips_saved else ""
        glyph = min(frame.glyph_h, GLYPH_MAX)
        bar_h, ms_w = glyph * BAR_F, glyph * MS_F
        # a diamond is drawn no larger than it was PACKED (the size the rows were packed at)
        reach = row_reach(frame.glyph_h, label_pt)
        # a label on rows of its own stands just under the ink of its shape's row — the solid
        # shapes, the ghosts, the checks and the NEW / REMOVED tags, which stay on that row
        ms_most = diamond_reserve(ms_w, frame.glyph_h, label_pt)
        ink = row_ink(bar_h, ms_most, min(label_pt * DONE_F, reach), label_pt, tags=True)
        drop = label_drop(row_h, ink, label_pt)
        # the move arrow stays inside its own row: on a small row a shorter head, set lower
        head_len, lift = arrow_fit(row_h, bar_h, label_pt)
        n_lanes = len(sc.lane_names)
        pick = sc.pick
        # on a deck's page nothing is "left off": a row not on it is on another page
        late = all_rows[len(sc.rows) :] if pick is None else []
        gone = [
            *(f"{r.lane} · {r.name} — {r.status} ({_row_when(r)})" for r in late),
            *(
                f"risk: {r.lane} · {r.name} ({mdy(r.date)}, row {r.row})"
                for r in (all_risks[len(sc.risks) :] if pick is None else [])
            ),
        ]
        rows_total = sum(frame.rows.values())
        size = size_notes(
            len(gone), row_h, label_pt, len(sc.seq), rows_total, n_lanes, "comparison", doc.said
        )
        if late and size:
            # said WITH the omission (the left-off notice's own sentence, the workbook's Notes),
            # never filed under "Read with an assumption"
            counts = SUMMARY_COUNTS_ALL_TASKS if doc.said.schedule else SUMMARY_COUNTS_ALL
            size = [f"{size[0]} {counts}", *size[1:]]
        notes = [
            *(pick.lead if pick is not None else ()),
            *sc.notes,
            *size,
            *left_off_note(gone, doc.said),
            *([legend_note] if legend_note else []),
        ]
        # a slack run drawn while the two files count a day differently: the sentence that says
        # why no change is set beside it goes with the slide (the page shows it beside the slide)
        day_note = slack_day_note(doc) if slacked(sc.seq) else ""
        if day_note:
            notes.append(day_note)
        # the CHANGE SUMMARY is the SWIMLANE's, for the comparison the slide was given: its
        # counts, its worst slip and its change lines, whether or not the slide had the room to
        # DRAW the row. (It was recounted over the rows drawn — and rows are left off in sheet
        # order, so a swimlane's worst slip could be named nowhere on the slide; review of
        # 2026-12-01.) ``+N more in the change log`` counts the COMPLETE log's entries
        lane_rows: dict[str, list[CompareRow]] = {}
        for r in all_rows:
            lane_rows.setdefault(lane_key(r.lane), []).append(r)
        logged: dict[str, int] = {}
        for e in change_log(doc if full is None else full):
            logged[lane_key(e.lane)] = logged.get(lane_key(e.lane), 0) + 1
        by_summary = {lane_key(s.lane): s for s in doc.lanes}
        lanes: list[Lane] = []
        placed: list[PlacedCompare] = []
        summaries: list[SummaryBox] = []
        y = LANES_Y0
        for li in range(n_lanes):
            h = frame.rows[li] * row_h + 2 * LANE_PAD
            pt, lines = frame.names[li]
            lanes.append(
                Lane(
                    sc.lane_names[li],
                    lines,
                    pt,
                    sc.index[li],
                    y,
                    y + h,
                    frame.rows[li],
                    sc.colours[li],
                    sc.merged.get(li, []),
                    sc.grounds[li],
                )
            )
            for pk in sc.pack(sc.by_lane[li], label_pt, frame.glyph_h, x0)[0]:
                r, spot = pk.r, pk.spot
                cy = y + LANE_PAD + pk.row * row_h + row_h / 2
                px0, px1 = pk.cur if pk.cur else (None, None)
                gx0, gx1 = pk.ghost if pk.ghost else (None, None)
                arrow: tuple[float, float] | None = None
                if window is not None:
                    arrow = _arrow(r, x0)
                elif r.matched and r.finish_delta_days and gx1 is not None and px1 is not None:
                    arrow = (gx1, px1)
                risky = r.key in sc.risk_of
                # the CURRENT bar's finished part: the legend's decision, then its x on the
                # UNCUT current bar, held to the bar as drawn
                part = part_of(r)
                shows = pk.cur is not None and shows_part(r)
                shaded: float | None = None
                done: int | None = None
                if (
                    pk.cur is not None
                    and r.current_start is not None
                    and r.current_finish is not None
                    and shows
                    and part is not None
                ):
                    done = done_day(part, r.current_start, r.current_finish)
                    a = x_of(r.current_start, x0)
                    b = max(x_of(r.current_finish, x0), a + 3)
                    shaded = progress_x(part, a, b, pk.cur) if pk.split is None else None
                placed.append(
                    PlacedCompare(
                        r.name,
                        li,
                        pk.row,
                        r.status,
                        bool(
                            r.current_milestone
                            if r.current_milestone is not None
                            else r.prior_milestone
                        ),
                        px0,
                        px1,
                        r.prior_milestone if gx0 is not None else None,
                        gx0,
                        gx1,
                        arrow[0] if arrow else None,
                        arrow[1] if arrow else None,
                        cy - lift,
                        cy,
                        pk.label,
                        pk.delta,
                        pk.badge,
                        spot.x,
                        spot.anchor,
                        spot.width,
                        spot.tag_x,
                        pk.bw,
                        spot.inside,
                        r.prior_start.isoformat() if r.prior_start else None,
                        r.prior_finish.isoformat() if r.prior_finish else None,
                        r.current_start.isoformat() if r.current_start else None,
                        r.current_finish.isoformat() if r.current_finish else None,
                        r.start_delta_days,
                        r.finish_delta_days,
                        spot.done_x is not None,
                        spot.done_x,
                        pk.done_r,
                        r.key,
                        ms=(2 * diamond_half(px0, ms_w, x0, x1, reach) if px0 is not None else 0.0),
                        ghost_ms=(
                            2 * diamond_half(gx0, ms_w, x0, x1, reach) if gx0 is not None else 0.0
                        ),
                        kind="risk" if risky else "item",
                        prob=risk_prob(sc.risk_of[r.key].prob) if risky else "",
                        impact=pk.delta if risky else "",
                        lines=list(spot.lines),
                        label_y=cy + drop if spot.below is not None else cy,
                        uid="" if risky else r.uid,
                        prior_name="" if risky else r.prior_name,
                        prior_lane="" if risky else r.prior_lane,
                        **date_fields(spot),
                        progress=(
                            min(100.0, r.current_percent)
                            if shows and r.current_percent is not None
                            else None
                        ),
                        progress_x=shaded,
                        slack="" if risky else slack_run(r, doc),
                        done_part=part,
                        **split_fields(
                            pk.split,
                            r.current_pieces,
                            spot,
                            label_pt,
                            done,
                            tag_w=pk.bw,
                            done_r=pk.done_r,
                        ),
                        ghost_pieces=None if pk.was is None else pk.was.pieces,
                        ghost_worked=[] if pk.was is None else worked_dates(r.prior_pieces),
                        percent_label=number_of(r),
                    )
                )
            # the SWIMLANE's box on every part of it: a deck's page names it by its bare name
            bare = sc.lane_names[li] if pick is None else deck_names[sc.index[li]]
            lane = lane_key(bare)
            if lane in lane_rows:
                counted = by_summary.get(lane)
                if counted is None:  # a comparison handed over without its summaries
                    counted = _summary(bare, lane_rows[lane])
                summaries.append(
                    _summary_box(
                        counted, lane_rows[lane], li, y, y + h, logged.get(lane, 0), pushed
                    )
                )
            y += h + LANE_GAP
        lanes_y1 = y - LANE_GAP
        reason = LEFT_OFF_TASKS_REASON if doc.said.schedule else LEFT_OFF_REASON
        missing = {
            **{r.key: reason for r in late if r.key},
            **(pick.elsewhere if pick is not None else {}),
            **(absent or {}),
        }
        drawn, link_notes = _compare_logic(
            sc.rows,
            placed,
            ms_w,
            row_h,
            label_pt,
            sc.legend_y0 - CAPTION_ZONE,
            window,
            links if pick is None else pick.links,
            names,
            missing,
        )
        months, years, month_pt = timescale(t0, t1, x0, x1, window is not None)
        today_x = None if today_note else x_of(today, x0)
        years = year_labels(years, today_x)
        tl_anchor = "end" if today_x is not None and today_x > x1 - 110 else "start"
        tl_x = (today_x or x0) + (-3 if tl_anchor == "end" else 3)
        boxes: list[tuple[float, float, float, float]] = []
        for p in placed:
            # an end-anchored label with a tag ends where the tag's gap begins
            lx = p.label_x - (p.badge_w + 2 if p.badge and p.label_anchor == "end" else 0.0)
            at = p.y if p.label_y is None else p.label_y
            boxes.append(
                label_box(p.label_anchor, lx, p.label_w, at, max(1, len(p.lines)), label_pt)
            )
            if p.badge:
                tall = 0.7 * label_pt
                boxes.append((p.badge_x, p.badge_x + p.badge_w, p.y - tall, p.y + tall))
            # a bar's two date runs: each a one-line text on the bar's own row
            boxes += [label_box("start", a, b - a, p.y, 1, label_pt) for a, b in date_spans(p)]
        gaps = line_gaps(today_x, [*boxes, *header_boxes(months, years, month_pt)])
        link_entry: list[tuple[str, str, int]] = [("link", link_legend(drawn), -1)] if drawn else []
        entries = [*sc.head, *link_entry, *sc.chips]
        said = left_off_subtitle(subtitle if pick is None else pick.subtitle, len(gone), doc.said)
        head = fit_header(title, said)
        return CompareLayout(
            W,
            H,
            title,
            said,
            head.title_y,
            head.sub_y,
            x0,
            x1,
            YEAR_Y0,
            YEAR_Y1,
            MON_Y1,
            LANES_Y0,
            lanes_y1,
            LANE_COL_X0,
            frame.gutter,
            SUMMARY_X0,
            SUMMARY_X1,
            t0.isoformat(),
            t1.isoformat(),
            row_h,
            bar_h,
            ms_w,
            label_pt,
            month_pt,
            head_len,
            lanes,
            placed,
            summaries,
            months,
            years,
            today.isoformat(),
            today_x,
            f"DATA DATE {mdy(today)}",
            tl_x,
            lanes_y1 + TODAY_CAPTION_DY,
            tl_anchor,
            today_note,
            place_legend(entries, sc.legend_pt, sc.legend_y0, SUMMARY_X1),
            sc.legend_y0,
            sc.legend_pt,
            doc.prior_source,
            doc.current_source,
            notes,
            drawn,
            link_notes,
            doc.status_label,
            title_pt=head.title_pt,
            title_lines=head.title_lines,
            sub_pt=head.sub_pt,
            subtitle_lines=head.subtitle_lines,
            today_gaps=gaps,
            left_off=gone,
            legend_note=legend_note,
            date_runs=date_runs_on(),
            dividers=lane_dividers(lanes),
        )

    return _Engine(
        total,
        packed(1),
        draw,
        units,
        tuple(deck_names),
        tuple(links),
        subtitle,
        doc.said,
        True,
        window is not None,
        packed,
    )


def build_compare_deck(
    doc: CompareDoc,
    today: dt.date,
    title: str,
    subtitle: str = "",
    window: Window | None = None,
    links: Sequence[Link] = (),
    absent: Mapping[str, str] | None = None,
    risks: Sequence[RiskLike] = (),
    risk_impacts: Mapping[str, str] | None = None,
    full: CompareDoc | None = None,
    lane_colours: Mapping[str, int] | None = None,
    lane_grounds: Mapping[str, str] | None = None,
    pushed: Mapping[str, tuple[str, str]] | None = None,
    show_percent: bool = True,
) -> Deck:
    """THE PAGES of a comparison (LODESTAR 2.5, stage P): :func:`build_compare_layout`'s
    parameters exactly, laid out as :func:`~.onepager.build_deck` lays a list — one page first
    (the old slide wherever it fits at 5.0 pt or more), else the fewest slides at the largest
    size that keeps them, every compared row drawn ONCE, every part of a split swimlane with
    the SWIMLANE's change summary. Raises ``ValueError`` with nothing to place."""
    return paginate(
        _compare(
            doc,
            today,
            title,
            subtitle,
            window,
            links,
            absent,
            risks,
            risk_impacts,
            full,
            lane_colours,
            lane_grounds,
            pushed,
            show_percent,
        )
    )


def compare_deck_trial(
    deck: Deck,
    doc: CompareDoc,
    today: dt.date,
    title: str,
    subtitle: str = "",
    window: Window | None = None,
    links: Sequence[Link] = (),
    absent: Mapping[str, str] | None = None,
    risks: Sequence[RiskLike] = (),
    risk_impacts: Mapping[str, str] | None = None,
    full: CompareDoc | None = None,
    lane_colours: Mapping[str, int] | None = None,
    lane_grounds: Mapping[str, str] | None = None,
    pushed: Mapping[str, tuple[str, str]] | None = None,
    show_percent: bool = True,
) -> Callable[[Sequence[str]], bool]:
    """``deck``'s OWN one-page trial (:func:`~.onepager.pager_trial`) — ``deck`` built by
    :func:`build_compare_deck` from these same parameters."""
    return pager_trial(
        _compare(
            doc,
            today,
            title,
            subtitle,
            window,
            links,
            absent,
            risks,
            risk_impacts,
            full,
            lane_colours,
            lane_grounds,
            pushed,
            show_percent,
        ),
        deck,
    )


def compare_deck_json(deck: Deck) -> dict[str, Any]:
    """A comparison's deck as plain JSON values: ``{"pages": [compare_layout_json…], "size",
    "continued", "more"}``."""
    return {
        "pages": [compare_layout_json(p) for p in deck.pages],
        "size": list(deck.size),
        "continued": [list(c) for c in deck.continued],
        "more": [list(m) for m in deck.more],
    }


def row_label(r: CompareRow) -> str:
    """``swimlane · item (current dates)`` — how a logic link names a compared row."""
    if r.current_start is None or r.current_finish is None:
        return f"{r.lane} · {r.name}"
    s, f = when_drawn(r.current_start, r.current_finish, r.current_milestone)
    return f"{r.lane} · {r.name} ({mdy(f) if s == f else f'{mdy(s)} to {mdy(f)}'})"


def _compare_logic(
    rows: Sequence[CompareRow],
    placed: Sequence[PlacedCompare],
    ms: float,
    row_h: float,
    label_pt: float,
    limit: float,
    window: Window | None,
    links: Sequence[Link],
    names: Mapping[str, str],
    absent: Mapping[str, str] | None,
) -> tuple[list[PlacedLink], list[str]]:
    """Route the operator's links between CURRENT positions (ADR-0543): one anchor per keyed row
    with a current shape and current dates — its edges (a milestone's centre ± half its OWN
    diamond) at its centre line — and one obstacle per row: the extent of everything its shape
    layer paints (the current shape, the prior GHOST in full and the move arrow between them)
    and of every name it carries (the label with its run, the NEW / REMOVED / DUPLICATE NAME
    tag, and a bar's two date runs — :data:`~.onepager.DATE_RUNS`), which a vertical leg
    passes BEHIND. A label on rows of its own (ADR-0545) is a name on THOSE rows; the tag and
    the dates stay on the shape's. ``rows`` are the rows the slide draws."""
    if not links:
        return [], []
    anchors: dict[str, Anchor] = {}
    obstacles: list[Obstacle] = []
    rows_by_key = {r.key: r for r in rows if r.key}
    for p in placed:
        spans: list[tuple[float, float]] = []
        cur: tuple[float, float] | None = None
        if p.x0 is not None and p.x1 is not None:
            half = (p.ms or ms) / 2
            cur = (p.x0 - half, p.x0 + half) if p.milestone else (p.x0, p.x1)
            spans.append(cur)
        if p.ghost_x0 is not None and p.ghost_x1 is not None:
            ghalf = (p.ghost_ms or ms) / 2
            gx0, gx1 = p.ghost_x0, p.ghost_x1
            spans.append((gx0 - ghalf, gx0 + ghalf) if p.ghost_milestone else (gx0, gx1))
        if p.arrow_x0 is not None and p.arrow_x1 is not None:
            spans.append((min(p.arrow_x0, p.arrow_x1), max(p.arrow_x0, p.arrow_x1)))
        # the label text as the painters place it: an end-anchored label with a tag ends where
        # the tag's gap begins
        right = p.label_x - (p.badge_w + 2 if p.badge else 0.0)
        words = (
            (right - p.label_w, right)
            if p.label_anchor == "end"
            else (p.label_x, p.label_x + p.label_w)
        )
        tags: tuple[tuple[float, float], ...] = (
            ((p.badge_x, p.badge_x + p.badge_w),) if p.badge else ()
        )
        # a bar's two date runs stand on its own row whichever rows its label takes
        tags = (*tags, *date_spans(p))
        x0 = min((a for a, _b in spans), default=math.inf)
        x1 = max((b for _a, b in spans), default=-math.inf)
        if p.lines and p.label_y is not None:
            obstacles.append(Obstacle(p.key, p.y, x0, x1, tags))
            for j in range(len(p.lines)):
                at = p.label_y + j * LABEL_PITCH * label_pt
                obstacles.append(Obstacle(p.key, at, math.inf, -math.inf, (words,)))
        else:
            obstacles.append(Obstacle(p.key, p.y, x0, x1, (words, *tags)))
        row = rows_by_key.get(p.key)
        if (
            row is not None
            and cur is not None
            and p.key not in anchors
            and row.current_start is not None
            and row.current_finish is not None
        ):
            # the dates its current shape is DRAWN at decide whether a link's end is on the slide
            drawn = when_drawn(row.current_start, row.current_finish, row.current_milestone)
            anchors[p.key] = Anchor(cur[0], cur[1], p.y, *drawn)
    grid = Grid(row_h, tuple(obstacles), limit, window)
    missing = dict(absent or {})
    for r in rows:
        if r.key and r.key not in anchors:
            missing.setdefault(r.key, "has no current position on this slide")
    return route_links(links, anchors, names, grid, missing)


#: What a slide that leaves rows off says after the sentence that counts them (ADR-0545; review
#: of 2026-12-01): a band of 57 drawn rows beside ``slipped 75`` is SAID, never left to be
#: worked out. It ends the layout's "does not fit one slide" note — the lead of the left-off
#: notice on both pages and a line of the workbook's Notes.
SUMMARY_COUNTS_ALL = (
    "The CHANGE SUMMARY beside each swimlane counts every row of its swimlane and lists its "
    "largest changes — the rows left off the slide included."
)
#: ... said of a pair of schedules, whose tasks are no rows (the lead's ruling on B11's V3).
SUMMARY_COUNTS_ALL_TASKS = (
    "The CHANGE SUMMARY beside each swimlane counts every task of its swimlane and lists its "
    "largest changes — the tasks left off the slide included."
)


def summary_line(r: CompareRow, pushed: Mapping[str, str] | None = None) -> str:
    """One changed row as its line in the swimlane's CHANGE SUMMARY box — the change log's own
    sentences (:func:`row_changes`) without the dates, which the row's label and the Excel
    export's "Change log" table carry: ``Boots 2: finish +48 cal d``, ``CDR: moved +46 cal d``,
    ``New name (was “Old”)``, ``Fit check: swimlane was “Dallas”``, ``Hot fire: new``. ``""`` for
    a row with nothing to log. ``pushed`` (LODESTAR 2.8.1): what a SLIPPED row's line ends with
    after ``"; "``, by its Unique ID — ``CDR: moved +21 cal d; pushed by UID 22, 23`` — the ONE
    place it is joined on, so the worst slip's line is always one of :func:`summary_lines`."""
    head, facts = r.name, []
    for said in row_changes(r):
        if said.startswith(("renamed (was ", "respelled (was ")):
            head = f"{r.name} (was “{r.prior_name}”)"
        elif said.startswith(("finish ", "start ", "moved ")):
            facts.append(said.split(" (", 1)[0])
        elif said.startswith("duplicate name"):
            facts.append("duplicate name")
        else:
            facts.append(said)
    if not facts:
        return head if head != r.name else ""
    said = f"{head}: {', '.join(facts)}"
    why = pushed.get(r.uid, "") if pushed and r.status == SLIPPED else ""
    return f"{said}; {why}" if why else said


def summary_lines(rows: Sequence[CompareRow], pushed: Mapping[str, str] | None = None) -> list[str]:
    """A swimlane's change lines in the order the box shows them: RENAMES first (the one change
    a reader cannot recover from the bars), then rows that came from another swimlane, then the
    rest — each group by its largest finish move, rows that tie in sheet order. ``pushed`` as
    :func:`summary_line`'s."""

    def rank(at: tuple[int, CompareRow]) -> tuple[int, int, int]:
        i, r = at
        group = 0 if r.prior_name else 1 if r.prior_lane else 2
        return (group, -abs(r.finish_delta_days or 0), i)

    ranked = sorted(((i, r) for i, r in enumerate(rows) if row_changes(r)), key=rank)
    return [summary_line(r, pushed) for _i, r in ranked]


#: "Pushed by / Why" (LODESTAR 2.8.1, ruling R-A192-4): the smallest type at which a CHANGE
#: SUMMARY box gives the reasons' whole sentences; a box that would need smaller — or would leave
#: a change to the log — gives their short forms (:func:`~.schedule_push.reason_short`).
PUSH_FULL_PT = 4.5
#: What stands for a space a line may not break at while a box's words are wrapped.
_HOLD = "\ue000"


def _summary_box(
    s: LaneSummary,
    rows: Sequence[CompareRow],
    lane: int,
    y0: float,
    y1: float,
    logged: int | None = None,
    pushed: Mapping[str, tuple[str, str]] | None = None,
) -> SummaryBox:
    """The swimlane's CHANGE SUMMARY box (ADR-0545, D3): the COUNTS — every non-zero count, what
    did NOT slip and what column D marks complete included, and the worst slip as its own change
    line (``worst slip: Boots 2: start +3 cal d, finish +48 cal d``; none when the box holds one
    changed row) — then one line per OTHER changed row of the swimlane (:func:`summary_lines`):
    each row is named once (the operator's request of 2026-12-18), at the LARGEST size from 6 pt
    down to :data:`SUMMARY_MIN` at which all of it fits the box. Lines wrap at the box's width
    for a MONOSPACE face (:data:`MONO_CHAR_W` — LODESTAR sets the strip in IBM Plex Mono,
    ADR-0544); a token longer than a line breaks. NOTHING is cut with an ellipsis: when not
    every line fits at the smallest size the box shows the lines that do and ends ``+N more in
    the change log``; when it holds one line only, the counts and ``+N in the change log`` on
    that line — the Excel export's "Change log" table is the complete record.

    ``rows`` are the SWIMLANE's rows in the comparison the slide was given — drawn or left off
    it — and ``s`` their summary. ``logged`` is how many entries the complete change log holds
    for this swimlane (``None``: exactly these rows' — the comparison given is the whole one):
    ``N`` is always ``logged`` minus the entries the box shows (the worst slip's line shows its
    entry), so the pointer agrees with the
    log when a date window keeps a changed row of the swimlane off the slide, and a box that
    shows every line it was given still ends ``+N more in the change log`` then.

    ``pushed`` (LODESTAR 2.8.1, "Pushed by / Why"; :func:`push_words`): every slipped line the box
    shows ends with what pushed its task. The box gives the reasons' whole sentences when ALL its
    lines then fit at :data:`PUSH_FULL_PT` or more with nothing left to the log; else their short
    forms, fitted as any other box is — so another change may move into ``+N more``, whose count
    stays exact. A box with no such line is the box it was."""
    given = pushed or {}
    mine = {r.uid: given[r.uid] for r in rows if r.uid in given}
    if not mine:
        return _fit_summary(s, rows, lane, y0, y1, logged)[0]

    def form(at: int) -> dict[str, str]:
        # "UID" and the first number never part at a line's end
        hold = PUSHED_BY.rstrip() + _HOLD
        return {uid: words[at].replace(PUSHED_BY, hold, 1) for uid, words in mine.items()}

    box, left = _fit_summary(s, rows, lane, y0, y1, logged, form(0))
    if left or box.pt < PUSH_FULL_PT:
        box, _left = _fit_summary(s, rows, lane, y0, y1, logged, form(1))
    return box


def _fit_summary(
    s: LaneSummary,
    rows: Sequence[CompareRow],
    lane: int,
    y0: float,
    y1: float,
    logged: int | None = None,
    pushed: Mapping[str, str] | None = None,
) -> tuple[SummaryBox, int]:
    """:func:`_summary_box`'s fitting for ONE wording of its lines (``pushed`` as
    :func:`summary_line`'s) — the box, and how many log entries it leaves to the change log."""
    parts = [
        f"{label} {n}"
        for label, n in (
            ("slipped", s.slipped),
            ("pulled in", s.pulled_in),
            ("start moved", s.start_moved),
            ("unchanged", s.unchanged),
            ("new", s.new),
            ("removed", s.removed),
            ("ambiguous", s.ambiguous),
            ("complete", s.complete),
            ("renamed", s.renamed),
            ("swimlane changed", s.rehomed),
        )
        if n
    ]
    counts = " · ".join(parts) if parts else "no change"
    entries = summary_lines(rows, pushed)
    # Each task is named ONCE (the operator's request of 2026-12-18). The worst slip's line is
    # its own change line — its name, then its start and finish moves — after ``worst slip:``,
    # and it is not listed again below; a box of ONE changed task says no ``worst slip`` at
    # all: its one line is the whole story. ``named`` is the entries the head line shows.
    hit = (
        next(
            (
                r
                for r in rows
                if r.status == SLIPPED
                and r.name == s.worst_slip_name
                and r.finish_delta_days == s.worst_slip_days
            ),
            None,
        )
        if s.worst_slip_name and s.worst_slip_days
        else None
    )
    named = 0
    if hit is None:
        # a summary of other rows than these (none the layout builds): the name, as before
        worst = (
            f"worst slip: {s.worst_slip_name} ({delta_text(s.worst_slip_days)})"
            if s.worst_slip_name and s.worst_slip_days
            else "no slip"
        )
    elif len(entries) == 1:
        worst = ""
    else:
        line = summary_line(hit, pushed)
        entries.remove(line)
        worst, named = f"worst slip: {line}", 1
    strip = f"{counts} · {worst}" if worst else counts
    # the log holds at least the box's own entries; ``beyond`` are the ones it was not given
    shown_all = len(entries) + named
    total = shown_all if logged is None else max(logged, shown_all)
    beyond = total - shown_all
    width = SUMMARY_W - 5
    h = y1 - y0 - 1.5

    def more(n: int) -> str:
        return f"+{n} more in the change log"

    def cut(text: str, pt: float) -> list[str]:
        # a figure stays whole — ``+30 cal d`` is never left with its ``d`` on the next line:
        # its two spaces are held by a placeholder while the words are wrapped
        mono, hold = MONO_CHAR_W, _HOLD
        glued = text.replace(f" {DELTA_UNIT}", hold + DELTA_UNIT.replace(" ", hold))
        lines = wrap_lines(glued, width, lambda t: mono_width(t.replace(hold, " "), pt, mono))
        return [line.replace(hold, " ") for line in lines or []]

    def whole(pt: float, room: int) -> list[str] | None:
        """Everything at ``pt`` in at most ``room`` lines, or ``None``. The counts and the worst
        slip each on their own line(s) read best; when that form needs a line more than the box
        holds, the one running sentence may still fit it (greedy wrapping takes the fewest)."""
        body = [line for text in entries for line in cut(text, pt)]
        if beyond:
            body += cut(more(beyond), pt)
        split = [*cut(counts, pt), *(cut(worst, pt) if worst else [])]
        head = split if len(split) + len(body) <= room else cut(strip, pt)
        return [*head, *body] if len(head) + len(body) <= room else None

    def box(lines: list[str], pt: float) -> SummaryBox:
        return SummaryBox(lane, SUMMARY_X0, SUMMARY_X1, y0, y1, lines, pt)

    most = max(1, int((h + 0.01) // (SUMMARY_MIN * SUMMARY_PITCH)))
    # the largest size: with n lines the box holds them at h / (1.25 n); more lines, smaller
    # text, fewer wraps — so "fits in n lines" turns true once and stays true: bisect it
    lo, hi = 1, most
    if whole(min(6.0, h / (hi * SUMMARY_PITCH)), hi) is not None:
        while lo < hi:
            mid = (lo + hi) // 2
            if whole(min(6.0, h / (mid * SUMMARY_PITCH)), mid) is not None:
                hi = mid
            else:
                lo = mid + 1
        pt = min(6.0, h / (lo * SUMMARY_PITCH))
        return box(whole(pt, lo) or [], pt), beyond
    pt = SUMMARY_MIN
    if (fitted := whole(pt, most)) is not None:
        return box(fitted, pt), beyond
    # not all of it, even at the smallest size: the counts, the change lines that fit (in
    # their order — renames first), and how many more the change log holds
    head = cut(strip, pt)
    if len(head) < most:
        shown: list[str] = []
        n = 0
        for text in entries:
            lines = cut(text, pt)
            if len(head) + len(shown) + len(lines) + 1 > most:
                break
            shown += lines
            n += 1
        if n + named < total:
            left = total - n - named
            return box([*head, *shown, more(left)], pt), left
    # the one-line forms: the counts and the pointer on the same line(s), shortest last
    tail = f" · +{total} in the change log" if total else ""
    items = f"{len(rows)} item{'s' if len(rows) != 1 else ''}"
    for text in (f"{strip}{tail}", f"{counts}{tail}", f"{items}{tail}"):
        lines = cut(text, pt)
        if len(lines) <= most:
            return box(lines, pt), total
    return box(cut(items, pt), pt), total


def compare_layout_json(layout: CompareLayout) -> dict[str, Any]:
    """The comparison's layout as the JSON a page is handed — a lane's background written only
    where one is chosen (:func:`~.onepager.plain_lanes`), a split bar's fields only where a stop
    shows (:func:`~.onepager.plain_items`), the chosen timeline rows only where one is drawn
    (:func:`~.onepager.plain_slide`)."""
    return plain_slide(plain_lanes(plain_items(asdict(layout))))


def compare_subtitle(
    doc: CompareDoc,
    today: dt.date,
    window: Window | None = None,
    prepared: dt.date | None = None,
    risks: int = 0,
) -> str:
    """As :func:`~schedule_forensics.reports.onepager.subtitle_for`: ``today`` is the data date
    the slide draws, ``prepared`` the day it was made, both named when they differ (ADR-0541);
    ``risks`` the register's risks drawn, named only when there are any (ADR-0544)."""
    t = doc.totals
    made = today if prepared is None else prepared
    return (
        f"Prior {doc.prior_source} → current {doc.current_source} · prepared {made.isoformat()} · "
        + (f"data date {today.isoformat()} · " if made != today else "")
        + (f"window {window_text(window)} · " if window is not None else "")
        + f"{t.slipped} slipped · {t.pulled_in} pulled in · {t.new} new · {t.removed} removed · "
        f"{t.unchanged} unchanged · "
        + (f"{complete_count(doc)} · " if doc.completion else "")
        + (f"{risks} risk{'s' if risks != 1 else ''} · " if risks else "")
        + "moves in calendar days"
    )


# ── the ⤓ EXCEL side ──────────────────────────────────────────────────────────────────────────

#: The three driving-slack columns of a compared table, in CONTRACT G34's order and words —
#: every table that carries them (the Excel export, LODESTAR's DATA drawer) heads them so.
SLACK_HEADERS = (
    "Prior driving slack (working days)",
    "Current driving slack (working days)",
    "Driving slack change (working days)",
)


#: The two FILE columns a compared table ends with (LODESTAR 2.6, the operator's request of
#: 2026-12-18): the file each side of a row is in — its file name, never a title inside it —
#: empty where the row has no such side. Every table that carries them heads them so.
SCHEDULE_HEADERS = ("Prior schedule", "Current schedule")


#: The two columns a pair of SCHEDULES' "Compared items" and "Change log" end with, after
#: :data:`SCHEDULE_HEADERS` (LODESTAR 2.7, item 2; appended, so no older column moves): the Unique
#: IDs of the predecessors that pushed a SLIPPED task, and — where none did — why
#: (:mod:`~.schedule_push`). Unique IDs only (G49). The slide, the PowerPoint and the PDF carry the
#: same answer in the CHANGE SUMMARY only while "Pushed by / Why" is on (LODESTAR 2.8.1; off by
#: default: :func:`push_words`).
PUSH_HEADERS = ("Pushed by (Unique ID)", "Why")


def traces_pushes(doc: CompareDoc) -> bool:
    """Whether the comparison's tables carry :data:`PUSH_HEADERS`: both sides are SCHEDULES'
    documents (an Excel list carries no logic — :data:`~.schedule_push.NOT_SCHEDULES`)."""
    return doc.said.schedule


def push_cells(doc: CompareDoc, *more: CompareDoc) -> dict[str, tuple[str, str]]:
    """``{Unique ID: (pushed by, why)}`` of every SLIPPED row of ``doc`` and ``more`` (the change
    log's whole comparison beside a window's part) — ``{}`` unless :func:`traces_pushes`. With both
    schedules held, each row's predecessors traced (:func:`~.schedule_push.pushes`); else every
    slipped row says the files are needed again (:data:`~.schedule_push.NOT_HELD`)."""
    if not traces_pushes(doc):
        return {}
    traced = _traced(doc, *more)
    if traced is None:
        return dict.fromkeys(_slipped(doc, *more), ("", NOT_HELD))
    return {uid: (push.text, push.why) for uid, push in traced.items()}


def _slipped(*docs: CompareDoc) -> list[str]:
    """The Unique IDs of every SLIPPED row of ``docs``, once each, in order."""
    return list(dict.fromkeys(r.uid for d in docs for r in d.rows if r.status == SLIPPED and r.uid))


def _traced(doc: CompareDoc, *more: CompareDoc) -> dict[str, Push] | None:
    """What pushed every slipped row of ``doc`` and ``more``, by Unique ID — ``None`` when the
    comparison does not hold both schedules."""
    prior, current = doc.prior_schedule, doc.current_schedule
    if prior is None or current is None:
        return None
    slipped = [uid for uid in _slipped(doc, *more) if uid.isdigit()]
    traced = pushes(prior, current, (int(uid) for uid in slipped))
    return {uid: push for uid in slipped if (push := traced.get(int(uid))) is not None}


#: How the slide's CHANGE SUMMARY names a pushing predecessor: never a bare number, which would
#: read as days (ruling R-A192-5).
PUSHED_BY = "pushed by UID "


def push_words(doc: CompareDoc) -> dict[str, tuple[str, str]]:
    """``{Unique ID: (in full, in short)}`` — what each SLIPPED row's own line in the slide's
    CHANGE SUMMARY ends with while "Pushed by / Why" is on (LODESTAR 2.8.1): ``pushed by UID 22,
    23``, spelled as :func:`push_cells` spells it; or the reason, its sentence with a small first
    letter and no final stop, and its short form (:func:`~.schedule_push.reason_short`). ``{}``
    for a comparison that cannot be traced — a list on a side, or schedules it does not hold: its
    boxes are the ones it has with the switch off, and the page says why ONCE. Unique IDs only —
    no predecessor's name (LAW 1, G49)."""
    if not traces_pushes(doc):
        return {}
    out: dict[str, tuple[str, str]] = {}
    for uid, push in (_traced(doc) or {}).items():
        by = PUSHED_BY + push.text
        why = push.why.removesuffix(".")
        out[uid] = (by, by) if push.text else (why[:1].lower() + why[1:], push.short)
    return out


#: The day LODESTAR adds to a duration's heading (``web.lodestar_schedule._headed``: `` (d = 8
#: h)``) — the words ``web.lodestar_schedule._DAY_SUFFIX`` takes off there, taken off here from a
#: heading the PRIOR side borrows from the CURRENT (R34-V2 X2).
_DAY_SUFFIX = re.compile(r" \(d = [0-9]+(?:\.[0-9]+)? h\)$")


def extras_headers(
    fields: Sequence[tuple[str, str]], prior_fields: Sequence[tuple[str, str]] = ()
) -> tuple[str, ...]:
    """A "Prior <label>" / "Current <label>" column pair per selected field of the CURRENT
    document, in order — each side headed by ITS OWN file's label for the field (E-11-F1, lead
    ruling R-91): the PRIOR's from ``prior_fields`` where the prior selects the same key. Where it
    does not, the PRIOR's column holds no value and is headed by the CURRENT's label WITHOUT the
    day LODESTAR names beside a duration — that day is the CURRENT file's, never the PRIOR's
    (R34-V2 X2, lead ruling R-195): ``Prior Duration`` over ``Current Duration (d = 10 h)``. A
    custom field's label there is still the CURRENT file's own (its alias)."""
    theirs = dict(prior_fields)
    return tuple(
        h
        for key, label in fields
        for h in (f"Prior {theirs.get(key, _DAY_SUFFIX.sub('', label))}", f"Current {label}")
    )


def slack_cell(value: Decimal | None) -> Cell:
    """A slack value or change as an Excel cell: a plain number under the workbook's one body
    style (General — ``12.0`` shows "12"), never a number format; a zero ``0.0``, never
    ``-0.0`` (G40); ``None`` — an EMPTY cell — where the value is missing (CONTRACT G34)."""
    if value is None:
        return None
    return 0.0 if value == 0 else float(value)


def compare_tableset(
    doc: CompareDoc,
    window: Window | None = None,
    omitted: list[str] | tuple[str, ...] = (),
    extra_notes: Sequence[str] = (),
    full: CompareDoc | None = None,
) -> TableSet:
    """The compared rows with prior / current / delta columns, the change log
    (:func:`change_log` — every row that is not plainly unchanged, and what changed), the
    per-swimlane summary, and every matcher decision. With a date window (ADR-0527) the
    rows and summaries are the window's, and the Notes table states the window and names every
    row it left off. ``extra_notes`` lead the Notes table; the rows keep the sheet's order.

    The CHANGE LOG is the complete record, so it is never the window's: ``full`` is the
    comparison of the whole lists (``doc`` is the window's part of it) and the "Change log"
    table is read from it — the Notes then say what the window narrows in this workbook and
    what it does not (:func:`change_log_scope`). ``None``: ``doc`` is taken for the whole
    comparison (and under a window the workbook, its log included, is then the window's — which
    is what its note says).

    What two SCHEDULE documents add (LODESTAR 2.5, CONTRACT G34; an Excel pair's workbook is
    what it was, column for column): a side derived from a schedule has no "Prior row" /
    "Current row" column — here or in the change log — for it has no sheet the operator saw;
    with a driving-slack target set (on or off the slide: G38) three slack columns follow the
    existing ones, as plain numbers in working days, empty where a value is missing; then a
    "Prior <label>" / "Current <label>" pair per field the CURRENT document selects, the prior's
    value only where the prior selects the same field KEY.

    LODESTAR 2.6: the "Compared items" and "Change log" tables END with "Prior schedule" and
    "Current schedule" (:data:`SCHEDULE_HEADERS`) — the file each side of the row is in, empty
    where it has no such side — so every column an older export had keeps its letter.

    LODESTAR 2.7 (item 2): a pair of SCHEDULES' two tables then END with :data:`PUSH_HEADERS` —
    for a SLIPPED row the Unique IDs of the predecessors that pushed it, or why none did
    (:func:`push_cells`), empty on every other row; a pair with a list in it has no such column.
    Unique IDs only. These columns never depend on the slide's "Pushed by / Why" switch (LODESTAR
    2.8.1), which only decides whether the slide's CHANGE SUMMARY says it too."""

    def d(value: dt.date | None) -> Cell:
        return value.isoformat() if value else None

    def kind(ms: bool | None) -> Cell:
        return None if ms is None else ("Milestone" if ms else "Activity")

    def yes(done: bool | None) -> Cell:
        return None if done is None else ("yes" if done else "no")

    def files(prior: bool, current: bool) -> tuple[Cell, Cell]:
        # LODESTAR 2.6: the FILE each side of the row is in (never a title inside it); empty
        # where the row has no such side
        return (doc.prior_source if prior else None, doc.current_source if current else None)

    keep_prior = words(doc.prior_derived).row_column
    keep_current = words(doc.current_derived).row_column
    slack = has_slack(doc)
    # LODESTAR 2.7 (item 2): a pair of schedules' rows end with what pushed each slipped task
    traced = traces_pushes(doc)
    whole = doc if full is None else full
    pushed = push_cells(doc, whole) if traced else {}

    def why(status: str, uid: str) -> tuple[Cell, ...]:
        if not traced:
            return ()
        cells = pushed.get(uid, ("", "")) if status == SLIPPED else ("", "")
        return tuple(cell or None for cell in cells)

    def tail(r: CompareRow) -> tuple[Cell, ...]:
        """The slack cells (with a target set) and the extras' pairs of one row."""
        cells: tuple[Cell, ...] = ()
        if slack:
            cells = tuple(
                slack_cell(v)
                for v in (r.prior_slack_days, r.current_slack_days, r.slack_change_days)
            )
        was, now = dict(r.prior_extras), dict(r.current_extras)
        return cells + tuple(
            cell
            for key, _label in doc.extra_fields
            for cell in (was.get(key) or None, now.get(key) or None)
        )

    rows: tuple[tuple[Cell, ...], ...] = tuple(
        (
            r.lane,
            r.name,
            r.status,
            kind(r.prior_milestone),
            d(r.prior_start),
            d(r.prior_finish),
            kind(r.current_milestone),
            d(r.current_start),
            d(r.current_finish),
            r.start_delta_days,
            r.finish_delta_days,
            *((r.prior_row,) if keep_prior else ()),
            *((r.current_row,) if keep_current else ()),
            yes(r.prior_complete),
            yes(r.current_complete),
            r.uid or None,
            r.prior_name or None,
            r.prior_lane or None,
            *tail(r),
            *files(r.in_prior, r.in_current),
            *why(r.status, r.uid),
        )
        for r in doc.rows
    )
    log = change_log(whole)
    log_rows: tuple[tuple[Cell, ...], ...] = tuple(
        (
            e.uid or None,
            e.lane,
            e.name,
            e.status,
            e.text,
            *((e.prior_row,) if keep_prior else ()),
            *((e.current_row,) if keep_current else ()),
            *files(e.in_prior, e.in_current),
            *why(e.status, e.uid),
        )
        for e in log
    ) or (
        (
            None,
            None,
            None,
            None,
            "none",
            *((None,) * (keep_prior + keep_current + 2 + len(PUSH_HEADERS) * traced)),
        ),
    )
    windowed = _window_notes(window, omitted)
    if window is not None and full is not None:
        # the first sentence said "left off the slide and this workbook" — the Change log table
        # of this workbook now holds them, so it says which tables the window narrows
        scope = change_log_scope(full, doc)
        windowed = [
            f"date window {window[0].isoformat()} to {window[1].isoformat()}: {len(omitted)} "
            "item(s) wholly outside it left off the slide and off this workbook's Compared "
            "items and Per-swimlane summary tables — the Change log table is the whole "
            "comparison's and is not cut by the window",
            *([scope] if scope else []),
            *windowed[1:],
        ]
    summary: tuple[tuple[Cell, ...], ...] = tuple(
        (
            s.lane,
            s.slipped,
            s.pulled_in,
            s.start_moved,
            s.unchanged,
            s.new,
            s.removed,
            s.ambiguous,
            s.complete,
            s.worst_slip_name,
            s.worst_slip_days,
            s.renamed,
            s.rehomed,
        )
        for s in (*doc.lanes, doc.totals)
    )
    row_heads = (
        *(("Prior row",) if keep_prior else ()),
        *(("Current row",) if keep_current else ()),
    )
    tables = [
        Table(
            f"Compared items — {doc.prior_source} → {doc.current_source}",
            (
                "Swimlane",
                "Item",
                "Status",
                "Prior type",
                "Prior start",
                "Prior finish",
                "Current type",
                "Current start",
                "Current finish",
                "Start delta (calendar days)",
                "Finish delta (calendar days)",
                *row_heads,
                "Prior complete",
                "Current complete",
                # ADR-0545 — appended, so every column an older export had keeps its letter
                "Unique ID",
                "Prior name",
                "Prior swimlane",
                # LODESTAR 2.5 (CONTRACT G34) — appended after them, the same way
                *(SLACK_HEADERS if slack else ()),
                *extras_headers(doc.extra_fields, doc.prior_extra_fields),
                # LODESTAR 2.6 (the operator's request of 2026-12-18) — then, the same way
                *SCHEDULE_HEADERS,
                # LODESTAR 2.7 (item 2) — last, a pair of schedules' only
                *(PUSH_HEADERS if traced else ()),
            ),
            rows,
        ),
        Table(
            "Change log",
            (
                "Unique ID",
                "Swimlane",
                "Item",
                "Status",
                "Change",
                *row_heads,
                *SCHEDULE_HEADERS,
                *(PUSH_HEADERS if traced else ()),
            ),
            log_rows,
        ),
        Table(
            "Per-swimlane summary",
            (
                "Swimlane",
                "Slipped",
                "Pulled in",
                "Start moved",
                "Unchanged",
                "New",
                "Removed",
                "Ambiguous",
                "Complete",
                "Worst slip",
                "Worst slip (calendar days)",
                "Renamed",
                "Swimlane changed",
            ),
            summary,
        ),
        Table("Collisions", ("Problem",), tuple((p,) for p in doc.problems) or (("none",),)),
        Table("Completion changes", ("Change",), tuple((f,) for f in doc.flags) or (("none",),)),
        Table(
            "Notes",
            ("Note",),
            tuple(
                (n,)
                for n in (*extra_notes, *doc.notes, *filter(None, [slack_day_note(doc)]), *windowed)
            )
            or (("none",),),
        ),
        Table(
            # the pair named as it is: two lists — two schedules, or one file of each kind
            "How each schedule was read"
            if doc.said.schedule
            else "How each file was read"
            if doc.said.mixed
            else "How each list was read",
            ("Note",),
            tuple((n,) for n in doc.sheet_notes) or (("none",),),
        ),
    ]
    return TableSet("POLARIS² — One-Pager compare", tuple(tables))
