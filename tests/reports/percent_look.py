"""How the % complete LOOKS (LODESTAR 2.10, R-A196-1 to 3), read back from what was painted. Tests
only. The operator: "I want when I tell it to show % complete to be uniformly shown the same way in
all swimlanes in the same color."

READ BACK, never the program's own tables: :func:`from_pptx` reads a PowerPoint slide's XML,
:func:`from_pdf` a PDF page's content stream, :data:`PAGE` LODESTAR's page as the browser paints it
(computed colours, ``getExtentOfChar``). Each gives one :class:`Bar` an item: its colour, the
grounds painted over it, the letters set INSIDE it with the ink each shows, and its number.

A letter's place: the browser's own on the page; Helvetica-Bold's advances in the PDF
(:data:`HELVETICA_BOLD`, read from its metric twin Liberation Sans Bold) and Calibri Bold's in the
PowerPoint (:data:`CARLITO_BOLD`, its metric twin), both typed here from the font files, with the
air at each letter's sides and the kerning the decks need.

:func:`problems` names each thing wrong; the first word is the rule:
``part`` the finished part's colour · ``mark`` the colour of the line at its end, or its width: the
last point, never more than half of the finished run it closes (R-A196-7) · ``crossed`` on paper, a
letter that stands on such a line, or a white one that stands beside it with no gap to see ·
``bare`` a finished part whose line is left out though no letter is there (R-A196-10 and 13) ·
``hidden`` a finished run that such a line, with the bar's own edge, leaves less than half of to
see · ``faint`` a letter under 3:1 on a ground it stands on, or on paper, where a letter has one
ink, one in its bar's ink with a tenth of it on the finished part ·
``stray`` a letter beyond the finished part that is not in its bar's own ink · ``low`` one under
4.5:1 that stands on one ground alone · ``torn`` a letter that is not painted whole, once ·
``number`` a number that is not the one tag, or glows · ``close`` a tag over the letter before it or
after it · ``count`` a number that is not there, or not whole on its ground."""

from __future__ import annotations

import re
import struct
import xml.etree.ElementTree as ET
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from reports import split_paint as sp
from reports.split_paint import A, P, Run

#: The one look on paper, in Bright, in the PowerPoint and in the PDF: typed from R-A196-1.
DONE, OPPOSITE = "1A1A1A", "FFFFFF"
#: The floors of R-A196's brief: for every letter, and for one that stands on one ground alone.
FAINT, AA = 3.0, 4.5
#: What a letter may overlap a ground by and not stand on it: the carriers' rounding, in points.
DUST = 0.1

