"""What the five painters REALLY drew, as boxes the page-space oracle can judge (ADR-0545).

Tests only.

``page_space_oracle.py`` judges a slide as boxes, and its own boxes are a MODEL: the layout's
fields turned into ink by constants read off LODESTAR's painter. That proves the layout. It
does not prove a painter — a script that ignores ``lines``, a deck whose text box is too short
to centre its text, a PDF that squeezes a label to make it fit. This module closes that gap for
every painter (the plan's critic 3b): it reads what was painted and hands the oracle THOSE
boxes.

* **Chromium** — :data:`SVG_TEXTS` runs in the page and returns every ``<text>`` of the slide's
  SVG: its class, its text, its ADVANCE extent (first glyph's start to last glyph's end — a
  ``getBBox`` is the glyphs' ink and is up to 0.7 pt wider on a single capital, measured), its
  baseline, its computed size, and whether the painter's backstop squeezed it
  (``textLength``). :func:`dom_scene` maps them onto the oracle's boxes by ``(role, n)`` — the
  n-th element of a class in document order is the n-th box of that role — and refuses a slide
  whose painted strings are not the model's.
* **poppler** — :func:`pdf_words` reads a PDF's words with their boxes (``pdftotext -bbox``),
  and :func:`pdf_scene` finds each of the oracle's texts among them by its characters, taking
  the nearest unused run of words. That reads the PDF export directly, and the PowerPoint
  export after LibreOffice has rendered it to PDF.

Every text the painter adds that no layout field carries (a deck's source line and read-me, the
CUI strips, a page's axis captions) comes back as ``furniture``: the oracle holds it to the
slide and to the no-overlap rule like any other text. A painted word that is neither a model
text nor furniture is reported — nothing on the slide goes unjudged.

A box is the oracle's INK box: as wide as measured, one em tall about the measured baseline.

Every DOM judge asserts ``painted.problems == []`` — not :func:`unplaced`, which skips a text it
never found — and a compare item's slack run (LODESTAR 2.5) is part of its label's ``<text>``,
not a role of its own.
"""

from __future__ import annotations

import re
import shutil
import statistics
import subprocess
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import pytest

from reports import page_space_oracle as oracle
from schedule_forensics.reports import onepager_metrics as om

# ── the data-date line ────────────────────────────────────────────────────────────────────────


def drawn_spans(layout: Any) -> list[tuple[float, float]]:
    """Where the data-date line must be DRAWN: from the year band to the last swimlane, less
    the layout's ``today_gaps`` — computed here from the fields, never asked of a painter."""
    get = layout.get if isinstance(layout, Mapping) else lambda k: getattr(layout, k)
    top, bottom = float(get("year_y0")), float(get("lanes_y1"))
    out: list[tuple[float, float]] = []
    y = top
    for gap in sorted((float(g[0]), float(g[1])) for g in get("today_gaps")):
        if gap[0] - y > 0.01:
            out.append((y, min(gap[0], bottom)))
        y = max(y, gap[1])
    if bottom - y > 0.01:
        out.append((y, bottom))
    return out


def spans_problems(
    painted: Sequence[tuple[float, float]], layout: Any, tol: float = 0.02
) -> list[str]:
    """What is wrong with a painted data-date line (``[(y0, y1), ...]``): ``[]`` when its
    pieces are exactly the layout's line less its gaps."""
    want = drawn_spans(layout)
    got = sorted((min(a, b), max(a, b)) for a, b in painted)
    if len(got) != len(want):
        return [f"{len(got)} piece(s) painted, the layout's gaps leave {len(want)}"]
    return [
        f"piece {i}: painted {g[0]:.2f}..{g[1]:.2f}, the layout leaves {w[0]:.2f}..{w[1]:.2f}"
        for i, (g, w) in enumerate(zip(got, want, strict=True))
        if abs(g[0] - w[0]) > tol or abs(g[1] - w[1]) > tol
    ]


# ── Chromium ──────────────────────────────────────────────────────────────────────────────────

#: Every ``<text>`` of the slide's SVG (the argument is the SVG's selector), in document order.
#: ``x0`` / ``x1`` are the text's advance extent in its own user space; ``box`` its bounding
#: rectangle mapped back into the slide's coordinates (what a rotated caption needs); ``nat``
#: the length the face gives it with the painter's squeeze lifted. lead note: but for the copies of
#: LODESTAR 2.10 (``lss-over``, aria-hidden): the same words at the same place, cut to the finished
#: part of their bar; ``percent_look`` judges them.
SVG_TEXTS = r"""(sel) => {
  const svg = document.querySelector(sel);
  const inv = svg.getScreenCTM().inverse();
  const at = (x, y) => {
    const p = svg.createSVGPoint(); p.x = x; p.y = y; return p.matrixTransform(inv);
  };
  return [...svg.querySelectorAll('text:not(.lss-over)')].map(t => {
    const k = t.getNumberOfChars(), tl = t.getAttribute('textLength');
    const a = k ? t.getStartPositionOfChar(0).x : 0, b = k ? t.getEndPositionOfChar(k - 1).x : 0;
    t.removeAttribute('textLength');
    const nat = t.getComputedTextLength();
    if (tl !== null) t.setAttribute('textLength', tl);
    const r = t.getBoundingClientRect(), p0 = at(r.left, r.top), p1 = at(r.right, r.bottom);
    const cs = getComputedStyle(t);
    return {cls: (t.getAttribute('class') || '').split(/\s+/).filter(Boolean),
      group: (t.parentNode.getAttribute('class') || '').split(/\s+/).filter(Boolean),
      text: t.textContent, x0: Math.min(a, b), x1: Math.max(a, b), y: Number(t.getAttribute('y')),
      pt: parseFloat(cs.fontSize), squeezed: tl !== null, nat: nat,
      rotated: !!t.getAttribute('transform'), box: [p0.x, p0.y, p1.x, p1.y],
      face: cs.fontFamily, weight: cs.fontWeight,
      shown: cs.display !== 'none' && cs.visibility !== 'hidden'};
  });
}"""

