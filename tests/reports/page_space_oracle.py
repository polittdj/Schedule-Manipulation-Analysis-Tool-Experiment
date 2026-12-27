"""The INDEPENDENT page-space oracle for the One-Pager slides (ADR-0545, D6) — tests only.

The operator's fourth ask of 2026-11-30: nothing flows off the page, nothing overlaps. This
module judges a laid-out slide against that sentence. It is deliberately NOT written by, and
shares no code with, the layout it judges (QC-1: "an oracle must be independent of the thing it
judges"):

* It reads only what a layout EMITS — the fields of ``Layout`` / ``CompareLayout`` (the dataclass
  or its ``asdict`` JSON, the form the browser receives) — never how they were computed.
* Where a string's size matters it does not take the layout's word (``label_w``, a legend
  entry's ``w``, the old 0.52-em factor): every width is recomputed from the committed advance
  tables (``reports/onepager_metrics.py``), which Chromium was measured against — or, when a
  caller passes ``measured``, taken from boxes a browser measured.
* The geometry that turns a field into ink (where a baseline sits, which face a class sets, how
  a swimlane's lines are stacked) is read off the PAINTER, ``web/static/lodestar_slide.js`` and
  ``lodestar_studio.css``, and written down again here as constants. ``onepager_compare.js``
  places text by the same arithmetic (re-read for this module; it sets the year label half a
  point lower); the two exporters do by ADR-0545's painter recon, which this module did not
  re-verify. LODESTAR's faces are the ones with tables.

BOXES. A text's box is its INK box: as wide as its advance, one em tall, :data:`ASCENT` above the
baseline and :data:`DESCENT` below. A browser's ``<text>`` bounding box is 1.25 to 1.45 em tall
while the painters pitch lines 1.2 and 1.25 em apart, so a bbox oracle is red on the pristine
slide for a reason nobody can fix (measured, plan attack X3). Read off the font files: in the
IBM Plex faces a letter or digit's ink lies between 0.212 em below the baseline (``g``) and
0.751 above, a parenthesis or slash between 0.151 below and 0.76 above — so the em box holds a
label, a ``g`` passing it by 0.012 em. It is a convention, not the ink: a run of capitals and
digits leaves the lower 0.2 em empty.

WHAT IS A FAULT (:data:`FAULT_KINDS`), and what is only REPORTED (:data:`ADVISORY_KINDS`): see
the two tuples. Logic-link shafts, heads and type tags crossing a label are exempt by the
operator's ruling of 2026-10-01 (ADR-0543), pending confirmation that it survives the new ask
(the contract's flag F5) — so they are counted and reported, never failed.

WHOSE LABEL IS IT (review of 2026-12-01 — the two rules this module lacked; a slide can keep
every box apart and still be read wrongly). A compared row draws TWO shapes: where the item IS
(solid) and where it WAS (the ghost). The label states the CURRENT dates, so for adjacency the
ghost is NOT the label's own shape:

* ``label_not_by_own_shape`` — of the shapes standing at an outside label's height, the nearest
  is its own CURRENT shape (bar, diamond or triangle). The check that says "complete" and a
  NEW / REMOVED tag belong to the label's run — a check between the text and the shape is not a
  gap, and a check that leads the text to the ghost's side does not make that side its own. Its
  own PRIOR ghost nearer than that is a fault, and so is another item's shape. A REMOVED row
  has no current shape: its ghost is then its shape. A row whose current side lies OUTSIDE A
  DATE WINDOW has none on the slide either, but a connector runs from its ghost to the window's
  edge — the item is now beyond that edge, and the connector's far END (its last em, where the
  head is) stands for its shape.
  A label on ROWS OF ITS OWN stands UNDER that shape: the two share x. Such a
  label is START-anchored by every painter and may be set in a wider face than LODESTAR's (the
  PDF's Helvetica runs up to ~6 % wider on capitals), so one held to the chart's right edge ends
  short of that edge here by the faces' difference: "under" is judged to where the line ends in
  the WIDEST face a painter sets it in (:data:`LABEL_FACES`), not only in this one.
* ``label_row_shared`` — a label on rows of its own has those rows to itself: no shape of
  another item stands at the height of any of its lines, wherever along the row.
* ``label_far_under_shape`` (lead's finding of 2026-12-01: the rows FILL the slide, so on a
  list of six a label "on the next row" stood 70 pt under its diamond — and up to 138.8 pt in
  the seeded population — with nothing between them but empty slide; every box apart, the right
  x, and no reader could say whose it was). A label on rows of its own BEGINS just under its
  shape's row: between the lowest ink a row of that slide holds — half its tallest shape under
  the row's centre line (:attr:`Scene.row_ink`) — and the ink of the label's first line there is
  at most :data:`UNDER_AIR` points of empty slide plus the label's own halo (:data:`HALO` em).
  The bound is absolute, so it asks nothing of a slide whose rows are pitched closer than it —
  there a label one pitch under its shape is already within it (a slide at capacity is not
  asked to find room it does not have).

THE DATA DATE'S OWN FURNITURE (review of 2026-12-01, V2's F3 and F5 — two more things a slide
could do with every text box apart from every other). LODESTAR's painter heads the data-date
line with a TRIANGLE, 6 pt wide and 4 deep, at the top of the year row; and under the last
swimlane it writes the dated caption, a hair above the legend's rule:

* ``marker_on_text`` — that triangle (its ink: apex DOWN) on a text. ``today_gaps`` only
  breaks the LINE where a year label stands under it; the triangle stayed, its tip in the digits.
* ``caption_on_legend`` — the caption's box on the legend's RULE (a stroke along
  ``legend_y0``) or on one of the legend's symbols. The symbol of the legend's own "Data date"
  entry is a vertical stroke 8 pt tall — taller than the 6-pt chips, and the only one that
  reaches above the rule — and is modelled as that, not as a chip.

THE DATE RUNS OF A BAR (LODESTAR 2.4, D1 — the operator's ruling of 2026-12-01: "The task name
can go either on the right or the left of bar but the start day for a task should always be to
the left and the finish to the right of the bar, or inside the bar extents if necessary"). A
bar's label was ONE string, ``Name (m/d/yy - m/d/yy)`` with an en dash; a layout may now emit
the two dates as RUNS of their own (``start_label`` ... ``finish_inside``, under the fields
below) and the name alone as the label. Each run is modelled as a text OF ITS ITEM — role
``start-date`` / ``finish-date`` (:data:`DATE_ROLES`), one line at the label's size, centred on
the item's own row — and held to these rules (:data:`DATE_FAULT_KINDS`), written from the ruling
and the build contract and NOT from the layout that emits the runs (another hand wrote that):

* WHOSE BAR. A run belongs to a BAR: the item's CURRENT bar — or, for a row the slide draws
  only where it WAS and that has no current dates (a REMOVED row), its ghost bar, with the
  PRIOR dates its label has always stated. A milestone, a risk, and a row whose current side
  is not on the slide (beyond a date window's edge) have no bar of their own: a run on one is
  ``date_run_without_bar``.
* ALL OR NOTHING, AND ONCE. A bar carries both runs or neither (``date_runs_not_both``); a
  run's text is its item's own date as the slide writes one, ``m/d/yy`` (``date_run_wrong_date``
  — also when the item carries no date to hold it to); and the dates are written exactly once
  (``dates_not_once``): with the runs the label carries no date of its own beyond the item's
  name, without them it is the old label ``Name (start - finish)`` — or ``Name (date)`` for a
  bar whose two dates are one day, as the old label writes a single day — followed EXACTLY by
  that item's expected extras run and nothing else (A177's R-6: LODESTAR 2.5's selected fields
  follow the WHOLE label). The run is built HERE, from :attr:`Expect.extras` — ``" · <label>
  <value>"`` per selected field holding a value, in selection order — never by the product's
  function; an item the expectation names no run for (and every item when there is no
  expectation) carries none. With the runs, an extras value is "a date of its own" only if it
  literally holds the date text (``6/27/27``): such a value reads as the date written twice.
* WHERE. An OUTSIDE start run is end-anchored :data:`DATE_GAP` left of its bar's start edge,
  an outside finish run start-anchored that far right of its end (``date_run_not_beside_bar``);
  an INSIDE start run is start-anchored :data:`DATE_INSET` inside the bar's left end, an inside
  finish run end-anchored that far inside its right end, and neither passes the bar's other end
  (``date_run_outside_bar``); two runs inside ONE bar stand :data:`DATE_APART` apart, or they
  read as one string (``date_runs_too_close``); and no run leaves the chart area
  (``date_run_outside_chart``; the layout's ``x0`` / ``x1``, :data:`CHART_SLACK` of overhang).
  The anchor is part of the rule: every painter sets the run from that point, in its own face.
  "Passes" and "leaves" are judged to where the run ends in the WIDEST face a painter sets it
  in (:data:`LABEL_FACES` outside a bar, :data:`INSIDE_FACES` inside one), as a label's rows are.
* ON NOTHING. A run's ink on any other text is ``date_run_on_text`` — another item's label,
  run or tag, its own label, a swimlane name, a timescale label, the legend — and on any shape
  but the bar it is set inside ``date_run_on_glyph`` (another item's shape, ghost, check or
  connector, a legend symbol, its OWN check). Link shafts under it, heads and type tags over
  it are reported exactly as for a label (flag F5), and the data-date line through one needs a
  gap like a label's (``today_line_on_label``).
* WHOSE DATE (the review of 2026-12-01, applied to a run). A date beside a bar is read as that
  bar's. So an outside run never lies across its row's PRIOR ghost, never stands nearer that
  ghost than its own bar, and no run lies under the move's connector (``date_run_by_ghost``;
  a run INSIDE its own solid bar is over a ghost that bar already covers, which is no fault).
  And of the shapes at an outside run's height the nearest is its own bar
  (``date_run_nearer_other_shape``; :data:`DATE_NEARER_OTHER_SHAPE_IS_FAULT` demotes it to the
  advisory ``date_run_near_other_shape``). The contract names "beside its OWN shape" and gives
  no number for this one: it is ``label_not_by_own_shape``'s standard, taken for a run.
* THE NAME, once its dates stand beside the bar, is placed "with the bar plus its outside
  dates as the shape" (the contract): for ``label_not_by_own_shape`` an item's own date runs
  are part of what its label stands beside, or under (a run set inside the bar lies within it
  and adds nothing). Without runs that rule is unchanged.

An item that carries NO run and no dates (a slide built by hand before these fields) is judged
exactly as it was; so is every rule above on a layout whose items carry no run.

THE FINISHED PART AND THE SLACK RUN (LODESTAR 2.5 — CONTRACT D6, rulings 22 and 24; PLAN-R 1.1;
the lead's rulings A176 L-1, L-15, L-15a, L-16). A schedule's bar is shaded from its left end to
``progress_x``; the layout emits ``done_part`` (the share of the UNCUT bar its file says is done,
rounded to whole drawn days by the reader — L-15), ``progress`` (the percent the shaded bar
states) and ``progress_x``, and a Compare row's ``slack`` run. These rules
(:data:`PROGRESS_FAULT_KINDS`) are written from the rulings, NOT from the layout:

* WHERE THE SHADING ENDS (``progress_x``) is the oracle's OWN arithmetic from ``done_part`` —
  never from the percent (ruling 24: percent x length is NOT MS Project's bar), never from a date
  — on the item's own dates (a Compare row's CURRENT dates: a ghost is never shaded), the slide's
  ``t0`` / ``t1`` and the chart's ``x0`` / ``x1``, in exact fractions: ``a = X0 + (start - t0) /
  (t1 - t0) * (X1 - X0)`` in days, ``b`` the same for the finish floored to ``a + 3`` (a bar is
  never drawn under 3 pt), the span ending at ``a + part * (b - a)`` held to the bar as drawn, to
  1e-6 pt; a whole part (``>= 1``) ends EXACTLY at the drawn right end (``==``: a bar relocated
  inside a window's edge ends there, not at ``b``). No part, a milestone, a risk, a row with no
  current bar: no span.
* THE LEFT CUT, IN WHOLE DAYS (D-5, session 9's ``REVISION-D2a-L6.md`` "D-5 [L6A-12]"; L-16).
  The layout carries no window, so the oracle takes the window's left edge from ``t0``: with a
  window ``t0`` IS its first day, without one ``t0`` is a first of the month no later than any
  bar's start — so a bar is cut exactly when its start lies before ``t0``. A cut bar's done point
  is day ``k`` of its bar, ``k = part * days`` rounded half up on ``Decimal(repr(part))``; it
  shows only when ``k`` lies PAST the window's first day: a done point exactly ON that day shows
  NOTHING (no span, no legend entry) — the sixth decimal of a part never decides it.
* ``progress_field`` holds the fields to one another: a percent exactly when a span; a percent in
  ``(0, 100]``; a done part in ``(0, 1]``; no span and no done part on a milestone or a risk; no
  span without a current bar, nor outside the bar as drawn. A done part where a window hides the
  current bar is no fault (the layout keeps it: it is the item's, not the slide's).
* ``progress_legend``: ONE legend entry of kind ``progress`` exactly when some item is shaded.
  Its WORDS are not checked: they are the operator's one constant (``PROGRESS_LEGEND``).
* ``summary_shaded`` (L-1): an item whose Unique ID the caller names in ``Expect.summaries`` — a
  task the FILE marks Summary — carries no done part, no percent and no span, at any percent (MS
  Project's Gantt Chart draws no progress on a summary). The layout cannot say which item is a
  summary (its ``done_part`` is ``None`` either way), so only a caller who read the file can.
* THE DATA DATE (plan10 [P10T-02]): a span past the data-date line is what the file says (a Stop
  after the status date) — NO rule reads ``today_x`` against ``progress_x``.
* LAW 2: a missing value draws NOTHING. With no done part (a task in progress whose file stores
  no Stop, a summary, every Excel list's bar) the expected span is NONE; a percent with no span
  is ``progress_field``.
* THE SLACK RUN (``slack_text``; NUMBERS, LAW 1) follows the label's delta in the label's mono
  run — part of the label's BOX, so it is judged for overlap with the label — and reads ``DS v d``,
  ``DS v d (target)`` or ``DS v d (was p d, ±c d)``: two decimals, a minus only U+2212, the change
  always signed; ``|was + change - now| <= 0.01`` (each figure is rounded alone, so they may miss
  by one hundredth, never two); at most one ``(target)`` a slide; no run on a REMOVED row, a risk
  or a Timeline item. ``slack_legend`` (LAW 1): a run exactly when ONE ``slack`` entry, reading
  ``DS: driving slack to <name> (working days)`` with a name that is not blank (an undrawn
  target is ``Unique ID N``, never an empty name: RA-04).

The done part's shading is two shapes of its item (:data:`DONE_KINDS`), drawn right after its bar
— a ``done-span`` over the bar from its left end and, when it stops short of the bar's right end,
a 1-pt ``done-mark`` ending at ``progress_x`` — inside their own bar, which is judged, so the
overlap sweep skips them.

WHERE A TASK'S WORK STOPPED (LODESTAR 2.9 — rulings R-A193-6 to 11 and 17 to 19). A split task's
bar is its PIECES, with dots over each stop: the layout emits ``pieces``, ``dots``, ``shaded`` and
``mark`` (and ``ghost_pieces``) as finished x runs. Each piece is modelled as a ``bar`` of its item,
so every rule above holds of the pieces and not of the stops between them. These rules
(:data:`SPLIT_FAULT_KINDS`) are written from the rulings, not from the layout:

* ``split_field`` — the pieces run left to right with a stop of some width between every two (none
  closes), from the bar's own left end to its own right end, save where a date window's edge cuts a
  stop; the dots lie in the stops only, and no stop is bare: it shows dots, on one side at least of
  a text that stands in it. No piece at all is a window wholly inside a stop.
* ``split_text`` — a text on the bar's row (its label, a date, a tag) or its check stands wholly in
  ONE piece, wholly in ONE stop, or off the bar, and never on a dot. One set in the inside ink is in
  a piece; one in the outside ink is not. A date set in the stop a window's edge cuts stands
  :data:`DATE_INSET` from that edge (``date_run_outside_bar``, as inside a piece).
* ``split_shade`` — the finished runs, by the oracle's own done point (``done_part`` of the task's
  days, half up): each begins where its piece does, none lies on a stop, a piece before the done
  point is finished whole and one after it not at all; a 1-pt mark where the work done ends INSIDE a
  piece, held to that piece, and none elsewhere. A piece no wider than :data:`PIECE_FLOOR` may have
  been widened to it, so its edges are asked to that much. ``progress_x`` is empty on a split bar.
* ``split_legend`` — ONE legend entry of kind ``split`` exactly when some bar has dots, in words
  that name them: "Dotted: work stopped" (R-A193-9).

What it cannot say: whether a piece stands at its DATES — no field carries them. The tests that
read the schedule do.

FIELDS THE LAYOUT MAY ADD (read with today's behaviour as the default, so the oracle judges the
tree before and after the layout stage):

``title_pt`` / ``title_lines``, ``sub_pt`` / ``subtitle_lines``
    the size the title (subtitle) is set at and, when it wraps, its lines — line ``j`` on the
    baseline ``title_y + j * 1.2 * title_pt`` (``sub_y``, ``sub_pt``). Defaults: one line, 15 pt
    and 6.2 pt — LODESTAR's painter constants.
``items[].lines``
    a wrapped label: the lines painted INSTEAD of ``label``, line ``j`` centred on
    ``label_y + j * 1.2 * label_pt`` where ``label_y`` defaults to the item's ``y``; a delta or
    impact run follows the last line. ``items[].label_pt`` overrides the slide's ``label_pt``.
``years[].label_x``
    where the year label is CENTRED; ``None``: the band draws no label. Absent: the painters'
    old rule — centred in a band wider than 18 pt.
``today_gaps``
    ``[(y0, y1), ...]`` — the spans where every painter BREAKS the data-date line. The line on a
    text is a fault unless a gap covers that text's ink box (to a tenth of an em).
``tiers``
    the CHOSEN timeline rows (LODESTAR 2.10), drawn INSTEAD of ``years`` and ``months``: judged
    by ``timescale_oracle.py`` from a calendar of its own. Absent or empty: the usual rows.
``left_off``
    the rows the slide could not draw at the emergency floor, each named. An item the caller
    expected (:class:`Expect`) is a fault when it is neither drawn nor named there.
``items[].start_label`` / ``start_x`` / ``start_anchor`` / ``start_inside`` and
``finish_label`` / ``finish_x`` / ``finish_anchor`` / ``finish_inside``
    a bar's two DATE RUNS (LODESTAR 2.4): the text (``""``: no run), the x its anchor
    (``"start"`` | ``"end"``) holds, and whether it is set inside the bar. Absent: no run. The
    item's own dates are read from ``start`` / ``finish`` (a Timeline item) or ``current_start``
    / ``current_finish`` / ``prior_start`` / ``prior_finish`` (a Compare item), ISO or ``None``.
"""

