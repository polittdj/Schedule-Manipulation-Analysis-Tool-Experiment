"""Minimal, dependency-free PDF writer — the One-Pager as ONE page of vector ink (ADR-0544).

The third carrier beside the PowerPoint and Excel exports: a single 960 x 540 pt page (the slide's
own point grid — one layout unit = one PDF user-space unit, with y running UP, so every slide
``y`` lands at ``540 - y``) painted in the SAME order and the SAME colours as
:mod:`schedule_forensics.reports.pptx` paints the slide, so the page, the deck and the PDF are
three views of one :class:`~schedule_forensics.reports.onepager.Layout`. The geometry is NOT
computed here: a bar is a rounded rectangle at the layout's ``x0..x1``, a milestone the layout's
diamond, a risk (ADR-0544) an UPWARD triangle in its probability colour, a logic link the
layout's own polyline and head — nothing is placed, measured or nudged in this module except
the text squeeze below.

**Text.** The page sets its labels in the base-14 faces every PDF reader carries (Helvetica,
Helvetica-Bold, Symbol) — no font is embedded, so the file is small and carries nothing but the
slide. Those faces have no Unicode, so a label is ENCODED: WinAnsi for every Latin-1 letter and
the typographic marks the layouts use (the middle dot, the en and em dashes, the ellipsis,
the curly quotes, plus-minus), Symbol for the two arrows and the real minus (U+2192, U+2190,
U+2212), and ``?`` for anything else —
never a crash, never a dropped glyph (:func:`encode_runs`). The Adobe Core 14 AFM advance
widths of both Helvetica faces (and the three Symbol glyphs) are typed in below, so a centred or
right-aligned run lands where the layout says, and a run that measures WIDER than the width the
layout reserved for it (a label's ``label_w``, a summary box, a tag) is squeezed horizontally
(``Tz``) to that width — the PDF twin of the page's ``textLength`` fit — so no text ever paints
outside its box (the Change Summary defect the operator reported, 2026-10-01). Since ADR-0545
the squeeze is a BACKSTOP only: the layout sizes every cell for these faces, the boxes here are
those cells exactly, and a test asserts that no slide of the seeded population needs one.

**The page's space (ADR-0545).** The title and the subtitle are set as the layout fitted them
(size and lines), a swimlane name takes the lines it needs, a label the layout put on rows of
its own is painted line by line, the data-date line is broken where it would cross a label
(``today_gaps``), and the footer's source line is fitted beside the read-me. Rows the slide
could not hold (``left_off``) are named on a page of their own AFTER the slide — the PDF's
counterpart of the deck's speaker notes, text any reader shows, prints and searches — and so
is the legend's having given up its swimlane colour chips to make room (``legend_note``); only
then does the file have a second page. A DECK (LODESTAR 2.5, stage P:
:func:`render_onepager_deck_pdf`) is one page per slide, each with the marking strips and the
source line, nothing left off; after them, only when a logic link joins two slides, the page(s)
naming each such link (:data:`LINKS_ANNEX_HEAD`), marked and sourced like a slide.

**Dates at the bar (LODESTAR 2.4).** A bar whose start and finish dates the layout draws as
runs of their own (:data:`~schedule_forensics.reports.onepager.DATE_RUNS`) has each run painted
in the cell the deck gives it (:func:`~schedule_forensics.reports.pptx.date_run_blocks`) under
the mark ``% Start date: …`` / ``% Finish date: …``: beside the bar in the label ink with the
label's halo, inside it in Helvetica-Bold in the bar's contrast ink — as is a name set inside its
bar (:func:`~schedule_forensics.reports.pptx.inside_ink`, flags G9, G19 and G20: the best of the
label ink, white and black, on a slide whose layout draws the dates at the bar) — the deck's inks
exactly.

**The % complete (LODESTAR 2.10).** The deck's one look: the finished part, its mark, left out where
a letter would stand on it or melt into it (:func:`~schedule_forensics.reports.pptx.end_mark`), and
the inks of a text that runs over it (:func:`~schedule_forensics.reports.pptx.over_finished`), both
asked with Helvetica-Bold's own widths, and the number as a tag, over a small rounded ground drawn
here.

**Payload.** With ``payload`` (the LODESTAR session JSON, opaque bytes owned by
``reports/session_payload.py``) the PDF carries it as a standard EmbeddedFile named
:data:`ATTACHMENT_NAME` in the catalog's ``/EmbeddedFiles`` name tree — what ``pdfdetach`` lists
and any reader's attachment pane shows — so the export re-imports into the studio with its logic
and risks intact (:mod:`schedule_forensics.reports.pdf_read`). Std-lib only (``zlib``), the
bytes DETERMINISTIC for the same inputs: no clock is read — ``CreationDate`` is written only
from the ``made`` argument — and the cross-reference table is checked before the bytes leave
(:func:`schedule_forensics.reports.pdf_read.check_xref`). Like the deck, the page carries the
session's CUI marking top and bottom (Law 1).
"""

from __future__ import annotations

import datetime as dt
import zlib
from collections.abc import Mapping, Sequence
from itertools import accumulate, pairwise
from typing import Any

from schedule_forensics.reports import onepager_metrics as om
from schedule_forensics.reports.onepager import Deck, Layout, Placed, wrap_lines
from schedule_forensics.reports.onepager_compare import CompareLayout, PlacedCompare
from schedule_forensics.reports.onepager_links import LINK_W, PlacedLink
from schedule_forensics.reports.onepager_splits import Run
from schedule_forensics.reports.pdf_read import check_xref
from schedule_forensics.reports.pptx import (
    _CUI,
    _DONE,
    _DUP,
    _HAND_LINE,
    _INK,
    _LINE,
    _LINK,
    _MUTED,
    _NEW,
    _PULL,
    _REMOVED,
    _ROUND_F,
    _SHAFT,
    _SLIP,
    _SYMBOL,
    _TODAY,
    _WHITE,
    BAND_TINT,
    DONE_OPPOSITE,
    DONE_PART,
    FOOT_PT,
    LANE_DIVIDER,
    LANE_PALETTE,
    LETTER_KEYS,
    MARKING_BOTTOM_UP,
    MARKING_BOX_H,
    MARKING_PT,
    MARKING_TOP_Y,
    NAME_TINT,
    PRODUCT,
    RISK_COLORS,
    SPLIT_GLYPH_W,
    STOP_W,
    Bit,
    Places,
    Text,
    caption_box,
    compare_read_me,
    cross_slide_notes,
    date_run_blocks,
    end_mark,
    finished_runs,
    footer_boxes,
    hand_line,
    header_blocks,
    inside_ink,
    label_bits,
    label_block,
    lane_fill,
    lane_name_box,
    left_off_text,
    legend_text_box,
    letter_key,
    over_finished,
    piece_with,
    timeline_read_me,
    timeline_rows,
    today_segments,
)

#: The page: the slide's own 960 x 540 pt frame (16:9 at 72 dpi — the layouts' unit).
PAGE_W, PAGE_H = 960.0, 540.0
#: The attachment's name in the ``/EmbeddedFiles`` tree and in a reader's attachment pane.
ATTACHMENT_NAME = "lodestar-session.json"
#: What the attachment pane says the file is.
ATTACHMENT_DESC = "LODESTAR session (lists, logic links, risks) - re-import to rebuild this slide"
#: The risk probability palette on white (ADR-0544): high / medium / low / unknown — the deck
#: writer's own ``RISK_COLORS``, one table for both carriers (the page's ``is-risk-*`` tokens
#: are their screen twins).
RISK_PALETTE = RISK_COLORS
#: A badge's text is the slide's white (the deck's ``_BADGE_INK``).
_BADGE_INK = _WHITE
#: A text's baseline sits this fraction of its size below the centre of its box: Helvetica's cap
#: height is 0.718 em, so caps centred on the box's middle put the baseline 0.36 em under it
#: (the deck's ``anchor="ctr"`` centres the line box; this centres the caps — a hair lower).
_BASELINE_F = 0.36
#: Line pitch of a multi-line block (a wrapped swimlane name, a summary strip), in ems — the
#: deck's single-spaced paragraph pitch.
_LINE_PITCH = 1.2
#: The halo under a label outside its bar and under a link's type tag: a white stroke of this
#: width BEHIND the glyphs (the deck's 1.5-pt glow, the page's ``paint-order: stroke``).
_HALO_W = 1.2
#: The % complete's ground (LODESTAR 2.10): how far it reaches beyond the number on each side, in
#: em of the text the number stands in (a blank there is 0.278 em, so it never touches a letter);
#: its height, and how far its top stands above the baseline, in em of the number's own size.
#: ``lodestar_slide.js`` draws the same box.
NUMBER_PAD, NUMBER_H, NUMBER_UP = 0.1, 1.0, 0.85
#: DrawingML's ``roundRect`` default corner (16.667 % of the shorter side) is the deck writer's
#: ``_ROUND_F``, imported above: ONE constant for both painters (LODESTAR 2.5).
#: The Bézier arc constant for a quarter circle.
_KAPPA = 0.5522847498
#: Dash patterns in multiples of the line width: ``sysDot`` is a dot and two widths of gap,
#: ``dash`` four on and three off (DrawingML's presets, as LibreOffice renders them), ``stop`` the
#: page's own dots over a stop of a split bar (``.lss-stop``).
_DASHES = {"sysDot": (1.0, 2.0), "dash": (4.0, 3.0), "stop": (1.0, 1.6)}
#: The legend's risk triangle: the page's ``triangle(e.x + 5, cy, 3.6)`` (``lodestar_slide.js``).
_LEGEND_RISK_DX, _LEGEND_RISK_H = 5.0, 3.6
#: The legend's slip / pull-in arrowhead (``onepager_compare.js`` draws it 2.2 pt long).
_LEGEND_ARROW_HEAD = 2.2