# fmt: off
CARLITO_BOLD = (
    226, 326, 438, 498, 507, 729, 705, 233, 312, 312, 498, 498, 258, 306, 267, 430, 507, 507, 507,
    507, 507, 507, 507, 507, 507, 507, 276, 276, 498, 498, 498, 463, 898, 606, 561, 529, 630, 488,
    459, 637, 631, 267, 331, 547, 423, 874, 659, 676, 532, 686, 563, 473, 495, 653, 591, 906, 551,
    520, 478, 325, 430, 325, 498, 498, 300, 494, 537, 418, 537, 503, 316, 474, 537, 246, 255, 480,
    246, 813, 537, 538, 537, 537, 355, 399, 347, 537, 473, 745, 459, 474, 397, 344, 475, 344, 498,
)
HELVETICA = (
    278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556,
    556, 556, 556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556, 1015, 667, 667, 722, 722, 667,
    611, 778, 722, 278, 500, 667, 556, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667,
    667, 611, 278, 278, 278, 469, 556, 333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500,
    222, 833, 556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584,
)
HELVETICA_BOLD = (
    278, 333, 474, 556, 556, 889, 722, 238, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556,
    556, 556, 556, 556, 556, 556, 556, 333, 333, 584, 584, 584, 611, 975, 722, 722, 722, 722, 667,
    611, 778, 722, 278, 556, 722, 611, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667,
    667, 611, 333, 278, 333, 584, 556, 333, 556, 611, 556, 611, 556, 333, 611, 611, 278, 278, 556,
    278, 889, 611, 611, 611, 611, 389, 556, 333, 611, 556, 778, 556, 556, 500, 389, 280, 389, 584,
)
#: The air at each side of a letter in its cell, ``(left, right)``: its outline's ends in the font
#: file (:func:`font_air`). What is left of the cell is the letter's INK.
CARLITO_BOLD_AIR = (
    (0, 0), (88, 88), (63, 91), (8, 5), (48, 47), (25, 25), (31, -3), (63, 63), (61, 47), (47, 61),
    (94, 95), (18, 19), (58, 55), (30, 30), (59, 59), (-9, -10), (21, 21), (67, 38), (34, 35),
    (37, 28), (7, 15), (29, 51), (33, 22), (40, 26), (30, 30), (54, 21), (64, 63), (63, 63),
    (40, 83), (39, 39), (83, 40), (48, 46), (91, 87), (2, 0), (58, 33), (21, 10), (57, 23),
    (58, 34), (53, 24), (26, 42), (55, 55), (69, 69), (7, 47), (47, 2), (53, 17), (68, 68),
    (60, 60), (23, 23), (56, 26), (28, -26), (58, 10), (19, 30), (9, 9), (55, 55), (0, 0), (4, 4),
    (3, 3), (-7, -7), (17, 15), (72, 55), (-14, -2), (55, 72), (19, 19), (0, 0), (38, 34), (36, 52),
    (61, 31), (27, 10), (31, 61), (31, 30), (10, 3), (23, 11), (61, 52), (44, 45), (-32, 48),
    (52, 6), (61, 61), (62, 54), (61, 52), (30, 30), (60, 31), (31, 60), (54, 15), (25, 25),
    (9, 15), (52, 61), (5, 5), (3, 3), (8, 8), (1, 5), (27, 26), (42, 63), (189, 189), (63, 42),
    (20, 20),
)
HELVETICA_BOLD_AIR = (
    (0, 0), (94, 95), (66, 66), (17, 16), (13, 14), (25, 26), (44, 31), (53, 52), (50, 1), (1, 50),
    (3, 1), (42, 41), (68, 67), (39, 40), (68, 69), (10, 10), (40, 41), (63, 28), (35, 40),
    (23, 36), (15, 5), (31, 28), (37, 36), (43, 44), (32, 31), (35, 37), (96, 96), (95, 95),
    (42, 41), (42, 41), (42, 41), (46, 58), (57, 58), (25, 26), (67, 45), (41, 27), (67, 42),
    (67, 39), (67, 37), (41, 62), (67, 67), (67, 67), (15, 68), (67, 9), (67, 31), (67, 67),
    (67, 67), (41, 42), (67, 34), (41, 42), (67, 21), (29, 39), (11, 11), (60, 61), (7, 7), (1, 1),
    (9, 9), (17, 16), (30, 29), (56, 12), (10, 9), (12, 56), (22, 22), (-10, -9), (32, 52),
    (29, -6), (66, 41), (39, 29), (41, 66), (39, 34), (17, -2), (41, 67), (70, 62), (70, 71),
    (-16, 70), (70, -1), (70, 71), (66, 62), (66, 62), (39, 39), (66, 41), (41, 67), (66, 15),
    (35, 41), (12, 12), (62, 66), (4, 4), (-3, -2), (7, 7), (8, 5), (40, 36), (16, 21), (76, 76),
    (21, 15), (40, 38),
)
#: How far a program sets a letter from its place by these widths, of its way from the line's end:
#: LibreOffice's, over 117 type sizes (R-A196-10).
DRIFT = 0.015
#: Carlito Bold's kerning of the pairs the decks write inside a bar, and of the sweep's own.
#: Two letters its program may set as one glyph are narrower too: the last row.
KERN_CARLITO = {
    "AV": -51, "Ay": -30, "Bf": -10, "CG": -7, "DJ": -12, "EC": -15, "ES": -10, "Eo": -17,
    "Ey": -26, "Gv": -13, "Ks": -7, "LO": -18, "LT": -73, "LV": -78, "OT": -22, "OV": -17,
    "Pe": -16, "RO": -10, "Re": -15, "Ro": -18, "Rw": -11, "TG": -27, "Te": -86, "Tg": -72,
    "Tw": -29, "VA": -53, "Vd": -45, "We": -36, "Wn": -27, "Xo": -19, "Xu": -17, "Xv": -36,
    "YJ": -56, "Zy": -17, "af": -5, "at": -9, "ay": -18, "ev": -5, "ew": -5, "fa": -16, "fe": -18,
    "fo": -15, "fs": -10, "fy": 5, "ge": -11, "ka": -12, "ke": -27, "kt": -5, "mw": -8, "nt": -9,
    "ny": -18, "ov": -3, "ow": -2, "oy": -6, "ra": -22, "re": -11, "rg": -12, "ro": -12, "rv": 9,
    "ry": 4, "st": -11, "ta": -10, "te": -12, "to": -10, "ve": -9, "wo": -8, "xc": -23, "xo": -23,
    "yc": -13, "ys": -6, "yz": -6, "ze": -19,
    "ff": -32, "fi": -8, "fl": -8, "ft": -27, "ti": -7, "tt": -37,
}
# fmt: on


def _glyphs(data: bytes, cmap: int) -> list[int]:
    """The glyphs of U+0020..U+007E by the file's own character map."""

    def u16(at: int) -> int:
        return int(struct.unpack_from(">H", data, at)[0])

    records = [struct.unpack_from(">HHI", data, cmap + 4 + 8 * i) for i in range(u16(cmap + 2))]
    sub = cmap + next(off for who, how, off in records if (who, how) == (3, 1))
    n, out = u16(sub + 6) // 2, []
    for ch in range(0x20, 0x7F):
        i = next(i for i in range(n) if ch <= u16(sub + 14 + 2 * i))
        first, delta = u16(sub + 16 + 2 * n + 2 * i), u16(sub + 16 + 4 * n + 2 * i)
        at = sub + 16 + 6 * n + 2 * i
        glyph = ch if not u16(at) else u16(at + u16(at) + 2 * (ch - first))
        out.append((glyph + delta) & 0xFFFF)
    return out


def font_advances(path: Path) -> tuple[int, ...]:
    """The advances of U+0020..U+007E in a TrueType file, in 1/1000 em, read from its tables."""
    data = path.read_bytes()

    def u16(at: int) -> int:
        return int(struct.unpack_from(">H", data, at)[0])

    tables = {
        data[at : at + 4]: struct.unpack_from(">I", data, at + 8)[0]
        for at in range(12, 12 + 16 * u16(4), 16)
    }
    em, metrics = u16(tables[b"head"] + 18), u16(tables[b"hhea"] + 34)
    return tuple(
        round(u16(tables[b"hmtx"] + 4 * min(glyph, metrics - 1)) * 1000 / em)
        for glyph in _glyphs(data, tables[b"cmap"])
    )


