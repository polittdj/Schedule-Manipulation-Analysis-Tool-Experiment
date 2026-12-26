"""Minimal, dependency-free .pptx writer — the One-Pager as ONE slide of native PowerPoint shapes.

A ``.pptx`` is a zip of XML parts; this emits the smallest set PowerPoint and LibreOffice accept
(content types, package relationships, a presentation, one blank master + layout, a theme, one
slide) using DrawingML preset shapes: rounded rectangles for activities, diamonds for milestones,
dotted connectors for the month grid, a red connector for today, text boxes for every label.
Every shape is a real, editable object on the slide — the operator can nudge a label or recolour
a lane in PowerPoint — and every one of them is named for the selection pane.

The geometry is NOT computed here. :func:`render_onepager_pptx` paints the
:class:`schedule_forensics.reports.onepager.Layout` the browser paints, point for point (one
layout unit = one point = 12,700 EMU), so the page is an honest preview of the export.
Std-lib only (``zipfile``), byte-deterministic (fixed zip timestamps, fixed part order) — the
same posture as the Word and Excel writers beside it. Like those, the slide carries the CUI
marking top and bottom (Law 1 — every exported artifact carries its handling caveat); the text
is the page's own marking, so a session asserted UNCLASSIFIED exports that wording instead.

**The deck as a carrier (ADR-0544).** The operator asked to re-import any export and have the
slide come back with its logic intact, so a deck can carry the session's record two ways at
once, both opt-in and both leaving the default export byte-identical to before:

* ``payload`` — the record's bytes (:mod:`~.session_payload`) in a custom XML part
  (``customXml/item1.xml``, root ``<lodestar xmlns="urn:lodestar:session">``), related from
  the presentation the way Word relates its data stores. :func:`~.pptx_read.read_pptx` finds
  it by that NAMESPACE, never by the part's name.
* ``settings`` — the same facts on the shapes' alt text (``descr``): the Title shape says
  ``LODESTAR slide: {json}`` and every item shape ``LODESTAR item: {json}``. This is the
  FALLBACK: a deck re-saved by another program may drop a custom XML part it does not
  understand, and the slide is then rebuilt from its shapes. NEITHER carrier is assumed kept:
  LibreOffice's export, as ``tests/reports/test_pptx_libreoffice_interop.py`` measured it, kept
  the part in 24.2 and 26.2, dropped every ``descr`` in 24.2 and kept them in 26.2 (ADR-0546).

**A schedule's facts (LODESTAR 2.5, CONTRACT G27).** An item drawn from a schedule adds two keys
to its shape's alt text — its ``shape`` (``task`` or ``milestone``, as the file's Milestone field
says) and its ``percent`` complete, as TEXT (``"0"`` is written: 0 % is not "the list says
nothing") — so a deck that lost its record still draws a one-day task as a bar and shades its
progress. No layout object carries them (a layout field would move 2.4.0's census pins), so the
painters are HANDED them, ``facts``, by the export actions that build them from the documents —
by Unique ID, and on Compare by side; the painter writes what it is handed, through :func:`_ids`,
and nothing of the painting changes. ``facts`` ``None`` (every Excel list) writes every byte as
before. Nothing of the mapping, the driving-slack target, a switch, an extra field's value or a
slack value is ever handed here: those travel in the record alone. Since LODESTAR 2.7 (build 2,
item 10) no label of the layout carries an extra field's value either: the fields reach the Excel
export and the record, never a slide's text, alt text or notes.

A risk (``Placed.kind == "risk"``) is an upward triangle — DrawingML's ``triangle`` preset
points up — filled in its probability's colour (:data:`RISK_COLORS`) with the slide-white
outline every item has, and its impact text after the label in that colour, exactly as the
Compare slide paints a delta; the legend's ``risk-*`` kinds are the same triangle, small.

**The page's space (ADR-0545).** The layout says how the title and the subtitle are set (their
size and, when they wrap, their lines), gives a swimlane name as many lines as it needs, puts a
label that fits nowhere beside its shape on rows of its own (``lines``), and names the spans
where the data-date line would cross a label (``today_gaps``) — the line is drawn between them.
A text box is the CELL the layout reserved (a label's ``label_w``, a legend entry's ``w - 13``,
the name column less its insets), centred on the line(s) the layout placed — a centred run's
baseline 0.35 em under its box's centre, the rule every painter shares. (LibreOffice sets
Calibri's twin 0.40 em under it — 0.05 em lower, measured on every text of eight rendered
decks; where PowerPoint itself sets it is UNVERIFIED here.) The footer's source line is fitted
beside the read-me (:func:`fit_footer`), never run under it. Rows a slide could not hold
(``left_off``) are named in the deck's speaker NOTES — a notes page PowerPoint shows under the
slide — and so is a legend that gave up its swimlane colour chips to make room for rows
(``legend_note``); only then does the package gain its notes parts: a deck that leaves nothing
off is the sixteen parts it always was.

**A deck of K slides (LODESTAR 2.5, stage P).** :func:`render_onepager_deck_pptx` and
:func:`render_onepager_compare_deck_pptx` write every page of a
:class:`~schedule_forensics.reports.onepager.Deck` as one slide, each painted by the same code as
the one-slide deck (:func:`_timeline_slide` / :func:`_compare_slide`), with BOTH marking strips
and the source line: nothing is left off for space, so no slide of a deck carries a left-off
note. The Title of slide 1 alone carries the settings record; every slide's items carry their
alt text, each naming its swimlane BARE (:func:`bare_lane_names` — never the drawn
"… (continued)"). A slide's speaker notes are only its logic links to ANOTHER slide
(:func:`cross_slide_notes`). A deck that fits one slide is the one-slide deck, byte for byte.

**Dates at the bar (LODESTAR 2.4).** Where the layout draws a bar's start and finish dates as
runs of their own (:data:`~schedule_forensics.reports.onepager.DATE_RUNS`; the operator's ruling
of 2026-12-01: the start date LEFT of the bar, the finish RIGHT of it, or inside it at that end),
each run is a text box of its own — ``Start date: …`` / ``Finish date: …`` — in the CELL the
layout reserved for it (:func:`date_run_blocks`), and the label is the item's name alone. A run
beside its bar is set in the label ink with the label's glow; a run inside it bold, in the bar's
CONTRAST ink (:func:`contrast_ink`, flags G9 and G19: of the label ink, white and black — the
darkest ink of a light slide — the one with the highest WCAG 2 contrast ratio against the hue) —
and so is a NAME set inside its bar (flag G9: every text inside a bar; :func:`inside_ink`). A
slide laid out with the switch off (its layout's ``date_runs``, flag G20) is painted exactly as
before, colour included: white inside every bar.

**The % complete has one look (LODESTAR 2.10, R-A196-1 to 3).** A bar's finished part is
:data:`DONE_PART` in every swimlane, its mark :data:`DONE_OPPOSITE`. Where a text inside the bar
runs over the part, its run is cut letter by letter (:func:`over_finished`): each letter, placed by
Calibri Bold's widths (:func:`~.onepager_metrics.calibri_bold_edges`), is white where the part would
take a tenth of it, in the bar's own ink beyond; and where a letter would stand on the mark, or a
white one so near it that the two melt into one, the mark is left out (:func:`end_mark`), so no
letter is lost (R-A196-10 and 13). The number after a name is a run of its own in the same text
(:func:`number_bit`), highlighted, so it moves with it (a program that draws no highlight shows
nothing of a number on the finished part); after a name written right to left it stands between two
left-to-right marks (:func:`number_set_apart`).

**A task whose work stopped (LODESTAR 2.9).** The layout hands a SPLIT bar over in finished x runs
(``pieces``, ``dots``, ``shaded``, ``mark``) and this module draws them as they are. The task is
still ONE shape, ``Activity: <name>``, a custom geometry of one rounded box a piece with its alt
text once, so one click selects all of it; under it one dotted line, ``Work stopped: <name>``;
over it one ``Done part:`` and, where the work ends inside a piece, one ``Done mark:``. Where a
date window lies wholly inside a stop nothing was worked on, so the task's shape is there with
neither fill nor outline: the dotted line is what shows, and the shape keeps the alt text a deck
that lost its record is rebuilt from. A prior ghost follows the same rule, without dots.
"""

from __future__ import annotations

import io
import json
import math
import re
import unicodedata
import zipfile
from collections.abc import Callable, Mapping, Sequence
from typing import Any, NamedTuple, Protocol, TypeVar

from schedule_forensics.reports import onepager_metrics as om
from schedule_forensics.reports.onepager import (
    ON_SLIDE_REASON,
    PERCENT_KEY,
    SUB_EXPORT_F,
    TITLE_EXPORT_F,
    Band,
    Deck,
    Lane,
    Layout,
    LegendEntry,
    Placed,
    number_at,
    record_complete,
    wrap_lines,
)
from schedule_forensics.reports.onepager_compare import CompareLayout, PlacedCompare
from schedule_forensics.reports.onepager_links import LINK_W, PlacedLink
from schedule_forensics.reports.onepager_splits import Run
from schedule_forensics.reports.onepager_tiers import Tier, rows_said

_EMU_PER_PT = 12700
_SLIDE_W, _SLIDE_H = 12192000, 6858000  # 13.333 x 7.5 in — 16:9
_ZIP_EPOCH = (1980, 1, 1, 0, 0, 0)
#: The key a painter's ``facts`` are looked up by: a Unique ID, or on Compare ``(side, Unique ID)``.
_K = TypeVar("_K")
_XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
_NS = (
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"'
)
_REL_BASE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
_CT_BASE = "application/vnd.openxmlformats-officedocument."

#: The print palette (white slide): ten distinct, muted hues in the order the layout assigns
#: ``Lane.color`` — named, in this order, by ``reports.onepager.LANE_COLOUR_NAMES`` (Blue, Orange,
#: Green, Purple, Gold, Teal, Rose, Olive, Steel, Brown; LODESTAR 2.8, item 11). Both browsers
#: paint the SAME index as ``--lane-{index + 1}``: Polaris² from ``sf-themes.css`` (daylight =
#: these hues) and, since LODESTAR 2.8, LODESTAR from ``lodestar_tokens.css`` (Bright and print =
#: these hues exactly; its dark views a lighter shade of each). Until 2.8 this said so of
#: LODESTAR too, wrongly: its page painted six ``--viz-N`` hues, of which only colour 0 was of
#: the same family as this palette's.
LANE_PALETTE = (
    "2E5C9A",
    "C55A11",
    "3A7D44",
    "7B3F9E",
    "B8860B",
    "1F8A8A",
    "A0334F",
    "556B2F",
    "4A6FA5",
    "8C6D46",
)
#: The FINISHED part of a bar (the span from its left end to the layout's ``progress_x``) and its
#: OPPOSITE: one colour in every swimlane (LODESTAR 2.10, R-A196-1, the operator: "uniformly shown
#: the same way in all swimlanes in the same color"). The opposite is the 1-pt mark at the part's
#: end, the ink of a letter that stands over the part, and the ground of the % complete. Until
#: 2.10 the part was a tone of the bar's own colour, lighter in three swimlanes, darker in seven.
#: LODESTAR's page holds the same two in Bright and in print (``--done-part``, ``--done-opposite``).
DONE_PART, DONE_OPPOSITE = "1A1A1A", "FFFFFF"
_INK, _MUTED, _LINE, _GRID = "1C2330", "5B6675", "C9D1DC", "9AA5B5"
#: The line between two swimlanes (LODESTAR 2.9): the muted ink, at least 3.6:1 on every tint, on
#: White and on Grey. LODESTAR's page draws it in the same grey in Bright and in print.
LANE_DIVIDER = _MUTED
_TODAY, _WHITE, _CUI, _SYMBOL = "C00000", "FFFFFF", "4B2E83", "6B7280"
#: The width of the dotted line over a stop of a split bar (LODESTAR 2.9), in the muted ink: wider
#: than a month line and dotted where a logic link is solid and a hand item's outline dashed.
STOP_W = 1.0
#: The CUI marking strips' type size, top and bottom of every slide and of every PDF page — both
#: writers, POLARIS²'s exports with them, set the strips at this (LODESTAR 2.6: the operator's
#: "font size 9 by default"; it was 6). Bold, centred, in :data:`_CUI`.
MARKING_PT = 9.0
#: Each strip's box: its top (1 pt down from the page's top edge), its height, and how far its
#: top stands above the page's BOTTOM edge for the bottom strip — 10 pt, so the 9-pt words keep
#: on the page (9 pt up, poppler's bottom word box ended at 540.103 on a 540-pt page).
MARKING_TOP_Y, MARKING_BOX_H, MARKING_BOTTOM_UP = 1.0, 8.0, 10.0
#: The darkest ink a text may be set in (LODESTAR 2.4, flag G19): black — the print slide is
#: LIGHT (a white ground), and a light view's darkest-ink token is ``#000000``. The third
#: candidate of :func:`contrast_ink`, beside the label ink :data:`_INK` and white.
_DARKEST = "000000"
#: The Timeline chart's right edge in points (the Compare slide's is its summary column's).
_SLIDE_RIGHT = 944.0
_YEAR_SHADE = ("F5F7FA", "EAEEF3")


def _esc(value: str) -> str:
    """XML-escape text content (this module only WRITES XML; nothing is parsed)."""
    return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _attr(value: str) -> str:
    """XML-escape an ATTRIBUTE value — text's three plus the double quote the attribute is
    delimited by. Measured on the tree before ADR-0544: a shape named ``Say "hi"`` wrote a slide
    no parser accepted, because names went through :func:`_esc` alone; the alt-text records this
    change adds are JSON, so every one of them carries quotes."""
    return _esc(value).replace('"', "&quot;")


#: The print palette of a risk's probability (ADR-0544; the PDF painter imports these): high ·
#: medium · low · ``unknown`` (a probability the register's reader could not read — neutral,
#: never guessed). The medium is the Compare slide's DUPLICATE amber, the high its slip red.
RISK_COLORS: Mapping[str, str] = {
    "high": "B3261E",
    "medium": "B8860B",
    "low": "1E7B34",
    "unknown": "6B7280",
}
#: The risk glyph's DrawingML preset — an isosceles triangle, apex UP, so no flip is needed. A
#: module constant so a test can break it in memory and watch the glyph check go red by name.
_RISK_PRST = "triangle"

#: The alt-text records (``descr`` on ``p:cNvPr``), by prefix: the Title shape's settings and
#: one per item shape. :mod:`~.pptx_read` reads them back by these same prefixes.
SETTINGS_DESCR = "LODESTAR slide: "
ITEM_DESCR = "LODESTAR item: "
#: The custom XML part's namespace — what the reader looks for — and the fixed data-store item
#: ID its properties part names (one deck, one store: a constant keeps the bytes deterministic).
CUSTOM_XML_NS = "urn:lodestar:session"
_DATASTORE_ITEM_ID = "{5B0E7A7C-3F1D-4C7A-9E2B-6D1A2C3E4F50}"
#: XML 1.0 cannot carry a control character other than tab, newline and return, in any
#: escaping; a payload holding one is refused by name rather than silently altered.
_XML_FORBIDDEN_RE = re.compile("[^\x09\x0a\x0d\x20-퟿-�\U00010000-\U0010ffff]")


#: How much of a swimlane's hue its band across the chart keeps, and its name block. One pair for
#: the PowerPoint, the PDF and LODESTAR's page (``.lss-band`` / ``.lss-namebg``). It was 7 % and
#: 16 % until the operator's report of 2026-12-21 that the colours did not carry across the chart.
BAND_TINT, NAME_TINT = 0.16, 0.28


def tint(hex6: str, keep: float) -> str:
    """Mix a colour toward white, keeping ``keep`` of the hue (:data:`BAND_TINT`)."""
    channels = (int(hex6[i : i + 2], 16) for i in (0, 2, 4))
    return "".join(f"{round(255 - (255 - c) * keep):02X}" for c in channels)


#: A chosen swimlane background (LODESTAR 2.8.1, ``Lane.ground``) in the exports: white, and the
#: neutral light grey the operator chose from the pictures (2026-12-22). E2E2E2 is the darkest
#: neutral that keeps the muted ink at 4.5:1 and every solid bar but Gold at 3:1. LODESTAR's page
#: shows the same two in Bright and in print (``--lane-ground-grey``, ``lodestar_tokens.css``).
LANE_GROUND: dict[str, str] = {"White": _WHITE, "Grey": "E2E2E2"}