#: The y1 / y2 / x of every piece of the slide's data-date line (argument: the line's selector).
SVG_TODAY = r"""(sel) => [...document.querySelectorAll(sel)].map(l => [
  Number(l.getAttribute('y1')), Number(l.getAttribute('y2')), Number(l.getAttribute('x1'))])"""

#: The item whose label's first line reads ``line``, AS PAINTED (arguments: the slide's
#: selector, that line, and the painter's selector for the item's shape inside its own group):
#: the shape's box, and where the line's first glyph really starts — its baseline as the
#: browser set it, not the attribute the painter wrote — with its computed size.
SVG_UNDER = r"""([sel, line, shape]) => {
  const svg = document.querySelector(sel);
  const t = [...svg.querySelectorAll('text')].find(e => e.textContent === line);
  const s = t && t.parentNode.querySelector(shape);
  if (!s) return null;
  const b = s.getBBox(), at = t.getStartPositionOfChar(0);
  return {shape: [b.x, b.y, b.x + b.width, b.y + b.height], x: at.x, baseline: at.y,
    pt: parseFloat(getComputedStyle(t).fontSize)};
}"""


def air_under(got: Mapping[str, Any]) -> float:
    """The empty slide between a painted shape's lowest point and the ink box of the label
    line painted under it (:data:`SVG_UNDER`'s result): one em about the measured baseline, as
    the oracle boxes a text."""
    return float(got["baseline"]) - oracle.ASCENT * float(got["pt"]) - float(got["shape"][3])


#: The oracle's roles by the class LODESTAR's painter gives the text (``lodestar_slide.js``). A
#: bar's two DATE RUNS (LODESTAR 2.4, D1: ``start_*`` / ``finish_*`` of an item) are read by their
#: own classes, ``lss-start-date`` and ``lss-finish-date`` — listed BEFORE the label's, so a run
#: a painter also styles as a label (``lss-label lss-start-date``) takes the run's role and its
#: ordinal, never a label's (:func:`_role` returns the first class of the map a text carries).
LODESTAR_ROLES: Mapping[str, str] = {
    "lss-title": "title",
    "lss-sub": "subtitle",
    "lss-year-label": "year",
    "lss-month-label": "month",
    "lss-tier-label": oracle.TIER_ROLE,
    "lss-sum-head": "summary-head",
    "lss-lane-name": "lane-name",
    "lss-sum-text": "summary",
    "lss-start-date": oracle.START_ROLE,
    "lss-finish-date": oracle.FINISH_ROLE,
    "lss-label": "label",
    "lss-badge": "badge",
    "lss-tag": "tag",
    "lss-legend-text": "legend",
}
#: ... and by the class the two Polaris² painters give it (``onepager.js``,
#: ``onepager_compare.js``, ``onepager_links.js``). The strip's head carries the month label's
#: class too, so it is listed first; a bar's date runs are ``op-start-date`` / ``op-finish-date``,
#: listed before the label's for the same reason.
POLARIS_ROLES: Mapping[str, str] = {
    "opc-sum-head": "summary-head",
    "op-title": "title",
    "op-sub": "subtitle",
    "op-year-label": "year",
    "op-month-label": "month",
    "op-lane-name": "lane-name",
    "opc-sum-text": "summary",
    "op-start-date": oracle.START_ROLE,
    "op-finish-date": oracle.FINISH_ROLE,
    "op-label": "label",
    "opc-badge-text": "badge",
    "op-link-tag": "tag",
    "op-today": "caption",
    "op-legend-text": "legend",
}
#: A text's parent group that names its role when the text itself carries no class.
GROUP_ROLES: Mapping[str, str] = {"lss-dd": "caption"}
#: Texts that are a SYMBOL the oracle already holds as a shape: LODESTAR draws the legend's
#: "NEW" entry as that word, three letters wide, where every other entry has its 10 x 6 symbol —
#: and (LODESTAR 2.5, A177 R-23) the driving-slack entry's "DS", the run's two letters centred in
#: that symbol's cell (legend furniture, not a label).
SYMBOL_CLASSES = frozenset({"lss-legend-new", "lss-legend-ds"})


@dataclass(frozen=True)
class Painted:
    """A slide as a painter drew it: the oracle's scene with every text's box MEASURED, the
    painter's own furniture, and what the measurement found on the way."""

    scene: oracle.Scene
    furniture: list[oracle.Box]
    #: texts the painter's backstop squeezed: ``(role, n, text)``
    squeezed: list[tuple[str, int, str]]
    #: where the painted slide is not the model's: a missing or extra text, a different string
    problems: list[str]
    #: per ``(role, n)``: the measured baseline and size (a LODESTAR test compares them with
    #: the model's — the oracle's painter constants tied to the DOM)
    placed: dict[tuple[str, int], tuple[float, float]]