def font_air(path: Path) -> tuple[tuple[int, int], ...]:
    """The side bearings of U+0020..U+007E in a TrueType file, in 1/1000 em, from its outlines."""
    data = path.read_bytes()

    def num(at: int, kind: str = "H") -> int:
        return int(struct.unpack_from(f">{kind}", data, at)[0])

    tables = {data[at : at + 4]: num(at + 8, "I") for at in range(12, 12 + 16 * num(4), 16)}
    em, metrics = num(tables[b"head"] + 18), num(tables[b"hhea"] + 34)
    long, out = num(tables[b"head"] + 50), []
    for glyph in _glyphs(data, tables[b"cmap"]):
        at = tables[b"loca"] + (4 if long else 2) * glyph
        a, b = (num(at, "I"), num(at + 4, "I")) if long else (2 * num(at), 2 * num(at + 2))
        box = tables[b"glyf"] + a
        wide = num(tables[b"hmtx"] + 4 * min(glyph, metrics - 1))
        left, right = (0, 0) if a == b else (num(box + 2, "h"), wide - num(box + 6, "h"))
        out.append((round(left * 1000 / em), round(right * 1000 / em)))
    return tuple(out)


#: A face's advances in em: ``(plain, bold)``. Only bold letters are judged by where they stand; a
#: PowerPoint's plain ones are placed by the bold face, which moves a tag beside its bar alone.
Faces = tuple[dict[str, float], dict[str, float]]
#: The air at a bold letter's sides in em, and what the face's pairs move the second letter by.
Air = dict[str, tuple[float, float]]


def _em(table: Sequence[int]) -> dict[str, float]:
    return {chr(0x20 + i): units / 1000 for i, units in enumerate(table)}


CALIBRI: Faces = (_em(CARLITO_BOLD), _em(CARLITO_BOLD))
HELV: Faces = (_em(HELVETICA), _em(HELVETICA_BOLD))


def _air(table: Sequence[tuple[int, int]]) -> Air:
    return {chr(0x20 + i): (a / 1000, b / 1000) for i, (a, b) in enumerate(table)}


CALIBRI_AIR, HELV_AIR = _air(CARLITO_BOLD_AIR), _air(HELVETICA_BOLD_AIR)
KERN = {pair: units / 1000 for pair, units in KERN_CARLITO.items()}


# ── what was painted ──────────────────────────────────────────────────────────────────────────


@dataclass
class Letter:
    ch: str
    x0: float
    x1: float
    #: the ink it shows, by x: one on paper, more where the page cuts it
    inks: list[tuple[float, float, str]]
    #: on paper: where its INK may stand, its cell less its side air. One place in a PDF, two in a
    #: PowerPoint, the tightest and the widest its program may set it: kerned, and not, with
    #: :data:`DRIFT`; none for a letter of no known width, but its text's ``cell``
    places: list[Run] = field(default_factory=list)
    cell: Run | None = None
    #: on paper: the text it is of (``Label``, ``Start date``, ``Finish date``)
    of: str = ""


@dataclass
class Tag:
    """The % complete as painted, and the letters beside it (``None``: none)."""

    text: str
    ink: str
    ground: str
    bold: bool
    size: float
    box: Run
    before: float | None
    after: float | None
    #: the size of the text it stands in
    of: float
    #: whether a PowerPoint's run glows: a white cloud round its white box
    glow: bool = False


@dataclass
class Bar:
    name: str
    hue: str = ""
    pieces: list[Run] = field(default_factory=list)
    done: list[Run] = field(default_factory=list)
    mark: list[Run] = field(default_factory=list)
    done_ink: str = ""
    mark_ink: str = ""
    #: how much of a finished run an edge stroked over it takes at each of its ends (a PDF's bars)
    edge: float = 0.0
    #: the letters set inside the bar
    letters: list[Letter] = field(default_factory=list)
    tags: list[Tag] = field(default_factory=list)


@dataclass(frozen=True)
class Bit:
    """One run of a line as read: its text, ink, weight, size and ground."""

    text: str
    ink: str
    bold: bool
    size: float
    ground: str
    glow: bool = False


def _places(line: Sequence[Bit], x: float, scale: float, right: float | None) -> list[list[Run]]:
    """The ink boxes of every letter of a bold line from ``x`` on: as the PDF sets it, or
    (``right``: the line's end where it is set from there, else ``-inf``) as a PowerPoint may:
    kerned, and not, each :data:`DRIFT` further. Its colours cut no pair: the runs are one text."""
    faces, air = (HELV[1], HELV_AIR) if right is None else (CALIBRI[1], CALIBRI_AIR)
    out: list[list[Run]] = [[] for bit in line for _ch in bit.text]
    for kern, k in (({}, 1.0),) if right is None else ((KERN, 1 - DRIFT), ({}, 1 + DRIFT)):
        at, before, boxes = 0.0, "", []
        for bit in line:
            size = bit.size * scale
            for ch in bit.text:
                at += kern.get(before + ch, 0.0) * size
                left, end = air.get(ch, (0.07, 0.07))
                wide = faces.get(ch, 0.5) * size
                boxes.append((at + left * size, at + wide - end * size))
                at, before = at + wide, "" if bit.ground else ch
        start = x if right is None or right < 0 else right - at * k
        for n, (a, b) in enumerate(boxes):
            out[n].append((start + a * k, start + b * k))
    known = all(ch in faces for bit in line for ch in bit.text)
    return out if known else [[] for _ in out]