def lane_fill(lane: Lane, keep: float) -> str:
    """The fill of one of a swimlane's three surfaces — its band, its name block, its CHANGE
    SUMMARY box: the background chosen for the swimlane, the same on all three, else the tint of
    its own colour that keeps ``keep`` of it (:func:`tint`)."""
    return LANE_GROUND.get(lane.ground) or tint(LANE_PALETTE[lane.color % len(LANE_PALETTE)], keep)


def _luminance(hex6: str) -> float:
    """WCAG 2's relative luminance of an sRGB colour ``RRGGBB`` (0 black .. 1 white)."""

    def channel(c: int) -> float:
        v = c / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = (channel(int(hex6[i : i + 2], 16)) for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a: str, b: str) -> float:
    """WCAG 2's contrast ratio of two colours ``RRGGBB``: the lighter's relative luminance plus
    0.05 over the darker's (1:1 .. 21:1; 4.5:1 is the floor for text)."""
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def contrast_ink(fill: str) -> str:
    """The ink of a text set INSIDE a bar filled ``fill`` (LODESTAR 2.4, flags G9 and G19): of
    THREE candidates — white (the ink 2.2 set on every hue), the slide's label ink :data:`_INK`
    and the darkest ink, black (:data:`_DARKEST`: the print slide is light) — the one with the
    HIGHEST WCAG 2 contrast ratio against the fill; on a tie the earlier of the three. Measured
    on :data:`LANE_PALETTE`: black on the orange ``C55A11`` (4.84:1, where white gives 4.34 and
    the label ink 3.64), the amber ``B8860B`` (6.45; the label ink 4.84, white 3.25) and the teal
    ``1F8A8A`` (5.06; white 4.15), white on the other seven (4.78:1 or more) — every hue at
    G19's 4.5:1 or better, which ``tests/reports/test_onepager_painters.py`` holds by name."""
    best = _WHITE
    for ink in (_INK, _DARKEST):
        if contrast_ratio(ink, fill) > contrast_ratio(best, fill):
            best = ink
    return best


def inside_ink(lay: Layout | CompareLayout, hue: str) -> str:
    """The ink of EVERY text set inside a bar of ``hue`` — a date run or the item's name — on the
    slide ``lay``: where its layout draws the dates at the bar (``lay.date_runs``, flag G20: the
    switch :data:`~.onepager.DATE_RUNS` as it stood when the slide was laid out — the browser
    painters read the same field) the bar's contrast ink (:func:`contrast_ink`, flags G9 and G19:
    "inside a bar every text is set in that bar's contrast colour"); on a slide laid out with the
    switch off, white on every hue, as 2.2 set it — so that slide is painted byte for byte as
    main painted it, colour included."""
    return contrast_ink(hue) if lay.date_runs else _WHITE


class Bit(NamedTuple):
    """One run of a line of text. ``size``: its own, ``0`` where it is its box's; ``ground``: the
    colour painted behind it, ``""`` for none (the % complete alone has one, :func:`number_bit`)."""

    text: str
    color: str
    bold: bool
    size: float = 0.0
    ground: str = ""


#: A run as the painters take it: a :class:`Bit`, or its first three alone.
Text = Bit | tuple[str, str, bool]

#: The % complete is set at 85 % of the text it stands in, but never under 5 pt, LODESTAR's
#: smallest label, where that text is as large (R-A196-3).
NUMBER_F, NUMBER_MIN = 0.85, 5.0


def number_bit(text: str, pt: float) -> Bit:
    """The % complete as every slide writes it, in a text of ``pt``: a small TAG, bold, in the
    finished part's colour on its opposite, the same in every swimlane, inside a bar and beside
    one."""
    return Bit(text, DONE_PART, True, max(NUMBER_F * pt, min(pt, NUMBER_MIN)), DONE_OPPOSITE)


def label_bits(
    p: Placed | PlacedCompare,
    lines: Sequence[str],
    runs: Sequence[tuple[str, str]],
    ink: str,
    pt: float,
) -> list[list[Bit]]:
    """The ``lines`` of an item's label as runs in ``ink`` (bold inside its bar), its % complete a
    tag of its own where it stands (:func:`~.onepager.number_at`), and ``runs`` after the LAST
    line, bold, each after a space. The runs of a line, joined, are the line."""
    bold = bool(p.inside)
    paras = [[Bit(line, ink, bold)] for line in lines]
    at = number_at(p.name, p.percent_label, lines)
    if at is not None:
        n, i = at
        j = i + len(p.percent_label)
        cut = (lines[n][:i], lines[n][i:j], lines[n][j:])
        bits = [Bit(cut[0], ink, bold), number_bit(cut[1], pt), Bit(cut[2], ink, bold)]
        paras[n] = [bit for bit in bits if bit.text]
    paras[-1] += [Bit(" " + text, color, True) for text, color in runs]
    return paras


def finished_runs(p: Placed | PlacedCompare) -> Sequence[Run]:
    """The x runs of ``p``'s bar that are drawn as finished: the layout's, never worked out here."""
    if p.pieces is not None:
        return p.shaded
    return [] if p.progress_x is None or p.x0 is None else [(p.x0, p.progress_x)]


def finished_mark(p: Placed | PlacedCompare) -> Run | None:
    """The end mark of ``p``'s finished part: its last 1 pt, in :data:`DONE_OPPOSITE`, but never
    more than half of the finished run it closes: on a very short one it hid all of it, and the bar
    seemed to start late (R-A196-7). ``None`` where the bar is finished to its end, and on a split
    bar where the layout has none."""
    mark = p.mark
    if p.pieces is None and p.progress_x is not None and p.x1 is not None and p.progress_x < p.x1:
        mark = p.progress_x - 1, p.progress_x
    for a, b in finished_runs(p):
        if mark is not None and b == mark[1]:
            return max(mark[0], (a + b) / 2), b
    return None


#: Where the INK of each letter of each run of a line stands (its cell less its side air), in slide
#: points: one place, or one for each way its program may set the line. ``None``: not known.
Places = Sequence[Sequence[Sequence[Run]]]

#: A face's own way to place a line: ``(line, pt, x, width, align)``, its cell from ``x`` on.
Setter = Callable[[Sequence[Bit], float, float, float, str], Places | None]

#: What of a letter's ink box may lie on the finished part and leave the letter its bar's own ink:
#: a letter begins with its stem, so the first tenth of an "L" holds a quarter of its ink, and this
#: much of the box never more than a tenth of any letter's.
_ON_PART = 0.03
#: How far a letter's ink may reach into the end mark that is drawn all the same, in points, and
#: how far off a WHITE letter's must stand: nearer, it melts into the mark, which is white too.
_ON_MARK, _OFF_MARK = 0.05, 0.5


def _overlap(place: Run, run: Run) -> float:
    return max(0.0, min(place[1], run[1]) - max(place[0], run[0]))


def _on_part(place: Run, done: Sequence[Run]) -> bool:
    return sum(_overlap(place, run) for run in done) > _ON_PART * (place[1] - place[0])


def over_finished(
    line: Sequence[Bit], places: Places | None, done: Sequence[Run], ink: str
) -> list[Bit]:
    """A line set INSIDE a bar whose finished runs are ``done``, letter by letter (LODESTAR 2.10,
    R-A196-2 and R-A196-10). A letter has ONE colour here and stands on two grounds at most, as no
    end mark is drawn under one (:func:`end_mark`): it is the opposite, which is read on both,
    where at any of its places the finished part would take a tenth of it from the bar's own
    ``ink`` (:data:`_ON_PART`), and in that ink elsewhere. Both exporters ask here; they differ in
    ``places``, their faces. Where ``places`` is not known the whole line is the opposite: white is
    3.25:1 at least on every bar, a bar's ink over the finished part as low as 1.2:1. The %
    complete keeps its own ground and ink, and a line on a bar with no finished run is given back
    as it is."""
    if not done:
        return list(line)

    out: list[Bit] = []
    for n, bit in enumerate(line):
        if bit.ground:
            out.append(bit)
            continue
        for i, ch in enumerate(bit.text):
            over = places is None or any(_on_part(place, done) for place in places[n][i])
            color = DONE_OPPOSITE if over else ink
            last = out[-1] if out and i else None  # a letter goes on with its own run alone
            if last is not None and (last.color == color or ch.isspace()):
                out[-1] = last._replace(text=last.text + ch)
            else:
                out.append(bit._replace(text=ch, color=color))
    return out


#: The left-to-right mark: it is not seen, and what stands between two is read from the left.
_LTR = "\u200e"


def number_set_apart(line: Sequence[Bit], name: str) -> list[Bit]:
    """A label's ``line`` with its % complete between two left-to-right marks where the ``name``
    holds a letter written right to left, else as it is. Such a name takes the digits to its left
    and leaves the "%" on its right: one tag became two (R-A196-8). The marks are runs of their own,
    so the number's run is the number."""
    if not any(unicodedata.bidirectional(ch) in ("R", "AL", "AN") for ch in name):
        return list(line)
    out: list[Bit] = []
    for bit in line:
        mark = [line[0]._replace(text=_LTR, size=0.0, ground="")] if bit.ground else []
        out += [*mark, bit, *mark]
    return out


#: DrawingML's ``roundRect`` default corner: 16.667 % of the shorter side (its ``adj`` 16667) —
#: the corner every painter rounds a bar with. ONE constant: the PDF painter imports this one.
_ROUND_F = 0.16667
#: The straight segments a quarter arc of :func:`done_span_points` is drawn with.
_ARC_STEPS = 8


def _clip_x(
    points: list[tuple[float, float]], edge: float, keep_left: bool
) -> list[tuple[float, float]]:
    """One step of Sutherland-Hodgman: the polygon ``points`` clipped to ``x <= edge``
    (``keep_left``) or ``x >= edge``; a crossing lands EXACTLY on the edge."""
    out: list[tuple[float, float]] = []
    for i, cur in enumerate(points):
        prev = points[i - 1]
        cur_in = cur[0] <= edge if keep_left else cur[0] >= edge
        prev_in = prev[0] <= edge if keep_left else prev[0] >= edge
        if cur_in != prev_in:
            t = (edge - prev[0]) / (cur[0] - prev[0])
            out.append((edge, prev[1] + t * (cur[1] - prev[1])))
        if cur_in:
            out.append(cur)
    return out


def done_span_points(
    x0: float, x1: float, y0: float, h: float, px: float, left: float | None = None
) -> list[tuple[float, float]]:
    """The outline of a bar's FINISHED part (LODESTAR 2.5) in slide points: the bar's rounded
    rectangle — ``x0 .. x1`` wide, ``h`` high from ``y0``, its corner radius ``min(w, h) *``
    :data:`_ROUND_F` (DrawingML's default, so the part follows the bar's own corners), each
    quarter arc :data:`_ARC_STEPS` straight segments — clipped to ``x <= px`` and, with ``left``,
    to ``x >= left`` (the done MARK: ``left = max(x0, px - 1)``). The ring is CLOSED (its first
    point repeated last). ``[]`` — nothing to paint, never an error (LAW 2) — when nothing is
    left: ``px <= x0``, ``left >= px``, or a bar with no width or height. ``px`` is the layout's
    ``progress_x``, read, never computed here."""
    w = x1 - x0
    if w <= 0 or h <= 0 or px <= x0 or (left is not None and left >= px):
        return []
    r = min(w, h) * _ROUND_F
    ring: list[tuple[float, float]] = []
    for cx, cy, a0 in (
        (x1 - r, y0 + r, -90.0),
        (x1 - r, y0 + h - r, 0.0),
        (x0 + r, y0 + h - r, 90.0),
        (x0 + r, y0 + r, 180.0),
    ):
        for i in range(_ARC_STEPS + 1):
            a = math.radians(a0 + 90.0 * i / _ARC_STEPS)
            ring.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    ring = _clip_x(ring, px, keep_left=True)
    if left is not None:
        ring = _clip_x(ring, left, keep_left=False)
    if len(ring) < 3:
        return []
    return [*ring, ring[0]]


def _rels(pairs: list[tuple[str, str]]) -> str:
    body = "".join(
        f'<Relationship Id="rId{i}" Type="{_REL_BASE}{kind}" Target="{target}"/>'
        for i, (kind, target) in enumerate(pairs, start=1)
    )
    return (
        _XML
        + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + body
        + "</Relationships>"
    )


_CONTENT_TYPES = (
    _XML + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" '
    'ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    f'<Override PartName="/ppt/presentation.xml" ContentType="{_CT_BASE}'
    'presentationml.presentation.main+xml"/>'
    f'<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="{_CT_BASE}'
    'presentationml.slideMaster+xml"/>'
    f'<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="{_CT_BASE}'
    'presentationml.slideLayout+xml"/>'
    f'<Override PartName="/ppt/slides/slide1.xml" ContentType="{_CT_BASE}'
    'presentationml.slide+xml"/>'
    f'<Override PartName="/ppt/theme/theme1.xml" ContentType="{_CT_BASE}theme+xml"/>'
    f'<Override PartName="/ppt/presProps.xml" ContentType="{_CT_BASE}'
    'presentationml.presProps+xml"/>'
    f'<Override PartName="/ppt/viewProps.xml" ContentType="{_CT_BASE}'
    'presentationml.viewProps+xml"/>'
    f'<Override PartName="/ppt/tableStyles.xml" ContentType="{_CT_BASE}'
    'presentationml.tableStyles+xml"/>'
    '<Override PartName="/docProps/core.xml" '
    'ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
    f'<Override PartName="/docProps/app.xml" ContentType="{_CT_BASE}extended-properties+xml"/>'
    "</Types>"
)
#: The content-type Override and the presentation relationship a deck gains ONLY when it carries
#: a session record (ADR-0544): the item part itself is covered by the ``xml`` Default, its
#: properties part needs the customXmlProperties type, and the presentation relates to the item
#: the way a Word document relates to its data stores.
_CUSTOM_XML_OVERRIDE = (
    '<Override PartName="/customXml/itemProps1.xml" '
    f'ContentType="{_CT_BASE}customXmlProperties+xml"/>'
)
_CUSTOM_XML_REL = ("customXml", "../customXml/item1.xml")
_ROOT_RELS = _rels([("officeDocument", "ppt/presentation.xml")])
_PRESENTATION = (
    _XML + f'<p:presentation {_NS} saveSubsetFonts="1">'
    '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
    '<p:sldIdLst><p:sldId id="256" r:id="rId2"/></p:sldIdLst>'
    f'<p:sldSz cx="{_SLIDE_W}" cy="{_SLIDE_H}"/><p:notesSz cx="6858000" cy="9144000"/>'
    "</p:presentation>"
)
_PRESENTATION_REL_PAIRS = [
    # rId1 / rId2 are named by <p:sldMasterId> / <p:sldId> in _PRESENTATION — appending only.
    ("slideMaster", "slideMasters/slideMaster1.xml"),
    ("slide", "slides/slide1.xml"),
    ("theme", "theme/theme1.xml"),
    ("presProps", "presProps.xml"),
    ("viewProps", "viewProps.xml"),
    ("tableStyles", "tableStyles.xml"),
]
_PRESENTATION_RELS = _rels(_PRESENTATION_REL_PAIRS)
_CUSTOM_XML_ITEM_RELS = _rels([("customXmlProps", "itemProps1.xml")])
_CUSTOM_XML_PROPS = (
    _XML + f'<ds:datastoreItem ds:itemID="{_DATASTORE_ITEM_ID}" '
    'xmlns:ds="http://schemas.openxmlformats.org/officeDocument/2006/customXml">'
    f'<ds:schemaRefs><ds:schemaRef ds:uri="{CUSTOM_XML_NS}"/></ds:schemaRefs>'
    "</ds:datastoreItem>"
)


def _custom_xml_item(payload: bytes) -> str:
    """The session record as the custom XML part's one element: its bytes as UTF-8 text,
    XML-escaped, under the namespace the reader looks for. Not UTF-8, or a control character XML
    cannot carry, is refused by name — never altered into something that would read back as a
    different record."""
    try:
        text = payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("the session record is not UTF-8 text") from exc
    if _XML_FORBIDDEN_RE.search(text):
        raise ValueError("the session record holds a character XML cannot carry")
    return _XML + f'<lodestar xmlns="{CUSTOM_XML_NS}" format="1">{_esc(text)}</lodestar>'


