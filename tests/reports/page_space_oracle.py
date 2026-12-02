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

THE PAGE (ADR-0546, A2 and D9 "every slide" — LODESTAR 2.3 lets the operator ask for one of two
pages, :data:`PAGES`). A slide can keep every rule above and still be on the WRONG PAGE: the
plan attack of 2026-12-01 changed only the layout's ``W`` and ``H`` to 1224 x 792 and this
module found ZERO faults on 648 slides — the Timelines said "1224 x 792" and drew their chart,
legend and header in the top-left 960 x 540, the Compares stayed 960 x 540. Two things closed
that:

* NOTHING IS SUPPLIED. The page (``w``, ``h``), the slide's zones and every SIZE a text is
  set at are read FROM THE LAYOUT, and there is no default for any of them (:data:`REQUIRED`,
  and with them a Compare's column, a swimlane's ``name_pt``, a summary box's ``pt``, a link
  tag's ``tag_pt`` and — when a data date is drawn — the caption's place): a layout that does
  not state one is refused — :func:`scene` raises :class:`FieldMissing`, :func:`faults`
  reports ``field_missing`` by field. A missing field is a fault, never a pass. (Until 2.3 a
  layout without ``w`` was judged as a 960 x 540 slide, and one without ``label_pt`` as a
  slide whose labels were nothing wide — which overlap nothing.) STILL READ WITH A FALLBACK,
  as in 2.2: where one item, swimlane, legend entry, box or tick stands (its own x / y fields,
  0.0 when absent) — a layout object always carries them; a hand-built one must.
* SIX RULES tie a zone to the page the layout SAYS it is on (``w`` x ``h``). The furniture is
  the 16:9 slide's, in points, on either page (ruling 3) — the constants under "the page":

  - ``page_not_asked`` (R1) — the layout's page is the page that was ASKED for
    (:attr:`Expect.page`). The only rule that needs the ask: a Compare that stayed 960 x 540
    is a correct 16:9 slide, and wrong only because 11 x 17 was asked for.
  - ``content_right`` (R2) — the content ends ``w - 16``: a Compare's ``summary_x1``, a
    Timeline's ``x1``. And the chart that field states is the chart that is DRAWN: the time
    scale's year bands end exactly at ``x1`` (a field is what the layout says; the bands are
    where every painter draws the scale).
  - ``chart_meets_summary`` (R3) — on a Compare the CHANGE SUMMARY column is 118 pt wide and
    stands 5 pt right of the chart (a chart that stops short leaves a dead band between
    them), and every box of the column spans exactly that column.
  - ``legend_not_at_foot`` (R4) — the legend's rule stands ``h - 36``, the ink of its last
    line no lower than ``h - 17.5``; a legend that needs more lines grows UPWARD — its rule
    rises and its last line's ink ends exactly ``h - 17.5``. A rule anywhere else (the 16:9
    legend in the middle of an 11 x 17 page) or ink past that floor is a fault.
  - ``lanes_short_of_caption`` (R5) — between the last swimlane band (``lanes_y1``) and the
    legend's rule stands the data-date caption and nothing else: one caption line and at most
    :data:`CAPTION_AIR` of air. More is page the rows should have had.
  - ``header_short_of_edge`` (R6) — the title and the subtitle are fitted to the zone from
    the name column's left edge to the content's right edge: a line breaks only where the
    next word would pass that edge, a word is broken only when no line of the zone holds it
    whole, and a one-line title under its full size could not be a point larger. "Fits" is
    judged in EVERY face a painter sets the line in, at that painter's scale
    (:data:`TITLE_SET`, :data:`SUB_SET`). REFUSED, NOT JUDGED: a slide of a DECK reserves
    room at the header's right edge for its slide tag and notes (``deck_marks``), as wide as
    the widest form on ANY slide of the deck. This slide cannot state that edge, so a slide
    that carries deck marks is named by this rule until the deck's oracle supplies it (S0b)
    — never passed against the whole width, never silently skipped.

  R2 to R6 read the layout's own FIELDS (kept in :class:`Scene`), never a measured box: a
  painter's proof that replaces ``texts`` gets the same verdict as the model.

SIZES NO LAYOUT FIELD CARRIES (:data:`PAINTER_SIZES`). Three texts are sized by the painter
alone — the year label, the CHANGE SUMMARY head and the data-date caption — so their sizes
here are this module's own copies of LODESTAR's stylesheet. ``test_onepager_page_space.py``
pins each against ``lodestar_studio.css``: a painter that changes one cannot leave this model
silently stale. Every OTHER size is the layout's own field, and required.

