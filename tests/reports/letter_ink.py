"""How much of every letter inside a bar can be READ, from the pixels of a rendered export (LODESTAR
2.10, R-A196-10). Tests only.

A deck is rendered three times by a program that is not ours (a PDF by poppler, a PowerPoint by
LibreOffice): as it is, without the texts inside its bars, and with those texts in a colour of their
own. The third says which pixels a letter covers wholly, the first what is seen there, the second
what lies under it. So nothing here asks our tables where a letter stands, how wide it is or what
colour it was given, and a letter's INK is judged, not the box round it: a "1" whose stem is gone is
gone, however much of its box is left."""

from __future__ import annotations

import re
import subprocess
from collections.abc import Callable, Iterable, Iterator, Sequence
from functools import cache
from pathlib import Path
from typing import Any, NamedTuple

import pytest

from reports import page_space_painters as painters
from reports.percent_look import ratio

#: The colours the texts are painted in to be found, by the ink they have: two, so that what the
#: export wrote as two runs stays two. The % complete is blue: it has its own ground.
_FOUND = {True: "FF00FF", False: "F000FF"}
_NUMBER = "0000FE"
_SOLID = re.compile(rb"(?:[\xf0\xff]\x00\xff)+")
_TEXTS = ("Label: ", "Start date: ", "Finish date: ")
#: The face LibreOffice sets Calibri in: another one is wider, and its letters stand elsewhere.
CARLITO = Path("/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf")


def _found(bit: Any) -> Any:
    if bit.color in (*_FOUND.values(), _NUMBER):
        return bit  # a line handed on from one of the painter's doors to the other
    ink = _NUMBER if bit.ground else _FOUND[bit.color == "FFFFFF"]
    return bit._replace(color=ink, ground="")


class Read(NamedTuple):
    """One letter (or one part of it, as an "i" has two) as rendered."""

    page: int
    bar: int
    #: where it begins, in slide points
    x: float
    #: the share of its solid pixels that has 3:1 or better on the ground under it
    share: float


def _drawn(painter: Any, how: str, make: Callable[[], bytes]) -> bytes:
    """The export with the texts inside its bars left out (``bare``) or in colours of their own
    (``found``); a text beside a bar glows, so it is known by that, and is left out of both."""
    real = {name: getattr(painter, name) for name in ("paragraphs", "text_runs")}

    def seen(name: str) -> Callable[..., None]:
        def paint(
            self: Any, x: float, y: float, w: float, h: float, text: Any, *a: Any, **k: Any
        ) -> None:
            if str(k.get("name", "")).startswith(_TEXTS):
                if how == "bare" or k.get("glow"):
                    return
                lines = [text] if name == "text_runs" else text
                lines = [[_found(b) for b in line] for line in lines]
                text = lines[0] if name == "text_runs" else lines
            real[name](self, x, y, w, h, text, *a, **k)

        return paint

    with pytest.MonkeyPatch.context() as m:
        for name in real:
            m.setattr(painter, name, seen(name))
        return make()


def _pages(path: Path, dpi: int, x: float, wide: float) -> Iterator[tuple[int, bytes]]:
    """``(a row's bytes, the pixels)`` of the strip ``x .. x + wide`` of every page of a PDF, one
    page at a time: a deck's pixels are gigabytes."""
    stem = path.with_suffix("")
    k = dpi / 72
    for old in path.parent.glob(f"{stem.name}-*.ppm"):
        old.unlink()
    strip = ["-x", str(int(x * k)), "-y", "0", "-W", str(int(wide * k)), "-H", str(int(540 * k))]
    subprocess.run(
        [painters.tool("pdftoppm"), "-r", str(dpi), *strip, str(path), str(stem)],
        capture_output=True,
        timeout=300,
        check=True,
    )
    for ppm in sorted(path.parent.glob(f"{stem.name}-*.ppm")):
        data = ppm.read_bytes()
        head = re.match(rb"P6\s+(\d+)\s+(\d+)\s+255\s", data)
        assert head is not None
        ppm.unlink()
        yield 3 * int(head[1]), data[head.end() :]


Runs = list[tuple[int, int, int]]


def _touch(above: tuple[int, int, int], run: tuple[int, int, int]) -> bool:
    return above[0] == run[0] - 1 and above[1] <= run[2] and run[1] <= above[2]


