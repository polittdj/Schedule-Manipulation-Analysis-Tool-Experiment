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
        sheet = _Sheet(height=float(box.group(4)) - float(box.group(2)))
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
) -> Any:
    """``path`` in a new context in ``theme``; ``css`` rewrites the served base.css in-page."""
    ctx = browser.new_context(viewport={"width": 1500, "height": 950})
    ctx.add_init_script(f"try{{localStorage.setItem('sf-theme','{theme}')}}catch(e){{}}")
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
    page.emulate_media(media=None)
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
    """Without the rule every one of /help's sheets is blank, by name; with background graphics
    on, the overlay prints as its faint gradient and the same sheets show (the check reads what is
    painted, not the theme's name)."""
    base, _st = served
    page = _open(browser, base, "/help", theme="jarvis", css=_scanline_printed)
    sheets, faults = _blank_faults(page.pdf(format="Letter"))
    n = len(sheets)
    assert n >= PAGES["/help"], ("/help no longer prints several sheets", n)
    assert [f.split(":")[0] for f in faults] == [f"sheet {i} of {n}" for i in range(1, n + 1)], (
        faults
    )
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