# The three parts every PowerPoint-authored package carries and this writer did not (R-52,
# ADR-0498). All three are OPTIONAL — LibreOffice Impress loads both decks without them, measured;
# the register's "does not load in LibreOffice 7" was an install with NO presentation import
# filter, which refuses a PowerPoint-authored .pptx and a Microsoft-authored .xlsx with the same
# sentence. They are written anyway because a part-list diff against
# `00_REFERENCE_INTAKE/mpp/Politte Schedule Tool.pptx` showed them to be the whole structural
# delta, and PowerPoint itself is UNVERIFIED here: matching the reference implementation's package
# shape removes that shape as a variable. Each is the MEASURED minimum of what that deck carries —
# PowerPoint's own MRU colours, window geometry and 2010/2012 extensions are editor state, not
# document content, so they are not copied. The tableStyles `def` GUID is the empty-list default
# read out of that same deck.
_PRES_PROPS = _XML + f"<p:presentationPr {_NS}/>"
_VIEW_PROPS = _XML + f'<p:viewPr {_NS}><p:gridSpacing cx="76200" cy="76200"/></p:viewPr>'
_TABLE_STYLES = (
    _XML + '<a:tblStyleLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'def="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"/>'
)
_PH_FILL = '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
_PH_LINE = (
    '<a:ln w="6350" cap="flat" cmpd="sng" algn="ctr">'
    + _PH_FILL
    + '<a:prstDash val="solid"/></a:ln>'
)
_THEME = (
    _XML + '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'name="OnePager"><a:themeElements><a:clrScheme name="OnePager">'
    '<a:dk1><a:sysClr val="windowText" lastClr="000000"/></a:dk1>'
    '<a:lt1><a:sysClr val="window" lastClr="FFFFFF"/></a:lt1>'
    '<a:dk2><a:srgbClr val="1F2A44"/></a:dk2><a:lt2><a:srgbClr val="EEECE1"/></a:lt2>'
    '<a:accent1><a:srgbClr val="2E5C9A"/></a:accent1>'
    '<a:accent2><a:srgbClr val="C55A11"/></a:accent2>'
    '<a:accent3><a:srgbClr val="3A7D44"/></a:accent3>'
    '<a:accent4><a:srgbClr val="7B3F9E"/></a:accent4>'
    '<a:accent5><a:srgbClr val="B8860B"/></a:accent5>'
    '<a:accent6><a:srgbClr val="1F8A8A"/></a:accent6>'
    '<a:hlink><a:srgbClr val="0563C1"/></a:hlink>'
    '<a:folHlink><a:srgbClr val="954F72"/></a:folHlink></a:clrScheme>'
    '<a:fontScheme name="OnePager"><a:majorFont><a:latin typeface="Calibri Light"/>'
    '<a:ea typeface=""/><a:cs typeface=""/></a:majorFont><a:minorFont>'
    '<a:latin typeface="Calibri"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont>'
    '</a:fontScheme><a:fmtScheme name="OnePager">'
    "<a:fillStyleLst>" + _PH_FILL * 3 + "</a:fillStyleLst>"
    "<a:lnStyleLst>" + _PH_LINE * 3 + "</a:lnStyleLst>"
    "<a:effectStyleLst>"
    + "<a:effectStyle><a:effectLst/></a:effectStyle>" * 3
    + "</a:effectStyleLst><a:bgFillStyleLst>"
    + _PH_FILL * 3
    + "</a:bgFillStyleLst>"
    "</a:fmtScheme></a:themeElements></a:theme>"
)
_EMPTY_TREE = (
    '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
    '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
    '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
)
_MASTER = (
    _XML + f'<p:sldMaster {_NS}><p:cSld><p:bg><p:bgRef idx="1001">'
    '<a:schemeClr val="bg1"/></p:bgRef></p:bg>'
    f"<p:spTree>{_EMPTY_TREE}</p:spTree></p:cSld>"
    '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" '
    'accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" '
    'folHlink="folHlink"/>'
    '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
    "<p:txStyles><p:titleStyle><a:lvl1pPr/></p:titleStyle>"
    "<p:bodyStyle><a:lvl1pPr/></p:bodyStyle><p:otherStyle><a:lvl1pPr/></p:otherStyle>"
    "</p:txStyles></p:sldMaster>"
)
_MASTER_RELS = _rels(
    [("slideLayout", "../slideLayouts/slideLayout1.xml"), ("theme", "../theme/theme1.xml")]
)
_LAYOUT_PART = (
    _XML + f'<p:sldLayout {_NS} type="blank" preserve="1"><p:cSld name="Blank">'
    f"<p:spTree>{_EMPTY_TREE}</p:spTree></p:cSld>"
    "<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>"
)
_LAYOUT_RELS = _rels([("slideMaster", "../slideMasters/slideMaster1.xml")])
_SLIDE_RELS = _rels([("slideLayout", "../slideLayouts/slideLayout1.xml")])


def _core(product: str) -> str:
    """The package's core properties — the program that wrote it named as its creator."""
    return (
        _XML + "<cp:coreProperties "
        'xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        f"<dc:title>One-Pager</dc:title><dc:creator>{_esc(product)}</dc:creator>"
        "</cp:coreProperties>"
    )


def _app(product: str, slides: int = 1) -> str:
    """The extended properties: the program, and the deck's slide count (``1`` on a one-slide
    deck, as always written)."""
    return (
        _XML + "<Properties "
        'xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
        'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
        f"<Application>{_esc(product)}</Application><Slides>{slides}</Slides></Properties>"
    )


#: The program named in an export's properties unless the caller says otherwise; LODESTAR, the
#: standalone One-Pager program built from these same modules, passes its own name (ADR-0539).
PRODUCT = "POLARIS²"


def _emu(pt: float) -> int:
    return round(pt * _EMU_PER_PT)


def _fill(color: str | None) -> str:
    return f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>' if color else "<a:noFill/>"


def _ln(color: str | None, width_pt: float, dash: str | None = None) -> str:
    if not color:
        return "<a:ln><a:noFill/></a:ln>"
    dash_xml = f'<a:prstDash val="{dash}"/>' if dash else ""
    return f'<a:ln w="{_emu(width_pt)}">{_fill(color)}{dash_xml}</a:ln>'


#: A text glow in the slide's own white, ~1.5 pt (ADR-0543): it renders BEHIND the glyphs, so a
#: label or a link's type tag stays readable where a logic link's shaft runs under it — the
#: .pptx twin of the page's halo (``paint-order: stroke`` in the slide's ground). DrawingML's
#: ``CT_TextCharacterProperties`` is a sequence: the fill, THEN ``effectLst``, then ``latin``.
_GLOW = f'<a:effectLst><a:glow rad="{_emu(1.5)}"><a:srgbClr val="{_WHITE}"/></a:glow></a:effectLst>'


def _run(
    text: str, size_pt: float, color: str, bold: bool, glow: bool = False, ground: str = ""
) -> str:
    """One run. ``glow`` is opt-in, never inferred from the colour: an item's label OUTSIDE its
    bar and a link's type tag glow; a label inside its bar and a tag's badge text never do.
    ``ground`` is the text's HIGHLIGHT, the % complete's tag (LODESTAR 2.10): it stands after
    ``effectLst`` and before ``latin``, and it moves with its text."""
    b = ' b="1"' if bold else ""
    mark = f'<a:highlight><a:srgbClr val="{ground}"/></a:highlight>' if ground else ""
    return (
        f'<a:r><a:rPr lang="en-US" sz="{round(size_pt * 100)}"{b} dirty="0">'
        f'{_fill(color)}{_GLOW if glow else ""}{mark}<a:latin typeface="Calibri"/></a:rPr>'
        f"<a:t>{_esc(text)}</a:t></a:r>"
    )


def _round_box(x: float, w: float, h: float) -> str:
    """One closed rounded box of a custom path, ``x`` from the shape's left edge and ``w`` wide."""
    r = _emu(min(w, h) * _ROUND_F)
    left, right, low = _emu(x), _emu(x + w), _emu(h)

    def turn(start: int) -> str:
        return f'<a:arcTo wR="{r}" hR="{r}" stAng="{start * 60000}" swAng="5400000"/>'

    def to(at_x: int, at_y: int) -> str:
        return f'<a:lnTo><a:pt x="{at_x}" y="{at_y}"/></a:lnTo>'

    return (
        f'<a:moveTo><a:pt x="{left}" y="{r}"/></a:moveTo>{turn(180)}'
        f"{to(right - r, 0)}{turn(270)}{to(right, low - r)}{turn(0)}"
        f"{to(left + r, low)}{turn(90)}<a:close/>"
    )


#: One shape's position and size as :meth:`_Slide.group` reads them back out of its XML.
_XFRM_RE = re.compile(r'<a:off x="(-?\d+)" y="(-?\d+)"/><a:ext cx="(\d+)" cy="(\d+)"/>')


class _Slide:
    """Accumulates the ``<p:spTree>`` children of the one slide, in paint order."""

    def __init__(self) -> None:
        self.parts: list[str] = []
        self._next_id = 1

    def _id(self) -> int:
        self._next_id += 1
        return self._next_id

    def _cnv(self, name: str, descr: str = "") -> str:
        """One shape's non-visual properties: the next id, its selection-pane name and — only
        when given — its alt text (``descr``: ADR-0544's fallback record, which a re-save may
        drop — the module doc). No ``descr`` attribute at all without one, so a deck that carries
        no record is byte-identical to the deck written before records existed."""
        alt = f' descr="{_attr(descr)}"' if descr else ""
        return f'<p:cNvPr id="{self._id()}" name="{_attr(name)}"{alt}/>'

    def shape(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: str | None,
        *,
        prst: str = "rect",
        line: str | None = None,
        line_pt: float = 0.5,
        dash: str | None = None,
        name: str,
        descr: str = "",
    ) -> None:
        self.parts.append(
            f"<p:sp><p:nvSpPr>{self._cnv(name, descr)}"
            "<p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr>"
            f'<a:xfrm><a:off x="{_emu(x)}" y="{_emu(y)}"/>'
            f'<a:ext cx="{_emu(w)}" cy="{_emu(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="{prst}"><a:avLst/></a:prstGeom>'
            f"{_fill(fill)}{_ln(line, line_pt, dash)}</p:spPr></p:sp>"
        )

    def arrow(
        self, x0: float, x1: float, y: float, color: str, width_pt: float, *, name: str
    ) -> None:
        """A horizontal connector from ``x0`` to ``x1`` with a triangle head at ``x1`` — the
        compare slide's "the finish moved from here to here". DrawingML puts the ``tailEnd`` at
        the line's END, and a leftward line is a rightward one flipped, so a pull-in is
        ``flipH`` with its head still at ``x1``."""
        flip = ' flipH="1"' if x1 < x0 else ""
        self.parts.append(
            f"<p:cxnSp><p:nvCxnSpPr>{self._cnv(name)}"
            "<p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr><p:spPr>"
            f'<a:xfrm{flip}><a:off x="{_emu(min(x0, x1))}" y="{_emu(y)}"/>'
            f'<a:ext cx="{_emu(abs(x1 - x0))}" cy="0"/></a:xfrm>'
            '<a:prstGeom prst="line"><a:avLst/></a:prstGeom>'
            f'<a:ln w="{_emu(width_pt)}">{_fill(color)}'
            '<a:tailEnd type="triangle" w="med" len="med"/></a:ln></p:spPr></p:cxnSp>'
        )

    def segment(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        color: str,
        width_pt: float,
        *,
        name: str,
    ) -> None:
        """A straight stroke from ``(x0, y0)`` to ``(x1, y1)`` — column D's check is two of them
        (ADR-0524). DrawingML's ``line`` preset runs from the top-left to the bottom-right of its
        box, so the stroke is written left to right and a RISING one is that preset flipped
        vertically (never ``flipH``). Round caps and a round join, so two strokes that meet at a
        point leave no notch at the vertex."""
        if x1 < x0:
            x0, y0, x1, y1 = x1, y1, x0, y0
        flip = ' flipV="1"' if y1 < y0 else ""
        self.parts.append(
            f"<p:cxnSp><p:nvCxnSpPr>{self._cnv(name)}"
            "<p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr><p:spPr>"
            f'<a:xfrm{flip}><a:off x="{_emu(x0)}" y="{_emu(min(y0, y1))}"/>'
            f'<a:ext cx="{_emu(x1 - x0)}" cy="{_emu(abs(y1 - y0))}"/></a:xfrm>'
            '<a:prstGeom prst="line"><a:avLst/></a:prstGeom>'
            f'<a:ln w="{_emu(width_pt)}" cap="rnd">{_fill(color)}<a:round/></a:ln>'
            "</p:spPr></p:cxnSp>"
        )

    def text_runs(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        runs: Sequence[Text],
        size_pt: float,
        *,
        align: str = "l",
        anchor: str = "ctr",
        glow: bool = False,
        name: str,
        descr: str = "",
    ) -> None:
        """One paragraph of several runs — ``(text, colour, bold)`` each — so a label can carry
        its calendar-day delta in the slip or pull-in colour beside the item's own name.
        ``glow`` gives every run the slide-white text glow (:data:`_GLOW`)."""
        self.paragraphs(
            x,
            y,
            w,
            h,
            [runs],
            size_pt,
            align=align,
            anchor=anchor,
            glow=glow,
            name=name,
            descr=descr,
        )

    def paragraphs(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        paras: Sequence[Sequence[Text]],
        size_pt: float,
        *,
        align: str = "l",
        anchor: str = "ctr",
        glow: bool = False,
        name: str,
        descr: str = "",
    ) -> None:
        """One text box of several paragraphs, each of several ``(text, colour, bold)`` runs —
        a label the layout set on rows of its own (ADR-0545) is one paragraph per line, its
        impact or delta run after the LAST line's text."""
        body = "".join(
            f'<a:p><a:pPr algn="{align}"/>'
            + "".join(
                _run(t, pt or size_pt, c, b, glow and not ground, ground)
                for t, c, b, pt, ground in (Bit(*run) for run in runs)
            )
            + "</a:p>"
            for runs in paras
        )
        self.parts.append(
            f"<p:sp><p:nvSpPr>{self._cnv(name, descr)}"
            '<p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr>'
            f'<a:xfrm><a:off x="{_emu(x)}" y="{_emu(y)}"/>'
            f'<a:ext cx="{_emu(w)}" cy="{_emu(h)}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
            f'<p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" '
            f'anchor="{anchor}"/><a:lstStyle/>{body}</p:txBody></p:sp>'
        )

    def vline(
        self,
        x: float,
        y0: float,
        y1: float,
        color: str,
        width_pt: float,
        *,
        dash: str | None = None,
        name: str,
    ) -> None:
        self.parts.append(
            f"<p:cxnSp><p:nvCxnSpPr>{self._cnv(name)}"
            "<p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr><p:spPr>"
            f'<a:xfrm><a:off x="{_emu(x)}" y="{_emu(y0)}"/><a:ext cx="0" cy="{_emu(y1 - y0)}"/>'
            '</a:xfrm><a:prstGeom prst="line"><a:avLst/></a:prstGeom>'
            f"{_ln(color, width_pt, dash)}</p:spPr></p:cxnSp>"
        )

    def hline(
        self, x0: float, x1: float, y: float, color: str, width_pt: float, *, name: str
    ) -> None:
        self.parts.append(
            f"<p:cxnSp><p:nvCxnSpPr>{self._cnv(name)}"
            "<p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr><p:spPr>"
            f'<a:xfrm><a:off x="{_emu(x0)}" y="{_emu(y)}"/><a:ext cx="{_emu(x1 - x0)}" cy="0"/>'
            '</a:xfrm><a:prstGeom prst="line"><a:avLst/></a:prstGeom>'
            f"{_ln(color, width_pt)}</p:spPr></p:cxnSp>"
        )

    def text(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        lines: list[str],
        size_pt: float,
        color: str,
        *,
        bold: bool = False,
        align: str = "l",
        anchor: str = "ctr",
        glow: bool = False,
        name: str,
        descr: str = "",
    ) -> None:
        paras = "".join(
            f'<a:p><a:pPr algn="{align}"/>{_run(line, size_pt, color, bold, glow)}</a:p>'
            for line in lines
        )
        self.parts.append(
            f"<p:sp><p:nvSpPr>{self._cnv(name, descr)}"
            '<p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr>'
            f'<a:xfrm><a:off x="{_emu(x)}" y="{_emu(y)}"/>'
            f'<a:ext cx="{_emu(w)}" cy="{_emu(h)}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
            f'<p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" '
            f'anchor="{anchor}"/><a:lstStyle/>{paras}</p:txBody></p:sp>'
        )

    def freeform(
        self,
        points: list[tuple[float, float]],
        *,
        line: str | None,
        line_pt: float,
        fill: str | None = None,
        closed: bool = False,
        name: str,
    ) -> None:
        """One custom-geometry shape through ``points`` (slide points): an OPEN path is a line
        (a logic link's shaft, round-joined), a CLOSED one a filled polygon (its arrowhead)."""
        ln = (
            f'<a:ln w="{_emu(line_pt)}" cap="rnd">{_fill(line)}<a:round/></a:ln>'
            if line
            else "<a:ln><a:noFill/></a:ln>"
        )
        self._lines([points], ln, fill=fill, closed=closed, name=name)

    def polygons(self, rings: list[list[tuple[float, float]]], fill: str, *, name: str) -> None:
        """Several closed polygons as ONE shape, filled, with no outline — the finished runs of a
        split bar."""
        self._lines(rings, "<a:ln><a:noFill/></a:ln>", fill=fill, closed=True, name=name)

    def dotted(self, runs: Sequence[Run], y: float, *, name: str) -> None:
        """Level dotted lines at height ``y``, one a run, as ONE shape: a split bar's stops."""
        self._lines(
            [[(a, y), (b, y)] for a, b in runs],
            _ln(_MUTED, STOP_W, "sysDot"),
            fill=None,
            closed=False,
            name=name,
        )

    def _lines(
        self,
        paths: list[list[tuple[float, float]]],
        ln: str,
        *,
        fill: str | None,
        closed: bool,
        name: str,
    ) -> None:
        """One custom-geometry shape of straight-sided ``paths``. The path's own coordinates are
        the points less the shape's offset, in EMU, so the shape lands exactly where the page
        draws it. A degenerate extent (a straight vertical or horizontal leg) is widened to one
        EMU — a zero-size path box has no scale."""
        xs = [x for points in paths for x, _y in points]
        ys = [y for points in paths for _x, y in points]
        x0, y0 = min(xs), min(ys)
        body = "".join(
            "".join(
                ("<a:moveTo>" if i == 0 else "<a:lnTo>")
                + f'<a:pt x="{_emu(x - x0)}" y="{_emu(y - y0)}"/>'
                + ("</a:moveTo>" if i == 0 else "</a:lnTo>")
                for i, (x, y) in enumerate(points)
            )
            + ("<a:close/>" if closed else "")
            for points in paths
        )
        self._custom(
            (x0, y0, max(xs) - x0, max(ys) - y0), body, ln, fill=fill, closed=closed, name=name
        )

    def pieces(
        self,
        runs: Sequence[Run],
        y: float,
        h: float,
        fill: str | None,
        *,
        line: str,
        line_pt: float = 0.5,
        dash: str | None = None,
        name: str,
        descr: str = "",
    ) -> None:
        """One shape of several rounded boxes side by side, each ``h`` high from ``y`` and as wide
        as its run — a split bar's pieces, each with the corners DrawingML's ``roundRect`` gives a
        whole bar (:data:`_ROUND_F`, as true arcs)."""
        x0 = runs[0][0]
        body = "".join(_round_box(a - x0, b - a, h) for a, b in runs)
        self._custom(
            (x0, y, runs[-1][1] - x0, h),
            body,
            _ln(line, line_pt, dash),
            fill=fill,
            closed=True,
            name=name,
            descr=descr,
        )

    def _custom(
        self,
        box: tuple[float, float, float, float],
        path: str,
        ln: str,
        *,
        fill: str | None,
        closed: bool,
        name: str,
        descr: str = "",
    ) -> None:
        """One ``custGeom`` shape: ``path`` in EMU from the corner of ``box``, outlined ``ln``."""
        x0, y0 = box[0], box[1]
        w, h = max(_emu(box[2]), 1), max(_emu(box[3]), 1)
        fill_mode = "" if closed else ' fill="none"'
        self.parts.append(
            f"<p:sp><p:nvSpPr>{self._cnv(name, descr)}"
            "<p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr>"
            f'<a:xfrm><a:off x="{_emu(x0)}" y="{_emu(y0)}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
            "<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/>"
            '<a:rect l="0" t="0" r="r" b="b"/>'
            f'<a:pathLst><a:path w="{w}" h="{h}"{fill_mode}>{path}'
            f"</a:path></a:pathLst></a:custGeom>{_fill(fill)}{ln}</p:spPr></p:sp>"
        )

    def group(self, start: int, name: str) -> None:
        """Wrap every shape added since ``start`` (an index into :attr:`parts`) in ONE named
        group, so an operator moves, recolours or deletes a whole logic link as one object. The
        group's child space IS the slide's (``chOff``/``chExt`` equal ``off``/``ext``), so no
        child moves by being grouped."""
        inner = self.parts[start:]
        boxes = [
            (int(m[0]), int(m[1]), int(m[2]), int(m[3]))
            for part in inner
            for m in _XFRM_RE.findall(part)
        ]
        if not boxes:
            return
        x0 = min(b[0] for b in boxes)
        y0 = min(b[1] for b in boxes)
        cx = max(max(b[0] + b[2] for b in boxes) - x0, 1)
        cy = max(max(b[1] + b[3] for b in boxes) - y0, 1)
        box = f'<a:off x="{x0}" y="{y0}"/><a:ext cx="{cx}" cy="{cy}"/>'
        del self.parts[start:]
        self.parts.append(
            f"<p:grpSp><p:nvGrpSpPr>{self._cnv(name)}"
            "<p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr>"
            f'<a:xfrm>{box}<a:chOff x="{x0}" y="{y0}"/><a:chExt cx="{cx}" cy="{cy}"/></a:xfrm>'
            f"</p:grpSpPr>{''.join(inner)}</p:grpSp>"
        )

    def xml(self) -> str:
        return (
            _XML + f"<p:sld {_NS}><p:cSld><p:spTree>{_EMPTY_TREE}{''.join(self.parts)}"
            "</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>"
        )