from __future__ import annotations

import ast
import datetime as dt
import re
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from itertools import pairwise
from typing import Any

from reports import timescale_oracle
from schedule_forensics.reports import onepager_metrics as om

# ── the painter's geometry, read off lodestar_slide.js / lodestar_studio.css ──────────────────

#: Two boxes intersect when they share MORE than this, in points, on both axes — abutting boxes
#: and float dust are not an overlap.
EPS = 0.05
#: The ink box about a baseline, in em.
ASCENT, DESCENT = 0.8, 0.2
#: ``y: centre + size * 0.35`` — where every centred run's baseline sits.
BASELINE_F = 0.35
#: Line pitch in em: a swimlane's name lines (and any wrapped label, title or subtitle); a
#: CHANGE SUMMARY box's lines.
LINE_PITCH, SUMMARY_PITCH = 1.2, 1.25
#: ``.lss-title`` / ``.lss-sub``.
TITLE_PT, SUB_PT = 15.0, 6.2
#: ``.lss-year-label``: 7 px, letter-spacing 0.8 px, baseline ``year_y0 + 8.5``; drawn only in
#: a band wider than 18.
YEAR_PT, YEAR_TRACK, YEAR_DY, YEAR_MIN_BAND = 7.0, 0.8, 8.5, 18.0
#: Month labels and the strip's head sit ``mon_y1 - 3.5``.
HEAD_DY = 3.5
SUM_HEAD, SUM_HEAD_PT, SUM_HEAD_TRACK, SUM_HEAD_DX = "CHANGE SUMMARY", 5.5, 0.6, 2.0
#: A swimlane's text starts 7 pt into its column; the exporters' text box ends 1 pt short of
#: the column's edge (``col_w - 8`` wide) — that box is the name's CELL.
LANE_TEXT_DX, LANE_CELL_INSET = 7.0, 1.0
#: A summary line starts 2.5 pt into its box and is held 2.5 pt short of its far edge.
SUMMARY_DX = 2.5
#: ``.lss-badge``: letter-spacing 0.4 px, the text 1.6 pt into its filled box.
BADGE_TRACK, BADGE_PAD = 0.4, 1.6
#: ``.lss-dd text``.
CAPTION_PT = 6.0
#: A legend entry: a 10 x 6 symbol centred 2.5 pt above the text's baseline, the text 13 pt in.
LEGEND_SYM_W, LEGEND_SYM_H, LEGEND_SYM_DY, LEGEND_TEXT_DX = 10.0, 6.0, 2.5, 13.0
#: Stroke widths: the data-date line, a slip / pull-in connector, a logic link's shaft.
TODAY_W, MOVE_W, SHAFT_W = 1.0, 0.9, 0.8
#: The dotted line over a stop (LODESTAR 2.9), on the bar's centre line.
DOTS_W = 1.0
#: The data-date marker's triangle (``dataDate`` in the painter): ``x - 3 .. x + 3`` along
#: ``year_y0``, its apex 4 pt below.
MARK_HALF, MARK_DEPTH = 3.0, 4.0
#: The legend's rule: a stroke along ``legend_y0`` from the name column's left edge to the
#: slide's right content edge — 0.6 px in LODESTAR (``.lss-rule``), 0.7 pt in the two
#: exporters; the wider is judged.
RULE_W = 0.7
#: The legend's "Data date" symbol: a vertical stroke ``cy - 4 .. cy + 4`` at the middle of the
#: 10-pt symbol cell (every painter's), as wide as the exporters draw it (1.5 pt).
LEGEND_TODAY_HALF, LEGEND_TODAY_W = 4.0, 1.5

#: The halo of an OUTSIDE label: the painter strokes it in the slide's ground,
#: ``"stroke-width": (0.42 * L.label_pt)`` — half of that stands outside the ink, all round.
HALO = 0.21
#: The most EMPTY SLIDE between the ink of a shape's row and the halo of a label set on rows of
#: its own under it (``label_far_under_shape``): the 3 pt a label keeps from the shape it stands
#: beside, and a point for a row whose own tallest thing is a tag or a text rather than a shape.
UNDER_AIR = 4.0

# ── flags (one constant each, cheap to reverse — the contract's own convention) ───────────────

#: The data-date line through a MONTH or YEAR label is a fault like the line through an item
#: label (``today_line_on_text``). The contract's amendment names item labels only; the
#: operator's sentence ("information ... overlap other information") does not stop at them, and
#: a gap in ``today_gaps`` settles either. ``False`` demotes it to the advisory report.
TODAY_LINE_ON_HEADER_IS_FAULT = True
#: A shape of ANOTHER item nearer an outside date run than the run's own bar is a fault
#: (``date_run_nearer_other_shape``) — the standard ``label_not_by_own_shape`` sets for a label,
#: taken for a run; the build contract says "beside its OWN shape" and names no number for it.
#: ``False`` demotes it to the advisory ``date_run_near_other_shape``.
DATE_NEARER_OTHER_SHAPE_IS_FAULT = True

# ── the date runs of a bar (LODESTAR 2.4, D1: the operator's ruling of 2026-12-01) ────────────

#: The two runs' roles: ``("start-date", n)`` is the n-th start run in painter order — the
#: items' order, at most one a bar — and a painter's role map names its class for each.
START_ROLE, FINISH_ROLE = "start-date", "finish-date"
#: ... and a chosen timeline row's label (LODESTAR 2.10): the n-th, row by row from the top.
TIER_ROLE = "tier"
DATE_ROLES: tuple[str, ...] = (START_ROLE, FINISH_ROLE)
#: An OUTSIDE run's distance from its own bar's edge (the contract's flag G3: a logic link's
#: 4.2-pt head fits in the gap, 0.8 pt clear of the date).
DATE_GAP = 5.0
#: An INSIDE run's distance inside its own bar's end, and the least two runs inside ONE bar
#: stand apart (the contract's "2-pt pads, 4 pt between two inside runs").
DATE_INSET, DATE_APART = 2.0, 4.0
#: The tolerance those three distances are held to, in points: float dust and a renderer's own
#: rounding (LibreOffice sets a deck in 1/100 mm, 0.028 pt) — a fiftieth of the gap, and an
#: eighth of the 0.8 pt by which that gap clears a link's head.
DATE_TOL = 0.1
#: How far past the chart's own edge a run may reach (the contract's ``>= x0 - 1`` and
#: ``<= x1 + 1``, the margin a label has always been placed with).
CHART_SLACK = 1.0
#: The faces a text set INSIDE a bar is painted in: IBM Plex Sans 400 (LODESTAR's inside label
#: keeps its weight: ``.lss-label.is-in`` changes the fill only) and Helvetica-Bold (the PDF;
#: the deck sets it bold too). Outside a bar: :data:`LABEL_FACES`. A date is digits and
#: slashes, which Plex sets wider than either Helvetica (0.600 and 0.383 em against 0.556 and
#: 0.278) — the widest face is asked all the same, never assumed.
INSIDE_FACES = (om.SANS_400, om.HELVETICA_BOLD)

#: What a date run is held to (the module docstring, "THE DATE RUNS OF A BAR").
DATE_FAULT_KINDS: tuple[str, ...] = (
    "date_run_without_bar",  # a milestone, a risk or a row with no bar on the slide carries a run
    "date_runs_not_both",  # a bar carries exactly one of its two runs
    "date_run_wrong_date",  # a run's text is not its item's own date as m/d/yy
    "dates_not_once",  # runs AND a label that still carries the dates, or neither
    "date_run_not_beside_bar",  # an outside run not end-/start-anchored DATE_GAP from its bar
    "date_run_outside_bar",  # an inside run not at its bar's own end, or passing the other end
    "date_runs_too_close",  # two runs inside one bar less than DATE_APART apart
    "date_run_outside_chart",  # a run's ink leaves the chart area
    "date_run_on_text",  # a run's ink on another text (a link's type tag is an advisory)
    "date_run_on_glyph",  # a run's ink on a shape that is not the bar it is set inside
    "date_run_by_ghost",  # a run across or nearer its PRIOR ghost, or under the move's connector
    "date_run_nearer_other_shape",  # another item's shape nearer an outside run than its own bar
)

# ── the finished part and the slack run (LODESTAR 2.5: the module docstring) ───────────────────

#: What the finished part of a bar, its legend entry, the slack run and its legend entry are held
#: to (the module docstring, "THE FINISHED PART AND THE SLACK RUN").
PROGRESS_FAULT_KINDS: tuple[str, ...] = (
    "progress_field",  # the progress fields disagree with one another, or sit where none may
    "progress_x",  # the span does not end where the done part, the dates and the scale say
    "progress_legend",  # a shaded bar and no "progress" entry, or the entry and nothing shaded
    "summary_shaded",  # an item the FILE marks Summary carries a finished part (L-1)
    "slack_text",  # a slack run not as written, off by more than 0.01, or where none may be
    "slack_legend",  # a run and not exactly one slack entry, or an entry with no name
)
#: The two shapes the shading is drawn as, inside their own bar (the overlap sweep skips them).
DONE_KINDS: tuple[str, ...] = ("done-span", "done-mark")
#: A bar is never drawn under 3 pt: the uncut bar's end is ``max(x(finish), a + BAR_FLOOR)``.
BAR_FLOOR = 3
#: The done MARK: the thin line where "done" ends (ruling 22), this wide, ending at the span's end.
DONE_MARK_W = 1.0
#: How far the span's end may lie from the oracle's own, in points (a whole bar: exactly).
PROGRESS_TOL = Fraction(1, 10**6)
#: A slack run: ``DS v d``, ``DS v d (target)`` or ``DS v d (was p d, ±c d)`` — two decimals, a
#: minus only U+2212 (never the ASCII hyphen), the change always signed.
SLACK_RUN = re.compile(
    "^DS (\u2212?[0-9]+\\.[0-9]{2}) d"
    "( \\(target\\)| \\(was (\u2212?[0-9]+\\.[0-9]{2}) d, ([+\u2212][0-9]+\\.[0-9]{2}) d\\))?$"
)
#: How far ``was + change`` may miss ``now``: each is rounded to two decimals ALONE.
SLACK_TOL = Decimal("0.01")
#: The slack legend entry's words; the name must not be blank.
SLACK_LEGEND = re.compile("^DS: driving slack to (.+) \\(working days\\)$")
#: A Compare row's status when only its ghost is drawn (the oracle reads the layout's word).
REMOVED_STATUS = "removed"

# ── a split bar (LODESTAR 2.9: the module docstring, WHERE A TASK'S WORK STOPPED) ──────────────

