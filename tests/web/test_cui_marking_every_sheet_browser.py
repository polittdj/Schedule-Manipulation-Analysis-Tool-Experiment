"""EVERY printed sheet of a POLARIS page carries the session's marking, top and bottom (Law 1).

R-56 / ADR-0565. The two ``.cui-banner`` bars (``web/chrome.py``'s ``_LAYOUT``) are in the page's
flow, so a page that prints to several sheets used to carry the marking on its FIRST and LAST sheet
only — measured on c04193ae: ``/help`` printed 21 Letter sheets marked ``[1, 0 x 19, 1]``, and the
One-Pager with a date window that holds nothing printed 6 sheets marked ``[1, 0, 0, 0, 0, 1]``, the
four between them holding task names. ``base.css`` now also draws the marking in the ``@page``
margin boxes of a NAMED page chosen by the bar's own class (``cui`` / ``unclassified``).

THE PAPER IS READ, not the stylesheet. Each page is printed by Chromium (``page.pdf``) on Letter
and A4, and the PDF is read by :class:`_Paper` — a std-lib reader (the file's own xref, each stream
by its own ``/Length``, each font's ``ToUnicode`` map) that recovers every text line of every sheet
with its height on the sheet and its ink, plus every filled shape. CI's browser job has no poppler;
on the machine this was written on the reader was checked against ``pdftotext`` sheet by sheet on 16
PDFs (pristine and changed, four pages, both sizes): the same marking count on every sheet.

Per sheet: exactly one text line in the top margin band (above the content area) and one in the
bottom band, each the page's OWN banner text (its DOM ``textContent``, as printed: uppercase), set
at the declared 8 pt (less 0.5 pt: a 1 pt marking is a dotted line) and in an ink at least 4.5:1 on
whatever ground lies under it — the ink AS PRINTED, composited over that ground at its fill alpha
(the PDF's ``/ca``, set by ``gs``): a marking at 6% prints as nothing, however black it is. Nothing
else shares those bands, so the marking covers nothing. Pages: ``/help`` (21 or 22 Letter sheets, by
the fonts) and the no-slide One-Pager; a CUI session, an UNCLASSIFIED session (whose sheets carry no
CUI text at all), and a Spanish one; all four themes with background graphics on and off. The
in-flow bars themselves print legibly in all four themes (their ground printed, above jarvis's
fixed scanline). The screen is untouched: the rules are removed and restored inside ONE page and
every element's box and style compared.

Each load-bearing check has a ``test_mutation_*`` twin: the served ``base.css`` is rewritten in the
page (a route — never the file on disk) and the same check goes red BY NAME: c04193ae's rules, a
rule scoped to the first sheet, a top-only rule (the paper check); the marking at 1 pt (the size
check, Letter and A4); the marking at ``rgba(0,0,0,.06)`` (the alpha check, Letter and A4); the
in-flow bars without the block; the block served outside print (the screen check). The reader's
fill-alpha state (``gs``, ``q`` / ``Q``, forms, the lowest alpha of a line) is held by a
hand-built sheet that needs no browser, because a Chromium margin box sets its alpha once.

The only skip is the suite's own module gate (no Python ``playwright``: the non-browser matrix);
CI's browser job installs it and fails on any skip.
"""

from __future__ import annotations

import math
import re
import socket
import threading
import time
import zlib
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

import pytest

from reports import page_space_population as pop
from schedule_forensics.ai.backend import AIConfig, Classification
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.chrome import _cui_marking
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING
from web.browser_chrome import chrome_kwargs

REPO = Path(__file__).resolve().parents[2]
BASE_CSS = REPO / "src" / "schedule_forensics" / "web" / "static" / "base.css"
#: ``base.css``'s print ``@page{margin:14mm}``: the content area starts this far into the sheet.
MARGIN_PT = 14 / 25.4 * 72
#: the marking's declared size (``base.css``: ``font:700 8pt``), and what a printed glyph may fall
#: short of it — Chromium prints 8pt as 7.99 pt; a 1 pt marking is a dotted line, not a marking.
MARKING_PT = 8.0
MARKING_PT_TOLERANCE = 0.5
FORMATS = ("Letter", "A4")
THEMES = ("console", "daylight", "apollo", "jarvis")
#: A One-Pager date window that holds nothing — the page draws no slide and prints its list.
EMPTY_WINDOW = ("1990-01-01", "1990-01-02")


# ── the paper: a std-lib reader of what each sheet of a Chromium PDF shows ──────────────────────


@dataclass
class _Sheet:
    height: float
    #: text lines, keyed by their baseline's distance from the TOP of the sheet (pt, rounded):
    #: (text, ink rgb 0..1)
    lines: dict[float, tuple[str, tuple[float, float, float]]] = field(default_factory=dict)
    #: filled shapes: (top, bottom, rgb) — distances from the top of the sheet
    fills: list[tuple[float, float, tuple[float, float, float]]] = field(default_factory=list)
    #: the glyph size (pt on the sheet: the ``Tf`` size x the text matrix x the CTM scale) of the
    #: smallest run on each line of ``lines``, keyed alike
    sizes: dict[float, float] = field(default_factory=dict)
    #: the lowest fill alpha (``/ca`` of the ExtGState the ``gs`` operator set) of any run on each
    #: line of ``lines``, keyed alike: 1.0 is opaque ink, 0.06 is ink you cannot see
    alphas: dict[float, float] = field(default_factory=dict)
    #: every glyph run, in paint order: (order, x, top) — where its baseline starts on the sheet
    runs: list[tuple[int, float, float]] = field(default_factory=list)
    #: every filled shape, in paint order: (order, left, right, top, bottom) on the sheet
    paints: list[tuple[int, float, float, float, float]] = field(default_factory=list)
    #: the sheet's width (pt, its ``/MediaBox``): R-104's witnesses judge a line WHOLLY on it
    width: float = 0.0

    def _order(self) -> int:
        return len(self.runs) + len(self.paints)


def _mul(m: tuple[float, ...], n: tuple[float, ...]) -> tuple[float, ...]:
    """PDF matrix product ``m x n`` (``[a b c d e f]`` row-vector convention)."""
    a, b, c, d, e, f = m
    a2, b2, c2, d2, e2, f2 = n
    return (
        a * a2 + b * c2,
        a * b2 + b * d2,
        c * a2 + d * c2,
        c * b2 + d * d2,
        e * a2 + f * c2 + e2,
        e * b2 + f * d2 + f2,
    )