def _letters(row: int, pixels: bytes, top: int, bottom: int, left: int, right: int) -> list[Runs]:
    """The connected parts of what a bar's texts cover, each as ``(line, from, to)`` in pixels."""
    parts: list[Runs] = []
    open_: list[Runs] = []
    for y in range(top, bottom):
        line = pixels[y * row + 3 * left : y * row + 3 * right]
        now: list[Runs] = []
        for m in _SOLID.finditer(line):
            a = left + (m.start() + 2) // 3
            run = (y, a, a + (m.end() - m.start()) // 3)
            near = [
                p
                for p in open_
                if any(r[0] == y - 1 and r[1] <= run[2] and run[1] <= r[2] for r in p[-40:])
            ]
            part: Runs = near[0] if near else []
            for other in near[1:]:
                part.extend(other)
                other.clear()
            part.append(run)
            if not near:
                parts.append(part)
            if not any(part is p for p in now):
                now.append(part)
        open_ = [p for p in now if p]
    return [p for p in parts if sum(b - a for _y, a, b in p) >= 12]


#: Per page, the box ``(x0, y0, x1, y1)`` of each bar with a finished part.
Boxes = Sequence[Sequence[tuple[float, float, float, float]]]


def _shots(
    kind: str,
    make: Callable[[], bytes],
    painter: Any,
    bars: Boxes,
    dpi: int,
    strip: tuple[float, float],
    folder: Path,
) -> Iterator[tuple[Any, ...]]:
    """Of each page its bars and its three renders: as it is, without its texts, with them found."""
    shots = []
    for how in ("seen", "bare", "found"):
        path = folder / f"{how}.{kind}"
        path.write_bytes(make() if how == "seen" else _drawn(painter, how, make))
        if kind == "pptx":
            path = painters.libreoffice_pdf(painters.tool("soffice"), path, folder)
        shots.append(_pages(path, dpi, *strip))
    return zip(bars, *shots, strict=True)


def letters(
    kind: str,
    make: Callable[[], bytes],
    painter: Any,
    bars: Boxes,
    dpi: int,
    strip: tuple[float, float],
    folder: Path,
) -> list[Read]:
    """Every letter inside a bar with a finished part. ``strip``: what of the page's width is
    looked at."""
    out = []
    k = dpi / 72

    @cache
    def reads(ink: bytes, ground: bytes) -> bool:
        return ratio(ink.hex(), ground.hex()) >= 3

    shots = _shots(kind, make, painter, bars, dpi, strip, folder)
    for n, (page, (row, top), (_r, under), (_s, where)) in enumerate(shots):
        for i, (x0, y0, x1, y1) in enumerate(page):
            left, right = max(0, int((x0 - strip[0]) * k)), min(row // 3, int((x1 - strip[0]) * k))
            for part in _letters(row, where, int(y0 * k), int(y1 * k), left, right):
                good = every = 0
                for y, a, b in part:
                    read = [
                        reads(top[at : at + 3], under[at : at + 3])
                        for at in range(3 * (y * row // 3 + a - 1), 3 * (y * row // 3 + b + 1), 3)
                    ]
                    # a letter is set to the pixel: one beside a pixel that reads is the renderer's
                    good += sum(map(any, zip(read, read[1:], read[2:], strict=False)))
                    every += b - a
                x = strip[0] + min(a for _y, a, _b in part) / k
                out.append(Read(n, i, round(x, 2), good / every))
    return out


def lost(read: Iterable[Read], least: float = 0.9) -> list[Read]:
    return [r for r in read if r.share < least]


class Beside(NamedTuple):
    """What stands beside the white line at the end of one bar's finished part, as rendered."""

    page: int
    bar: int
    #: whether the line is there, read without the texts
    drawn: bool
    #: how much of the ground's own colour is seen between the line, or its place where it is left
    #: out, and the nearest WHITE letter, in points, on the row of pixels where it is least
    white: float
    #: the same for the nearest letter of any other colour
    dark: float


def beside(
    kind: str,
    make: Callable[[], bytes],
    painter: Any,
    bars: Boxes,
    ends: Sequence[Sequence[float]],
    dpi: int,
    strip: tuple[float, float],
    folder: Path,
) -> list[Beside]:
    """The white line at the end of each finished part, and the letters beside it (R-A196-13).
    ``ends``: per page, where each bar's finished part ends; the line is its last point. A white
    letter is one that is white where it is seen; the % complete has its own ground and is none."""
    out = []
    k = dpi / 72

    @cache
    def light(ink: bytes) -> bool:
        return ratio(ink.hex(), "FFFFFF") < 1.5

    shots = _shots(kind, make, painter, bars, dpi, strip, folder)
    for n, (page, (row, top), (_r, under), (_s, where)) in enumerate(shots):
        for i, (x0, y0, x1, y1) in enumerate(page):
            left, right = max(0, int((x0 - strip[0]) * k)), min(row // 3, int((x1 - strip[0]) * k))
            u, v = (round((ends[n][i] - back - strip[0]) * k) for back in (1, 0))
            at = int((y0 + y1) / 2 * k) * row + 3 * ((u + v) // 2)
            near = {True: 99.0, False: 99.0}
            for y in range(int(y0 * k), int(y1 * k)):
                line = y * row
                for m in _SOLID.finditer(where[line + 3 * left : line + 3 * right]):
                    a = left + (m.start() + 2) // 3
                    b = a + (m.end() - m.start()) // 3
                    if a - v > 3 * k or u - b > 3 * k:
                        continue
                    gap = sum(
                        top[q : q + 3] == under[q : q + 3]
                        for side in (range(b, u), range(v, a))
                        for q in range(line + 3 * side.start, line + 3 * side.stop, 3)
                    )
                    mid = line + 3 * ((a + b) // 2)
                    ink = light(top[mid : mid + 3])
                    near[ink] = min(near[ink], gap / k)
            out.append(Beside(n, i, light(under[at : at + 3]), near[True], near[False]))
    return out