SPLIT_FAULT_KINDS: tuple[str, ...] = (
    "split_field",  # pieces out of order, touching, not at the bar's own ends, or dots on a piece
    "split_text",  # a text or a check across the edge of a piece, or dots under one
    "split_shade",  # a finished run on a stop, off its piece's start, or not ending at the Stop
    "split_legend",  # dots and no "Dotted: work stopped" entry, or the entry and no dots
)
#: The most a short piece is widened to: past this a piece stands exactly at its dates.
PIECE_FLOOR = 3.0

FAULT_KINDS: tuple[str, ...] = (
    "off_slide",  # a text's ink box leaves the slide
    "shape_off_slide",  # a bar, diamond, triangle, ghost, check or connector leaves the slide
    "shape_outside_band",  # an item's shape is not inside its own swimlane's band
    "text_on_text",  # two texts' ink boxes intersect
    "label_on_glyph",  # a text lies on a shape that is not its own
    "lane_line_outside_gutter",  # a swimlane line runs past its cell in the name column
    "lane_block_outside_band",  # a swimlane's lines are taller than its band
    "lane_name_cut",  # the lines do not spell the swimlane's whole name
    "lane_name_broken_word",  # a word broken across lines although it fits one
    "band_below_legend",  # a band (or its summary box) passes the legend's rule
    "bands_overlap",  # two bands share height
    "legend_above_rule",  # a legend entry sits above the legend's own rule
    "legend_lane_cut",  # a legend chip does not carry a swimlane's whole name
    "label_cut",  # a label does not carry its item's whole name (or its lines do not spell it)
    "ellipsis",  # an emitted string was cut with an ellipsis
    "summary_outside_box",  # a CHANGE SUMMARY line leaves its box
    "today_line_on_label",  # the data-date line crosses an item label or tag box, no gap declared
    "today_line_on_text",  # ... or a month / year label (TODAY_LINE_ON_HEADER_IS_FAULT)
    "item_missing",  # an expected row is neither drawn nor named in ``left_off``
    "lane_not_operators",  # a band's name is not a spelling the operator's list carries
    "title_cut",  # the painted title is not the title that was asked for
    "label_not_by_own_shape",  # a label nearer its PRIOR ghost / another item's shape than its own
    "label_row_shared",  # a label on rows of its own shares their height with another item's shape
    "label_far_under_shape",  # a label on rows of its own begins far under its shape's row
    "marker_on_text",  # the data-date marker's triangle lies on a text (a year label)
    "caption_on_legend",  # the data-date caption lies on the legend's rule or on a legend symbol
    *DATE_FAULT_KINDS,  # a bar's two date runs (LODESTAR 2.4)
    *PROGRESS_FAULT_KINDS,  # the finished part and the slack run (LODESTAR 2.5)
    *SPLIT_FAULT_KINDS,  # a split bar's pieces, dots, texts and shading (LODESTAR 2.9)
    *timescale_oracle.TIER_FAULT_KINDS,  # the chosen timeline rows (LODESTAR 2.10)
)
ADVISORY_KINDS: tuple[str, ...] = (
    "link_shaft_on_text",  # F5: a logic link's shaft passes behind a text
    "link_head_on_text",  # F5: a logic link's arrowhead lies on a text
    "link_tag_on_text",  # F5: a relationship tag (SS / FF / SF) lies on a text
    "link_tag_on_glyph",  # F5: ... or on a shape
    "link_tag_off_slide",  # F5: ... or leaves the slide
    "today_line_on_link_tag",  # F5: the data-date line crosses a relationship tag
    "today_line_on_header",  # only when TODAY_LINE_ON_HEADER_IS_FAULT is off
    "label_on_own_glyph",  # an outside label touches its own ghost, connector, check or shape
    "inside_overflow",  # a label flagged ``inside`` is wider than its own bar
    "reserve_short",  # the layout reserved less width than the text's ink (label_w, badge_w, w)
    "date_run_near_other_shape",  # only when DATE_NEARER_OTHER_SHAPE_IS_FAULT is off
)


@dataclass(frozen=True)
class Box:
    """One painted text: ``role`` and ``n`` (its ordinal among that role, in painter order)
    name it for a browser to match — ``.lss-label`` number ``n`` is ``("label", n)``."""

    role: str
    n: int
    text: str
    x0: float
    y0: float
    x1: float
    y1: float
    owner: str
    pt: float
    face: str


@dataclass(frozen=True)
class Glyph:
    """One painted shape, by its bounding box. ``kind`` is what it is (bar | diamond | triangle |
    ghost | check | connector | legend | rule | marker | done-span | done-mark); ``form`` how its
    ink fills that box — a ``rect``, a ``diamond`` (the rhombus inscribed in it), a ``triangle``
    (apex up, as a risk is drawn), a ``tip`` (apex DOWN, as the data-date marker is) or a
    ``disc`` — so a text beside a diamond's empty corner is not called an overlap."""

    kind: str
    owner: str
    x0: float
    y0: float
    x1: float
    y1: float
    form: str = "rect"


@dataclass(frozen=True)
class Fault:
    kind: str
    where: str
    detail: str

    def __str__(self) -> str:
        return f"{self.kind} [{self.where}] {self.detail}"


#: One item's selected extra fields with a value, ``(label, value)`` in selection order (R-6).
Run = tuple[tuple[str, str], ...]


def extras_run(run: Run) -> str:
    """The text a label carries for ``run`` after its whole label (A177's R-6), written HERE from
    the case's own fields and values: ``" · <label> <value>"`` per field, in order, a field whose
    value is empty skipped."""
    return "".join(f" \u00b7 {label} {value}" for label, value in run if value)


@dataclass(frozen=True)
class Expect:
    """What the operator's data says must be on the slide: the swimlane names as the list spells
    them, every row as ``(swimlane, name)``, and the slide's title as it was asked for."""

    lanes: tuple[str, ...] = ()
    items: tuple[tuple[str, str], ...] = ()
    #: the title the caller asked for ("" = not checked): the painted line(s) must spell it
    title: str = ""
    #: LODESTAR 2.5 — the UNIQUE IDs (``uid``) of the drawn items the FILE marks Summary: never
    #: shaded at any percent (A176's L-1). By Unique ID, never by name (a name can repeat). The
    #: layout cannot say which item is a summary (its ``done_part`` is ``None`` either way), so
    #: the caller, who read the file, does.
    summaries: tuple[str, ...] = ()
    #: LODESTAR 2.5 (A177's R-6) — the extras run a bar's label ends with when it has NO date runs:
    #: per drawn item, by its INDEX in the layout's ``items`` (its identity on this slide — two
    #: rows sharing swimlane AND name never share one: R-7's lesson), the runs it may carry, each
    #: the SELECTED fields holding a value as ``(label, value)`` in selection order. One run as a
    #: rule; more only where the caller cannot say which of two namesakes is whose (the deck
    #: oracle's d.14 then matches them). An item not named carries none. Built from the CASE.
    extras: tuple[tuple[int, tuple[Run, ...]], ...] = ()


@dataclass(frozen=True)
class DateRun:
    """One date run AS THE LAYOUT EMITS IT: its role, its text, the x its ``anchor`` holds
    (``None``: the layout gave it none) and whether it is set inside the bar. Its BOX is the
    text of that role and owner in :attr:`Scene.texts` — the model's, or a painter's measured."""

    role: str
    text: str
    x: float | None
    anchor: str
    inside: bool


@dataclass(frozen=True)
class Dated:
    """What the date-run rules judge of one item: ``bar``, the x-extent of the bar its runs
    belong to (``None``: it has none, and ``what`` says why); its own dates as the slide writes
    them (``None``: the layout carries none); its label as emitted; and its runs."""

    owner: str
    #: ...with the % complete after it, where the item has one (LODESTAR 2.10)
    name: str
    label: str
    #: ``"bar"``, ``"ghost bar"`` (a REMOVED row's — its only shape), or the reason for no bar
    what: str
    bar: tuple[float, float] | None
    start: str | None
    finish: str | None
    runs: tuple[DateRun, ...] = ()
    #: a split bar's pieces (LODESTAR 2.9; ``None``: one solid bar)
    pieces: tuple[tuple[float, float], ...] | None = None


@dataclass(frozen=True)
class Shading:
    """What the finished-part and slack rules judge of one item, AS THE LAYOUT EMITS IT: the
    shape its shading belongs to (``x0`` / ``x1``, ``None``: no current bar) and its own dates as
    ISO text (a Compare row's CURRENT dates), its ``progress`` / ``progress_x`` / ``done_part``
    and its slack run."""

    owner: str
    name: str
    uid: str
    #: a Compare row (it carries its dates by side), not a Timeline item
    compare: bool
    milestone: bool
    risk: bool
    removed: bool
    x0: float | None
    x1: float | None
    start: str | None
    finish: str | None
    progress: float | None
    progress_x: float | None
    done_part: float | None
    slack: str
    #: LODESTAR 2.9 — the CURRENT bar's pieces, dots, finished runs and mark as emitted
    #: (``pieces`` ``None``: a solid bar), and the prior ghost's extent and pieces
    pieces: tuple[tuple[float, float], ...] | None = None
    dots: tuple[tuple[float, float], ...] = ()
    shaded: tuple[tuple[float, float], ...] = ()
    mark: tuple[float, float] | None = None
    ghost: tuple[float, float] | None = None
    ghost_pieces: tuple[tuple[float, float], ...] | None = None


@dataclass
class Scene:
    """A slide as boxes: what :func:`faults` judges. Build one with :func:`scene`; a proof from
    another painter (poppler's boxes of the PDF, LibreOffice's of the deck) may replace
    ``texts`` and judge the result with :func:`judge`."""

    w: float
    h: float
    texts: list[Box] = field(default_factory=list)
    glyphs: list[Glyph] = field(default_factory=list)
    #: per swimlane: (index, name, lines, cell x0, cell x1, band y0, band y1, name size)
    lanes: list[tuple[int, str, list[str], float, float, float, float, float]] = field(
        default_factory=list
    )
    #: per summary box: (index, x0, x1, y0, y1)
    summaries: list[tuple[int, float, float, float, float]] = field(default_factory=list)
    legend_y0: float = 0.0
    #: the data-date line (x, y0, y1) and the spans where the layout says it is broken
    today: tuple[float, float, float] | None = None
    today_gaps: list[tuple[float, float]] = field(default_factory=list)
    #: per moved item: its connector's ``(tail x, head x)`` — the head is where the item now is
    moved_to: dict[str, tuple[float, float]] = field(default_factory=dict)
    #: per item: its row's centre line (the ``y`` its shapes are drawn about)
    row_y: dict[str, float] = field(default_factory=dict)
    #: the furthest under its centre line a row of this slide draws a SHAPE: half the slide's
    #: bar height and diamond size, or half the tallest bar, diamond, triangle, ghost or check
    #: actually drawn when one is taller
    row_ink: float = 0.0
    #: per link: shaft segments and the head's bounding box, as (owner, x0, y0, x1, y1)
    shafts: list[tuple[str, float, float, float, float]] = field(default_factory=list)
    heads: list[tuple[str, float, float, float, float]] = field(default_factory=list)
    #: per item: (index, name, lane, label text as painted, inside, its own bar's x-extent)
    items: list[tuple[int, str, int, str, bool, tuple[float, float] | None]] = field(
        default_factory=list
    )
    #: per item: its label's lines when the layout wrapped it, with the label they must spell
    wrapped: list[tuple[int, str, list[str]]] = field(default_factory=list)
    #: (where, reserved width, the box it reserved for) — the layout's own width claims
    reserves: list[tuple[str, float, Box]] = field(default_factory=list)
    legend_lanes: list[str] = field(default_factory=list)
    title_lines: list[str] = field(default_factory=list)
    left_off: list[str] = field(default_factory=list)
    #: every string the layout emitted, with where: the ellipsis rule reads these
    strings: list[tuple[str, str]] = field(default_factory=list)
    operator_strings: list[str] = field(default_factory=list)
    #: the chart area's x-extent (the layout's ``x0`` / ``x1``): what a date run stays inside
    chart: tuple[float, float] = (float("-inf"), float("inf"))
    #: per item, in the items' order: what the date-run rules judge
    dated: list[Dated] = field(default_factory=list)
    #: LODESTAR 2.5 — per item, in the items' order: what the finished-part and slack rules judge;
    #: the slide's plotted span (``t0`` / ``t1``, ISO; ``None``: the layout carries none) and its
    #: legend entries as ``(kind, label)``
    shading: list[Shading] = field(default_factory=list)
    t0: str | None = None
    t1: str | None = None
    legend: list[tuple[str, str]] = field(default_factory=list)
    #: LODESTAR 2.10 — the layout itself where it carries CHOSEN timeline rows (``tiers``), for
    #: :func:`~reports.timescale_oracle.tier_faults`; ``None``: the usual years over months
    chosen: Any = None


# ── reading a layout (the dataclass or its JSON) ──────────────────────────────────────────────


_ABSENT: Any = object()


def _get(obj: Any, name: str, default: Any = None) -> Any:
    if isinstance(obj, Mapping):
        return obj.get(name, default)
    return getattr(obj, name, default)


def _num(obj: Any, name: str, default: float) -> float:
    value = _get(obj, name)
    return float(default if value is None else value)


def _ink(baseline: float, pt: float) -> tuple[float, float]:
    return baseline - ASCENT * pt, baseline + DESCENT * pt


def _mdy(iso: Any) -> str | None:
    """An ISO date as the slide writes one — ``9/1/26``: the month and the day unpadded, a
    two-digit year (ADR-0545, D4) for 2000-2068 and FOUR digits for any other year (LODESTAR
    2.7, build 2, debt B: the operator's rule — ``8/2/2102``, ``3/1/1975``, ``3/1/0026``; verify
    F7, lead A189's ruling: the two-digit window is the 1969-2068 pivot's own, so ``3/1/2075``) —
    or ``None`` for anything that is not a date. Written here from the rule, never the
    product's. FIXER NOTE (F7): the window's end moved from 2099 to 2068 with the rule."""
    try:
        day = dt.date.fromisoformat(str(iso))
    except ValueError:
        return None
    year = f"{day.year % 100:02d}" if 2000 <= day.year <= 2068 else f"{day.year:04d}"
    return f"{day.month}/{day.day}/{year}"


#: A Compare item carries its dates by side; a Timeline item carries ``start`` / ``finish``.
_COMPARE_DATES = ("current_start", "current_finish", "prior_start", "prior_finish")


def _dates_of(p: Any) -> tuple[tuple[Any, Any], tuple[Any, Any]]:
    """An item's CURRENT and PRIOR ``(start, finish)`` as the layout carries them."""
    if any(_get(p, key, _ABSENT) is not _ABSENT for key in _COMPARE_DATES):
        current = (_get(p, "current_start"), _get(p, "current_finish"))
        return current, (_get(p, "prior_start"), _get(p, "prior_finish"))
    return (_get(p, "start"), _get(p, "finish")), (None, None)