def _set(
    bar: Bar,
    line: Sequence[Bit],
    x: float,
    scale: float,
    faces: Faces,
    pt: float,
    right: float | None = None,
) -> None:
    """A line of runs from ``x`` on, its letters placed by ``faces`` and handed to ``bar``. A bold
    line is one inside its bar (every painter sets an outside one in the plain face)."""
    where = iter(_places(line, x, scale, right))
    inside = line[0].bold and not line[0].ground
    ends: list[float | None] = []
    for n, bit in enumerate(line):
        a = x
        for ch in bit.text:
            wide, places = faces[bit.bold].get(ch, 0.5) * bit.size * scale, next(where)
            if inside and not bit.ground:
                bar.letters.append(Letter(ch, x, x + wide, [(x, x + wide, bit.ink)], places))
            x += wide
        ends.append(x)
        if bit.ground:
            # the blank before it ends where it begins: its last letter stands a blank further back
            space = faces[line[0].bold][" "] * pt * scale
            before = None if n == 0 else a - space * (line[n - 1].text[-1:] == " ")
            follows = "".join(b.text for b in line[n + 1 :])
            after = None if not follows else x + space * (follows[0] == " ")
            bar.tags.append(
                Tag(
                    bit.text,
                    bit.ink,
                    bit.ground,
                    bit.bold,
                    bit.size,
                    (a, x),
                    before,
                    after,
                    pt,
                    bit.glow,
                )
            )


#: The legend's "%" by its shape's name, and what it is called here.
KEY, LEGEND = "Legend: % complete", "the legend"
#: The words after it, whose size it takes its own from.
WORDS = "Legend text: The file's own % complete"
_TEXTS = ("Label: ", "Start date: ", "Finish date: ")


def _colour(at: ET.Element | None) -> str:
    got = None if at is None else at.find(f"{A}srgbClr")
    return "" if got is None else got.get("val", "")


def _bits(p: ET.Element) -> list[Bit]:
    out = []
    for r in p.iter(f"{A}r"):
        pr = r.find(f"{A}rPr")
        assert pr is not None
        order = [child.tag.removeprefix(A) for child in pr]
        allowed = ["solidFill", "effectLst", "highlight", "latin"]
        assert order == [t for t in allowed if t in order], f"PowerPoint refuses {order}"
        out.append(
            Bit(
                r.findtext(f"{A}t") or "",
                _colour(pr.find(f"{A}solidFill")),
                pr.get("b") == "1",
                int(pr.get("sz", "0")) / 100,
                _colour(pr.find(f"{A}highlight")),
                pr.find(f"{A}effectLst") is not None,
            )
        )
    return out


def _width(line: Iterable[Bit], faces: Faces) -> float:
    return sum(faces[bit.bold].get(ch, 0.5) * bit.size for bit in line for ch in bit.text)


def from_pptx(slide: ET.Element) -> list[Bar]:
    out: list[Bar] = []
    for shape in slide.iter(f"{P}sp"):
        cnv, sppr = shape.find(f".//{P}cNvPr"), shape.find(f"{P}spPr")
        assert cnv is not None and sppr is not None
        name, runs = cnv.get("name", ""), sp._pptx_runs(sppr)
        fill = _colour(sppr.find(f"{A}solidFill"))
        if name.startswith("Activity: ") and fill:
            out.append(Bar(name.removeprefix("Activity: "), fill, runs))
        elif name.startswith(("Activity: ", "Milestone: ", "Prior ", "Risk: ")):
            out.append(Bar(name.split(": ", 1)[1]))
        elif name.startswith("Done part: "):
            out[-1].done, out[-1].done_ink = runs, fill
            assert sppr.find(f"{A}ln/{A}solidFill") is None, "a finished part with an edge"
        elif name.startswith("Done mark: "):
            out[-1].mark, out[-1].mark_ink = runs, fill
        elif name.startswith(_TEXTS) or name == KEY:
            bar = out[-1] if name.startswith(_TEXTS) else Bar(LEGEND)
            held = len(bar.letters)
            for p in shape.iter(f"{A}p"):
                line, ppr = _bits(p), p.find(f"{A}pPr")
                right = ppr is not None and ppr.get("algn") == "r"
                x = runs[0][1] - _width(line, CALIBRI) if right else runs[0][0]
                end = runs[0][1] if right else float("-inf")
                _set(bar, line, x, 1.0, CALIBRI, max(b.size for b in line), end)
            for x in bar.letters[held:]:
                x.of = name.split(":")[0]
                x.cell = None if x.places else runs[0]
            if bar.name == LEGEND:
                out.append(bar)
        elif name == WORDS:
            for tag in out[-1].tags:
                tag.of = _bits(shape)[0].size
    return out


_SETTING = re.compile(
    r"(?P<tz>[\d.]+) Tz 1 0 0 1 (?P<x>-?[\d.]+) (?P<y>-?[\d.]+) Tm"
    r"|(?P<rgb>[\d.]+ [\d.]+ [\d.]+) rg"
    r"|/F(?P<face>\d) (?P<size>[\d.]+) Tf \((?P<text>(?:\\.|[^\\)])*)\) Tj"
)


