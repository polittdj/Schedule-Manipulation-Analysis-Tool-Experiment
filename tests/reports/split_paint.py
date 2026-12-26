"""What a painter REALLY drew of a task whose work stopped (LODESTAR 2.9), judged against the
schedule file itself. Tests only.

READ BACK, never the layout: :func:`from_pptx` reads the shapes of a PowerPoint slide,
:func:`from_pdf` the paths of a PDF page, and ``tests/lodestar/test_lodestar_splits_browser.py`` the
elements of LODESTAR's page. Each gives a :class:`Painted`: x runs by task name.

THE TRUTH (:func:`truth`): where the work began and ended by MPXJ's reading of the ``.mpp``
(``splits_oracle.MPXJ_W``), the task's two ends by the raw Start and Finish, and the day its
finished part reaches by the raw Start, Finish, Stop and percent.

THE RULER: every slide here also holds a task worked in one run (:data:`RULER`) from the first date
to the last. The two ends of ITS bar, as painted, say which x is which date, so nothing here asks
the program for its scale.

:func:`problems` names each way the two disagree; the first word is the rule."""

from __future__ import annotations

import datetime as dt
import io
import re
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from fractions import Fraction
from itertools import pairwise
from typing import Any

from reports import splits_oracle as so
from reports import test_onepager_splits as layout
from reports.test_onepager_progress_exports import _blocks
from schedule_forensics.reports import onepager as op

Run = tuple[float, float]
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
EMU = 12700
RULER = "Ruler"
#: A piece narrower than this is drawn this wide (R-A193-17).
FLOOR = 3.0
#: How far a painted edge may be from its date: the three carriers round to 1/12,700 pt, to a
#: hundredth and to nothing. A day is at least 0.2 pt on every slide judged here.
NEAR = 0.03
#: The mark where the finished part ends inside a piece.
MARK = 1.0


@dataclass
class Bar:
    """One task as painted: its pieces, the dotted runs, the finished runs, the mark."""

    pieces: list[Run] = field(default_factory=list)
    dots: list[Run] = field(default_factory=list)
    shaded: list[Run] = field(default_factory=list)
    mark: list[Run] = field(default_factory=list)
    ghost: list[Run] = field(default_factory=list)
    #: the parts in paint order: ``stop`` ``bar`` ``done`` ``mark`` ``ghost``
    order: list[str] = field(default_factory=list)


@dataclass
class Painted:
    bars: dict[str, Bar]
    #: the legend's texts
    legend: list[str]
    #: how many symbols the legend draws for its dotted entry: the pieces and the dots
    glyph: tuple[int, int]


@dataclass(frozen=True)
class Truth:
    pieces: list[tuple[dt.date, dt.date]]
    done: dt.date | None


# ── the truth ─────────────────────────────────────────────────────────────────────────────────


def truth(name: str) -> dict[str, Truth]:
    """Every split task of a committed schedule (``test_onepager_splits.FILES``), by Unique ID."""
    table, raw = so.MPXJ_W[f"00_REFERENCE_INTAKE/mpp/{layout.FILES[name][0]}"], layout._raw(name)
    out = {}
    for uid in set(table.segments) - set(table.withheld):
        at = raw[str(uid)]
        start, finish = (dt.datetime.fromisoformat(at[k]) for k in ("Start", "Finish"))
        runs = [
            [dt.datetime.fromisoformat(end).date() for end in run.split("/")]
            for run in table.segments[uid]
        ]
        runs[0][0], runs[-1][1] = start.date(), finish.date()
        for one, two in pairwise(runs):  # a stop inside one date shows as one day (R-A193-6)
            two[0] = max(two[0], one[1] + dt.timedelta(days=1))
        days, done = (finish.date() - start.date()).days, None
        if at["percent"] >= 100:
            done = finish.date()
        elif at["percent"] > 0 and at["Stop"]:
            share = Fraction((dt.datetime.fromisoformat(at["Stop"]) - start) / (finish - start))
            k = min(int(share * days + Fraction(1, 2)), days)
            done = start.date() + dt.timedelta(days=k) if k > 0 else None
            # lead note: a piece over by the Stop's instant is finished (V2-2), WAS the days alone
            over = layout._over(table.segments[uid], at["Stop"])
            done = max((d for d in (done, over) if d is not None), default=None)
        out[str(uid)] = Truth([(a, b) for a, b in runs], done)
    return out


def ruled(items: Iterable[op.OnePagerItem], ends: tuple[dt.date, dt.date]) -> list[Any]:
    """``items`` named by their Unique IDs, with the ruler."""
    named = [replace(i, name=f"T{i.uid}") for i in items]
    bar = layout._item(RULER, [ends], "999999")
    return [replace(bar, lane=layout.ONE), *named]


def ends_of(*names: str) -> tuple[dt.date, dt.date]:
    dates = [d for n in names for t in truth(n).values() for run in t.pieces for d in run]
    return min(dates), max(dates)


# ── the judge ─────────────────────────────────────────────────────────────────────────────────