def _role(text: Mapping[str, Any], roles: Mapping[str, str]) -> str | None:
    for cls, role in roles.items():
        if cls in text["cls"]:
            return role
    for cls, role in GROUP_ROLES.items():
        if cls in text["group"]:
            return role
    return None


def dom_scene(layout: Any, texts: Sequence[Mapping[str, Any]], roles: Mapping[str, str]) -> Painted:
    """``layout`` as the browser painted it: the oracle's scene with each box replaced by the
    measured one, matched by ``(role, n)``. A text of no known class is furniture."""
    sc = oracle.scene(layout)
    model = {(b.role, b.n): b for b in sc.texts}
    count: Counter[str] = Counter()
    measured: list[oracle.Box] = []
    furniture: list[oracle.Box] = []
    squeezed: list[tuple[str, int, str]] = []
    problems: list[str] = []
    placed: dict[tuple[str, int], tuple[float, float]] = {}
    for t in texts:
        if not t["shown"] or not t["text"] or SYMBOL_CLASSES & set(t["cls"]):
            continue
        role = _role(t, roles)
        if role is None:
            n = len(furniture)
            if t["rotated"]:
                x0, y0, x1, y1 = t["box"]
            else:
                x0, x1 = t["x0"], t["x1"]
                y0, y1 = t["y"] - oracle.ASCENT * t["pt"], t["y"] + oracle.DESCENT * t["pt"]
            furniture.append(
                oracle.Box("furniture", n, t["text"], x0, y0, x1, y1, f"furniture:{n}", t["pt"], "")
            )
            continue
        key = (role, count[role])
        count[role] += 1
        if t["squeezed"]:
            squeezed.append((*key, t["text"]))
        box = model.get(key)
        if box is None:
            problems.append(f"painted but not in the model: {key} {t['text']!r}")
            continue
        if t["text"] != box.text:
            problems.append(f"{key}: painted {t['text']!r}, the model has {box.text!r}")
        placed[key] = (t["y"], t["pt"])
        measured.append(
            replace(
                box,
                x0=t["x0"],
                x1=t["x1"],
                y0=t["y"] - oracle.ASCENT * t["pt"],
                y1=t["y"] + oracle.DESCENT * t["pt"],
                pt=t["pt"],
            )
        )
    for key in sorted(set(model) - set(placed)):
        problems.append(f"in the model, never painted: {key} {model[key].text!r}")
    return Painted(replace(sc, texts=measured), furniture, squeezed, problems, placed)


def unplaced(painted: Painted, layout: Any, tol: float = 0.02) -> list[str]:
    """Texts whose painted baseline or size is not the model's — LODESTAR only: the oracle's
    geometry constants were read off that painter, and this is what ties them to its DOM."""
    out = []
    for b in oracle.scene(layout).texts:
        got = painted.placed.get((b.role, b.n))
        if got is None:
            continue
        baseline = b.y1 - oracle.DESCENT * b.pt
        if abs(got[0] - baseline) > tol or abs(got[1] - b.pt) > tol:
            out.append(
                f"{b.role}:{b.n} {b.text[:40]!r}: painted y {got[0]:.3f} at {got[1]:.3f} pt, "
                f"the model says y {baseline:.3f} at {b.pt:.3f} pt"
            )
    return out


#: The exporters set the title and the subtitle at their own scale (16 pt and 7.5 pt where
#: LODESTAR's slide sets 15 and 6.2; the layout fits both) — a line's size, and its pitch.
EXPORT_SCALE: Mapping[str, float] = {"title": 16 / 15, "subtitle": 7.5 / 6.2}
#: Texts each exporter places by its OWN arithmetic rather than on the model's baseline: the
#: timescale's labels and the strip's head are centred in their header rows, a year label is
#: 8 pt, and a CHANGE SUMMARY box's lines are single-spaced where the layout allows 1.25 em.
OWN_PLACE = frozenset({"year", "month", "summary-head", "summary"})
#: A chosen timeline row's label (LODESTAR 2.10) is centred in its row by every painter, at the
#: row's own export size: 8 pt where the page sets 7, else the page's.
TIER_EXPORT: Mapping[float, float] = {7.0: 8.0}