def _hex(rgb: str) -> str:
    return "".join(f"{round(float(v) * 255):02X}" for v in rgb.split())


def from_pdf(page: Sequence[tuple[str, str]]) -> list[Bar]:
    """One page's named blocks (``split_paint.pages``)."""
    out: list[Bar] = []
    for name, ops in page:
        if name.startswith("Activity: "):
            out.append(Bar(name.removeprefix("Activity: "), _fill(ops), _runs(ops)))
        elif name.startswith(("Milestone: ", "Prior ", "Risk: ", "Work stopped: ")):
            out.append(Bar(name.split(": ", 1)[1]))
        elif name.startswith("Done part: "):
            out[-1].done, out[-1].done_ink = _runs(ops), _fill(ops)
            # an edge is stroked along the bar's own outline, half of it inside: judged on the LAST
            # finished run, the one a mark closes
            edge = re.search(r" RG ([\d.]+) w .* B Q$", ops.strip().split("\n")[-1])
            out[-1].edge = float(edge[1]) / 2 if edge else 0.0
        elif name.startswith("Done mark: "):
            out[-1].mark, out[-1].mark_ink = _runs(ops), _fill(ops)
        elif name.startswith(_TEXTS) or name == KEY:
            bar = out[-1] if name.startswith(_TEXTS) else Bar(LEGEND)
            held = len(bar.letters)
            grounds: list[tuple[str, Run, Run]] = []
            for op in ops.split("\n"):
                if " re W" in op or " 1 Tr " in op:
                    continue  # the halo: the same words, stroked
                if "BT " not in op:
                    grounds.append((_fill(op), _runs(op)[0], _tall(op)))
                    continue
                _pdf_line(bar, op, grounds)
                grounds = []
            for x in bar.letters[held:]:
                x.of = name.split(":")[0]
            if bar.name == LEGEND:
                out.append(bar)
        elif name == WORDS:
            for tag in out[-1].tags:
                tag.of = float(re.findall(r"/F\d ([\d.]+) Tf", ops)[-1])
    return out


#: A digit's height in Helvetica and the least and the most of its ground above and under it, in em.
DIGIT, AIR_LEAST, AIR_MOST = 0.71, 0.02, 0.25


def _tall(op: str) -> Run:
    """From where to where up the page a ground reaches: the ends of every step of its outline."""
    ys = [float(m[1]) for m in re.finditer(r"-?[\d.]+ (-?[\d.]+) [mlc]\b", op)]
    return min(ys), max(ys)


def _pdf_line(bar: Bar, op: str, grounds: Sequence[tuple[str, Run, Run]]) -> None:
    ink, x, base, scale, line = "", 0.0, 0.0, 1.0, []
    for m in _SETTING.finditer(op):
        if m["tz"]:
            x, base, scale = float(m["x"]), float(m["y"]), float(m["tz"]) / 100
        elif m["rgb"]:
            ink = _hex(m["rgb"])
        else:
            text = re.sub(r"\\(\d{3})", lambda o: chr(int(o[1], 8)), m["text"])
            text = re.sub(r"\\(.)", r"\1", text).encode("latin-1").decode("cp1252")
            line.append(Bit(text, ink, m["face"] == "2", float(m["size"]), ""))
    pt = max(b.size for b in line)
    if grounds:  # a line has one number: the run that its ground lies under
        ((ground, box, tall),) = grounds
        at, best = x, (1e9, -1)
        for n, bit in enumerate(line):
            wide = _width([bit], HELV) * scale
            best = min(best, (abs(at - box[0]) + abs(at + wide - box[1]), n))
            at += wide
        bit = line[best[1]]
        line[best[1]] = Bit(bit.text, bit.ink, bit.bold, bit.size, ground)
        # the page's own check of its box, and that it is no larger than the number needs
        above, under = tall[1] - base - DIGIT * bit.size, base - tall[0]
        whole = all(AIR_LEAST <= air / bit.size <= AIR_MOST for air in (above, under))
    held = len(bar.tags)
    _set(bar, line, x, scale, HELV, pt)
    for tag in bar.tags[held:]:
        assert box[0] <= tag.box[0] and tag.box[1] <= box[1], f"{tag.text} hangs out of its ground"
        tag.box = box
        tag.text += "" if whole else " (not whole)"


def _runs(ops: str) -> list[Run]:
    return [run for line in ops.split("\n") for run in sp._subpaths(line)]


def _fill(ops: str) -> str:
    return _hex(re.findall(r"([\d.]+ [\d.]+ [\d.]+) rg", ops)[-1])


