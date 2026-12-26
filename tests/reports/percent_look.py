"""How the % complete LOOKS (LODESTAR 2.10, R-A196-1 to 3), read back from what was painted. Tests
only. The operator: "I want when I tell it to show % complete to be uniformly shown the same way in
all swimlanes in the same color."

READ BACK, never the program's own tables: :func:`from_pptx` reads a PowerPoint slide's XML,
:func:`from_pdf` a PDF page's content stream, :data:`PAGE` LODESTAR's page as the browser paints it
(computed colours, ``getExtentOfChar``). Each gives one :class:`Bar` an item: its colour, the
grounds painted over it, the letters set INSIDE it with the ink each shows, and its number.

A letter's place: the browser's own on the page; Helvetica-Bold's advances in the PDF
(:data:`HELVETICA_BOLD`, read from its metric twin Liberation Sans Bold) and Calibri Bold's in the
PowerPoint (:data:`CARLITO_BOLD`, its metric twin), both typed here from the font files.

:func:`problems` names each thing wrong; the first word is the rule:
``part`` the finished part's colour · ``mark`` the colour of the line at its end · ``faint`` a
letter under 3:1 on a ground it stands on · ``low`` one under 4.5:1 that stands on one ground
alone · ``torn`` a letter that is not painted whole, once · ``number`` a number that is not the one
tag · ``close`` a tag over the letter before it or after it · ``count`` a number that is not
there."""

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
# fmt: on


def font_advances(path: Path) -> tuple[int, ...]:
    """The advances of U+0020..U+007E in a TrueType file, in 1/1000 em, read from its tables."""
    data = path.read_bytes()

    def u16(at: int) -> int:
        return int(struct.unpack_from(">H", data, at)[0])

    tables = {
        data[at : at + 4]: struct.unpack_from(">I", data, at + 8)[0]
        for at in range(12, 12 + 16 * u16(4), 16)
    }
    cmap, em, metrics = tables[b"cmap"], u16(tables[b"head"] + 18), u16(tables[b"hhea"] + 34)
    records = [struct.unpack_from(">HHI", data, cmap + 4 + 8 * i) for i in range(u16(cmap + 2))]
    sub = cmap + next(off for who, how, off in records if (who, how) == (3, 1))
    n = u16(sub + 6) // 2
    out = []
    for ch in range(0x20, 0x7F):
        i = next(i for i in range(n) if ch <= u16(sub + 14 + 2 * i))
        first, delta = u16(sub + 16 + 2 * n + 2 * i), u16(sub + 16 + 4 * n + 2 * i)
        at = sub + 16 + 6 * n + 2 * i
        glyph = ch if not u16(at) else u16(at + u16(at) + 2 * (ch - first))
        glyph = (glyph + delta) & 0xFFFF
        out.append(round(u16(tables[b"hmtx"] + 4 * min(glyph, metrics - 1)) * 1000 / em))
    return tuple(out)


#: A face's advances in em: ``(plain, bold)``. Only bold letters are judged by where they stand; a
#: PowerPoint's plain ones are placed by the bold face, which moves a tag beside its bar alone.
Faces = tuple[dict[str, float], dict[str, float]]


def _em(table: Sequence[int]) -> dict[str, float]:
    return {chr(0x20 + i): units / 1000 for i, units in enumerate(table)}


CALIBRI: Faces = (_em(CARLITO_BOLD), _em(CARLITO_BOLD))
HELV: Faces = (_em(HELVETICA), _em(HELVETICA_BOLD))


# ── what was painted ──────────────────────────────────────────────────────────────────────────


@dataclass
class Letter:
    ch: str
    x0: float
    x1: float
    #: the ink it shows, by x: one on paper, more where the page cuts it
    inks: list[tuple[float, float, str]]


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


@dataclass
class Bar:
    name: str
    hue: str = ""
    pieces: list[Run] = field(default_factory=list)
    done: list[Run] = field(default_factory=list)
    mark: list[Run] = field(default_factory=list)
    done_ink: str = ""
    mark_ink: str = ""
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