def misplaced(
    painted: Painted, layout: Any, *, drop: float, em: float = 0.012, pt: float = 0.03
) -> list[str]:
    """The texts an EXPORT did not put where the layout says: its size (at the exports' scale)
    and its baseline — the model's, for a title or subtitle line ``j`` the layout's first
    baseline plus ``j`` pitches at that scale. ``drop`` is how far under the layout's rule the
    renderer sets a centred line, in em (the PDF: 0.01; LibreOffice's Carlito: see
    :data:`CARLITO_DROP`); ``em`` / ``pt`` the tolerance about it."""
    get = layout.get if isinstance(layout, Mapping) else lambda k: getattr(layout, k)
    first = {"title": float(get("title_y")), "subtitle": float(get("sub_y"))}
    out = []
    for b in oracle.scene(layout).texts:
        got = painted.placed.get((b.role, b.n))
        if got is None or b.role in OWN_PLACE or b.role == "tag":
            continue
        base, size = got
        scale = EXPORT_SCALE.get(b.role, 1.0)
        want = b.y1 - oracle.DESCENT * b.pt
        if b.role == oracle.TIER_ROLE:
            scale = TIER_EXPORT.get(b.pt, b.pt) / b.pt
            want += oracle.BASELINE_F * b.pt * (scale - 1)
        if b.role in first:
            want = first[b.role] + b.n * oracle.LINE_PITCH * b.pt * scale
        off = base - drop * size - want
        if abs(off) > em * size + pt or abs(size - b.pt * scale) > 0.03 * size + 0.06:
            out.append(
                f"{b.role}:{b.n} {b.text[:40]!r}: baseline {base:.2f} at {size:.2f} pt, the "
                f"layout says {want:.2f} at {b.pt * scale:.2f} pt"
            )
    return out


def lifted(
    painted: Painted, furniture: Sequence[oracle.Box], drop: float
) -> tuple[Painted, list[oracle.Box]]:
    """The measured boxes raised by ``drop`` em each — a renderer's own constant offset for a
    face taken out, so that what is judged is where the EXPORT put its boxes."""

    def up(b: oracle.Box) -> oracle.Box:
        return replace(b, y0=b.y0 - drop * b.pt, y1=b.y1 - drop * b.pt)

    scene_ = replace(painted.scene, texts=[up(b) for b in painted.scene.texts])
    return replace(painted, scene=scene_), [up(b) for b in furniture]


# ── the chosen timeline rows, as each painter drew them (LODESTAR 2.10) ───────────────────────


@dataclass(frozen=True)
class RowInk:
    """One chosen row as ONE painter drew it, in slide points: each label's ``(text, centre or
    left edge, baseline, size, bold)`` — whichever of the two its unit is set by — its bands
    ``(x0, x1, shaded)``, its strokes ``(x, y0, y1)`` and its hairline ``(x0, x1, y)``."""

    unit: str
    labels: tuple[tuple[str, float, float, float, bool], ...] = ()
    bands: tuple[tuple[float, float, bool], ...] = ()
    strokes: tuple[tuple[float, float, float], ...] = ()
    rule: tuple[float, float, float] | None = None


#: The rows of the slide's SVG (argument: the slide's selector), each as :class:`RowInk`'s parts.
SVG_ROWS = r"""(sel) => {
  const svg = document.querySelector(sel), n = (e, k) => Number(e.getAttribute(k));
  const shades = [...svg.querySelectorAll('.lss-tiers > .lss-year')].map(b =>
    [n(b, 'x'), n(b, 'x') + n(b, 'width'), b.classList.contains('is-shade'), n(b, 'y'),
     n(b, 'y') + n(b, 'height')]);
  return [...svg.querySelectorAll('.lss-tier')].map((g, i) => {
    const r = g.querySelector('.lss-tier-rule');
    return {unit: g.dataset.unit, shades: i ? [] : shades,
      labels: [...g.querySelectorAll('.lss-tier-label')].map(t => {
        const cs = getComputedStyle(t);
        return [t.textContent, n(t, 'x'), n(t, 'y'), parseFloat(cs.fontSize),
          Number(cs.fontWeight) >= 700, cs.textAnchor];
      }),
      strokes: [...g.querySelectorAll('.lss-tier-line')].map(l =>
        [n(l, 'x1'), n(l, 'y1'), n(l, 'y2'), n(l, 'x2')]),
      rule: r && [n(r, 'x1'), n(r, 'x2'), n(r, 'y1'), n(r, 'y2')]};
  });
}"""


def svg_rows(got: Sequence[Mapping[str, Any]]) -> list[RowInk]:
    """:data:`SVG_ROWS`'s answer. A stroke that is not upright, or a hairline that is not level,
    is a painter's own fault and stops here."""
    out = []
    for g in got:
        assert all(a == d for a, _b, _c, d in g["strokes"]), "a stroke is not upright"
        assert g["rule"] is None or g["rule"][2] == g["rule"][3], "a hairline is not level"
        anchors = {lb[5] for lb in g["labels"]}
        assert anchors <= {"start" if g["unit"] == "weeks" else "middle"}, anchors
        out.append(
            RowInk(
                g["unit"],
                tuple((t, x, y, pt, bold) for t, x, y, pt, bold, _a in g["labels"]),
                tuple((a, b, shaded) for a, b, shaded, _y0, _y1 in g["shades"]),
                tuple((a, b, c) for a, b, c, _d in g["strokes"]),
                None if g["rule"] is None else tuple(g["rule"][:3]),
            )
        )
    return out


#: What the exporters call a chosen row's shapes.
_ROW_SHAPE = re.compile(r"Timescale (\w+) (band|label|line|rule)(?:: (.*))?")
_EMU = 12700.0
_A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
_P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"