def _dated(
    p: Any,
    owner: str,
    name: str,
    label: str,
    bar: tuple[float, float] | None,
    runs: tuple[DateRun, ...],
) -> Dated:
    """Which bar an item's date runs belong to and the dates they must read (the module
    docstring, WHOSE BAR). ``bar`` is the item's CURRENT bar as drawn, ``None`` when its
    current shape is a diamond, a triangle or not on the slide."""
    current, prior = _dates_of(p)
    what, own, dates = "a row whose current side is not on the slide", None, (None, None)
    gx0 = _get(p, "ghost_x0")
    if _get(p, "kind", "item") == "risk":
        what = "a risk"
    elif _get(p, "x0") is not None:
        what = "a milestone"
        if bar is not None:
            what, own, dates = "bar", bar, current
    elif gx0 is not None and _get(p, "arrow_x0") is None:
        # where it WAS is all the slide draws of it, and no connector says where it went
        if _get(p, "ghost_milestone"):
            what = "a milestone"
        elif current[1] is None:  # a REMOVED row: its ghost is its bar, its dates the prior's
            gx1 = _num(p, "ghost_x1", float(gx0))
            what, own, dates = "ghost bar", (min(gx0, gx1), max(gx0, gx1)), prior
    pieces = _runs(p, "pieces") if what == "bar" else None
    # LODESTAR 2.10: the % complete is part of the name's text (its value is percent_oracle's)
    name = " ".join([name, str(_get(p, "percent_label", "") or "")]).rstrip()
    return Dated(owner, name, label, what, own, _mdy(dates[0]), _mdy(dates[1]), runs, pieces)


def _opt(obj: Any, name: str) -> float | None:
    value = _get(obj, name)
    return None if value is None else float(value)


def _shading(p: Any, owner: str, name: str, slack: str) -> Shading:
    """One item's finished-part fields and slack run, read as emitted (the module docstring,
    THE FINISHED PART AND THE SLACK RUN): a Compare row's dates are its CURRENT side's."""
    compare = any(_get(p, key, _ABSENT) is not _ABSENT for key in _COMPARE_DATES)
    (start, finish), _prior = _dates_of(p)
    return Shading(
        owner,
        name,
        str(_get(p, "uid", "") or ""),
        compare,
        bool(_get(p, "milestone")),
        _get(p, "kind", "item") == "risk",
        compare and _get(p, "status") == REMOVED_STATUS,
        _opt(p, "x0"),
        _opt(p, "x1"),
        None if start is None else str(start),
        None if finish is None else str(finish),
        _opt(p, "progress"),
        _opt(p, "progress_x"),
        _opt(p, "done_part"),
        slack,
        _runs(p, "pieces"),
        _runs(p, "dots") or (),
        _runs(p, "shaded") or (),
        (_runs(p, "mark", one=True) or (None,))[0],
        None if _opt(p, "ghost_x0") is None else (_num(p, "ghost_x0", 0), _num(p, "ghost_x1", 0)),
        _runs(p, "ghost_pieces"),
    )


def _runs(p: Any, key: str, *, one: bool = False) -> tuple[tuple[float, float], ...] | None:
    """A field that lists x runs (``one``: that is a single run), ``None`` where it says none."""
    got = _get(p, key)
    if got is None:
        return None
    return tuple((float(a), float(b)) for a, b in ([got] if one else got))