# ── the Adobe Core 14 AFM advance widths (WinAnsiEncoding, codes 32..255) ────────────────────
# Each table is 224 entries, one per code point 32..255, in 1/1000 em. Typed from the Adobe
# Core 14 AFM files (Helvetica.afm / Helvetica-Bold.afm) in WinAnsi code order; the five codes
# WinAnsi leaves undefined (0x81 0x8D 0x8F 0x90 0x9D) and 0x7F take the bullet's 350, which the
# encoder never produces (cp1252 has no glyph there, so the character becomes ``?``).
# fmt: off
_HELVETICA: tuple[int, ...] = (
    # 0x20..0x2F   space ! " # $ % & ' ( ) * + , - . /
    278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278,
    # 0x30..0x3F   0-9 : ; < = > ?
    556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556,
    # 0x40..0x4F   @ A-O
    1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778,
    # 0x50..0x5F   P-Z [ \ ] ^ _
    667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556,
    # 0x60..0x6F   ` a-o
    333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556,
    # 0x70..0x7F   p-z { | } ~ DEL
    556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584, 350,
    # 0x80..0x8F   Euro . quotesinglbase florin quotedblbase ellipsis dagger daggerdbl
    #              circumflex perthousand Scaron guilsinglleft OE . Zcaron .
    556, 350, 222, 556, 333, 1000, 556, 556, 333, 1000, 667, 333, 1000, 350, 611, 350,
    # 0x90..0x9F   . quoteleft quoteright quotedblleft quotedblright bullet endash emdash
    #              tilde trademark scaron guilsinglright oe . zcaron Ydieresis
    350, 222, 222, 333, 333, 350, 556, 1000, 333, 1000, 500, 333, 944, 350, 500, 667,
    # 0xA0..0xAF   nbsp exclamdown cent sterling currency yen brokenbar section dieresis
    #              copyright ordfeminine guillemotleft logicalnot shy registered macron
    278, 333, 556, 556, 556, 556, 260, 556, 333, 737, 370, 556, 584, 333, 737, 333,
    # 0xB0..0xBF   degree plusminus twosuperior threesuperior acute mu paragraph
    #              periodcentered cedilla onesuperior ordmasculine guillemotright
    #              onequarter onehalf threequarters questiondown
    400, 584, 333, 333, 333, 556, 537, 278, 333, 333, 365, 556, 834, 834, 834, 611,
    # 0xC0..0xCF   Agrave..Aring AE Ccedilla Egrave..Edieresis Igrave..Idieresis
    667, 667, 667, 667, 667, 667, 1000, 722, 667, 667, 667, 667, 278, 278, 278, 278,
    # 0xD0..0xDF   Eth Ntilde Ograve..Odieresis multiply Oslash Ugrave..Udieresis Yacute
    #              Thorn germandbls
    722, 722, 778, 778, 778, 778, 778, 584, 778, 722, 722, 722, 722, 667, 667, 611,
    # 0xE0..0xEF   agrave..aring ae ccedilla egrave..edieresis igrave..idieresis
    556, 556, 556, 556, 556, 556, 889, 500, 556, 556, 556, 556, 278, 278, 278, 278,
    # 0xF0..0xFF   eth ntilde ograve..odieresis divide oslash ugrave..udieresis yacute
    #              thorn ydieresis
    556, 556, 556, 556, 556, 556, 556, 584, 611, 556, 556, 556, 556, 500, 556, 500,
)
_HELVETICA_BOLD: tuple[int, ...] = (
    # 0x20..0x2F
    278, 333, 474, 556, 556, 889, 722, 238, 333, 333, 389, 584, 278, 333, 278, 278,
    # 0x30..0x3F
    556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 333, 333, 584, 584, 584, 611,
    # 0x40..0x4F
    975, 722, 722, 722, 722, 667, 611, 778, 722, 278, 556, 722, 611, 833, 722, 778,
    # 0x50..0x5F
    667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 333, 278, 333, 584, 556,
    # 0x60..0x6F
    333, 556, 611, 556, 611, 556, 333, 611, 611, 278, 278, 556, 278, 889, 611, 611,
    # 0x70..0x7F
    611, 611, 389, 556, 333, 611, 556, 778, 556, 556, 500, 389, 280, 389, 584, 350,
    # 0x80..0x8F
    556, 350, 278, 556, 500, 1000, 556, 556, 333, 1000, 667, 333, 1000, 350, 611, 350,
    # 0x90..0x9F
    350, 278, 278, 500, 500, 350, 556, 1000, 333, 1000, 556, 333, 944, 350, 500, 667,
    # 0xA0..0xAF
    278, 333, 556, 556, 556, 556, 280, 556, 333, 737, 370, 556, 584, 333, 737, 333,
    # 0xB0..0xBF
    400, 584, 333, 333, 333, 611, 556, 278, 333, 333, 365, 556, 834, 834, 834, 611,
    # 0xC0..0xCF
    722, 722, 722, 722, 722, 722, 1000, 722, 667, 667, 667, 667, 278, 278, 278, 278,
    # 0xD0..0xDF
    722, 722, 778, 778, 778, 778, 778, 584, 778, 722, 722, 722, 722, 667, 667, 611,
    # 0xE0..0xEF
    556, 556, 556, 556, 556, 556, 889, 556, 556, 556, 556, 556, 278, 278, 278, 278,
    # 0xF0..0xFF
    611, 611, 611, 611, 611, 611, 611, 584, 611, 611, 611, 611, 611, 556, 611, 556,
)
# fmt: on
assert len(_HELVETICA) == 224 and len(_HELVETICA_BOLD) == 224  # nosec B101  # table shape
#: The Symbol glyphs a layout uses, by Symbol code: ``arrowright`` ``arrowleft`` ``minus``.
_SYMBOL_CODES = {"\u2192": 0xAE, "\u2190": 0xAC, "\u2212": 0x2D}
_SYMBOL_W = {0xAE: 987, 0xAC: 987, 0x2D: 549}
#: The three page fonts' resource names.
_F_REGULAR, _F_BOLD, _F_SYMBOL = "F1", "F2", "F3"


def encode_runs(text: str, bold: bool) -> list[tuple[str, bytes]]:
    """``text`` as ``(font, bytes)`` pieces: WinAnsi (cp1252 — the same table, byte for byte,
    for every glyph the layouts use) in the Helvetica face asked for, the three Symbol glyphs
    in Symbol, and ``?`` for a character neither face carries. A ``\\r`` / ``\\n`` becomes a
    space — a run is one line."""
    face = _F_BOLD if bold else _F_REGULAR
    out: list[tuple[str, bytes]] = []
    buf = bytearray()
    for ch in text:
        code = _SYMBOL_CODES.get(ch)
        if code is not None:
            if buf:
                out.append((face, bytes(buf)))
                buf = bytearray()
            out.append((_F_SYMBOL, bytes([code])))
            continue
        if ch in "\r\n":
            ch = " "
        buf += ch.encode("cp1252", errors="replace")
    if buf:
        out.append((face, bytes(buf)))
    return out


def text_width(text: str, size: float, bold: bool = False) -> float:
    """The advance of ``text`` at ``size`` pt in Helvetica (``bold``: Helvetica-Bold), the
    Symbol pieces at their own widths — the AFM tables above, exactly."""
    total = 0
    for face, raw in encode_runs(text, bold):
        if face == _F_SYMBOL:
            total += sum(_SYMBOL_W[b] for b in raw)
        else:
            table = _HELVETICA_BOLD if face == _F_BOLD else _HELVETICA
            total += sum(table[b - 32] if b >= 32 else 0 for b in raw)
    return total * size / 1000.0


def _n(v: float) -> str:
    """A number for the content stream: at most three decimals, no trailing zeros, no ``-0``."""
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _rgb(hex6: str) -> str:
    return " ".join(_n(int(hex6[i : i + 2], 16) / 255.0) for i in (0, 2, 4))