def _package(
    slide: _Slide,
    product: str = PRODUCT,
    payload: bytes | None = None,
    notes: list[str] | None = None,
) -> bytes:
    """The zip. With ``payload`` (ADR-0544) three parts join the sixteen — the custom XML item,
    its properties, its rels — plus the item's content-type Override and the presentation's
    relationship to it. With ``notes`` (ADR-0545: the rows a slide left off, one paragraph each)
    four more join — a notes master, its theme, the slide's notes page and their rels — with
    their Overrides, the presentation's ``notesMasterIdLst`` and the slide's relationship to its
    notes. Without either, exactly the sixteen parts written before, byte for byte. One slide:
    :func:`_package_deck`'s first case."""
    return _package_deck([slide], product, payload, [notes or []])


def _slide_rels(n: int, noted: bool) -> str:
    """Slide ``n``'s relationships: its layout, and its notes page when it has one."""
    if not noted:
        return _SLIDE_RELS
    return _rels(
        [
            ("slideLayout", "../slideLayouts/slideLayout1.xml"),
            ("notesSlide", f"../notesSlides/notesSlide{n}.xml"),
        ]
    )


def _notes_slide_rels(n: int) -> str:
    """Notes page ``n``'s relationships: the notes master and the slide it belongs to."""
    return _rels(
        [("notesMaster", "../notesMasters/notesMaster1.xml"), ("slide", f"../slides/slide{n}.xml")]
    )


def _package_deck(
    slides: Sequence[_Slide],
    product: str = PRODUCT,
    payload: bytes | None = None,
    notes: Sequence[Sequence[str]] = (),
) -> bytes:
    """The zip of a deck of ``K = len(slides)`` slides (LODESTAR 2.5, stage P): ``notes[n - 1]``
    is slide ``n``'s speaker notes, one paragraph each (none: no notes page for it). ONE slide is
    the package :func:`_package` always wrote, byte for byte. Slides 2..K each add their part, its
    rels and its content-type Override (after slide 1's), a ``sldId`` (``256 + n - 1``) and a
    presentation relationship APPENDED after every pair a one-slide deck has (customXml and the
    notes master included), so no relationship id of the one-slide deck renumbers; the app
    properties count ``<Slides>K</Slides>``. A notes master and its theme are written once, when
    any slide has notes; a notes page only for a slide with notes, related both ways. NUMBERS."""
    count = len(slides)
    if count < 1:
        raise ValueError("a deck has at least one slide")
    per = [list(notes[n]) if n < len(notes) else [] for n in range(count)]
    noted = [n + 1 for n, lines in enumerate(per) if lines]
    carrying = payload is not None
    content_types = _CONTENT_TYPES
    if count > 1:
        slide_ct = 'presentationml.slide+xml"/>'
        more = "".join(
            f'<Override PartName="/ppt/slides/slide{n}.xml" ContentType="{_CT_BASE}{slide_ct}'
            for n in range(2, count + 1)
        )
        first = f'<Override PartName="/ppt/slides/slide1.xml" ContentType="{_CT_BASE}{slide_ct}'
        content_types = content_types.replace(first, first + more)
    notes_overrides = (
        f'<Override PartName="/ppt/notesMasters/notesMaster1.xml" ContentType="{_CT_BASE}'
        'presentationml.notesMaster+xml"/>'
        + "".join(
            f'<Override PartName="/ppt/notesSlides/notesSlide{n}.xml" ContentType="{_CT_BASE}'
            'presentationml.notesSlide+xml"/>'
            for n in noted
        )
        + f'<Override PartName="/ppt/theme/theme2.xml" ContentType="{_CT_BASE}theme+xml"/>'
    )
    for extra, wanted in ((_CUSTOM_XML_OVERRIDE, carrying), (notes_overrides, bool(noted))):
        if wanted:
            content_types = content_types.replace("</Types>", extra + "</Types>")
    pres_pairs = [*_PRESENTATION_REL_PAIRS, *([_CUSTOM_XML_REL] if carrying else [])]
    presentation = _PRESENTATION
    if noted:
        # CT_Presentation is a sequence: the notes master list follows the slide master list
        pres_pairs.append(_NOTES_MASTER_REL)
        presentation = presentation.replace(
            "</p:sldMasterIdLst>",
            "</p:sldMasterIdLst><p:notesMasterIdLst>"
            f'<p:notesMasterId r:id="rId{len(pres_pairs)}"/></p:notesMasterIdLst>',
        )
    if count > 1:
        ids = ""
        for n in range(2, count + 1):
            pres_pairs.append(("slide", f"slides/slide{n}.xml"))
            ids += f'<p:sldId id="{255 + n}" r:id="rId{len(pres_pairs)}"/>'
        presentation = presentation.replace("</p:sldIdLst>", ids + "</p:sldIdLst>")
    changed = carrying or bool(noted) or count > 1
    presentation_rels = _rels(pres_pairs) if changed else _PRESENTATION_RELS
    parts = [
        ("[Content_Types].xml", content_types),
        ("_rels/.rels", _ROOT_RELS),
        ("docProps/core.xml", _core(product)),
        ("docProps/app.xml", _app(product, count)),
        ("ppt/presentation.xml", presentation),
        ("ppt/_rels/presentation.xml.rels", presentation_rels),
        ("ppt/theme/theme1.xml", _THEME),
        ("ppt/presProps.xml", _PRES_PROPS),
        ("ppt/viewProps.xml", _VIEW_PROPS),
        ("ppt/tableStyles.xml", _TABLE_STYLES),
        ("ppt/slideMasters/slideMaster1.xml", _MASTER),
        ("ppt/slideMasters/_rels/slideMaster1.xml.rels", _MASTER_RELS),
        ("ppt/slideLayouts/slideLayout1.xml", _LAYOUT_PART),
        ("ppt/slideLayouts/_rels/slideLayout1.xml.rels", _LAYOUT_RELS),
    ]
    for n, slide in enumerate(slides, start=1):
        parts += [
            (f"ppt/slides/slide{n}.xml", slide.xml()),
            (f"ppt/slides/_rels/slide{n}.xml.rels", _slide_rels(n, n in noted)),
        ]
    if payload is not None:
        parts += [
            ("customXml/item1.xml", _custom_xml_item(payload)),
            ("customXml/itemProps1.xml", _CUSTOM_XML_PROPS),
            ("customXml/_rels/item1.xml.rels", _CUSTOM_XML_ITEM_RELS),
        ]
    if noted:
        parts += [
            ("ppt/notesMasters/notesMaster1.xml", _NOTES_MASTER),
            ("ppt/notesMasters/_rels/notesMaster1.xml.rels", _NOTES_MASTER_RELS),
            ("ppt/theme/theme2.xml", _THEME),
        ]
        for n in noted:
            parts += [
                (f"ppt/notesSlides/notesSlide{n}.xml", _notes_slide(per[n - 1])),
                (f"ppt/notesSlides/_rels/notesSlide{n}.xml.rels", _notes_slide_rels(n)),
            ]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, content in parts:
            info = zipfile.ZipInfo(name, date_time=_ZIP_EPOCH)
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, content.encode("utf-8"))
    return buf.getvalue()


#: The logic-link ink in the slide's print palette (ADR-0543): the SHAFT in the secondary ink —
#: it runs UNDER the items — and the arrowhead and type tag in the primary ink, over them.
_SHAFT, _LINK = "384658", _INK


def _link_name(ln: PlacedLink) -> str:
    return f"{ln.pred_name} → {ln.succ_name} ({ln.kind})"


def _link_shafts(s: _Slide, links: list[PlacedLink]) -> None:
    """Every drawn logic link's SHAFT — a native open freeform, round-joined, the layout's own
    polyline — in a group of its own named ``Logic link: …``. Painted AFTER the lanes and BEFORE
    the first item, so every bar, diamond and label sits over it (ADR-0543): no halo, no dash,
    and no DrawingML line-end (the head is the layout's own polygon, :func:`_link_heads`)."""
    for ln in links:
        start = len(s.parts)
        what = _link_name(ln)
        s.freeform(ln.shaft, line=_SHAFT, line_pt=LINK_W, name=f"Logic link line: {what}")
        s.group(start, f"Logic link: {what}")


def _link_heads(s: _Slide, links: list[PlacedLink]) -> None:
    """Every drawn logic link's ARROWHEAD — the layout's own filled triangle, its tip on the
    successor's edge — and, for anything but Finish-to-Start, its type tag (glowing in the
    slide's white), grouped as ``Logic link arrowhead: …``. Painted AFTER the items' labels and
    BEFORE the data-date line, so a head is never under an item (ADR-0543)."""
    for ln in links:
        start = len(s.parts)
        what = _link_name(ln)
        s.freeform(
            ln.head, line=None, line_pt=0, fill=_LINK, closed=True, name=f"Logic link head: {what}"
        )
        if ln.tag:
            w = len(ln.tag) * ln.tag_pt * 0.62 + 1
            x = ln.tag_x if ln.tag_anchor == "start" else ln.tag_x - w
            s.text(
                x,
                ln.tag_y - ln.tag_pt,
                w,
                ln.tag_pt * 1.3,
                [ln.tag],
                ln.tag_pt,
                _LINK,
                bold=True,
                align="l" if ln.tag_anchor == "start" else "r",
                glow=True,
                name=f"Logic link type: {what}",
            )
        s.group(start, f"Logic link arrowhead: {what}")


def _settings_descr(settings: Mapping[str, object] | None) -> str:
    """The Title shape's alt text: the settings as sorted JSON after :data:`SETTINGS_DESCR`;
    ``""`` (no attribute) without settings."""
    return SETTINGS_DESCR + json.dumps(settings, sort_keys=True) if settings is not None else ""


def _item_descr(carrying: bool, **fields: object) -> str:
    """One item shape's alt text: its facts as sorted JSON after :data:`ITEM_DESCR`, written
    only when the deck carries settings (``carrying``) — the fallback is all-or-nothing, so a
    deck is never half a record."""
    return ITEM_DESCR + json.dumps(fields, sort_keys=True) if carrying else ""


def _ids(**fields: str) -> dict[str, str]:
    """The identity facts an item record carries ONLY when the row has them (ADR-0545): its
    Unique ID (``uid``) and, on the Compare slide, the name and swimlane a pair matched by id
    had in the prior list (``prior_name`` / ``prior_lane``). A list without the column writes
    none of the three keys, so its deck's alt text is what it always was.

    And a schedule's facts as the painter is handed them (LODESTAR 2.5, CONTRACT G27): ``shape``
    and ``percent``, and on a Compare row drawn once the PRIOR side's where they differ
    (``prior_shape`` / ``prior_percent``) — every one TEXT, so a percent of 0 is ``"0"`` and is
    written. An Excel list is handed none."""
    return {key: value for key, value in fields.items() if value}