#: Every bar of the slide now painted (the argument is the SVG's selector), and the legend's key.
PAGE = r"""(sel) => {
  const svg = document.querySelector(sel), out = [];
  const attr = (e, k) => Number(e.getAttribute(k)), far = [[-1e9, 1e9]];
  const ink = e => {
    const s = getComputedStyle(e), v = s.fill === 'none' ? [] : s.fill.match(/[\d.]+/g).map(Number);
    if (s.visibility !== 'visible' || +s.opacity < 1 || +s.fillOpacity < 1 || v.length !== 3)
      return 'none';
    return v.map(n => n.toString(16).padStart(2, '0')).join('').toUpperCase();
  };
  const bands = e => {
    const u = e.getAttribute('clip-path');
    return !u ? null : [...svg.querySelector(u.slice(4, -1)).children]
      .map(r => [attr(r, 'x'), attr(r, 'x') + attr(r, 'width')]);
  };
  const boxes = e => {
    if (e.tagName === 'rect') return [[attr(e, 'x'), attr(e, 'x') + attr(e, 'width')]];
    return e.getAttribute('d').split('Z').filter(Boolean).map(d => {
      const n = re => +d.match(re)[1];
      return [n(/^M([\d.e-]+)/), n(/H([\d.e-]+)a/) + n(/a([\d.e-]+)/)];
    });
  };
  const cross = (one, two) => one.flatMap(([a, b]) => two
    .map(([u, v]) => [Math.max(a, u), Math.min(b, v)]).filter(q => q[1] - q[0] > 1e-6));
  const extents = t => Array.from({length: t.getNumberOfChars()}, (_, i) => {
    const e = t.getExtentOfChar(i);
    return [e.x, e.x + e.width];
  });
  const words = t => t.textContent.replace(/\s+/g, ' ').trim();
  const tag = (g, t, num) => {
    const at = extents(num).flat(), x0 = Math.min(...at), x1 = Math.max(...at);
    const all = extents(t).filter((a, i) => words(t)[i] !== ' '), s = getComputedStyle(num);
    const own = [...g.querySelectorAll('.lss-number-bg')].map(r => [r, r.getBBox()])
      .filter(([r, b]) => b.x <= x0 && b.x + b.width >= x1);
    const [r, b] = own.length === 1 ? own[0] : [null, null], h = parseFloat(s.fontSize);
    const y = attr(t, 'y'), seen = bands(t), before = all.filter(a => a[1] <= x0 + .01);
    const after = all.filter(a => a[0] >= x1 - .01);
    return {text: num.textContent, ink: ink(num), ground: r ? ink(r) : 'none',
      bold: +s.fontWeight >= 700, size: h, of: t === num ? 0 : attr(t, 'font-size'),
      box: b ? [b.x, b.x + b.width] : [x0, x1],
      before: before.length ? Math.max(...before.map(a => a[1])) : null,
      after: after.length ? Math.min(...after.map(a => a[0])) : null,
      whole: !!r && b.y <= y - .72 * h && b.y + b.height >= y + .02 * h
        && !!(r.compareDocumentPosition(num) & Node.DOCUMENT_POSITION_FOLLOWING)
        && [...g.querySelectorAll('.lss-over-number')].every(n => ink(n) === 'none')
        && (!seen || seen.some(q => q[0] <= x0 && q[1] >= x1))};
  };
  const bar = name => ({name, hue: '', pieces: [], done: [], mark: [], done_ink: '', mark_ink: '',
    letters: [], tags: []});
  for (const g of svg.querySelectorAll('.lss-item')) {
    const it = bar(g.querySelector('title').textContent);
    it.edge = 0;
    const s = g.querySelector(':is(rect, path).lss-shape:not(.lss-done-span)');
    if (s) { it.hue = ink(s); it.pieces = boxes(s); }
    for (const k of ['done', 'mark']) {
      const e = g.querySelectorAll(k === 'done' ? '.lss-done-span' : '.lss-done-mark');
      if (e.length) it[k] = cross(boxes(e[0]), bands(e[0]));
      if (e.length) it[k + '_ink'] = e.length > 1 ? 'twice' : ink(e[0]);
      const s = e.length && getComputedStyle(e[0]);
      if (k === 'done' && s && s.stroke !== 'none') it.edge = parseFloat(s.strokeWidth) / 2;
    }
    for (const t of g.querySelectorAll('.lss-label, .lss-date')) {
      const num = t.querySelector('.lss-number'), layers = [];
      if (num) it.tags.push(tag(g, t, num));
      if (!t.classList.contains('is-in')) continue;
      for (let e = t; e && (e === t || e.classList.contains('lss-over')); e = e.nextElementSibling)
        layers.push(e);
      const near = (a, list) => list.some(b => Math.abs(a[0] - b[0]) < .01);
      const skip = num ? extents(num) : [], runs = [...t.children].map(extents);
      extents(t).forEach((a, i) => {
        if (words(t)[i] === ' ' || near(a, skip)) return;
        const n = runs.findIndex(r => near(a, r)), inks = [];
        for (const l of layers) for (const q of cross([a], bands(l) || far))
          inks.push([...q, near(a, [extents(l)[i]]) ? ink(n < 0 ? l : l.children[n]) : 'moved']);
        it.letters.push({ch: words(t)[i], x0: a[0], x1: a[1], inks});
      });
    }
    out.push(it);
  }
  const entry = svg.querySelector('.lss-legend[data-kind="percent"]');
  const key = entry && entry.querySelector('.lss-number');
  if (entry) out.push({...bar('the legend'), tags: !key ? [] : [{...tag(entry, key, key),
    of: attr(entry.querySelector('.lss-legend-text'), 'font-size')}]});
  const [box, part] = svg.querySelectorAll('.lss-legend-done');
  if (part) out.push({...bar('the legend, its part'), hue: ink(box), pieces: boxes(box),
    done: cross(boxes(part), bands(part)), done_ink: ink(part)});
  return out;
}"""