class _Builder:
    def __init__(self, layout: Any, measured: Mapping[tuple[str, int], tuple[float, float]] | None):
        self.lay = layout
        self.measured = dict(measured or {})
        self.count: Counter[str] = Counter()
        self.sc = Scene(w=_num(layout, "w", 960.0), h=_num(layout, "h", 540.0))

    def text(
        self,
        role: str,
        text: str,
        x: float,
        baseline: float,
        pt: float,
        face: str,
        owner: str,
        *,
        anchor: str = "start",
        track: float = 0.0,
        extra: str = "",
        where: str = "",
    ) -> Box | None:
        """One painted run: ``text`` in ``face`` and, after it, ``extra`` in the mono face (a
        label's delta or impact run is a ``tspan`` of the same ``<text>``)."""
        n = self.count[role]
        self.count[role] += 1
        self.sc.strings.append((where or f"{role}:{n}", text + (f" {extra}" if extra else "")))
        if not text and not extra:
            return None
        width = om.text_width(text, pt, face, track=track)
        if extra:
            width += om.text_width(f" {extra}", pt, om.MONO)
        x0 = x - width if anchor == "end" else x - width / 2 if anchor == "middle" else x
        x1 = x0 + width
        if (role, n) in self.measured:
            x0, x1 = self.measured[(role, n)]
        y0, y1 = _ink(baseline, pt)
        box = Box(role, n, text + (f" {extra}" if extra else ""), x0, y0, x1, y1, owner, pt, face)
        self.sc.texts.append(box)
        return box

    def glyph(
        self, kind: str, owner: str, x0: float, y0: float, x1: float, y1: float, form: str = "rect"
    ) -> None:
        box = (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        self.sc.glyphs.append(Glyph(kind, owner, *box, form))


def _lines_of(layout: Any, lines_field: str, text: str) -> list[str]:
    lines = _get(layout, lines_field)
    if lines:
        return [str(s) for s in lines]
    return [text] if text else []


def scene(
    layout: Any, measured: Mapping[tuple[str, int], tuple[float, float]] | None = None
) -> Scene:
    """``layout`` (a ``Layout`` / ``CompareLayout`` or its JSON) as the boxes LODESTAR's painter
    draws. ``measured`` replaces the x-extent of the text ``(role, n)`` with one a browser
    measured; everything else — every y, every shape — is the layout's own fields."""
    b = _Builder(layout, measured)
    sc, lay = b.sc, layout
    col_x0, col_x1 = _num(lay, "lane_col_x0", 14.0), _num(lay, "lane_col_x1", 108.0)
    label_pt = _num(lay, "label_pt", 0.0)
    bar_h, ms = _num(lay, "bar_h", 0.0), _num(lay, "ms", 0.0)
    year_y0, mon_y1 = _num(lay, "year_y0", 0.0), _num(lay, "mon_y1", 0.0)
    lanes_y1 = _num(lay, "lanes_y1", 0.0)
    sc.chart = (_num(lay, "x0", 0.0), _num(lay, "x1", sc.w))
    sc.legend_y0 = _num(lay, "legend_y0", sc.h)
    t0, t1 = _get(lay, "t0"), _get(lay, "t1")
    sc.t0, sc.t1 = (None if t0 is None else str(t0)), (None if t1 is None else str(t1))
    title, subtitle = str(_get(lay, "title", "") or ""), str(_get(lay, "subtitle", "") or "")
    sc.operator_strings += [
        str(_get(lay, "prior_source", "") or ""),
        str(_get(lay, "current_source", "") or ""),
    ]

    # ── title, subtitle ──
    title_pt, sub_pt = _num(lay, "title_pt", TITLE_PT), _num(lay, "sub_pt", SUB_PT)
    sc.title_lines = _lines_of(lay, "title_lines", title)
    for j, line in enumerate(sc.title_lines):
        y = _num(lay, "title_y", 24.0) + j * LINE_PITCH * title_pt
        b.text("title", line, col_x0, y, title_pt, om.DISPLAY_600, "frame")
    for j, line in enumerate(_lines_of(lay, "subtitle_lines", subtitle)):
        y = _num(lay, "sub_y", 35.0) + j * LINE_PITCH * sub_pt
        b.text("subtitle", line, col_x0, y, sub_pt, om.MONO, "frame")

    # ── the timescale: the chosen rows (LODESTAR 2.10) where there are any, INSTEAD of the usual ──
    sc.chosen = lay if _get(lay, "tiers") else None
    for lb in timescale_oracle.labels(lay):
        b.text(
            TIER_ROLE,
            lb.text,
            lb.x,
            lb.base,
            lb.pt,
            om.MONO,
            lb.owner,
            anchor=lb.anchor,
            track=lb.track,
        )
    for band in () if sc.chosen else _get(lay, "years", ()) or ():
        x0, x1 = _num(band, "x0", 0.0), _num(band, "x1", 0.0)
        at = _get(band, "label_x", _ABSENT)
        if at is _ABSENT:  # a layout from before the field: the painters' own old rule
            at = (x0 + x1) / 2 if x1 - x0 > YEAR_MIN_BAND else None
        if at is not None:
            b.text(
                "year",
                str(_get(band, "label", "")),
                float(at),
                year_y0 + YEAR_DY,
                YEAR_PT,
                om.MONO,
                "frame",
                anchor="middle",
                track=YEAR_TRACK,
            )
    month_pt = _num(lay, "month_pt", 6.5)
    for tick in () if sc.chosen else _get(lay, "months", ()) or ():
        label = str(_get(tick, "label", "") or "")
        if label:
            x = _num(tick, "label_x", 0.0)
            b.text("month", label, x, mon_y1 - HEAD_DY, month_pt, om.MONO, "frame", anchor="middle")
    summaries = _get(lay, "summaries")
    if summaries is not None:
        x = _num(lay, "summary_x0", 0.0) + SUM_HEAD_DX
        b.text(
            "summary-head",
            SUM_HEAD,
            x,
            mon_y1 - HEAD_DY,
            SUM_HEAD_PT,
            om.MONO,
            "frame",
            track=SUM_HEAD_TRACK,
        )

    # ── the swimlanes ──
    lanes = list(_get(lay, "lanes", ()) or ())
    for i, ln in enumerate(lanes):
        name, lines = str(_get(ln, "name", "")), [str(s) for s in _get(ln, "lines", ()) or ()]
        pt, y0, y1 = _num(ln, "name_pt", 0.0), _num(ln, "y0", 0.0), _num(ln, "y1", 0.0)
        sc.operator_strings.append(name)
        sc.lanes.append(
            (i, name, lines, col_x0 + LANE_TEXT_DX, col_x1 - LANE_CELL_INSET, y0, y1, pt)
        )
        top = (y0 + y1) / 2 - (len(lines) - 1) * LINE_PITCH * pt / 2
        for j, line in enumerate(lines):
            baseline = top + j * LINE_PITCH * pt + BASELINE_F * pt
            b.text("lane-name", line, col_x0 + LANE_TEXT_DX, baseline, pt, om.SANS_600, f"lane:{i}")
    for i, s in enumerate(summaries or ()):
        lines, pt = [str(v) for v in _get(s, "lines", ()) or ()], _num(s, "pt", 0.0)
        x0, x1 = _num(s, "x0", 0.0), _num(s, "x1", 0.0)
        y0, y1 = _num(s, "y0", 0.0), _num(s, "y1", 0.0)
        sc.summaries.append((i, x0, x1, y0, y1))
        top = (y0 + y1) / 2 - (len(lines) - 1) * SUMMARY_PITCH * pt / 2
        for j, line in enumerate(lines):
            baseline = top + j * SUMMARY_PITCH * pt + BASELINE_F * pt
            b.text("summary", line, x0 + SUMMARY_DX, baseline, pt, om.MONO, f"summary:{i}")

    # ── the items ──
    head = _num(lay, "arrow_head", 0.0)
    sc.row_ink = max(bar_h, ms) / 2
    for i, p in enumerate(_get(lay, "items", ()) or ()):
        owner, y = f"item:{i}", _num(p, "y", 0.0)
        sc.row_y[owner] = y
        name, risk = str(_get(p, "name", "")), _get(p, "kind", "item") == "risk"
        sc.operator_strings.append(name)
        bar: tuple[float, float] | None = None
        gx0 = _get(p, "ghost_x0")
        if gx0 is not None:
            if _get(p, "ghost_milestone"):
                half = (_num(p, "ghost_ms", 0.0) or ms) / 2
                b.glyph("ghost", owner, gx0 - half, y - half, gx0 + half, y + half, "diamond")
            else:  # one outline, or one a piece (none where a window lies inside a stop)
                was = _runs(p, "ghost_pieces")
                for u, v in ((gx0, _num(p, "ghost_x1", gx0)),) if was is None else was:
                    b.glyph("ghost", owner, u, y - bar_h / 2, v, y + bar_h / 2)
        ax0 = _get(p, "arrow_x0")
        if ax0 is not None:
            # the connector: a 0.9-pt line and, at its far end, a head as long as it is tall
            ay, ax1 = _num(p, "arrow_y", y), _num(p, "arrow_x1", ax0)
            b.glyph("connector", owner, ax0, ay - MOVE_W / 2, ax1, ay + MOVE_W / 2)
            back = ax1 - head if ax1 >= ax0 else ax1 + head
            b.glyph("connector", owner, back, ay - head / 2, ax1, ay + head / 2)
            sc.moved_to[owner] = (float(ax0), ax1)
        px0 = _get(p, "x0")
        if px0 is not None:
            if risk or _get(p, "milestone"):
                half = (_num(p, "ms", 0.0) or ms) / 2
                kind = "triangle" if risk else "diamond"
                b.glyph(kind, owner, px0 - half, y - half, px0 + half, y + half, kind)
            else:
                px1 = _num(p, "x1", px0)
                worked = _runs(p, "pieces")
                for u, v in ((px0, px1),) if worked is None else worked:
                    b.glyph("bar", owner, u, y - bar_h / 2, v, y + bar_h / 2)
                for u, v in _runs(p, "dots") or ():
                    b.glyph("dots", owner, u, y - DOTS_W / 2, v, y + DOTS_W / 2)
                for u, v in _runs(p, "shaded") or ():
                    b.glyph("done-span", owner, u, y - bar_h / 2, v, y + bar_h / 2)
                for u, v in _runs(p, "mark", one=True) or ():
                    b.glyph("done-mark", owner, u, y - bar_h / 2, v, y + bar_h / 2)
                bar = (min(px0, px1), max(px0, px1))
                # LODESTAR 2.5: its finished part, RIGHT AFTER the bar — so the bar stays the
                # item's first shape wherever a rule names the first one it meets
                done_x = _get(p, "progress_x")
                if done_x is not None:
                    dx = float(done_x)
                    b.glyph("done-span", owner, px0, y - bar_h / 2, dx, y + bar_h / 2)
                    if dx < px1:
                        mark0 = max(float(px0), dx - DONE_MARK_W)
                        b.glyph("done-mark", owner, mark0, y - bar_h / 2, dx, y + bar_h / 2)
        if _get(p, "done") and _get(p, "done_x") is not None:
            cx, r = _num(p, "done_x", 0.0), _num(p, "done_r", 0.0)
            b.glyph("check", owner, cx - r, y - r, cx + r, y + r, "disc")
        # the label: one run, or the wrapped lines; a delta / impact run follows the last line —
        # and, on a Compare row (LODESTAR 2.5), its driving-slack run after the delta, in the
        # same mono run (a risk keeps its impact, or its delta)
        pt = _num(p, "label_pt", label_pt)
        label, badge = str(_get(p, "label", "") or ""), str(_get(p, "badge", "") or "")
        anchor = str(_get(p, "label_anchor", "start") or "start")
        slack = str(_get(p, "slack", "") or "")
        if risk:
            extra = str((_get(p, "impact") or _get(p, "delta")) or "")
        else:
            extra = " ".join(x for x in (str(_get(p, "delta") or ""), slack) if x)
        x = _num(p, "label_x", 0.0)
        if anchor == "end" and badge:
            x -= _num(p, "badge_w", 0.0) + 2.0
        lines = [str(s) for s in _get(p, "lines", ()) or ()]
        if lines:
            sc.wrapped.append((i, label, lines))
        painted = lines or [label]
        centre = _num(p, "label_y", y)
        first: Box | None = None
        for j, line in enumerate(painted):
            run = extra if j == len(painted) - 1 else ""
            baseline = centre + j * LINE_PITCH * pt + BASELINE_F * pt
            box = b.text(
                "label", line, x, baseline, pt, om.SANS_400, owner, anchor=anchor, extra=run
            )
            first = first or box
        if first is not None and not lines and _get(p, "label_w") is not None:
            sc.reserves.append((f"{owner} label_w", _num(p, "label_w", 0.0), first))
        inside = bool(_get(p, "inside"))
        sc.items.append((i, name, int(_num(p, "lane", 0.0)), " ".join(painted), inside, bar))
        if badge:
            bx, bw = _num(p, "badge_x", 0.0), _num(p, "badge_w", 0.0)
            box = b.text(
                "badge",
                badge,
                bx + BADGE_PAD,
                y + BASELINE_F * pt,
                pt,
                om.MONO,
                owner,
                track=BADGE_TRACK,
            )
            if box is not None:
                sc.reserves.append((f"{owner} badge_w", bw - 2 * BADGE_PAD, box))
        # a bar's two date runs (LODESTAR 2.4): one line each, at the label's size, centred on
        # the item's OWN row (never on a label's own rows), set from the x its anchor holds
        runs: list[DateRun] = []
        for role, key in ((START_ROLE, "start"), (FINISH_ROLE, "finish")):
            text = str(_get(p, f"{key}_label", "") or "")
            if not text:
                continue
            rx, how = _get(p, f"{key}_x"), str(_get(p, f"{key}_anchor", "") or "")
            if rx is not None:
                base = y + BASELINE_F * pt
                b.text(role, text, float(rx), base, pt, om.SANS_400, owner, anchor=how)
            set_in = bool(_get(p, f"{key}_inside"))
            runs.append(DateRun(role, text, None if rx is None else float(rx), how, set_in))
        sc.dated.append(_dated(p, owner, name, label, bar, tuple(runs)))
        sc.shading.append(_shading(p, owner, name, slack))

    # ── the logic links (reported, never failed: flag F5) ──
    for i, ln in enumerate(_get(lay, "links", ()) or ()):
        owner = f"link:{i}"
        pts = [(float(a), float(c)) for a, c in _get(ln, "shaft", ()) or ()]
        for (xa, ya), (xb, yb) in pairwise(pts):
            half = SHAFT_W / 2
            sc.shafts.append(
                (
                    owner,
                    min(xa, xb) - half,
                    min(ya, yb) - half,
                    max(xa, xb) + half,
                    max(ya, yb) + half,
                )
            )
        tip = [(float(a), float(c)) for a, c in _get(ln, "head", ()) or ()]
        if tip:
            xs, ys = [q[0] for q in tip], [q[1] for q in tip]
            sc.heads.append((owner, min(xs), min(ys), max(xs), max(ys)))
        tag = str(_get(ln, "tag", "") or "")
        if tag:
            b.text(
                "tag",
                tag,
                _num(ln, "tag_x", 0.0),
                _num(ln, "tag_y", 0.0),
                _num(ln, "tag_pt", 5.0),
                om.MONO,
                owner,
                anchor=str(_get(ln, "tag_anchor", "start") or "start"),
            )

    # ── the data date ──
    today_x = _get(lay, "today_x")
    if today_x is not None:
        sc.today = (float(today_x), year_y0, lanes_y1)
        tx = float(today_x)
        b.glyph(
            "marker", "today", tx - MARK_HALF, year_y0, tx + MARK_HALF, year_y0 + MARK_DEPTH, "tip"
        )
        b.text(
            "caption",
            str(_get(lay, "today_label", "") or ""),
            _num(lay, "today_label_x", 0.0),
            _num(lay, "today_label_y", 0.0),
            CAPTION_PT,
            om.MONO,
            "today",
            anchor=str(_get(lay, "today_label_anchor", "start") or "start"),
        )
    tall = [g.y1 - g.y0 for g in sc.glyphs if g.kind in (*ITEM_KINDS, "ghost", "check")]
    sc.row_ink = max([sc.row_ink, *(h / 2 for h in tall)])
    for gap in _get(lay, "today_gaps", ()) or ():
        if isinstance(gap, Mapping) or hasattr(gap, "y0"):
            sc.today_gaps.append((_num(gap, "y0", 0.0), _num(gap, "y1", 0.0)))
        else:
            sc.today_gaps.append((float(gap[0]), float(gap[1])))

    # ── the legend ──
    legend_pt = _num(lay, "legend_pt", 6.5)
    right = _num(lay, "summary_x1", _num(lay, "x1", sc.w))
    b.glyph("rule", "legend", col_x0, sc.legend_y0 - RULE_W / 2, right, sc.legend_y0 + RULE_W / 2)
    for i, e in enumerate(_get(lay, "legend", ()) or ()):
        owner, ex, ey = f"legend:{i}", _num(e, "x", 0.0), _num(e, "y", 0.0)
        label, cy = str(_get(e, "label", "") or ""), _num(e, "y", 0.0) - LEGEND_SYM_DY
        if _get(e, "kind") == "today":  # a stroke, taller than the chips
            mid, half = ex + LEGEND_SYM_W / 2, LEGEND_TODAY_W / 2
            b.glyph(
                "legend",
                owner,
                mid - half,
                cy - LEGEND_TODAY_HALF,
                mid + half,
                cy + LEGEND_TODAY_HALF,
            )
        else:
            b.glyph(
                "legend", owner, ex, cy - LEGEND_SYM_H / 2, ex + LEGEND_SYM_W, cy + LEGEND_SYM_H / 2
            )
        box = b.text("legend", label, ex + LEGEND_TEXT_DX, ey, legend_pt, om.SANS_400, owner)
        sc.legend.append((str(_get(e, "kind", "") or ""), label))
        if _get(e, "kind") == "lane":
            sc.legend_lanes.append(label)
        if box is not None and _get(e, "w") is not None:
            sc.reserves.append((f"{owner} w", _num(e, "w", 0.0) - LEGEND_TEXT_DX, box))

    for entry in _get(lay, "left_off", ()) or ():
        named = _get(entry, "name") if not isinstance(entry, str) else None
        sc.left_off.append(str(entry) if named is None else f"{named} {entry}")
    return sc


# ── judging ───────────────────────────────────────────────────────────────────────────────────


def _hit(a: tuple[float, float, float, float], c: tuple[float, float, float, float]) -> bool:
    """Whether two ``(x0, y0, x1, y1)`` boxes share more than :data:`EPS` on both axes."""
    return min(a[2], c[2]) - max(a[0], c[0]) > EPS and min(a[3], c[3]) - max(a[1], c[1]) > EPS


def _rect(o: Box | Glyph) -> tuple[float, float, float, float]:
    return (o.x0, o.y0, o.x1, o.y1)


def _on(text: Box, shape: Glyph) -> bool:
    """Whether a text's ink box reaches the INK of a shape (its ``form``), not just its box."""
    if not _hit(_rect(text), _rect(shape)):
        return False
    cx, cy = (shape.x0 + shape.x1) / 2, (shape.y0 + shape.y1) / 2
    half = (shape.x1 - shape.x0) / 2
    dx = max(text.x0 - cx, 0.0, cx - text.x1)  # the text's nearest approach to the centre
    dy = max(text.y0 - cy, 0.0, cy - text.y1)
    if shape.form == "diamond":
        return dx + dy < half - EPS
    if shape.form == "disc":
        return dx * dx + dy * dy < (half - EPS) ** 2
    if shape.form == "triangle":  # apex at the top; as wide, at any height, as half its depth
        depth = min(text.y1, shape.y1) - shape.y0
        return dx < depth / 2 - EPS
    if shape.form == "tip":  # apex at the foot: widest at its top, a point at its bottom
        left = shape.y1 - max(text.y0, shape.y0)
        return dx < half * left / (shape.y1 - shape.y0) - EPS
    return True


def _show(o: Box) -> str:
    text = o.text if len(o.text) <= 48 else f"{o.text[:45]}[+{len(o.text) - 45}]"
    return f"{o.role}:{o.n} {text!r} x {o.x0:.1f}..{o.x1:.1f} y {o.y0:.1f}..{o.y1:.1f}"


def _squash(text: str) -> str:
    return "".join(text.split())


def _fold(name: str) -> str:
    """A swimlane's identity, as a reader sees it: case, spacing and the typographic twins of a
    dash or a quote do not make a second swimlane."""
    table = str.maketrans(
        {
            **dict.fromkeys("\u2010\u2011\u2012\u2013\u2014\u2015\u2212", "-"),
            **dict.fromkeys("\u2018\u2019\u201a\u201b", "'"),
            **dict.fromkeys("\u201c\u201d\u201e\u201f", '"'),
        }
    )
    return _squash(name.translate(table)).casefold()


def segmentation(whole: str, lines: Sequence[str]) -> tuple[bool, list[str]]:
    """Whether ``lines`` are ``whole`` cut into consecutive pieces — nothing dropped, nothing
    added, no mark — and the WORDS a cut falls inside (``[]`` when every cut is at a space).
    ``whole`` is compared with its runs of whitespace collapsed."""
    text = " ".join(whole.split())
    at = 0
    broken: list[str] = []
    for line in lines:
        piece = " ".join(line.split())
        if not piece:
            return False, broken
        while at < len(text) and text[at] == " ":
            at += 1
        if not text.startswith(piece, at):
            return False, broken
        if at > 0 and text[at - 1] != " ":  # this line began inside a word
            start = text.rfind(" ", 0, at) + 1
            end = text.find(" ", at)
            broken.append(text[start : len(text) if end < 0 else end])
        at += len(piece)
    return at == len(text), broken


def _sweep(sc: Scene, out: list[Fault], notes: list[Fault]) -> None:
    """Every intersecting pair among the texts and the shapes, classified."""
    # a done span or mark lies inside its own bar, which is judged: it is skipped here
    rects: list[Box | Glyph] = [*sc.texts, *(g for g in sc.glyphs if g.kind not in DONE_KINDS)]
    rects.sort(key=lambda o: o.x0)
    inside_of = {f"item:{i}" for i, _n, _l, _t, inside, _bar in sc.items if inside}
    told: set[tuple[str, int, str, str]] = set()  # a connector is two shapes, one overlap
    for i, a in enumerate(rects):
        ra = _rect(a)
        for c in rects[i + 1 :]:
            if c.x0 >= a.x1 - EPS:
                break
            if not _hit(ra, _rect(c)):
                continue
            if isinstance(a, Glyph) and isinstance(c, Glyph):
                continue
            if isinstance(a, Box) and isinstance(c, Box):
                tags = [o for o in (a, c) if o.role == "tag"]
                if tags:
                    other = c if a.role == "tag" else a
                    notes.append(Fault("link_tag_on_text", tags[0].owner, _show(other)))
                elif a.role in DATE_ROLES or c.role in DATE_ROLES:
                    run, other = (a, c) if a.role in DATE_ROLES else (c, a)
                    detail = f"{_show(run)} | {_show(other)}"
                    out.append(Fault("date_run_on_text", run.owner, detail))
                else:
                    out.append(Fault("text_on_text", a.owner, f"{_show(a)} | {_show(c)}"))
                continue
            text, shape = (a, c) if isinstance(a, Box) else (c, a)
            assert isinstance(text, Box) and isinstance(shape, Glyph)
            once = (text.role, text.n, shape.owner, shape.kind)
            if once in told or not _on(text, shape):
                continue
            told.add(once)
            detail = f"{_show(text)} on {shape.kind} of {shape.owner}"
            if text.role == "tag":
                notes.append(Fault("link_tag_on_glyph", text.owner, detail))
            elif shape.kind == "rule" and text.role == "legend":
                pass  # a legend entry over its own rule has a class of its own: legend_above_rule
            elif shape.kind == "marker":
                if text.owner != shape.owner:  # its own caption is at the line's other end
                    span = f"x {shape.x0:.1f}..{shape.x1:.1f} y {shape.y0:.1f}..{shape.y1:.1f}"
                    out.append(Fault("marker_on_text", text.owner, f"{_show(text)} ({span})"))
            elif text.role == "caption" and shape.kind in ("rule", "legend"):
                span = f"y {shape.y0:.2f}..{shape.y1:.2f}"
                what = (
                    "the legend's rule" if shape.kind == "rule" else f"the symbol of {shape.owner}"
                )
                out.append(
                    Fault("caption_on_legend", text.owner, f"{_show(text)} on {what} ({span})")
                )
            elif text.role in DATE_ROLES:
                # its own bar, PRIOR ghost and connector are the date rules' (_date_faults)
                if text.owner != shape.owner:
                    out.append(Fault("date_run_on_glyph", text.owner, detail))
                elif shape.kind == "check":
                    out.append(Fault("date_run_on_glyph", text.owner, f"{detail} (its own)"))
            elif text.owner != shape.owner:
                out.append(Fault("label_on_glyph", text.owner, detail))
            elif shape.kind == "dots":
                pass  # its own: _split_faults
            elif not (shape.kind == "bar" and text.owner in inside_of):
                notes.append(Fault("label_on_own_glyph", text.owner, detail))


def _lane_faults(sc: Scene, out: list[Fault]) -> None:
    by_lane: dict[str, list[Box]] = {}
    for t in sc.texts:
        if t.role == "lane-name":
            by_lane.setdefault(t.owner, []).append(t)
    for i, name, lines, cell_x0, cell_x1, y0, y1, pt in sc.lanes:
        where = f"lane:{i}"
        whole, broken = segmentation(name, lines)
        if not whole:
            out.append(Fault("lane_name_cut", where, f"{lines!r} is not {name!r}"))
        for word in broken:
            if om.text_width(word, pt, om.SANS_600) <= cell_x1 - cell_x0 + EPS:
                detail = f"{word!r} fits the {cell_x1 - cell_x0:.1f}-pt cell at {pt:g} pt"
                out.append(Fault("lane_name_broken_word", where, f"{detail}: {lines!r}"))
        boxes = by_lane.get(where, [])
        for t in boxes:
            if t.x1 > cell_x1 + EPS or t.x0 < cell_x0 - EPS:
                out.append(
                    Fault(
                        "lane_line_outside_gutter",
                        where,
                        f"{_show(t)} \u2014 cell ends {cell_x1:.1f}",
                    )
                )
        if boxes:
            top, bottom = min(t.y0 for t in boxes), max(t.y1 for t in boxes)
            if top < y0 - EPS or bottom > y1 + EPS:
                detail = f"{len(boxes)} line(s) at {pt:g} pt span y {top:.1f}..{bottom:.1f}"
                out.append(
                    Fault("lane_block_outside_band", where, f"{detail}, band {y0:.1f}..{y1:.1f}")
                )
        if y1 > sc.legend_y0 + EPS:
            out.append(
                Fault("band_below_legend", where, f"band ends {y1:.1f}, legend {sc.legend_y0:.1f}")
            )
    bands = sorted((y0, y1, i) for i, _n, _l, _a, _b, y0, y1, _pt in sc.lanes)
    for (_y0, y1, i), (ny0, _ny1, j) in pairwise(bands):
        if ny0 < y1 - EPS:
            out.append(
                Fault("bands_overlap", f"lane:{i}", f"ends {y1:.1f}; lane:{j} starts {ny0:.1f}")
            )
    for i, x0, x1, y0, y1 in sc.summaries:
        where = f"summary:{i}"
        if y1 > sc.legend_y0 + EPS:
            out.append(
                Fault("band_below_legend", where, f"box ends {y1:.1f}, legend {sc.legend_y0:.1f}")
            )
        for t in sc.texts:
            if t.owner != where:
                continue
            inside_x = t.x0 >= x0 - EPS and t.x1 <= x1 - SUMMARY_DX + EPS
            if not (inside_x and t.y0 >= y0 - EPS and t.y1 <= y1 + EPS):
                box = f"box x {x0:.1f}..{x1:.1f} y {y0:.1f}..{y1:.1f}"
                out.append(Fault("summary_outside_box", where, f"{_show(t)} \u2014 {box}"))


def _string_faults(sc: Scene, out: list[Fault]) -> None:
    lane_names = {name for _i, name, *_rest in sc.lanes}
    for label in sc.legend_lanes:
        if label not in lane_names:
            out.append(Fault("legend_lane_cut", "legend", f"{label!r} is no swimlane's name"))
    for i, name, _lane, painted, _inside, _bar in sc.items:
        if _squash(name) not in _squash(painted):
            out.append(Fault("label_cut", f"item:{i}", f"{painted!r} does not carry {name!r}"))
    for i, label, lines in sc.wrapped:
        if not segmentation(label, lines)[0]:
            out.append(Fault("label_cut", f"item:{i}", f"{lines!r} is not {label!r}"))
    # an ellipsis the operator's own data did not carry is a cut
    own = sorted({s for s in sc.operator_strings if s}, key=len, reverse=True)
    for where, text in sc.strings:
        rest = text
        for s in own:
            if "\u2026" in s or "..." in s:
                rest = rest.replace(s, "")
        if "\u2026" in rest or "..." in rest:
            out.append(Fault("ellipsis", where, repr(text)))


def _today_faults(sc: Scene, out: list[Fault], notes: list[Fault]) -> None:
    if sc.today is None:
        return
    x, y0, y1 = sc.today
    line = (x - TODAY_W / 2, y0, x + TODAY_W / 2, y1)
    for t in sc.texts:
        if t.owner == "today" or not _hit(line, _rect(t)):
            continue
        slack = 0.1 * t.pt
        if any(g0 <= t.y0 + slack and g1 >= t.y1 - slack for g0, g1 in sc.today_gaps):
            continue
        detail = f"line x {x:.1f} through {_show(t)}"
        if t.role == "tag":
            notes.append(Fault("today_line_on_link_tag", t.owner, detail))
        elif t.role in ("label", "badge", *DATE_ROLES):  # a date run breaks it as a label does
            out.append(Fault("today_line_on_label", t.owner, detail))
        elif TODAY_LINE_ON_HEADER_IS_FAULT:
            out.append(Fault("today_line_on_text", t.owner, detail))
        else:
            notes.append(Fault("today_line_on_header", t.owner, detail))


#: The shapes an item draws where it IS (its CURRENT side); ``ghost`` is where it WAS. A move's
#: connector is a line from the one to the other, not a shape a label can stand beside.
ITEM_KINDS = ("bar", "diamond", "triangle")
#: The faces an item's label is set in: IBM Plex Sans 400 (LODESTAR) and Helvetica (the PDF).
LABEL_FACES = (om.SANS_400, om.HELVETICA)


def _gap(a0: float, a1: float, b0: float, b1: float) -> float:
    """How far apart two spans are (``0``: they share a point)."""
    return max(b0 - a1, a0 - b1, 0.0)


def _whose_label_faults(sc: Scene, out: list[Fault]) -> None:
    """The two placement rules of the module's docstring: an outside label is nearest its own
    CURRENT shape, and a label on rows of its own has those rows to itself."""
    inside = {f"item:{i}" for i, _n, _l, _t, flag, _bar in sc.items if flag}
    own_rows = {f"item:{i}" for i, _label, _lines in sc.wrapped}
    lines: dict[str, list[Box]] = {}
    tags: dict[str, list[Box]] = {}
    for t in sc.texts:
        if t.owner.startswith("item:") and t.role in ("label", "badge"):
            (lines if t.role == "label" else tags).setdefault(t.owner, []).append(t)
    shapes = [g for g in sc.glyphs if g.owner.startswith("item:")]
    of: dict[str, list[Glyph]] = {}
    for g in shapes:
        of.setdefault(g.owner, []).append(g)
    # an item's own date runs are part of what its name stands beside, or under: "the bar plus
    # its outside dates as the shape" (LODESTAR 2.4, D1 — a run set INSIDE the bar lies within
    # it and adds nothing to it). No run: the rule as it was
    dates: dict[str, list[Glyph]] = {}
    for t in sc.texts:
        if t.role in DATE_ROLES:
            dates.setdefault(t.owner, []).append(Glyph("date run", t.owner, *_rect(t)))
    for owner, boxes in lines.items():
        if owner in inside:
            continue
        mine = of.get(owner, [])
        ghosts = [g for g in mine if g.kind == "ghost"]
        body = [g for g in mine if g.kind in (*ITEM_KINDS, "dots")]  # a stop is its own bar's
        if not body and owner in sc.moved_to:  # beyond a window's edge: its connector's far end
            tail, tip = sc.moved_to[owner]
            em = boxes[0].pt if tip >= tail else -boxes[0].pt
            body = [Glyph("connector end", owner, min(tip, tip - em), 0.0, max(tip, tip - em), 0.0)]
        body = body or ghosts  # a REMOVED row: its ghost is its shape
        if not body:
            continue
        beside = dates.get(owner, [])
        if owner in own_rows:
            x0 = min(t.x0 for t in boxes)
            x1 = max(
                max(t.x1, *(t.x0 + om.text_width(t.text, t.pt, face) for face in LABEL_FACES))
                for t in boxes
            )
            off = min(_gap(x0, x1, g.x0, g.x1) for g in (*body, *beside))
            if off > EPS:
                span = f"x {x0:.1f}..{x1:.1f}"
                at = ", ".join(f"{g.kind} x {g.x0:.1f}..{g.x1:.1f}" for g in body)
                detail = f"{_show(boxes[0])}: its rows span {span}, {off:.1f} pt from its {at}"
                if any(g not in body and _gap(x0, x1, g.x0, g.x1) <= EPS for g in ghosts):
                    detail += " \u2014 it stands under its PRIOR ghost"
                out.append(Fault("label_not_by_own_shape", owner, detail))
            told: set[str] = set()
            for t in boxes:
                for g in shapes:
                    if g.owner == owner or g.owner in told:
                        continue
                    if min(t.y1, g.y1) - max(t.y0, g.y0) > EPS:
                        told.add(g.owner)
                        detail = f"{_show(t)} at the height of the {g.kind} of {g.owner}"
                        box = f"x {g.x0:.1f}..{g.x1:.1f} y {g.y0:.1f}..{g.y1:.1f}"
                        out.append(Fault("label_row_shared", owner, f"{detail} ({box})"))
            # ... and they BEGIN just under its shape's row, not a row pitch of empty slide away
            first = min(boxes, key=lambda t: t.y0)
            foot = sc.row_y.get(owner, first.y0) + sc.row_ink
            air, most = first.y0 - foot, UNDER_AIR + HALO * first.pt
            if air > most + EPS:
                detail = f"{_show(first)} begins {air:.1f} pt under the ink of its shape's row"
                detail += f" (which ends y {foot:.1f}): at most {most:.1f} pt of empty slide"
                out.append(Fault("label_far_under_shape", owner, detail))
            continue
        # a label beside its shape: the text, its tag and its check are one run
        y0, y1 = min(t.y0 for t in boxes), max(t.y1 for t in boxes)
        run = [(t.x0, t.x1) for t in (*boxes, *tags.get(owner, []))]
        run += [(g.x0, g.x1) for g in mine if g.kind == "check"]
        x0, x1 = min(a for a, _b in run), max(b for _a, b in run)
        level = [
            g
            for g in shapes
            if (
                g.kind in (*ITEM_KINDS, "ghost", "dots") or (g.kind == "check" and g.owner != owner)
            )
            and min(y1, g.y1) - max(y0, g.y0) > EPS
        ]
        at = body if body[0].kind == "connector end" else [g for g in level if g in body]
        near = min((_gap(x0, x1, g.x0, g.x1) for g in (*at, *beside)), default=None)
        others = [(_gap(x0, x1, g.x0, g.x1), g) for g in level if g not in body]
        if near is None or not others:
            continue
        dist, g = min(others, key=lambda pair: pair[0])
        if dist < near - EPS:
            whose = "its own PRIOR ghost" if g.owner == owner else f"the {g.kind} of {g.owner}"
            detail = f"{_show(boxes[0])} is {dist:.1f} pt from {whose}"
            out.append(
                Fault(
                    "label_not_by_own_shape",
                    owner,
                    f"{detail} (x {g.x0:.1f}..{g.x1:.1f}) and {near:.1f} pt from its own shape",
                )
            )


def _widest(t: Box, anchor: str, faces: Sequence[str]) -> tuple[float, float]:
    """The x-extent of a run's ink in the WIDEST face a painter sets it in: its box, grown away
    from the point it is anchored at (an ``end``-anchored run grows to the left)."""
    width = max(t.x1 - t.x0, *(om.text_width(t.text, t.pt, face) for face in faces))
    return (t.x1 - width, t.x1) if anchor == "end" else (t.x0, t.x0 + width)


def _date_faults(sc: Scene, expect: Expect | None, out: list[Fault], notes: list[Fault]) -> None:
    """A bar's two date runs (the module docstring, THE DATE RUNS OF A BAR) — everything but a
    run's ink on other ink, which :func:`_sweep` names with every other overlap. ``expect``
    gives each item's extras run (R-6; ``None``: no item carries one)."""
    boxes = {(t.owner, t.role): t for t in sc.texts if t.role in DATE_ROLES}
    tails: dict[str, list[str]] = {}
    for i, runs in expect.extras if expect is not None else ():
        tails.setdefault(f"item:{i}", []).extend(extras_run(r) for r in runs)
    shapes = [g for g in sc.glyphs if g.owner.startswith("item:")]
    for d in sc.dated:
        if d.bar is None:
            for r in d.runs:
                detail = f"{d.name!r} is {d.what} and carries the {r.role} run {r.text!r}"
                out.append(Fault("date_run_without_bar", d.owner, detail))
            continue
        # ── all or nothing; the item's own dates; written once ──
        if len(d.runs) == 1:
            lacks = FINISH_ROLE if d.runs[0].role == START_ROLE else START_ROLE
            detail = f"{d.name!r} carries its {d.runs[0].role} run {d.runs[0].text!r}, no {lacks}"
            out.append(Fault("date_runs_not_both", d.owner, detail))
        for r in d.runs:
            want = d.start if r.role == START_ROLE else d.finish
            if r.text != want:
                why = "the item carries no date to hold it to" if want is None else f"not {want!r}"
                detail = f"{d.name!r}: its {r.role} run reads {r.text!r}, {why}"
                out.append(Fault("date_run_wrong_date", d.owner, detail))
        label, name = " ".join(d.label.split()), " ".join(d.name.split())
        if len(d.runs) == 2:
            rest = label.replace(name, "", 1) if name else label
            twice = [v for v in dict.fromkeys((d.start, d.finish)) if v and v in rest]
            if twice:
                detail = f"{d.label!r} still carries {', '.join(twice)} beside its date runs"
                out.append(Fault("dates_not_once", d.owner, detail))
        elif not d.runs and d.start and d.finish:
            # R-6: the old label, then EXACTLY the item's extras run, and nothing else
            ends = [f"({d.start} \u2013 {d.finish})"]
            if d.start == d.finish:
                ends.append(f"({d.finish})")
            runs = tails.get(d.owner) or [""]
            whole = {" ".join(f"{name} {end}{run}".split()) for end in ends for run in runs}
            if label not in whole:
                tail = " ".join(f"{ends[0]}{runs[0]}".split())
                said = f"a {d.what} with no date runs, and {d.label!r}"
                endings = tuple(" ".join(f"{e}{r}".split()) for e in ends for r in runs)
                if not label.endswith(endings):
                    detail = f"{said} does not end {tail!r}"
                else:
                    want = f"{name} {tail}"
                    detail = f"{said} is not {want!r}: the old label, its extras run, nothing else"
                out.append(Fault("dates_not_once", d.owner, detail))
        # ── where each run stands ──
        for r in d.runs:
            start = r.role == START_ROLE
            kind = "date_run_outside_bar" if r.inside else "date_run_not_beside_bar"
            if r.x is None:
                detail = f"the {r.role} run {r.text!r} of {d.name!r} has no x"
                out.append(Fault(kind, d.owner, detail))
                continue
            t = boxes.get((d.owner, r.role))
            if t is None:  # a painter did not draw it: the painter's own proof names that
                continue
            edge, side = (d.bar[0], "left") if start else (d.bar[1], "right")
            said = []
            own = d.bar
            if d.pieces and r.inside:  # wholly in the first or last PIECE — at the BAR's end: a
                own = d.pieces[0] if start else d.pieces[-1]  # date further in reads as a piece's
            # ... or the stop a date window's edge cuts: set as an OUTSIDE text, at that edge
            in_stop = d.pieces is not None and not r.inside
            in_stop = in_stop and (t.x0 >= edge - EPS if start else t.x1 <= edge + EPS)
            if in_stop:
                want = "start" if start else "end"
                inset = t.x0 - edge if start else edge - t.x1
                if abs(inset - DATE_INSET) > DATE_TOL:
                    said.append(f"{inset:.2f} pt inside its {side} end, not {DATE_INSET:g}")
                lo, hi = _widest(t, r.anchor, LABEL_FACES)
            elif r.inside:
                want = "start" if start else "end"
                inset = t.x0 - edge if start else edge - t.x1
                if abs(inset - DATE_INSET) > DATE_TOL:
                    said.append(f"{inset:.2f} pt inside its {side} end, not {DATE_INSET:g}")
                lo, hi = _widest(t, r.anchor, INSIDE_FACES)
                if lo < own[0] - EPS or hi > own[1] + EPS:
                    said.append(f"its ink x {lo:.1f}..{hi:.1f} passes the bar's other end")
            else:
                want = "end" if start else "start"
                gap = edge - t.x1 if start else t.x0 - edge
                if abs(gap - DATE_GAP) > DATE_TOL:
                    said.append(f"{gap:.2f} pt {side} of it, not {DATE_GAP:g}")
                lo, hi = _widest(t, r.anchor, LABEL_FACES)
            if r.anchor != want:
                said.append(f"anchored {r.anchor!r}, not {want!r}")
            bar = f"its {d.what} x {d.bar[0]:.1f}..{d.bar[1]:.1f}"
            if said:
                out.append(Fault(kind, d.owner, f"{_show(t)}, {bar}: {'; '.join(said)}"))
            x0, x1 = sc.chart
            if lo < x0 - CHART_SLACK - EPS or hi > x1 + CHART_SLACK + EPS:
                detail = f"{_show(t)}: its ink x {lo:.1f}..{hi:.1f}, the chart {x0:.1f}..{x1:.1f}"
                out.append(Fault("date_run_outside_chart", d.owner, detail))
            # ── whose date: the move's connector, the PRIOR ghost, another item's shape ──
            if any(g.owner == d.owner and g.kind == "connector" and _on(t, g) for g in shapes):
                detail = f"{_show(t)} lies under the move's connector"
                out.append(Fault("date_run_by_ghost", d.owner, detail))
            if r.inside:
                continue  # in its own solid bar: beside nothing, and over no ghost that shows
            near = _gap(t.x0, t.x1, *d.bar)
            other: tuple[float, Glyph] | None = None
            for g in shapes:
                if min(t.y1, g.y1) - max(t.y0, g.y0) <= EPS:
                    continue  # not at the run's height
                dist = _gap(t.x0, t.x1, g.x0, g.x1)
                if g.owner == d.owner:
                    if g.kind != "ghost" or d.what != "bar":
                        continue  # its own bar (a REMOVED row's ghost IS its bar), its check
                    was = f"its PRIOR ghost (x {g.x0:.1f}..{g.x1:.1f})"
                    if _on(t, g):
                        detail = f"{_show(t)} lies across {was}"
                        out.append(Fault("date_run_by_ghost", d.owner, detail))
                    elif dist < near - EPS:
                        detail = f"{_show(t)} is {dist:.1f} pt from {was}"
                        detail += f" and {near:.1f} pt from its own bar"
                        out.append(Fault("date_run_by_ghost", d.owner, detail))
                elif g.kind in (*ITEM_KINDS, "ghost", "check") and not _on(t, g):
                    if dist < near - EPS and (other is None or dist < other[0]):
                        other = (dist, g)
            if other is not None:
                dist, g = other
                detail = f"{_show(t)} is {dist:.1f} pt from the {g.kind} of {g.owner}"
                detail += f" (x {g.x0:.1f}..{g.x1:.1f}) and {near:.1f} pt from its own bar"
                if DATE_NEARER_OTHER_SHAPE_IS_FAULT:
                    out.append(Fault("date_run_nearer_other_shape", d.owner, detail))
                else:
                    notes.append(Fault("date_run_near_other_shape", d.owner, detail))
        # ── two runs inside one bar read as two ──
        both_in = {r.role: (r, boxes.get((d.owner, r.role))) for r in d.runs if r.inside}
        if len(both_in) == 2:
            (rs, ts), (rf, tf) = both_in[START_ROLE], both_in[FINISH_ROLE]
            if ts is not None and tf is not None:
                s_end = _widest(ts, rs.anchor, INSIDE_FACES)[1]
                apart = _widest(tf, rf.anchor, INSIDE_FACES)[0] - s_end
                if apart < DATE_APART - DATE_TOL:
                    detail = f"{_show(ts)} and {_show(tf)} are {apart:.2f} pt apart in one bar"
                    detail += f", not {DATE_APART:g}"
                    out.append(Fault("date_runs_too_close", d.owner, detail))


def _day(iso: str | None) -> dt.date | None:
    try:
        return None if iso is None else dt.date.fromisoformat(iso)
    except ValueError:
        return None


def _expected_x(sc: Scene, s: Shading) -> Fraction | str | None:
    """Where ``s``'s shading must end, by the oracle's OWN arithmetic (the module docstring):
    ``None`` — no span; a :class:`~fractions.Fraction` — the span's end; a ``str`` — why the
    layout cannot be judged (it carries no dates or no scale for a done part)."""
    part = s.done_part
    if part is None or s.milestone or s.risk or s.x0 is None or s.x1 is None:
        return None
    start, finish, t0, t1 = _day(s.start), _day(s.finish), _day(sc.t0), _day(sc.t1)
    if start is None or finish is None:
        return None  # no current bar (a removed row's); progress_field names a span on one
    if t0 is None or t1 is None or t1 <= t0:
        return f"the slide's span t0 {sc.t0!r} .. t1 {sc.t1!r} cannot place a done part"
    exact = Decimal(repr(part))
    if part < 1 and start < t0:  # cut at the window's left edge (D-5): decided in WHOLE days
        k = (exact * (finish - start).days).quantize(Decimal(1), rounding=ROUND_HALF_UP)
        if k <= (t0 - start).days:
            return None  # the done point lies on or before the window's first day (L-16)
    if part >= 1:
        return Fraction(s.x1)  # exactly the drawn right end
    span = Fraction((t1 - t0).days)
    x0, x1 = Fraction(sc.chart[0]), Fraction(sc.chart[1])
    a = x0 + Fraction((start - t0).days) / span * (x1 - x0)
    b = max(x0 + Fraction((finish - t0).days) / span * (x1 - x0), a + BAR_FLOOR)
    return min(max(a + Fraction(exact) * (b - a), Fraction(s.x0)), Fraction(s.x1))


def _slack_number(text: str) -> Decimal:
    return Decimal(text.replace("\u2212", "-"))


def _progress_faults(sc: Scene, expect: Expect | None, out: list[Fault]) -> None:
    """The finished part, its legend entry, the slack run and its legend entry (the module
    docstring, THE FINISHED PART AND THE SLACK RUN). No rule reads the data date."""
    summaries = set(expect.summaries) if expect is not None else set()
    targets: list[str] = []
    for s in sc.shading:
        who = f"{s.name!r} (UID {s.uid or '-'})"
        px = s.progress_x
        # ── the fields, one against another ──
        said = []
        if (s.progress is None) != (px is None and not s.shaded):
            said.append(f"progress {s.progress!r} with progress_x {px!r}, shaded {s.shaded!r}")
        if s.pieces is not None and px is not None:  # it would run across the stops
            said.append(f"progress_x {px!r} on a split bar")
        if s.progress is not None and not 0 < s.progress <= 100:
            said.append(f"progress {s.progress!r} is not in (0, 100]")
        if s.done_part is not None and not 0 < s.done_part <= 1:
            said.append(f"done_part {s.done_part!r} is not in (0, 1]")
        if (px is not None or s.done_part is not None) and (s.milestone or s.risk):
            what = "a risk" if s.risk else "a milestone"
            said.append(f"{what} carries done_part {s.done_part!r} / progress_x {px!r}")
        if px is not None and (s.x0 is None or s.x1 is None or (s.compare and s.finish is None)):
            said.append(f"progress_x {px!r} with no current bar")
        elif px is not None and s.x0 is not None and s.x1 is not None:
            lo, hi = min(s.x0, s.x1), max(s.x0, s.x1)
            if px < lo - 1e-6 or px > hi + 1e-6:
                said.append(f"progress_x {px!r} outside its bar x {lo!r}..{hi!r}")
        if said:
            out.append(Fault("progress_field", s.owner, f"{who}: {'; '.join(said)}"))
        # ── where the shading ends ──
        want = None if s.pieces is not None else _expected_x(sc, s)  # a split: _split_faults
        if isinstance(want, str):
            out.append(Fault("progress_x", s.owner, f"{who}: {want}"))
        elif want is None or px is None:
            if (want is None) != (px is None):
                exp = "no span" if want is None else f"a span to x {float(want):.6f}"
                detail = f"{who}: progress_x {px!r} where done_part {s.done_part!r} gives {exp}"
                out.append(Fault("progress_x", s.owner, detail))
        elif (s.done_part is not None and s.done_part >= 1 and px != s.x1) or abs(
            Fraction(px) - want
        ) > PROGRESS_TOL:
            detail = f"{who}: progress_x {px!r}, done_part {s.done_part!r} gives {float(want)!r}"
            out.append(Fault("progress_x", s.owner, detail))
        # ── a summary is never shaded (L-1) ──
        carries = s.done_part is not None or s.progress is not None or px is not None
        if s.uid and s.uid in summaries and carries:
            detail = f"{who} is a summary and carries done_part {s.done_part!r}, "
            detail += f"progress {s.progress!r}, progress_x {px!r}"
            out.append(Fault("summary_shaded", s.owner, detail))
        # ── the slack run ──
        if not s.slack:
            continue
        where = []
        if not s.compare:
            where.append("a Timeline item")
        elif s.removed:
            where.append("a REMOVED row")
        if s.risk:
            where.append("a risk")
        if where:
            detail = f"{who} is {' and '.join(where)} and carries the run {s.slack!r}"
            out.append(Fault("slack_text", s.owner, detail))
        m = SLACK_RUN.match(s.slack)
        if m is None:
            detail = (
                f"{who}: {s.slack!r} is not 'DS v d', 'DS v d (target)' or 'DS v d (was p d, ±c d)'"
            )
            out.append(Fault("slack_text", s.owner, detail))
            continue
        if m.group(2) == " (target)":
            targets.append(s.owner)
        if m.group(3) is not None:
            now, was, change = (_slack_number(m.group(g)) for g in (1, 3, 4))
            if abs(was + change - now) > SLACK_TOL:
                detail = f"{who}: {s.slack!r} — was {was} + change {change} is not now {now}"
                out.append(Fault("slack_text", s.owner, f"{detail} (within {SLACK_TOL})"))
    if len(targets) > 1:
        detail = f"{len(targets)} runs read (target): {', '.join(targets)}"
        out.append(Fault("slack_text", "slide", detail))
    # ── the legend ──
    shaded = any(s.progress_x is not None or s.shaded for s in sc.shading)
    entries = [label for kind, label in sc.legend if kind == "progress"]
    if len(entries) != (1 if shaded else 0):
        detail = f"{len(entries)} 'progress' entr(ies), and {'a' if shaded else 'no'} shaded bar"
        out.append(Fault("progress_legend", "legend", detail))
    runs = any(s.slack for s in sc.shading)
    slack_entries = [label for kind, label in sc.legend if kind == "slack"]
    if len(slack_entries) != (1 if runs else 0):
        detail = f"{len(slack_entries)} 'slack' entr(ies), and {'a' if runs else 'no'} slack run"
        out.append(Fault("slack_legend", "legend", detail))
    for label in slack_entries:
        m = SLACK_LEGEND.match(label)
        if m is None or not m.group(1).strip():
            detail = (
                f"{label!r} does not name the target (DS: driving slack to <name> (working days))"
            )
            out.append(Fault("slack_legend", "legend", detail))


def _split_faults(sc: Scene, out: list[Fault]) -> None:
    """A split bar (the module docstring, WHERE A TASK'S WORK STOPPED)."""
    texts: dict[str, list[Box]] = {}
    for t in sc.texts:
        texts.setdefault(t.owner, []).append(t)
    inside = {f"item:{i}" for i, _n, _l, _t, flag, _bar in sc.items if flag}
    own_rows = {f"item:{i}" for i, _label, _lines in sc.wrapped}
    dated = {(d.owner, r.role): r for d in sc.dated for r in d.runs}

    def order(s: Shading, what: str, bar: tuple[float, float], runs: Any) -> None:
        said = []
        for (a, b), (c, _d) in pairwise(runs):
            if c - b <= 0:
                said.append(f"no stop between x {a:.2f}..{b:.2f} and {c:.2f}")
        if any(b < a for a, b in runs) or (runs and not bar[0] <= runs[0][0] <= runs[-1][1]):
            said.append("out of order")
        # the bar's own ends are a piece's — unless a date window's edge cuts a stop there
        for got, end, edge in ((0, bar[0], sc.chart[0]), (-1, bar[1], sc.chart[1])):
            if runs and runs[got][got] != end and abs(end - edge) > EPS:
                said.append(f"ends at x {runs[got][got]:.2f}, its bar at {end:.2f}")
        if len(runs) < 2 and all(abs(a - b) > EPS for a, b in zip(bar, sc.chart, strict=True)):
            said.append(f"{len(runs)} piece(s) of a bar no window cuts")
        if said:
            out.append(Fault("split_field", s.owner, f"{s.name!r} {what}: {'; '.join(said)}"))

    for s in sc.shading:
        if s.ghost is not None and s.ghost_pieces is not None:
            order(s, "ghost", s.ghost, s.ghost_pieces)
        if s.pieces is None:
            if s.dots or s.shaded or s.mark:
                out.append(Fault("split_field", s.owner, f"{s.name!r}: split fields, no pieces"))
            continue
        assert s.x0 is not None and s.x1 is not None
        order(s, "bar", (s.x0, s.x1), s.pieces)
        edges = [s.x0, *(x for piece in s.pieces for x in piece), s.x1]
        stops = [(a, b) for a, b in zip(edges[::2], edges[1::2], strict=True) if b > a]
        for a, b in s.dots:
            if not any(u - 1e-6 <= a < b <= v + 1e-6 for u, v in stops):
                out.append(Fault("split_field", s.owner, f"{s.name!r}: dots {a:.2f}..{b:.2f}"))
        # ── its texts, each wholly in one piece, wholly in one stop, or off the bar ──
        held: list[tuple[str, float, float, bool | None]] = []
        for t in texts.get(s.owner, []):
            if t.role == "label" and s.owner in own_rows:
                continue
            run = dated.get((s.owner, t.role))
            in_piece = run.inside if run is not None else t.role == "label" and s.owner in inside
            faces = INSIDE_FACES if in_piece else LABEL_FACES
            lo, hi = (t.x0, t.x1)
            if t.role != "badge" and t.face == om.SANS_400 and run is not None:
                lo, hi = _widest(t, run.anchor, faces)
            held.append((_show(t), lo, hi, None if t.role == "badge" else in_piece))
        held += [
            ("its check", g.x0, g.x1, None)
            for g in sc.glyphs
            if g.owner == s.owner and g.kind == "check"
        ]
        for what, lo, hi, in_piece in held:
            if hi <= s.x0 + EPS or lo >= s.x1 - EPS:
                if in_piece:
                    out.append(Fault("split_text", s.owner, f"{what} is off its bar, set inside"))
                continue
            on = [p for p in s.pieces if p[0] - EPS <= lo and hi <= p[1] + EPS]
            off = [p for p in stops if p[0] - EPS <= lo and hi <= p[1] + EPS]
            if not (on or off) or (in_piece is not None and bool(on) != in_piece):
                where = "in one piece" if on else "in one stop" if off else "across an edge"
                detail = f"{what} x {lo:.1f}..{hi:.1f} stands {where}, inside ink {in_piece}"
                out.append(Fault("split_text", s.owner, detail))
            if any(min(hi, b) - max(lo, a) > EPS for a, b in s.dots):
                out.append(Fault("split_text", s.owner, f"dots under {what}"))
        for a, b in stops:  # a stop shows its dots, whatever text stands in it
            if not any(min(b, v) - max(a, u) > 0 for u, v in s.dots):
                out.append(Fault("split_field", s.owner, f"{s.name!r}: bare {a:.2f}..{b:.2f}"))
        _split_shade(sc, s, out)
    entries = [label for kind, label in sc.legend if kind == "split"]
    if entries != (["Dotted: work stopped"] if any(s.dots for s in sc.shading) else []):
        out.append(Fault("split_legend", "legend", f"{entries!r} is not what the bars' dots ask"))


def _split_shade(sc: Scene, s: Shading, out: list[Fault]) -> None:
    """The finished runs of a split bar, by the oracle's own arithmetic: the done point is a whole
    day of the task (``done_part`` of its days, half up), whose x the slide's own scale gives."""
    start, finish, t0, t1 = _day(s.start), _day(s.finish), _day(sc.t0), _day(sc.t1)
    assert s.pieces is not None
    said = []
    if s.done_part is None or None in (start, finish, t0, t1):
        if s.shaded or s.mark:
            said.append(f"shaded {s.shaded!r} with done_part {s.done_part!r}")
    else:
        assert start is not None and finish is not None and t0 is not None and t1 is not None
        part = Decimal(repr(s.done_part))
        k = (part * (finish - start).days).quantize(Decimal(1), rounding=ROUND_HALF_UP)
        whole = s.done_part >= 1
        x = sc.chart[0] + ((start - t0).days + int(k)) / (t1 - t0).days * (
            sc.chart[1] - sc.chart[0]
        )
        runs = {a: (a, b) for a, b in s.shaded}
        if len(runs) != len(s.shaded):
            said.append("two finished runs from one x")
        inner = None
        for a, b in s.pieces:
            run = runs.pop(a, None)
            slack = 1e-6 if b - a > PIECE_FLOOR + 1e-6 else PIECE_FLOOR + EPS
            done = a if run is None else run[1]
            want = b if whole else min(max(x, a), b)
            if abs(done - want) > slack or done > b:
                said.append(f"piece {a:.2f}..{b:.2f} is finished to {done:.2f}, not {want:.2f}")
            if run is not None and run[1] < b - 1e-9:
                inner = run
        if runs:
            said.append(f"a finished run at no piece's start: {sorted(runs)}")
        if s.mark != (None if inner is None else (max(inner[0], inner[1] - DONE_MARK_W), inner[1])):
            said.append(f"mark {s.mark!r}, the work done ends inside {inner!r}")
    if said:
        out.append(Fault("split_shade", s.owner, f"{s.name!r}: {'; '.join(said)}"))


def _names_row(entry: str, lane: str, name: str) -> bool:
    """A177's R-13 OD-1 and F1 — whether a ``left_off`` entry names the row ``(lane, name)``:
    exactly the ONE swimlane and name the product wrote into it, read in the product's OWN words —
    ``f"{i.lane} · {i.name} ({item_when(i)}, {spoken.at(i.row, i.uid)})"`` (a Timeline item,
    ``reports/onepager.py``) or ``f"{r.lane} · {r.name} — {r.status} ({_row_when(r)})"`` (a
    Compare row, ``reports/onepager_compare.py``).

    The entry is read from the RIGHT. Its trailing group (from the LAST ``" ("`` to the closing
    ``")"``) holds no parenthesis: ``item_when`` / ``_row_when`` are ``m/d/yy`` dates joined by
    ``" to "`` and ``", "`` (``prior …`` / ``current …``), ``Words.at`` is ``row <n>`` (a sheet
    row) or, for a schedule's task, ``Unique ID <n>`` — ``str(task.uid)`` of the reader's
    ``int(raw)``, so a whole number that may be NEGATIVE (``schedule_read`` reads ``-5``; a
    restored record's is checked by ``session_payload._UID``). A group ending ``row <n>`` /
    ``Unique ID <n>`` is a Timeline entry's; one that is empty or starts ``prior `` /
    ``current `` is a Compare entry's, and then
    `` — <status>`` (one of the seven ``onepager_compare.STATUSES`` words) is stripped too. What
    remains must EQUAL ``"<swimlane> · <name>"``: the name exactly, the swimlane by its identity
    (:func:`_fold`). So a name that is a prefix of another row's ('Pour' / 'Pour (phase 2)') or
    inside it ('464' / 'R1464') never matches that row's entry, and a name holding ``" ("``,
    ``" · "`` or ``" — "`` still matches its own. A risk's entry (``"risk: <swimlane> · …"``)
    names no row (its remainder starts ``"risk: "``) — unless a swimlane is itself named
    ``"risk: …"``: on a Timeline slide the product's own text cannot tell the two apart; on a
    Compare slide it can (a compared row's entry carries `` — <status>`` and a prior/current
    group, a risk's does not), but this reader is not told the slide's kind, so there such a
    risk entry may stand for a row of that swimlane — a blind spot that can only HIDE a missing
    row, never invent one (no swimlane of either population is named so; F1-v-r1). An entry in
    neither shape names nothing. A STRUCTURED entry (a mapping with ``name`` and ``lane``, which
    :func:`scene` keeps as ``"<name> <mapping>"``; no product writes one) names the row whose
    name and swimlane it holds."""
    head = f"{name} {{"
    if entry.startswith(head):
        try:
            held = ast.literal_eval(entry[len(head) - 1 :])
        except (ValueError, SyntaxError):
            held = None
        if isinstance(held, dict) and held.get("name") == name:
            return _fold(str(held.get("lane", ""))) == _fold(lane)
    at = entry.rfind(" (")
    if at < 0 or not entry.endswith(")"):
        return False
    group, rest = entry[at + 2 : -1], entry[:at]
    if "(" in group or ")" in group:
        return False
    if re.fullmatch(r"(?:.*, )?(?:row [0-9]+|Unique ID -?[0-9]+)", group, re.DOTALL) is None:
        if group and not group.startswith(("prior ", "current ")):
            return False
        statuses = ("slipped", "pulled in", "start moved", "unchanged", "new", "removed")
        tail = next(
            (f" — {s}" for s in (*statuses, "ambiguous") if rest.endswith(f" — {s}")),
            None,
        )
        if tail is None:
            return False
        rest = rest[: -len(tail)]
    mine = f" · {name}"
    return rest.endswith(mine) and _fold(rest[: -len(mine)]) == _fold(lane)


def _expect_faults(sc: Scene, expect: Expect, out: list[Fault]) -> None:
    # A177's R-7: two rows may share swimlane AND name — each expected row is one drawn item of
    # that swimlane and name, or one ``left_off`` entry naming it (:func:`_names_row`, R-13 OD-1)
    # (each drawn item and each entry stands for ONE row): the rows not drawn are MATCHED to the
    # entries — a maximum matching (augmenting paths), so no row takes the entry another needs
    lane_of = {i: name for i, name, *_rest in sc.lanes}
    drawn = Counter((_fold(lane_of.get(lane, "")), name) for _i, name, lane, *_rest in sc.items)
    spellings: dict[str, set[str]] = {}
    for lane in (*expect.lanes, *(lane for lane, _name in expect.items)):
        spellings.setdefault(_fold(lane), set()).add(lane)
    left = list(sc.left_off)
    unseen: list[tuple[str, str]] = []
    for lane, name in expect.items:
        if drawn[(_fold(lane), name)] > 0:
            drawn[(_fold(lane), name)] -= 1
        else:
            unseen.append((lane, name))
    holder: dict[int, int] = {}  # entry index -> the unseen row it names

    def place(r: int, seen: set[int]) -> bool:
        lane, name = unseen[r]
        own = [j for j, e in enumerate(left) if j not in seen and name in e]
        own = [j for j in own if _names_row(left[j], lane, name)]
        for j in own:  # a free entry first: a namesake's chain never runs deep
            if j not in holder:
                holder[j] = r
                return True
        for j in own:
            seen.add(j)
            if place(holder[j], seen):
                holder[j] = r
                return True
        return False

    for r, (lane, name) in enumerate(unseen):
        if not place(r, set()):
            out.append(
                Fault("item_missing", "expect", f"{name!r} of {lane!r}: not drawn, not named")
            )
    if expect.title and not segmentation(expect.title, sc.title_lines)[0]:
        out.append(Fault("title_cut", "title", f"{sc.title_lines!r} is not {expect.title!r}"))
    populated = {lane for _i, _name, lane, *_rest in sc.items}
    for i, name, *_rest in sc.lanes:
        known = spellings.get(_fold(name))
        if i in populated and known is not None and name not in known:
            out.append(Fault("lane_not_operators", f"lane:{i}", f"{name!r}, the list has {known}"))


def judge(
    sc: Scene, *, expect: Expect | None = None, furniture: Iterable[Box] = ()
) -> tuple[list[Fault], list[Fault]]:
    """``(faults, advisories)`` of a scene. ``furniture`` are texts a painter adds that no
    layout field carries (a deck's source line, read-me and CUI strips): they are held to the
    slide and to the no-overlap rule like any other text."""
    sc = replace(sc, texts=[*sc.texts, *furniture])
    if expect is not None:
        names = (expect.title, *expect.lanes, *(name for _lane, name in expect.items))
        sc.operator_strings = [*sc.operator_strings, *names]
    out: list[Fault] = []
    notes: list[Fault] = []
    for t in sc.texts:
        if t.x0 < -EPS or t.y0 < -EPS or t.x1 > sc.w + EPS or t.y1 > sc.h + EPS:
            kind = "link_tag_off_slide" if t.role == "tag" else "off_slide"
            (notes if t.role == "tag" else out).append(Fault(kind, t.owner, _show(t)))
        if t.role == "legend" and t.y0 < sc.legend_y0 - EPS:
            out.append(
                Fault("legend_above_rule", t.owner, f"{_show(t)} \u2014 rule {sc.legend_y0:.1f}")
            )
    lane_of = {i: (y0, y1) for i, _n, _l, _a, _b, y0, y1, _pt in sc.lanes}
    item_lane = {f"item:{i}": lane for i, _name, lane, *_rest in sc.items}
    for g in sc.glyphs:
        box = f"{g.kind} x {g.x0:.1f}..{g.x1:.1f} y {g.y0:.1f}..{g.y1:.1f}"
        if g.x0 < -EPS or g.y0 < -EPS or g.x1 > sc.w + EPS or g.y1 > sc.h + EPS:
            out.append(Fault("shape_off_slide", g.owner, box))
        band = lane_of.get(item_lane.get(g.owner, -1))
        shaped = band is not None and g.kind in ("bar", "diamond", "triangle", "ghost")
        if shaped and band is not None and (g.y0 < band[0] - EPS or g.y1 > band[1] + EPS):
            detail = f"{box}, band {band[0]:.1f}..{band[1]:.1f}"
            out.append(Fault("shape_outside_band", g.owner, detail))
    _sweep(sc, out, notes)
    _lane_faults(sc, out)
    _string_faults(sc, out)
    _today_faults(sc, out, notes)
    _whose_label_faults(sc, out)
    _date_faults(sc, expect, out, notes)
    _progress_faults(sc, expect, out)
    _split_faults(sc, out)
    if sc.chosen is not None:
        boxes = {t.owner: _rect(t) for t in sc.texts if t.role == TIER_ROLE}
        out += [Fault(*f) for f in timescale_oracle.tier_faults(sc.chosen, boxes)]
    if expect is not None:
        _expect_faults(sc, expect, out)
    # the advisory report: links (flag F5), an inside label wider than its bar, short reserves
    plain = [t for t in sc.texts if t.role != "tag"]
    for kind, parts in (("link_shaft_on_text", sc.shafts), ("link_head_on_text", sc.heads)):
        crossed: set[tuple[str, str, int]] = set()  # a shaft of three legs is one shaft
        for owner, *rect in parts:
            for t in plain:
                once = (owner, t.role, t.n)
                if once not in crossed and _hit((rect[0], rect[1], rect[2], rect[3]), _rect(t)):
                    crossed.add(once)
                    notes.append(Fault(kind, owner, _show(t)))
    labels = {t.owner: t for t in reversed(sc.texts) if t.role == "label"}
    for i, _name, _lane, _painted, inside, bar in sc.items:
        lab = labels.get(f"item:{i}")
        if not inside or lab is None or bar is None:
            continue
        if lab.x0 < bar[0] - EPS or lab.x1 > bar[1] + EPS:
            detail = f"{_show(lab)} in a bar x {bar[0]:.1f}..{bar[1]:.1f}"
            notes.append(Fault("inside_overflow", lab.owner, detail))
    for where, reserved, t in sc.reserves:
        if t.x1 - t.x0 > reserved + EPS:
            detail = f"{where} reserves {reserved:.1f} for {t.x1 - t.x0:.1f}: {_show(t)}"
            notes.append(Fault("reserve_short", t.owner, detail))
    return out, notes


def faults(
    layout: Any,
    *,
    expect: Expect | None = None,
    measured: Mapping[tuple[str, int], tuple[float, float]] | None = None,
    furniture: Iterable[Box] = (),
) -> list[Fault]:
    """Every page-space fault of a ``Layout`` or ``CompareLayout`` — ``[]`` is the pass."""
    return judge(scene(layout, measured), expect=expect, furniture=furniture)[0]


def advisories(
    layout: Any, *, measured: Mapping[tuple[str, int], tuple[float, float]] | None = None
) -> list[Fault]:
    """What is counted and reported but not failed (:data:`ADVISORY_KINDS`; flag F5)."""
    return judge(scene(layout, measured))[1]


def by_kind(found: Iterable[Fault]) -> dict[str, int]:
    """``{kind: count}``, most frequent first — the shape a report states."""
    return dict(Counter(f.kind for f in found).most_common())


def text_boxes(layout: Any) -> list[Box]:
    """Every text the painter draws, as the model sizes it — what a browser test matches its
    measured ``<text>`` elements against, by ``(role, n)``."""
    return scene(layout).texts
