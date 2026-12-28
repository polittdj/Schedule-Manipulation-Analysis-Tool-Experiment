"""LODESTAR 2.5 (stage D2c): the two EXPORTERS paint a bar's finished part, its done mark, the
Compare slide's driving-slack run and their legend glyphs — the .pptx (:mod:`~.reports.pptx`)
and the PDF (:mod:`~.reports.pdf`), each from the layout's own fields (``progress_x``, ``slack``,
the legend's ``progress`` / ``slack`` entries), never recomputed from a percent.

What is pinned, by name:

* the finished part's ONE colour and its opposite (LODESTAR 2.10; ten tones of the ten hues until
  then), typed here, and their contrast with each hue by this file's own luminance.
* ``done_span_points`` — the bar's rounded-rectangle outline clipped to ``left .. px``: every
  point inside the bar's rounded shape and inside the clip, and ON its edge off the clip (the
  radius 0.16667 x the shorter side, 8 segments per quarter arc — both typed here); the PDF span
  re-strokes the bar's white 0.5-pt edge on the bar's own path.
* the SPAN (``Done part: <name>``, A177 R-2), the MARK (``Done mark: <name>``), the CHECK HEAD
  already paints (``Done: <name>``) — counted and measured on hand fixtures whose finished parts
  are WORKED BY HAND below (L-15 / L-15a), on the committed SSI pair, and on Compare pairs.
* the slack RUN after the label, in the neutral ink (inside its bar, the bar's inside ink).
* the legend's two glyphs, and LAW 1: no alt text gains a byte; names and extras escaped; an
  unselected field's value reaches no byte.

LAW 2: an item with no ``progress_x`` (0 %, in progress with no Stop) gets no span and no mark; a
row with no ``slack`` no run. The PDF's content streams are Flate coded (read inflated) and y-up
(``540 - y``: unflipped before any comparison).
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import io
import math
import re
import zipfile
import zlib
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

import pytest

from reports.test_onepager_schedule_tables import (
    APART,
    PHASE,
    TODAY,
    UNSELECTED,
    _at,
    _chain,
    _doc,
    _mspdi,
    _pair,
    _ssi,
    _task,
)
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import pdf as pdf_mod
from schedule_forensics.reports import pptx as pp
from schedule_forensics.web import lodestar_schedule as ls

#: The five marks of LAW 1 as STORED in the file's XML (they read ``<b>&"'``).
MARKS = "&lt;b&gt;&amp;&quot;&apos;"
#: A task name as stored (it reads ``Area & "Team" <b>'s``).
NAME_XML = "Area &amp; &quot;Team&quot; &lt;b&gt;&apos;s"
NAME = 'Area & "Team" <b>\'s'
TARGET_XML = "Target &amp; &lt;b&gt;&quot;&apos;"
#: The status colours a slack run may never take: slip, pull-in, NEW, REMOVED, DUPLICATE, and the
#: risk palette.
STATUS = {"B3261E", "1E7B34", "1F6FEB", "6B7280", "B8860B"} | set(pp.RISK_COLORS.values())
MUTED = "5B6675"
MINUS = "\u2212"
ROOT = Path(__file__).resolve().parents[2]

P_NS = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
A_NS = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
EMU = 12700.0


def _with(task: str, *, stop: str | None = None, summary: bool = False) -> str:
    """One task's XML with a stored ``<Stop>`` and / or ``<Summary>1</Summary>`` after its
    ``<Finish>`` (D2a's helper, re-typed: this file imports no other test module's tests)."""
    extra = (f"<Stop>{stop}</Stop>" if stop else "") + ("<Summary>1</Summary>" if summary else "")
    return task.replace("</Finish>", f"</Finish>{extra}", 1)


# ── the fixtures ─────────────────────────────────────────────────────────────────────────────


@cache
def _tl() -> op.Layout:
    """TL: six tasks, the parts WORKED BY HAND (L-15: k = half up of share x drawn days):
    1  3/2 08:00 .. 3/9 17:00, Stop 3/5 17:00: 291600 / 637200 x 7 = 3.20 -> k 3 -> 3/7 = 0.428571
    2  3/9 08:00 .. 3/13 17:00, Stop 3/12 12:00: 273600 / 378000 x 4 = 2.90 -> k 3 -> 0.75
    3  100 %, a task: 1.0 (the whole bar), and the check
    4  0 %: nothing
    5  99 %, Stop == Finish 3/27 17:00: num = den -> k = 4 = days -> 1.0 (no mark, NO check)
    6  a COMPLETE SUMMARY: 1.0 and the check (lead note, 2026-12-28, ADR-0598: WAS nothing, L-1)."""
    tasks = (
        _with(_task(1, 2, last=9, percent=60), stop=_at(5, "17:00:00"))
        + _with(_task(2, 9, last=13, percent=70, lane="Lane B"), stop=_at(12, "12:00:00"))
        + _task(3, 16, last=20, percent=100)
        + _task(4, 16, last=20, percent=0, lane="Lane B")
        + _with(_task(5, 23, last=27, percent=99), stop=_at(27, "17:00:00"))
        + _with(_task(6, 23, last=27, percent=100, lane="Lane B"), summary=True)
    )
    return op.build_layout(list(_doc(_mspdi(tasks)).items), TODAY, "t")


@cache
def _cmp() -> oc.CompareLayout:
    """CMP: D2a's shaded pair re-typed. CURRENT's parts by hand: 1 0.428571 (as TL 1); 2 0.75
    (as TL 2; PRIOR's Stop 3/10 17:00 would give 118800 / 378000 x 4 = 1.26 -> k 1 -> 0.25);
    3 3/16 08:00 .. 3/20 17:00, Stop 3/18 17:00: 205200 / 378000 x 4 = 2.17 -> k 2 -> 0.5;
    4 REMOVED (no current bar); 5 a milestone; 6 a complete SUMMARY (1.0, the check; ADR-0598, WAS
    nothing); 7 a complete task 3/16 .. 3/18: 1.0 and the check."""
    complete = _with(_task(6, 23, last=27, percent=100), summary=True) + _task(
        7, 16, last=18, percent=100
    )
    prior = _mspdi(
        _with(_task(1, 2, last=6, percent=40), stop=_at(3, "17:00:00"))
        + _with(_task(2, 9, last=13, percent=40), stop=_at(10, "17:00:00"))
        + _with(_task(4, 16, last=20, percent=40), stop=_at(17, "17:00:00"))
        + _task(5, 23, last=23, percent=50).replace(
            "</Finish>", "</Finish><Milestone>1</Milestone>"
        )
        + complete
    )
    current = _mspdi(
        _with(_task(1, 2, last=9, percent=60), stop=_at(5, "17:00:00"))
        + _with(_task(2, 9, last=13, percent=70), stop=_at(12, "12:00:00"))
        + _with(_task(3, 16, last=20, percent=20), stop=_at(18, "17:00:00"))
        + _task(5, 23, last=23, percent=50).replace(
            "</Finish>", "</Finish><Milestone>1</Milestone>"
        )
        + complete
    )
    p, c = _pair(prior, current, None)
    return oc.build_compare_layout(oc.compare_onepager_docs(p, c), TODAY, "t")


@cache
def _slk(target_day: int = 9) -> oc.CompareLayout:
    """SLK (``target_day`` 9) / NEG (4): ``_chain`` with the target 4 moved, "show driving slack"
    and its change on — 1 is 100 % (whole), 2 is 50 % with NO Stop (LAW 2: nothing), 3 0 %."""
    p, c = _pair(_chain(3), _chain(3, target_day=target_day), 4, show=True)
    return oc.build_compare_layout(oc.compare_onepager_docs(p, c), TODAY, "t")


@cache
def _ins() -> oc.CompareLayout:
    """INS: a slack row whose label stands INSIDE its long bar (1 at 50 %, no Stop: no span)."""
    prior = _mspdi(_task(1, 2, last=27, percent=50) + _task(4, 30, after=1))
    current = _mspdi(_task(1, 2, last=27, percent=50) + _task(4, 31, after=1))
    p, c = _pair(prior, current, 4, show=True)
    return oc.build_compare_layout(oc.compare_onepager_docs(p, c), TODAY, "t")


#: LONG's first day, typed (``_task`` writes March 2026 only; the Start is moved by insertion).
LONG_START = "2020-01-01T08:00:00"


@cache
def _long() -> op.Layout:
    """LONG: ONE bar 2020-01-01 08:00 .. 2026-03-27 17:00 at 99 %, Stop 2026-03-26 17:00 — a day
    drawn under 1 pt, so its done point stands within half a point of the bar's end (D2c-r2v
    defect 2: the mark's strict ``progress_x < x1`` was judged only where the two are EQUAL).
    BY HAND (L-15a): drawn days = 366 + 365 + 365 + 365 + 366 + 365 (2020 .. 2025) + 31 + 28 + 26
    = 2277; num = 2276 d 9 h = 196678800 s, den = 2277 d 9 h = 196765200 s; share x days =
    2277 - 2277 x 86400 / 196765200 = 2277 - 0.99984 = 2276.0002 -> k 2276 -> 2276 / 2277 =
    0.9995608 -> 0.999561: the part stops 0.000439 of the bar short of its end."""
    task = _with(_task(1, 2, last=27, percent=99), stop=_at(26, "17:00:00"))
    assert task.count(f"<Start>{_at(2)}</Start>") == 1
    task = task.replace(f"<Start>{_at(2)}</Start>", f"<Start>{LONG_START}</Start>")
    return op.build_layout(list(_doc(_mspdi(task)).items), TODAY, "t")


SSI_WINDOW = (dt.date(2025, 1, 1), dt.date(2025, 6, 30))
SSI_TODAY = dt.date(2025, 2, 7)


@cache
def _ssi_t() -> op.Layout:
    _prior, current, _a, _b = _ssi()
    wd = op.windowed_doc(current, SSI_WINDOW)[0]
    return op.build_layout(
        list(wd.items), SSI_TODAY, "t", window=SSI_WINDOW, extra_fields=current.extra_fields
    )


@cache
def _ssi_c() -> oc.CompareLayout:
    """SSI-C: the committed pair SWITCHED on (show and change), windowed (GA-D2c-05)."""
    prior, current, _a, _b = _ssi()
    p2, c2 = ls.switch(prior, current, show=True, change=True)
    assert p2 is not None and c2 is not None
    cd = oc.window_compare(oc.compare_onepager_docs(p2, c2), SSI_WINDOW)[0]
    return oc.build_compare_layout(cd, SSI_TODAY, "t", window=SSI_WINDOW)


FIXTURES: dict[str, Any] = {
    "TL": _tl,
    "CMP": _cmp,
    "SSI-T": _ssi_t,
    "SSI-C": _ssi_c,
    "SLK": _slk,
    "NEG": lambda: _slk(4),
    "INS": _ins,
    "LONG": _long,
}
#: The windowed SSI slides' shaded bars. BEFORE C' they were five — 6673, 3849, 3858, 7195, 7199
#: (D2c-attack's printed census) — and C' (lead rulings R-86, R-90, R-95) takes 3849 and 3858
#: away: on the CURRENT document both slides shade (``Large Test File Leveled.mpp`` in S0's table,
#: ``splits_oracle.MPXJ_W``) each one's drawn done point is 2025-02-07 — 3849: 66301200 /
#: 69304800 * 802 = 767.24 -> k 767, 2023-01-02 + 767 d; 3858: 11610000 / 14613600 * 169 =
#: 134.26 -> k 134, 2024-09-26 + 134 d — and the table ends a segment strictly before it (3849:
#: 2024-09-27, 11-01, 11-27, 2025-01-10; 3858: 2024-11-01, 11-27): no work is recorded across
#: those stops. 6673, 7195 and 7199 have no entry in the table.
#: Lead note: LODESTAR 2.9 draws the stops, and 3849 and 3858 are back, each shaded and marked on
#: the pieces it was worked in (WAS ``{"6673", "7195", "7199"}``): :data:`SSI_SPLIT`.
SSI_SPLIT = {"3849", "3858"}
#: ... and since 3.1.0 (lead note, 2026-12-28, ADR-0598) the slides' summaries in progress, each
#: dark to a day short of its end: the 16 to which the file's own XML gives a part
#: (``percent_oracle.black``: to 2025-02-07, three of them to 02-04, where 5540's work resumes). The
#: 17th, 1249, has none: UID 7551 under it, 0 %, starts with it.
SSI_SUMMARIES = {"147", "158", "179", "3848", "3850", "3857", "3863", "4180", "6289", "6636"}
SSI_SUMMARIES |= {"7186", "7188", "7189", "7190", "7193", "7196"}
SSI_SPANS = {"6673", "7195", "7199"} | SSI_SPLIT | SSI_SUMMARIES
#: 7195 is complete; 3849's work ended on 2025-01-10 and began again on 2025-02-25, so its done
#: point, 2025-02-07, lies in a stop: neither has a mark.
SSI_MARKS = SSI_SPANS - {"7195", "3849"}
#: ``(spans, marks, checks)`` by Unique ID — each from the hand work above (TL, CMP), D2c-attack's
#: printed census (SSI: ``spans 5 marks 4`` — all but 7195, 100 % — before C', and again since
#: LODESTAR 2.9), and LAW 2 (SLK 2 / INS 1: 50 % with no Stop; TL 4: 0 %).
EXPECTED: dict[str, tuple[set[str], set[str], set[str] | None]] = {
    "TL": ({"1", "2", "3", "5", "6"}, {"1", "2"}, {"3", "6"}),
    "CMP": ({"1", "2", "3", "6", "7"}, {"1", "2", "3"}, {"6", "7"}),
    "SSI-T": (SSI_SPANS, SSI_MARKS, None),
    "SSI-C": (SSI_SPANS, SSI_MARKS, None),
    "SLK": ({"1"}, set(), {"1"}),
    "INS": (set(), set(), None),
    "LONG": ({"1"}, {"1"}, set()),
}
#: The bars whose mark is left out: a letter of their own name would stand on it (R-A196-10).
CROSSED = {"TL": {"1"}}
#: The inside ink a mark is filled with, by lane hue index, TYPED: black on the orange, the amber
#: and the teal (indices 1, 4, 5), white on the other seven — with the dates at the bar.
INK = {i: ("000000" if i in (1, 4, 5) else "FFFFFF") for i in range(10)}


def _render(lay: Any, fmt: str, **kw: Any) -> bytes:
    compare = isinstance(lay, oc.CompareLayout)
    if fmt == "pptx":
        f = pp.render_onepager_compare_pptx if compare else pp.render_onepager_pptx
    else:
        f = pdf_mod.render_onepager_compare_pdf if compare else pdf_mod.render_onepager_pdf
    return f(lay, marking="CUI", source="s", **kw)


# ── reading a deck ───────────────────────────────────────────────────────────────────────────


def _slide_xml(deck: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(deck)) as z:
        return z.read("ppt/slides/slide1.xml").decode("utf-8")


def _run_of(r: ET.Element) -> tuple[str, str, bool]:
    """One DrawingML run as ``(text, colour, bold)``."""
    rpr = r.find(f"{A_NS}rPr")
    clr = r.find(f"{A_NS}rPr/{A_NS}solidFill/{A_NS}srgbClr")
    assert rpr is not None and clr is not None
    text = "".join(t.text or "" for t in r.iter(f"{A_NS}t"))
    return text, clr.get("val", ""), rpr.get("b") == "1"


def _outline(ln: ET.Element | None) -> str | None:
    """A shape's ``a:ln``: None when it has none, ``"none"`` for ``a:noFill``, else its stroke's
    colour (``"?"`` for a stroke of no ``srgbClr``)."""
    if ln is None:
        return None
    if ln.find(f"{A_NS}noFill") is not None:
        return "none"
    clr = ln.find(f"{A_NS}solidFill/{A_NS}srgbClr")
    return "?" if clr is None else clr.get("val", "?")


def _deck_shapes(deck: bytes) -> list[dict[str, Any]]:
    """Every ``p:sp`` of the slide in paint order: name, descr, fill, preset, its outline (``line``:
    None with no ``a:ln``, ``"none"`` for ``a:noFill``, else the stroke's colour), its box and (for
    a custom geometry) its points in SLIDE points, and (for a text box) its paragraphs' runs."""
    root = ET.fromstring(_slide_xml(deck))
    out: list[dict[str, Any]] = []
    for sp in root.iter(f"{P_NS}sp"):
        cnv = sp.find(f".//{P_NS}cNvPr")
        assert cnv is not None
        sppr = sp.find(f"{P_NS}spPr")
        assert sppr is not None
        off = sppr.find(f"{A_NS}xfrm/{A_NS}off")
        ext = sppr.find(f"{A_NS}xfrm/{A_NS}ext")
        assert off is not None and ext is not None
        ox, oy = int(off.get("x", "0")) / EMU, int(off.get("y", "0")) / EMU
        fill = sppr.find(f"{A_NS}solidFill/{A_NS}srgbClr")
        ln = sppr.find(f"{A_NS}ln")
        prst = sppr.find(f"{A_NS}prstGeom")
        pts = [
            (ox + int(pt.get("x", "0")) / EMU, oy + int(pt.get("y", "0")) / EMU)
            for pt in sppr.iter(f"{A_NS}pt")
        ]
        paras = [[_run_of(r) for r in para.iter(f"{A_NS}r")] for para in sp.iter(f"{A_NS}p")]
        out.append(
            {
                "name": cnv.get("name"),
                "descr": cnv.get("descr"),
                "fill": None if fill is None else fill.get("val"),
                "line": _outline(ln),
                "prst": None if prst is None else prst.get("prst"),
                "custom": sppr.find(f"{A_NS}custGeom") is not None,
                "box": (
                    ox,
                    oy,
                    ox + int(ext.get("cx", "0")) / EMU,
                    oy + int(ext.get("cy", "0")) / EMU,
                ),
                "points": pts,
                "paras": paras,
            }
        )
    return out


# ── reading a PDF ────────────────────────────────────────────────────────────────────────────


def _inflated(data: bytes) -> list[bytes]:
    out = []
    for m in re.finditer(rb"/Length (\d+) >>\nstream\n", data):
        out.append(zlib.decompress(data[m.end() : m.end() + int(m.group(1))]))
    return out


def _blocks(data: bytes) -> list[tuple[str, str]]:
    """Every ``% <name>`` block of every page, ``(name, ops)``, in paint order."""
    out: list[tuple[str, str]] = []
    for s in _inflated(data):
        text = s.decode("latin-1")
        name: str | None = None
        ops: list[str] = []
        for line in text.split("\n"):
            if line.startswith("% "):
                if name is not None:
                    out.append((name, "\n".join(ops)))
                name, ops = line[2:], []
            elif name is not None:
                ops.append(line)
        if name is not None:
            out.append((name, "\n".join(ops)))
    return [(n.encode("latin-1").decode("utf-8"), o) for n, o in out]


_NUM = r"(-?[\d.]+)"
_LIT = r"(?P<lit>\((?:\\.|[^\\)])*\))"


def _rgb_of(ops: str) -> str:
    """The last fill colour (``rg``) set before the path, as ``RRGGBB``."""
    m = re.findall(rf"{_NUM} {_NUM} {_NUM} rg", ops)
    assert m, ops
    return "".join(f"{round(float(v) * 255):02X}" for v in m[0])


def _clip_extent(ops: str) -> tuple[float, float, float, float] | None:
    """The clip rectangle before ``W n`` as SLIDE ``(x0, y0, x1, y1)`` (y unflipped)."""
    m = re.search(rf"{_NUM} {_NUM} {_NUM} {_NUM} re W n", ops)
    if m is None:
        return None
    x, y, w, h = (float(v) for v in m.groups())
    return x, 540.0 - (y + h), x + w, 540.0 - y


def _path_extent(ops: str) -> tuple[float, float, float, float]:
    """The extent of the painted path (after a clip) as SLIDE ``(x0, y0, x1, y1)``: the colour,
    width, dash and join state stripped, then every coordinate pair of its ``m`` / ``l`` / ``c``
    operators — or its ``re``."""
    line = ops.split("\n")[0]
    if " W n " in line:
        line = line.split(" W n ", 1)[1]
    line = re.sub(rf"{_NUM} {_NUM} {_NUM} (?:rg|RG)", " ", line)
    line = re.sub(r"\[[^\]]*\] 0 d", " ", line)
    line = re.sub(rf"{_NUM} w ", " ", line)
    line = line.replace("1 J 1 j", " ")
    m = re.search(rf"{_NUM} {_NUM} {_NUM} {_NUM} re", line)
    if m is not None:
        x, y, w, h = (float(v) for v in m.groups())
        return x, 540.0 - (y + h), x + w, 540.0 - y
    nums = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", line)]
    xs, ys = nums[0::2], nums[1::2]
    return min(xs), 540.0 - max(ys), max(xs), 540.0 - min(ys)


def _lit_bytes(lit: str) -> bytes:
    """A PDF literal string's bytes (the writer's escapes undone)."""
    out = bytearray()
    i = 0
    raw = lit[1:-1]
    while i < len(raw):
        ch = raw[i]
        if ch == "\\":
            nxt = raw[i + 1]
            if nxt.isdigit():
                out.append(int(raw[i + 1 : i + 4], 8))
                i += 4
                continue
            out.append(ord(nxt))
            i += 2
            continue
        out.append(ord(ch))
        i += 1
    return bytes(out)


_SYMBOL_BACK = {0x2D: MINUS, 0xAE: "\u2192", 0xAC: "\u2190"}


def _pdf_lines(ops: str) -> list[list[tuple[str, str, bytes]]]:
    """A text block's FILLED lines (the halo pass skipped), each its pieces ``(rgb, font, raw)``."""
    lines = []
    for line in ops.split("\n"):
        if " 1 Tr " in line or "BT" not in line:
            continue
        pieces: list[tuple[str, str, bytes]] = []
        rgb = ""
        for m in re.finditer(
            rf"(?P<rg>{_NUM} {_NUM} {_NUM} rg)|/(?P<f>F\d) [\d.]+ Tf {_LIT} ?Tj",
            line,
        ):
            if m.group("rg"):
                rgb = "".join(f"{round(float(v) * 255):02X}" for v in m.group("rg").split()[:3])
            else:
                pieces.append((rgb, m.group("f"), _lit_bytes(m.group("lit"))))
        lines.append(pieces)
    return lines


def _decode(font: str, raw: bytes) -> str:
    if font == "F3":
        return "".join(_SYMBOL_BACK[b] for b in raw)
    return raw.decode("cp1252")


# ── the finished part's one colour ───────────────────────────────────────────────────────────


def _lum(hex6: str) -> float:
    def ch(v: int) -> float:
        c = v / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (int(hex6[i : i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def _ratio(a: str, b: str) -> float:
    hi, lo = sorted((_lum(a), _lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def _best_ink(hue: str) -> str:
    best = "FFFFFF"
    for ink in ("1C2330", "000000"):
        if _ratio(ink, hue) > _ratio(best, hue):
            best = ink
    return best


#: The one look, TYPED from R-A196-1 (the operator's test 1 of 2.10: "uniformly shown the same way
#: in all swimlanes in the same color"): the finished part, its mark and what stands over it.
DONE, OPPOSITE = "1A1A1A", "FFFFFF"


def test_the_finished_part_is_one_colour_for_both_writers() -> None:
    """lead note: WAS ``test_lane_tone_is_the_rule_over_each_print_hue_and_its_ink``: THE TONE RULE
    of LODESTAR 2.5 gave ten tones, one a swimlane colour, and POLARIS² daylight the same ten. Ten
    became one, and the PDF paints the deck's own two constants."""
    assert (pp.DONE_PART, pp.DONE_OPPOSITE) == (DONE, OPPOSITE)
    assert pdf_mod.DONE_PART is pp.DONE_PART and pdf_mod.DONE_OPPOSITE is pp.DONE_OPPOSITE


def test_every_print_hue_is_told_apart_from_the_finished_part_and_its_mark() -> None:
    """A letter over the finished part keeps 4.5:1 (it is the opposite now, WAS the bar's own ink on
    a tone made for it); the 1-pt mark, in that opposite, 3:1 against the part and against all ten
    hues, so a letter the exports set white in doubt has that too; and the part itself 2.5:1 from
    every hue. lead note: RENAMED, WAS ``..._its_ink_at_4_5_on_its_tone_and_its_mark_at_3``."""
    assert _ratio(OPPOSITE, DONE) >= 4.5
    assert min(_ratio(OPPOSITE, h) for h in pp.LANE_PALETTE) >= 3.0
    assert min(_ratio(DONE, h) for h in pp.LANE_PALETTE) >= 2.5
    assert [pp.contrast_ink(h) for h in pp.LANE_PALETTE] == [_best_ink(h) for h in pp.LANE_PALETTE]


def test_the_pdf_rounds_its_corners_with_the_decks_one_constant() -> None:
    """GA-D2c-13: one NUMBER, one literal — the PDF's roundRect radius is the deck's."""
    assert pp._ROUND_F == 0.16667
    assert pdf_mod._ROUND_F is pp._ROUND_F


# ── done_span_points ─────────────────────────────────────────────────────────────────────────


def _inside_round(pt: tuple[float, float], x0: float, x1: float, y0: float, h: float) -> bool:
    x, y = pt
    r = min(x1 - x0, h) * 0.16667
    tol = 0.01
    if x < x0 - tol or x > x1 + tol or y < y0 - tol or y > y0 + h + tol:
        return False
    cx = min(max(x, x0 + r), x1 - r)
    cy = min(max(y, y0 + r), y0 + h - r)
    return math.hypot(x - cx, y - cy) <= r + tol


SPAN_CASES = [
    (w, h, at, mark)
    for w in (0.5, 3.0, 30.0)
    for h in (6.0, 9.0)
    for at in ("0.1pt", "radius", "middle", "x1")
    for mark in (False, True)
]


@pytest.mark.parametrize(
    ("w", "h", "at", "mark"),
    SPAN_CASES,
    ids=[f"{w}x{h}-{a}-{'mark' if m else 'span'}" for w, h, a, m in SPAN_CASES],
)
def test_done_span_points_stay_inside_the_bar(w: float, h: float, at: str, mark: bool) -> None:
    """The span's outline: non-empty, closed, every point inside the bar's rounded rectangle
    (radius ``min(w, h) x 0.16667``) within 0.01 pt and inside ``left .. px`` within 1e-9 — so
    no corner of the span pokes past the bar's round corner. Seen red: ``AttributeError``."""
    x0, y0 = 100.0, 50.0
    x1 = x0 + w
    px = {
        "0.1pt": x0 + 0.1,
        "radius": x0 + min(w, h) * 0.16667,
        "middle": x0 + w / 2,
        "x1": x1,
    }[at]
    left = max(x0, px - 1) if mark else None
    pts = pp.done_span_points(x0, x1, y0, h, px, left=left)
    assert len(pts) >= 4 and pts[0] == pts[-1]
    assert all(_inside_round(p, x0, x1, y0, h) for p in pts)
    lo = x0 if left is None else left
    assert all(lo - 1e-9 <= x <= px + 1e-9 for x, _y in pts)
    assert max(x for x, _y in pts) == pytest.approx(px, abs=1e-9)
    assert min(x for x, _y in pts) == pytest.approx(lo, abs=1e-9)


#: The two NUMBERS of the outline, TYPED here (D2c-v2 defect 1: "inside the bar" alone let a
#: radius of 0.2 and ONE segment per arc pass): DrawingML's roundRect corner, 16.667 % of the
#: shorter side, and 8 straight segments per quarter arc — a vertex every 90 / 8 = 11.25 degrees.
RADIUS_F = 0.16667
ARC_STEP_DEG = 90.0 / 8


@pytest.mark.parametrize(
    ("w", "h", "at", "mark"),
    SPAN_CASES,
    ids=[f"{w}x{h}-{a}-{'mark' if m else 'span'}" for w, h, a, m in SPAN_CASES],
)
def test_done_span_points_follow_the_bars_rounded_edge(
    w: float, h: float, at: str, mark: bool
) -> None:
    """The outline FOLLOWS the bar's edge, not merely stays inside it. Every vertex not on a clip
    edge lies ON the bar's rounded rectangle: on a straight side within 1e-9 pt, or in a corner
    at EXACTLY the radius ``min(w, h) x 0.16667`` from the corner's centre (1e-9) and at a whole
    multiple of 11.25 degrees (1e-6: 8 segments per quarter arc); every segment's midpoint off a
    clip edge within 0.01 pt of the edge (the chord of an 11.25-degree step sags 0.0048 x r, at
    most 0.0072 pt here). An unclipped outline (``px = x1``, no ``left``) shows every one of the
    4 x 7 interior arc steps. Seen red: radius 0.2 (``bad`` vertices), ``_ARC_STEPS`` 1 and 7."""
    x0, y0 = 100.0, 50.0
    x1 = x0 + w
    r = min(w, h) * RADIUS_F
    px = {"0.1pt": x0 + 0.1, "radius": x0 + r, "middle": x0 + w / 2, "x1": x1}[at]
    left = max(x0, px - 1) if mark else None
    pts = pp.done_span_points(x0, x1, y0, h, px, left=left)

    def on_clip(x: float) -> bool:
        return abs(x - px) < 1e-9 or (left is not None and abs(x - left) < 1e-9)

    def corner(x: float, y: float) -> tuple[float, float] | None:
        """The centre of the corner arc whose zone holds ``(x, y)`` strictly, else None."""
        e = 1e-9
        cx = x0 + r if x < x0 + r - e else x1 - r if x > x1 - r + e else None
        cy = y0 + r if y < y0 + r - e else y0 + h - r if y > y0 + h - r + e else None
        return None if cx is None or cy is None else (cx, cy)

    def off_edge(x: float, y: float) -> float:
        c = corner(x, y)
        if c is not None:
            return abs(math.hypot(x - c[0], y - c[1]) - r)
        return min(abs(x - x0), abs(x - x1), abs(y - y0), abs(y - y0 - h))

    steps: set[tuple[tuple[float, float], int]] = set()
    bad = []
    for x, y in pts:
        if on_clip(x):
            continue
        c = corner(x, y)
        if c is None:
            if off_edge(x, y) > 1e-9:
                bad.append(("side", x, y))
            continue
        k = math.degrees(math.atan2(y - c[1], x - c[0])) / ARC_STEP_DEG
        if abs(math.hypot(x - c[0], y - c[1]) - r) > 1e-9 or abs(k - round(k)) > 1e-6:
            bad.append(("corner", x, y, k))
        steps.add((c, round(k) % 32))
    for a, b in pairwise(pts):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if not (on_clip(a[0]) and on_clip(b[0])) and not on_clip(m[0]) and off_edge(*m) > 0.01:
            bad.append(("chord", m))
    assert bad == []
    if at == "x1" and not mark:
        assert len(steps) == 4 * 7


def test_a_span_of_no_width_is_no_points() -> None:
    """GA-D2c-03: ``px <= x0`` or ``left >= px`` is ``[]`` (LAW 2: nothing, never an error)."""
    assert pp.done_span_points(10.0, 40.0, 5.0, 6.0, 10.0) == []
    assert pp.done_span_points(10.0, 40.0, 5.0, 6.0, 9.0) == []
    assert pp.done_span_points(10.0, 40.0, 5.0, 6.0, 20.0, left=20.0) == []


# ── the span, the mark, the check ────────────────────────────────────────────────────────────


def _bar_top(lay: Any, p: Any) -> tuple[float, float]:
    return p.y - lay.bar_h / 2, p.y + lay.bar_h / 2


def _paint_extents(fmt: str, data: bytes, prefix: str) -> list[dict[str, Any]]:
    """Each painted shape named ``prefix<name>`` in paint order: its name, its x / y extent in
    slide points, its fill, whether it is clipped / a custom path, and the index in paint order."""
    out = []
    if fmt == "pptx":
        for i, s in enumerate(_deck_shapes(data)):
            if s["name"].startswith(prefix):
                if s["points"]:
                    xs = [x for x, _ in s["points"]]
                    ys = [y for _, y in s["points"]]
                    ext = (min(xs), min(ys), max(xs), max(ys))
                else:
                    ext = s["box"]
                out.append(
                    {"name": s["name"], "ext": ext, "fill": s["fill"], "clip": s["custom"], "i": i}
                )
    else:
        for i, (name, ops) in enumerate(_blocks(data)):
            if name.startswith(prefix):
                clip = _clip_extent(ops)
                path = _path_extent(ops)
                if clip is not None:
                    ext = (
                        max(clip[0], path[0]),
                        max(clip[1], path[1]),
                        min(clip[2], path[2]),
                        min(clip[3], path[3]),
                    )
                else:
                    ext = path
                out.append(
                    {
                        "name": name,
                        "ext": ext,
                        "fill": _rgb_of(ops),
                        "clip": clip is not None,
                        "i": i,
                    }
                )
    return out


def _order(fmt: str, data: bytes) -> list[str]:
    if fmt == "pptx":
        return [s["name"] for s in _deck_shapes(data)]
    return [n for n, _o in _blocks(data)]


FMTS = ("pptx", "pdf")
SPAN_IDS = ("TL", "CMP", "SSI-T", "SSI-C", "SLK", "INS", "LONG")


def _begins(p: Any) -> float:
    """Where a bar's first work was done: its drawn left end, or its first piece in view."""
    return float(p.pieces[0][0] if p.pieces else p.x0)


@pytest.mark.parametrize("case", SPAN_IDS)
@pytest.mark.parametrize("fmt", FMTS)
def test_each_exporter_paints_one_done_span_per_shaded_item(fmt: str, case: str) -> None:
    """One SPAN (``Done part: <name>``, a clipped / custom shape) per item whose layout carries
    ``progress_x`` — exactly — from the bar's drawn left end to ``progress_x`` within 0.01 pt,
    inside the bar's height, in the one finished colour, painted RIGHT AFTER its ``Activity:`` bar
    (so before its check, its label and its dates). HEAD's CHECK keeps its name ``Done: <name>``
    and stays a disc (never clipped): TL 3 / 6, CMP 6 / 7 — 6, the complete SUMMARY, has
    both (lead note, 2026-12-28, ADR-0598: WAS a check and NO span). Seen red: no span painted."""
    lay = FIXTURES[case]()
    spans, _marks, checks = EXPECTED[case]
    # lead note: a split bar (LODESTAR 2.9) has no ``progress_x``: its finished runs run from its
    # first piece's start to where its work ended, and ``test_onepager_split_exports.py`` holds
    # each of them to its own piece
    shaded = [p for p in lay.items if p.progress_x is not None or p.shaded]
    assert {p.uid for p in shaded} == spans  # the case's teeth, on the layout first
    assert {p.uid for p in shaded if p.progress_x is None} == (SSI_SPLIT & spans)
    if case == "TL":
        assert {p.uid: p.done_part for p in lay.items} == {
            "1": 0.428571,
            "2": 0.75,
            "3": 1.0,
            "4": None,
            "5": 1.0,
            "6": 1.0,
        }
    if case == "CMP":
        assert {p.uid: p.done_part for p in lay.items if p.x0 is not None and not p.milestone} == {
            "1": 0.428571,
            "2": 0.75,
            "3": 0.5,
            "6": 1.0,
            "7": 1.0,
        }
    data = _render(lay, fmt)
    painted = _paint_extents(fmt, data, "Done part: ")
    print(case, fmt, "spans", len(painted))
    assert [s["name"] for s in painted] == [f"Done part: {p.name}" for p in shaded]
    order = _order(fmt, data)
    for p, s in zip(shaded, painted, strict=True):
        top, bot = _bar_top(lay, p)
        x0, y0, x1, y1 = s["ext"]
        assert s["clip"]
        end = p.progress_x if p.progress_x is not None else p.shaded[-1][1]
        assert x0 == pytest.approx(_begins(p), abs=0.01) and x1 == pytest.approx(end, abs=0.01)
        assert top - 0.01 <= y0 and y1 <= bot + 0.01
        assert s["fill"] == DONE  # lead note: WAS its hue's own tone
        assert order[s["i"] - 1] == f"Activity: {p.name}"
        after = order[s["i"] + 1 :]
        assert f"Label: {p.name}" in after
    if checks is not None:
        discs = _paint_extents(fmt, data, "Done: ")
        assert sorted(d["name"] for d in discs) == sorted(
            f"Done: {p.name}" for p in lay.items if p.uid in checks
        )
        assert not any(d["clip"] for d in discs)


@pytest.mark.parametrize("case", SPAN_IDS)
@pytest.mark.parametrize("fmt", FMTS)
def test_each_exporter_paints_one_done_mark_per_bar_done_short_of_its_end(
    fmt: str, case: str
) -> None:
    """The thin line where "done" ends (ruling 22): ``Done mark: <name>`` exactly where
    ``progress_x < x1`` (never on a whole bar: TL 3 / 5, CMP 7, SSI 7195), 1 pt wide —
    ``px - 1 .. px`` within 0.01 pt, or half of a part under 2 pt (lead note: R-A196-7, WAS all of a
    part under 1 pt; no bar here has one) — inside the bar's height, in the one opposite
    colour (white on the orange TL 2), right after its span. LONG's mark
    stands within half a point of its bar's end: the comparison is ``<`` itself, not ``< x1 - d``.
    Seen red: none painted; the mark at ``px < x1 - 0.5`` (mutants N3 / N3p) on LONG."""
    from reports import percent_look as look  # here: it reads blocks with this module's reader

    lay = FIXTURES[case]()
    _spans, marks, _checks = EXPECTED[case]
    marked = [p for p in lay.items if p.mark or (p.progress_x is not None and p.progress_x < p.x1)]
    assert {p.uid for p in marked} == marks
    # lead note: WAS a mark on each; none under a letter now (R-A196-10): ``percent_look`` works out
    # from the file which those are
    crossed = [p.name for p in marked if p.uid in CROSSED.get(case, set())]
    assert [n for page in look.left_out(_render(lay, fmt), fmt) for n in page] == crossed
    marked = [p for p in marked if p.name not in crossed]
    if case == "LONG":  # the case's teeth: a done point within half a point of the bar's end
        (p,) = marked
        assert (p.start, p.finish, p.done_part) == ("2020-01-01", "2026-03-27", 0.999561)
        print("LONG x1 - progress_x", p.x1 - p.progress_x)
        assert 0 < p.x1 - p.progress_x < 0.5
    assert lay.date_runs
    data = _render(lay, fmt)
    painted = _paint_extents(fmt, data, "Done mark: ")
    print(case, fmt, "marks", len(painted))
    assert [s["name"] for s in painted] == [f"Done mark: {p.name}" for p in marked]
    order = _order(fmt, data)
    for p, s in zip(marked, painted, strict=True):
        top, bot = _bar_top(lay, p)
        x0, y0, x1, y1 = s["ext"]
        end = p.progress_x if p.progress_x is not None else p.shaded[-1][1]
        begin = p.x0 if p.progress_x is not None else p.shaded[-1][0]
        assert x0 == pytest.approx(max((begin + end) / 2, end - 1), abs=0.01)
        assert x1 == pytest.approx(end, abs=0.01)
        assert top - 0.01 <= y0 and y1 <= bot + 0.01
        assert s["fill"] == OPPOSITE  # lead note: WAS its hue's inside ink, black on three
        assert order[s["i"] - 1] == f"Done part: {p.name}"
    if case == "TL":
        assert {s["name"]: s["fill"] for s in painted} == {"Done mark: Activity 2": "FFFFFF"}


#: The PDF bar's own edge, TYPED: white (``1 1 1 RG``) at 0.5 pt — brief item 3's ``line _WHITE
#: 0.5`` for the span, the bar's ``line=_WHITE`` at its default width.
WHITE_EDGE = "1 1 1 RG 0.5 w "


def _after_state(ops: str) -> str:
    """A block's path and paint operator: the first line after its clip and its colour / width
    state (``... rg``, ``... RG``, ``... w``)."""
    line = ops.split("\n")[0]
    if " W n " in line:
        line = line.split(" W n ", 1)[1]
    return re.sub(rf"^(?:q )?(?:{_NUM} {_NUM} {_NUM} (?:rg|RG) |{_NUM} w )*", "", line, count=1)


@pytest.mark.parametrize("case", ("TL", "CMP", "SSI-T", "SSI-C", "LONG"))
def test_the_pdf_span_restrokes_the_bars_white_edge_on_the_bars_own_path(case: str) -> None:
    """The PDF SPAN fills the bar's OWN path — so it covers the inner half of the bar's white
    0.5-pt edge — and re-strokes that edge white at 0.5 pt (``B``: fill, then stroke); the MARK
    is fill only (``f``, no stroke). Without the re-stroke the edge reads half as wide over the
    finished part: rasterised at 2400 dpi (D2c-fix-v2), ``line=None`` on the span changes 60873
    pixels by up to 225 / 255 on TL's first bar. Seen red: ``line=None`` on the span."""
    data = _render(FIXTURES[case](), "pdf")
    bars: dict[str, str] = {}
    spans = marks = 0
    for name, ops in _blocks(data):
        if name.startswith("Activity: "):
            bars[name.removeprefix("Activity: ")] = ops
        elif name.startswith("Done part: "):
            bar = bars[name.removeprefix("Done part: ")]
            assert WHITE_EDGE in bar.split("\n")[0]
            # lead note: a split bar's finished part (LODESTAR 2.9) is one operator a finished
            # piece, each on that piece's own path — one of those its bar is made of
            for op_line in ops.split("\n"):
                assert WHITE_EDGE in op_line
                path = _after_state(op_line)
                assert path.endswith(" B Q") and path.count(" m ") == 1
                assert path.removesuffix(" B Q") in _after_state(bar)
                assert path == _after_state(bar) or _after_state(bar).count(" m ") > 1
            spans += 1
        elif name.startswith("Done mark: "):
            bar = bars[name.removeprefix("Done mark: ")]
            assert " RG " not in ops.split("\n")[0]
            path = _after_state(ops)
            assert path.endswith(" f Q") and path.removesuffix(" f Q") in _after_state(bar)
            assert _after_state(bar).count(" m ") > 1 or path[:-4] == _after_state(bar)[:-4]
            marks += 1
    left_out = len(CROSSED.get(case, ()))  # lead note: R-A196-10, WAS none
    assert (spans, marks + left_out) == (len(EXPECTED[case][0]), len(EXPECTED[case][1]))


@pytest.mark.parametrize("fmt", FMTS)
def test_a_done_point_on_the_bars_left_end_paints_nothing_and_raises_nothing(fmt: str) -> None:
    """GA-D2c-03, LAW 2: a hand-made ``Placed`` whose ``progress_x`` is its bar's left end — the
    outline clips to nothing — exports with no ``Done part:`` and no ``Done mark:``, and no
    exception (``_Slide.freeform([])`` raises at HEAD)."""
    lay = _tl()
    items = [dataclasses.replace(p, progress_x=p.x0) if p.uid == "1" else p for p in lay.items]
    data = _render(dataclasses.replace(lay, items=items), fmt)
    names = _order(fmt, data)
    assert "Done part: Activity 1" not in names and "Done mark: Activity 1" not in names
    assert "Done part: Activity 2" in names  # the rest of the slide still paints its spans


# ── the slack run ────────────────────────────────────────────────────────────────────────────


RUN_IDS = ("SLK", "NEG", "INS", "SSI-C")
RUNS = {"SLK": 4, "NEG": 4, "INS": 2, "SSI-C": 9}


def _label_lines(fmt: str, data: bytes, name: str) -> list[list[tuple[str, str, bool, bytes]]]:
    """The painted label ``Label: <name>``: its lines, each its runs / pieces as
    ``(text, colour, bold, raw)`` (``raw`` the PDF piece's bytes; the deck's text as UTF-8)."""
    if fmt == "pptx":
        shape = next(s for s in _deck_shapes(data) if s["name"] == f"Label: {name}")
        return [[(t, c, b, t.encode()) for t, c, b in para] for para in shape["paras"]]
    ops = next(o for n, o in _blocks(data) if n == f"Label: {name}")
    assert "% squeezed" not in ops and re.search(r"BT (?!100 )[\d.]+ Tz", ops) is None
    return [
        [
            (_decode(f, raw), rgb, f in ("F2", "F3"), raw if f != "F3" else b"")
            for rgb, f, raw in line
        ]
        for line in _pdf_lines(ops)
    ]


@pytest.mark.parametrize("case", RUN_IDS)
@pytest.mark.parametrize("fmt", FMTS)
def test_the_slack_run_follows_the_label_in_the_neutral_ink(fmt: str, case: str) -> None:
    """The run ``p.slack`` ends the label's LAST line, after a space (and after any delta run),
    bold, in ``5B6675`` — or, inside its bar, the bar's inside ink — never a status colour; a
    U+2212 is the minus sign itself in the deck and Symbol's minus (``/F3``) in the PDF, never
    an ASCII ``-`` in a Helvetica piece; no slack label is squeezed (``Tz``).
    Seen red: no run painted."""
    lay = FIXTURES[case]()
    slacked = [p for p in lay.items if p.slack]
    assert len(slacked) == RUNS[case]
    if case == "INS":
        assert [p.uid for p in slacked if p.inside] == ["1"]
    if case == "NEG":
        assert any(MINUS in p.slack for p in slacked)
    data = _render(lay, fmt)
    for p in slacked:
        last = _label_lines(fmt, data, p.name)[-1]
        want = " " + p.slack
        got, k = "", len(last)
        while k > 0 and len(got) < len(want):
            k -= 1
            got = last[k][0] + got
        assert got == want, (p.uid, last)
        ink = INK[lay.lanes[p.lane].color % 10] if p.inside else MUTED
        for text, color, bold, raw in last[k:]:
            assert bold and color == ink and color not in STATUS, (p.uid, text, color)
            assert b"-" not in raw
        if p.delta:
            assert "".join(r[0] for r in last[:k]).endswith(" " + p.delta)


@pytest.mark.parametrize("fmt", FMTS)
def test_a_timeline_and_a_compare_slide_without_slack_paint_no_run(fmt: str) -> None:
    """``slack`` is ``""`` on every Timeline item and on CMP: no label carries ``DS ``."""
    for lay in (_tl(), _cmp()):
        assert not any(p.slack for p in lay.items)
        data = _render(lay, fmt)
        for p in lay.items:
            text = "".join(t for line in _label_lines(fmt, data, p.name) for t, *_r in line)
            assert "DS " not in text


#: A label holding BOTH runs, BY HAND (``_chain``: the target 4 stands on Friday 3/6 in PRIOR):
#: VAR moves it to Monday 3/9 -> slipped ``+3 cal d`` (3/9 - 3/6), the slip red; VARNEG to
#: Wednesday 3/4 -> pulled in ``<U+2212>2 cal d`` (3/4 - 3/6), the pull-in green. 4 is the
#: target: its slack run reads ``DS 0.00 d (target)``.
VAR = {
    "VAR": (9, "slipped", "+3 cal d", "B3261E"),
    "VARNEG": (4, "pulled in", MINUS + "2 cal d", "1E7B34"),
}


@pytest.mark.parametrize("case", tuple(VAR))
@pytest.mark.parametrize("fmt", FMTS)
def test_a_label_with_a_delta_and_a_slack_run_paints_the_delta_first(
    fmt: str, case: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Brief item 5: the delta run exactly as before, THEN the slack run. The SHIPPED slide sets no
    delta on a compared row (flag F1 ``LABEL_VARIANCE = False``, ADR-0545) and no slack on a risk
    row, so no label carries both — but the flag is ONE constant and the run is a path of the
    painter (as ``test_onepager_links`` judges it), so this slide is built with the flag ON: row 4
    ends ``<label> <delta> <slack>``, the delta bold in its status colour, the slack run bold in
    ``5B6675``. Seen red: the slack run placed before the delta (mutant X4)."""
    day, status, delta, color = VAR[case]
    monkeypatch.setattr(oc, "LABEL_VARIANCE", True)
    p0, c0 = _pair(_chain(3), _chain(3, target_day=day), 4, show=True)
    lay = oc.build_compare_layout(oc.compare_onepager_docs(p0, c0), TODAY, "t")
    both = [p for p in lay.items if p.delta and p.slack]
    assert [(p.uid, p.status, p.delta, p.slack, p.inside) for p in both] == [
        ("4", status, delta, "DS 0.00 d (target)", False)
    ]
    p = both[0]
    last = _label_lines(fmt, _render(lay, fmt), p.name)[-1]
    text = "".join(t for t, *_r in last)
    assert text.endswith(f" {delta} DS 0.00 d (target)"), last
    # character by character (a PDF minus is a Symbol piece of its own): the delta's characters
    # in its status ink, then the slack run's in the neutral ink — each bold
    ink = [(c, b) for t, c, b, _raw in last for _ch in t]
    s0 = len(text) - len("DS 0.00 d (target)")
    d0 = s0 - 1 - len(delta)
    assert ink[d0 : s0 - 1] == [(color, True)] * len(delta), last
    assert ink[s0:] == [(MUTED, True)] * (len(text) - s0), last


# ── the legend ───────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("case", ("TL", "CMP", "SLK"))
@pytest.mark.parametrize("fmt", FMTS)
def test_the_legend_paints_progress_and_slack_with_their_own_glyphs(fmt: str, case: str) -> None:
    """``Legend: <PROGRESS_LEGEND>``: the activity box 10 x 5 in the first lane hue ``2E5C9A`` and
    its left 6 pt finished, ``1A1A1A``; ``Legend: driving slack`` (SLK only — the only
    legend listing ``slack``) a bold ``DS`` in ``5B6675``. No legend entry but a lane's is a lane
    chip (``LANE_PALETTE[colour]``). The box is a ROUNDED rectangle in both exporters and the tone
    part is never stroked. Seen red: both were ``8C6D46`` chips at HEAD; the box as a ``rect``
    (mutants L14 / L13), the part stroked white (L10 / L10p)."""
    lay = FIXTURES[case]()
    kinds = [e.kind for e in lay.legend]
    assert "progress" in kinds and (("slack" in kinds) == (case == "SLK"))
    prog = next(e for e in lay.legend if e.kind == "progress")
    assert prog.label == op.PROGRESS_LEGEND
    cy = prog.y - 2.5
    data = _render(lay, fmt)
    glyphs = _paint_extents(fmt, data, f"Legend: {op.PROGRESS_LEGEND}")
    assert len(glyphs) == 2
    box, part = glyphs
    assert box["fill"] == "2E5C9A" and not box["clip"]
    assert box["ext"] == pytest.approx((prog.x, cy - 2.5, prog.x + 10, cy + 2.5), abs=0.01)
    assert part["fill"] == DONE and part["clip"]
    assert part["ext"][0] == pytest.approx(prog.x, abs=0.01)
    assert part["ext"][2] == pytest.approx(prog.x + 6, abs=0.01)
    assert cy - 2.5 - 0.01 <= part["ext"][1] and part["ext"][3] <= cy + 2.5 + 0.01
    # D2c-r2v defects 1 and 3: the box is the bar's ROUNDED rectangle (a plain ``rect`` passed
    # every line above), and its tone part is FILL only (a white stroke passed them too). BY HAND:
    # r = min(10, 5) x 0.16667 = 0.83335 pt, so the PDF outline starts at (x + 0.83335, cy - 2.5),
    # page y 540 - (cy - 2.5), and runs line / quarter-curve four times: m l c l c l c l c h.
    if fmt == "pptx":
        b, t = [s for s in _deck_shapes(data) if s["name"] == f"Legend: {op.PROGRESS_LEGEND}"]
        assert b["prst"] == "roundRect" and not b["custom"], b
        assert t["custom"] and t["line"] == "none", t
    else:
        b_ops, t_ops = [o for n, o in _blocks(data) if n == f"Legend: {op.PROGRESS_LEGEND}"]
        path = _after_state(b_ops)
        verbs = re.findall(r"(?<![\w.-])(?:re|[mlchfBS])(?![\w.])", path)
        assert verbs == ["m", "l", "c", "l", "c", "l", "c", "l", "c", "h", "f"], path
        m0 = re.match(rf"{_NUM} {_NUM} m ", path)
        assert m0 is not None, path
        assert float(m0.group(1)) == pytest.approx(prog.x + 0.83335, abs=6e-4)
        assert float(m0.group(2)) == pytest.approx(540 - (cy - 2.5), abs=6e-4)
        assert " RG " not in t_ops.split("\n")[0], t_ops
        assert _after_state(t_ops) == path  # the box's own rounded path, filled, never stroked
    names = _order(fmt, data)
    if case == "SLK":
        e = next(e for e in lay.legend if e.kind == "slack")
        if fmt == "pptx":
            ds = next(s for s in _deck_shapes(data) if s["name"] == "Legend: driving slack")
            assert ds["paras"] == [[("DS", MUTED, True)]]
            assert ds["box"] == pytest.approx((e.x, e.y - 6, e.x + 10, e.y + 1), abs=0.01)
        else:
            ops = next(o for n, o in _blocks(data) if n == "Legend: driving slack")
            lines = _pdf_lines(ops)
            assert [[(rgb, f, raw) for rgb, f, raw in ln] for ln in lines] == [
                [(MUTED, "F2", b"DS")]
            ]
        assert names.count("Legend: driving slack") == 1
    else:
        assert "Legend: driving slack" not in names
    for e in lay.legend:
        if e.kind == "lane":
            continue
        chip = pp.LANE_PALETTE[e.color % 10]
        for g in _paint_extents(fmt, data, f"Legend: {e.label}"):
            if g["name"] == f"Legend: {e.label}":
                assert g["fill"] != chip, (e.kind, e.label)


#: Helvetica-Bold's AFM advances of ``D`` (722) and ``S`` (667), TYPED from the Adobe metrics (the
#: PDF writer's table is not read): ``DS`` at 6.5 pt = 1389 / 1000 x 6.5 = 9.0285 pt.
DS_AFM = 722 + 667


@cache
def _tl_slack() -> op.Layout:
    """TL with its ``today`` legend entry re-kinded ``slack`` BY HAND — the Timeline layout lists
    no slack entry (only the Compare legend does), but both Timeline painters carry the branch,
    so a hand entry is the only way to judge it there."""
    tl = _tl()
    today = next(e for e in tl.legend if e.kind == "today")
    hand = dataclasses.replace(today, kind="slack", label="DS: driving slack")
    return dataclasses.replace(tl, legend=[hand if e is today else e for e in tl.legend])


@pytest.mark.parametrize("case", ("SLK", "TL-hand"))
@pytest.mark.parametrize("fmt", FMTS)
def test_the_slack_legend_glyph_sits_in_its_cell_at_the_legend_size(fmt: str, case: str) -> None:
    """Brief item 6: ``Legend: driving slack`` is ``DS`` in the 10 x 7 cell ``(e.x, cy - 3.5)``,
    ``cy = e.y - 2.5``, centred, at ``lay.legend_pt`` — both slides (Timeline: a hand entry).
    BY HAND at legend_pt 6.5: the deck's run ``sz="650"`` (6.5 x 100) in the box ``(e.x, e.y - 6,
    e.x + 10, e.y + 1)``, ``algn="ctr"``; the PDF's ``6.5 Tf``, no squeeze (9.0285 < 10: ``100
    Tz``), its ``Tm`` x = e.x + (10 - 9.0285) / 2 = e.x + 0.48575 and its baseline = (cy - 3.5) +
    7 / 2 - 7.8 / 2 + 7.8 / 2 + 6.5 x 0.36 = cy + 2.34 (pitch 6.5 x 1.2 = 7.8, one line), i.e. PDF
    y = 540 - (e.y - 2.5 + 2.34) = 540 - e.y + 0.16 (SLK: e.x 108 -> 108.486, y 19.16).
    Seen red: the PDF glyph 40 pt right (X11), at a fixed 5.0 pt (X5); the deck's at 5.0 pt."""
    lay = _slk() if case == "SLK" else _tl_slack()
    assert lay.legend_pt == 6.5
    (e,) = [e for e in lay.legend if e.kind == "slack"]
    data = _render(lay, fmt)
    if fmt == "pptx":
        root = ET.fromstring(_slide_xml(data))
        sps = [
            sp
            for sp in root.iter(f"{P_NS}sp")
            if (c := sp.find(f".//{P_NS}cNvPr")) is not None
            and c.get("name") == "Legend: driving slack"
        ]
        assert len(sps) == 1
        rprs = list(sps[0].iter(f"{A_NS}rPr"))
        assert [r.get("sz") for r in rprs] == ["650"]
        assert [p.get("algn") for p in sps[0].iter(f"{A_NS}pPr")] == ["ctr"]
        (ds,) = [s for s in _deck_shapes(data) if s["name"] == "Legend: driving slack"]
        assert ds["box"] == pytest.approx((e.x, e.y - 6, e.x + 10, e.y + 1), abs=0.01)
    else:
        (ops,) = [o for n, o in _blocks(data) if n == "Legend: driving slack"]
        m = re.fullmatch(
            rf"q BT {_NUM} Tz 1 0 0 1 {_NUM} {_NUM} Tm {_NUM} {_NUM} {_NUM} rg "
            rf"/F2 {_NUM} Tf \(DS\) Tj ET Q",
            ops.strip(),
        )
        assert m is not None, ops
        tz, tm_x, tm_y, _r, _g, _b, tf = m.groups()
        assert pytest.approx(9.0285) == DS_AFM * 6.5 / 1000
        assert tz == "100" and tf == "6.5"
        assert float(tm_x) == pytest.approx(e.x + 0.48575, abs=6e-4)
        assert float(tm_y) == pytest.approx(540 - e.y + 0.16, abs=6e-4)


# ── LAW 1 ────────────────────────────────────────────────────────────────────────────────────


def _reset(lay: Any) -> Any:
    items = [
        dataclasses.replace(p, progress=None, progress_x=None, slack="", done_part=None)
        for p in lay.items
    ]
    return dataclasses.replace(lay, items=items)


@pytest.mark.parametrize("case", ("TL", "CMP", "SLK", "SSI-C"))
def test_no_slack_and_no_done_part_reach_any_alt_text(case: str) -> None:
    """LAW 1 (G38) PIN: with the record's fallback on (``settings`` given), every shape's alt
    text is what it is for the SAME layout with the four 2.5 item fields reset — no ``descr``
    gains a byte from a done part or a slack run; no ``DS `` in any. Teeth: mutant M6."""
    assert set(op.ADDED_2_5_ITEMS) == {"progress", "progress_x", "slack", "done_part"}
    lay = FIXTURES[case]()
    settings = {"case": case}
    ours = [s["descr"] for s in _deck_shapes(_render(lay, "pptx", settings=settings)) if s["descr"]]
    base = [
        s["descr"]
        for s in _deck_shapes(_render(_reset(lay), "pptx", settings=settings))
        if s["descr"]
    ]
    assert ours == base and len(ours) > 1
    assert not any("DS " in d for d in ours)


def _marks_tl() -> op.Layout:
    data = _mspdi(
        _with(_task(1, 2, last=9, percent=60, name=NAME_XML, tag=MARKS), stop=_at(5, "17:00:00"))
        + _task(4, 23, last=27, tag="x" * 120),
        defs=APART,
    )
    doc = _doc(data, (PHASE,))
    return op.build_layout(list(doc.items), TODAY, "t", extra_fields=doc.extra_fields)


def _marks_cmp() -> oc.CompareLayout:
    def one(day: int) -> bytes:
        return _mspdi(
            _with(
                _task(1, 2, last=9, percent=60, name=NAME_XML, tag=MARKS), stop=_at(5, "17:00:00")
            )
            + _task(4, day, after=1, name=TARGET_XML, tag="x" * 120),
            defs=APART,
        )

    p, c = _pair(one(23), one(24), 4, show=True, prior_extras=(PHASE,), current_extras=(PHASE,))
    return oc.build_compare_layout(oc.compare_onepager_docs(p, c), TODAY, "t")


def _all_bytes(fmt: str, data: bytes) -> list[bytes]:
    if fmt == "pptx":
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            return [z.read(n) for n in z.namelist()]
    return [data, *_inflated(data)]


@pytest.mark.parametrize("slide", ("timeline", "compare"))
@pytest.mark.parametrize("fmt", FMTS)
def test_a_named_item_is_painted_whole_and_escaped_and_its_extras_are_not(
    fmt: str, slide: str
) -> None:
    """LAW 1: a task named with the five marks, 60 % with a Stop, its SELECTED Phase holding the
    marks too, and an UNSELECTED Stage / Owner: every XML part parses; the span and the mark read
    back their names EXACTLY; the label's lines are the name's alone — since LODESTAR 2.7 (build
    2, item 10) no label carries an extra field, so the SELECTED value reaches no byte either,
    raw or escaped; the slack glyph's name is a constant and the run holds no name; the
    unselected values reach no byte (inflated PDF streams too). Seen red: the two span names (the
    rest a pin); the selected half red on the 2.6 tree (``abc21c37``), whose label carried it.

    LEAD NOTE (anti-weakening, ADR-0564): this was
    ``test_a_named_item_and_its_extras_are_painted_whole_and_escaped``; its "the label's lines
    hold the whole selected value" is INVERTED by the operator's item 10 (the selected value now
    reaches no painted byte, the same grep the unselected values get); the escaping of a selected
    value is now the Excel writer's (``test_onepager_extras_excel_only.py`` checks the column)."""
    lay = _marks_tl() if slide == "timeline" else _marks_cmp()
    p = next(q for q in lay.items if q.uid == "1")
    assert p.name == NAME and p.progress_x is not None and p.progress_x < p.x1
    assert "P1<b>" not in p.label + "".join(p.lines)
    data = _render(lay, fmt)
    names = _order(fmt, data)
    assert f"Done part: {NAME}" in names and f"Done mark: {NAME}" in names
    if fmt == "pptx":
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for n in z.namelist():
                if n.endswith((".xml", ".rels")):
                    ET.fromstring(z.read(n))
    lines = _label_lines(fmt, data, NAME)
    # lead note: the line WHOLE, less the slack run after it; WAS its first run, which held the name
    # and its number until the number became a run of its own (LODESTAR 2.10)
    whole = ["".join(run[0] for run in ln) for ln in lines]
    whole[-1] = whole[-1].removesuffix(f" {p.slack}" if p.slack else "")
    assert whole == (list(p.lines) if p.lines else [p.label]) and p.percent_label == "60%"
    if slide == "compare":
        assert "Legend: driving slack" in names
        assert p.slack and NAME not in p.slack and "Area" not in p.slack
        assert lines[-1][-1][0] == " " + p.slack
    for blob in _all_bytes(fmt, data):
        for bad in (b"S1<b>", b"S1&lt;b&gt;", UNSELECTED.encode(), b"P1<b>", b"P1&lt;b&gt;"):
            assert bad not in blob, bad