def problems(
    got: Painted,
    now: Mapping[str, Truth],
    was: Mapping[str, Truth] | None = None,
    *,
    ends: tuple[dt.date, dt.date],
) -> list[str]:
    """What the slide shows that the schedule does not say. ``now`` / ``was``: the split tasks that
    should be on it, and, on Compare, the split prior outlines."""
    lo, hi = got.bars[RULER].pieces[0]
    day = (hi - lo) / (ends[1] - ends[0]).days
    out: list[str] = []

    def x(date: dt.date) -> float:
        return lo + (date - ends[0]).days * day

    def runs(uid: str, what: str, drawn: Sequence[Run], want: Sequence[Any]) -> None:
        if len(drawn) != len(want):
            out.append(f"{what}: {uid} is drawn in {len(drawn)} piece(s), worked in {len(want)}")
            return
        for (a, b), (s, f) in zip(drawn, want, strict=True):
            u, v = x(s), x(f)
            wide = v - u >= FLOOR
            fits = abs(a - u) < NEAR and abs(b - v) < NEAR
            covers = a <= u + NEAR and v <= b + NEAR and b - a <= FLOOR + NEAR
            if not (fits if wide else covers):
                out.append(f"{what}: {uid} {s}..{f} is at {a:.2f}..{b:.2f}, not {u:.2f}..{v:.2f}")
        for ((_a, b), (c, _d)), ((_s, f), (s, _f)) in zip(
            pairwise(drawn), pairwise(want), strict=True
        ):
            if c - b < min(1.0, x(s) - x(f)) - NEAR:  # what every stop keeps (R-A193-17)
                out.append(f"{what}: {uid} shows its stop {f}..{s} only {c - b:.2f} wide")

    for uid, want in now.items():
        bar = got.bars.get(f"T{uid}")
        if bar is None:
            out.append(f"missing: {uid}")
            continue
        runs(uid, "pieces", bar.pieces, want.pieces)
        if len(bar.pieces) != len(want.pieces):
            continue
        stops = [(b, c) for (_a, b), (c, _d) in pairwise(bar.pieces)]
        for u, v in stops:
            if not any(u - NEAR <= a < b <= v + NEAR for a, b in bar.dots):
                out.append(f"dots: {uid} shows nothing over its stop at {u:.2f}")
        for a, b in bar.dots:
            if not any(u - NEAR <= a < b <= v + NEAR for u, v in stops):
                out.append(f"dots: {uid} dotted {a:.2f}..{b:.2f}, where it was worked")
        # ── the finished part, piece by piece ──
        ended, left = None, list(bar.shaded)
        for (a, b), (s, f) in zip(bar.pieces, want.pieces, strict=True):
            on = [r for r in left if a - NEAR <= r[0] and r[1] <= b + NEAR]
            left = [r for r in left if r not in on]
            done = want.done
            if done is None or (s >= done and f > done):
                if on:
                    out.append(f"shading: {uid} {s}..{f} is shaded, and no work was done on it")
                continue
            to = b if f <= done else x(done)
            slack = NEAR if f <= done or b - a > FLOOR + NEAR else FLOOR
            if len(on) != 1 or abs(on[0][0] - a) > NEAR or abs(on[0][1] - to) > slack:
                out.append(f"shading: {uid} {s}..{f} is shaded {on}, not {a:.2f}..{to:.2f}")
            elif f > done:
                ended = on[0]
        if left:
            out.append(f"shading: {uid} is shaded over a stop, {left}")
        # lead note: R-A196-7: never more than half of the finished run it closes, WAS the last
        # point and the whole of a shorter run (Large_Test_File's 4198 is finished for 1.55 pt)
        marks = [] if ended is None else [(max(sum(ended) / 2, ended[1] - MARK), ended[1])]
        if len(marks) != len(bar.mark) or any(
            abs(m[end] - n[end]) > NEAR
            for m, n in zip(marks, bar.mark, strict=False)
            for end in (0, 1)
        ):
            out.append(f"mark: {uid} has {bar.mark}, the work done ends at {marks}")
        parts = ["stop", "bar", *(["done"] if bar.shaded else []), *(["mark"] if bar.mark else [])]
        if [part for part in bar.order if part != "ghost"] != parts:
            out.append(f"order: {uid} is painted {bar.order}, not {parts}")
    for uid, want in (was or {}).items():
        bar = got.bars.get(f"T{uid}")
        runs(uid, "ghost", [] if bar is None else bar.ghost, want.pieces)
    asked = any(bar.dots for bar in got.bars.values())
    if got.legend.count("Dotted: work stopped") != asked:
        out.append(f"legend: {got.legend} for a slide with{'' if asked else 'out'} dots")
    if got.glyph != ((2, 1) if asked else (0, 0)):
        out.append(f"legend: its dotted symbol is {got.glyph}")
    for name, bar in got.bars.items():
        if name[1:] not in now and (bar.dots or len(bar.pieces) > 1):
            out.append(f"pieces: {name} never stopped, and is drawn as if it had")
    return out


def rules(said: Iterable[str]) -> set[str]:
    return {line.split(":")[0] for line in said}