def _rows(parts: Sequence[tuple[str, str, Any]]) -> list[RowInk]:
    """The rows out of ``(unit, what, value)``, from the top one down by where their labels are
    (a row with none last: it is wrong in any order)."""
    height = {u: 1e9 for u, _w, _v in parts}
    height |= {u: v[2] for u, w, v in reversed(parts) if w == "label"}
    units = sorted(height, key=height.__getitem__)
    out = []
    for unit in units:
        mine = [(w, v) for u, w, v in parts if u == unit]
        rules = [v for w, v in mine if w == "rule"]
        assert len(rules) <= 1, f"{unit}: {len(rules)} hairlines"
        out.append(
            RowInk(
                unit,
                tuple(v for w, v in mine if w == "label"),
                tuple(v for w, v in mine if w == "band"),
                tuple(v for w, v in mine if w == "line"),
                rules[0] if rules else None,
            )
        )
    return out


def pptx_rows(slide: ET.Element, shaded: str) -> list[RowInk]:
    """The rows of ONE slide's XML, read from its shapes' own names, boxes and runs. ``shaded``:
    the fill of a shaded band."""
    parts: list[tuple[str, str, Any]] = []
    for sp in slide.iter():
        if sp.tag not in (f"{_P}sp", f"{_P}cxnSp"):
            continue
        name = next(e.get("name", "") for e in sp.iter(f"{_P}cNvPr"))
        found = _ROW_SHAPE.fullmatch(name)
        if found is None:
            continue
        unit, what = found.group(1), found.group(2)
        off, ext = next(sp.iter(f"{_A}off")), next(sp.iter(f"{_A}ext"))
        x, y = int(off.get("x", "0")) / _EMU, int(off.get("y", "0")) / _EMU
        w, h = int(ext.get("cx", "0")) / _EMU, int(ext.get("cy", "0")) / _EMU
        if what == "band":
            fill = next(sp.iter(f"{_A}srgbClr")).get("val")
            parts.append((unit, what, (x, x + w, fill == shaded)))
        elif what == "line":
            parts.append((unit, what, (x, y, y + h)))
        elif what == "rule":
            parts.append((unit, what, (x, x + w, y)))
        else:
            (text,) = [t.text or "" for t in sp.iter(f"{_A}t")]
            assert text == found.group(3), (name, text)
            run, align = next(sp.iter(f"{_A}rPr")), next(sp.iter(f"{_A}pPr")).get("algn")
            pt = int(run.get("sz", "0")) / 100
            at = {"ctr": x + w / 2, "l": x}[str(align)]
            base = y + h / 2 + oracle.BASELINE_F * pt
            parts.append((unit, what, (text, at, base, pt, run.get("b") == "1")))
    return _rows(parts)


_PDF_NUM = r"(-?[\d.]+)"
_PDF_BAND = re.compile(rf"{_PDF_NUM} {_PDF_NUM} {_PDF_NUM} {_PDF_NUM} re")
_PDF_STROKE = re.compile(rf"{_PDF_NUM} {_PDF_NUM} m {_PDF_NUM} {_PDF_NUM} l S")
_PDF_TEXT = re.compile(
    rf"BT 100 Tz 1 0 0 1 {_PDF_NUM} {_PDF_NUM} Tm [\d. ]+ rg /(F[12]) {_PDF_NUM} Tf "
    r"\((.*?)\) Tj ET"
)


def pdf_rows(content: str, shaded: str, page_h: float = 540.0) -> list[RowInk]:
    """The rows of ONE page's content stream, read from its marks (``% Timescale …``) and the
    operators under each. A label that had to be squeezed (``Tz`` not 100) is not read at all, and
    is then missing by name. ``shaded``: the fill operands of a shaded band."""
    parts: list[tuple[str, str, Any]] = []
    for chunk in re.split(r"^% ", content, flags=re.M)[1:]:
        name, _nl, ops = chunk.partition("\n")
        found = _ROW_SHAPE.fullmatch(name)
        if found is None:
            continue
        unit, what = found.group(1), found.group(2)
        if what == "band":
            m = _PDF_BAND.search(ops)
            assert m is not None, chunk
            x, _y, w, _h = (float(v) for v in m.groups())
            parts.append((unit, what, (x, x + w, f"{shaded} rg" in ops)))
        elif what in ("line", "rule"):
            m = _PDF_STROKE.search(ops)
            assert m is not None, chunk
            xa, ya, xb, yb = (float(v) for v in m.groups())
            if what == "line":
                assert xa == xb, chunk
                parts.append((unit, what, (xa, page_h - ya, page_h - yb)))
            else:
                assert ya == yb, chunk
                parts.append((unit, what, (xa, xb, page_h - ya)))
        else:
            m = _PDF_TEXT.search(ops)
            if m is None:
                continue
            left, base, pt = float(m.group(1)), page_h - float(m.group(2)), float(m.group(4))
            text, bold = m.group(5).replace("\\", ""), m.group(3) == "F2"
            width = om.text_width(text, pt, om.HELVETICA_BOLD if bold else om.HELVETICA)
            at = left if unit == "weeks" else left + width / 2
            parts.append((unit, what, (text, at, base, pt, bold)))
    return _rows(parts)