def from_page(got: Sequence[Mapping[str, Any]]) -> list[Bar]:
    out = []
    for g in got:
        bar = Bar(g["name"], g["hue"], [tuple(q) for q in g["pieces"]])
        bar.done, bar.mark = [tuple(q) for q in g["done"]], [tuple(q) for q in g["mark"]]
        bar.done_ink, bar.mark_ink = g["done_ink"], g["mark_ink"]
        bar.edge = g.get("edge", 0.0)
        bar.letters = [
            Letter(q["ch"], q["x0"], q["x1"], [(u, v, c) for u, v, c in q["inks"]])
            for q in g["letters"]
        ]
        for t in g["tags"]:
            bar.tags.append(
                Tag(
                    t["text"] if t["whole"] else f"{t['text']} (not whole)",
                    t["ink"],
                    t["ground"],
                    t["bold"],
                    t["size"],
                    tuple(t["box"]),
                    t["before"],
                    t["after"],
                    t["of"],
                )
            )
        out.append(bar)
    return out


# ── the judge ─────────────────────────────────────────────────────────────────────────────────


def _light(hex6: str) -> float:
    """WCAG 2's relative luminance, typed from the recommendation."""
    v = [int(hex6[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a: str, b: str) -> float:
    one, two = sorted((_light(a), _light(b)))
    return (two + 0.05) / (one + 0.05)


def _share(a: float, b: float, runs: Iterable[Run]) -> float:
    return sum(max(0.0, min(b, v) - max(a, u)) for u, v in runs)


def _less(runs: Iterable[Run], away: Sequence[Run]) -> list[Run]:
    """``runs`` with ``away`` taken out: a ground as it is SEEN, under what is painted over it."""
    out = list(runs)
    for u, v in away:
        out = [r for a, b in out for r in ((a, min(b, u)), (max(a, v), b)) if r[1] - r[0] > 1e-9]
    return out


#: What of a letter's ink two readings of one place may differ by: the files' own rounding.
ROUNDING = 0.02


def own_ink(hue: str) -> str:
    """The ink of a text on a bar of ``hue``: the better of white and black (CONTRACT G9, G19)."""
    return max("FFFFFF", "000000", key=lambda ink: ratio(ink, hue))


#: What of a letter's ink BOX may lie on the finished part and its bar's own ink still be right: a
#: tenth of the letter at most, and a letter's stem is at its box's edge. So up to the first of
#: these that ink is wanted, from the second on it is wrong, and between them the pixels say
#: (``tests/lodestar/test_lodestar_letter_ink.py``).
OWN, OTHER = 0.02, 0.1
#: How far a letter may reach into the line at the finished part's end, in points, and how far off
#: a WHITE one must stand, which would melt into it.
TOUCH, MELT = 0.05, 0.5


def _one_ink(bar: Bar, x: Letter) -> str:
    """What is wrong with a paper letter's one ink on a bar with a finished part (R-A196-10), or
    ``""``: the opposite where a tenth of it or more may lie on that part, else its bar's own."""
    ((_a, _b, ink),) = x.inks
    if not x.places:
        return "" if ink == OPPOSITE else f"faint: %s is {ink}, and nobody knows where it stands"
    # lead note: WAS judged on three grounds, by the ink that leaves most of it (R-A196-6 and 9): a
    # digit on the white line was gone all the same. No line is drawn under a letter any more, so
    # there are two grounds and no third ink (R-A196-10)
    own = own_ink(bar.hue)
    over = max(_share(a, b, bar.done) / (b - a) for a, b in x.places)
    if ink != OPPOSITE and (ink != own or over > OTHER):
        return f"faint: %s is {ink} with {over:.2f} of it on the finished part"
    return f"stray: %s is {ink} on the bar alone, not {own}" if ink != own and over < OWN else ""


def _short(bar: Bar) -> bool:
    """Whether the finished part stops short of the end of its piece."""
    return not any(abs(max(bar.done)[1] - end) <= DUST for _start, end in bar.pieces)


def _ends(bar: Bar, who: str) -> list[str]:
    """R-A196-7, 10 and 13: what is wrong with the line at the end of a bar's finished part. It
    is there where the part stops short of the end of its piece, but on paper not where a letter
    would stand on it, nor where one that is WRITTEN white would stand beside it; it is the last
    point of the finished run it closes, or half of that run where the run is under 2 pt; and half
    of the run or more is left to see in the part's colour."""
    if not bar.done:
        return []
    a, b = max(bar.done)
    short = _short(bar)
    line = (b - min(1.0, (b - a) / 2), b)
    # lead note: WAS there wherever the part stops short; R-A196-10 leaves it out under a letter
    # lead note: WAS any letter more than TOUCH into it, white ones too; R-A196-13 (the lead,
    # 2026-12-26) leaves it out also where a white letter stands less than MELT from it, on either
    # side: "Phase II" read as "Phase I" and a thick line. A dark letter keeps the old measure
    over = []  # by how much each letter is too near
    for x in bar.letters:
        if x.cell is None and (not x.places or x.ch.isspace()):
            continue
        left, right = x.cell or (min(x.places)[0], max(x.places)[1])
        off = max(line[0] - right, left - line[1])
        over.append((MELT if x.inks[0][2] == OPPOSITE else -TOUCH) - off)
    if not short or max(over, default=-1.0) > ROUNDING:
        why = "crossed" if short else "mark"
        return [f"{why}: {who} stops at {b:.2f} of {bar.pieces}, marks {bar.mark}"] * bool(bar.mark)
    if not bar.mark:
        clear = max(over, default=-1.0) < -ROUNDING
        return [f"bare: {who} stops at {b:.2f} of {bar.pieces} with no mark"] * clear
    ((u, v),) = bar.mark
    out = []
    if abs(v - b) > ROUNDING or abs(u - line[0]) > ROUNDING:
        out.append(f"mark: {who} has the mark {u:.2f} to {v:.2f} on a run from {a:.2f} to {b:.2f}")
    if u - a - bar.edge < (b - a) / 2 - ROUNDING:
        out.append(f"hidden: {who} shows {u - a - bar.edge:.2f} pt of a run of {b - a:.2f}")
    return out


def left_out(data: bytes, kind: str) -> list[list[str]]:
    """Per slide of a PowerPoint (``pptx``) or page of a PDF, the bars whose finished part stops
    short and has no line at its end: a letter would stand on it or melt into it. A line that is
    left out, or drawn, anywhere else fails here."""
    pages = sp.slides(data) if kind == "pptx" else sp.pages(data)
    read = from_pptx if kind == "pptx" else from_pdf
    out = []
    for page in pages:
        bars = [b for b in read(page) if b.done and not b.name.startswith(LEGEND)]
        assert [said for b in bars for said in _ends(b, b.name)] == []
        out.append([b.name for b in bars if not b.mark and _short(b)])
    return out


def problems(
    bars: Iterable[Bar],
    want: Iterable[str],
    *,
    done: str = DONE,
    opposite: str = OPPOSITE,
    paper: bool = True,
    near: float = 0.0,
) -> list[str]:
    """What breaks the one look. ``want``: every number the file says the slides must show, once.
    ``paper``: a PowerPoint or a PDF, whose letters have ONE ink each: one that stands on two
    grounds cannot be cut, so it is judged by how much of it can be read (:func:`_one_ink`), by its
    box here and by its pixels in ``reports/letter_ink.py``. ``near``: how far a letter may stand
    from where the widths put it in the other program (kerning)."""
    out: list[str] = []
    seen: list[str] = []
    for bar in bars:
        who = f"{bar.name[:40]!r} on {bar.hue or 'none'}"
        if bar.done and bar.done_ink != done:
            out.append(f"part: {who} is finished in {bar.done_ink}, not {done}")
        if bar.mark and bar.mark_ink != opposite:
            out.append(f"mark: {who} ends in {bar.mark_ink}, not {opposite}")
        out += _ends(bar, who) if not bar.name.startswith(LEGEND) else []
        dark = _less(bar.done, bar.mark)
        rest = _less(bar.pieces, bar.done)
        grounds = [(bar.done_ink, dark), (bar.mark_ink, bar.mark), (bar.hue, rest)]
        for x in bar.letters:
            if x.ch.isspace():
                continue
            where = f"{who}: {x.ch!r} at {x.x0:.1f}"
            shown = _share(x.x0, x.x1, [(u, v) for u, v, _c in x.inks])
            if abs(shown - (x.x1 - x.x0)) > DUST or any(len(c) != 6 for *_r, c in x.inks):
                out.append(f"torn: {where} shows {x.inks}")
                continue
            if paper and bar.done:
                said = _one_ink(bar, x)
                out += [said % where] if said else []
            for u, v, ink in x.inks:
                for ground, runs in grounds:
                    # lead note: on paper a letter on two grounds has ONE ink, so a part of it under
                    # 3:1 is no fault in itself any more (R-A196-6); WAS exempt on the mark alone
                    if not runs or _share(u, v, runs) <= DUST or (paper and bar.done):
                        continue
                    if ratio(ink, ground) < FAINT:
                        out.append(f"faint: {where} is {ink} on {ground}")
            for ground, runs in grounds:
                cell = (x.x0 - near, x.x1 + near)
                if any(a <= cell[0] and cell[1] <= b for a, b in runs):
                    low = min(ratio(ink, ground) for *_r, ink in x.inks)
                    if low < AA:
                        out.append(f"low: {where} has {low:.2f}:1 on {ground} alone")
        if bar.name == LEGEND and len(bar.tags) != 1:
            out.append("number: the legend's key is no tag")
        for tag in bar.tags:
            size = max(0.85 * tag.of, min(tag.of, 5.0))
            got = (tag.ink, tag.ground, tag.bold)
            if got != (done, opposite, True) or abs(tag.size - size) > 0.011:
                out.append(f"number: {who} {tag.text} is {got}, {tag.size:.2f} pt of {tag.of:.2f}")
            if tag.glow:
                out.append(f"number: {who} {tag.text} glows")
            if tag.before is not None and tag.box[0] < tag.before - 0.01:
                out.append(f"close: {who} {tag.text} lies over the letter before it")
            if tag.after is not None and tag.box[1] > tag.after + 0.01:
                out.append(f"close: {who} {tag.text} lies over the letter after it")
            if bar.name != LEGEND:
                seen.append(tag.text)
    left = list(want)
    for text in seen:
        if text in left:
            left.remove(text)
        else:
            out.append(f"count: {text} is painted and not wanted")
    return out + [f"count: {text} is nowhere" for text in left]


def rules(said: Iterable[str]) -> set[str]:
    return {line.split(":")[0] for line in said}