# ── the PowerPoint ────────────────────────────────────────────────────────────────────────────

_PARTS = {
    "Activity: ": ("bar", "pieces"),
    "Work stopped: ": ("stop", "dots"),
    "Done part: ": ("done", "shaded"),
    "Done mark: ": ("mark", "mark"),
    "Prior activity: ": ("ghost", "ghost"),
}


def _collect(shapes: Iterable[tuple[str, list[Run], bool]], legend: list[str]) -> Painted:
    """``(name, runs, shown)`` of every shape in paint order as a :class:`Painted`: a shape with
    neither fill nor outline shows nothing. A task painted as two shapes of a kind is an error."""
    bars: dict[str, Bar] = {}
    symbol = [0, 0]
    for name, runs, shown in shapes:
        if name == "Legend: work stopped":
            symbol[len(runs) == 1 and runs[0][1] - runs[0][0] > 3] += 1
        for prefix, (kind, where) in _PARTS.items():
            if name.startswith(prefix):
                bar = bars.setdefault(name.removeprefix(prefix), Bar())
                assert not getattr(bar, where), f"{name} is painted twice"
                if shown:
                    setattr(bar, where, runs)
                    bar.order.append(kind)
    return Painted(bars, legend, (symbol[0], symbol[1]))


def slides(deck: bytes) -> list[ET.Element]:
    with zipfile.ZipFile(io.BytesIO(deck)) as z:
        parts = [n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
        parts.sort(key=lambda n: int(re.sub(r"\D", "", n)))
        return [ET.fromstring(z.read(n)) for n in parts]


def _pptx_runs(sppr: ET.Element) -> list[Run]:
    """The x extent of each subpath of a shape (a preset is one box)."""
    off, ext = sppr.find(f"{A}xfrm/{A}off"), sppr.find(f"{A}xfrm/{A}ext")
    assert off is not None and ext is not None
    x0 = int(off.get("x", "0"))
    if sppr.find(f"{A}custGeom") is None:
        return [(x0 / EMU, (x0 + int(ext.get("cx", "0"))) / EMU)]
    out: list[list[int]] = []
    (path,) = sppr.iter(f"{A}path")
    assert int(path.get("w", "0")) == int(ext.get("cx", "0"))  # one path unit is one EMU
    for step in path:
        if step.tag == f"{A}moveTo":
            out.append([])
        out[-1] += [int(pt.get("x", "0")) for pt in step.iter(f"{A}pt")]
    return [((x0 + min(xs)) / EMU, (x0 + max(xs)) / EMU) for xs in out]


def from_pptx(slide: ET.Element) -> Painted:
    shapes, legend = [], []
    for sp in slide.iter(f"{P}sp"):
        cnv, sppr = sp.find(f".//{P}cNvPr"), sp.find(f"{P}spPr")
        assert cnv is not None and sppr is not None
        name = cnv.get("name", "")
        if name.startswith("Legend text: "):
            legend.append("".join(t.text or "" for t in sp.iter(f"{A}t")))
        shown = any(sppr.find(f"{at}{A}solidFill") is not None for at in ("", f"{A}ln/"))
        shapes.append((name, _pptx_runs(sppr), shown))
    return _collect(shapes, legend)


# ── the PDF ───────────────────────────────────────────────────────────────────────────────────

_N = r"(-?[\d.]+)"


def _subpaths(ops: str) -> list[Run]:
    """The x extent of each subpath of one ``q … Q``, cut to its clip rectangle."""
    clip = re.search(rf"{_N} {_N} {_N} {_N} re W n", ops)
    body = ops[clip.end() :] if clip else ops
    out: list[list[float]] = []
    for m in re.finditer(rf"((?:-?[\d.]+ )+)([mlc])\b|{_N} {_N} {_N} {_N} re", body):
        if m.group(3) is not None:
            out.append([float(m.group(3)), float(m.group(3)) + float(m.group(5))])
            continue
        if m.group(2) == "m":
            out.append([])
        out[-1] += [float(v) for v in m.group(1).split()][-2::-2]
    lo, hi = (-1e9, 1e9)
    if clip:
        lo, hi = float(clip.group(1)), float(clip.group(1)) + float(clip.group(3))
    return [(max(lo, min(xs)), min(hi, max(xs))) for xs in out]


def from_pdf(page: Sequence[tuple[str, str]]) -> Painted:
    """One page's named blocks (:func:`pages`)."""
    shapes, legend = [], []
    for name, ops in page:
        if name.startswith("Legend text: "):
            legend.append(name.removeprefix("Legend text: "))
        elif name.startswith((*_PARTS, "Legend: work stopped")):
            runs = [run for line in ops.split("\n") for run in _subpaths(line)]
            shapes.append((name, runs, bool(runs)))
    return _collect(shapes, legend)


def pages(data: bytes) -> list[list[tuple[str, str]]]:
    """A PDF's named blocks by page: each page begins with the top marking strip."""
    out: list[list[tuple[str, str]]] = []
    for name, ops in _blocks(data):
        if name == "CUI marking (top)":
            out.append([])
        out[-1].append((name, ops))
    return out