def _handed(facts: Mapping[_K, Mapping[str, str]] | None, key: _K, kind: str) -> dict[str, str]:
    """The facts handed for one item shape (LODESTAR 2.5, CONTRACT G27): ``facts[key]``, or none
    — a risk's shape is no schedule's task, and an Excel list is handed nothing."""
    if facts is None or kind != "item":
        return {}
    return dict(facts.get(key) or {})


#: The mark of an item ADDED BY HAND (LODESTAR 2.8, item 8): a dashed outline in the label ink —
#: the slide's own ``dash`` preset, as the data-date line's and a ghost's.
_HAND_LINE: dict[str, Any] = {"line": _INK, "line_pt": 0.75, "dash": "dash"}


def hand_line(p: Any) -> dict[str, Any]:
    """An item shape's outline: the dashed mark for an item added by hand drawn with it
    (``Placed.dashed``), else the slide-white outline every item has."""
    return dict(_HAND_LINE) if getattr(p, "dashed", False) else {"line": _WHITE}


def _risk_color(prob: str) -> str:
    return RISK_COLORS.get(prob, RISK_COLORS["unknown"])


def _risk_glyph(
    s: _Slide, x: float, y: float, ms: float, prob: str, *, name: str, descr: str = ""
) -> None:
    """The risk's triangle — apex at ``y - ms/2``, base at ``y + ms/2`` across ``x ± ms/2`` —
    filled in its probability's colour with the slide-white outline a milestone has."""
    s.shape(
        x - ms / 2,
        y - ms / 2,
        ms,
        ms,
        _risk_color(prob),
        prst=_RISK_PRST,
        line=_WHITE,
        name=name,
        descr=descr,
    )


def _risk_legend(s: _Slide, kind: str, x: float, cy: float) -> None:
    """A legend entry of kind ``risk-<prob>``: the small triangle, where a milestone's entry has
    its small diamond."""
    s.shape(x + 1.5, cy - 3.5, 7, 7, _risk_color(kind[5:]), prst=_RISK_PRST, name=f"Legend: {kind}")


#: The read-me's extra clause when a slide draws a risk (ADR-0544) — only then, so a slide
#: without one reads exactly as before.
_RISK_READ_ME = " · triangles = risks (colour = probability)"


def timeline_read_me(risks: bool, rows: Sequence[Tier] = ()) -> str:
    """The Timeline slide's read-me line (both exporters). ``rows``: the timeline rows the slide
    draws where the analyst chose them (LODESTAR 2.10), each named."""
    return (
        f"Timeline: {rows_said(rows) if rows else 'months and years'} · bars = activities · "
        "diamonds = milestones · red line = data date" + (_RISK_READ_ME if risks else "")
    )


def compare_read_me(status_label: str, risks: bool, rows: Sequence[Tier] = ()) -> str:
    """The Compare slide's read-me line (both exporters). ADR-0545: it no longer promises a
    ``(±N cal d)`` run beside the arrow — the variance is written in the CHANGE SUMMARY — and
    it names the status column the lists USED (``column F`` with a Unique-ID column, ``column
    E`` without, ``the status column`` when the two lists differ; it used to say ``col. D``
    whatever the sheet), or no column when neither list has one. It names the timeline's rows only
    where the analyst chose them (``rows``, LODESTAR 2.10)."""
    check = f"check = complete ({status_label})" if status_label else "check = complete"
    return (
        (f"Timeline: {rows_said(rows)} · " if rows else "")
        + "Solid = current (unchanged: once) · ghost = prior · arrow = finish moved · "
        f"{check} · red line = data date" + (_RISK_READ_ME if risks else "")
    )


# ── the page's space (ADR-0545): boxes that hold their text where the layout put it ───────────

#: A centred run's baseline sits this far under its centre line, in em — every painter's rule
#: (``y + 0.35 * size``), and where Calibri's own single-spaced line puts it (0.342 em).
_BASE_F = 0.35
#: The line pitch the layouts assume for a wrapped title, subtitle, swimlane name or label —
#: and the height a text box gives each of its lines. (Calibri's own single-spaced line is
#: 1.2207 em: a block of N lines is N x 0.02 em taller than the layout's, about its centre.)
_PITCH = 1.2
#: The footer row under the legend: the size the read-me and the source line are set at, the
#: smallest the source line steps down to before it wraps, its steps, and the clear space kept
#: between the two; then how far above the slide's bottom edge one line of it is centred, and
#: two lines.
FOOT_PT, FOOT_MIN, FOOT_STEP, FOOT_GAP = 5.5, 3.5, 0.25, 8.0
_FOOT_UP = (14.0, 13.4)


def _box(centre: float, lines: int, size_pt: float, cell_h: float = 0.0) -> tuple[float, float]:
    """``(y, height)`` of a text box centred on ``centre``: the cell's own height, or its
    ``lines`` at the layout's pitch when that is more. What places the text is the CENTRE: a
    renderer centres a block on its box whatever the box's height (LibreOffice was rendered
    with boxes a quarter of their text's height for ADR-0545: every line landed where it lands
    in a roomy box), so the height only says what an editor selects."""
    h = max(cell_h, lines * _PITCH * size_pt)
    return centre - h / 2, h


def _block_centre(first: float, lines: int, size_pt: float) -> float:
    """The centre of a block of ``lines`` lines whose FIRST line is centred on ``first``."""
    return first + (lines - 1) * _PITCH * size_pt / 2


def header_blocks(
    lay: Layout | CompareLayout, right: float
) -> list[tuple[str, list[str], float, float, float, float]]:
    """The Title and the Subtitle as the layout FITTED them (ADR-0545), each as ``(name, lines,
    size, y, width, height)`` of its text box at ``lane_col_x0``: the layout's lines (joined,
    the whole text) at the layout's size times the exports' own scale (16 / 15 and 7.5 / 6.2 —
    the layout verified the fit at both), line ``j`` on the baseline ``title_y + j * 1.2 *
    size``, in a box as wide as the header (out to ``right``). A layout built by hand carries no
    lines: the whole string is one."""
    width = right - lay.lane_col_x0
    out = []
    for name, lines, whole, pt, y0 in (
        ("Title", lay.title_lines, lay.title, lay.title_pt * TITLE_EXPORT_F, lay.title_y),
        ("Subtitle", lay.subtitle_lines, lay.subtitle, lay.sub_pt * SUB_EXPORT_F, lay.sub_y),
    ):
        if name == "Subtitle" and not lay.subtitle:
            continue
        text = list(lines) or [whole]
        y, h = _box(_block_centre(y0 - _BASE_F * pt, len(text), pt), len(text), pt)
        out.append((name, text, pt, y, width, h))
    return out


def lane_name_box(lay: Layout | CompareLayout, lane: Lane) -> tuple[float, float, float, float]:
    """A swimlane name's text box ``(x, y, width, height)``: its CELL in the name column — 7 pt
    in, 1 pt short of the column's edge — centred on the band (the band's own height: the
    layout gives a swimlane the rows its name's lines need)."""
    y, h = _box((lane.y0 + lane.y1) / 2, len(lane.lines), lane.name_pt, lane.y1 - lane.y0)
    return lay.lane_col_x0 + 7, y, lay.lane_col_x1 - lay.lane_col_x0 - 8, h


def label_block(
    lay: Layout | CompareLayout, p: Placed | PlacedCompare
) -> tuple[list[str], str, float, float, float, float]:
    """An item's label as ``(lines, align, x, y, width, height)`` of its text box: ONE run on
    the item's own row — or, when the layout set it on rows of its own under the shape
    (``lines``, ADR-0545), those lines, left-aligned at ``label_x``, the first centred on
    ``label_y``. The box is as wide as the layout reserved (``label_w``); a label that runs
    LEFT of its anchor ends where the layout says, short of a tag when the row has one."""
    own = bool(p.lines)
    lines = list(p.lines) if own else [p.label]
    first = p.y if p.label_y is None else p.label_y
    pt = lay.label_pt
    cell_h = lay.row_h if len(lines) == 1 else 0.0
    y, h = _box(_block_centre(first, len(lines), pt), len(lines), pt, cell_h)
    if own or p.inside or p.label_anchor == "start":
        return lines, "l", p.label_x, y, p.label_w, h
    tag = p.badge_w + 2 if isinstance(p, PlacedCompare) and p.badge else 0.0
    return lines, "r", p.label_x - tag - p.label_w, y, p.label_w, h


def date_run_blocks(
    lay: Layout | CompareLayout, p: Placed | PlacedCompare
) -> list[tuple[str, str, str, float, float, float, float, bool]]:
    """A BAR's two date runs (LODESTAR 2.4, :data:`~.onepager.DATE_RUNS`) as text boxes,
    ``(which, text, align, x, y, width, height, inside)`` each — ``which`` is ``Start date`` or
    ``Finish date``. The box is the run's CELL, the width the layout reserved for it
    (``start_w`` / ``finish_w``: the widest face, the bold one too for a run inside a bar):
    ENDING at the run's x when the layout anchored it at its end (``r``: beside the bar's start
    edge, or inside its right end) and BEGINNING there when at its start (``l``), centred on the
    bar's own row as a one-line label is. ``[]`` for an item that draws no run — a milestone, a
    risk, a bar drawn as 2.2 drew it (its label carries the dates), every item of a layout
    built with the dates in the label."""
    y, h = _box(p.y, 1, lay.label_pt, lay.row_h)
    out: list[tuple[str, str, str, float, float, float, float, bool]] = []
    for which, text, x, anchor, w, inside in (
        ("Start date", p.start_label, p.start_x, p.start_anchor, p.start_w, p.start_inside),
        ("Finish date", p.finish_label, p.finish_x, p.finish_anchor, p.finish_w, p.finish_inside),
    ):
        if not text or x is None:
            continue
        if anchor == "end":
            out.append((which, text, "r", x - w, y, w, h, inside))
        else:
            out.append((which, text, "l", x, y, w, h, inside))
    return out


def end_mark(lay: Layout | CompareLayout, p: Placed | PlacedCompare, places: Setter) -> Run | None:
    """The end mark of ``p``'s finished part as a file DRAWS it: :func:`finished_mark`, and none
    where a letter of a text inside the bar would stand on it (R-A196-10): a white "1" on the white
    mark was gone, and 11/6/25 read as 1/6/25. Nor is it drawn where a WHITE letter, on either side,
    would stand less than half a point from it (R-A196-13): "Phase II" read as "Phase I" and a thick
    line. A dark letter beyond it may touch it: there it is what parts the letter from the black. A
    letter's ink counts from the first of the places its program may set it at (``places``, the face
    of the file) to the last, a line that cannot be placed as its whole cell, white, the % complete
    not at all: it has its own ground."""
    mark, pt, done = finished_mark(p), lay.label_pt, finished_runs(p)
    if mark is None:
        return None
    texts = [
        ([Bit(text, "", True)], x, w, align)
        for _which, text, align, x, _y, w, _h, inside in date_run_blocks(lay, p)
        if inside
    ]
    if p.inside:  # with the runs that follow a compared bar's name
        after = (p.delta, p.slack) if isinstance(p, PlacedCompare) else ()
        lines, align, x, _y, w, _h = label_block(lay, p)
        paras = label_bits(p, lines, [(text, "") for text in after if text], "", pt)
        texts += [(line, x, w, align) for line in paras]
    hue = LANE_PALETTE[lay.lanes[p.lane].color % len(LANE_PALETTE)]
    white = inside_ink(lay, hue) == DONE_OPPOSITE  # beyond the finished part; on it every letter is
    for line, x, w, align in texts:
        placed = places(line, pt, x, w, align)
        inked = [(x, x + w, True)] if placed is None else []
        for bit, spots in zip(line, placed or (), strict=False):
            for ch, at in [] if bit.ground else zip(bit.text, spots, strict=True):
                if not ch.isspace():
                    light = white or any(_on_part(place, done) for place in at)
                    inked.append((min(at)[0], max(at)[1], light))
        for a, b, light in inked:
            off = _OFF_MARK if light else -_ON_MARK
            if a - off < mark[1] and b + off > mark[0]:
                return None
    return mark


def legend_text_box(e: LegendEntry, pt: float) -> tuple[float, float, float, float]:
    """A legend entry's text box ``(x, y, width, height)``: from the text's start to the next
    entry's symbol (``w`` is the whole entry), its one line's baseline on ``e.y``."""
    y, h = _box(e.y - _BASE_F * pt, 1, pt, pt + 4)
    return e.x + 13, y, e.w - 13, h


def year_label_box(band: Band) -> tuple[float, float] | None:
    """A year label's text box ``(x, width)``, centred where the LAYOUT centred the label
    (``label_x`` — the band's middle, or beside the data-date line when that stands there) and
    as wide as its band allows about that point; ``None``: this band draws no label. No painter
    decides for itself whether or where a year is written (ADR-0545)."""
    if band.label_x is None:
        return None
    half = min(band.label_x - band.x0, band.x1 - band.label_x)
    return band.label_x - half, 2 * half


class _Strip(Protocol):
    """What :func:`chosen_rows` asks of a painter: the deck's slide and the PDF's page have it."""

    def shape(
        self, x: float, y: float, w: float, h: float, fill: str | None, *, name: str
    ) -> None: ...
    def vline(
        self,
        x: float,
        y0: float,
        y1: float,
        color: str,
        width_pt: float,
        *,
        dash: str | None = None,
        name: str,
    ) -> None: ...
    def hline(
        self, x0: float, x1: float, y: float, color: str, width_pt: float, *, name: str
    ) -> None: ...
    def text(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        lines: list[str],
        size_pt: float,
        color: str,
        *,
        bold: bool = False,
        align: str = "l",
        name: str,
    ) -> None: ...


#: A chosen timeline row's strokes, by its style: ``(colour, width, dash)``. The top row's are the
#: year line's and the bottom row's the month line's; a middle row's stay in the strip.
_TIER_STROKE: Mapping[str, tuple[str, float, str | None]] = {
    "solid": (_LINE, 0.6, None),
    "header": (_LINE, 0.6, None),
    "dotted": (_GRID, 0.4, "sysDot"),
}


def chosen_rows(p: _Strip, lay: Layout | CompareLayout) -> None:
    """The CHOSEN timeline rows (LODESTAR 2.10) in both exports, drawn INSTEAD of the years over
    the months and in their place: behind the swimlanes. Everything is where the layout put it
    (:mod:`~schedule_forensics.reports.onepager_tiers`): the top row's shading, every stroke as a
    finished segment, the hairlines between the rows, then each label in its own row's box, whose
    middle is the row's."""
    for band in lay.tiers[0].bands:
        p.shape(
            band.x0,
            lay.tiers[0].y0,
            band.x1 - band.x0,
            lay.lanes_y1 - lay.tiers[0].y0,
            _YEAR_SHADE[band.shade],
            name=f"Timescale {lay.tiers[0].unit} band",
        )
    for row in reversed(lay.tiers):  # the top row's solid strokes over the dotted ones
        color, width, dash = _TIER_STROKE[row.style]
        for x, y0, y1 in row.lines:
            p.vline(x, y0, y1, color, width, dash=dash, name=f"Timescale {row.unit} line")
    for row in lay.tiers:
        if row.rule is not None:
            x0, x1, y = row.rule
            p.hline(x0, x1, y, _LINE, 0.5, name=f"Timescale {row.unit} rule")
        for band in row.bands:
            if band.label_x is None:
                continue
            middle = row.anchor == "middle"
            p.text(
                band.label_x - (band.label_w / 2 if middle else 0.0),
                row.y0,
                band.label_w,
                row.y1 - row.y0,
                [band.label],
                row.export_pt,
                _INK if row.bold else _MUTED,
                bold=row.bold,
                align="ctr" if middle else "l",
                name=f"Timescale {row.unit} label: {band.label}",
            )