def rows_problems(painted: Sequence[RowInk], layout: Any, *, export: bool) -> list[str]:
    """What is wrong with the rows a painter drew, against the layout's own ``tiers``: ``[]``
    when every row is there, in order, with every label, band, stroke and hairline where the
    layout put it and nothing more. ``export``: the row's export size, and its baseline then."""
    get = oracle._get
    tiers = list(get(layout, "tiers") or ())
    out: list[str] = []
    want_units = [str(get(t, "unit")) for t in tiers]
    got_units = [r.unit for r in painted]
    if got_units != want_units:
        out.append(f"the rows drawn are {got_units}, the layout has {want_units}")
    by_unit = {r.unit: r for r in painted}
    for i, t in enumerate(tiers):
        unit = str(get(t, "unit"))
        row = by_unit.get(unit)
        if row is None:
            out.append(f"the {unit} row is missing")
            continue
        page_pt = float(get(t, "pt"))
        pt = float(get(t, "export_pt")) if export else page_pt
        base = float(get(t, "base")) + oracle.BASELINE_F * (pt - page_pt)
        bands = list(get(t, "bands"))
        want = [
            (str(get(b, "label")), float(get(b, "label_x")), base, pt, bool(get(t, "bold")))
            for b in bands
            if get(b, "label_x") is not None
        ]
        out += _unlike(f"{unit} label", row.labels, want, 0.1)
        shades = [
            (float(get(b, "x0")), float(get(b, "x1")), bool(get(b, "shade")))
            for b in (bands if i == 0 else ())
        ]
        out += _unlike(f"{unit} band", row.bands, shades, 0.02)
        strokes = [tuple(float(v) for v in s) for s in get(t, "lines")]
        out += _unlike(f"{unit} line", row.strokes, strokes, 0.02)
        rule = get(t, "rule")
        out += _unlike(
            f"{unit} rule",
            [] if row.rule is None else [row.rule],
            [] if rule is None else [tuple(float(v) for v in rule)],
            0.02,
        )
    return out


def _unlike(what: str, got: Sequence[Any], want: Sequence[Any], tol: float) -> list[str]:
    def same(a: Any, b: Any) -> bool:
        if isinstance(a, float) and isinstance(b, float):
            return abs(a - b) <= tol
        return bool(a == b)

    out = []
    if len(got) != len(want):
        out.append(f"{what}: {len(got)} drawn, the layout has {len(want)}")
    for g, w in zip(got, want, strict=False):
        if len(g) != len(w) or not all(same(a, b) for a, b in zip(g, w, strict=True)):
            out.append(f"{what}: drawn {g}, the layout has {w}")
            break
    return out


def judged(painted: Painted, expect: oracle.Expect | None = None) -> list[oracle.Fault]:
    """The page-space faults of a slide AS PAINTED — ``[]`` is the pass."""
    return oracle.judge(painted.scene, expect=expect, furniture=painted.furniture)[0]


# ── poppler ───────────────────────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class Face:
    """How poppler boxes a word of a face: ``ascent`` em above its baseline, ``descent`` below
    (the font descriptor's own numbers; for a base-14 face, the ones poppler carries)."""

    ascent: float
    descent: float


#: The PDF export's Helvetica (poppler's base-14 metrics — measured: a 16-pt line is boxed
#: 11.49 pt above its baseline and 3.31 below), and Carlito, the metric twin of Calibri that
#: LibreOffice sets a deck in (its descriptor in the converted file says 952 / -268).
HELVETICA = Face(0.718, 0.207)
CARLITO = Face(0.952, 0.268)
#: How far under the layout's rule (a centred run's baseline 0.35 em below its box's centre)
#: each renderer sets a line, in em. The PDF writer centres the capitals: 0.36. LibreOffice
#: sets Carlito 0.40 em below the centre of ANY box, roomy or too short — measured for
#: ADR-0545 on every title, subtitle, swimlane name, label, tag, caption and legend entry of
#: eight rendered decks: +0.041 ... +0.054 em. Where PowerPoint itself sets Calibri is
#: UNVERIFIED here.
PDF_DROP = 0.01
CARLITO_DROP = 0.048


@dataclass(frozen=True)
class Word:
    text: str
    x0: float
    y0: float
    x1: float
    y1: float

    def baseline(self, face: Face) -> float:
        return self.y0 + (self.y1 - self.y0) * face.ascent / (face.ascent + face.descent)

    def size(self, face: Face) -> float:
        return (self.y1 - self.y0) / (face.ascent + face.descent)


def tool(name: str) -> str:
    """The path of a command-line tool this proof needs, or a SKIP naming it — an absent
    instrument measures nothing (the convention of ``test_pdf_export.py``)."""
    exe = shutil.which(name)
    if exe is None:
        pytest.skip(f"{name} is not on PATH: nothing independent to render or read the export with")
    return exe


def pdf_words(pdftotext: str, path: Path, page: int = 1) -> list[Word]:
    """Every word poppler finds on ``page`` with its box, top-left origin (``-bbox``)."""
    done = subprocess.run(
        [pdftotext, "-bbox", "-f", str(page), "-l", str(page), str(path), "-"],
        capture_output=True,
        check=True,
        timeout=120,
    )
    root = ET.fromstring(done.stdout.decode("utf-8"))
    out = []
    for el in root.iter("{http://www.w3.org/1999/xhtml}word"):
        box = [float(el.get(k, "0")) for k in ("xMin", "yMin", "xMax", "yMax")]
        out.append(Word(el.text or "", box[0], box[1], box[2], box[3]))
    return out