THE 2.3 SLIDE RULES (ADR-0546, D9 "every slide" — stage S0b; :data:`OPT_IN_KINDS`). The
operator's ask of 2026-12-01 — nothing is ever omitted because it does not fit, and nothing is
drawn under 7 pt to make it fit — is six more things a slide can get wrong with every box of
the rules above apart. Each is FALSE on slides LODESTAR 2.2 draws (measured on the pristine
population before it was trusted: the counts are in the stage's notes), so each is OFF unless
the caller asks for it by name — ``faults(layout, also=OPT_IN_KINDS)`` — and the deck's oracle
(``deck_oracle.py``) asks for all of them on every slide of a deck:

* ``legend_chip_missing`` — every swimlane band of THIS slide has its colour chip in the
  legend (ruling 5: a slide's legend carries what that slide draws; 2.2 let the chips yield).
* ``year_label_missing`` — every year of the time scale is labelled. Only ruling 6's tier may
  leave one bare: where a MIDDLE band is narrower than its own label, every k-th year is
  labelled — regularly, k the smallest that fits (:data:`YEAR_GAP_MOST`), never none.
* ``text_under_floor`` — no text painted on the slide is under :data:`FLOOR_PT`, in slide
  points (ruling 1). ``where`` is the text's ROLE, so the ruling's two tiers are a split of the
  roles: :data:`FLOOR_TIER_A` (labels, NEW / REMOVED tags, swimlane names, CHANGE SUMMARY
  lines, and the texts 2.3 itself adds — deck marks, key lines) and every other role (tier B).
  The sizes of the year labels, the CHANGE SUMMARY head and the data-date caption are the
  layout's ``year_pt`` / ``sum_head_pt`` / ``caption_pt`` when it states them, else this
  module's copies of the 2.2 painter's (7, 5.5 and 6): by those they are then judged.
* ``change_not_shown`` — a CHANGE SUMMARY box says what it shows of its swimlane's change log
  and points INTO THE DECK for the rest: it states ``head``, ``counts``, ``entries``, ``more``,
  ``more_slide``, ``more_slide_to`` (the contract's Field contract); its lines are all
  accounted for; each entry's lines carry its item's whole name and are of a row drawn in the
  box's own band; a pointer is its LAST line and reads ``+N … on slide m``; and no line points
  at "the change log" (2.2's ``+N more in the change log`` left the rest in the Excel export).
* ``word_broken_needlessly`` — a word of a swimlane's name is broken across lines only when
  it is wider than the WIDEST name column's line at the floor (:data:`NAME_COLUMNS`, 7 pt, in
  every face a painter sets a name in): a word that fits there was broken for rows, not need.
* ``marking_missing`` — the CUI marking stands at the top AND at the foot of the slide, and the
  source line is on it (Law 1). No layout field carries them: they are the exporters' own
  furniture, so the rule judges the boxes a painter's proof hands over (``furniture``) against
  the marking and the source the caller ASKED for (:attr:`Expect.marking`, ``.source``).

WHAT A SLIDE OF A DECK ADDS, read whenever the layout carries it (no 2.2 layout does):
``deck_marks`` (the slide tag and continuation notes, as placed text — role ``deck-mark``),
``link_key`` (the stubs' key lines in the legend zone — role ``link-key``; they count toward
the legend's lowest ink), ``legend[].lines`` (a wrapped legend entry) and ``lanes[].mark``
(``"(continued)"``: the band's painted lines spell its name and then the mark; the band's
swimlane is its ``name``, whatever its mark).

FIELDS THE LAYOUT MAY ADD (read with the 2.2 behaviour when absent — none of them is a page
dimension or a size):

``title_lines``, ``subtitle_lines``
    when the title (subtitle) wraps, its lines — line ``j`` on the baseline
    ``title_y + j * 1.2 * title_pt`` (``sub_y``, ``sub_pt``); absent or empty: one line, the
    ``title`` (``subtitle``) itself. The SIZES ``title_pt`` / ``sub_pt`` are required.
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
``left_off``
    the rows the slide could not draw at the emergency floor, each named. An item the caller
    expected (:class:`Expect`) is a fault when it is neither drawn nor named there.
"""

from __future__ import annotations

import datetime as dt
import math
import re
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from itertools import pairwise
from typing import Any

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

#: The sizes no layout field carries, by the rule of LODESTAR's stylesheet that sets them
#: (``lodestar_studio.css``; pinned against it by ``test_onepager_page_space.py``). The link tag
#: is not one of them: the layout emits ``tag_pt``.
PAINTER_SIZES: Mapping[str, float] = {
    ".lss-year-label": YEAR_PT,
    ".lss-sum-head": SUM_HEAD_PT,
    ".lss-dd text": CAPTION_PT,
}

# ── the page (ADR-0546, A2 / D9) ──────────────────────────────────────────────────────────────

#: The two pages the operator may ask for (D6), keyed as the session setting spells them, each
#: ``(w, h)`` in points. What an ASK is compared WITH (:attr:`Expect.page`) — never a default
#: for a layout's own ``w`` / ``h``, which the oracle has none of (:data:`REQUIRED`).
PAGES: Mapping[str, tuple[float, float]] = {"16x9": (960.0, 540.0), "11x17": (1224.0, 792.0)}
#: THE PAGE'S FURNITURE, in points on EITHER page (ruling 3: the 16:9 margins and zones on the
#: larger sheet; A2: ``right = w - 16``, ``legend_y0 = h - 36``, ``legend_floor = h - 17.5``).
#: The content ends this far inside the page's right edge ...
PAGE_RIGHT = 16.0
#: ... the legend's rule stands this far above the page's foot, and the ink of the legend's last
#: line ends no lower than this far above it (the exporters' source line begins there).
LEGEND_FOOT, LEGEND_FLOOR = 36.0, 17.5
#: A Compare's CHANGE SUMMARY column: this wide (D5: "the width does not change") and this far
#: right of the chart's edge.
SUMMARY_W, SUMMARY_GAP = 118.0, 5.0
#: The most AIR about the data-date caption in its strip between the last band and the legend's
#: rule (R5): the strip is one caption line (:data:`CAPTION_PT`) and at most this — 2.2 leaves
#: 1.5 (0.7 over the caption's box, 0.8 under it to the rule).
CAPTION_AIR = 2.0
#: The faces a header line is set in, each with the scale of the painter that sets it (R6):
#: LODESTAR's slide at the layout's sizes (Space Grotesk 600; IBM Plex Mono), and the two
#: exporters and the Polaris² pages at 16/15 and 7.5/6.2 of them (Helvetica-Bold; Helvetica) —
#: read off ``pptx.py`` (``title_pt * TITLE_EXPORT_F``), ``onepager.js`` / ``onepager_compare.js``
#: (``TITLE_F``, ``SUB_F``). A line FITS when it fits in each.
TITLE_SET: tuple[tuple[str, float], ...] = (
    (om.DISPLAY_600, 1.0),
    (om.HELVETICA_BOLD, 16.0 / 15.0),
)
SUB_SET: tuple[tuple[str, float], ...] = ((om.MONO, 1.0), (om.HELVETICA, 7.5 / 6.2))
#: A title's FULL size — the largest any slide sets one, LODESTAR's design size — and how much
#: larger a one-line title under it must NOT be able to be (R6): a title stepped down to fit a
#: zone a point of type narrower than this page's was fitted to another page's zone.
TITLE_FULL_PT, HEADER_SLACK_PT = 15.0, 1.0

#: What every layout must STATE — the page, the slide's zones and its sizes. None has a default
#: here. A Compare (a layout that carries any of ``summaries`` / ``summary_x0`` / ``summary_x1``)
#: owes :data:`REQUIRED_COMPARE` too, and a slide that draws a data date (``today_x``) where its
#: caption stands (:data:`REQUIRED_DATED`); every swimlane its ``name_pt``, every summary box
#: its ``pt``, every logic link that draws a tag its ``tag_pt``.
REQUIRED: tuple[str, ...] = (
    "w",
    "h",
    "lane_col_x0",
    "lane_col_x1",
    "x1",
    "year_y0",
    "mon_y1",
    "lanes_y0",
    "lanes_y1",
    "legend_y0",
    "title_y",
    "title_pt",
    "sub_y",
    "sub_pt",
    "month_pt",
    "legend_pt",
    "label_pt",
    "bar_h",
    "ms",
)
REQUIRED_COMPARE: tuple[str, ...] = ("summary_x0", "summary_x1")
REQUIRED_DATED: tuple[str, ...] = ("today_label_x", "today_label_y")

# ── the floor, the name columns and the deck's furniture (ADR-0546, D1 / D7 / D9) ─────────────

#: The floor (ruling 1): no text painted on a slide is set under this, in slide points.
FLOOR_PT = 7.0
#: Tier A of the floor, by ROLE — what 2.2 steps DOWN to make a list fit (item labels, the NEW /
#: REMOVED / DUPLICATE NAME tags set at the label's size, swimlane names, CHANGE SUMMARY lines)
#: and the texts 2.3 itself adds, which have no 2.2 design size to hold (a deck's marks, a
#: stub's key line). Every other role is tier B: a text at a DESIGN size under 7 pt today.
FLOOR_TIER_A: tuple[str, ...] = ("label", "badge", "lane-name", "summary", "deck-mark", "link-key")
#: The name column's candidate right edges (``lane_col_x1``) — this module's COPY, written from
#: the contract (108 to 210 by 17) and pinned to the layout's ``GUTTERS`` by
#: ``test_onepager_deck.py``. The layout wraps a name this far inside its cell.
NAME_COLUMNS: tuple[float, ...] = (108.0, 125.0, 142.0, 159.0, 176.0, 193.0, 210.0)
NAME_WRAP_INSET = 2.0
#: The faces a swimlane's name is set in (LODESTAR; the two exporters).
NAME_FACES: tuple[str, ...] = (om.SANS_600, om.HELVETICA_BOLD)
#: A legend row's pitch is the legend's size plus this (a wrapped entry's lines stand on rows).
LEGEND_ROW_GAP = 4.5
#: The faces a deck mark is set in, at exactly its ``size`` (no export factor): LODESTAR's mono
#: face, the exporters' Helvetica. A stub's key line is set in the legend's faces.
MARK_FACES: tuple[str, ...] = (om.MONO, om.HELVETICA)
#: The most air a year label is asked to keep from the next one before a DENSER labelling is
#: called possible (``year_label_missing``, ruling 6: "k the smallest that fits").
YEAR_GAP_MOST = 6.0
#: How near the page's top and foot a marking strip stands (the exporters set it 1 pt in, 8 tall).
MARKING_STRIP = 12.0
#: Bands stand this far apart (D2 / the Field contract: "bands 2 pt apart, together filling the
#: lanes zone to ``lanes_y1``").
BAND_GAP = 2.0
#: A legend entry's ADVANCE along its row: its symbol cell (:data:`LEGEND_TEXT_DX`), its text in
#: the widest face a painter sets it in, and this much air before the next entry (measured on
#: every entry of the 2.2 population at both pages: 9.0 to the last digit). Ruling 13 is judged
#: by it — never by the ``w`` an entry states, which a layout could inflate to excuse a wrap.
LEGEND_ENTRY_GAP = 9.0
#: A subtitle's FULL size as LODESTAR 2.2 designed it — the least any ruling lets a full size
#: be (ruling 1 only raises it). A one-line subtitle UNDER it was stepped down (R6).
SUB_FULL_PT = 6.2
#: What a legend entry STANDS FOR, by its ``kind`` (ruling 11: a slide's legend is exactly what
#: that slide draws) — the things :func:`scene` finds drawn, by the same names. A chip
#: (``lane``) is judged by ``legend_chip_missing`` / ``legend_lane_cut``; a risk entry is
#: ``risk-<probability>``, for a risk of that probability.
LEGEND_THINGS: tuple[str, ...] = (
    "activity",  # a bar - and, on a Compare (which has no ``milestone`` entry), any current shape
    "milestone",  # a milestone's diamond (a Timeline)
    "ghost",  # a PRIOR ghost
    "slip",  # a connector to a LATER finish
    "pull",  # a connector to an EARLIER finish
    "new",  # a NEW tag
    "removed",  # a REMOVED tag
    "done",  # a completion check
    "today",  # the data-date line
    "link",  # a logic link, whole or as a stub
)

# ── flags (one constant each, cheap to reverse — the contract's own convention) ───────────────

#: The data-date line through a MONTH or YEAR label is a fault like the line through an item
#: label (``today_line_on_text``). The contract's amendment names item labels only; the
#: operator's sentence ("information ... overlap other information") does not stop at them, and
#: a gap in ``today_gaps`` settles either. ``False`` demotes it to the advisory report.
TODAY_LINE_ON_HEADER_IS_FAULT = True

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
    # ── the page (ADR-0546): see :data:`PAGE_KINDS` ──
    "field_missing",  # the layout does not emit a field the oracle needs: nothing is supplied
    "page_not_asked",  # R1: the layout's page (w x h) is not the page that was asked for
    "content_right",  # R2: the content does not end 16 pt inside the page's right edge
    "chart_meets_summary",  # R3: the chart and the CHANGE SUMMARY column do not meet as designed
    "legend_not_at_foot",  # R4: the legend is not in the zone at the foot of its page
    "lanes_short_of_caption",  # R5: the swimlanes end short of the data-date caption's strip
    "header_short_of_edge",  # R6: the title / subtitle was not fitted to this page's header zone
    "legend_wrapped_short",  # R7 (ruling 13): a legend row wraps although its next entry fits
    # ── what the ASK carries since 2.3 (ADR-0546, D9): only with ``Expect.risks`` / ``.links`` ──
    "risk_missing",  # an expected risk is neither drawn as a risk in its swimlane nor named
    "link_missing",  # an expected link is neither drawn nor explained by a link note
)
#: The 2.3 slide rules (ADR-0546, D9 "every slide"; the module docstring). FALSE on slides 2.2
#: draws, so each is judged only when the caller names it: ``faults(layout, also=...)``.
OPT_IN_KINDS: tuple[str, ...] = (
    "legend_chip_missing",  # a swimlane band of the slide has no colour chip in the legend
    "year_label_missing",  # a year of the time scale carries no label (outside ruling 6's tier)
    "text_under_floor",  # a text is set under 7 pt; ``where`` is its role (FLOOR_TIER_A / tier B)
    "change_not_shown",  # a CHANGE SUMMARY box does not say, or point into the deck for, the rest
    "word_broken_needlessly",  # a name's word is broken although the widest column holds it at 7
    "marking_missing",  # the CUI marking (top, foot), the source or the read-me is not on the slide
    "legend_not_what_is_drawn",  # ruling 11: an entry for nothing drawn, a thing with no entry
)
#: The seven rules that tie a zone to the page (R1 to R7, in order).
PAGE_KINDS: tuple[str, ...] = (
    "page_not_asked",
    "content_right",
    "chart_meets_summary",
    "legend_not_at_foot",
    "lanes_short_of_caption",
    "header_short_of_edge",
    "legend_wrapped_short",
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
    ghost | check | connector | legend | rule | marker); ``form`` how its ink fills that box — a
    ``rect``, a ``diamond`` (the rhombus inscribed in it), a ``triangle`` (apex up, as a risk is
    drawn), a ``tip`` (apex DOWN, as the data-date marker is) or a ``disc`` — so a text beside
    a diamond's empty corner is not called an overlap."""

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


class FieldMissing(ValueError):
    """A layout does not EMIT something the oracle needs (:data:`REQUIRED`): ``fields`` names
    each. Raised by :func:`scene` — there is no slide to judge on a page nobody stated."""

    def __init__(self, fields: Sequence[str]) -> None:
        self.fields = tuple(fields)
        super().__init__(
            "the layout does not emit " + ", ".join(repr(f) for f in self.fields) + " (a finite"
            " number): the oracle supplies no page, zone or size of its own"
        )


@dataclass(frozen=True)
class Expect:
    """What was ASKED of the slide: the swimlane names as the operator's list spells them, every
    row as ``(swimlane, name)``, the slide's title — and the PAGE, which has no default: an
    expectation that names no page cannot be built."""

    lanes: tuple[str, ...] = ()
    items: tuple[tuple[str, str], ...] = ()
    #: the title the caller asked for ("" = not checked): the painted line(s) must spell it
    title: str = ""
    #: the page that was asked for, ``(w, h)`` in points — one of :data:`PAGES`. REQUIRED, by
    #: keyword: R1 (``page_not_asked``) holds the layout's own ``w`` x ``h`` to it
    page: tuple[float, float] = field(kw_only=True)
    #: every risk of the register that must be drawn, as ``(swimlane, name)`` (``risk_missing``)
    risks: tuple[tuple[str, str], ...] = field(default=(), kw_only=True)
    #: the operator's logic links in the order made, as ``(pred key, succ key, type)`` — each
    #: is drawn on the slide or explained by one of its link notes (``link_missing``)
    links: tuple[tuple[str, str, str], ...] = field(default=(), kw_only=True)
    #: the operator's own DATE WINDOW, ``(first day, last day)`` as ISO dates, when one was
    #: asked for (``None``: none). A link whose END's own date lies outside it is not drawn and
    #: has its note; with no window a link whose two ends are drawn is DRAWN — no note stands
    #: for it
    window: tuple[str, str] | None = field(default=None, kw_only=True)
    #: the CUI marking, the source line and the read-me line the caller asked the painter for
    #: (``marking_missing`` — judged on a painter's furniture; ``""``: that part is not judged)
    marking: str = field(default="", kw_only=True)
    source: str = field(default="", kw_only=True)
    readme: str = field(default="", kw_only=True)
    #: for a slide of a DECK: the right edge its header was fitted to, which only the deck can
    #: state (the room the widest mark of any slide takes — ``deck_oracle`` supplies it).
    #: ``None``: R6 refuses a slide that carries deck marks
    header_x1: float | None = field(default=None, kw_only=True)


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
    # ── the page's zones AS THE LAYOUT STATES THEM (the page rules read these, never a box) ──
    #: the name column's left edge (where the header and the legend's rule begin)
    col_x0: float = 0.0
    #: the chart's right edge (``x1``), and a Compare's CHANGE SUMMARY column
    #: ``(summary_x0, summary_x1)`` — ``None`` on a Timeline
    chart_x1: float = 0.0
    summary_x: tuple[float, float] | None = None
    #: where the time scale's year bands END as drawn (``None``: the layout has no band)
    scale_x1: float | None = None
    #: where the swimlanes begin and end as STATED (``lanes_y0``, ``lanes_y1``)
    lanes_y0: float = 0.0
    lanes_y1: float = 0.0
    #: the lowest ink of the legend's text as the MODEL places it (``None``: no entry)
    legend_low: float | None = None
    #: the header as fitted: ``(role, size, lines, the text they must spell)`` for the title and
    #: the subtitle
    header: list[tuple[str, float, list[str], str]] = field(default_factory=list)
    #: how many deck marks the slide carries (``deck_marks``: its slide tag and continuation
    #: notes — none on a one-slide deck): R6 refuses a header whose zone they narrow, unless
    #: the deck states the edge (:attr:`Expect.header_x1`)
    deck_marks: int = 0
    #: the leftmost ink of those marks on THIS slide (``None``: it carries none)
    mark_x0: float | None = None
    # ── what the 2.3 rules read (ADR-0546; see :data:`OPT_IN_KINDS`) ──
    #: per swimlane index: its mark (``""`` or ``"(continued)"``), painted after its name
    lane_marks: dict[int, str] = field(default_factory=dict)
    #: the legend's chips, as painted: ``(label, colour)`` per entry of kind ``lane``
    chips: list[tuple[str, Any]] = field(default_factory=list)
    #: the time scale's year bands in order: ``(x0, x1, label, whether it draws its label)``,
    #: and the size the year labels are set at
    years: list[tuple[float, float, str, bool]] = field(default_factory=list)
    year_pt: float = 0.0
    #: the size the data-date caption is set at (the layout's ``caption_pt``, else 2.2's)
    caption_pt: float = CAPTION_PT
    #: the sizes of the three painter-sized texts the layout does NOT state although the slide
    #: draws them (``year_pt``, ``sum_head_pt``, ``caption_pt``): ruling 9 — optional until
    #: every text is held to the floor, REQUIRED then (``text_under_floor`` names each)
    unstated_sizes: list[str] = field(default_factory=list)
    #: the time scale as STATED: ``(t0, t1)`` as day ordinals and the chart's ``(x0, x1)`` —
    #: ``None`` when ``t0`` / ``t1`` are not ISO dates in order or ``x0`` is not a number
    scale: tuple[int, int, float, float] | None = None
    #: per item KEY: whether it draws a CURRENT shape here, and its own ``(start, finish)`` as
    #: day ordinals (``None``: the item states no dates) — what a logic link's END is
    shaped: dict[str, bool] = field(default_factory=dict)
    dated: dict[str, tuple[int, int] | None] = field(default_factory=dict)
    #: the year row's top, and the y the data-date line and its head START at (ruling 15:
    #: ``today_y0`` — the year row's top unless the layout lowers it to the row's foot)
    year_y0: float = 0.0
    today_y0: float = 0.0
    #: the legend's entries in order: ``(index, kind, label, x, baseline y, lines painted, the
    #: width of its text in the widest face a painter sets it in)``
    legend: list[tuple[int, str, str, float, float, int, float]] = field(default_factory=list)
    #: the KINDS OF THING the slide draws, named as a legend entry's kind names them
    #: (:data:`LEGEND_THINGS`, and ``risk-<probability>``)
    drawn: set[str] = field(default_factory=set)
    #: the indices of the items that are RISKS, and every item's Unique ID (``""``: none)
    risks: set[int] = field(default_factory=set)
    uids: dict[int, str] = field(default_factory=dict)
    #: the logic links as drawn — ``(pred key, succ key, kind)`` — and the slide's link notes
    links: list[tuple[str, str, str]] = field(default_factory=list)
    link_notes: list[str] = field(default_factory=list)
    #: per summary box: ``(index, the position of its band, its lines, the box itself)`` —
    #: ``change_not_shown`` reads what the box STATES it shows off the last
    boxes: list[tuple[int, int, list[str], Any]] = field(default_factory=list)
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
    #: wrapped legend entries whose lines do not spell their label: (owner, label, lines)
    legend_cut: list[tuple[str, str, list[str]]] = field(default_factory=list)
    title_lines: list[str] = field(default_factory=list)
    left_off: list[str] = field(default_factory=list)
    #: every string the layout emitted, with where: the ellipsis rule reads these
    strings: list[tuple[str, str]] = field(default_factory=list)
    operator_strings: list[str] = field(default_factory=list)


# ── reading a layout (the dataclass or its JSON) ──────────────────────────────────────────────


_ABSENT: Any = object()


def _get(obj: Any, name: str, default: Any = None) -> Any:
    if isinstance(obj, Mapping):
        return obj.get(name, default)
    return getattr(obj, name, default)


def _num(obj: Any, name: str, default: float) -> float:
    value = _get(obj, name)
    return float(default if value is None else value)


def _stated(obj: Any, name: str) -> float | None:
    """``obj``'s field ``name`` as a finite number, or ``None`` — absent, null, not a number
    (a flag or a string is not one), not finite. Never a default."""
    value = _get(obj, name)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(value) else None


def _day(value: Any) -> int | None:
    """An ISO date (``"2027-06-27"``, or a ``date``) as its day ordinal — ``None`` when the
    field is absent or is no date."""
    if isinstance(value, dt.datetime):
        return value.date().toordinal()
    if isinstance(value, dt.date):
        return value.toordinal()
    try:
        return dt.date.fromisoformat(str(value)[:10]).toordinal() if value else None
    except ValueError:
        return None


def _ink(baseline: float, pt: float) -> tuple[float, float]:
    return baseline - ASCENT * pt, baseline + DESCENT * pt


class _Builder:
    def __init__(self, layout: Any, measured: Mapping[tuple[str, int], tuple[float, float]] | None):
        self.lay = layout
        self.measured = dict(measured or {})
        self.count: Counter[str] = Counter()
        #: the required fields this layout does not emit — :func:`scene` raises with them
        self.missing: list[str] = []
        self.sc = Scene(w=self.need("w", positive=True), h=self.need("h", positive=True))

    def need(
        self, name: str, *, of: Any = _ABSENT, where: str = "", positive: bool = False
    ) -> float:
        """The REQUIRED field ``name`` (of the layout, or of ``of`` — then named ``where``).
        One that is not stated is recorded and the build goes on with 0.0 ONLY so that every
        missing field is found in one pass: :func:`scene` then raises, and no scene exists."""
        value = _stated(self.lay if of is _ABSENT else of, name)
        if value is None or (positive and value <= 0):
            self.missing.append(where or name)
            return 0.0
        return value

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
        faces: Sequence[str] = (),
    ) -> Box | None:
        """One painted run: ``text`` in ``face`` and, after it, ``extra`` in the mono face (a
        label's delta or impact run is a ``tspan`` of the same ``<text>``). ``faces`` are the
        OTHER faces a painter sets the run in at the same size: its box is then as wide as the
        widest of them (a text 2.3 adds is sized for every painter, not for LODESTAR alone)."""
        n = self.count[role]
        self.count[role] += 1
        self.sc.strings.append((where or f"{role}:{n}", text + (f" {extra}" if extra else "")))
        if not text and not extra:
            return None
        width = max(om.text_width(text, pt, f, track=track) for f in (face, *faces))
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
    measured; everything else — every y, every shape — is the layout's own fields. A layout
    that does not emit one of :data:`REQUIRED` raises :class:`FieldMissing`: no page, zone or
    size is supplied here."""
    b = _Builder(layout, measured)
    sc, lay = b.sc, layout
    col_x0, col_x1 = b.need("lane_col_x0"), b.need("lane_col_x1")
    label_pt = b.need("label_pt")
    bar_h, ms = b.need("bar_h"), b.need("ms")
    year_y0, mon_y1 = b.need("year_y0"), b.need("mon_y1")
    lanes_y1 = b.need("lanes_y1")
    sc.lanes_y0 = b.need("lanes_y0")
    sc.legend_y0 = b.need("legend_y0")
    sc.col_x0, sc.lanes_y1, sc.chart_x1 = col_x0, lanes_y1, b.need("x1")
    sc.caption_pt = _num(lay, "caption_pt", CAPTION_PT)
    sc.year_y0 = year_y0
    days = (_day(_get(lay, "t0")), _day(_get(lay, "t1")))
    chart_x0 = _stated(lay, "x0")
    if days[0] is not None and days[1] is not None and days[1] > days[0] and chart_x0 is not None:
        sc.scale = (days[0], days[1], chart_x0, sc.chart_x1)
    # a Compare is a layout that carries the CHANGE SUMMARY column, by any of its three fields
    summaries = _get(lay, "summaries")
    compare = any(_get(lay, k) is not None for k in ("summaries", *REQUIRED_COMPARE))
    if compare:
        sc.summary_x = (b.need("summary_x0"), b.need("summary_x1"))
    title, subtitle = str(_get(lay, "title", "") or ""), str(_get(lay, "subtitle", "") or "")
    sc.operator_strings += [
        str(_get(lay, "prior_source", "") or ""),
        str(_get(lay, "current_source", "") or ""),
    ]

    # ── title, subtitle ──
    title_pt, sub_pt = b.need("title_pt"), b.need("sub_pt")
    title_y, sub_y = b.need("title_y"), b.need("sub_y")
    sc.title_lines = _lines_of(lay, "title_lines", title)
    for j, line in enumerate(sc.title_lines):
        y = title_y + j * LINE_PITCH * title_pt
        b.text("title", line, col_x0, y, title_pt, om.DISPLAY_600, "frame")
    sub_lines = _lines_of(lay, "subtitle_lines", subtitle)
    for j, line in enumerate(sub_lines):
        y = sub_y + j * LINE_PITCH * sub_pt
        b.text("subtitle", line, col_x0, y, sub_pt, om.MONO, "frame")
    sc.header = [
        ("title", title_pt, list(sc.title_lines), title),
        ("subtitle", sub_pt, sub_lines, subtitle),
    ]
    # ── a deck's marks: the slide tag and the continuation notes, as PLACED text ──
    marks = list(_get(lay, "deck_marks") or ())
    sc.deck_marks = len(marks)
    for i, mark in enumerate(marks):
        pt = b.need("size", of=mark, where=f"deck_marks[{i}].size")
        x, y = _num(mark, "x", 0.0), _num(mark, "y", 0.0)
        anchor = str(_get(mark, "anchor", "start") or "start")
        for j, line in enumerate(str(s) for s in _get(mark, "lines", ()) or ()):
            box = b.text(
                "deck-mark",
                line,
                x,
                y + j * LINE_PITCH * pt,
                pt,
                MARK_FACES[0],
                f"mark:{i}",
                anchor=anchor,
                faces=MARK_FACES[1:],
            )
            if box is not None:
                sc.mark_x0 = box.x0 if sc.mark_x0 is None else min(sc.mark_x0, box.x0)

    # ── the timescale ──
    sc.year_pt = _num(lay, "year_pt", YEAR_PT)
    if _stated(lay, "year_pt") is None and (_get(lay, "years", ()) or ()):
        sc.unstated_sizes.append("year_pt")
    for band in _get(lay, "years", ()) or ():
        x0, x1 = _num(band, "x0", 0.0), _num(band, "x1", 0.0)
        sc.scale_x1 = x1 if sc.scale_x1 is None else max(sc.scale_x1, x1)
        at = _get(band, "label_x", _ABSENT)
        if at is _ABSENT:  # a layout from before the field: the painters' own old rule
            at = (x0 + x1) / 2 if x1 - x0 > YEAR_MIN_BAND else None
        # a band is LABELLED when its label is painted: a place and a text (an empty or blank
        # ``label`` at a stated ``label_x`` paints nothing — the product writes an unlabelled
        # month tick exactly so)
        said = str(_get(band, "label", "") or "")
        sc.years.append((x0, x1, said, at is not None and bool(said.strip())))
        if at is not None:
            b.text(
                "year",
                str(_get(band, "label", "")),
                float(at),
                year_y0 + YEAR_DY,
                sc.year_pt,
                om.MONO,
                "frame",
                anchor="middle",
                track=YEAR_TRACK,
            )
    month_pt = b.need("month_pt")
    for tick in _get(lay, "months", ()) or ():
        label = str(_get(tick, "label", "") or "")
        if label:
            x = _num(tick, "label_x", 0.0)
            b.text("month", label, x, mon_y1 - HEAD_DY, month_pt, om.MONO, "frame", anchor="middle")
    if sc.summary_x is not None:
        if _stated(lay, "sum_head_pt") is None:
            sc.unstated_sizes.append("sum_head_pt")
        x = sc.summary_x[0] + SUM_HEAD_DX
        b.text(
            "summary-head",
            SUM_HEAD,
            x,
            mon_y1 - HEAD_DY,
            _num(lay, "sum_head_pt", SUM_HEAD_PT),
            om.MONO,
            "frame",
            track=SUM_HEAD_TRACK,
        )

    # ── the swimlanes ──
    lanes = list(_get(lay, "lanes", ()) or ())
    for i, ln in enumerate(lanes):
        name, lines = str(_get(ln, "name", "")), [str(s) for s in _get(ln, "lines", ()) or ()]
        pt = b.need("name_pt", of=ln, where=f"lanes[{i}].name_pt")
        y0, y1 = _num(ln, "y0", 0.0), _num(ln, "y1", 0.0)
        sc.operator_strings.append(name)
        sc.lane_marks[i] = str(_get(ln, "mark", "") or "")
        sc.lanes.append(
            (i, name, lines, col_x0 + LANE_TEXT_DX, col_x1 - LANE_CELL_INSET, y0, y1, pt)
        )
        top = (y0 + y1) / 2 - (len(lines) - 1) * LINE_PITCH * pt / 2
        for j, line in enumerate(lines):
            baseline = top + j * LINE_PITCH * pt + BASELINE_F * pt
            b.text("lane-name", line, col_x0 + LANE_TEXT_DX, baseline, pt, om.SANS_600, f"lane:{i}")
    for i, s in enumerate(summaries or ()):
        lines = [str(v) for v in _get(s, "lines", ()) or ()]
        pt = b.need("pt", of=s, where=f"summaries[{i}].pt")
        x0, x1 = _num(s, "x0", 0.0), _num(s, "x1", 0.0)
        y0, y1 = _num(s, "y0", 0.0), _num(s, "y1", 0.0)
        sc.summaries.append((i, x0, x1, y0, y1))
        sc.boxes.append((i, int(_num(s, "lane", -1.0)), lines, s))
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
        sc.uids[i] = str(_get(p, "uid", "") or "")
        if risk:
            sc.risks.add(i)
            sc.drawn.add(f"risk-{str(_get(p, 'prob', '') or '').casefold()}")
        key = str(_get(p, "key", "") or "")
        if key:
            sc.shaped[key] = sc.shaped.get(key, False) or _get(p, "x0") is not None
            first = _day(_get(p, "start") or _get(p, "current_start"))
            last = _day(_get(p, "finish") or _get(p, "current_finish"))
            sc.dated[key] = None if first is None or last is None else (first, last)
        bar: tuple[float, float] | None = None
        gx0 = _get(p, "ghost_x0")
        if gx0 is not None:
            if _get(p, "ghost_milestone"):
                half = (_num(p, "ghost_ms", 0.0) or ms) / 2
                b.glyph("ghost", owner, gx0 - half, y - half, gx0 + half, y + half, "diamond")
            else:
                b.glyph("ghost", owner, gx0, y - bar_h / 2, _num(p, "ghost_x1", gx0), y + bar_h / 2)
            sc.drawn.add("ghost")
        ax0 = _get(p, "arrow_x0")
        if ax0 is not None:
            # the connector: a 0.9-pt line and, at its far end, a head as long as it is tall
            ay, ax1 = _num(p, "arrow_y", y), _num(p, "arrow_x1", ax0)
            b.glyph("connector", owner, ax0, ay - MOVE_W / 2, ax1, ay + MOVE_W / 2)
            back = ax1 - head if ax1 >= ax0 else ax1 + head
            b.glyph("connector", owner, back, ay - head / 2, ax1, ay + head / 2)
            sc.moved_to[owner] = (float(ax0), ax1)
            sc.drawn.add("pull" if ax1 < float(ax0) else "slip")
        px0 = _get(p, "x0")
        if px0 is not None:
            if risk or _get(p, "milestone"):
                half = (_num(p, "ms", 0.0) or ms) / 2
                kind = "triangle" if risk else "diamond"
                b.glyph(kind, owner, px0 - half, y - half, px0 + half, y + half, kind)
                if not risk:  # a Compare's legend has no entry of its own for a milestone
                    sc.drawn.add("activity" if compare else "milestone")
            else:
                px1 = _num(p, "x1", px0)
                b.glyph("bar", owner, px0, y - bar_h / 2, px1, y + bar_h / 2)
                bar = (min(px0, px1), max(px0, px1))
                sc.drawn.add("activity")
        if _get(p, "done") and _get(p, "done_x") is not None:
            cx, r = _num(p, "done_x", 0.0), _num(p, "done_r", 0.0)
            b.glyph("check", owner, cx - r, y - r, cx + r, y + r, "disc")
            sc.drawn.add("done")
        # the label: one run, or the wrapped lines; a delta / impact run follows the last line
        pt = _num(p, "label_pt", label_pt)
        label, badge = str(_get(p, "label", "") or ""), str(_get(p, "badge", "") or "")
        anchor = str(_get(p, "label_anchor", "start") or "start")
        extra = str((_get(p, "impact") or _get(p, "delta") if risk else _get(p, "delta")) or "")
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
            sc.drawn |= {word.casefold() for word in ("NEW", "REMOVED") if word in badge.upper()}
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

    # ── the logic links (reported, never failed: flag F5) ──
    sc.link_notes = [str(n) for n in _get(lay, "link_notes", ()) or ()]
    for i, ln in enumerate(_get(lay, "links", ()) or ()):
        owner = f"link:{i}"
        sc.drawn.add("link")
        sc.links.append(
            (str(_get(ln, "pred", "")), str(_get(ln, "succ", "")), str(_get(ln, "kind", "")))
        )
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
                b.need("tag_pt", of=ln, where=f"links[{i}].tag_pt"),
                om.MONO,
                owner,
                anchor=str(_get(ln, "tag_anchor", "start") or "start"),
            )

    # ── the data date ──
    today_x = _get(lay, "today_x")
    sc.today_y0 = year_y0
    if today_x is not None:
        # ruling 15: the line and its head START at ``today_y0`` — the year row's top, or (the
        # marker yields to a year label it cannot stand clear of) the row's foot, ``year_y1``.
        # Not stated: the year row's top, as every 2.2 painter draws it. Stated as anything
        # else it is no statement the contract knows
        said, foot = _get(lay, "today_y0"), _stated(lay, "year_y1")
        if said is not None:
            y_from = _stated(lay, "today_y0")
            places = [year_y0] if foot is None else [year_y0, foot]
            if y_from is None or not any(abs(y_from - place) <= EPS for place in places):
                b.missing.append("today_y0")
            else:
                sc.today_y0 = y_from
        if _stated(lay, "caption_pt") is None:
            sc.unstated_sizes.append("caption_pt")
        sc.drawn.add("today")
        sc.today = (float(today_x), sc.today_y0, lanes_y1)
        tx, top = float(today_x), sc.today_y0
        b.glyph("marker", "today", tx - MARK_HALF, top, tx + MARK_HALF, top + MARK_DEPTH, "tip")
        b.text(
            "caption",
            str(_get(lay, "today_label", "") or ""),
            b.need("today_label_x"),
            b.need("today_label_y"),
            sc.caption_pt,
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
    legend_pt = b.need("legend_pt")
    right = sc.chart_x1 if sc.summary_x is None else sc.summary_x[1]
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
        wrapped = [str(v) for v in _get(e, "lines", ()) or ()]
        wide = max(om.text_width(label, legend_pt, face) for face in LABEL_FACES)
        sc.legend.append(
            (i, str(_get(e, "kind", "") or ""), label, ex, ey, len(wrapped) or 1, wide)
        )
        for j, line in enumerate(wrapped or [label]):
            # a wrapped entry's lines stand on the legend's own rows, one row pitch apart
            y = ey + j * (legend_pt + LEGEND_ROW_GAP)
            box = b.text("legend", line, ex + LEGEND_TEXT_DX, y, legend_pt, om.SANS_400, owner)
            if box is not None and not wrapped and _get(e, "w") is not None:
                sc.reserves.append((f"{owner} w", _num(e, "w", 0.0) - LEGEND_TEXT_DX, box))
        if wrapped and not segmentation(label, wrapped)[0]:
            sc.legend_cut.append((owner, label, wrapped))
        if _get(e, "kind") == "lane":
            sc.legend_lanes.append(label)
            sc.chips.append((label, _get(e, "color")))
    for i, key in enumerate(_get(lay, "link_key", ()) or ()):
        pt = b.need("size", of=key, where=f"link_key[{i}].size")
        x, y = _num(key, "x", 0.0), _num(key, "y", 0.0)
        for j, line in enumerate(str(v) for v in _get(key, "lines", ()) or ()):
            b.text(
                "link-key",
                line,
                x,
                y + j * LINE_PITCH * pt,
                pt,
                LABEL_FACES[0],
                f"key:{i}",
                faces=LABEL_FACES[1:],
            )

    # the legend zone's lowest ink: its entries' lines and the stubs' key lines
    zone = [t.y1 for t in sc.texts if t.role in ("legend", "link-key")]
    sc.legend_low = max(zone, default=None)

    for entry in _get(lay, "left_off", ()) or ():
        named = _get(entry, "name") if not isinstance(entry, str) else None
        sc.left_off.append(str(entry) if named is None else f"{named} {entry}")
    if b.missing:
        raise FieldMissing(b.missing)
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
    rects: list[Box | Glyph] = [*sc.texts, *sc.glyphs]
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
            elif shape.kind == "rule" and text.role in LEGEND_ROLES:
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
            elif text.owner != shape.owner:
                out.append(Fault("label_on_glyph", text.owner, detail))
            elif not (shape.kind == "bar" and text.owner in inside_of):
                notes.append(Fault("label_on_own_glyph", text.owner, detail))


def _lane_faults(sc: Scene, out: list[Fault]) -> None:
    by_lane: dict[str, list[Box]] = {}
    for t in sc.texts:
        if t.role == "lane-name":
            by_lane.setdefault(t.owner, []).append(t)
    for i, name, lines, cell_x0, cell_x1, y0, y1, pt in sc.lanes:
        where = f"lane:{i}"
        mark = sc.lane_marks.get(i, "")
        painted = f"{name} {mark}" if mark else name
        whole, broken = segmentation(painted, lines)
        if not whole:
            out.append(Fault("lane_name_cut", where, f"{lines!r} is not {painted!r}"))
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
    for owner, label, lines in sc.legend_cut:
        out.append(Fault("legend_lane_cut", owner, f"the lines {lines!r} are not {label!r}"))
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
    if y0 > sc.year_y0 + EPS and not any(
        g0 <= sc.year_y0 + EPS and g1 >= y0 - EPS for g0, g1 in sc.today_gaps
    ):
        # ruling 15: the line starts at the year row's FOOT - and ``today_gaps`` covers the
        # year row there, so that a painter that only honours the gaps draws it right
        detail = f"the data-date line starts y {y0:.1f}, under the year row's top"
        detail += f" ({sc.year_y0:.1f}), and no gap of today_gaps {sc.today_gaps!r} covers the year"
        detail += " row: a painter that honours only the gaps draws the line through it"
        out.append(Fault("today_line_on_text", "today_gaps", detail))
    for t in sc.texts:
        if t.owner == "today" or not _hit(line, _rect(t)):
            continue
        slack = 0.1 * t.pt
        if any(g0 <= t.y0 + slack and g1 >= t.y1 - slack for g0, g1 in sc.today_gaps):
            continue
        detail = f"line x {x:.1f} through {_show(t)}"
        if t.role == "tag":
            notes.append(Fault("today_line_on_link_tag", t.owner, detail))
        elif t.role in ("label", "badge"):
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
#: The roles of the texts that stand in the legend's zone, under its rule.
LEGEND_ROLES = ("legend", "link-key")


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
    for owner, boxes in lines.items():
        if owner in inside:
            continue
        mine = of.get(owner, [])
        ghosts = [g for g in mine if g.kind == "ghost"]
        body = [g for g in mine if g.kind in ITEM_KINDS]
        if not body and owner in sc.moved_to:  # beyond a window's edge: its connector's far end
            tail, tip = sc.moved_to[owner]
            em = boxes[0].pt if tip >= tail else -boxes[0].pt
            body = [Glyph("connector end", owner, min(tip, tip - em), 0.0, max(tip, tip - em), 0.0)]
        body = body or ghosts  # a REMOVED row: its ghost is its shape
        if not body:
            continue
        if owner in own_rows:
            x0 = min(t.x0 for t in boxes)
            x1 = max(
                max(t.x1, *(t.x0 + om.text_width(t.text, t.pt, face) for face in LABEL_FACES))
                for t in boxes
            )
            off = min(_gap(x0, x1, g.x0, g.x1) for g in body)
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
            if (g.kind in (*ITEM_KINDS, "ghost") or (g.kind == "check" and g.owner != owner))
            and min(y1, g.y1) - max(y0, g.y0) > EPS
        ]
        at = body if body[0].kind == "connector end" else [g for g in level if g in body]
        near = min((_gap(x0, x1, g.x0, g.x1) for g in at), default=None)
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


def _fits(text: str, pt: float, faces: Sequence[tuple[str, float]], width: float) -> bool:
    """Whether ``text`` at ``pt`` is clear of ``width`` in EVERY face a painter sets it in."""
    return max(om.text_width(text, pt * f, face) for face, f in faces) <= width - EPS


def _line_starts(whole: str, lines: Sequence[str]) -> list[int] | None:
    """Where each of ``lines`` begins in ``whole`` (its whitespace collapsed), or ``None`` when
    the lines are not ``whole`` cut into consecutive pieces."""
    text = " ".join(whole.split())
    at = 0
    starts: list[int] = []
    for line in lines:
        piece = " ".join(line.split())
        while at < len(text) and text[at] == " ":
            at += 1
        if not piece or not text.startswith(piece, at):
            return None
        starts.append(at)
        at += len(piece)
    return starts if at == len(text) else None


def _header_faults(sc: Scene, out: list[Fault], header_x1: float | None = None) -> None:
    """R6: the title and the subtitle were fitted to THIS page's header zone — from the name
    column's left edge to the content's right edge. See the module docstring for what a slide
    of a deck adds: its marks reserve room this rule does not know, so the slide is refused
    unless its DECK states the edge the header was fitted to (``header_x1``)."""
    edge = sc.w - PAGE_RIGHT
    if sc.deck_marks:
        if header_x1 is None:
            detail = f"the slide carries {sc.deck_marks} deck mark(s): they reserve room at the"
            detail += " header's right edge that only its DECK can state (the widest form on any"
            detail += " slide), so this header is refused, not judged against the whole width"
            out.append(Fault("header_short_of_edge", "deck_marks", detail))
            return
        edge = min(edge, header_x1)
    width = edge - sc.col_x0
    for role, pt, lines, whole in sc.header:
        faces = TITLE_SET if role == "title" else SUB_SET
        text = " ".join(whole.split())
        starts = _line_starts(whole, lines)
        for j, line in enumerate(lines):
            # a line the zone does not hold is a line a painter must SQUEEZE (all five squeeze
            # the title and the subtitle): fitted, a header line ends inside its zone
            wide = max(om.text_width(line, pt * f, face) for face, f in faces)
            if wide > width + EPS:
                detail = f"line {j + 1} {line!r} is {wide:.1f} pt wide at {pt:g} pt; the zone"
                detail += f" is {width:.1f} pt (to x {edge:.1f}): a painter must squeeze it"
                out.append(Fault("header_short_of_edge", role, detail))
        for j in range(len(lines) - 1):
            line, nxt = " ".join(lines[j].split()), lines[j + 1].split()
            if not line or not nxt:
                continue
            # the WORD the next line begins with (or continues), whole — as the text spells it,
            # not as the lines cut it: where a word no line holds is broken is the layout's own
            at = None if starts is None else starts[j + 1]
            word = nxt[0]
            if at is not None:
                start, end = text.rfind(" ", 0, at) + 1, text.find(" ", at)
                word = text[start : len(text) if end < 0 else end]
            if at is not None and at > 0 and text[at - 1] != " ":
                # the cut falls INSIDE that word: allowed only when no line holds it whole
                if _fits(word, pt, faces, width):
                    detail = f"{word!r} is broken after line {j + 1} although a line of the"
                    detail += f" {width:.1f}-pt zone holds it whole at {pt:g} pt"
                    out.append(Fault("header_short_of_edge", role, f"{detail}: {lines!r}"))
            elif _fits(f"{line} {word}", pt, faces, width):
                detail = f"line {j + 1} {line!r} breaks before {word!r}, which still fits the"
                detail += f" {width:.1f}-pt zone (to x {edge:.1f}) at {pt:g} pt"
                out.append(Fault("header_short_of_edge", role, detail))
        full = TITLE_FULL_PT if role == "title" else SUB_FULL_PT
        if len(lines) == 1 and pt < full - EPS:
            larger = min(full, pt + HEADER_SLACK_PT)
            if _fits(lines[0], larger, faces, width):
                detail = f"{lines[0]!r} is set at {pt:g} pt and fits the {width:.1f}-pt zone at"
                out.append(Fault("header_short_of_edge", role, f"{detail} {larger:g} pt"))


def _advance(wide: float) -> float:
    """A legend entry's advance along its row: symbol cell, text, air (ruling 13's measure)."""
    return LEGEND_TEXT_DX + wide + LEGEND_ENTRY_GAP


def _legend_row_faults(sc: Scene, out: list[Fault]) -> None:
    """R7 (ruling 13): a legend row wraps only when its next entry does not fit before the
    content's right edge, and an entry is broken into lines only when no row holds it whole.
    A legend wrapped short of that edge was flowed to another page's width."""
    right = sc.w - PAGE_RIGHT
    for (_i, _k, label, x, y, lines, wide), (j, _k2, label2, _x2, y2, _l2, wide2) in pairwise(
        sc.legend
    ):
        if lines != 1 or y2 <= y + EPS:
            continue  # the entry before is itself wrapped, or the next one stands on its row
        end = x + _advance(wide) + _advance(wide2)
        if end <= right - EPS:
            detail = f"{label2!r} begins a new row although it fits the row of {label!r}: it"
            detail += f" would end x {end:.1f} and the content ends {right:.1f} (w - 16)"
            out.append(Fault("legend_wrapped_short", f"legend:{j}", detail))
    for i, _kind, label, x, _y, lines, wide in sc.legend:
        if lines > 1 and x + _advance(wide) <= right - EPS:
            detail = f"{label!r} is broken into {lines} lines although its row holds it whole:"
            detail += f" it would end x {x + _advance(wide):.1f}; the content ends {right:.1f}"
            out.append(Fault("legend_wrapped_short", f"legend:{i}", detail))


def _legend_thing_faults(sc: Scene, out: list[Fault]) -> None:
    """``legend_not_what_is_drawn`` (ruling 11): the legend is exactly what the slide draws —
    an entry for a kind of thing that is not on the slide is a fault, and so is a kind of
    thing drawn with no entry. (The chips are ``legend_chip_missing`` / ``legend_lane_cut``.)"""
    kind = "legend_not_what_is_drawn"
    have: Counter[str] = Counter()
    for i, what, label, *_rest in sc.legend:
        if what == "lane":
            continue
        have[what] += 1
        if what not in LEGEND_THINGS and not what.startswith("risk-"):
            detail = f"the entry {label!r} is of the kind {what!r}, which stands for no kind of"
            out.append(Fault(kind, f"legend:{i}", f"{detail} thing a slide draws"))
        elif what not in sc.drawn:
            detail = f"the entry {label!r} ({what}) stands for nothing drawn on this slide"
            out.append(Fault(kind, f"legend:{i}", f"{detail} (drawn: {sorted(sc.drawn)})"))
        elif have[what] > 1:
            detail = f"the entry {label!r} is the legend's entry number {have[what]} of the kind"
            out.append(Fault(kind, f"legend:{i}", f"{detail} {what!r}: one entry per thing drawn"))
    for what in sorted(sc.drawn - set(have)):
        detail = f"the slide draws {what!r} and its legend has no entry for it (it carries"
        out.append(Fault(kind, f"drawn:{what}", f"{detail} {sorted(have)})"))


def _page_faults(sc: Scene, out: list[Fault], header_x1: float | None = None) -> None:
    """R2 to R6 of the module docstring: every zone is on the page the layout says it is on.
    They read the layout's own fields, as :func:`scene` kept them — never a measured box."""
    right = sc.w - PAGE_RIGHT
    edge, name = (sc.chart_x1, "x1") if sc.summary_x is None else (sc.summary_x[1], "summary_x1")
    if abs(edge - right) > EPS:
        detail = f"{name} is {edge:.1f}: on a page {sc.w:g} wide the content ends {right:.1f}"
        out.append(Fault("content_right", name, detail))
    if sc.scale_x1 is not None and abs(sc.scale_x1 - sc.chart_x1) > EPS:
        detail = f"the time scale's bands end {sc.scale_x1:.1f}; the chart is stated to end"
        out.append(Fault("content_right", "years", f"{detail} {sc.chart_x1:.1f} (x1)"))
    if sc.summary_x is not None:
        x0, x1 = sc.summary_x
        gap, width = x0 - sc.chart_x1, x1 - x0
        if abs(gap - SUMMARY_GAP) > EPS or abs(width - SUMMARY_W) > EPS:
            detail = f"the chart ends {sc.chart_x1:.1f}, the column spans {x0:.1f}..{x1:.1f}:"
            detail += f" {gap:.1f} pt apart and {width:.1f} wide, not {SUMMARY_GAP:g} and"
            out.append(Fault("chart_meets_summary", "summary", f"{detail} {SUMMARY_W:g}"))
        for i, bx0, bx1, _y0, _y1 in sc.summaries:
            if abs(bx0 - x0) > EPS or abs(bx1 - x1) > EPS:
                detail = f"box x {bx0:.1f}..{bx1:.1f} is not the column {x0:.1f}..{x1:.1f}"
                out.append(Fault("chart_meets_summary", f"summary:{i}", detail))
    foot, floor, low = sc.h - LEGEND_FOOT, sc.h - LEGEND_FLOOR, sc.legend_low
    said = "no legend text" if low is None else f"its last line's ink ends {low:.1f}"
    page = f"on a page {sc.h:g} tall the rule stands {foot:.1f} and the ink ends by {floor:.1f}"
    if sc.legend_y0 > foot + EPS:
        detail = f"the legend's rule is {sc.legend_y0:.1f}, below its place ({said}): {page}"
        out.append(Fault("legend_not_at_foot", "legend", detail))
    elif low is not None and low > floor + EPS:
        detail = f"the legend's rule is {sc.legend_y0:.1f} and {said}, past the floor: {page}"
        out.append(Fault("legend_not_at_foot", "legend", detail))
    elif sc.legend_y0 < foot - EPS and (low is None or low < floor - EPS):
        # a rule ABOVE its place is a legend grown upward: its last line then ends AT the floor
        detail = f"the legend's rule is {sc.legend_y0:.1f}, above its place, and {said}: {page}"
        out.append(Fault("legend_not_at_foot", "legend", detail))
    strip, most = sc.legend_y0 - sc.lanes_y1, sc.caption_pt + CAPTION_AIR
    if strip > most + EPS:
        detail = f"the swimlanes end {sc.lanes_y1:.1f}, {strip:.1f} pt above the legend's rule"
        detail += f" ({sc.legend_y0:.1f}): the caption's strip is at most {most:g} pt"
        out.append(Fault("lanes_short_of_caption", "lanes", detail))
    # ... and that field is where the swimlanes END AS DRAWN (a field is what the layout
    # says; the bands are what every painter draws): the last band ends at ``lanes_y1``
    drawn_to = max((y1 for _i, _n, _l, _a, _b, _y0, y1, _pt in sc.lanes), default=None)
    if drawn_to is not None and abs(drawn_to - sc.lanes_y1) > EPS:
        detail = f"the last swimlane band ends {drawn_to:.1f}; the swimlanes are stated to end"
        detail += f" {sc.lanes_y1:.1f} (lanes_y1)"
        if drawn_to < sc.lanes_y1:
            detail += f": {sc.lanes_y1 - drawn_to:.1f} pt of the zone hold no band"
        out.append(Fault("lanes_short_of_caption", "bands", detail))
    _legend_row_faults(sc, out)
    _header_faults(sc, out, header_x1)


# ── the 2.3 slide rules (ADR-0546, D9): judged only when the caller names them ───────────────

#: What a CHANGE SUMMARY box STATES about its swimlane's change log (the Field contract).
BOX_FIELDS: tuple[str, ...] = ("head", "counts", "entries", "more", "more_slide", "more_slide_to")
#: 2.2's pointer, which left the rest in the Excel export, and 2.3's, which names a slide.
_OLD_POINTER = re.compile(r"\+\d+(?: more)? in the change log$")
_POINTER = re.compile(r"\+(\d+)(?: more)? on slides? (\d+)(?:\s*[\u2013-]\s*(\d+))?$")


def _chip_faults(sc: Scene, out: list[Fault]) -> None:
    """``legend_chip_missing``: one colour chip in the legend per band of THIS slide."""
    have = Counter(label for label, _color in sc.chips)
    said = f"{len(sc.chips)} chip(s)" if sc.chips else "no chip at all"
    for i, name, *_rest in sc.lanes:
        if not have[name]:
            detail = f"the swimlane {name!r} has no chip in the legend, which carries {said}"
            out.append(Fault("legend_chip_missing", f"lane:{i}", detail))


def _year_faults(sc: Scene, out: list[Fault]) -> None:
    """``year_label_missing``: every year labelled; where a MIDDLE band is narrower than its
    own label (ruling 6), every k-th year — regularly, k the smallest that fits, never none."""
    bands = sc.years
    # a label is its band's own YEAR: the calendar year the band's middle falls in on the
    # scale the slide states (two bands both labelled "2027" label one of them wrongly)
    if bands and sc.scale is None:
        detail = "t0 / t1 / x0 do not state a time scale (two ISO dates in order, a number):"
        out.append(Fault("field_missing", "t0", f"{detail} no year band's own year can be read"))
    elif bands and sc.scale is not None:
        t0, t1, sx0, sx1 = sc.scale
        for i, (x0, x1, label, shown) in enumerate(bands):
            if not shown or sx1 <= sx0:
                continue
            day = t0 + ((x0 + x1) / 2 - sx0) / (sx1 - sx0) * (t1 - t0)
            year = dt.date.fromordinal(max(1, min(dt.date.max.toordinal(), math.floor(day)))).year
            if label.strip() != str(year):
                detail = f"the band x {x0:.1f}..{x1:.1f} is the year {year} on the stated scale"
                out.append(
                    Fault("year_label_missing", f"year:{i}", f"{detail} and is labelled {label!r}")
                )
    bare = [i for i, band in enumerate(bands) if not band[3]]
    if not bare:
        return

    def need(label: str) -> float:
        return om.text_width(label, sc.year_pt, om.MONO, track=YEAR_TRACK)

    middle = bands[1:-1]
    if not any(x1 - x0 < need(label) - EPS for x0, x1, label, _shown in middle):
        for i in bare:
            x0, x1, label, _shown = bands[i]
            which = "an edge band" if i in (0, len(bands) - 1) else "a middle band"
            detail = f"the year {label!r} ({which}, x {x0:.1f}..{x1:.1f}, {x1 - x0:.1f} pt wide)"
            detail += " draws no label, and no middle band is narrower than its own"
            out.append(Fault("year_label_missing", f"year:{i}", detail))
        return
    shown = [i for i, band in enumerate(bands) if band[3]]
    if not shown:
        detail = f"none of the {len(bands)} years is labelled: every k-th is, never none"
        out.append(Fault("year_label_missing", "years", detail))
        return
    steps = sorted({b - a for a, b in pairwise(shown)})
    if len(steps) > 1:
        detail = f"the labelled years stand {steps} bands apart: every k-th year is ONE step"
        out.append(Fault("year_label_missing", "years", detail))
    k = max(shown[0] + 1, len(bands) - shown[-1], *steps)
    width = min(x1 - x0 for x0, x1, _label, _shown in middle)
    widest = max(need(label) for _x0, _x1, label, _shown in bands)
    if k > 1 and (k - 1) * width >= widest + YEAR_GAP_MOST - EPS:
        detail = f"one year in {k} is labelled; a {widest:.1f}-pt label fits {k - 1} band(s) of"
        detail += f" {width:.1f} pt with {YEAR_GAP_MOST:g} pt to spare: k is not the smallest"
        out.append(Fault("year_label_missing", "years", detail))


def _floor_faults(sc: Scene, out: list[Fault]) -> None:
    """``text_under_floor``: every text of the scene (a painter's furniture included) at
    :data:`FLOOR_PT` or more. ``where`` is the text's ROLE — tier A or tier B by it."""
    for t in sc.texts:
        if t.pt < FLOOR_PT - 1e-6:
            detail = f"{_show(t)} is set at {t.pt:g} pt, under the {FLOOR_PT:g}-pt floor"
            out.append(Fault("text_under_floor", t.role, detail))
    for name in sc.unstated_sizes:
        # ruling 9: optional until every text is held to the floor, REQUIRED then
        detail = "the layout does not state the size of a text it draws: held to the floor,"
        detail += " every size is the layout's own word - this module's copy of a 2.2 painter's"
        out.append(Fault("field_missing", name, f"{detail} size is no statement"))


def _is_count(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _change_faults(sc: Scene, out: list[Fault]) -> None:
    """``change_not_shown``: each CHANGE SUMMARY box says what it shows of its swimlane's
    change log and points into the deck for the rest (the module docstring; the Field
    contract). What the box STATES is checked against its own lines — never taken on trust."""
    kind = "change_not_shown"
    rows_in: dict[int, list[tuple[str, str]]] = {}
    for i, name, lane, *_rest in sc.items:
        rows_in.setdefault(lane, []).append((name, sc.uids.get(i, "")))
    for i, lane, lines, box in sc.boxes:
        where = f"summary:{i}"
        flat = [" ".join(line.split()) for line in lines]
        for line in flat:
            # the pointer ENDS its line (``+N more in the change log``; ``N items · +N in the
            # change log``): an item NAMED "... in the change log" is the operator's own words
            if _OLD_POINTER.search(line.casefold()):
                detail = f"{line!r} points at the change log, not at a slide of the deck"
                out.append(Fault(kind, where, detail))
        stated = {name: _get(box, name, _ABSENT) for name in BOX_FIELDS}
        gone = [name for name, value in stated.items() if value is _ABSENT or value is None]
        if gone:
            detail = f"the box does not state {', '.join(gone)}: what it shows of its"
            out.append(Fault(kind, where, f"{detail} swimlane's change log is not said"))
            continue
        head, more = stated["head"], stated["more"]
        m, m_to = stated["more_slide"], stated["more_slide_to"]
        entries = list(stated["entries"]) if isinstance(stated["entries"], (list, tuple)) else None
        sound = all(_is_count(v) for v in (head, more, m, m_to)) and entries is not None
        sound = sound and isinstance(stated["counts"], bool)
        shown: list[tuple[str, str, int]] = []
        for entry in entries or ():
            n, name = _get(entry, "n"), _get(entry, "name")
            uid = _get(entry, "uid")
            sound = sound and _is_count(n) and n >= 1 and isinstance(name, str)
            sound = sound and isinstance(uid, str)
            if sound:
                shown.append((str(uid), str(name), int(n)))
        if not sound:
            detail = "what the box states is not the Field contract's (head, more, more_slide,"
            detail += " more_slide_to: counts; counts: a flag; entries: [{uid, name, n >= 1}])"
            out.append(Fault(kind, where, detail))
            continue
        used = head + sum(n for _u, _name, n in shown) + (1 if more else 0)
        if used != len(lines):
            detail = f"its {len(lines)} line(s) are not its head ({head}), its entries"
            detail += f" ({sum(n for _u, _name, n in shown)}) and its pointer ({1 if more else 0})"
            out.append(Fault(kind, where, detail))
            continue
        at = head
        for uid, name, n in shown:
            own = flat[at : at + n]
            at += n
            if _squash(name) not in _squash(" ".join(own)):
                detail = f"the line(s) {own!r} said to show {name!r} do not carry its name"
                out.append(Fault(kind, where, detail))
            drawn = rows_in.get(lane, [])
            same = [row == name and (not uid or not have or uid == have) for row, have in drawn]
            if not any(same):
                detail = f"it shows {name!r} (id {uid!r}), which is no row drawn in its own band"
                out.append(Fault(kind, where, f"{detail} on this slide"))
        if more:
            found = _POINTER.search(flat[-1])
            got = (
                None if found is None else (int(found[1]), int(found[2]), int(found[3] or found[2]))
            )
            if got != (more, m, m_to) or not 1 <= m <= m_to:
                span = f"{m}\u2013{m_to}" if m_to != m else f"{m}"
                detail = f"its last line {flat[-1]!r} is not the pointer it states:"
                detail += f" +{more} more on slide {span}"
                out.append(Fault(kind, where, detail))
        else:
            if m or m_to or any(_POINTER.search(line) for line in flat):
                detail = "it states no further entry (more 0) and still names a slide"
                out.append(Fault(kind, where, f"{detail}: {flat!r}"))


def _needless_break_faults(sc: Scene, out: list[Fault]) -> None:
    """``word_broken_needlessly``: a word of a swimlane's name is broken across lines only
    when the WIDEST name column's line cannot hold it at the floor, in every face."""
    for i, name, lines, cell_x0, _cell_x1, _y0, _y1, _pt in sc.lanes:
        mark = sc.lane_marks.get(i, "")
        _whole, broken = segmentation(f"{name} {mark}" if mark else name, lines)
        room = NAME_COLUMNS[-1] - LANE_CELL_INSET - cell_x0 - NAME_WRAP_INSET
        for word in dict.fromkeys(broken):  # a word broken twice is one broken word
            wide = max(om.text_width(word, FLOOR_PT, face) for face in NAME_FACES)
            if wide <= room - EPS:
                detail = f"{word!r} is broken across lines; at {FLOOR_PT:g} pt it is {wide:.1f}"
                detail += f" pt wide and the widest name column holds {room:.1f}: {lines!r}"
                out.append(Fault("word_broken_needlessly", f"lane:{i}", detail))


def marking_faults(
    h: float, furniture: Sequence[Box], *, marking: str = "", source: str = "", readme: str = ""
) -> list[Fault]:
    """``marking_missing`` on ONE painted slide or page ``h`` tall: the ``marking`` that was
    asked for stands at its top AND at its foot, and the ``source`` line and the ``readme``
    line are on it (D4: "the source and read-me line on EVERY slide") — among the boxes a
    painter's proof handed over (``furniture``). An empty ask is not judged."""
    out: list[Fault] = []
    if marking:
        want = _squash(marking)
        strips = [t for t in furniture if want in _squash(t.text)]
        places = (
            ("top", any(t.y1 <= MARKING_STRIP + EPS for t in strips)),
            ("foot", any(t.y0 >= h - MARKING_STRIP - EPS for t in strips)),
        )
        for where, found in places:
            if not found:
                detail = f"the marking {marking!r} does not stand at the {where} of the slide"
                detail += f" ({len(strips)} of {len(furniture)} furniture line(s) carry it)"
                out.append(Fault("marking_missing", where, detail))
    ordered = sorted(furniture, key=lambda t: (round(t.y0, 1), t.x0))
    painted = "".join(_squash(t.text) for t in ordered)
    for where, asked in (("source", source), ("readme", readme)):
        if asked and _squash(asked) not in painted:
            what = "source" if where == "source" else "read-me"
            detail = f"the {what} line {asked!r} is not on the slide"
            out.append(Fault("marking_missing", where, detail))
    return out


#: Which END of its item a link leaves and reaches, by type: ``(the predecessor's start?, the
#: successor's start?)`` — FS runs from a finish to a start.
LINK_ENDS: Mapping[str, tuple[bool, bool]] = {
    "FS": (False, True),
    "SS": (True, True),
    "FF": (False, False),
    "SF": (True, False),
}


def end_in_window(
    dated: tuple[int, int] | None, at_start: bool, window: tuple[str, str] | None
) -> bool:
    """Whether a link's END — its item's start or finish — lies inside the operator's date
    window. No window, or an item that states no dates: it does (nothing excuses the link)."""
    if window is None or dated is None:
        return True
    first, last = _day(window[0]), _day(window[1])
    when = dated[0] if at_start else dated[1]
    return first is None or last is None or first <= when <= last


def _ends_drawn(sc: Scene, link: Sequence[str], window: tuple[str, str] | None) -> bool:
    """Whether BOTH ends of a link are drawn on this slide: each item has a current shape and
    its end lies inside the operator's date window."""
    pred, succ, kind = link[0], link[1], str(link[2]) if len(link) > 2 else "FS"
    ends = LINK_ENDS.get(kind, LINK_ENDS["FS"])
    return all(
        sc.shaped.get(key, False) and end_in_window(sc.dated.get(key), at_start, window)
        for key, at_start in ((pred, ends[0]), (succ, ends[1]))
    )


def _expect_faults(sc: Scene, expect: Expect, out: list[Fault]) -> None:
    want_w, want_h = expect.page
    if abs(sc.w - want_w) > EPS or abs(sc.h - want_h) > EPS:
        detail = f"the layout says {sc.w:g} x {sc.h:g}; {want_w:g} x {want_h:g} was asked for"
        out.append(Fault("page_not_asked", "page", detail))
    lane_of = {i: name for i, name, *_rest in sc.lanes}
    drawn = {(_fold(lane_of.get(lane, "")), name) for _i, name, lane, *_rest in sc.items}
    spellings: dict[str, set[str]] = {}
    for lane in (*expect.lanes, *(lane for lane, _name in expect.items)):
        spellings.setdefault(_fold(lane), set()).add(lane)
    left = "\n".join(sc.left_off)
    for lane, name in expect.items:
        if (_fold(lane), name) not in drawn and name not in left:
            out.append(
                Fault("item_missing", "expect", f"{name!r} of {lane!r}: not drawn, not named")
            )
    risks = {
        (_fold(lane_of.get(lane, "")), name) for i, name, lane, *_r in sc.items if i in sc.risks
    }
    for lane, name in expect.risks:
        if (_fold(lane), name) not in risks and name not in left:
            detail = f"the risk {name!r} of {lane!r}: not drawn as a risk there, not named"
            out.append(Fault("risk_missing", "expect", detail))
    gone = [ln for ln in expect.links if tuple(ln) not in set(sc.links)]
    held = [ln for ln in gone if _ends_drawn(sc, ln, expect.window)]
    for ln in held:
        # both ends are on the slide: the link is DRAWN - no note stands for it
        detail = f"{tuple(ln)!r} is not drawn although both its ends are drawn on the slide"
        out.append(Fault("link_missing", "expect", f"{detail}: a note does not stand for it"))
    owed = [ln for ln in gone if ln not in held]
    if len(owed) > len(sc.link_notes):
        detail = f"{len(owed)} link(s) are not drawn and {len(sc.link_notes)} note(s) say why:"
        out.append(Fault("link_missing", "expect", f"{detail} {owed[:3]!r}"))
    if expect.title and not segmentation(expect.title, sc.title_lines)[0]:
        out.append(Fault("title_cut", "title", f"{sc.title_lines!r} is not {expect.title!r}"))
    populated = {lane for _i, _name, lane, *_rest in sc.items}
    for i, name, *_rest in sc.lanes:
        known = spellings.get(_fold(name))
        if i in populated and known is not None and name not in known:
            out.append(Fault("lane_not_operators", f"lane:{i}", f"{name!r}, the list has {known}"))


def judge(
    sc: Scene,
    *,
    expect: Expect | None = None,
    furniture: Iterable[Box] = (),
    also: Iterable[str] = (),
) -> tuple[list[Fault], list[Fault]]:
    """``(faults, advisories)`` of a scene. ``furniture`` are texts a painter adds that no
    layout field carries (a deck's source line, read-me and CUI strips): they are held to the
    slide and to the no-overlap rule like any other text. ``also`` names the 2.3 slide rules
    to judge as well (:data:`OPT_IN_KINDS` — none by default: they are false on 2.2's slides)."""
    asked = set(also)
    if asked - set(OPT_IN_KINDS):
        raise ValueError(f"not a rule asked for by name: {sorted(asked - set(OPT_IN_KINDS))}")
    furniture = list(furniture)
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
        if t.role in LEGEND_ROLES and t.y0 < sc.legend_y0 - EPS:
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
    _page_faults(sc, out, None if expect is None else expect.header_x1)
    if expect is not None:
        _expect_faults(sc, expect, out)
    if "legend_chip_missing" in asked:
        _chip_faults(sc, out)
    if "year_label_missing" in asked:
        _year_faults(sc, out)
    if "text_under_floor" in asked:
        _floor_faults(sc, out)
    if "change_not_shown" in asked:
        _change_faults(sc, out)
    if "word_broken_needlessly" in asked:
        _needless_break_faults(sc, out)
    if "legend_not_what_is_drawn" in asked:
        _legend_thing_faults(sc, out)
    if "marking_missing" in asked:
        if expect is None or not (expect.marking or expect.source or expect.readme):
            raise ValueError("marking_missing needs the marking or the source that was asked for")
        out += marking_faults(
            sc.h, furniture, marking=expect.marking, source=expect.source, readme=expect.readme
        )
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
    also: Iterable[str] = (),
) -> list[Fault]:
    """Every page-space fault of a ``Layout`` or ``CompareLayout`` — ``[]`` is the pass. A
    layout that does not emit a required field is ``field_missing``, by field, and nothing
    else: a slide on no stated page is not judged further. ``also``: the 2.3 slide rules to
    judge as well, by name (:data:`OPT_IN_KINDS`)."""
    try:
        sc = scene(layout, measured)
    except FieldMissing as gone:
        detail = "the layout does not emit it (a finite number): the oracle supplies none"
        return [Fault("field_missing", name, detail) for name in gone.fields]
    return judge(sc, expect=expect, furniture=furniture, also=also)[0]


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