def _set(bar: Bar, line: Sequence[Bit], x: float, scale: float, faces: Faces, pt: float) -> None:
    """A line of runs from ``x`` on, its letters placed by ``faces`` and handed to ``bar``. A bold
    line is one inside its bar (every painter sets an outside one in the plain face)."""
    inside = line[0].bold and not line[0].ground
    ends: list[float | None] = []
    for n, bit in enumerate(line):
        a = x
        for ch in bit.text:
            wide = faces[bit.bold].get(ch, 0.5) * bit.size * scale
            if inside and not bit.ground:
                bar.letters.append(Letter(ch, x, x + wide, [(x, x + wide, bit.ink)]))
            x += wide
        ends.append(x)
        if bit.ground:
            # the blank before it ends where it begins: its last letter stands a blank further back
            space = faces[line[0].bold][" "] * pt * scale
            before = None if n == 0 else a - space * (line[n - 1].text[-1:] == " ")
            follows = "".join(b.text for b in line[n + 1 :])
            after = None if not follows else x + space * (follows[0] == " ")
            bar.tags.append(
                Tag(bit.text, bit.ink, bit.ground, bit.bold, bit.size, (a, x), before, after, pt)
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
        elif name.startswith("Done mark: "):
            out[-1].mark, out[-1].mark_ink = runs, fill
        elif name.startswith(_TEXTS) or name == KEY:
            bar = out[-1] if name.startswith(_TEXTS) else Bar(LEGEND)
            for p in shape.iter(f"{A}p"):
                line, ppr = _bits(p), p.find(f"{A}pPr")
                right = ppr is not None and ppr.get("algn") == "r"
                x = runs[0][1] - _width(line, CALIBRI) if right else runs[0][0]
                _set(bar, line, x, 1.0, CALIBRI, max(b.size for b in line))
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
        elif name.startswith("Done mark: "):
            out[-1].mark, out[-1].mark_ink = _runs(ops), _fill(ops)
        elif name.startswith(_TEXTS) or name == KEY:
            bar = out[-1] if name.startswith(_TEXTS) else Bar(LEGEND)
            grounds: list[tuple[str, Run]] = []
            for op in ops.split("\n"):
                if " re W" in op or " 1 Tr " in op:
                    continue  # the halo: the same words, stroked
                if "BT " not in op:
                    grounds.append((_fill(op), _runs(op)[0]))
                    continue
                _pdf_line(bar, op, grounds)
                grounds = []
            if bar.name == LEGEND:
                out.append(bar)
        elif name == WORDS:
            for tag in out[-1].tags:
                tag.of = float(re.findall(r"/F\d ([\d.]+) Tf", ops)[-1])
    return out


def _pdf_line(bar: Bar, op: str, grounds: Sequence[tuple[str, Run]]) -> None:
    ink, x, scale, line = "", 0.0, 1.0, []
    for m in _SETTING.finditer(op):
        if m["tz"]:
            x, scale = float(m["x"]), float(m["tz"]) / 100
        elif m["rgb"]:
            ink = _hex(m["rgb"])
        else:
            text = re.sub(r"\\(\d{3})", lambda o: chr(int(o[1], 8)), m["text"])
            text = re.sub(r"\\(.)", r"\1", text).encode("latin-1").decode("cp1252")
            line.append(Bit(text, ink, m["face"] == "2", float(m["size"]), ""))
    pt = max(b.size for b in line)
    if grounds:  # a line has one number: the run that its ground lies under
        ((ground, box),) = grounds
        at, best = x, (1e9, -1)
        for n, bit in enumerate(line):
            wide = _width([bit], HELV) * scale
            best = min(best, (abs(at - box[0]) + abs(at + wide - box[1]), n))
            at += wide
        bit = line[best[1]]
        line[best[1]] = Bit(bit.text, bit.ink, bit.bold, bit.size, ground)
    held = len(bar.tags)
    _set(bar, line, x, scale, HELV, pt)
    for tag in bar.tags[held:]:
        assert box[0] <= tag.box[0] and tag.box[1] <= box[1], f"{tag.text} hangs out of its ground"
        tag.box = box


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
    const s = g.querySelector(':is(rect, path).lss-shape:not(.lss-done-span)');
    if (s) { it.hue = ink(s); it.pieces = boxes(s); }
    for (const k of ['done', 'mark']) {
      const e = g.querySelectorAll(k === 'done' ? '.lss-done-span' : '.lss-done-mark');
      if (e.length) it[k] = cross(boxes(e[0]), bands(e[0]));
      if (e.length) it[k + '_ink'] = e.length > 1 ? 'twice' : ink(e[0]);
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
    ``paper``: a PowerPoint or a PDF, whose letters have ONE ink each: one that reaches over the
    1-pt mark cannot be cut there, so the mark is no ground of its own to judge it on. ``near``: how
    far a letter may stand from where the widths put it in the other program (kerning)."""
    out: list[str] = []
    seen: list[str] = []
    for bar in bars:
        who = f"{bar.name[:40]!r} on {bar.hue or 'none'}"
        if bar.done and bar.done_ink != done:
            out.append(f"part: {who} is finished in {bar.done_ink}, not {done}")
        if bar.mark and bar.mark_ink != opposite:
            out.append(f"mark: {who} ends in {bar.mark_ink}, not {opposite}")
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
            for u, v, ink in x.inks:
                for ground, runs in grounds:
                    if not runs or _share(u, v, runs) <= DUST or (paper and ground == bar.mark_ink):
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