def _lit(raw: bytes) -> bytes:
    """A PDF literal string of ``raw``: the three delimiters escaped, every byte outside
    printable ASCII written as an octal escape (so the stream stays 7-bit and diff-able)."""
    out = bytearray(b"(")
    for b in raw:
        if b in (0x28, 0x29, 0x5C):
            out += b"\\" + bytes([b])
        elif 32 <= b < 127:
            out.append(b)
        else:
            out += b"\\%03o" % b
    out += b")"
    return bytes(out)


def _text_string(s: str) -> bytes:
    """A PDF text string for the Info dictionary: ASCII as a literal, anything else as
    UTF-16BE with a byte-order mark in a hex string."""
    if all(32 <= ord(c) < 127 for c in s):
        return _lit(s.encode("ascii"))
    return b"<" + ("﻿" + s).encode("utf-16-be").hex().upper().encode("ascii") + b">"


def _line_starts(
    runs: Sequence[Bit], x: float, w: float, size: float, align: str
) -> tuple[list[float], float]:
    """Where each run of a line begins, then where the line ends, by the AFM widths: ``align`` ``l``
    / ``ctr`` / ``r`` within ``x..x + w``; and the line's width in per cent, under 100 where it
    measures wider than ``w`` and is squeezed to it."""
    ends = [0.0, *accumulate(text_width(r.text, r.size or size, r.bold) for r in runs)]
    natural = ends[-1]
    squeeze = w > 0 and natural > w + 1e-6
    tz, drawn = (w / natural * 100.0, w) if squeeze else (100.0, natural)
    if align == "ctr":
        x = x + (w - drawn) / 2
    elif align == "r":
        x = x + w - drawn
    return [x, *(x + end * tz / 100.0 for end in ends[1:])], tz


def _letter_places(runs: Sequence[Bit], size: float, x: float, w: float, align: str) -> Places:
    """Where the ink of each letter of a line stands, for :func:`~.pptx.over_finished`: one place,
    because the page is set by these widths."""
    starts, tz = _line_starts(runs, x, w, size, align)
    out = []
    for run, a in zip(runs, starts, strict=False):
        em = (run.size or size) * tz / 100.0
        edges = pairwise(accumulate((text_width(ch, em, run.bold) for ch in run.text), initial=a))
        air = [om.side_air(ch, om.HELVETICA_BOLD) for ch in run.text]
        out.append([[(u + p * em, v - q * em)] for (u, v), (p, q) in zip(edges, air, strict=True)])
    return out