def timeline_rows(p: _Strip, lay: Layout | CompareLayout) -> None:
    """The timeline's rows and their lines in both exports: the usual years over the months, or
    the rows the analyst chose (:func:`chosen_rows`). Both stand behind the swimlanes."""
    if lay.tiers:
        chosen_rows(p, lay)
        return
    top, bot = lay.year_y0, lay.lanes_y1
    for band in lay.years:
        p.shape(
            band.x0,
            top,
            band.x1 - band.x0,
            bot - top,
            _YEAR_SHADE[band.shade],
            name=f"Year band {band.label}",
        )
        cell = year_label_box(band)
        if cell is not None:
            p.text(
                cell[0],
                top,
                cell[1],
                lay.year_y1 - top,
                [band.label],
                8,
                _INK,
                bold=True,
                align="ctr",
                name=f"Year {band.label}",
            )
    for tick in lay.months:
        p.vline(
            tick.x, lay.year_y1, bot, _GRID, 0.4, dash="sysDot", name=f"Month line {tick.x:.0f}"
        )
        if tick.label:
            half = tick.label_x - tick.x
            p.text(
                tick.x,
                lay.year_y1,
                2 * half,
                lay.mon_y1 - lay.year_y1,
                [tick.label],
                lay.month_pt,
                _MUTED,
                align="ctr",
                name="Month label",
            )
    for band in lay.years:
        p.vline(band.x0, top, bot, _LINE, 0.6, name="Year line")
    p.vline(lay.x1, top, bot, _LINE, 0.6, name="Year line")


def caption_box(lay: Layout | CompareLayout) -> tuple[float, float, float, float, str]:
    """The data-date caption's text box ``(x, y, width, height)`` and its alignment: its one
    6-pt line's baseline ON the layout's ``today_label_y``. (Its box was centred 2 pt above
    that, which set the PDF's line 0.16 pt low — and the layout leaves a tenth of a point
    between the caption and the legend's symbols: poppler found it 0.06 pt into one.)"""
    y, h = _box(lay.today_label_y - _BASE_F * 6, 1, 6, 8)
    if lay.today_label_anchor == "start":
        return lay.today_label_x, y, 90, h, "l"
    return lay.today_label_x - 90, y, 90, h, "r"


def today_segments(lay: Layout | CompareLayout) -> list[tuple[float, float]]:
    """The data-date line as the y-spans it is DRAWN over: from the year band to the last
    swimlane, less the layout's ``today_gaps`` — the spans where it would cross a label, a tag
    or a timescale label (ADR-0545; it used to be painted over them). No gap: the whole line."""
    bottom = lay.lanes_y1
    out: list[tuple[float, float]] = []
    y = lay.year_y0
    for gap in [*lay.today_gaps, (bottom, bottom)]:
        stop = min(gap[0], bottom)
        if stop - y > 0.01:
            out.append((y, stop))
        y = max(y, min(gap[1], bottom))
    return out


def fit_footer(source: str, read_me: str, width: float) -> tuple[list[str], float, float]:
    """The source line fitted BESIDE the read-me (ADR-0545) — ``(lines, size, cell width)``.

    The two shared the footer row as two fixed boxes, and a source line naming two long files
    ran on under the read-me (the deck) or was squeezed to half its width (the PDF). The read-me
    keeps the row's right end at :data:`FOOT_PT`; the source line has the rest of the row, less
    :data:`FOOT_GAP`: at that size when it fits, then smaller down to :data:`FOOT_MIN`, then
    wrapped — nothing is cut. Widths are Helvetica's: the PDF's own face, and wider than the
    deck's Calibri, so what fits the one fits the other."""

    def wide(text: str, pt: float) -> float:
        return om.text_width(text, pt, om.HELVETICA)

    cell = max(1.0, width - wide(read_me, FOOT_PT) - FOOT_GAP)
    pt = FOOT_PT
    while pt - FOOT_STEP >= FOOT_MIN - 1e-9 and wide(source, pt) > cell:
        pt -= FOOT_STEP
    if wide(source, pt) <= cell:
        return [source], pt, cell
    return wrap_lines(source, cell, lambda s: wide(s, pt)) or [source], pt, cell


def footer_boxes(
    lay: Layout | CompareLayout, source: str, read_me: str, right: float
) -> tuple[tuple[list[str], float, float, float, float, float], tuple[float, float, float, float]]:
    """The footer's two text boxes: the source line as ``(lines, size, x, y, width, height)``
    and the read-me as ``(x, y, width, height)``, right-aligned to ``right``."""
    lines, pt, cell = fit_footer(source, read_me, right - lay.lane_col_x0)
    up = _FOOT_UP[0] if len(lines) == 1 else _FOOT_UP[1]
    y, h = _box(lay.h - up, len(lines), pt, 8.0 if len(lines) == 1 else 0.0)
    read_w = right - lay.lane_col_x0 - cell - FOOT_GAP
    return (lines, pt, lay.lane_col_x0, y, cell, h), (right - read_w, lay.h - 18, read_w, 8.0)


def left_off_text(lay: Layout | CompareLayout) -> list[str]:
    """What an export says OFF the slide about what the slide could not hold (ADR-0545,
    capacity) — the deck's speaker notes, and the PDF's page after the slide: one paragraph,
    then every row left off by name, one per line. The paragraph also carries the layout's
    ``legend_note`` when the legend gave up its swimlane colour chips to make room for rows —
    and is that sentence alone when the chips were all the slide had to give up. ``[]`` when
    the slide holds its whole list with its whole legend."""
    rows = list(lay.left_off)
    if not rows:
        return [lay.legend_note] if lay.legend_note else []
    n = len(rows)
    lead = (
        f"{n} row{'s' if n != 1 else ''} {'are' if n != 1 else 'is'} left off this slide: it "
        "cannot hold more at the smallest size. Every row is still in the data and in the "
        "Excel export."
    )
    return [f"{lead} {lay.legend_note}" if lay.legend_note else lead, *rows]


# ── the notes page (ADR-0545): written ONLY for a slide that leaves something off — or, on a
#    deck (LODESTAR 2.5), for a slide with a logic link to another slide ─────────────────────────

_NOTES_MASTER_REL = ("notesMaster", "notesMasters/notesMaster1.xml")
#: A notes master relates to a theme part OF ITS OWN (every PowerPoint-authored package gives
#: each master one), so the slide's theme is written a second time as ``theme2.xml``.
_NOTES_MASTER_RELS = _rels([("theme", "../theme/theme2.xml")])


def _notes_ph(ident: int, name: str, ph: str, locks: str, body: str) -> str:
    """One placeholder shape of a notes master or a notes page."""
    return (
        f'<p:sp><p:nvSpPr><p:cNvPr id="{ident}" name="{name}"/>'
        f"<p:cNvSpPr><a:spLocks {locks}/></p:cNvSpPr><p:nvPr>{ph}</p:nvPr></p:nvSpPr>{body}</p:sp>"
    )


_IMG_LOCKS = 'noGrp="1" noRot="1" noChangeAspect="1"'
#: The notes master: a portrait page (``notesSz``, 7.5 x 10 in) with the slide's picture in
#: its upper half and the notes' text under it — the two placeholders a notes page fills.
_NOTES_MASTER = (
    _XML + f'<p:notesMaster {_NS}><p:cSld><p:bg><p:bgRef idx="1001">'
    '<a:schemeClr val="bg1"/></p:bgRef></p:bg>'
    f"<p:spTree>{_EMPTY_TREE}"
    + _notes_ph(
        2,
        "Slide Image Placeholder 1",
        '<p:ph type="sldImg" idx="2"/>',
        _IMG_LOCKS,
        '<p:spPr><a:xfrm><a:off x="685800" y="1143000"/><a:ext cx="5486400" cy="3086100"/>'
        '</a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/>'
        '<a:ln w="12700"><a:solidFill><a:prstClr val="black"/></a:solidFill></a:ln></p:spPr>',
    )
    + _notes_ph(
        3,
        "Notes Placeholder 2",
        '<p:ph type="body" sz="quarter" idx="3"/>',
        'noGrp="1"',
        '<p:spPr><a:xfrm><a:off x="685800" y="4400550"/><a:ext cx="5486400" cy="3600450"/>'
        '</a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
        '<p:txBody><a:bodyPr vert="horz" lIns="91440" tIns="45720" rIns="91440" bIns="45720" '
        'rtlCol="0"/><a:lstStyle/><a:p><a:pPr lvl="0"/><a:r><a:rPr lang="en-US"/>'
        "<a:t>Click to edit Master text styles</a:t></a:r></a:p></p:txBody>",
    )
    + "</p:spTree></p:cSld>"
    '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" '
    'accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" '
    'folHlink="folHlink"/>'
    '<p:notesStyle><a:lvl1pPr marL="0" algn="l" defTabSz="914400" rtl="0" eaLnBrk="1" '
    'latinLnBrk="0" hangingPunct="1"><a:defRPr sz="1200" kern="1200"><a:solidFill>'
    '<a:schemeClr val="tx1"/></a:solidFill><a:latin typeface="+mn-lt"/><a:ea typeface="+mn-ea"/>'
    '<a:cs typeface="+mn-cs"/></a:defRPr></a:lvl1pPr></p:notesStyle></p:notesMaster>'
)


def _notes_slide(lines: list[str]) -> str:
    """The slide's notes page: the slide's picture, then ``lines`` — one paragraph each."""
    paras = "".join(
        f'<a:p><a:r><a:rPr lang="en-US" dirty="0"/><a:t>{_esc(line)}</a:t></a:r></a:p>'
        for line in lines
    )
    return (
        _XML
        + f"<p:notes {_NS}><p:cSld><p:spTree>{_EMPTY_TREE}"
        + _notes_ph(
            2, "Slide Image Placeholder 1", '<p:ph type="sldImg"/>', _IMG_LOCKS, "<p:spPr/>"
        )
        + _notes_ph(
            3,
            "Notes Placeholder 2",
            '<p:ph type="body" idx="1"/>',
            'noGrp="1"',
            f"<p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/>{paras}</p:txBody>",
        )
        + "</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>"
    )


def _header(
    s: _Slide, lay: Layout | CompareLayout, right: float, settings: Mapping[str, object] | None
) -> None:
    """The Title (it carries the settings' alt text) and the Subtitle, as fitted."""
    for name, lines, pt, y, width, h in header_blocks(lay, right):
        title = name == "Title"
        s.text(
            lay.lane_col_x0,
            y,
            width,
            h,
            lines,
            pt,
            _INK if title else _MUTED,
            bold=title,
            name=name,
            descr=_settings_descr(settings) if title else "",
        )


def _lane_name(s: _Slide, lay: Layout | CompareLayout, lane: Lane) -> None:
    x, y, w, h = lane_name_box(lay, lane)
    s.text(x, y, w, h, lane.lines, lane.name_pt, _INK, bold=True, name=f"Lane name: {lane.name}")


def _lane_dividers(s: _Slide, lay: Layout | CompareLayout, right: float) -> None:
    """The layout's lines between the swimlanes (:func:`~.onepager.lane_dividers`), to the slide's
    ``right`` edge of the swimlanes."""
    for at, y in lay.dividers:
        name = f"Lane divider: {lay.lanes[at].name}"
        s.hline(lay.lane_col_x0, right, y, LANE_DIVIDER, 0.6, name=name)


#: How far a program sets a letter from where the font's widths put it, of its way from the end the
#: line is aligned to. LibreOffice rounds the type size and each width: measured over 117 sizes from
#: 5 to 14 pt and ten texts, this holds every letter within a tenth of a point. UNVERIFIED for
#: PowerPoint.
_DRIFT = 0.015


def _calibri_places(
    line: Sequence[Bit], pt: float, x: float, w: float, align: str
) -> Places | None:
    """Where the ink of each letter of ``line`` stands in Calibri Bold, from ``x`` on, or (``align``
    ``r``) up to ``x + w``: the tightest its program may set it, kerned, and the widest, not kerned,
    each with :data:`_DRIFT`; nobody knows here which program opens the slide, nor which of the two
    it does (:func:`~.onepager_metrics.calibri_bold_edges`)."""
    ends = [0.0, 0.0]
    runs: list[list[list[Run]]] = []
    for bit in line:
        edges = om.calibri_bold_edges(bit.text)
        if edges is None:
            return None
        sizes = [(bit.size or pt) * k for k in (1 - _DRIFT, 1 + _DRIFT)]
        run: list[list[Run]] = []
        for ch, at, after in zip(bit.text, edges, edges[1:], strict=False):
            left, right_air = om.side_air(ch, om.CALIBRI_BOLD)
            wide = after[1] - at[1]  # the letter's own advance: the plain edges hold no kerning
            run.append(
                [
                    (end + (a + left) * size, end + (a + wide - right_air) * size)
                    for end, a, size in zip(ends, at, sizes, strict=True)
                ]
            )
        runs.append(run)
        ends = [end + a * size for end, a, size in zip(ends, edges[-1], sizes, strict=True)]
    starts = [x + w - end if align == "r" else x for end in ends]
    return [
        [[(s + a, s + b) for s, (a, b) in zip(starts, spots, strict=True)] for spots in run]
        for run in runs
    ]


def _label(
    s: _Slide,
    lay: Layout | CompareLayout,
    p: Placed | PlacedCompare,
    runs: Sequence[tuple[str, str]],
    hue: str,
) -> None:
    """An item's label (:func:`label_block`, :func:`label_bits`) — bold inside its bar of ``hue``,
    in that bar's inside ink (:func:`inside_ink`: white, or on a slide with the dates at the bar
    its contrast ink) and, over the bar's finished part, letter by letter (:func:`over_finished`);
    glowing outside it — with ``runs`` (``(text, colour)`` each: a risk's impact or a delta, then
    the Compare row's driving-slack run) as bold runs after the LAST line, each after a space —
    the text the layout measured (``" " + " ".join(runs)``)."""
    lines, align, x, y, w, h = label_block(lay, p)
    pt, ink = lay.label_pt, inside_ink(lay, hue) if p.inside else _INK
    paras = label_bits(p, lines, runs, ink, pt)
    if p.inside:
        done = finished_runs(p)
        paras = [
            over_finished(line, _calibri_places(line, pt, x, w, align), done, ink) for line in paras
        ]
    paras = [number_set_apart(line, p.name) for line in paras]
    s.paragraphs(x, y, w, h, paras, pt, align=align, glow=not p.inside, name=f"Label: {p.name}")


def _slack_ink(lay: Layout | CompareLayout, p: Placed | PlacedCompare, hue: str) -> str:
    """The driving-slack run's ink (LODESTAR 2.5, CONTRACT D6): the slide's neutral muted ink —
    never a date-status colour — or, for a label set inside its bar, that bar's inside ink."""
    return inside_ink(lay, hue) if p.inside else _MUTED


def piece_with(pieces: Sequence[Run], run: Run) -> Run:
    """The piece of a split bar that ``run`` lies in: its outline is the one ``run`` is cut from."""
    return next(q for q in pieces if q[0] <= run[0] and run[1] <= q[1])


def _split_bar(
    s: _Slide,
    lay: Layout | CompareLayout,
    p: Placed | PlacedCompare,
    pieces: Sequence[Run],
    bar: Run,
    color: int,
    outline: Mapping[str, Any],
    descr: str,
) -> None:
    """A split bar (LODESTAR 2.9; the module doc), from the layout's runs alone: the dotted line
    over its stops, then the task's one shape, then its finished part and mark."""
    y0, hue, name = p.y - lay.bar_h / 2, LANE_PALETTE[color % len(LANE_PALETTE)], p.name
    if p.dots:
        s.dotted(p.dots, p.y, name=f"Work stopped: {name}")
    if not pieces:
        x0, width = bar[0], bar[1] - bar[0]
        s.shape(x0, y0, width, lay.bar_h, None, name=f"Activity: {name}", descr=descr)
        return
    s.pieces(pieces, y0, lay.bar_h, hue, **outline, name=f"Activity: {name}", descr=descr)

    def cut(run: Run, left: float | None = None) -> list[tuple[float, float]]:
        a, b = piece_with(pieces, run)
        return done_span_points(a, b, y0, lay.bar_h, run[1], left=left)

    rings = [ring for ring in map(cut, p.shaded) if ring]
    if rings:
        s.polygons(rings, DONE_PART, name=f"Done part: {name}")
    last = end_mark(lay, p, _calibri_places)
    mark = cut(last, last[0]) if last else []
    if mark:
        s.polygons([mark], DONE_OPPOSITE, name=f"Done mark: {name}")


def _activity(
    s: _Slide,
    lay: Layout | CompareLayout,
    p: Placed | PlacedCompare,
    bar: Run,
    color: int,
    outline: Mapping[str, Any],
    descr: str,
) -> None:
    """A task's ``bar`` and its finished part: whole, or in its pieces where a stop shows."""
    if p.pieces is not None:
        _split_bar(s, lay, p, p.pieces, bar, color, outline, descr)
        return
    s.shape(
        bar[0],
        p.y - lay.bar_h / 2,
        bar[1] - bar[0],
        lay.bar_h,
        LANE_PALETTE[color % len(LANE_PALETTE)],
        prst="roundRect",
        **outline,
        name=f"Activity: {p.name}",
        descr=descr,
    )
    _finished_part(s, lay, p)