_ID = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
_TOKEN = re.compile(
    rb"<([0-9A-Fa-f\s]*)>|\((?:\\.|[^\\)])*\)|/([^\s/\[\]()<>{}]+)|\[|\]"
    rb"|([A-Za-z'\"][A-Za-z*'\"]*\d?)|[-+]?(?:\d+\.?\d*|\.\d+)",
    re.S,
)
_ESCAPES = {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f"}


class _Paper:
    """The sheets of one PDF as printed: see the module docstring."""

    def __init__(self, data: bytes) -> None:
        self.data = data
        start = int(re.findall(rb"startxref\s+(\d+)", data)[-1])
        xref = re.match(rb"xref\s+(\d+)\s+(\d+)\s+", data[start:])
        assert xref is not None, "no classic cross-reference table"
        first, count = int(xref.group(1)), int(xref.group(2))
        rows = data[start + xref.end() :]
        self.at = {
            first + i: int(rows[20 * i : 20 * i + 10])
            for i in range(count)
            if rows[20 * i + 17 : 20 * i + 18] == b"n"
        }
        self._maps: dict[int, tuple[int, dict[int, str]]] = {}
        self.sheets = [self._sheet(n) for n in self._pages()]

    # objects
    def _head(self, num: int) -> bytes:
        found = re.compile(rb"\s*%d\s+0\s+obj\b" % num).match(self.data, self.at[num])
        assert found is not None, ("object not at its xref offset", num)
        ends = [
            i
            for i in (
                self.data.find(b"stream", found.end()),
                self.data.find(b"endobj", found.end()),
            )
            if i >= 0
        ]
        return self.data[found.end() : min(ends)]

    def _stream(self, num: int) -> bytes:
        head = re.compile(rb"\s*\d+\s+0\s+obj\s*<<(.*?)>>\s*stream(?:\r\n|\n)", re.S).match(
            self.data, self.at[num]
        )
        assert head is not None, ("not a stream", num)
        length = re.search(rb"/Length\s+(\d+)(\s+0\s+R\b)?", head.group(1))
        assert length is not None, ("a stream with no /Length", num)
        size = int(length.group(1))
        if length.group(2):
            size = int(self._head(size).strip())
        raw = self.data[head.end() : head.end() + size]
        tail = self.data[head.end() + size :]
        assert re.match(rb"(?:\r\n|\r|\n)?endstream\b", tail), ("not /Length long", num)
        if b"/FlateDecode" not in head.group(1):
            return raw
        inflate = zlib.decompressobj()
        out = inflate.decompress(raw)
        assert inflate.eof and not inflate.unused_data, ("a short deflate stream", num)
        return out

    def _dict(self, text: bytes, key: bytes) -> bytes:
        """``/key``'s dictionary in ``text``: an indirect ``N 0 R`` or an inline ``<<…>>``."""
        ref = re.search(rb"/" + key + rb"\s*(\d+)\s+0\s+R", text)
        if ref:
            return self._head(int(ref.group(1)))
        at = text.find(b"/" + key)
        if at < 0:
            return b""
        i = text.find(b"<<", at)
        depth = 0
        while i < len(text):
            if text.startswith(b"<<", i):
                depth, i = depth + 1, i + 2
            elif text.startswith(b">>", i):
                depth, i = depth - 1, i + 2
                if depth == 0:
                    return text[text.find(b"<<", at) : i]
            else:
                i += 1
        return b""

    def _pages(self) -> list[int]:
        root = re.search(rb"/Root\s+(\d+)\s+0\s+R", self.data[self.data.rfind(b"trailer") :])
        assert root is not None
        tree = re.search(rb"/Pages\s+(\d+)\s+0\s+R", self._head(int(root.group(1))))
        assert tree is not None
        order: list[int] = []

        def walk(num: int) -> None:
            head = self._head(num)
            if re.search(rb"/Type\s*/Pages\b", head):
                kids = re.search(rb"/Kids\s*\[([^\]]*)\]", head)
                assert kids is not None
                for ref in re.findall(rb"(\d+)\s+0\s+R", kids.group(1)):
                    walk(int(ref))
            else:
                order.append(num)

        walk(int(tree.group(1)))
        return order

    def _cmap(self, font: int) -> tuple[int, dict[int, str]]:
        if font in self._maps:
            return self._maps[font]
        head = self._head(font)
        width = 2 if re.search(rb"/Subtype\s*/Type0\b", head) else 1
        table: dict[int, str] = {}
        to_unicode = re.search(rb"/ToUnicode\s+(\d+)\s+0\s+R", head)
        if to_unicode:
            cmap = self._stream(int(to_unicode.group(1))).decode("latin-1")

            def text(hexs: str) -> str:
                return bytes.fromhex(hexs).decode("utf-16-be", "replace")

            for block in re.findall(r"beginbfchar(.*?)endbfchar", cmap, re.S):
                for src, dst in re.findall(r"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]*)>", block):
                    table[int(src, 16)] = text(dst)
            for block in re.findall(r"beginbfrange(.*?)endbfrange", cmap, re.S):
                for lo, hi, dst in re.findall(
                    r"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*(\[[^\]]*\]|<[0-9A-Fa-f]*>)", block
                ):
                    low, high = int(lo, 16), int(hi, 16)
                    if dst.startswith("["):
                        for k, each in enumerate(re.findall(r"<([0-9A-Fa-f]*)>", dst)):
                            table[low + k] = text(each)
                    else:
                        base = bytes.fromhex(dst[1:-1])
                        for k in range(high - low + 1):
                            code = (int.from_bytes(base, "big") + k).to_bytes(len(base), "big")
                            table[low + k] = code.decode("utf-16-be", "replace")
        self._maps[font] = (width, table)
        return self._maps[font]

    # content
    def _sheet(self, num: int) -> _Sheet:
        head = self._head(num)
        box = re.search(rb"/MediaBox\s*\[\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)", head)
        assert box is not None
        sheet = _Sheet(
            height=float(box.group(4)) - float(box.group(2)),
            width=float(box.group(3)) - float(box.group(1)),
        )
        resources = self._dict(head, b"Resources")
        contents = re.search(rb"/Contents\s*(?:(\d+)\s+0\s+R|\[([^\]]*)\])", head)
        assert contents is not None, ("a sheet with no content", num)
        refs = (
            [contents.group(1)]
            if contents.group(1)
            else re.findall(rb"(\d+)\s+0\s+R", contents.group(2))
        )
        for ref in refs:
            self._paint(self._stream(int(ref)), resources, sheet, _ID, 0)
        return sheet

    def _paint(
        self,
        content: bytes,
        resources: bytes,
        sheet: _Sheet,
        ctm0: tuple[float, ...],
        depth: int,
        paint0: tuple[tuple[float, float, float], bool, bool, float] = (
            (0.0, 0.0, 0.0),
            True,
            True,
            1.0,
        ),
    ) -> None:
        fonts = {
            k: int(v)
            for k, v in re.findall(rb"/([^\s/<>]+)\s+(\d+)\s+0\s+R", self._dict(resources, b"Font"))
        }
        forms = {
            k: int(v)
            for k, v in re.findall(
                rb"/([^\s/<>]+)\s+(\d+)\s+0\s+R", self._dict(resources, b"XObject")
            )
        }
        states = {
            k: int(v)
            for k, v in re.findall(
                rb"/([^\s/<>]+)\s+(\d+)\s+0\s+R", self._dict(resources, b"ExtGState")
            )
        }
        ctm = ctm0
        #: the fill colour, and does a fill paint ONE opaque colour (not a pattern or gradient, not
        #: translucent)? ``alpha`` is the fill alpha itself (``/ca``): the ink composites over its
        #: ground at that strength, so a marking at 6% prints as nothing. A form XObject starts
        #: from the graphics state it is drawn in; ``q`` / ``Q`` save and restore all four.
        ink, solid, opaque, alpha = paint0
        saved: list[tuple[tuple[float, ...], tuple[float, float, float], bool, bool, float]] = []
        tm = tlm = _ID
        font: tuple[int, dict[int, str]] = (1, {})
        fsize = 1.0
        path: list[tuple[float, float]] = []
        stack: list[bytes] = []

        def nums(k: int) -> list[float]:
            return [float(x) for x in stack[-k:]]

        def top_of(x: float, y: float, m: tuple[float, ...]) -> float:
            _a, b, _c, d, _e, f = m
            return sheet.height - (b * x + d * y + f)

        def show(raw: bytes) -> None:
            width, table = font
            text = "".join(
                table.get(int.from_bytes(raw[i : i + width], "big"), "�")
                for i in range(0, len(raw) - width + 1, width)
            )
            at = _mul(tm, ctm)
            y = round(top_of(0, 0, at), 1)
            line, _ = sheet.lines.get(y, ("", ink))
            sheet.lines[y] = (line + text, ink)
            em = fsize * math.hypot(at[2], at[3])
            sheet.sizes[y] = min(sheet.sizes.get(y, em), em)
            sheet.alphas[y] = min(sheet.alphas.get(y, alpha), alpha)
            sheet.runs.append((sheet._order(), at[4], sheet.height - at[5]))

        for found in _TOKEN.finditer(content):
            op = found.group(3)
            if op is None:
                if found.group(1) is not None:
                    stack.append(
                        b"\x00" + bytes.fromhex(re.sub(r"\s", "", found.group(1).decode()))
                    )
                elif found.group(0).startswith(b"("):
                    body = re.sub(
                        rb"\\([nrtbf()\\]|[0-7]{1,3})",
                        lambda m: (
                            _ESCAPES.get(m.group(1), m.group(1))
                            if not m.group(1)[:1].isdigit()
                            else bytes([int(m.group(1), 8) & 255])
                        ),
                        found.group(0)[1:-1],
                    )
                    stack.append(b"\x00" + body)
                else:
                    stack.append(found.group(0))
                continue
            if op == b"q":
                saved.append((ctm, ink, solid, opaque, alpha))
            elif op == b"Q" and saved:
                ctm, ink, solid, opaque, alpha = saved.pop()
            elif op == b"cm":
                ctm = _mul(tuple(nums(6)), ctm)
            elif op == b"rg":
                ink, solid = (nums(3)[0], nums(3)[1], nums(3)[2]), True
            elif op == b"g":
                ink, solid = (nums(1)[0],) * 3, True
            elif op == b"cs":
                solid = stack[-1:] != [b"/Pattern"]
            elif op == b"scn":
                solid = not (stack and stack[-1][:1] == b"/")
            elif op == b"gs":
                name = stack[-1][1:] if stack else b""
                if name in states:
                    found_alpha = re.search(rb"/ca\s+([\d.]+)", self._head(states[name]))
                    opaque = found_alpha is None or float(found_alpha.group(1)) >= 1
                    if found_alpha is not None:
                        alpha = min(1.0, float(found_alpha.group(1)))
            elif op == b"BT":
                tm = tlm = _ID
            elif op == b"Tm":
                tm = tlm = tuple(nums(6))
            elif op in (b"Td", b"TD"):
                tx, ty = nums(2)
                tm = tlm = _mul((1.0, 0.0, 0.0, 1.0, tx, ty), tlm)
            elif op == b"Tf":
                name = stack[-2][1:] if len(stack) >= 2 else b""
                if name in fonts:
                    font = self._cmap(fonts[name])
                fsize = float(stack[-1]) if stack else fsize
            elif op in (b"Tj", b"'", b'"'):
                if stack and stack[-1][:1] == b"\x00":
                    show(stack[-1][1:])
            elif op == b"TJ" and b"[" in stack:
                begin = len(stack) - 1 - stack[::-1].index(b"[")
                for piece in stack[begin + 1 :]:
                    if piece[:1] == b"\x00":
                        show(piece[1:])
            elif op == b"re":
                x, y, w, h = nums(4)
                path += [(x, y), (x + w, y + h)]
            elif op in (b"m", b"l"):
                path.append(tuple(nums(2)))  # type: ignore[arg-type]
            elif op == b"c":
                v = nums(6)
                path += [(v[0], v[1]), (v[2], v[3]), (v[4], v[5])]
            elif op in (b"f", b"F", b"f*", b"B", b"B*", b"b", b"b*"):
                if path:
                    tops = [top_of(x, y, ctm) for x, y in path]
                    sheet.fills.append((min(tops), max(tops), ink))
                    lefts = [ctm[0] * x + ctm[2] * y + ctm[4] for x, y in path]
                    if solid and opaque:
                        sheet.paints.append(
                            (sheet._order(), min(lefts), max(lefts), min(tops), max(tops))
                        )
                path = []
            elif op in (b"n", b"S", b"s"):
                path = []
            elif op == b"Do" and depth < 8:
                name = stack[-1][1:] if stack else b""
                if name in forms and re.search(rb"/Subtype\s*/Form", self._head(forms[name])):
                    form = self._head(forms[name])
                    matrix = re.search(rb"/Matrix\s*\[([^\]]*)\]", form)
                    own = tuple(float(x) for x in matrix.group(1).split()) if matrix else _ID
                    self._paint(
                        self._stream(forms[name]),
                        self._dict(form, b"Resources") or resources,
                        sheet,
                        _mul(own, ctm),
                        depth + 1,
                        (ink, solid, opaque, alpha),
                    )
            stack.clear()


def _pdf_of(objects: list[bytes]) -> bytes:
    """A classic-xref PDF whose object ``n`` (1-based) is ``objects[n - 1]`` (the body of the
    object, a dictionary or a stream with its ``/Length``), object 1 the catalogue."""
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for n, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n%s\nendobj\n" % (n, body)
    xref_at = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    for at in offsets:
        out += b"%010d 00000 n \n" % at
    out += b"trailer\n<</Root 1 0 R /Size %d>>\nstartxref\n%d\n%%%%EOF\n" % (
        len(objects) + 1,
        xref_at,
    )
    return bytes(out)


def _stream_of(head: bytes, body: bytes) -> bytes:
    return b"<<%s /Length %d>>\nstream\n%s\nendstream" % (head, len(body), body)


def _norm(text: str) -> str:
    return re.sub(r"\s+", "", text).upper()


def _luminance(rgb: tuple[float, float, float]) -> float:
    def channel(v: float) -> float:
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def _contrast(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def _composite(
    ink: tuple[float, float, float], alpha: float, ground: tuple[float, float, float]
) -> tuple[float, float, float]:
    """``ink`` drawn at ``alpha`` over ``ground``: ``alpha x ink + (1 - alpha) x ground``."""
    r, g, b = (alpha * i + (1 - alpha) * k for i, k in zip(ink, ground, strict=True))
    return (r, g, b)


def _shown_rgb(rgb: tuple[float, float, float]) -> str:
    return "(" + ", ".join(f"{v:.2f}" for v in rgb) + ")"


def _faults(pdf: bytes, marking: str) -> tuple[list[_Sheet], list[str]]:
    """Every sheet: the top margin band holds ONE text line, the marking; the bottom band holds
    ONE, the marking; each set at the declared 8 pt (less the tolerance) and in an ink at least
    4.5:1 on the ground under it (the paper, or the last shape filled across that line) — the ink
    AS PRINTED: composited over that ground at its lowest fill alpha, ``alpha x ink + (1 - alpha)
    x ground`` per channel, before the contrast is taken. Returns the sheets and every fault, each
    naming its sheet."""
    sheets = _Paper(pdf).sheets
    want = _norm(marking)
    faults: list[str] = []
    for number, sheet in enumerate(sheets, 1):
        where = f"sheet {number} of {len(sheets)}"
        top = [(y, t) for y, t in sheet.lines.items() if y < MARGIN_PT]
        bottom = [(y, t) for y, t in sheet.lines.items() if y > sheet.height - MARGIN_PT]
        for band, held in (("top", top), ("bottom", bottom)):
            texts = [_norm(text) for _y, (text, _ink) in held]
            if not texts:
                faults.append(f"{where}: no marking at the {band}")
                continue
            if texts != [want]:
                faults.append(f"{where}: the {band} margin holds {texts}, not {want}")
                continue
            (y, (_text, ink)) = held[0]
            size = sheet.sizes[y]
            if size < MARKING_PT - MARKING_PT_TOLERANCE:
                faults.append(f"{where}: the {band} marking is {size:.1f} pt")
            grounds = [rgb for t0, t1, rgb in sheet.fills if t0 <= y <= t1]
            ground = grounds[-1] if grounds else (1.0, 1.0, 1.0)
            alpha = sheet.alphas[y]
            printed = _composite(ink, alpha, ground)
            ratio = _contrast(printed, ground)
            if ratio < 4.5:
                faults.append(
                    f"{where}: the {band} marking is illegible: ink {_shown_rgb(ink)} at alpha "
                    f"{alpha:.2f} over {_shown_rgb(ground)} prints as {_shown_rgb(printed)}, "
                    f"{ratio:.1f}:1"
                )
    return sheets, faults


def _shown(sheet: _Sheet) -> tuple[int, int]:
    """(glyph runs in the content area, those of them NOT painted over by a shape filled after
    them across the point their baseline starts at) — what the sheet shows, not what it holds."""
    content = [r for r in sheet.runs if MARGIN_PT <= r[2] <= sheet.height - MARGIN_PT]
    shown = 0
    for order, x, top in content:
        if not any(
            later > order and left <= x <= right and t0 <= top <= t1
            for later, left, right, t0, t1 in sheet.paints
        ):
            shown += 1
    return len(content), shown


def _judge(pdf: bytes, marking: str, *, at: object, at_least: int) -> list[_Sheet]:
    """THE CHECK (:func:`_faults`), on a page that prints at least ``at_least`` sheets."""
    sheets, faults = _faults(pdf, marking)
    assert len(sheets) >= at_least, (at, "the page no longer prints several sheets", len(sheets))
    assert not faults, (at, faults)
    return sheets


# ── the served session ────────────────────────────────────────────────────────────────────────


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


@pytest.fixture(scope="module")
def served() -> Iterator[tuple[str, SessionState]]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    import uvicorn

    case = next(c for c in pop.timeline_cases() if c.ident == "timeline-005-dense+long-tasks")
    st = pop.session(case)
    st.onepager_today = case.today
    app = create_app(st)
    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    threading.Thread(target=server.run, daemon=True).start()
    for _ in range(150):
        if server.started:
            break
        time.sleep(0.1)
    yield f"http://127.0.0.1:{port}", st
    server.should_exit = True


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


def _open(
    browser: Any,
    base: str,
    path: str,
    *,
    theme: str = "console",
    css: Callable[[str], str] | None = None,
    size: str | None = None,
) -> Any:
    """``path`` in a new context in ``theme``; ``css`` rewrites the served base.css in-page;
    ``size`` is the screen's Size menu (``localStorage sf-scale``, read by theme.js at load)."""
    ctx = browser.new_context(viewport={"width": 1500, "height": 950})
    ctx.add_init_script(f"try{{localStorage.setItem('sf-theme','{theme}')}}catch(e){{}}")
    if size is not None:
        ctx.add_init_script(f"try{{localStorage.setItem('sf-scale','{size}')}}catch(e){{}}")
    page = ctx.new_page()
    if css is not None:
        rewrite = css

        def serve(route: Any) -> None:
            response = route.fetch()
            route.fulfill(response=response, body=rewrite(response.text()))

        page.route(re.compile(r".*/static/base\.css(\?.*)?$"), serve)
    if path == "/onepager?empty-window":
        page.goto(base + "/onepager")
        page.wait_for_load_state("networkidle")
        form = 'form[action="/onepager/window"]'
        page.fill(f"{form} input[name=start]", EMPTY_WINDOW[0])
        page.fill(f"{form} input[name=end]", EMPTY_WINDOW[1])
        with page.expect_navigation():
            page.click(f"{form} button[value=apply]")
        assert page.evaluate("() => !document.getElementById('opHost')"), "the window drew a slide"
    else:
        page.goto(base + path)
    page.wait_for_load_state("networkidle")
    assert page.evaluate("document.documentElement.dataset.theme") == theme
    return page


def _banner_text(page: Any) -> str:
    texts = page.evaluate(
        "[...document.querySelectorAll('body > .cui-banner')].map(e => e.textContent)"
    )
    assert len(texts) == 2 and texts[0] == texts[1], texts
    return str(texts[0])


#: (path, the fewest sheets it prints — the defect needs more than one)
PAGES = {"/help": 10, "/onepager?empty-window": 3}


# ── the contract ──────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("fmt", FORMATS)
@pytest.mark.parametrize("path", list(PAGES))
def test_every_sheet_carries_the_marking(
    browser: Any, served: tuple[str, SessionState], path: str, fmt: str
) -> None:
    base, st = served
    page = _open(browser, base, path)
    marking = _banner_text(page)
    assert marking == _cui_marking(st)[1] == CUI_MARKING
    _judge(page.pdf(format=fmt), marking, at=(path, fmt), at_least=PAGES[path])
    page.context.close()


def test_an_unclassified_session_marks_every_sheet_unclassified(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    base, st = served
    before = st.ai_config
    st.ai_config = replace(before, classification=Classification.UNCLASSIFIED)
    try:
        page = _open(browser, base, "/help")
        marking = _banner_text(page)
        assert marking == UNCLASSIFIED_MARKING
        sheets = _judge(page.pdf(format="Letter"), marking, at="UNCLASSIFIED", at_least=10)
        cui = _norm(CUI_MARKING)
        assert not any(cui in _norm(t) for s in sheets for t, _ in s.lines.values()), "CUI text"
        page.context.close()
    finally:
        st.ai_config = before


def test_a_spanish_session_marks_every_sheet_with_its_banner_text(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    base, st = served
    before = st.language
    st.language = "es"
    try:
        page = _open(browser, base, "/onepager?empty-window")
        assert page.evaluate("document.documentElement.lang") == "es"
        marking = _banner_text(page)
        _judge(page.pdf(format="A4"), marking, at="es", at_least=3)
        page.context.close()
    finally:
        st.language = before


_IN_FLOW = """() => [...document.querySelectorAll('body > .cui-banner')].map(e => {
  const c = getComputedStyle(e);
  const overlays = [document.documentElement, document.body].flatMap(el =>
    ['::before', '::after'].map(p => getComputedStyle(el, p)))
    .filter(p => p.content !== 'none' && p.position === 'fixed')
    .map(p => parseInt(p.zIndex, 10) || 0);
  return {ink: c.color, ground: c.backgroundColor, adjust: c.printColorAdjust,
          position: c.position, z: parseInt(c.zIndex, 10), overlays};
})"""


def _rgb(css: str) -> tuple[float, float, float]:
    v = [float(x) for x in re.findall(r"[\d.]+", css)]
    assert len(v) == 3, ("not an opaque colour", css)
    return (v[0] / 255, v[1] / 255, v[2] / 255)


def _bar_faults(page: Any) -> list[str]:
    """The two in-flow bars under print media: their own ground printed, 4.5:1 or more, and
    positioned above every fixed overlay on the root and body."""
    page.emulate_media(media="print")
    faults: list[str] = []
    for n, bar in enumerate(page.evaluate(_IN_FLOW), 1):
        if bar["adjust"] != "exact":
            faults.append(f"bar {n}: its ground does not print ({bar['adjust']})")
        if _contrast(_rgb(bar["ink"]), _rgb(bar["ground"])) < 4.5:
            faults.append(f"bar {n}: illegible {bar['ink']} on {bar['ground']}")
        if bar["position"] == "static" or not all(bar["z"] > z for z in bar["overlays"]):
            faults.append(f"bar {n}: an overlay covers it ({bar['position']}, {bar['overlays']})")
    page.emulate_media(media="null")  # the emulation OFF: ``None`` would leave print media on (P-6)
    return faults


@pytest.mark.parametrize("theme", THEMES)
def test_the_marking_prints_legibly_in_every_theme(
    browser: Any, served: tuple[str, SessionState], theme: str
) -> None:
    """The margin marking on every sheet, with background graphics off (Chrome's default) and on;
    and the two in-flow bars: their own ground printed (``print-color-adjust: exact`` — economy
    mode dropped it: 3.76:1, jarvis ~1:1) at 4.5:1 or more, positioned above every fixed overlay
    on the root and body (jarvis's scanline whited the bar out of the printed sheet)."""
    base, _st = served
    page = _open(browser, base, "/help", theme=theme)
    marking = _banner_text(page)
    for backgrounds in (False, True):
        pdf = page.pdf(format="Letter", print_background=backgrounds)
        _judge(pdf, marking, at=(theme, "backgrounds", backgrounds), at_least=10)
    assert not _bar_faults(page), (theme, _bar_faults(page))
    page.context.close()


def test_the_bar_check_hands_the_page_back_on_screen_media(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """``_bar_faults`` puts the page under print media to read its two bars and must hand it back
    on SCREEN media (P-6, WP2's note): Playwright's ``emulate_media(media=None)`` means "leave
    unchanged", so a check that ends with it leaves the page in print media, where a later read of
    the screen layout, or a click, is made on the wrong layout. Red on ``media=None`` in the
    helper: ``[True, False]`` for print and screen."""
    base, _st = served
    page = _open(browser, base, "/help")
    probe = "() => [matchMedia('print').matches, matchMedia('screen').matches]"
    assert page.evaluate(probe) == [False, True]
    assert not _bar_faults(page)
    assert page.evaluate(probe) == [False, True], "the page was left in print media"
    page.context.close()


#: The share of a sheet's content-area glyph runs that must SHOW (not be painted over). Measured
#: on /help and the no-slide One-Pager, Letter, backgrounds off and on: every sheet in every theme
#: shows 64% or more (a rotated chart shape's bounding box over-counts what it covers); jarvis's
#: scanline, printed without background graphics, left 1.1% or less showing on every sheet.
SHOWN_AT_LEAST = 0.5
#: base.css's print rule that keeps jarvis's scanline off the paper (lead ruling 1 on R-56)
_SCANLINE_RULE = "html[data-theme=jarvis] body::after{display:none}"


def _blank_faults(pdf: bytes) -> tuple[list[_Sheet], list[str]]:
    """Every sheet whose content area shows less than :data:`SHOWN_AT_LEAST` of its text."""
    sheets = _Paper(pdf).sheets
    faults = []
    for number, sheet in enumerate(sheets, 1):
        content, shown = _shown(sheet)
        if not content or shown < SHOWN_AT_LEAST * content:
            faults.append(f"sheet {number} of {len(sheets)}: shows {shown} of {content} runs")
    return sheets, faults


@pytest.mark.parametrize("path", list(PAGES))
def test_a_jarvis_print_shows_its_content_on_every_sheet(
    browser: Any, served: tuple[str, SessionState], path: str
) -> None:
    """jarvis draws a decorative scanline as a fixed, full-viewport ``body::after`` blended with
    ``mix-blend-mode: screen``. Printed WITHOUT background graphics (Chrome's default) Chromium
    paints it as one opaque WHITE rectangle over the whole content area of every sheet, after the
    content: the text is still in the PDF, but every sheet came out blank except its margin
    marking. base.css keeps the overlay off the paper. THE PAPER is read: per sheet, the content
    area's glyph runs that no later opaque solid fill paints over."""
    base, _st = served
    page = _open(browser, base, path, theme="jarvis")
    for backgrounds in (False, True):
        sheets, faults = _blank_faults(page.pdf(format="Letter", print_background=backgrounds))
        assert len(sheets) >= PAGES[path], (path, "too few sheets", len(sheets))
        assert not faults, (path, "backgrounds", backgrounds, faults)
    page.context.close()


#: every element's box and computed style — and the root's and body's ``::before``/``::after``
#: (jarvis draws its scanline as ``body::after``: an element-only walk cannot see it)
_SNAPSHOT = """() => [...document.querySelectorAll('*')].map(e => [e, null])
    .concat([document.documentElement, document.body].flatMap(e =>
      ['::before', '::after'].map(p => [e, p])))
    .map(([e, pseudo]) => {
  const r = e.getBoundingClientRect(), c = getComputedStyle(e, pseudo);
  let text = pseudo ? pseudo : [r.x, r.y, r.width, r.height].join(',');
  for (let i = 0; i < c.length; i++) text += ';' + c[i] + ':' + c.getPropertyValue(c[i]);
  let h = 2166136261;  // FNV-1a over every computed property and the box
  for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 16777619) >>> 0;
  return e.tagName + (pseudo || '') + '#' + c.length + '#' + h;
})"""
_TOGGLE = """(on, anchor) => {
  const sheet = [...document.styleSheets].find(s => (s.href || '').includes('/static/base.css'));
  if (!on) {
    window.__r56 = [];
    [...sheet.cssRules].forEach((rule, i) => {
      if (rule.cssText.includes(anchor)) window.__r56.push([i, rule.cssText]);
    });
    window.__r56.slice().reverse().forEach(([i]) => sheet.deleteRule(i));
    return window.__r56.length;
  }
  window.__r56.forEach(([i, text]) => sheet.insertRule(text, i));
  return window.__r56.length;
}"""


def _screen_unchanged(page: Any, theme: str, anchor: str = "@page cui") -> None:
    """Remove base.css's rule holding ``anchor`` (the R-56 block) and restore it, snapshotting
    the screen with and without it."""
    with_rules, removed, without, restored = page.evaluate(
        f"(anchor) => {{ const snap = {_SNAPSHOT}, toggle = {_TOGGLE};"
        " const a = snap(); const n = toggle(false, anchor); const b = snap(); toggle(true);"
        " return [a, n, b, snap()]; }",
        anchor,
    )
    assert removed == 1, ("the rule block is not ONE rule of base.css", anchor, removed)
    assert len(with_rules) == len(without) > 500, (len(with_rules), len(without))
    changed = [i for i, (a, b) in enumerate(zip(with_rules, without, strict=True)) if a != b]
    assert not changed, (
        theme,
        "the screen changes",
        len(changed),
        [with_rules[i] for i in changed[:3]],
    )
    assert restored == with_rules


@pytest.mark.parametrize("theme", THEMES)
def test_the_screen_is_untouched(
    browser: Any, served: tuple[str, SessionState], theme: str
) -> None:
    """Every element's box and every computed property, on screen, with the R-56 rules and
    without them — in ONE page, in one synchronous step (no timer can run between the two)."""
    base, _st = served
    page = _open(browser, base, "/help", theme=theme)
    _screen_unchanged(page, theme)
    page.context.close()


# ── the strings are the marking (no browser) ─────────────────────────────────────────────────


def _css_content(css: str, name: str) -> list[str]:
    """The decoded ``content`` strings of ``@page <name>``'s margin boxes in ``css``."""
    block = re.search(r"@page\s+" + name + r"\s*\{((?:[^{}]|\{[^{}]*\})*)\}", css)
    assert block is not None, ("no @page", name)
    out = []
    for raw in re.findall(r'content\s*:\s*"((?:[^"\\]|\\.)*)"', block.group(1)):
        out.append(re.sub(r"\\([0-9A-Fa-f]{1,6}) ?", lambda m: chr(int(m.group(1), 16)), raw))
    return out


@pytest.mark.parametrize("classification", list(Classification))
def test_each_named_page_draws_the_session_marking_word_for_word(
    classification: Classification,
) -> None:
    cls, text = _cui_marking(SessionState(ai_config=AIConfig(classification=classification)))
    css = BASE_CSS.read_text(encoding="utf-8")
    assert _css_content(css, cls) == [text, text], (cls, _css_content(css, cls), text)
    assert re.search(r":root:has\(>body>\.cui-banner\." + cls + r"\)\{page:" + cls + "}", css)


# ── mutation twins: the served base.css rewritten IN THE PAGE, the same check red by name ─────

_BLOCK = re.compile(r"\n@media print\{\n  @page\{\n    @top-center.*?\n\}\n", re.S)


def _without_block(css: str) -> str:
    """c04193ae's rules: the R-56 block removed."""
    out, n = _BLOCK.subn("\n", css)
    assert n == 1, "the R-56 block is not where the mutation expects it"
    return out


def _first_sheet_only(css: str) -> str:
    """The marking scoped to the first sheet (``@page cui:first``)."""
    out = css.replace("@page cui{", "@page cui:first{")
    assert out != css
    return out


def _top_only(css: str) -> str:
    out = re.sub(r'@bottom-center\{content:"[^"]*"\}', "", css)
    assert out != css
    return out


def _all_unmarked(n: int) -> list[str]:
    """The faults of a print of ``n`` sheets none of which carries the marking — ``n`` is what the
    PDF HAS (the number of sheets depends on the machine's fonts: /help prints 21 Letter sheets on
    one font set and 22 on CI's), never a count typed from one machine."""
    return [
        f"sheet {i} of {n}: no marking at the {band}"
        for i in range(1, n + 1)
        for band in ("top", "bottom")
    ]


@pytest.mark.parametrize(
    ("mutation", "expected"),
    [
        (_without_block, lambda every: every),
        (_first_sheet_only, lambda every: every[2:]),
        (_top_only, lambda every: [f for f in every if f.endswith("bottom")]),
    ],
    ids=["c04193ae", "first-sheet-only", "top-only"],
)
def test_mutation_the_paper_check_goes_red_by_name(
    browser: Any,
    served: tuple[str, SessionState],
    mutation: Callable[[str], str],
    expected: Callable[[list[str]], list[str]],
) -> None:
    """/help prints several Letter sheets: the faults are exactly the sheets and bands the mutant
    leaves unmarked — the first-sheet-only rule passes sheet 1 and fails 2..n by name. ``n`` is
    the sheet count the PDF has (it varies with the fonts), with a lower bound so the test still
    proves a multi-sheet print."""
    base, _st = served
    page = _open(browser, base, "/help", css=mutation)
    sheets, faults = _faults(page.pdf(format="Letter"), _banner_text(page))
    n = len(sheets)
    assert n >= PAGES["/help"], ("/help no longer prints several sheets", n)
    assert faults == expected(_all_unmarked(n)), faults
    with pytest.raises(AssertionError):
        _judge(page.pdf(format="Letter"), _banner_text(page), at="mutant", at_least=10)
    page.context.close()


def _one_point(css: str) -> str:
    """The marking set at 1 pt in both margin boxes of the R-56 block (a dotted line)."""
    out = css.replace("font:700 8pt", "font:700 1pt")
    assert out.count("font:700 1pt") == 2, "the margin boxes' font is not where expected"
    return out


@pytest.mark.parametrize("fmt", FORMATS)
def test_mutation_the_marking_size_goes_red_by_name(
    browser: Any, served: tuple[str, SessionState], fmt: str
) -> None:
    """The marking at 1 pt is still on every sheet, top and bottom, in the right words and ink; the
    size check names every sheet and band (the rest of the check cannot see it)."""
    base, _st = served
    page = _open(browser, base, "/help", css=_one_point)
    sheets, faults = _faults(page.pdf(format=fmt), _banner_text(page))
    n = len(sheets)
    assert n >= PAGES["/help"], ("/help no longer prints several sheets", n)
    assert faults == [
        f"sheet {i} of {n}: the {band} marking is 1.0 pt"
        for i in range(1, n + 1)
        for band in ("top", "bottom")
    ], faults
    with pytest.raises(AssertionError):
        _judge(page.pdf(format=fmt), _banner_text(page), at="1pt", at_least=10)
    page.context.close()


def _faint(css: str) -> str:
    """The marking at 6% alpha in both margin boxes of the R-56 block: the words, the place, the
    size and the black are all right, and the paper shows nothing."""
    out = css.replace(
        "color:#000;vertical-align:middle", "color:rgba(0,0,0,.06);vertical-align:middle"
    )
    assert out.count("rgba(0,0,0,.06)") == 2, "the margin boxes' colour is not where expected"
    return out


@pytest.mark.parametrize("fmt", FORMATS)
def test_mutation_the_marking_alpha_goes_red_by_name(
    browser: Any, served: tuple[str, SessionState], fmt: str
) -> None:
    """The marking at ``rgba(0,0,0,.06)`` is on every sheet, top and bottom, in the right words,
    at 8 pt, and its ink is black — the PDF sets the fill alpha (``/ca .0588``) by ``gs`` and the
    sheet shows (0.94, 0.94, 0.94) on white, 1.1:1 (a raster of it holds no dark pixel). The alpha
    check names every sheet and band (the rest of the check cannot see it)."""
    base, _st = served
    page = _open(browser, base, "/help", css=_faint)
    sheets, faults = _faults(page.pdf(format=fmt), _banner_text(page))
    n = len(sheets)
    assert n >= PAGES["/help"], ("/help no longer prints several sheets", n)
    assert faults == [
        f"sheet {i} of {n}: the {band} marking is illegible: ink (0.00, 0.00, 0.00) at alpha "
        "0.06 over (1.00, 1.00, 1.00) prints as (0.94, 0.94, 0.94), 1.1:1"
        for i in range(1, n + 1)
        for band in ("top", "bottom")
    ], faults
    with pytest.raises(AssertionError):
        _judge(page.pdf(format=fmt), _banner_text(page), at="6%", at_least=10)
    page.context.close()


def test_the_paper_keeps_the_fill_alpha_through_q_Q_and_forms() -> None:
    """The reader's graphics state, on a hand-built sheet (no browser): the fill alpha is what the
    ``gs`` operator's ExtGState (``/ca``) set; ``Q`` restores the alpha ``q`` saved; a form
    XObject starts from the alpha it is drawn at; a line holding two runs records the LOWEST. (A
    Chromium margin box sets its alpha once, outside any ``q``, so the browser twins cannot see
    these three — each is red here by name.)"""
    text = b"BT /F1 8 Tf 1 0 0 1 10 %d Tm (x) Tj ET"
    page = (
        b"/G2 gs q /G1 gs "
        + text % 190
        + b" Q "
        + text % 170  # .25 inside q, .5 after Q
        + b" q /G3 gs /Fm1 Do Q "  # the form's own line (150) is drawn at .1
        + b"/G1 gs "
        + text % 130
        + b" /G2 gs BT /F1 8 Tf 1 0 0 1 40 130 Tm (x) Tj ET"
    )
    pdf = _pdf_of(
        [
            b"<</Type /Catalog /Pages 2 0 R>>",
            b"<</Type /Pages /Kids [3 0 R] /Count 1>>",
            b"<</Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Contents 4 0 R /Resources "
            b"<</Font <</F1 5 0 R>> /ExtGState <</G1 6 0 R /G2 7 0 R /G3 8 0 R>> "
            b"/XObject <</Fm1 9 0 R>>>>>>",
            _stream_of(b"", page),
            b"<</Type /Font /Subtype /Type1 /BaseFont /Helvetica>>",
            b"<</Type /ExtGState /ca .25>>",
            b"<</Type /ExtGState /ca .5>>",
            b"<</Type /ExtGState /ca .1>>",
            _stream_of(
                b"/Type /XObject /Subtype /Form /BBox [0 0 200 200] "
                b"/Resources <</Font <</F1 5 0 R>>>>",
                text % 150,
            ),
        ]
    )
    (sheet,) = _Paper(pdf).sheets
    assert sheet.alphas == {10.0: 0.25, 30.0: 0.5, 50.0: 0.1, 70.0: 0.25}, sheet.alphas


def test_mutation_the_in_flow_bars_go_red_by_name(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """c04193ae's bars in jarvis: their ground not printed, and nothing above the scanline."""
    base, _st = served
    page = _open(browser, base, "/help", theme="jarvis", css=_without_block)
    faults = _bar_faults(page)
    assert faults == [
        "bar 1: its ground does not print (economy)",
        "bar 1: an overlay covers it (static, [1])",
        "bar 2: its ground does not print (economy)",
        "bar 2: an overlay covers it (static, [1])",
    ], faults
    page.context.close()


def test_mutation_a_rule_outside_print_changes_the_screen(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """The screen check has teeth: the R-56 block served as ``@media all`` instead of print."""
    base, _st = served

    def leak(css: str) -> str:
        out, n = re.subn(r"\n@media print\{(\n  @page\{\n    @top-center)", r"\n@media all{\1", css)
        assert n == 1
        return out

    page = _open(browser, base, "/help", css=leak)
    with pytest.raises(AssertionError, match="the screen changes"):
        _screen_unchanged(page, "console")
    page.context.close()


def _scanline_printed(css: str) -> str:
    """base.css without the print rule that hides jarvis's scanline."""
    out = css.replace(_SCANLINE_RULE, "")
    assert out != css, "the scanline rule is not where the mutation expects it"
    return out


def test_mutation_the_scanline_blanks_every_jarvis_sheet_by_name(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """Without the rule /help's sheets are blank, by name — on Chromium 158 (where it was measured)
    every one of them; with background graphics on, the overlay prints as its faint gradient and
    the same sheets show (the check reads what is painted, not the theme's name)."""
    base, _st = served
    page = _open(browser, base, "/help", theme="jarvis", css=_scanline_printed)
    sheets, faults = _blank_faults(page.pdf(format="Letter"))
    n = len(sheets)
    assert n >= PAGES["/help"], ("/help no longer prints several sheets", n)
    # R-141 / R-144: WHICH sheets the overlay hides is the browser's — Chromium 158 blanks all 25,
    # Chrome for Testing 160 (CI, 2026-12-11) left sheets 2, 10, 13, 23, 25 showing every run.
    # On 158 the twin keeps its EXACT claim (a check that skips any sheet goes red). On any other
    # Chromium a stated bound (measured on 160: 20 of 25, the last flagged 24): sheet 1 named, at
    # least three quarters of the sheets named, one of the last two named, every fault a real
    # sheet — a check reading only the first half or first few sheets goes red there too.
    named = [f.split(":")[0] for f in faults]
    every_sheet = [f"sheet {i} of {n}" for i in range(1, n + 1)]
    if int(str(browser.version).split(".")[0]) == 158:
        assert named == every_sheet, faults
    else:
        assert named[:1] == [every_sheet[0]], faults
        assert 4 * len(set(named)) >= 3 * n, faults
        assert set(named) & set(every_sheet[-2:]), faults
        assert set(named) <= set(every_sheet), faults
    assert not _blank_faults(page.pdf(format="Letter", print_background=True))[1]
    page.context.close()


def test_mutation_the_scanline_rule_on_screen_changes_the_screen(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """The screen check sees the overlay: the same rule served OUTSIDE print goes red."""
    base, _st = served

    def leak(css: str) -> str:
        return _scanline_printed(css) + "\n" + _SCANLINE_RULE + "\n"

    page = _open(browser, base, "/help", theme="jarvis", css=leak)
    with pytest.raises(AssertionError, match="the screen changes"):
        _screen_unchanged(page, "jarvis", anchor="body::after")
    page.context.close()


# ── R-104 / ADR-0568: every sheet at EVERY margin of the print dialog (the fixed bars) ─────────
#
# ADR-0565's margin boxes exist only where the print dialog leaves an ``@page`` margin. Its
# "Margins: None" — and "Minimum" with "Headers and footers" off, and a small "Custom" — takes the
# margin away: Chromium places the boxes off the paper, and every sheet between the first and the
# last printed UNMARKED (R-100, measured in the real dialog: /help on Letter, sheets 2..22 of 23).
# base.css now ALSO prints the two bars as FIXED boxes, which Chromium paints on every sheet.
#
# CI has no print dialog. Its margin is SIMULATED: ``page.pdf`` at margin 0, the dialog's own
# paper sizes, and ``@page{margin:M!important}`` appended to the served base.css for the default
# page and both named pages. That route was measured against the REAL dialog (a headed Chromium
# driven through its own controls), sheet for sheet — every sheet's marking lines within 1 pt —
# on main and on the fix (R-116 / ADR-0568; Chromium 158 only). The screen's Size menu is
# ``localStorage sf-scale``, set before the page loads, as theme.js reads it.
#
# THE PAPER IS READ (``_Paper``), never the DOM: per sheet, a line that is the marking word for
# word, WHOLLY on the paper, in the sheet's top 15 % and in its bottom 15 %; printed at 7.5 pt or
# more, legible as printed, not painted over by a shape filled after it, 2 % of the sheet's width
# or more from its edge, and nothing else of the sheet printing within one of its ems or reaching
# into the bar's own ground (nothing under the bar). Chromium does not write the
# glyphs a sheet clips away (measured: a marking pushed past the right edge reads
# "... INFORMATION • C" in the PDF itself), so a cut marking fails the words.
#
# Each part of the check has a twin: base.css rewritten IN THE PAGE (a route, never the file), and
# the same check red BY NAME — the test ids carry the design's twin names (DESIGN-H-v3 §4).

#: the print dialog's papers, (width, height) in pt
DIALOG_PAPERS = {
    "Letter": (612.0, 792.0),
    "A4": (594.96, 841.92),
    "A5": (420.0, 594.96),
    "Legal": (612.0, 1008.0),
}
#: the dialog's "None" and a small "Custom" (4 pt): the @page margin the print is given
DIALOG_MARGINS = ("0", "4pt")
_DIALOG_MARGIN = (
    "\n@media print{{@page{{margin:{m}!important}}@page cui{{margin:{m}!important}}"
    "@page unclassified{{margin:{m}!important}}}}\n"
)
#: a sheet's marking stands in its top 15 % and in its bottom 15 %
EDGE_SHARE = 0.15
#: and no nearer the paper's edge than 2 % of the sheet's width (base.css sets the bars 2.6vw in;
#: the edge of a sheet is where a printer cannot print)
INSET_SHARE = 0.02
#: the smallest a marking may print: ADR-0565's 8 pt less its tolerance
LEAST_PT = MARKING_PT - MARKING_PT_TOLERANCE
#: (path, the fewest sheets it prints at every dialog margin and paper — several, or the defect
#: cannot show)
EDGE_PAGES = {"/help": 10, "/onepager?empty-window": 2}


def _at_margin(margin: str, mutation: Callable[[str], str] | None = None) -> Callable[[str], str]:
    """The served base.css (``mutation`` first, if any) with the dialog's margin injected."""

    def rewrite(css: str) -> str:
        return (mutation(css) if mutation is not None else css) + _DIALOG_MARGIN.format(m=margin)

    return rewrite


def _dialog_pdf(
    page: Any,
    paper: str,
    *,
    scale: float = 1.0,
    landscape: bool = False,
    backgrounds: bool = False,
) -> bytes:
    """The page on the dialog's ``paper`` at margin 0 (the @page margin comes from the CSS)."""
    width, height = DIALOG_PAPERS[paper]
    return bytes(
        page.pdf(
            width=f"{width / 72}in",
            height=f"{height / 72}in",
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            scale=scale,
            landscape=landscape,
            print_background=backgrounds,
        )
    )


def _whole(sheet: _Sheet, y: float) -> bool:
    """Is the line at ``y`` wholly on the paper? Its em box (one em above the baseline to a
    quarter em below it) on the sheet, and every glyph run of it starting at x >= 0 with one em
    to spare before the right edge."""
    size = sheet.sizes[y]
    starts = [x for _order, x, top in sheet.runs if round(top, 1) == y]
    return (
        y - size >= 0
        and y + size / 4 <= sheet.height
        and bool(starts)
        and min(starts) >= 0
        and max(starts) + size <= sheet.width
    )


#: the tallest shape, in the bar's ems, that can be the bar's own ground (base.css: line-height
#: 1.25 and .35vw of padding above and below a 2vw font is 1.6 em — measured 1.59)
GROUND_EMS = 3.0


def _bar_box(sheet: _Sheet, y: float, runs: list[tuple[int, float]]) -> tuple[float, float]:
    """The band the bar at ``y`` covers on the paper: its own ground — the last shape filled
    before its first glyph run, across that run's start and its baseline, no taller than
    ``GROUND_EMS`` of its ems — or, where none is painted, its em box (one em above the
    baseline to a quarter em below it)."""
    size = sheet.sizes[y]
    if runs:
        order, x = runs[0]
        grounds = [
            (t0, t1)
            for earlier, left, right, t0, t1 in sheet.paints
            if earlier < order and left <= x <= right and t0 <= y <= t1
        ]
        if grounds and grounds[-1][1] - grounds[-1][0] <= GROUND_EMS * size:
            return grounds[-1]
    return y - size, y + size / 4


def _edge_faults(pdf: bytes, marking: str) -> tuple[list[_Sheet], list[str]]:
    """R-104's check, on every sheet: in its top 15 % AND in its bottom 15 % a line that is the
    marking word for word and wholly on the paper — the innermost such line is the bar — printed
    at 7.5 pt or more, legible AS PRINTED (ADR-0565's rule: its ink composited at its lowest fill
    alpha over the last shape filled across it, 4.5:1 or more), NOT PAINTED OVER (no shape filled
    after one of its glyph runs across that run's start: a chart in the browser's top layer
    printed over the bars with their text still in the file — R-119), 2 % of the sheet's width
    or more from the paper's edge, and with no other line near it: none whose baseline is within
    one of its ems of the bar's, and none whose glyph box (one em above its baseline to a quarter
    em below) reaches into the bar's own ground (:func:`_bar_box` — a line ending just above the
    bottom bar was covered and passed the one-em window alone: R-119 T3).
    Returns the sheets and every fault, each naming its sheet."""
    sheets = _Paper(pdf).sheets
    want = _norm(marking)
    faults: list[str] = []
    for number, sheet in enumerate(sheets, 1):
        where = f"sheet {number} of {len(sheets)}"
        marks = {y for y, (text, _ink) in sheet.lines.items() if _norm(text) == want}
        for band in ("top", "bottom"):
            if band == "top":
                held = [y for y in marks if y <= EDGE_SHARE * sheet.height]
            else:
                held = [y for y in marks if y >= (1 - EDGE_SHARE) * sheet.height]
            held = [y for y in held if _whole(sheet, y)]
            if not held:
                faults.append(f"{where}: no marking wholly on the sheet at the {band}")
                continue
            y = max(held) if band == "top" else min(held)
            size = sheet.sizes[y]
            if size < LEAST_PT:
                faults.append(f"{where}: the {band} marking is {size:.1f} pt")
            grounds = [rgb for t0, t1, rgb in sheet.fills if t0 <= y <= t1]
            ground = grounds[-1] if grounds else (1.0, 1.0, 1.0)
            ink, alpha = sheet.lines[y][1], sheet.alphas[y]
            printed = _composite(ink, alpha, ground)
            ratio = _contrast(printed, ground)
            if ratio < 4.5:
                faults.append(
                    f"{where}: the {band} marking is illegible: ink {_shown_rgb(ink)} at alpha "
                    f"{alpha:.2f} over {_shown_rgb(ground)}, {ratio:.1f}:1"
                )
            runs = sorted((order, x) for order, x, top in sheet.runs if round(top, 1) == y)
            over = [
                order
                for order, x in runs
                if any(
                    later > order and left <= x <= right and t0 <= y <= t1
                    for later, left, right, t0, t1 in sheet.paints
                )
            ]
            if over:
                faults.append(
                    f"{where}: the {band} marking is painted over: {len(over)} of its "
                    f"{len(runs)} glyph runs"
                )
            edge = y - size if band == "top" else sheet.height - (y + size / 4)
            if edge < INSET_SHARE * sheet.width:
                faults.append(f"{where}: the {band} marking is {edge:.1f} pt from the paper's edge")
            ground_top, ground_bottom = _bar_box(sheet, y, runs)
            under = [
                text
                for other, (text, _ink) in sorted(sheet.lines.items())
                if other not in marks
                and (
                    y - size <= other <= y + size
                    or (
                        other - sheet.sizes[other] < ground_bottom
                        and other + sheet.sizes[other] / 4 > ground_top
                    )
                )
            ]
            if under:
                faults.append(f"{where}: {len(under)} line(s) under the {band} marking: {under}")
    return sheets, faults


def _edge_judge(pdf: bytes, marking: str, *, at: object, at_least: int) -> list[_Sheet]:
    """R-104's check (:func:`_edge_faults`) on a print of at least ``at_least`` sheets."""
    sheets, faults = _edge_faults(pdf, marking)
    assert len(sheets) >= at_least, (at, "the page no longer prints several sheets", len(sheets))
    assert not faults, (at, faults)
    return sheets


@pytest.mark.parametrize("margin", DIALOG_MARGINS)
@pytest.mark.parametrize("paper", list(DIALOG_PAPERS))
@pytest.mark.parametrize("path", list(EDGE_PAGES))
def test_every_sheet_carries_the_marking_at_every_dialog_margin(
    browser: Any, served: tuple[str, SessionState], path: str, paper: str, margin: str
) -> None:
    """W1 (R-104): main printed /help on Letter at margin 0 with sheet 2 onward unmarked at the
    top — red here BY NAME (``sheet 2 of 23: no marking wholly on the sheet at the top``)."""
    base, _st = served
    page = _open(browser, base, path, css=_at_margin(margin))
    marking = _banner_text(page)
    _edge_judge(
        _dialog_pdf(page, paper), marking, at=(path, paper, margin), at_least=EDGE_PAGES[path]
    )
    page.context.close()


@pytest.mark.parametrize("scale", [0.5, 2.0])
def test_the_marking_keeps_its_size_at_every_dialog_scale(
    browser: Any, served: tuple[str, SessionState], scale: float
) -> None:
    """W3: the dialog's Scale changes the page area the bars' ``vw`` is taken from, not the
    printed size (measured: the same glyph at 50 %, 100 %, 150 % and 200 %); /help's own shrink
    to fit is W1's Letter case."""
    base, _st = served
    page = _open(browser, base, "/help", css=_at_margin("0"))
    _edge_judge(_dialog_pdf(page, "Letter", scale=scale), _banner_text(page), at=scale, at_least=4)
    page.context.close()


def test_every_sheet_carries_the_marking_landscape(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    base, _st = served
    page = _open(browser, base, "/help", css=_at_margin("0"))
    _edge_judge(
        _dialog_pdf(page, "Letter", landscape=True), _banner_text(page), at="land", at_least=10
    )
    page.context.close()


@pytest.mark.parametrize("theme", THEMES)
def test_every_sheet_at_margin_none_is_legible_in_every_theme(
    browser: Any, served: tuple[str, SessionState], theme: str
) -> None:
    """W7: black on white in every theme, with background graphics off (Chrome's default) and
    on."""
    base, _st = served
    page = _open(browser, base, "/help", theme=theme, css=_at_margin("0"))
    marking = _banner_text(page)
    for backgrounds in (False, True):
        pdf = _dialog_pdf(page, "Letter", backgrounds=backgrounds)
        _edge_judge(pdf, marking, at=(theme, backgrounds), at_least=10)
    page.context.close()


def _bar_ink_faults(pdf: bytes, marking: str) -> tuple[list[_Sheet], list[str]]:
    """JOIN-1's check, on every sheet: the in-flow BAR at the top and the one at the bottom (the
    innermost line that is the marking word for word and wholly on the paper, as
    :func:`_edge_faults` finds it) is printed in the ink the operator ruled for the bars — BLACK,
    ``(0, 0, 0)`` at full alpha — on the ground ruled for them — WHITE, ``(1, 1, 1)``: the last
    shape filled across the line, or the paper itself where none is. Legible is not the rule
    (any dark grey passes 4.5:1); black on white is. Returns the sheets and every fault."""
    sheets = _Paper(pdf).sheets
    want = _norm(marking)
    faults: list[str] = []
    for number, sheet in enumerate(sheets, 1):
        where = f"sheet {number} of {len(sheets)}"
        marks = {y for y, (text, _ink) in sheet.lines.items() if _norm(text) == want}
        for band in ("top", "bottom"):
            if band == "top":
                held = [y for y in marks if y <= EDGE_SHARE * sheet.height]
            else:
                held = [y for y in marks if y >= (1 - EDGE_SHARE) * sheet.height]
            held = [y for y in held if _whole(sheet, y)]
            if not held:
                faults.append(f"{where}: no bar wholly on the sheet at the {band}")
                continue
            y = max(held) if band == "top" else min(held)
            grounds = [rgb for t0, t1, rgb in sheet.fills if t0 <= y <= t1]
            ground = grounds[-1] if grounds else (1.0, 1.0, 1.0)
            ink, alpha = sheet.lines[y][1], sheet.alphas[y]
            if max(ink) > 0.004 or alpha < 0.999 or min(ground) < 0.996:
                faults.append(
                    f"{where}: the {band} bar prints ink {_shown_rgb(ink)} at alpha {alpha:.2f} "
                    f"on {_shown_rgb(ground)}, not black on white"
                )
    return sheets, faults


@pytest.mark.parametrize("backgrounds", [False, True], ids=["bg-off", "bg-on"])
@pytest.mark.parametrize("theme", THEMES)
def test_the_bars_print_black_on_white_in_every_theme(
    browser: Any, served: tuple[str, SessionState], theme: str, backgrounds: bool
) -> None:
    """JOIN-1 (R-149 / R-152, a POSITIVE witness): at the dialog's Margins "None" — where the two
    bars are the whole marking — every sheet's top bar and bottom bar print BLACK on WHITE in
    every theme, with Background graphics off (Chrome's default) and on. The ruling is one ink for
    the bars (``base.css``, rule B: ``color:#000; background:#fff``), whatever the theme paints on
    screen. Every other test of the bars asks that the ink be legible (4.5:1) or equal to a
    sibling's — a dark grey ink on white, or black on a pale grey ground, passed them all; only the
    mutant that whites the ink out (``mInk``) was red.

    Red under rule B's ink changed to ``#333`` and under its ground changed to ``#eee`` (12.6:1
    and 17.4:1, both legible)."""
    base, _st = served
    page = _open(browser, base, "/help", theme=theme, css=_at_margin("0"))
    marking = _banner_text(page)
    sheets, faults = _bar_ink_faults(_dialog_pdf(page, "Letter", backgrounds=backgrounds), marking)
    assert len(sheets) >= 10, (theme, "the page no longer prints several sheets", len(sheets))
    assert not faults, (theme, backgrounds, faults)
    page.context.close()


def test_an_unclassified_session_at_margin_none_marks_every_sheet_unclassified(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """W7: the session's own marking on every sheet, and no CUI text on any."""
    base, st = served
    before = st.ai_config
    st.ai_config = replace(before, classification=Classification.UNCLASSIFIED)
    try:
        page = _open(browser, base, "/help", css=_at_margin("0"))
        marking = _banner_text(page)
        assert marking == UNCLASSIFIED_MARKING
        sheets = _edge_judge(_dialog_pdf(page, "Letter"), marking, at="UNC", at_least=10)
        cui = _norm(CUI_MARKING)
        assert not any(cui in _norm(t) for s in sheets for t, _ in s.lines.values()), "CUI text"
        page.context.close()
    finally:
        st.ai_config = before


def test_a_spanish_session_at_margin_none_marks_every_sheet(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """W7: the bars keep the standard wording in every language (``data-no-i18n``)."""
    base, st = served
    before = st.language
    st.language = "es"
    try:
        page = _open(browser, base, "/onepager?empty-window", css=_at_margin("0"))
        assert page.evaluate("document.documentElement.lang") == "es"
        _edge_judge(_dialog_pdf(page, "A4"), _banner_text(page), at="es", at_least=2)
        page.context.close()
    finally:
        st.language = before


#: W9: a page's own print rule that puts every body child back in the flow — TYPE-ONLY (0,0,2),
#: unlayered, ``!important``, added after every page stylesheet (adopted), the page's worst case
#: for a tie. ``position:fixed!important`` holds it; a LAYERED rule of the same shape does not
#: (a disclosed limit, ADR-0568 — none is shipped).
_TYPE_ONLY_STATIC = "body>div{position:static!important}"
_ADD_PRINT_RULE = """(rule) => {
  const s = new CSSStyleSheet();
  s.replaceSync('@media print{' + rule + '}');
  document.adoptedStyleSheets = [...document.adoptedStyleSheets, s];
  return document.adoptedStyleSheets.length;
}"""


def test_a_type_only_page_rule_cannot_put_the_bars_back_in_the_flow(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """W9."""
    base, _st = served
    page = _open(browser, base, "/help", css=_at_margin("0"))
    assert page.evaluate(_ADD_PRINT_RULE, _TYPE_ONLY_STATIC) >= 1
    _edge_judge(_dialog_pdf(page, "Letter"), _banner_text(page), at="type-only", at_least=10)
    page.context.close()


@pytest.mark.parametrize("paper", ["Letter", "A5"])
@pytest.mark.parametrize("size", ["1.75", "0.9"])
def test_the_screen_size_never_reaches_the_paper(
    browser: Any, served: tuple[str, SessionState], size: str, paper: str
) -> None:
    """W10 (R-104 rule Z, R-116 Q9): the Size menu zooms the root (theme.js). At 175 % the bars'
    one-line marking ran past the right edge — ``… INFORMATION • C`` on every sheet. The bars print
    as at 100 % at every Size: every sheet marked whole, at 7.5 pt or more. (Not every word: what
    a script drew at the screen's Size keeps it — the timeline's tick labels — and a page wider
    than the sheet at 100 % needs the print dialog's Scale, not the Size menu: R-119.)"""
    base, _st = served
    page = _open(browser, base, "/help", css=_at_margin("0"), size=size)
    assert page.evaluate("document.documentElement.style.zoom") == size, "Size not applied"
    _edge_judge(_dialog_pdf(page, paper), _banner_text(page), at=(size, paper), at_least=10)
    page.context.close()


# ── R-104's twins: base.css rewritten IN THE PAGE, the same check red BY NAME ────────────────

#: base.css's R-104 rules, each anchor asserted where a twin rewrites it
_ROOM = re.compile(r"\n  body:not\(\.op-paged\)\{[^}]*\}")
_CLONE = "-webkit-box-decoration-break:clone;box-decoration-break:clone;"
_BAR_FONT = "font:700 2vw/1.25"
_FIXED = "position:fixed!important;left:0"
_INSET_TOP, _INSET_BOTTOM = "{top:2.6vw}", "{bottom:2.6vw}"
_HUD_RULE = "#sysmonDock{display:none!important}"
_BAR_INK = "color:#000!important;background:#fff!important"
_SIZE_RULE = "html{zoom:1!important}"


def _replaced(css: str, old: str, new: str, count: int = 1) -> str:
    assert css.count(old) == count, ("the rule is not where the twin expects it", old)
    return css.replace(old, new)


def _no_room(css: str) -> str:
    """mR: the bars' room (rule R) dropped."""
    out, n = _ROOM.subn("", css)
    assert n == 1, "rule R is not where the twin expects it"
    return out


def _room_not_cloned(css: str) -> str:
    """mClone: the padding kept, its repetition at each sheet break dropped."""
    return _replaced(css, _CLONE, "")


def _bars_at_11px(css: str) -> str:
    """mPx: the bars at the screen's 11 px instead of 2vw."""
    return _replaced(css, _BAR_FONT, "font:700 11px/1.25")


def _bars_not_fixed(css: str) -> str:
    """mFix: the bars left in the flow."""
    return _replaced(css, _FIXED, "left:0")


def _bars_at_the_edge(css: str) -> str:
    """mInset: the bars at the paper's very edge."""
    return _replaced(_replaced(css, _INSET_TOP, "{top:0}"), _INSET_BOTTOM, "{bottom:0}")


def _hud_printed(css: str) -> str:
    """mH: the machine's telemetry dock printed."""
    return _replaced(css, _HUD_RULE, "")


def _white_ink(css: str) -> str:
    """mInk: the bars' ink white on their white ground."""
    return _replaced(css, _BAR_INK, "color:#fff!important;background:#fff!important")


def _fixed_not_important(css: str) -> str:
    """mImp: ``position:fixed`` without ``!important``."""
    return _replaced(css, "position:fixed!important;", "position:fixed;")


def _size_reaches_the_paper(css: str) -> str:
    """mZ: rule Z dropped (DESIGN-H-v2's v4)."""
    return _replaced(css, _SIZE_RULE, "")


def _twin_faults(
    browser: Any,
    base: str,
    mutation: Callable[[str], str],
    *,
    paper: str = "Letter",
    scale: float = 1.0,
    size: str | None = None,
    rule: str | None = None,
) -> tuple[int, list[str]]:
    """/help at margin 0 with ``mutation`` served: (sheets, every fault of the check)."""
    page = _open(browser, base, "/help", css=_at_margin("0", mutation), size=size)
    if rule is not None:
        page.evaluate(_ADD_PRINT_RULE, rule)
    sheets, faults = _edge_faults(_dialog_pdf(page, paper, scale=scale), _banner_text(page))
    page.context.close()
    assert len(sheets) >= 4, ("/help no longer prints several sheets", len(sheets))
    return len(sheets), faults


#: the faults of :func:`_edge_faults`, by kind: (sheet, band, rest)
_FAULT = {
    "missing": re.compile(
        r"sheet (\d+) of \d+: no marking wholly on the sheet at the (top|bottom)"
    ),
    "size": re.compile(r"sheet (\d+) of \d+: the (top|bottom) marking is (\d+\.\d) pt"),
    "ink": re.compile(r"sheet (\d+) of \d+: the (top|bottom) marking is illegible: (.*)"),
    "inset": re.compile(r"sheet (\d+) of \d+: the (top|bottom) marking is (-?\d+\.\d) pt from .*"),
    "covered": re.compile(
        r"sheet (\d+) of \d+: the (top|bottom) marking is painted over: \d+ of its \d+ glyph runs"
    ),
    "under": re.compile(r"sheet (\d+) of \d+: \d+ line\(s\) under the (top|bottom) marking: (.*)"),
}


def _by_kind(faults: list[str]) -> dict[str, set[tuple[int, str]]]:
    """Every fault sorted into its kind, as (sheet, band); a fault of no kind is ``"other"``."""
    out: dict[str, set[tuple[int, str]]] = {kind: set() for kind in (*_FAULT, "other")}
    for fault in faults:
        kind = next((k for k, rx in _FAULT.items() if rx.fullmatch(fault)), "other")
        found = _FAULT[kind].fullmatch(fault) if kind != "other" else None
        out[kind].add((int(found.group(1)), found.group(2)) if found else (0, fault))
    return out


def _every(n: int, bands: tuple[str, ...] = ("top", "bottom")) -> set[tuple[int, str]]:
    return {(i, band) for i in range(1, n + 1) for band in bands}


@pytest.mark.parametrize(
    ("mutation", "first_sheet"), [(_no_room, True), (_room_not_cloned, False)], ids=["mR", "mClone"]
)
def test_mutation_content_under_the_bars_goes_red_by_name(
    browser: Any,
    served: tuple[str, SessionState],
    mutation: Callable[[str], str],
    first_sheet: bool,
) -> None:
    """W2: without the bars' room, or with the room on the first sheet only (no ``clone``), the
    page's lines print under the top bar — on half the sheets or more, by name and only by that
    check. mR covers sheet 1 too; mClone leaves sheet 1 (its padding is there) clean."""
    base, _st = served
    n, faults = _twin_faults(browser, base, mutation)
    kinds = _by_kind(faults)
    assert faults and all(not v for k, v in kinds.items() if k != "under"), faults
    top = {sheet for sheet, band in kinds["under"] if band == "top"}
    assert len(top) >= n // 2, (n, sorted(top))
    assert (1 in top) is first_sheet, sorted(top)


@pytest.mark.parametrize("scale", [1.0, 0.5])
def test_mutation_the_bars_at_11px_go_red_by_name(
    browser: Any, served: tuple[str, SessionState], scale: float
) -> None:
    """W3 (mPx): the screen's 11 px, shrunk with /help to fit the sheet (6.7 pt) and at the
    dialog's 50 % (4.1 pt): every sheet, top and bottom, red by the size check alone."""
    base, _st = served
    n, faults = _twin_faults(browser, base, _bars_at_11px, scale=scale)
    kinds = _by_kind(faults)
    assert kinds["size"] == _every(n) and len(faults) == 2 * n, faults
    assert all(float(f.rsplit(" ", 2)[-2]) < LEAST_PT for f in faults), faults


def test_mutation_the_bars_in_the_flow_go_red_by_name(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """W4 (mFix): bars left in the flow mark the first sheet's top and nothing after it — main's
    defect, by name."""
    base, _st = served
    n, faults = _twin_faults(browser, base, _bars_not_fixed)
    kinds = _by_kind(faults)
    # R-141: main's defect, by name — every sheet after the first loses both lines. Sheet 1's TOP
    # line is the one cell the browser decides: Chromium 158 prints it, Chrome for Testing 160
    # (CI, 2026-12-11) lost it too. Nothing else may differ.
    expected = _every(n, ("bottom",)) | _every(n, ("top",)) - {(1, "top")}
    assert expected <= kinds["missing"] <= expected | {(1, "top")}, faults
    assert all(sheet == 1 for sheet, _band in kinds["under"]), faults
    assert not kinds["size"] | kinds["ink"] | kinds["inset"] | kinds["other"], faults


def test_mutation_the_bars_at_the_edge_go_red_by_name(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """W5 (mInset): ``top:0`` / ``bottom:0`` keep the marking on the paper but at its very edge
    — every sheet, top and bottom, red by the inset check alone (the marking's own margin box
    line beside it is not "a line under it")."""
    base, _st = served
    n, faults = _twin_faults(browser, base, _bars_at_the_edge)
    kinds = _by_kind(faults)
    assert kinds["inset"] == _every(n) and len(faults) == 2 * n, faults


def test_mutation_the_telemetry_dock_printed_goes_red_by_name(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """W6 (mH): the machine's telemetry dock prints in the bottom bar's band — red by the
    under-the-bar check alone."""
    base, _st = served
    _n, faults = _twin_faults(browser, base, _hud_printed)
    kinds = _by_kind(faults)
    assert kinds["under"] and all(band == "bottom" for _sheet, band in kinds["under"]), faults
    assert len(faults) == len(kinds["under"]), faults


def test_mutation_white_ink_goes_red_by_name(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """W7 (mInk): the words, the place and the size are all right and the paper shows nothing —
    red by the ink check alone (a text-only reader passes it)."""
    base, _st = served
    n, faults = _twin_faults(browser, base, _white_ink)
    kinds = _by_kind(faults)
    assert kinds["ink"] == _every(n) and len(faults) == 2 * n, faults


@pytest.mark.parametrize("hostile", [True, False], ids=["type-only-rule", "no-page-rule"])
def test_mutation_position_without_important_goes_red_by_name(
    browser: Any, served: tuple[str, SessionState], hostile: bool
) -> None:
    """W9 (mImp): without ``!important`` the type-only page rule puts the bars back in the flow —
    sheets 2..n unmarked at the top, every sheet at the bottom. With no such rule the twin is
    green: only W9 sees it."""
    base, _st = served
    n, faults = _twin_faults(
        browser, base, _fixed_not_important, rule=_TYPE_ONLY_STATIC if hostile else None
    )
    if hostile:
        missing = _every(n, ("bottom",)) | _every(n, ("top",)) - {(1, "top")}
        assert _by_kind(faults)["missing"] == missing and len(faults) == len(missing), faults
    else:
        assert faults == [], faults


@pytest.mark.parametrize("size", ["1.75", None], ids=["size-175", "size-100"])
def test_mutation_the_screen_size_on_the_paper_goes_red_by_name(
    browser: Any, served: tuple[str, SessionState], size: str | None
) -> None:
    """W10 (mZ = DESIGN-H-v2's v4): at Size 175 % no sheet carries its marking whole, top or
    bottom (the line ends ``… • C``); at Size 100 % the twin is green: only W10 sees it."""
    base, _st = served
    n, faults = _twin_faults(browser, base, _size_reaches_the_paper, size=size)
    if size is not None:
        assert _by_kind(faults)["missing"] == _every(n) and len(faults) == 2 * n, faults
    else:
        assert faults == [], faults


def _bottom_room_at_5vw(css: str) -> str:
    """vRbot (HOT-V1 T3): the bottom room cut from 7vw to 5vw — the last line of a sheet ends
    just above the bottom bar, inside its ground."""
    return _replaced(css, "padding-bottom:7vw!important", "padding-bottom:5vw!important")


def test_mutation_a_line_inside_the_bottom_bar_goes_red_by_name(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """W2's bottom half (R-119 T3): with 5vw of room a line of /help ends inside the bottom bar's
    ground — its baseline 14.6 pt above the bar's (Letter, this machine's fonts), outside the
    one-em window, its glyphs under the bar — red by the under check alone, at the bottom."""
    base, _st = served
    _n, faults = _twin_faults(browser, base, _bottom_room_at_5vw)
    kinds = _by_kind(faults)
    assert kinds["under"] and all(band == "bottom" for _sheet, band in kinds["under"]), faults
    assert len(faults) == len(kinds["under"]), faults


# ── R-119 / ADR-0568: a chart in FULL SCREEN, and a MAXIMISED chart ─────────────────────────────
#
# The chart frame's ⤢ (chartframe.js) puts a chart in full screen through the Fullscreen API: the
# element moves to the browser's TOP LAYER, which is painted above every z-index — above the
# fixed bars. Printed so, every sheet carried the full-screen chart over the bars (HOT-V1 P1, the
# real dialog: /analysis at Margins None, Letter, sheets 1..12 of 12 with no marking; main the
# same). base.css does not print a full-screen element (rule F); chartframe.js also leaves full
# screen on ``beforeprint``, which gives the chart back to the page where Chromium lays the
# print out after the exit has landed — the real dialog, by window.print() and by Ctrl+P
# (measured) — but NOT through ``page.pdf``, where the exit lands after the print. CI's route
# therefore witnesses rule F alone, and the exit has its own witness: the event, not the paper.
# Where the Fullscreen API is missing or refused, ⤢ maximises the chart instead (``.cf-max``:
# fixed, z-index 9999), and the bars stay above it only by their own z-index (R-119 T2).

#: a page with chart frames, and the schedule it needs (a synthetic fixture, non-CUI)
CHART_FILE = REPO / "tests" / "fixtures" / "test_projects" / "TP5_LongSpan_Synthetic.xml"
CHART_PAGE = "/analysis/TP5_LongSpan_Synthetic"
CHARTFRAME_JS = BASE_CSS.parent / "chartframe.js"
_IN_FULL_SCREEN = "() => !!document.fullscreenElement"
#: the Fullscreen API taken away before the page's scripts run: ⤢ falls back to ``.cf-max``
_NO_FULLSCREEN_API = (
    "Element.prototype.requestFullscreen = undefined;"
    "Element.prototype.webkitRequestFullscreen = undefined;"
)


@pytest.fixture(scope="module")
def charted() -> Iterator[str]:
    """A session holding one schedule, served: the pages that draw charts need one."""
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    import uvicorn
    from fastapi.testclient import TestClient

    st = SessionState()
    app = create_app(st)
    with TestClient(app) as client:
        payload = CHART_FILE.read_bytes()
        r = client.post("/upload", files={"files": (CHART_FILE.name, payload, "text/xml")})
        assert r.status_code == 200, r.status_code
    assert list(st.schedules) == [CHART_FILE.stem], list(st.schedules)
    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    threading.Thread(target=server.run, daemon=True).start()
    for _ in range(150):
        if server.started:
            break
        time.sleep(0.1)
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True


def _served(rewrite: Callable[[str], str]) -> Callable[[Any], None]:
    """A route handler serving the asset rewritten (ONE parameter: playwright passes the request
    too to a handler that takes two)."""

    def serve(route: Any) -> None:
        response = route.fetch()
        route.fulfill(response=response, body=rewrite(response.text()))

    return serve


def _expanded_chart(
    browser: Any,
    base: str,
    *,
    css: Callable[[str], str] | None = None,
    js: Callable[[str], str] | None = None,
    api: bool = True,
) -> Any:
    """CHART_PAGE with its first chart expanded by its own ⤢ — full screen, or (``api=False``)
    maximised; ``css`` / ``js`` rewrite the served base.css / chartframe.js in the page."""
    ctx = browser.new_context(viewport={"width": 1400, "height": 900})
    if not api:
        ctx.add_init_script(_NO_FULLSCREEN_API)
    page = ctx.new_page()
    for name, rewrite in (("base.css", css), ("chartframe.js", js)):
        if rewrite is not None:
            page.route(re.compile(r".*/static/" + re.escape(name) + r"(\?.*)?$"), _served(rewrite))
    page.goto(base + CHART_PAGE)
    page.wait_for_load_state("networkidle")
    page.locator(".cf-frame button.cf-btn", has_text="⤢").first.click()
    page.wait_for_timeout(600)
    if api:
        assert page.evaluate(_IN_FULL_SCREEN), "the chart is not in full screen"
    else:
        assert page.evaluate("() => document.querySelectorAll('.cf-frame.cf-max').length") == 1
        assert not page.evaluate(_IN_FULL_SCREEN)
    return page


@pytest.mark.parametrize("backgrounds", [False, True], ids=["bg-off", "bg-on"])
def test_a_chart_in_full_screen_prints_every_sheet_marked(
    browser: Any, charted: str, backgrounds: bool
) -> None:
    """R-119 P1: a chart in full screen, printed at Margins None — every sheet carries the
    marking whole and uncovered, and nothing of the page runs under it (the full-screen element
    is not printed; the page prints as at rest)."""
    page = _expanded_chart(browser, charted, css=_at_margin("0"))
    pdf = _dialog_pdf(page, "Letter", backgrounds=backgrounds)
    _edge_judge(pdf, _banner_text(page), at=("full screen", backgrounds), at_least=4)
    page.context.close()


_FULL_SCREEN_RULE = ":not(:root):fullscreen{display:none!important}"


def _full_screen_printed(css: str) -> str:
    """mFs: rule F dropped — the full-screen chart prints, in the top layer."""
    return _replaced(css, _FULL_SCREEN_RULE, "")


def test_mutation_the_full_screen_chart_printed_goes_red_by_name(
    browser: Any, charted: str
) -> None:
    """mFs: without rule F every sheet's two bars are painted over by the full-screen chart (their
    text still in the file: only the paint-over check sees it) — red by that name on every sheet,
    top and bottom."""
    assert BASE_CSS.read_text(encoding="utf-8").count(_FULL_SCREEN_RULE) == 1, "rule F moved"
    page = _expanded_chart(browser, charted, css=_at_margin("0", _full_screen_printed))
    sheets, faults = _edge_faults(_dialog_pdf(page, "Letter"), _banner_text(page))
    page.context.close()
    n = len(sheets)
    assert n >= 4, n
    assert _by_kind(faults)["covered"] == _every(n), faults


_EXIT_ON_PRINT = 'window.addEventListener("beforeprint", function () {'


def test_a_chart_in_full_screen_leaves_it_before_the_print(browser: Any, charted: str) -> None:
    """chartframe.js leaves full screen on ``beforeprint`` — the event, not the paper: the exit
    lands after ``page.pdf`` has printed, so CI cannot read it on paper; the real dialog prints
    the page at rest WITH the chart (measured, R-119)."""
    page = _expanded_chart(browser, charted)
    page.evaluate("() => window.dispatchEvent(new Event('beforeprint'))")
    page.wait_for_function("() => !document.fullscreenElement", timeout=5000)
    page.context.close()


def test_mutation_no_exit_on_print_stays_in_full_screen_by_name(browser: Any, charted: str) -> None:
    """mExit: chartframe.js without its ``beforeprint`` exit — the chart stays in full screen."""
    assert CHARTFRAME_JS.read_text(encoding="utf-8").count(_EXIT_ON_PRINT) == 1, "the exit moved"

    def no_exit(js: str) -> str:
        assert js.count(_EXIT_ON_PRINT) == 1, "the exit is not where the twin expects it"
        return js.replace(
            _EXIT_ON_PRINT, 'window.addEventListener("sf-no-such-event", function () {'
        )

    page = _expanded_chart(browser, charted, js=no_exit)
    page.evaluate("() => window.dispatchEvent(new Event('beforeprint'))")
    page.wait_for_timeout(1500)
    assert page.evaluate(_IN_FULL_SCREEN), "left full screen without the exit"
    page.context.close()


#: the bars' place above every other fixed box (base.css)
_BAR_Z = "margin:0!important;z-index:2147483000;"


def _maximised_faults(browser: Any, base: str, mutation: Callable[[str], str] | None = None) -> Any:
    page = _expanded_chart(browser, base, css=_at_margin("0", mutation), api=False)
    sheets, faults = _edge_faults(_dialog_pdf(page, "Letter"), _banner_text(page))
    page.context.close()
    assert len(sheets) >= 4, len(sheets)
    return len(sheets), _by_kind(faults)


def test_a_maximised_chart_prints_under_the_marking(browser: Any, charted: str) -> None:
    """R-119 T2: ⤢ without the Fullscreen API maximises the chart (``.cf-max``: fixed, z-index
    9999, printed on every sheet); the bars stay above it — every sheet marked, whole, legible,
    unpainted-over. Its first line under the top bar is HOT-V1's N5 (unruled): the under kind
    is not this witness's."""
    _n, kinds = _maximised_faults(browser, charted)
    assert not any(v for k, v in kinds.items() if k != "under"), kinds


def test_mutation_the_bars_below_a_maximised_chart_go_red_by_name(
    browser: Any, charted: str
) -> None:
    """vZidx (HOT-V1 T2): the bars' z-index dropped — the maximised chart is painted over both
    bars on every sheet, red by the paint-over check (the text is still in the file)."""
    assert BASE_CSS.read_text(encoding="utf-8").count(_BAR_Z) == 1, "the bars' z-index moved"
    n, kinds = _maximised_faults(
        browser, charted, lambda css: _replaced(css, _BAR_Z, "margin:0!important;")
    )
    assert kinds["covered"] == _every(n), kinds


# ── R-122 / ADR-0568: a page printed while SCROLLED ───────────────────────────────────────────────
#
# At the dialog's Margins "None" Chromium clips the fixed bars at the foot of EVERY sheet by a band
# that grows with how far the page is scrolled when the print starts (HOT-RV1 RP1, HOT-FIX1B in the
# real dialog: /analysis scrolled 100 px or more, Letter and A4, every sheet without its bottom
# bar, by window.print() and by Ctrl+P, at rest and with a chart in full screen; scrolled 0: every
# sheet marked). ``page.pdf`` does NOT clip (measured: /help and /analysis scrolled 0 / 100 / 1380,
# every sheet marked), so CI cannot read this on paper. printguard.js — the one script on every
# page that prints the bars — puts the page at its top on ``beforeprint`` and back on
# ``afterprint``; this witness reads the EVENT, and the real dialog is re-run by each verifier.

PRINTGUARD_JS = BASE_CSS.parent / "printguard.js"
_RESET_ON_PRINT = (
    'window.addEventListener("beforeprint", function () {\n      left = window.scrollX;'
)
#: how far down the witness scrolls (HOT-FIX1B in the real dialog: a scroll of 20 px clipped a
#: ~10 pt band at the foot of every sheet, one of 100 px took the whole bottom bar)
_SCROLLED = 1500
_LEAST_SCROLL = 100
#: and the least scroll there is (HOT-V2 T-pg2: a reset that left scrolls of 300 px or less alone
#: passed the 1500 px witness, and lost every bottom bar in the dialog at 250 px)
_SCROLLED_A_LITTLE = 1


def _scroll_down(page: Any) -> int:
    y = int(page.evaluate(f"() => (window.scrollTo(0, {_SCROLLED}), window.scrollY)"))
    assert y >= _LEAST_SCROLL, y
    return y


#: ``beforeprint``, then ``afterprint``, each read in the SAME synchronous step as its dispatch —
#: the browser lays the print out right after ``beforeprint`` (``window.print()``), so a reset
#: deferred to a timer lands too late (HOT-V2 T-pg1: a ``setTimeout(…, 0)`` reset passed a witness
#: that read in a second evaluate, and lost every bottom bar in the dialog)
_PRINT_EVENTS = """() => {
  window.dispatchEvent(new Event('beforeprint'));
  const during = window.scrollX + window.scrollY;
  window.dispatchEvent(new Event('afterprint'));
  return [during, window.scrollY];
}"""


def _printed_from(page: Any) -> list[int]:
    """Where the page stands right after ``beforeprint``, and right after ``afterprint``."""
    return [int(v) for v in page.evaluate(_PRINT_EVENTS)]


def test_a_scrolled_page_prints_from_its_top(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """R-122: ``beforeprint`` puts a scrolled page at its top (so no sheet's bottom bar is
    clipped), and ``afterprint`` gives it back its place."""
    page = _open(browser, served[0], "/help")
    y = _scroll_down(page)
    assert _printed_from(page) == [0, y]
    page.context.close()


def test_a_page_scrolled_a_little_prints_from_its_top(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """R-128 (HOT-V2 T-pg2): the reset has no threshold — a page scrolled by the least there is
    (1 px) is put at its top too, and given its place back."""
    page = _open(browser, served[0], "/help")
    y = int(page.evaluate(f"() => (window.scrollTo(0, {_SCROLLED_A_LITTLE}), window.scrollY)"))
    assert y == _SCROLLED_A_LITTLE, y
    assert _printed_from(page) == [0, y]
    page.context.close()


def test_a_scrolled_page_with_a_chart_in_full_screen_prints_from_its_top(
    browser: Any, charted: str
) -> None:
    """R-122, RP1's own state: at Size 175 % the chart's ⤢ is below the fold, so putting the chart
    in full screen leaves the page scrolled down; ``beforeprint`` still puts it at its top."""
    ctx = browser.new_context(viewport={"width": 1400, "height": 900})
    ctx.add_init_script("try{localStorage.setItem('sf-scale','1.75')}catch(e){}")
    page = ctx.new_page()
    page.goto(charted + CHART_PAGE)
    page.wait_for_load_state("networkidle")
    page.locator(".cf-frame button.cf-btn", has_text="⤢").first.click()
    page.wait_for_timeout(600)
    assert page.evaluate(_IN_FULL_SCREEN), "the chart is not in full screen"
    y = int(page.evaluate("() => window.scrollY"))
    assert y >= _LEAST_SCROLL, y
    assert _printed_from(page)[0] == 0
    ctx.close()


def test_mutation_no_scroll_reset_on_print_stays_scrolled_by_name(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """mTop: printguard.js without its ``beforeprint`` reset — the page prints where it is
    scrolled to (the real dialog then drops every sheet's bottom bar at Margins None)."""
    assert PRINTGUARD_JS.read_text(encoding="utf-8").count(_RESET_ON_PRINT) == 1, "the reset moved"
    off = _RESET_ON_PRINT.replace("beforeprint", "sf-no-such-event")

    def no_reset(js: str) -> str:
        assert js.count(_RESET_ON_PRINT) == 1, "the reset is not where the twin expects it"
        return js.replace(_RESET_ON_PRINT, off)

    ctx = browser.new_context(viewport={"width": 1400, "height": 900})
    page = ctx.new_page()
    page.route(re.compile(r".*/static/printguard\.js(\?.*)?$"), _served(no_reset))
    page.goto(served[0] + "/help")
    page.wait_for_load_state("networkidle")
    y = _scroll_down(page)
    assert _printed_from(page)[0] == y, "put at its top without the reset"
    ctx.close()


# ── R-128 / ADR-0568: a page printed with text SELECTED ───────────────────────────────────────────
#
# With text selected on the page or in a text box, the dialog opened by Ctrl+P (or the browser's
# menu) offers "Selection only", which prints the selection alone with none of base.css's print
# rules: every sheet UNMARKED (HOT-V2 S1 in the real dialog, Margins None and Default; HOT-FIX2:
# a selection in /analysis's find box too). printguard.js clears the selection on
# ``beforeprint``; the dialog then does not offer the box and prints the whole page, marked
# (HOT-FIX2, the real dialog). ``page.pdf`` has no "Selection only", so this witness reads the
# EVENT, in the same synchronous step as its dispatch; the paper is the dialog battery's.

_CLEAR_ON_PRINT = (
    'window.addEventListener("beforeprint", function () {\n'
    "      var selection = window.getSelection();\n"
    "      if (selection) selection.removeAllRanges();"
)
#: forty-one of /help's paragraphs, list items and cells, from a third of the way down (S1's own)
_SELECT_TEXT = """() => {
  const ps = [...document.querySelectorAll('main p, main li, main td')];
  const i = Math.floor(ps.length / 3);
  const r = document.createRange();
  r.setStartBefore(ps[i]);
  r.setEndAfter(ps[Math.min(ps.length - 1, i + 40)]);
  getSelection().removeAllRanges();
  getSelection().addRange(r);
  return String(getSelection()).length;
}"""
#: text typed into the timeline's find box and selected there
_SELECT_IN_BOX = """() => {
  const box = document.getElementById('gridFind');
  box.focus();
  box.value = 'Task Task Task';
  box.select();
  return String(getSelection()).length;
}"""
_SELECTED_AFTER_PRINT = """() => {
  window.dispatchEvent(new Event('beforeprint'));
  return [String(getSelection()).length, getSelection().rangeCount];
}"""


def _selection_printed(page: Any, select: str) -> list[int]:
    """What is selected right after ``beforeprint``: [its characters, its ranges]."""
    assert int(page.evaluate(select)) > 10, "nothing was selected"
    return [int(v) for v in page.evaluate(_SELECTED_AFTER_PRINT)]


def test_a_selection_is_cleared_before_the_print(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """R-128 (HOT-V2 S1): text selected on the page is gone once ``beforeprint`` has run, so the
    dialog offers no "Selection only" and prints the whole page, marked."""
    page = _open(browser, served[0], "/help")
    assert _selection_printed(page, _SELECT_TEXT) == [0, 0]
    page.context.close()


def test_a_selection_in_a_text_box_is_cleared_before_the_print(browser: Any, charted: str) -> None:
    """R-128 (HOT-FIX2): text selected in a text box (the timeline's find box) offers "Selection
    only" too (measured in the real dialog: one unmarked sheet); ``beforeprint`` clears it."""
    ctx = browser.new_context(viewport={"width": 1400, "height": 900})
    page = ctx.new_page()
    page.goto(charted + CHART_PAGE)
    page.wait_for_load_state("networkidle")
    assert _selection_printed(page, _SELECT_IN_BOX) == [0, 0]
    ctx.close()


def test_mutation_no_selection_clear_on_print_keeps_it_by_name(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """mSel: printguard.js without its ``beforeprint`` clear — the selection is still there (the
    real dialog then offers "Selection only", which prints every sheet unmarked)."""
    assert PRINTGUARD_JS.read_text(encoding="utf-8").count(_CLEAR_ON_PRINT) == 1, "the clear moved"
    off = _CLEAR_ON_PRINT.replace("beforeprint", "sf-no-such-event")

    def no_clear(js: str) -> str:
        assert js.count(_CLEAR_ON_PRINT) == 1, "the clear is not where the twin expects it"
        return js.replace(_CLEAR_ON_PRINT, off)

    ctx = browser.new_context(viewport={"width": 1500, "height": 950})
    page = ctx.new_page()
    page.route(re.compile(r".*/static/printguard\.js(\?.*)?$"), _served(no_clear))
    page.goto(served[0] + "/help")
    page.wait_for_load_state("networkidle")
    chars, ranges = _selection_printed(page, _SELECT_TEXT)
    assert chars > 10 and ranges == 1, ("cleared without the clear", chars, ranges)
    ctx.close()


# ── rule H stays on paper: the telemetry dock still shows on SCREEN ───────────────────────────
#
# Rule H (``#sysmonDock{display:none!important}``) is a print rule. ``_screen_unchanged`` toggles
# only the block that holds ``@page cui``, so the same rule leaked OUTSIDE print was in both of its
# snapshots and passed every screen test (HOT-V2 vHscreen): the dock gone from every page.

_HUD_DISPLAY = "() => getComputedStyle(document.getElementById('sysmonDock')).display"


def _hud_shown(page: Any) -> None:
    """The dock is on the screen (sysmon.js builds it on load; it shows by default, ADR-0147),
    and not on paper."""
    page.wait_for_selector("#sysmonDock", state="attached")
    shown = page.evaluate(_HUD_DISPLAY)
    assert shown != "none", ("the telemetry dock is gone from the screen", shown)
    page.emulate_media(media="print")
    assert page.evaluate(_HUD_DISPLAY) == "none", "the telemetry dock prints"
    page.emulate_media(media="screen")


def test_the_telemetry_dock_shows_on_screen(browser: Any, served: tuple[str, SessionState]) -> None:
    """Rule H hides the dock on paper only."""
    page = _open(browser, served[0], "/help")
    _hud_shown(page)
    page.context.close()


def test_mutation_the_telemetry_dock_hidden_on_screen_goes_red_by_name(
    browser: Any, served: tuple[str, SessionState]
) -> None:
    """vHscreen (HOT-V2): rule H served outside print as well — the dock is gone from the screen,
    red by that name."""
    assert BASE_CSS.read_text(encoding="utf-8").count(_HUD_RULE) == 1, "rule H moved"
    page = _open(browser, served[0], "/help", css=lambda css: css + "\n" + _HUD_RULE + "\n")
    with pytest.raises(AssertionError, match="the telemetry dock is gone from the screen"):
        _hud_shown(page)
    page.context.close()