class _Page:
    """Accumulates the one page's content stream, in paint order. The method set mirrors the
    deck writer's ``_Slide`` (``shape`` / ``arrow`` / ``segment`` / ``text`` / ``text_runs`` /
    ``vline`` / ``hline`` / ``freeform``) so the two painters read line for line; every call
    takes SLIDE points (y down) and the page flips them. Each shape is preceded by a ``%``
    comment carrying the deck's shape name, so a reader of the raw stream — and the tests —
    can count what was drawn, item by item."""

    def __init__(self) -> None:
        self.ops: list[bytes] = []

    def _mark(self, name: str) -> None:
        self.ops.append(b"% " + name.replace("\r", " ").replace("\n", " ").encode("utf-8"))

    @staticmethod
    def _py(y: float) -> float:
        return PAGE_H - y

    def _paint(
        self, fill: str | None, line: str | None, line_pt: float, dash: str | None
    ) -> tuple[str, str]:
        """The colour / width / dash state and the painting operator for one path."""
        state = []
        if fill:
            state.append(f"{_rgb(fill)} rg")
        if line:
            state.append(f"{_rgb(line)} RG {_n(line_pt)} w")
            if dash:
                on, off = _DASHES[dash]
                state.append(f"[{_n(on * line_pt)} {_n(off * line_pt)}] 0 d")
        op = "B" if fill and line else "f" if fill else "S" if line else "n"
        return " ".join(state), op

    def _path(self, prst: str, x: float, y: float, w: float, h: float) -> str:
        """The preset's outline in page space: ``rect`` / ``roundRect`` / ``diamond`` /
        ``ellipse`` / ``triangle`` (apex UP — a risk's glyph, ADR-0544)."""
        py = self._py
        if prst == "rect":
            return f"{_n(x)} {_n(py(y + h))} {_n(w)} {_n(h)} re"
        if prst == "roundRect":
            r = min(w, h) * _ROUND_F
            k = r * _KAPPA
            x1, y1 = x + w, y + h  # slide space; converted per vertex
            return " ".join(
                [
                    f"{_n(x + r)} {_n(py(y))} m",
                    f"{_n(x1 - r)} {_n(py(y))} l",
                    f"{_n(x1 - r + k)} {_n(py(y))} {_n(x1)} {_n(py(y + r - k))} "
                    f"{_n(x1)} {_n(py(y + r))} c",
                    f"{_n(x1)} {_n(py(y1 - r))} l",
                    f"{_n(x1)} {_n(py(y1 - r + k))} {_n(x1 - r + k)} {_n(py(y1))} "
                    f"{_n(x1 - r)} {_n(py(y1))} c",
                    f"{_n(x + r)} {_n(py(y1))} l",
                    f"{_n(x + r - k)} {_n(py(y1))} {_n(x)} {_n(py(y1 - r + k))} "
                    f"{_n(x)} {_n(py(y1 - r))} c",
                    f"{_n(x)} {_n(py(y + r))} l",
                    f"{_n(x)} {_n(py(y + r - k))} {_n(x + r - k)} {_n(py(y))} "
                    f"{_n(x + r)} {_n(py(y))} c",
                    "h",
                ]
            )
        if prst == "diamond":
            cx, cy = x + w / 2, y + h / 2
            return (
                f"{_n(cx)} {_n(py(y))} m {_n(x + w)} {_n(py(cy))} l "
                f"{_n(cx)} {_n(py(y + h))} l {_n(x)} {_n(py(cy))} l h"
            )
        if prst == "triangle":
            return (
                f"{_n(x + w / 2)} {_n(py(y))} m {_n(x + w)} {_n(py(y + h))} l "
                f"{_n(x)} {_n(py(y + h))} l h"
            )
        if prst == "ellipse":
            rx, ry = w / 2, h / 2
            cx, cy = x + rx, y + ry
            kx, ky = rx * _KAPPA, ry * _KAPPA
            return " ".join(
                [
                    f"{_n(cx + rx)} {_n(py(cy))} m",
                    f"{_n(cx + rx)} {_n(py(cy + ky))} {_n(cx + kx)} {_n(py(cy + ry))} "
                    f"{_n(cx)} {_n(py(cy + ry))} c",
                    f"{_n(cx - kx)} {_n(py(cy + ry))} {_n(cx - rx)} {_n(py(cy + ky))} "
                    f"{_n(cx - rx)} {_n(py(cy))} c",
                    f"{_n(cx - rx)} {_n(py(cy - ky))} {_n(cx - kx)} {_n(py(cy - ry))} "
                    f"{_n(cx)} {_n(py(cy - ry))} c",
                    f"{_n(cx + kx)} {_n(py(cy - ry))} {_n(cx + rx)} {_n(py(cy - ky))} "
                    f"{_n(cx + rx)} {_n(py(cy))} c h",
                ]
            )
        raise ValueError(f"unknown preset {prst!r}")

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
    ) -> None:
        self._mark(name)
        state, op = self._paint(fill, line, line_pt, dash)
        self.ops.append(f"q {state} {self._path(prst, x, y, w, h)} {op} Q".encode("ascii"))

    def clipped(
        self,
        clip: tuple[float, float],
        x: float,
        y: float,
        w: float,
        h: float,
        fill: str | None,
        *,
        prst: str = "roundRect",
        line: str | None = None,
        line_pt: float = 0.5,
        name: str,
    ) -> None:
        """The preset ``prst`` at ``(x, y, w, h)`` painted only between ``clip[0]`` and
        ``clip[1]`` (slide x; the clip runs the shape's height and the stroke's width over it) —
        a bar's FINISHED part and its done mark (LODESTAR 2.5): ``q <clip> re W n <state> <path>
        <op> Q``. A clip of no width (a done point on the bar's left end) paints NOTHING — no
        mark, no operator (LAW 2), as the deck writer paints no empty outline. An empty ``name``
        goes on with the shape before it (the second finished piece of a split bar)."""
        x0, x1 = clip
        if x1 <= x0 or w <= 0 or h <= 0:
            return
        if name:
            self._mark(name)
        state, op = self._paint(fill, line, line_pt, None)
        pad = line_pt if line else 0.0
        box = f"{_n(x0)} {_n(self._py(y + h + pad))} {_n(x1 - x0)} {_n(h + 2 * pad)} re W n"
        self.ops.append(f"q {box} {state} {self._path(prst, x, y, w, h)} {op} Q".encode("ascii"))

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
    ) -> None:
        """Several rounded boxes side by side painted as ONE path, each as wide as its run: a split
        bar's pieces (LODESTAR 2.9), each with a whole bar's corners."""
        self._mark(name)
        state, op = self._paint(fill, line, line_pt, dash)
        path = " ".join(self._path("roundRect", a, y, b - a, h) for a, b in runs)
        self.ops.append(f"q {state} {path} {op} Q".encode("ascii"))

    def dotted(self, runs: Sequence[Run], y: float, *, name: str) -> None:
        """Level dotted lines at height ``y``, one a run, as ONE path: a split bar's stops."""
        self._mark(name)
        state, op = self._paint(None, _MUTED, STOP_W, "stop")
        at = _n(self._py(y))
        path = " ".join(f"{_n(a)} {at} m {_n(b)} {at} l" for a, b in runs)
        self.ops.append(f"q {state} {path} {op} Q".encode("ascii"))

    def arrow(
        self,
        x0: float,
        x1: float,
        y: float,
        color: str,
        width_pt: float,
        *,
        head: float,
        name: str,
    ) -> None:
        """A horizontal line from ``x0`` to ``x1`` with a solid head ``head`` long at ``x1``,
        pointing the way it runs — the page's ``arrow()`` (``onepager_compare.js``); ``head``
        is the layout's own ``arrow_head`` for an item, the legend's 2.2 for a legend entry."""
        self._mark(name)
        d = 1.0 if x1 >= x0 else -1.0
        py = self._py(y)
        bx = x1 - d * head
        self.ops.append(
            (
                f"q {_rgb(color)} RG {_rgb(color)} rg {_n(width_pt)} w "
                f"{_n(x0)} {_n(py)} m {_n(bx)} {_n(py)} l S "
                f"{_n(x1)} {_n(py)} m {_n(bx)} {_n(py + head * 0.5)} l "
                f"{_n(bx)} {_n(py - head * 0.5)} l h f Q"
            ).encode("ascii")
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
        """A straight round-capped stroke — column D's check is two of them (ADR-0524)."""
        self._mark(name)
        self.ops.append(
            (
                f"q {_rgb(color)} RG {_n(width_pt)} w 1 J 1 j "
                f"{_n(x0)} {_n(self._py(y0))} m {_n(x1)} {_n(self._py(y1))} l S Q"
            ).encode("ascii")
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
        self._mark(name)
        state, _op = self._paint(None, color, width_pt, dash)
        self.ops.append(
            (f"q {state} {_n(x)} {_n(self._py(y0))} m {_n(x)} {_n(self._py(y1))} l S Q").encode(
                "ascii"
            )
        )

    def hline(
        self, x0: float, x1: float, y: float, color: str, width_pt: float, *, name: str
    ) -> None:
        self._mark(name)
        py = self._py(y)
        self.ops.append(
            (
                f"q {_rgb(color)} RG {_n(width_pt)} w {_n(x0)} {_n(py)} m {_n(x1)} {_n(py)} l S Q"
            ).encode("ascii")
        )

    def freeform(
        self,
        points: Sequence[tuple[float, float]],
        *,
        line: str | None,
        line_pt: float,
        fill: str | None = None,
        closed: bool = False,
        name: str,
    ) -> None:
        """The layout's own polyline (a link's shaft, open, round-joined) or polygon (its head,
        closed and filled) — the same points the page and the deck draw."""
        if not points:
            return
        self._mark(name)
        state, op = self._paint(fill, line, line_pt, None)
        path = " ".join(
            f"{_n(x)} {_n(self._py(y))} {'m' if i == 0 else 'l'}" for i, (x, y) in enumerate(points)
        )
        if closed:
            path += " h"
        self.ops.append(f"q {state} 1 J 1 j {path} {op} Q".encode("ascii"))

    # ── text ──────────────────────────────────────────────────────────────────────────────

    def _line_ops(
        self, x: float, baseline: float, runs: Sequence[Bit], size: float, w: float, align: str
    ) -> tuple[str, bool, list[str]]:
        """One line of runs as text operators, placed by :func:`_line_starts` — returns the
        operators, whether the line had to be SQUEEZED (``Tz``), and the grounds of its runs that
        have one (the % complete's tag, LODESTAR 2.10), each a small rounded box."""
        starts, tz = _line_starts(runs, x, w, size, align)
        ops = [f"BT {_n(tz)} Tz 1 0 0 1 {_n(starts[0])} {_n(self._py(baseline))} Tm"]
        grounds: list[str] = []
        for run, a, b in zip(runs, starts, starts[1:], strict=False):
            pt = run.size or size
            ops.append(f"{_rgb(run.color)} rg")
            for face, raw in encode_runs(run.text, run.bold):
                ops.append(f"/{face} {_n(pt)} Tf {_lit(raw).decode('ascii')} Tj")
            if run.ground:
                pad, top = NUMBER_PAD * size, baseline - NUMBER_UP * pt
                box = self._path("roundRect", a - pad, top, b - a + 2 * pad, NUMBER_H * pt)
                grounds.append(f"q {_rgb(run.ground)} rg {box} f Q")
        ops.append("ET")
        return " ".join(ops), tz < 100.0, grounds

    def _block(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        lines: Sequence[Sequence[Text]],
        size: float,
        align: str,
        anchor: str,
        glow: bool,
        name: str,
    ) -> None:
        """Lines of runs in the box ``(x, y, w, h)``: ``anchor`` ``ctr`` centres the block
        vertically (the deck's default), ``t`` hangs it from the top. With ``glow`` every line
        is first STROKED in the slide's white (a halo behind the glyphs), then filled. A run's own
        ground lies over the halo and under the text."""
        self._mark(name)
        pitch = size * _LINE_PITCH
        top = (y + h / 2 - len(lines) * pitch / 2) if anchor == "ctr" else y
        out: list[str] = []
        for i, runs in enumerate(lines):
            baseline = top + (i + 0.5) * pitch + size * _BASELINE_F
            bits = [Bit(*run) for run in runs]
            ops, squeezed, grounds = self._line_ops(x, baseline, bits, size, w, align)
            if glow:
                out.append(f"q {_rgb(_WHITE)} RG {_n(_HALO_W)} w 1 j 1 Tr {ops} Q")
            out += grounds
            out.append(f"q {ops} Q" + (" % squeezed" if squeezed else ""))
        self.ops.append("\n".join(out).encode("ascii"))

    def text(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        lines: Sequence[str],
        size_pt: float,
        color: str,
        *,
        bold: bool = False,
        align: str = "l",
        anchor: str = "ctr",
        glow: bool = False,
        name: str,
    ) -> None:
        self._block(
            x, y, w, h, [[(ln, color, bold)] for ln in lines], size_pt, align, anchor, glow, name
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
    ) -> None:
        """One line of several ``(text, colour, bold)`` runs — a label and its calendar-day
        delta or a risk's impact in its own colour, squeezed together as one line."""
        self._block(x, y, w, h, [list(runs)], size_pt, align, anchor, glow, name)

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
    ) -> None:
        """Several lines, each of several runs — the deck writer's ``paragraphs``: a label the
        layout set on rows of its own (ADR-0545), its impact or delta run after the last."""
        self._block(x, y, w, h, [list(runs) for runs in paras], size_pt, align, anchor, glow, name)

    def stream(self) -> bytes:
        return b"\n".join(self.ops) + b"\n"


# ── the document ──────────────────────────────────────────────────────────────────────────


def _obj(num: int, body: bytes) -> bytes:
    return b"%d 0 obj\n" % num + body + b"\nendobj\n"


def _stream_obj(num: int, dictionary: bytes, data: bytes) -> bytes:
    """A Flate-coded stream object; ``dictionary`` is the extra entries (``/Type`` …)."""
    z = zlib.compress(data, 9)
    return _obj(
        num,
        b"<< "
        + dictionary
        + b"/Filter /FlateDecode /Length %d >>\nstream\n" % len(z)
        + z
        + b"\nendstream",
    )


def _document(
    page: _Page,
    *,
    title: str,
    product: str,
    payload: bytes | None,
    made: dt.date | None,
    annex: Sequence[_Page] = (),
) -> bytes:
    """Assemble the file: catalog, pages, the slide's page, its content, the three fonts, the
    Info dictionary and — with ``payload`` — the Filespec and EmbeddedFile pair the catalog's
    ``/EmbeddedFiles`` name tree points at. Objects are numbered in this fixed order, the xref
    offsets are measured as the bytes are laid down, and the finished table is re-read by the
    reader's own check before the bytes are returned. ``annex`` (ADR-0545: the rows a slide
    left off) are pages AFTER the slide, each a page object and its content numbered after
    everything else — so a file without one is, byte for byte, the one-page file it always
    was."""
    name = ATTACHMENT_NAME.encode("ascii")
    names = (
        b" /Names << /EmbeddedFiles << /Names [" + _lit(name) + b" 9 0 R] >> >>"
        if payload is not None
        else b""
    )
    info = b"<< /Title " + _text_string(title) + b" /Producer " + _text_string(product)
    info += b" /Creator " + _text_string(product)
    if made is not None:
        info += b" /CreationDate (D:%04d%02d%02d000000Z)" % (made.year, made.month, made.day)
    info += b" >>"
    first_annex = 11 if payload is not None else 9
    kids = b"".join(b" %d 0 R" % (first_annex + 2 * i) for i in range(len(annex)))
    page_dict = (
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] /Contents %d 0 R "
        b"/Resources << /Font << /F1 5 0 R /F2 6 0 R /F3 7 0 R >> >> >>"
    )
    objs: list[bytes] = [
        _obj(1, b"<< /Type /Catalog /Pages 2 0 R" + names + b" >>"),
        _obj(2, b"<< /Type /Pages /Kids [3 0 R" + kids + b"] /Count %d >>" % (1 + len(annex))),
        _obj(3, page_dict % (int(PAGE_W), int(PAGE_H), 4)),
        _stream_obj(4, b"", page.stream()),
        _obj(
            5,
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        ),
        _obj(
            6,
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold "
            b"/Encoding /WinAnsiEncoding >>",
        ),
        _obj(7, b"<< /Type /Font /Subtype /Type1 /BaseFont /Symbol >>"),
        _obj(8, info),
    ]
    if payload is not None:
        objs.append(
            _obj(
                9,
                b"<< /Type /Filespec /F "
                + _lit(name)
                + b" /UF "
                + _lit(name)
                + b" /Desc "
                + _lit(ATTACHMENT_DESC.encode("ascii"))
                + b" /EF << /F 10 0 R >> >>",
            )
        )
        objs.append(
            _stream_obj(
                10,
                b"/Type /EmbeddedFile /Subtype /application#2Fjson "
                b"/Params << /Size %d >> " % len(payload),
                payload,
            )
        )
    for i, extra in enumerate(annex):
        num = first_annex + 2 * i
        objs.append(_obj(num, page_dict % (int(PAGE_W), int(PAGE_H), num + 1)))
        objs.append(_stream_obj(num + 1, b"", extra.stream()))
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets: list[int] = []
    for body in objs:
        offsets.append(len(out))
        out += body
    xref_at = len(out)
    size = len(objs) + 1
    out += b"xref\n0 %d\n0000000000 65535 f \n" % size
    for off in offsets:
        out += b"%010d 00000 n \n" % off
    out += b"trailer\n<< /Size %d /Root 1 0 R /Info 8 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (
        size,
        xref_at,
    )
    data = bytes(out)
    problem = check_xref(data)
    if problem:  # the writer measured its own offsets: a bug, not a case (a test forces it)
        raise RuntimeError(f"PDF cross-reference self-check failed: {problem}")
    return data