def pdf_fonts(path: Path) -> list[tuple[str, float, float]]:
    """``(name, ascent, descent)`` in em for every font descriptor of a PDF whose objects are
    not compressed away (LibreOffice writes them in the clear)."""
    found = re.findall(
        rb"/FontName ?/([A-Za-z0-9+\-]+)[^>]*?/Ascent (-?\d+)[^>]*?/Descent (-?\d+)",
        path.read_bytes(),
    )
    return [(n.decode("ascii"), int(a) / 1000.0, -int(d) / 1000.0) for n, a, d in found]


def libreoffice_pdf(soffice: str, deck: Path, outdir: Path) -> Path:
    """``deck`` rendered to a PDF by LibreOffice headless, in ``outdir`` — or a SKIP when this
    install cannot load a presentation at all (no Impress filter: ``soffice`` exits 0 and
    writes nothing, the trap ``test_pptx_libreoffice_interop.py`` documents)."""
    outdir.mkdir(parents=True, exist_ok=True)
    produced = outdir / (deck.stem + ".pdf")
    produced.unlink(missing_ok=True)
    done = subprocess.run(
        [
            soffice,
            f"-env:UserInstallation=file://{outdir / '_lo_profile'}",
            "--headless",
            "--norestore",
            "--convert-to",
            "pdf",
            "--outdir",
            str(outdir),
            str(deck),
        ],
        capture_output=True,
        timeout=300,
        check=False,
    )
    if not produced.exists():
        said = (done.stderr or done.stdout).decode("utf-8", "replace").strip()[:200]
        pytest.skip(f"this LibreOffice does not render a .pptx to PDF here ({said or 'no output'})")
    return produced


def pdf_pixels(pdftoppm: str, path: Path, dpi: int = 144) -> tuple[int, int, bytes]:
    """Page 1 of a PDF as poppler RENDERS it — ``(width, height, RGB bytes)`` at ``dpi``: a
    binary PPM, read with the standard library (no imaging package in the test matrix)."""
    stem = path.with_suffix("")
    subprocess.run(
        [pdftoppm, "-r", str(dpi), "-f", "1", "-l", "1", "-singlefile", str(path), str(stem)],
        capture_output=True,
        timeout=180,
        check=True,
    )
    data = Path(f"{stem}.ppm").read_bytes()
    head = re.match(rb"P6\s+(\d+)\s+(\d+)\s+255\s", data)
    assert head is not None, "pdftoppm did not write a binary PPM"
    width, height = int(head.group(1)), int(head.group(2))
    body = data[head.end() :]
    assert len(body) == width * height * 3
    return width, height, body


def pixels_under(
    pixels: tuple[int, int, bytes], dpi: int, x0: float, x1: float, y: float, y_end: float
) -> tuple[float, float | None]:
    """In a rendered page, down the strip ``x0..x1`` (points) from a shape's centre line ``y``:
    ``(where the shape ends, where the next DARK ink begins)`` in points — the shape is the run
    of rows in the shape's own colour at the strip's middle; ink is a pixel darker than both
    the shape and the ground under it (a label's letters), anywhere across the strip, no lower
    than ``y_end`` (``None``: none found)."""
    width, _height, body = pixels
    scale = dpi / 72.0

    def at(col: int, row: int) -> tuple[int, int, int]:
        o = (row * width + col) * 3
        return body[o], body[o + 1], body[o + 2]

    mid, row = round((x0 + x1) / 2 * scale), round(y * scale)
    fill = at(mid, row)
    while max(abs(a - b) for a, b in zip(at(mid, row), fill, strict=True)) <= 24:
        row += 1
    foot = row
    row += 2  # past the anti-aliased edge: the ground under the shape
    ground = at(mid, row)
    dark = min(sum(fill), sum(ground)) - 150
    cols = range(round(x0 * scale), round(x1 * scale) + 1)
    while row <= y_end * scale:
        if any(sum(at(col, row)) < dark for col in cols):
            return foot / scale, row / scale
        row += 1
    return foot / scale, None


def _fold(text: str) -> str:
    """A string as its characters only: no spaces, ligatures and compatibility forms folded —
    what a PDF's words and a layout's string have in common."""
    return "".join(unicodedata.normalize("NFKC", text).split())


def _lined(words: Sequence[Word], face: Face) -> list[Word]:
    """``words`` line by line, each line left to right. A line is the words whose baselines
    agree to an eighth of an em — clustered, not rounded: a word that carries a glyph of
    another face (a real minus from the PDF's Symbol) is boxed a few hundredths of a point
    off its neighbours, and a rounded baseline would file it under another line. lead note: a word
    on the VERY baseline of the one before it stays with it whatever its size (LODESTAR 2.10: a %
    complete is set smaller than its name; with a CHANGE SUMMARY line 0.64 pt higher, its own
    eighth of an em cut the line in two)."""
    out: list[Word] = []
    row: list[Word] = []
    for w in sorted(words, key=lambda w: w.baseline(face)):
        near = 0.12 * min(w.size(face), row[0].size(face)) if row else 0.0
        if (
            row
            and w.baseline(face) - row[0].baseline(face) > near
            and w.baseline(face) - row[-1].baseline(face) > 0.05
        ):
            out += sorted(row, key=lambda w: w.x0)
            row = []
        row.append(w)
    return out + sorted(row, key=lambda w: w.x0)