def _finished_part(s: _Slide, lay: Layout | CompareLayout, p: Placed | PlacedCompare) -> None:
    """A bar's FINISHED part (LODESTAR 2.5), painted right over its bar: the SPAN ``Done part:
    <name>`` from the bar's drawn left end to the layout's ``progress_x`` in :data:`DONE_PART`, the
    same in every swimlane, its shape the bar's own rounded outline cut there
    (:func:`done_span_points`), and — where the part stops short of the bar's end and no letter
    is in its way — the MARK ``Done mark: <name>`` (:func:`end_mark`), in :data:`DONE_OPPOSITE`.
    Nothing where the layout carries no ``progress_x`` (LAW 2: never derived here from a percent),
    and nothing for an outline clipped to nothing."""
    px = p.progress_x
    if px is None or p.x0 is None or p.x1 is None:
        return
    y0 = p.y - lay.bar_h / 2
    span = done_span_points(p.x0, p.x1, y0, lay.bar_h, px)
    if span:
        name = f"Done part: {p.name}"
        s.freeform(span, line=None, line_pt=0, fill=DONE_PART, closed=True, name=name)
    last = end_mark(lay, p, _calibri_places)
    if last is not None:
        mark = done_span_points(p.x0, p.x1, y0, lay.bar_h, px, left=last[0])
        if mark:
            name = f"Done mark: {p.name}"
            s.freeform(mark, line=None, line_pt=0, fill=DONE_OPPOSITE, closed=True, name=name)


#: The legend's keys that are letters, each with its constant name (no task's name), by the entry's
#: kind: the slack run's own two and, since LODESTAR 2.10, the bare ``%`` of the % complete.
LETTER_KEYS: dict[str, tuple[str, str]] = {
    "slack": ("DS", "Legend: driving slack"),
    "percent": (PERCENT_KEY, "Legend: % complete"),
}


def letter_key(kind: str, pt: float) -> tuple[Bit, str]:
    """A letter key at the legend's ``pt``, and its shape's name: the neutral ink's bold letters,
    or the % complete's own tag (:func:`number_bit`)."""
    text, name = LETTER_KEYS[kind]
    return number_bit(text, pt) if kind == "percent" else Bit(text, _MUTED, True), name


#: The legend's split bar (LODESTAR 2.9): each of the two pieces' width in the 10-pt cell.
SPLIT_GLYPH_W, _SPLIT_GLYPH_NAME = 2.8, "Legend: work stopped"


def _progress_legend(s: _Slide, x: float, cy: float, label: str) -> None:
    """The legend's ``progress`` glyph: the activity box 10 x 5 in the first lane hue with its
    left 6 pt as a finished part — both named for the entry's words."""
    s.shape(x, cy - 2.5, 10, 5, LANE_PALETTE[0], prst="roundRect", name=f"Legend: {label}")
    s.freeform(
        done_span_points(x, x + 10, cy - 2.5, 5, x + 6),
        line=None,
        line_pt=0,
        fill=DONE_PART,
        closed=True,
        name=f"Legend: {label}",
    )


def _split_legend(s: _Slide, x: float, cy: float) -> None:
    """The legend's ``split`` glyph: the ends of two pieces and the dotted line between them."""
    s.dotted([(x + SPLIT_GLYPH_W, x + 10 - SPLIT_GLYPH_W)], cy, name=_SPLIT_GLYPH_NAME)
    for at in (x, x + 10 - SPLIT_GLYPH_W):
        s.shape(at, cy - 2.5, SPLIT_GLYPH_W, 5, _SYMBOL, prst="roundRect", name=_SPLIT_GLYPH_NAME)


def _dates(s: _Slide, lay: Layout | CompareLayout, p: Placed | PlacedCompare, hue: str) -> None:
    """A bar's two date runs, each in its cell (:func:`date_run_blocks`): beside the bar in the
    label ink, glowing like a label outside its bar; inside it bold, in the bar's contrast ink
    (:func:`inside_ink`, flags G9 and G19) and, over its finished part, letter by letter
    (:func:`over_finished`), like a label inside its bar."""
    for which, text, align, x, y, w, h, inside in date_run_blocks(lay, p):
        ink = inside_ink(lay, hue) if inside else _INK
        line = [Bit(text, ink, inside)]
        if inside:
            places = _calibri_places(line, lay.label_pt, x, w, align)
            line = over_finished(line, places, finished_runs(p), ink)
        name = f"{which}: {p.name}"
        s.text_runs(x, y, w, h, line, lay.label_pt, align=align, glow=not inside, name=name)


def _today(s: _Slide, lay: Layout | CompareLayout) -> None:
    """The data-date line — broken where the layout says it would cross a label, the pieces
    grouped as ONE object named ``Data date`` — and its caption."""
    if lay.today_x is None:
        return
    spans = today_segments(lay)
    start = len(s.parts)
    for a, b in spans:
        s.vline(lay.today_x, a, b, _TODAY, 1.5, name="Data date")
    if len(spans) > 1:
        s.group(start, "Data date")
    x, y, w, h, align = caption_box(lay)
    s.text(x, y, w, h, [lay.today_label], 6, _TODAY, bold=True, align=align, name="Data date label")


def _footer(
    s: _Slide, lay: Layout | CompareLayout, source: str, read_me: str, right: float
) -> None:
    """The source line, fitted beside the read-me (:func:`fit_footer`), and the read-me."""
    (lines, pt, x, y, w, h), (rx, ry, rw, rh) = footer_boxes(lay, source, read_me, right)
    s.text(x, y, w, h, lines, pt, _MUTED, name="Source")
    s.text(rx, ry, rw, rh, [read_me], FOOT_PT, _MUTED, align="r", name="Read-me")


def render_onepager_pptx(
    layout: Layout,
    *,
    marking: str,
    source: str,
    product: str = PRODUCT,
    payload: bytes | None = None,
    settings: Mapping[str, object] | None = None,
    facts: Mapping[str, Mapping[str, str]] | None = None,
) -> bytes:
    """The layout as one 16:9 slide of native shapes. ``marking`` is the session's CUI banner
    text (top and bottom strips); ``source`` is the provenance footer. ``payload`` and
    ``settings`` (ADR-0544) make the deck a carrier of the session — see the module doc; both
    ``None`` writes the deck exactly as before. ``facts`` (LODESTAR 2.5) are a schedule's items'
    ``shape`` and ``percent`` by Unique ID, written into their shapes' alt text as handed (the
    module doc); ``None`` writes every byte as before."""
    return _package(
        _timeline_slide(
            layout,
            marking=marking,
            source=source,
            settings=settings,
            carrying=settings is not None,
            facts=facts,
        ),
        product,
        payload,
        left_off_text(layout),
    )


def _marking_strips(s: _Slide, w: float, h: float, marking: str) -> None:
    """The two CUI marking strips, top and bottom, across a ``w`` x ``h`` slide (Law 1): the
    session's marking at :data:`MARKING_PT`, bold, centred, in :data:`_CUI`."""
    for name, y in (("top", MARKING_TOP_Y), ("bottom", h - MARKING_BOTTOM_UP)):
        s.text(
            0,
            y,
            w,
            MARKING_BOX_H,
            [marking],
            MARKING_PT,
            _CUI,
            bold=True,
            align="ctr",
            name=f"CUI marking ({name})",
        )


def _timeline_slide(
    lay: Layout,
    *,
    marking: str,
    source: str,
    settings: Mapping[str, object] | None,
    carrying: bool,
    facts: Mapping[str, Mapping[str, str]] | None,
    lanes: Mapping[int, str] | None = None,
) -> _Slide:
    """One Timeline slide's shapes — :func:`render_onepager_pptx`'s painting, moved here whole so
    a deck paints each of its pages with it (LODESTAR 2.5, stage P). ``settings`` is written on
    the Title (a deck's FIRST slide only); ``carrying`` writes every item's alt text (each slide
    of a deck that carries a record); ``lanes`` names an item's swimlane in that alt text by its
    deck index — the BARE name (:func:`bare_lane_names`) — and ``None`` by its drawn name."""
    s = _Slide()
    _marking_strips(s, lay.w, lay.h, marking)
    _header(s, lay, lay.x1, settings)
    timeline_rows(s, lay)
    s.hline(lay.lane_col_x0, lay.x1, lay.mon_y1, _LINE, 0.7, name="Header line")
    col_w = lay.lane_col_x1 - lay.lane_col_x0
    for lane in lay.lanes:
        hue = LANE_PALETTE[lane.color % len(LANE_PALETTE)]
        h = lane.y1 - lane.y0
        s.shape(
            lay.lane_col_x0,
            lane.y0,
            lay.x1 - lay.lane_col_x0,
            h,
            lane_fill(lane, BAND_TINT),
            name=f"Lane: {lane.name}",
        )
        s.shape(
            lay.lane_col_x0,
            lane.y0,
            col_w,
            h,
            lane_fill(lane, NAME_TINT),
            name=f"Lane label: {lane.name}",
        )
        s.shape(lay.lane_col_x0, lane.y0, 3, h, hue, name="Lane edge")
        _lane_name(s, lay, lane)
    _lane_dividers(s, lay, lay.x1)
    _link_shafts(s, lay.links)  # under every item (ADR-0543)
    risks_drawn = False
    for p in lay.items:
        hue = LANE_PALETTE[lay.lanes[p.lane].color % len(LANE_PALETTE)]
        descr = _item_descr(
            carrying,
            lane=_alt_lane(lay, p.lane, lanes),
            name=p.name,
            start=p.start,
            finish=p.finish,
            # the check the layout drew, where the slide carries completion — a status column
            # or a schedule's percent; ``None`` says the list has none — not "not complete" (the
            # parser's own distinction); a risk has no such column
            complete=record_complete(p.done, p.kind, lay.status_label, lay.legend),
            key=p.key,
            # an item ADDED BY HAND says so (LODESTAR 2.8, item 8) whatever the mark — only it:
            # every other shape's alt text is what it was. Its kind is ``manual``, never
            # ``item``: a reader that rebuilds a list from a deck's ITEM shapes — LODESTAR 2.7's
            # included — never turns it into a row of the list (measured on the released 2.7.0)
            kind="manual" if p.manual else p.kind,
            prob=p.prob,
            impact=p.impact,
            **_ids(uid=p.uid, **_handed(facts, p.uid, p.kind)),
            **({"manual": True} if p.manual else {}),
        )
        if p.kind == "risk":
            risks_drawn = True
            ms = p.ms or lay.ms
            _risk_glyph(s, p.x0, p.y, ms, p.prob, name=f"Risk: {p.name}", descr=descr)
        elif p.milestone:
            ms = p.ms or lay.ms  # its own size at the chart's edge (ADR-0540 review F1)
            s.shape(
                p.x0 - ms / 2,
                p.y - ms / 2,
                ms,
                ms,
                hue,
                prst="diamond",
                **hand_line(p),
                name=f"Milestone: {p.name}",
                descr=descr,
            )
        else:
            _activity(s, lay, p, (p.x0, p.x1), lay.lanes[p.lane].color, hand_line(p), descr)
        if p.done and p.done_x is not None:
            _done_badge(s, p.done_x, p.y, p.done_r, name=p.name)
        # a risk's impact follows its label in the probability's colour — the Compare slide's
        # delta run, in the Timeline's own ink (a risk is never inside a bar)
        impact = p.kind == "risk" and p.impact
        _label(s, lay, p, [(p.impact, _risk_color(p.prob))] if impact else [], hue)
        _dates(s, lay, p, hue)
    _link_heads(s, lay.links)  # over every item, under the data-date line (ADR-0543)
    _today(s, lay)
    s.hline(lay.lane_col_x0, lay.x1, lay.legend_y0, _LINE, 0.7, name="Legend line")
    lp = lay.legend_pt
    for e in lay.legend:
        cy = e.y - 2.5
        if e.kind == "activity":
            s.shape(e.x, cy - 2.5, 10, 5, _SYMBOL, prst="roundRect", name="Legend: activity")
        elif e.kind == "milestone":
            s.shape(e.x + 1.5, cy - 3.5, 7, 7, _SYMBOL, prst="diamond", name="Legend: milestone")
        elif e.kind == "manual":  # added by hand (LODESTAR 2.8, item 8): the bar, dashed outline
            s.shape(
                e.x, cy - 2.5, 10, 5, _SYMBOL, prst="roundRect", **_HAND_LINE, name="Legend: hand"
            )
        elif e.kind == "done":
            s.shape(e.x + 2, cy - 3, 6, 6, _DONE, prst="ellipse", name="Legend: complete")
            vx, vy = e.x + 4.64, cy + 1.26
            s.segment(e.x + 3.5, cy + 0.06, vx, vy, _WHITE, 0.6, name="Done tick: legend")
            s.segment(vx, vy, e.x + 6.65, cy - 1.2, _WHITE, 0.6, name="Done tick: legend")
        elif e.kind == "today":
            s.vline(e.x + 5, cy - 4, cy + 4, _TODAY, 1.5, name="Legend: data date")
        elif e.kind == "link":
            s.freeform(
                [(e.x, cy), (e.x + 7.4, cy)], line=_SHAFT, line_pt=LINK_W, name="Legend: link"
            )
            s.freeform(
                [(e.x + 10, cy), (e.x + 7.4, cy - 1.3), (e.x + 7.4, cy + 1.3)],
                line=None,
                line_pt=0,
                fill=_LINK,
                closed=True,
                name="Legend: link head",
            )
        elif e.kind.startswith("risk-"):
            _risk_legend(s, e.kind, e.x, cy)
        elif e.kind == "progress":
            _progress_legend(s, e.x, cy, e.label)
        elif e.kind == "split":
            _split_legend(s, e.x, cy)
        elif e.kind in LETTER_KEYS:
            key, name = letter_key(e.kind, lp)
            s.text_runs(e.x, cy - 3.5, 10, 7, [key], lp, align="ctr", name=name)
        else:
            hue = LANE_PALETTE[e.color % len(LANE_PALETTE)]
            s.shape(e.x, cy - 3, 10, 6, hue, prst="roundRect", name=f"Legend: {e.label}")
        s.text(*legend_text_box(e, lp), [e.label], lp, _INK, name=f"Legend text: {e.label}")
    _footer(s, lay, source, timeline_read_me(risks_drawn, lay.tiers), lay.x1)
    return s


# ── the One-Pager COMPARE slide (ADR-0465) ────────────────────────────────────────────────────

#: Print colours for the delta encoding — a slip, a pull-in, a NEW tag, a REMOVED tag, a
#: DUPLICATE-NAME tag. The browser paints the same roles through --bad / --ok / --accent /
#: --muted / --warn.
_SLIP, _PULL, _NEW, _REMOVED, _DUP = "B3261E", "1E7B34", "1F6FEB", "6B7280", "B8860B"
_BADGE_INK = "FFFFFF"


def _tag_color(badge: str) -> str:
    return {"NEW": _NEW, "REMOVED": _REMOVED}.get(badge, _DUP)


#: Column D's check (ADR-0524): the page's ``--muted`` ("completed work", DESIGN-SYSTEM §1) in the
#: slide's print palette, with a white check — the SAME points ``onepager_compare.js`` draws.
_DONE = _MUTED


def _done_badge(s: _Slide, cx: float, cy: float, r: float, *, name: str) -> None:
    """A disc of radius ``r`` at ``(cx, cy)`` with a white check: a short stroke down to the
    vertex, a long one up to the right — the second is the rising, flipped one."""
    s.shape(cx - r, cy - r, 2 * r, 2 * r, _DONE, prst="ellipse", name=f"Done: {name}")
    w = max(0.35, r * 0.32)
    vx, vy = cx - 0.12 * r, cy + 0.42 * r
    s.segment(cx - 0.5 * r, cy + 0.02 * r, vx, vy, _WHITE, w, name=f"Done tick: {name}")
    s.segment(vx, vy, cx + 0.55 * r, cy - 0.4 * r, _WHITE, w, name=f"Done tick: {name}")