# ── the two painters (the deck writer's paint order, call for call) ───────────────────────


def _risk_color(p: Any) -> str:
    return RISK_PALETTE.get(str(getattr(p, "prob", "") or "unknown"), RISK_PALETTE["unknown"])


def _is_risk(p: Any) -> bool:
    return str(getattr(p, "kind", "item")) == "risk"


def _marking_strips(pg: _Page, w: float, h: float, marking: str) -> None:
    """The two CUI marking strips, top and bottom, across a ``w`` x ``h`` page (Law 1) — the
    deck writer's own (:data:`~schedule_forensics.reports.pptx.MARKING_PT`, its boxes): bold,
    centred, in the marking's colour, on the slide's page, the annex's and the links annex's."""
    for name, y in (("top", MARKING_TOP_Y), ("bottom", h - MARKING_BOTTOM_UP)):
        pg.text(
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


def _frame(pg: _Page, lay: Layout | CompareLayout, marking: str, right: float) -> None:
    """Everything above the lanes, shared by both slides: the two CUI strips, the title and
    subtitle, the year bands and labels, the dotted month lines and labels, the year lines and
    the header rule out to ``right`` (the chart's edge, or the summary column's on Compare)."""
    _marking_strips(pg, lay.w, lay.h, marking)
    # the title and the subtitle as the layout fitted them (ADR-0545): size, lines, baselines
    for name, lines, pt, y, width, h in header_blocks(lay, right):
        title = name == "Title"
        pg.text(
            lay.lane_col_x0,
            y,
            width,
            h,
            lines,
            pt,
            _INK if title else _MUTED,
            bold=title,
            name=name,
        )
    timeline_rows(pg, lay)
    pg.hline(lay.lane_col_x0, right, lay.mon_y1, _LINE, 0.7, name="Header line")


def _lanes(pg: _Page, lay: Layout | CompareLayout) -> None:
    """The swimlane bands: the 16 % tint across the chart, the 28 % name block — or the background
    chosen for the swimlane on both (LODESTAR 2.8.1) — the solid edge, the wrapped name, and the
    layout's lines between the swimlanes (:func:`~.onepager.lane_dividers`)."""
    col_w = lay.lane_col_x1 - lay.lane_col_x0
    for lane in lay.lanes:
        hue = LANE_PALETTE[lane.color % len(LANE_PALETTE)]
        h = lane.y1 - lane.y0
        pg.shape(
            lay.lane_col_x0,
            lane.y0,
            lay.x1 - lay.lane_col_x0,
            h,
            lane_fill(lane, BAND_TINT),
            name=f"Lane: {lane.name}",
        )
        pg.shape(
            lay.lane_col_x0,
            lane.y0,
            col_w,
            h,
            lane_fill(lane, NAME_TINT),
            name=f"Lane label: {lane.name}",
        )
        pg.shape(lay.lane_col_x0, lane.y0, 3, h, hue, name="Lane edge")
        pg.text(
            *lane_name_box(lay, lane),
            lane.lines,
            lane.name_pt,
            _INK,
            bold=True,
            name=f"Lane name: {lane.name}",
        )
    right = lay.summary_x1 if isinstance(lay, CompareLayout) else lay.x1
    for at, y in lay.dividers:
        name = f"Lane divider: {lay.lanes[at].name}"
        pg.hline(lay.lane_col_x0, right, y, LANE_DIVIDER, 0.6, name=name)


def _link_name(ln: PlacedLink) -> str:
    return f"{ln.pred_name} \u2192 {ln.succ_name} ({ln.kind})"


def _link_shafts(pg: _Page, links: Sequence[PlacedLink]) -> None:
    """Every drawn logic link's SHAFT — under every item (ADR-0543)."""
    for ln in links:
        pg.freeform(
            ln.shaft, line=_SHAFT, line_pt=LINK_W, name=f"Logic link line: {_link_name(ln)}"
        )


def _link_heads(pg: _Page, links: Sequence[PlacedLink]) -> None:
    """Every drawn logic link's ARROWHEAD and, for anything but FS, its haloed type tag — over
    the items, under the data-date line (ADR-0543). The tag's box is the deck's."""
    for ln in links:
        what = _link_name(ln)
        pg.freeform(
            ln.head, line=None, line_pt=0, fill=_LINK, closed=True, name=f"Logic link head: {what}"
        )
        if ln.tag:
            w = len(ln.tag) * ln.tag_pt * 0.62 + 1
            x = ln.tag_x if ln.tag_anchor == "start" else ln.tag_x - w
            pg.text(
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


def _done_badge(pg: _Page, cx: float, cy: float, r: float, *, name: str) -> None:
    """Column D's check (ADR-0524): a ``--muted`` disc with a white check (the deck's points)."""
    pg.shape(cx - r, cy - r, 2 * r, 2 * r, _DONE, prst="ellipse", name=f"Done: {name}")
    w = max(0.35, r * 0.32)
    vx, vy = cx - 0.12 * r, cy + 0.42 * r
    pg.segment(cx - 0.5 * r, cy + 0.02 * r, vx, vy, _WHITE, w, name=f"Done tick: {name}")
    pg.segment(vx, vy, cx + 0.55 * r, cy - 0.4 * r, _WHITE, w, name=f"Done tick: {name}")


def _label(
    pg: _Page,
    lay: Layout | CompareLayout,
    p: Placed | PlacedCompare,
    runs: Sequence[tuple[str, str]],
    hue: str,
) -> None:
    """An item's label in the box the deck writer gives it (``label_block``): one run on the
    item's row, or the layout's lines on rows of their own (ADR-0545), its % complete a tag
    (``label_bits``) — bold inside its bar, in the deck's inside ink (``inside_ink``: white, or on a
    slide with the dates at the bar the bar's contrast ink) and, over the bar's finished part,
    letter by letter (``over_finished``); haloed outside it — with ``runs`` (``(text, colour)``
    each: a risk's impact or a delta, then the Compare row's driving-slack run) as bold runs after
    the LAST line, each after a space (a U+2212 reaches the page as Symbol's minus,
    ``encode_runs``). Each line is held to the width the layout reserved."""
    lines, align, x, y, w, h = label_block(lay, p)
    pt, ink = lay.label_pt, inside_ink(lay, hue) if p.inside else _INK
    paras = label_bits(p, lines, runs, ink, pt)
    if p.inside:
        done = finished_runs(p)
        paras = [
            over_finished(line, _letter_places(line, pt, x, w, align), done, ink) for line in paras
        ]
    pg.paragraphs(x, y, w, h, paras, pt, align=align, glow=not p.inside, name=f"Label: {p.name}")


def _done_edge(run: Run, mark: Run | None) -> str | None:
    """The white edge stroked again round a finished ``run``: a quarter of a point of it lies inside
    the run. ``None`` where that and the ``mark``, which closes the last run, would leave less than
    half of it to see (R-A196-7)."""
    short = mark is not None and mark[0] - run[0] - 0.25 < (run[1] - run[0]) / 2
    return None if short else _WHITE


def _finished_part(pg: _Page, lay: Layout | CompareLayout, p: Placed | PlacedCompare) -> None:
    """A bar's FINISHED part (LODESTAR 2.5), the deck writer's twin: the SPAN ``Done part:
    <name>`` — the bar's own rounded outline in ``DONE_PART``, the same in every swimlane, its white
    edge re-stroked, clipped from the bar's drawn left end to the layout's ``progress_x`` — and,
    where the part stops short of the bar's end and no letter is in its way, the MARK ``Done mark:
    <name>`` (``end_mark``) in ``DONE_OPPOSITE``. Nothing where the layout carries no
    ``progress_x`` (LAW 2)."""
    px = p.progress_x
    if px is None or p.x0 is None or p.x1 is None:
        return
    y0, w = p.y - lay.bar_h / 2, p.x1 - p.x0
    name, last = f"Done part: {p.name}", end_mark(lay, p, _letter_places)
    edge = _done_edge((p.x0, px), last)
    pg.clipped((p.x0, px), p.x0, y0, w, lay.bar_h, DONE_PART, line=edge, name=name)
    name = f"Done mark: {p.name}"
    if last is not None:
        pg.clipped(last, p.x0, y0, w, lay.bar_h, DONE_OPPOSITE, name=name)


def _split_bar(
    pg: _Page,
    lay: Layout | CompareLayout,
    p: Placed | PlacedCompare,
    pieces: Sequence[Run],
    color: int,
    outline: Mapping[str, Any],
) -> None:
    """A split bar (LODESTAR 2.9), the deck writer's twin, from the layout's runs alone: the dotted
    line over its stops, its pieces as one path, then the finished run of each piece and the mark,
    clipped from that piece's own outline. A window wholly inside a stop leaves the dots alone."""
    y0, hue = p.y - lay.bar_h / 2, LANE_PALETTE[color % len(LANE_PALETTE)]
    if p.dots:
        pg.dotted(p.dots, p.y, name=f"Work stopped: {p.name}")
    if not pieces:
        return
    pg.pieces(pieces, y0, lay.bar_h, hue, **outline, name=f"Activity: {p.name}")

    def cut(run: Run, fill: str, line: str | None, name: str) -> None:
        a, b = piece_with(pieces, run)
        pg.clipped(run, a, y0, b - a, lay.bar_h, fill, line=line, name=name)

    last = end_mark(lay, p, _letter_places)
    for n, run in enumerate(r for r in p.shaded if r[1] > r[0]):
        cut(run, DONE_PART, _done_edge(run, last), "" if n else f"Done part: {p.name}")
    if last:
        cut(last, DONE_OPPOSITE, None, f"Done mark: {p.name}")


def _activity(
    pg: _Page,
    lay: Layout | CompareLayout,
    p: Placed | PlacedCompare,
    bar: Run,
    color: int,
    outline: Mapping[str, Any],
) -> None:
    """A task's ``bar`` and its finished part: whole, or in its pieces where a stop shows."""
    if p.pieces is not None:
        _split_bar(pg, lay, p, p.pieces, color, outline)
        return
    pg.shape(
        bar[0],
        p.y - lay.bar_h / 2,
        bar[1] - bar[0],
        lay.bar_h,
        LANE_PALETTE[color % len(LANE_PALETTE)],
        prst="roundRect",
        **outline,
        name=f"Activity: {p.name}",
    )
    _finished_part(pg, lay, p)


def _dates(pg: _Page, lay: Layout | CompareLayout, p: Placed | PlacedCompare, hue: str) -> None:
    """A bar's two date runs in the deck writer's cells (``date_run_blocks``): beside the bar in
    the label ink, haloed like a label outside its bar; inside it in Helvetica-Bold, in the
    bar's contrast ink (``inside_ink``, flags G9 and G19) and, over its finished part, letter by
    letter (``over_finished``), like a label inside its bar."""
    for which, text, align, x, y, w, h, inside in date_run_blocks(lay, p):
        ink = inside_ink(lay, hue) if inside else _INK
        line = [Bit(text, ink, inside)]
        if inside:
            places = _letter_places(line, lay.label_pt, x, w, align)
            line = over_finished(line, places, finished_runs(p), ink)
        name = f"{which}: {p.name}"
        pg.text_runs(x, y, w, h, line, lay.label_pt, align=align, glow=not inside, name=name)


def _today(pg: _Page, lay: Layout | CompareLayout) -> None:
    """The data-date line — NOT drawn where the layout says it would cross a label, a tag or a
    timescale label (``today_gaps``, ADR-0545) — and its caption."""
    if lay.today_x is None:
        return
    for a, b in today_segments(lay):
        pg.vline(lay.today_x, a, b, _TODAY, 1.5, name="Data date")
    x, y, w, h, align = caption_box(lay)
    pg.text(
        x, y, w, h, [lay.today_label], 6, _TODAY, bold=True, align=align, name="Data date label"
    )


def _legend_glyph(
    pg: _Page, kind: str, label: str, x: float, cy: float, color: int, *, pt: float
) -> None:
    """The legend glyphs both slides share — and, as the deck does, a lane swatch for any kind
    neither painter names. ``progress`` (LODESTAR 2.5) is the activity box in the first lane hue
    with its left 6 pt finished; ``slack`` its own bold letters at the legend's size ``pt``, in the
    neutral ink, and ``percent`` a small tag (:func:`~.pptx.letter_key`)."""
    if kind == "done":
        pg.shape(x + 2, cy - 3, 6, 6, _DONE, prst="ellipse", name="Legend: complete")
        vx, vy = x + 4.64, cy + 1.26
        pg.segment(x + 3.5, cy + 0.06, vx, vy, _WHITE, 0.6, name="Done tick: legend")
        pg.segment(vx, vy, x + 6.65, cy - 1.2, _WHITE, 0.6, name="Done tick: legend")
    elif kind == "today":
        pg.vline(x + 5, cy - 4, cy + 4, _TODAY, 1.5, name="Legend: data date")
    elif kind == "link":
        pg.freeform([(x, cy), (x + 7.4, cy)], line=_SHAFT, line_pt=LINK_W, name="Legend: link")
        pg.freeform(
            [(x + 10, cy), (x + 7.4, cy - 1.3), (x + 7.4, cy + 1.3)],
            line=None,
            line_pt=0,
            fill=_LINK,
            closed=True,
            name="Legend: link head",
        )
    elif kind == "progress":
        pg.shape(x, cy - 2.5, 10, 5, LANE_PALETTE[0], prst="roundRect", name=f"Legend: {label}")
        pg.clipped((x, x + 6), x, cy - 2.5, 10, 5, DONE_PART, name=f"Legend: {label}")
    elif kind == "split":  # the ends of two pieces and the dotted line between them
        w = SPLIT_GLYPH_W
        pg.dotted([(x + w, x + 10 - w)], cy, name="Legend: work stopped")
        for at in (x, x + 10 - w):
            pg.shape(at, cy - 2.5, w, 5, _SYMBOL, prst="roundRect", name="Legend: work stopped")
    elif kind in LETTER_KEYS:
        key, name = letter_key(kind, pt)
        pg.text_runs(x, cy - 3.5, 10, 7, [key], pt, align="ctr", name=name)
    elif kind.startswith("risk-"):
        # the page's ``triangle(e.x + 5, cy, 3.6)``: apex up, in the probability colour
        hh = _LEGEND_RISK_H
        pg.shape(
            x + _LEGEND_RISK_DX - hh,
            cy - hh,
            2 * hh,
            2 * hh,
            RISK_PALETTE.get(kind[5:], RISK_PALETTE["unknown"]),
            prst="triangle",
            line=_WHITE,
            name=f"Legend: {kind}",
        )
    else:
        hue = LANE_PALETTE[color % len(LANE_PALETTE)]
        pg.shape(x, cy - 3, 10, 6, hue, prst="roundRect", name=f"Legend: {label}")


def _footer(pg: _Page, lay: Layout | CompareLayout, source: str, right: float, readme: str) -> None:
    """The source line, fitted beside the read-me (the deck writer's ``fit_footer``: smaller,
    then wrapped — it used to be squeezed into a fixed 500 pt), and the read-me."""
    (lines, pt, x, y, w, h), (rx, ry, rw, rh) = footer_boxes(lay, source, readme, right)
    pg.text(x, y, w, h, lines, pt, _MUTED, name="Source")
    pg.text(rx, ry, rw, rh, [readme], FOOT_PT, _MUTED, align="r", name="Read-me")


#: The page(s) after the slide (ADR-0545): the rows the slide left off, at this size and line
#: pitch (in em), between these two heights of the page.
_ANNEX_PT, _ANNEX_PITCH, _ANNEX_TOP, _ANNEX_BOTTOM = 7.0, 1.3, 34.0, 522.0
_ANNEX_HEAD = "Rows left off the slide"
#: ... and its heading when every row is drawn and the page holds only the sentence saying the
#: legend left out its swimlane colour chips to make that so (``Layout.legend_note``).
_ANNEX_NOTE_HEAD = "About this slide"


def _annex(lay: Layout | CompareLayout, marking: str) -> list[_Page]:
    """What the slide could not hold, as pages after it — ``[]`` when it holds its whole list
    with its whole legend. The deck writer's own sentences (``left_off_text``): the first in
    bold, then one numbered row per line, wrapped at the page's width (nothing is cut), as many
    pages as they take; every page carries the CUI marking top and bottom, like the slide's.
    A slide that draws every row but left the swimlane chips out of its legend to do so has
    the one sentence saying it, under a heading of its own."""
    text = left_off_text(lay)
    if not text:
        return []
    x, width = lay.lane_col_x0, lay.w - 2 * lay.lane_col_x0
    rows: list[tuple[str, bool]] = []

    def plain(s: str) -> float:
        return text_width(s, _ANNEX_PT)

    def heavy(s: str) -> float:
        return text_width(s, _ANNEX_PT, True)

    for n, entry in enumerate(text):
        bold = n == 0
        whole = entry if bold else f"{n}. {entry}"
        for line in wrap_lines(whole, width, heavy if bold else plain) or []:
            rows.append((line, bold))
    pitch = _ANNEX_PT * _ANNEX_PITCH
    per = max(1, int((_ANNEX_BOTTOM - _ANNEX_TOP) / pitch))
    count = -(-len(rows) // per)
    pages: list[_Page] = []
    for k in range(count):
        pg = _Page()
        _marking_strips(pg, lay.w, lay.h, marking)
        said = _ANNEX_HEAD if lay.left_off else _ANNEX_NOTE_HEAD
        head = said if count == 1 else f"{said} ({k + 1} of {count})"
        pg.text(x, 14, width, 14, [head], 10, _INK, bold=True, name="Left off: heading")
        for i, (line, bold) in enumerate(rows[k * per : (k + 1) * per]):
            pg.text(
                x,
                _ANNEX_TOP + i * pitch,
                width,
                pitch,
                [line],
                _ANNEX_PT,
                _INK,
                bold=bold,
                name="Left off: row",
            )
        pages.append(pg)
    return pages


def render_onepager_pdf(
    layout: Layout,
    *,
    marking: str,
    source: str,
    product: str = PRODUCT,
    payload: bytes | None = None,
    made: dt.date | None = None,
) -> bytes:
    """The Timeline layout as one 960 x 540 pt PDF page, painted in the deck writer's order.
    ``marking`` is the session's CUI banner text (top and bottom strips), ``source`` the
    provenance footer, ``product`` the program named as the file's Producer, ``payload`` the
    session JSON to embed (``None``: no attachment), ``made`` the date written as
    ``CreationDate`` (``None``: omitted — the bytes never depend on the clock)."""
    return _document(
        _timeline_page(layout, marking=marking, source=source),
        title=layout.title,
        product=product,
        payload=payload,
        made=made,
        annex=_annex(layout, marking),
    )


def _timeline_page(lay: Layout, *, marking: str, source: str) -> _Page:
    """One Timeline page — :func:`render_onepager_pdf`'s painting, moved here whole so a deck paints
    each of its pages with it (LODESTAR 2.5, stage P)."""
    pg = _Page()
    _frame(pg, lay, marking, lay.x1)
    _lanes(pg, lay)
    _link_shafts(pg, lay.links)  # under every item (ADR-0543)
    risks_drawn = False
    for p in lay.items:
        hue = LANE_PALETTE[lay.lanes[p.lane].color % len(LANE_PALETTE)]
        risk = _is_risk(p)
        if risk:
            ms = p.ms or lay.ms
            pg.shape(
                p.x0 - ms / 2,
                p.y - ms / 2,
                ms,
                ms,
                _risk_color(p),
                prst="triangle",
                line=_WHITE,
                name=f"Risk: {p.name}",
            )
        elif p.milestone:
            ms = p.ms or lay.ms  # its own size at the chart's edge (ADR-0540 review F1)
            pg.shape(
                p.x0 - ms / 2,
                p.y - ms / 2,
                ms,
                ms,
                hue,
                prst="diamond",
                **hand_line(p),
                name=f"Milestone: {p.name}",
            )
        else:
            _activity(pg, lay, p, (p.x0, p.x1), lay.lanes[p.lane].color, hand_line(p))
        if p.done and p.done_x is not None:
            _done_badge(pg, p.done_x, p.y, p.done_r, name=p.name)
        impact = str(getattr(p, "impact", "") or "") if risk else ""
        risks_drawn = risks_drawn or risk
        _label(pg, lay, p, [(impact, _risk_color(p))] if impact else [], hue)
        _dates(pg, lay, p, hue)
    _link_heads(pg, lay.links)  # over every item, under the data-date line (ADR-0543)
    _today(pg, lay)
    pg.hline(lay.lane_col_x0, lay.x1, lay.legend_y0, _LINE, 0.7, name="Legend line")
    lp = lay.legend_pt
    for e in lay.legend:
        cy = e.y - 2.5
        if e.kind == "activity":
            pg.shape(e.x, cy - 2.5, 10, 5, _SYMBOL, prst="roundRect", name="Legend: activity")
        elif e.kind == "milestone":
            pg.shape(e.x + 1.5, cy - 3.5, 7, 7, _SYMBOL, prst="diamond", name="Legend: milestone")
        elif e.kind == "manual":  # added by hand (LODESTAR 2.8, item 8): the bar, dashed outline
            pg.shape(
                e.x, cy - 2.5, 10, 5, _SYMBOL, prst="roundRect", **_HAND_LINE, name="Legend: hand"
            )
        else:
            _legend_glyph(pg, e.kind, e.label, e.x, cy, e.color, pt=lp)
        pg.text(*legend_text_box(e, lp), [e.label], lp, _INK, name=f"Legend text: {e.label}")
    _footer(pg, lay, source, lay.x1, timeline_read_me(risks_drawn, lay.tiers))
    return pg


def _tag_color(badge: str) -> str:
    return {"NEW": _NEW, "REMOVED": _REMOVED}.get(badge, _DUP)


def render_onepager_compare_pdf(
    layout: CompareLayout,
    *,
    marking: str,
    source: str,
    product: str = PRODUCT,
    payload: bytes | None = None,
    made: dt.date | None = None,
) -> bytes:
    """The Compare layout as one PDF page: the prior position a dashed ghost, the current one
    solid, an arrow per moved finish with its calendar-day delta, NEW / REMOVED / DUPLICATE NAME
    tags, the per-swimlane summary column (its strips squeezed to their boxes), and risks as
    triangles (ADR-0544). Parameters as :func:`render_onepager_pdf`."""
    return _document(
        _compare_page(layout, marking=marking, source=source),
        title=layout.title,
        product=product,
        payload=payload,
        made=made,
        annex=_annex(layout, marking),
    )


def _compare_page(lay: CompareLayout, *, marking: str, source: str) -> _Page:
    """One Compare page — :func:`render_onepager_compare_pdf`'s painting, moved here whole so a deck
    paints each of its pages with it (LODESTAR 2.5, stage P)."""
    pg = _Page()
    _frame(pg, lay, marking, lay.summary_x1)
    pg.text(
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
    _lanes(pg, lay)
    for box in lay.summaries:
        pg.shape(
            box.x0,
            box.y0,
            box.x1 - box.x0,
            box.y1 - box.y0,
            lane_fill(lay.lanes[box.lane], 0.10),
            name=f"Summary: {lay.lanes[box.lane].name}",
        )
        # the strip's cell: 2.5 pt clear of each edge of its box (the page's own squeeze width)
        pg.text(
            box.x0 + 2.5,
            box.y0,
            box.x1 - box.x0 - 5,
            box.y1 - box.y0,
            box.lines,
            box.pt,
            _INK,
            name=f"Summary text: {lay.lanes[box.lane].name}",
        )
    _link_shafts(pg, lay.links)  # under every item (ADR-0543)
    risks_drawn = False
    for p in lay.items:
        hue = LANE_PALETTE[lay.lanes[p.lane].color % len(LANE_PALETTE)]
        risk = _is_risk(p) or p.status == "risk"
        risks_drawn = risks_drawn or (risk and p.x0 is not None)
        if p.ghost_x0 is not None and p.ghost_x1 is not None:
            if p.ghost_milestone:
                gms = p.ghost_ms or lay.ms
                pg.shape(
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
                )
            elif p.ghost_pieces:  # in its own pieces, and nothing over its stops
                pg.pieces(
                    p.ghost_pieces,
                    p.y - lay.bar_h / 2,
                    lay.bar_h,
                    None,
                    line=hue,
                    line_pt=0.75,
                    dash="dash",
                    name=f"Prior activity: {p.name}",
                )
            elif p.ghost_pieces is None:  # [] : the window lies inside one of its stops
                pg.shape(
                    p.ghost_x0,
                    p.y - lay.bar_h / 2,
                    p.ghost_x1 - p.ghost_x0,
                    lay.bar_h,
                    None,
                    prst="roundRect",
                    line=hue,
                    line_pt=0.75,
                    dash="dash",
                    name=f"Prior activity: {p.name}",
                )
        if p.arrow_x0 is not None and p.arrow_x1 is not None:
            slip = p.status == "slipped"
            pg.arrow(
                p.arrow_x0,
                p.arrow_x1,
                p.arrow_y,
                _SLIP if slip else _PULL,
                0.9,
                head=lay.arrow_head,
                name=f"{'Slip' if slip else 'Pull-in'}: {p.name}",
            )
        if p.x0 is not None and p.x1 is not None:
            if risk:
                ms = p.ms or lay.ms
                pg.shape(
                    p.x0 - ms / 2,
                    p.y - ms / 2,
                    ms,
                    ms,
                    _risk_color(p),
                    prst="triangle",
                    line=_WHITE,
                    name=f"Risk: {p.name}",
                )
            elif p.milestone:
                ms = p.ms or lay.ms
                pg.shape(
                    p.x0 - ms / 2,
                    p.y - ms / 2,
                    ms,
                    ms,
                    hue,
                    prst="diamond",
                    line=_WHITE,
                    name=f"Milestone: {p.name}",
                )
            else:
                _activity(pg, lay, p, (p.x0, p.x1), lay.lanes[p.lane].color, {"line": _WHITE})
        if p.done and p.done_x is not None:
            _done_badge(pg, p.done_x, p.y, p.done_r, name=p.name)
        if risk:
            delta_color = _risk_color(p)
            extra = str(getattr(p, "impact", "") or "") or p.delta
        else:
            delta_color = {"slipped": _SLIP, "pulled in": _PULL}.get(p.status, _DUP)
            extra = p.delta
        runs = [(extra, delta_color)] if extra else []
        if p.slack:  # the driving-slack run follows (LODESTAR 2.5): neutral, or the inside ink
            runs.append((p.slack, inside_ink(lay, hue) if p.inside else _MUTED))
        _label(pg, lay, p, runs, hue)
        _dates(pg, lay, p, hue)
        if p.badge:
            pg.shape(
                p.badge_x,
                p.y - lay.label_pt * 0.6,
                p.badge_w,
                lay.label_pt * 1.2,
                _tag_color(p.badge),
                prst="roundRect",
                name=f"Tag: {p.badge} \u2014 {p.name}",
            )
            pg.text(
                p.badge_x,
                p.y - lay.label_pt * 0.6,
                p.badge_w,
                lay.label_pt * 1.2,
                [p.badge],
                lay.label_pt,
                _BADGE_INK,
                bold=True,
                align="ctr",
                name=f"Tag text: {p.badge} \u2014 {p.name}",
            )
    _link_heads(pg, lay.links)  # over every item, under the data-date line (ADR-0543)
    _today(pg, lay)
    pg.hline(lay.lane_col_x0, lay.summary_x1, lay.legend_y0, _LINE, 0.7, name="Legend line")
    lp = lay.legend_pt
    for e in lay.legend:
        cy = e.y - 2.5
        if e.kind == "activity":
            pg.shape(e.x, cy - 2.5, 10, 5, _SYMBOL, prst="roundRect", name="Legend: current")
        elif e.kind in ("ghost", "removed"):
            pg.shape(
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
            pg.arrow(e.x, e.x + 10, cy, _SLIP, 0.9, head=_LEGEND_ARROW_HEAD, name="Legend: slip")
        elif e.kind == "pull":
            pg.arrow(e.x + 10, e.x, cy, _PULL, 0.9, head=_LEGEND_ARROW_HEAD, name="Legend: pull-in")
        elif e.kind == "new":
            pg.shape(e.x, cy - 3, 10, 6, _NEW, prst="roundRect", name="Legend: new")
        else:
            _legend_glyph(pg, e.kind, e.label, e.x, cy, e.color, pt=lp)
        pg.text(*legend_text_box(e, lp), [e.label], lp, _INK, name=f"Legend text: {e.label}")
    _footer(
        pg, lay, source, lay.summary_x1, compare_read_me(lay.status_label, risks_drawn, lay.tiers)
    )
    return pg


# ── the deck: K pages in one file (LODESTAR 2.5, stage P) ────────────────────────────────────

#: The heading of the page(s) after a deck's slides naming every logic link drawn on NEITHER
#: slide because its two ends are on two slides (default words — the operator's to reword).
LINKS_ANNEX_HEAD = "Logic links between slides"
#: The links annex's rows end higher than the left-off annex's: its pages carry the source line.
_LINKS_BOTTOM = 506.0


def _links_annex(deck: Deck, marking: str, source: str) -> list[_Page]:
    """The pages after a deck's slides that name its cross-slide logic links
    (:func:`~schedule_forensics.reports.pptx.cross_slide_notes`, page order, each once) — ``[]``
    when it has none. One numbered note per line, wrapped (nothing cut), as many pages as they
    take; EVERY page carries both marking strips AND the source line (LAW 1)."""
    count = len(deck.pages)
    notes = list(dict.fromkeys(n for page in deck.pages for n in cross_slide_notes(page, count)))
    if not notes:
        return []
    lay = deck.pages[0]
    x, width = lay.lane_col_x0, lay.w - 2 * lay.lane_col_x0
    rows: list[str] = []
    for n, entry in enumerate(notes, start=1):
        rows += wrap_lines(f"{n}. {entry}", width, lambda t: text_width(t, _ANNEX_PT)) or []
    pitch = _ANNEX_PT * _ANNEX_PITCH
    per = max(1, int((_LINKS_BOTTOM - _ANNEX_TOP) / pitch))
    sheets = -(-len(rows) // per)
    (lines, pt, sx, sy, sw, sh), _read_me = footer_boxes(lay, source, "", lay.w - x)
    pages: list[_Page] = []
    for k in range(sheets):
        pg = _Page()
        _marking_strips(pg, lay.w, lay.h, marking)
        head = LINKS_ANNEX_HEAD if sheets == 1 else f"{LINKS_ANNEX_HEAD} ({k + 1} of {sheets})"
        pg.text(x, 14, width, 14, [head], 10, _INK, bold=True, name="Links between slides")
        for i, line in enumerate(rows[k * per : (k + 1) * per]):
            pg.text(
                x,
                _ANNEX_TOP + i * pitch,
                width,
                pitch,
                [line],
                _ANNEX_PT,
                _INK,
                name="Link between slides",
            )
        pg.text(sx, sy, sw, sh, lines, pt, _MUTED, name="Source")
        pages.append(pg)
    return pages


def render_onepager_deck_pdf(
    deck: Deck,
    *,
    marking: str,
    source: str,
    product: str = PRODUCT,
    payload: bytes | None = None,
    made: dt.date | None = None,
) -> bytes:
    """``deck``'s pages as ONE PDF of K pages (each painted as :func:`render_onepager_pdf` paints
    one: marking strips and source line on every page), then the cross-slide links annex
    (:func:`_links_annex`); the record attached ONCE. Nothing is left off for space, so no page
    names a left-off row. A one-page deck with no such link is :func:`render_onepager_pdf`'s
    bytes on that page."""
    pages = [_timeline_page(page, marking=marking, source=source) for page in deck.pages]
    return _document(
        pages[0],
        title=deck.pages[0].title,
        product=product,
        payload=payload,
        made=made,
        annex=[*pages[1:], *_links_annex(deck, marking, source)],
    )


def render_onepager_compare_deck_pdf(
    deck: Deck,
    *,
    marking: str,
    source: str,
    product: str = PRODUCT,
    payload: bytes | None = None,
    made: dt.date | None = None,
) -> bytes:
    """A Compare ``deck`` as one PDF of K pages — :func:`render_onepager_deck_pdf` with each page
    painted as :func:`render_onepager_compare_pdf` paints one."""
    pages = [_compare_page(page, marking=marking, source=source) for page in deck.pages]
    return _document(
        pages[0],
        title=deck.pages[0].title,
        product=product,
        payload=payload,
        made=made,
        annex=[*pages[1:], *_links_annex(deck, marking, source)],
    )