def _runs(words: Sequence[Word], face: Face) -> dict[str, list[tuple[int, int]]]:
    """Every run of consecutive words on one baseline, by its folded text: ``(first, last)``
    indexes into ``words`` (which are sorted by baseline, then x)."""
    out: dict[str, list[tuple[int, int]]] = {}
    for i, first in enumerate(words):
        text = ""
        base = first.baseline(face)
        for j in range(i, len(words)):
            w = words[j]
            if abs(w.baseline(face) - base) > 0.12 * max(first.size(face), 1.0) + 0.05:
                break
            text += _fold(w.text)
            out.setdefault(text, []).append((i, j))
            if len(text) > 400:
                break
    return out


def pdf_scene(
    layout: Any, words: Sequence[Word], face: Face, *, reach: float = 2.0
) -> tuple[Painted, list[Word]]:
    """``layout`` as a PDF shows it: each of the oracle's texts found among ``words`` by its
    characters — the unused run nearest to where the model puts it, no further than ``reach``
    em away — and boxed as measured. Returns the painted slide and the words NO model text
    claimed (the exporter's own furniture, for the caller to name)."""
    sc = oracle.scene(layout)
    lined = _lined(words, face)
    runs = _runs(lined, face)
    used: set[int] = set()
    measured: list[oracle.Box] = []
    problems: list[str] = []
    placed: dict[tuple[str, int], tuple[float, float]] = {}
    for b in sc.texts:
        want = _fold(b.text)
        if not want:
            continue
        baseline = b.y1 - oracle.DESCENT * b.pt
        best: tuple[float, int, int] | None = None
        for i, j in runs.get(want, ()):
            if any(k in used for k in range(i, j + 1)):
                continue
            x0, x1 = lined[i].x0, lined[j].x1
            dy = abs(lined[i].baseline(face) - baseline)
            dx = min(abs(x0 - b.x0), abs(x1 - b.x1), abs((x0 + x1) / 2 - (b.x0 + b.x1) / 2))
            if dy > reach * b.pt + 1.0:
                continue
            score = dy * 4 + dx
            if best is None or score < best[0]:
                best = (score, i, j)
        if best is None:
            problems.append(f"in the model, not found in the PDF: {b.role}:{b.n} {b.text!r}")
            continue
        _score, i, j = best
        used.update(range(i, j + 1))
        # the MEDIAN word speaks for the run: an arrow or a real minus is shown from another
        # face (the PDF's Symbol; a fallback in a render), which poppler boxes by ITS metrics
        base = statistics.median(lined[k].baseline(face) for k in range(i, j + 1))
        pt = statistics.median(lined[k].size(face) for k in range(i, j + 1))
        placed[(b.role, b.n)] = (base, pt)
        measured.append(
            replace(
                b,
                x0=lined[i].x0,
                x1=lined[j].x1,
                y0=base - oracle.ASCENT * pt,
                y1=base + oracle.DESCENT * pt,
                pt=pt,
            )
        )
    # The DRIVING-SLACK key's symbol IS two letters, "DS" (A177's R-24: bold, centred in the
    # key's 10-pt cell) — a glyph of the legend, not a text of the model, and not the exporter's
    # furniture: its cell claims exactly ONE unused "DS" (A178's R-46, the PDF twin of R-23's
    # ``lss-legend-ds``), so the judge does not read the key's own symbol as a word lying on it.
    # A cell with none, or with two, is named. Since LODESTAR 2.10 the % complete's key is a "%".
    letters = {"slack": ("DS", "driving-slack"), "percent": ("%", "% complete")}
    for e in getattr(layout, "legend", None) or ():
        key, said = letters.get(getattr(e, "kind", ""), ("", ""))
        if not key:
            continue
        x, y = float(e.x), float(e.y)
        pt = float(getattr(layout, "legend_pt", 6.5))
        cell = [
            k
            for k, w in enumerate(lined)
            if k not in used
            and _fold(w.text) == key
            and x - 1.0 <= w.x0
            and w.x1 <= x + oracle.LEGEND_SYM_W + 1.0
            and abs(w.baseline(face) - y) <= pt
        ]
        if len(cell) != 1:
            problems.append(f"the {said} key's cell holds {len(cell)} {key!r}, not 1")
        used.update(cell[:1])
    rest = [w for k, w in enumerate(lined) if k not in used]
    return Painted(replace(sc, texts=measured), [], [], problems, placed), rest


def furniture_lines(words: Sequence[Word], face: Face) -> list[oracle.Box]:
    """The words no model text claimed, joined into lines (one baseline, words no further apart
    than an em and a half): the exporter's own furniture as the oracle's boxes."""
    out: list[oracle.Box] = []
    line: list[Word] = []

    def flush() -> None:
        if not line:
            return
        pt = statistics.median(w.size(face) for w in line)
        base = statistics.median(w.baseline(face) for w in line)
        text = " ".join(w.text for w in line)
        n = len(out)
        out.append(
            oracle.Box(
                "furniture",
                n,
                text,
                line[0].x0,
                base - oracle.ASCENT * pt,
                line[-1].x1,
                base + oracle.DESCENT * pt,
                f"furniture:{n}",
                pt,
                "",
            )
        )
        line.clear()

    for w in words:
        if line:
            last = line[-1]
            same = abs(w.baseline(face) - last.baseline(face)) <= 0.12 * last.size(face) + 0.05
            if not same or w.x0 - last.x1 > 1.5 * last.size(face):
                flush()
        line.append(w)
    flush()
    return out