def render_onepager_compare_pptx(
    layout: CompareLayout,
    *,
    marking: str,
    source: str,
    product: str = PRODUCT,
    payload: bytes | None = None,
    settings: Mapping[str, object] | None = None,
    facts: Mapping[tuple[str, str], Mapping[str, str]] | None = None,
) -> bytes:
    """The compare layout as one 16:9 slide of native shapes: the ADR-0446 slide with the PRIOR
    position as a dashed ghost, the CURRENT one solid, an arrow per moved finish carrying its
    calendar-day delta, NEW / REMOVED / DUPLICATE NAME tags, and the per-swimlane summary
    column. Same geometry as the page (one layout unit = one point = 12,700 EMU). ``payload``
    and ``settings`` as on :func:`render_onepager_pptx`; here every item record also carries
    its ``side`` (``prior`` on a ghost, ``current`` on a solid shape) and its ``status``.
    ``facts`` (LODESTAR 2.5) are keyed by ``(side, Unique ID)``: a ghost's record takes its
    ``("prior", uid)`` entry, a solid shape's its ``("current", uid)`` one; ``None`` writes every
    byte as before."""
    return _package(
        _compare_slide(
            layout,
            marking=marking,
            source=source,
            settings=settings,
            carrying=settings is not None,
            facts=facts,
        ),
        product,
        payload,
        left_off_text(layout),
    )


def _compare_slide(
    lay: CompareLayout,
    *,
    marking: str,
    source: str,
    settings: Mapping[str, object] | None,
    carrying: bool,
    facts: Mapping[tuple[str, str], Mapping[str, str]] | None,
    lanes: Mapping[int, str] | None = None,
) -> _Slide:
    """One Compare slide's shapes — :func:`render_onepager_compare_pptx`'s painting, moved here
    whole (as :func:`_timeline_slide`): ``settings`` on the Title of a deck's first slide only,
    ``carrying`` every item's alt text, ``lanes`` the BARE swimlane names by deck index — on the
    ghost's record and the solid shape's alike (``prior_lane`` stays the data it was)."""
    s = _Slide()
    _marking_strips(s, lay.w, lay.h, marking)
    _header(s, lay, lay.summary_x1, settings)
    timeline_rows(s, lay)
    s.hline(lay.lane_col_x0, lay.summary_x1, lay.mon_y1, _LINE, 0.7, name="Header line")
    s.text(
        lay.summary_x0 + 2,
        lay.year_y1,
        lay.summary_x1 - lay.summary_x0 - 2,
        lay.mon_y1 - lay.year_y1,
        ["CHANGE SUMMARY"],
        5.5,
        _MUTED,
        bold=True,
        name="Summary header",
    )
    col_w = lay.lane_col_x1 - lay.lane_col_x0
    for lane in lay.lanes:
        hue = LANE_PALETTE[lane.color % len(LANE_PALETTE)]
        h = lane.y1 - lane.y0
        s.shape(
            lay.lane_col_x0,
            lane.y0,
            lay.x1 - lay.lane_col_x0,
            h,
            lane_fill(lane, BAND_TINT),
            name=f"Lane: {lane.name}",
        )
        s.shape(
            lay.lane_col_x0,
            lane.y0,
            col_w,
            h,
            lane_fill(lane, NAME_TINT),
            name=f"Lane label: {lane.name}",
        )
        s.shape(lay.lane_col_x0, lane.y0, 3, h, hue, name="Lane edge")
        _lane_name(s, lay, lane)
    _lane_dividers(s, lay, lay.summary_x1)
    for box in lay.summaries:
        s.shape(
            box.x0,
            box.y0,
            box.x1 - box.x0,
            box.y1 - box.y0,
            lane_fill(lay.lanes[box.lane], 0.10),
            name=f"Summary: {lay.lanes[box.lane].name}",
        )
        # the strip's cell: 2.5 pt clear of each edge of its box (the page's own squeeze width)
        s.text(
            box.x0 + 2.5,
            box.y0,
            box.x1 - box.x0 - 5,
            box.y1 - box.y0,
            box.lines,
            box.pt,
            _INK,
            name=f"Summary text: {lay.lanes[box.lane].name}",
        )
    _link_shafts(s, lay.links)  # under every item (ADR-0543)
    risks_drawn = False
    for p in lay.items:
        hue = LANE_PALETTE[lay.lanes[p.lane].color % len(LANE_PALETTE)]
        lane_name = _alt_lane(lay, p.lane, lanes)
        # the row's Unique ID and, for a pair matched by it, what the task WAS called and where
        # it sat (ADR-0545) — on both of its shapes' records, so a deck whose record was
        # stripped rebuilds the PRIOR row under its own name and swimlane
        ids = _ids(uid=p.uid, prior_name=p.prior_name, prior_lane=p.prior_lane)
        # a schedule's facts, as the export action hands them: each side's own (LODESTAR 2.5)
        was = _ids(**_handed(facts, ("prior", p.uid), p.kind))
        now = _ids(**_handed(facts, ("current", p.uid), p.kind))
        if p.ghost_x0 is not None and p.ghost_x1 is not None:
            # the PRIOR list's row: its dates; its completion is not on this layout (column
            # D's check is the CURRENT list's), so ``None`` — never a guess
            ghost_descr = _item_descr(
                carrying,
                side="prior",
                status=p.status,
                lane=lane_name,
                name=p.name,
                start=p.prior_start,
                finish=p.prior_finish,
                complete=None,
                key=p.key,
                kind=p.kind,
                prob=p.prob,
                impact=p.impact,
                **ids,
                **was,
            )
            if p.ghost_milestone:
                gms = p.ghost_ms or lay.ms
                s.shape(
                    p.ghost_x0 - gms / 2,
                    p.y - gms / 2,
                    gms,
                    gms,
                    None,
                    prst="diamond",
                    line=hue,
                    line_pt=0.75,
                    dash="dash",
                    name=f"Prior milestone: {p.name}",
                    descr=ghost_descr,
                )
            elif p.ghost_pieces:  # in its own pieces, and nothing over its stops
                s.pieces(
                    p.ghost_pieces,
                    p.y - lay.bar_h / 2,
                    lay.bar_h,
                    None,
                    line=hue,
                    line_pt=0.75,
                    dash="dash",
                    name=f"Prior activity: {p.name}",
                    descr=ghost_descr,
                )
            else:
                outlined = p.ghost_pieces is None  # [] : the window lies inside one of its stops
                s.shape(
                    p.ghost_x0,
                    p.y - lay.bar_h / 2,
                    p.ghost_x1 - p.ghost_x0,
                    lay.bar_h,
                    None,
                    prst="roundRect",
                    line=hue if outlined else None,
                    line_pt=0.75,
                    dash="dash",
                    name=f"Prior activity: {p.name}",
                    descr=ghost_descr,
                )
        if p.arrow_x0 is not None and p.arrow_x1 is not None:
            slip = p.status == "slipped"
            s.arrow(
                p.arrow_x0,
                p.arrow_x1,
                p.arrow_y,
                _SLIP if slip else _PULL,
                0.9,
                name=f"{'Slip' if slip else 'Pull-in'}: {p.name}",
            )
        if p.x0 is not None and p.x1 is not None:
            descr = _item_descr(
                carrying,
                side="current",
                status=p.status,
                lane=lane_name,
                name=p.name,
                start=p.current_start,
                finish=p.current_finish,
                complete=record_complete(p.done, p.kind, lay.status_label, lay.legend),
                key=p.key,
                kind=p.kind,
                prob=p.prob,
                impact=p.impact,
                **ids,
                **now,
            )
            if p.kind == "risk":
                risks_drawn = True
                _risk_glyph(
                    s, p.x0, p.y, p.ms or lay.ms, p.prob, name=f"Risk: {p.name}", descr=descr
                )
            elif p.milestone:
                ms = p.ms or lay.ms
                s.shape(
                    p.x0 - ms / 2,
                    p.y - ms / 2,
                    ms,
                    ms,
                    hue,
                    prst="diamond",
                    line=_WHITE,
                    name=f"Milestone: {p.name}",
                    descr=descr,
                )
            else:
                _activity(s, lay, p, (p.x0, p.x1), lay.lanes[p.lane].color, {"line": _WHITE}, descr)
        if p.done and p.done_x is not None:
            _done_badge(s, p.done_x, p.y, p.done_r, name=p.name)
        # the run after the label: a risk's impact in its probability's colour (the layout
        # carries it in ``impact``; ``delta`` is its older home — the PDF painter reads both the
        # same way), else a delta in the slip / pull-in colour. Since ADR-0545 the layout leaves
        # a compared row's ``delta`` blank: the variance is written in the CHANGE SUMMARY.
        if p.kind == "risk":
            run, run_color = p.impact or p.delta, _risk_color(p.prob)
        else:
            run, run_color = p.delta, {"slipped": _SLIP, "pulled in": _PULL}.get(p.status, _DUP)
        runs = [(run, run_color)] if run else []
        if p.slack:  # the driving-slack run follows (LODESTAR 2.5), in the neutral ink
            runs.append((p.slack, _slack_ink(lay, p, hue)))
        _label(s, lay, p, runs, hue)
        _dates(s, lay, p, hue)
        if p.badge:
            s.shape(
                p.badge_x,
                p.y - lay.label_pt * 0.6,
                p.badge_w,
                lay.label_pt * 1.2,
                _tag_color(p.badge),
                prst="roundRect",
                name=f"Tag: {p.badge} — {p.name}",
            )
            s.text(
                p.badge_x,
                p.y - lay.label_pt * 0.6,
                p.badge_w,
                lay.label_pt * 1.2,
                [p.badge],
                lay.label_pt,
                _BADGE_INK,
                bold=True,
                align="ctr",
                name=f"Tag text: {p.badge} — {p.name}",
            )
    _link_heads(s, lay.links)  # over every item, under the data-date line (ADR-0543)
    _today(s, lay)
    s.hline(lay.lane_col_x0, lay.summary_x1, lay.legend_y0, _LINE, 0.7, name="Legend line")
    lp = lay.legend_pt
    for e in lay.legend:
        cy = e.y - 2.5
        if e.kind == "activity":
            s.shape(e.x, cy - 2.5, 10, 5, _SYMBOL, prst="roundRect", name="Legend: current")
        elif e.kind in ("ghost", "removed"):
            s.shape(
                e.x,
                cy - 2.5,
                10,
                5,
                None,
                prst="roundRect",
                line=_SYMBOL,
                line_pt=0.75,
                dash="dash",
                name=f"Legend: {e.kind}",
            )
        elif e.kind == "slip":
            s.arrow(e.x, e.x + 10, cy, _SLIP, 0.9, name="Legend: slip")
        elif e.kind == "pull":
            s.arrow(e.x + 10, e.x, cy, _PULL, 0.9, name="Legend: pull-in")
        elif e.kind == "new":
            s.shape(e.x, cy - 3, 10, 6, _NEW, prst="roundRect", name="Legend: new")
        elif e.kind == "done":
            s.shape(e.x + 2, cy - 3, 6, 6, _DONE, prst="ellipse", name="Legend: complete")
            vx, vy = e.x + 4.64, cy + 1.26
            s.segment(e.x + 3.5, cy + 0.06, vx, vy, _WHITE, 0.6, name="Done tick: legend")
            s.segment(vx, vy, e.x + 6.65, cy - 1.2, _WHITE, 0.6, name="Done tick: legend")
        elif e.kind == "today":
            s.vline(e.x + 5, cy - 4, cy + 4, _TODAY, 1.5, name="Legend: data date")
        elif e.kind == "link":
            s.freeform(
                [(e.x, cy), (e.x + 7.4, cy)], line=_SHAFT, line_pt=LINK_W, name="Legend: link"
            )
            s.freeform(
                [(e.x + 10, cy), (e.x + 7.4, cy - 1.3), (e.x + 7.4, cy + 1.3)],
                line=None,
                line_pt=0,
                fill=_LINK,
                closed=True,
                name="Legend: link head",
            )
        elif e.kind.startswith("risk-"):
            _risk_legend(s, e.kind, e.x, cy)
        elif e.kind == "progress":
            _progress_legend(s, e.x, cy, e.label)
        elif e.kind == "split":
            _split_legend(s, e.x, cy)
        elif e.kind in LETTER_KEYS:
            key, name = letter_key(e.kind, lp)
            s.text_runs(e.x, cy - 3.5, 10, 7, [key], lp, align="ctr", name=name)
        else:
            hue = LANE_PALETTE[e.color % len(LANE_PALETTE)]
            s.shape(e.x, cy - 3, 10, 6, hue, prst="roundRect", name=f"Legend: {e.label}")
        s.text(*legend_text_box(e, lp), [e.label], lp, _INK, name=f"Legend text: {e.label}")
    _footer(
        s, lay, source, compare_read_me(lay.status_label, risks_drawn, lay.tiers), lay.summary_x1
    )
    return s


# ── the deck: K slides in one package (LODESTAR 2.5, stage P) ───────────────────────────────


def _alt_lane(lay: Layout | CompareLayout, at: int, lanes: Mapping[int, str] | None) -> str:
    """The swimlane an item's alt text names: by deck index from ``lanes`` (the bare name) on a
    deck's slide, else the drawn name (the one-slide renderers, as always)."""
    lane = lay.lanes[at]
    return lane.name if lanes is None else lanes[lane.index]


def bare_lane_names(deck: Deck) -> dict[int, str]:
    """Every swimlane of ``deck`` by its deck index (``Lane.index``), named as its FIRST part is
    drawn — the earliest page that holds it at a position NOT in that page's ``continued`` —
    never by stripping :data:`~schedule_forensics.reports.onepager.CONTINUED` (a real swimlane
    may be named "X (continued)"). What every DATA write of a deck takes (PT-02)."""
    names: dict[int, str] = {}
    for k, page in enumerate(deck.pages):
        later = set(deck.continued[k]) if k < len(deck.continued) else set()
        for at, lane in enumerate(page.lanes):
            if at not in later:
                names.setdefault(lane.index, lane.name)
    return names


def cross_slide_notes(page: Layout | CompareLayout, slides: int) -> list[str]:
    """``page``'s logic-link notes that say an end is drawn on ANOTHER slide of a ``slides``-slide
    deck (:data:`~schedule_forensics.reports.onepager.ON_SLIDE_REASON`) — the speaker notes of
    its slide and the PDF's links annex; ``[]`` on a one-slide deck. A link across two slides is
    named on each, from its own end."""
    reasons = tuple(f"” {ON_SLIDE_REASON.format(m=m)}." for m in range(1, slides + 1))
    return [n for n in page.link_notes if slides >= 2 and n.endswith(reasons)]


def render_onepager_deck_pptx(
    deck: Deck,
    *,
    marking: str,
    source: str,
    product: str = PRODUCT,
    payload: bytes | None = None,
    settings: Mapping[str, object] | None = None,
    facts: Mapping[str, Mapping[str, str]] | None = None,
) -> bytes:
    """``deck``'s pages as ONE package of K slides (K = ``len(deck.pages)``), each painted as
    :func:`render_onepager_pptx` paints one, with the marking strips and the source line on every
    slide. ``settings`` go on slide 1's Title only; with them every slide's items carry their alt
    text (bare swimlane names). A slide's notes are its links to another slide; nothing else. A
    one-page deck is :func:`render_onepager_pptx`'s bytes on that page."""
    lanes = bare_lane_names(deck)
    count = len(deck.pages)
    slides = [
        _timeline_slide(
            page,
            marking=marking,
            source=source,
            settings=settings if k == 0 else None,
            carrying=settings is not None,
            facts=facts,
            lanes=lanes,
        )
        for k, page in enumerate(deck.pages)
    ]
    notes = [cross_slide_notes(page, count) for page in deck.pages]
    return _package_deck(slides, product, payload, notes)


def render_onepager_compare_deck_pptx(
    deck: Deck,
    *,
    marking: str,
    source: str,
    product: str = PRODUCT,
    payload: bytes | None = None,
    settings: Mapping[str, object] | None = None,
    facts: Mapping[tuple[str, str], Mapping[str, str]] | None = None,
) -> bytes:
    """A Compare ``deck`` as one package of K slides — :func:`render_onepager_deck_pptx` with
    each page painted as :func:`render_onepager_compare_pptx` paints one."""
    lanes = bare_lane_names(deck)
    count = len(deck.pages)
    slides = [
        _compare_slide(
            page,
            marking=marking,
            source=source,
            settings=settings if k == 0 else None,
            carrying=settings is not None,
            facts=facts,
            lanes=lanes,
        )
        for k, page in enumerate(deck.pages)
    ]
    notes = [cross_slide_notes(page, count) for page in deck.pages]
    return _package_deck(slides, product, payload, notes)
