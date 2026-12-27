"""Where a SPLIT task's bar is drawn, in points (LODESTAR 2.9, rulings R-A193-6 to 11, 17, 19).

MS Project records work that stops for a while and goes on later. The slide draws such a task as
the PIECES it was worked in, with a dotted line over each STOP. This module turns an item's
``pieces`` (dates: ``OnePagerItem.pieces``) and a slide's scale into x runs, once, for both slides;
:mod:`~schedule_forensics.reports.onepager` places the texts on them and no painter computes any.

Two steps, so that the legend (decided before the scale is known) and the bar are one decision:

* :func:`stretches`, in whole DAYS: the pieces and the stops between them that are in view, in
  order. A date stands at the start of its day, as every bar's end does. A stop with no width there
  (it begins and ends on one date) shows as one day: the work resumes one day later.
* :func:`split_x`, in points: the same stretches on the bar as drawn, whose two ends never move,
  with every short piece widened.

Pure functions of dates and numbers: no text, no file, nothing imported from the layout."""

from __future__ import annotations

import datetime as dt
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from functools import lru_cache
from itertools import pairwise

#: One run of x on the slide.
Run = tuple[float, float]
#: ``OnePagerItem.pieces``: ``(start, finish)`` dates, in order.
Pieces = tuple[tuple[dt.date, dt.date], ...]

#: The narrowest a piece is drawn: the floor every bar has (R-A193-17), so a one-day piece looks
#: like a one-day task on the same slide.
PIECE_MIN = 3.0
#: What a stop keeps when a piece beside it is widened: this, or half its true width if that is
#: more; a stop narrower than this gives nothing. So no stop ever closes.
STOP_KEPT = 1.0
#: The width of the mark where the finished part ends inside a piece.
MARK_W = 1.0
#: A dotted run a text cut shorter than this is not drawn: it would be a speck.
DOTS_MIN = 0.75


@dataclass(frozen=True)
class Stretch:
    """One piece (``worked``) or one stop of a split bar in view, in days (``date.toordinal``):
    from the start of day ``start`` to the start of day ``finish``, cut to the date window.
    ``ends`` is the date the piece itself ends on, uncut (a stop's: its ``finish``)."""

    worked: bool
    start: int
    finish: int
    ends: int


@lru_cache(maxsize=4096)
def stretches(pieces: Pieces, window: tuple[dt.date, dt.date] | None = None) -> tuple[Stretch, ...]:
    """The pieces and stops of a task that a slide shows, in order — ``()`` when it shows no stop:
    a task worked in one run, or a ``window`` that lies wholly inside one piece (or off the task).
    A slide draws one solid bar then, exactly as for any other task.

    A stop with no width begins and ends on one date. It is given that day: the work after it
    resumes one day later, and a piece that has no day left ends where it resumes. Where that
    would pass the task's finish, the work before the stop ends a day earlier instead. A task with
    fewer days than stops keeps its dates as they are (:func:`split_x` then shares the bar out)."""
    if len(pieces) < 2:
        return ()
    ends = [f.toordinal() for _s, f in pieces]
    runs = [[s.toordinal(), f.toordinal()] for s, f in pieces]
    first, last = runs[0][0], ends[-1]
    for before, at in pairwise(runs):
        at[0] = max(at[0], before[1] + 1)
        at[1] = max(at[1], at[0])
    limit = last
    for at in reversed(runs):
        at[1] = min(at[1], limit)
        at[0] = min(at[0], at[1])
        limit = at[0] - 1
    if runs[0][0] < first:
        runs = [[s.toordinal(), f.toordinal()] for s, f in pieces]
    else:
        runs[0][0] = first
    out: list[Stretch] = []
    for n, (a, b) in enumerate(runs):
        if n:
            out.append(Stretch(False, runs[n - 1][1], a, a))
        out.append(Stretch(True, a, b, ends[n]))
    if window is not None:
        lo, hi = window[0].toordinal(), window[1].toordinal() + 1
        # a piece is in view when a day of it is; a stop when any of its width is
        out = [
            Stretch(s.worked, max(s.start, lo), min(s.finish, hi), s.ends)
            for s in out
            if s.start < hi and (s.finish >= lo if s.worked else s.finish > lo)
        ]
    return tuple(out) if any(not s.worked for s in out) else ()


def opens_on_resumed_work(pieces: Pieces, window: tuple[dt.date, dt.date] | None) -> bool:
    """Whether the first day of ``window`` is the day a task's work resumed on after a stop: the
    stop is then out of view, and the bar begins at the window's edge with a piece of its own. The
    task's start date is not that piece's, so it may not stand at its head (R-A193-9)."""
    if window is None:
        return False
    first = window[0].toordinal()
    return any(s.worked and s.start == first for s in stretches(pieces)[1:])


def done_days(part: float, days: int) -> int:
    """The whole days of a bar ``days`` long that its finished ``part`` covers: half up, in exact
    decimal arithmetic on the part AS WRITTEN (``onepager.shade_shows`` says why)."""
    return int((Decimal(repr(part)) * days).to_integral_value(ROUND_HALF_UP))


def done_day(part: float, start: dt.date, finish: dt.date) -> int:
    """The day (``date.toordinal``) the finished ``part`` of a bar reaches."""
    if part >= 1.0:
        return finish.toordinal()
    return start.toordinal() + done_days(part, (finish - start).days)


def piece_done(piece: Stretch, done: int) -> float:
    """How much of a ``piece`` in view is finished, 0 to 1, when the task is done through day
    ``done``: all of one that ends on or before it, none of one that starts on or after it, and
    nothing at all of a stop."""
    if not piece.worked:
        return 0.0
    if piece.ends <= done or (piece.finish <= done and piece.start < done):
        return 1.0
    if done <= piece.start:
        return 0.0
    return (done - piece.start) / (piece.finish - piece.start)


@dataclass(frozen=True)
class Cell:
    """One stretch in points: ``true`` at its dates, ``drawn`` after the widening."""

    day: Stretch
    true: Run
    drawn: Run

    @property
    def worked(self) -> bool:
        return self.day.worked


@dataclass(frozen=True)
class SplitBar:
    """A split bar in view: its stretches side by side, from the bar's drawn left end to its
    drawn right end."""

    cells: tuple[Cell, ...]

    @property
    def pieces(self) -> list[Run]:
        """The pieces as drawn — none where a date window lies wholly inside a stop."""
        return [c.drawn for c in self.cells if c.worked]

    def shade(self, done: int) -> tuple[list[Run], Run | None]:
        """``(shaded, mark)`` for a task done through day ``done``: the finished run of each piece
        and, only where the work done ends strictly INSIDE a piece, the mark there — the last
        :data:`MARK_W` of the shading, never past the piece's own start."""
        shaded: list[Run] = []
        mark: Run | None = None
        for c in self.cells:
            share = piece_done(c.day, done)
            a, b = c.drawn
            if share >= 1.0:
                shaded.append((a, b))
            elif share > 0.0:
                x = a + share * (b - a)
                shaded.append((a, x))
                mark = (max(a, x - MARK_W), x)
        return shaded, mark

    def dots(self, texts: Iterable[Run], air: float) -> list[Run]:
        """The dotted runs, one a stop as drawn, broken with ``air`` either side under each of
        ``texts`` (x-extents on the bar's row) that stands in the stop."""
        out: list[Run] = []
        spans = sorted(texts)
        for c in self.cells:
            if c.worked:
                continue
            a, b = c.drawn
            on = [(t0 - air, t1 + air) for t0, t1 in spans if t0 < b and t1 > a]
            if not on:
                out.append((a, b))
                continue
            for t0, t1 in (*on, (b, b)):
                if t0 - a >= DOTS_MIN:
                    out.append((a, min(t0, b)))
                a = max(a, t1)
        return out


def split_x(
    pieces: Pieces,
    bar: Run,
    x_at: Callable[[dt.date], float],
    window: tuple[dt.date, dt.date] | None = None,
) -> SplitBar | None:
    """The bar ``bar`` (as drawn: a window's cut and the 3-pt floor included) in its pieces and
    stops — ``None`` when it shows no stop (:func:`stretches`): it is drawn solid.

    The bar's two ends are its own; every edge between them stands at its date (``x_at``)."""
    days = stretches(pieces, window)
    if not days:
        return None
    lo, hi = bar
    if any(not s.worked and s.finish <= s.start for s in days):  # fewer days than stops
        edges = [lo + (hi - lo) * n / len(days) for n in range(len(days) + 1)]
    else:
        inner = (x_at(dt.date.fromordinal(s.start)) for s in days[1:])
        edges = [lo, *(min(max(x, lo), hi) for x in inner), hi]
    true = list(pairwise(edges))
    drawn = _widened([s.worked for s in days], true)
    return SplitBar(tuple(Cell(s, t, d) for s, t, d in zip(days, true, drawn, strict=True)))


def _widened(worked: Sequence[bool], true: Sequence[Run]) -> list[Run]:
    """``true`` with every piece narrower than :data:`PIECE_MIN` widened to it, into the WIDER of
    the stops beside it (the one after it, of two alike). A stop gives only what it does not keep
    (:data:`STOP_KEPT`); two pieces that ask one stop for more than that share it as they ask."""
    out = [list(run) for run in true]
    width = [b - a for a, b in true]
    asks: dict[int, list[tuple[int, float]]] = {}
    for n, is_piece in enumerate(worked):
        if is_piece and width[n] < PIECE_MIN:
            beside = [m for m in (n + 1, n - 1) if 0 <= m < len(true)]
            if beside:
                asks.setdefault(max(beside, key=lambda m: width[m]), []).append(
                    (n, PIECE_MIN - width[n])
                )
    for stop, wanted in asks.items():
        free = max(0.0, width[stop] - max(STOP_KEPT, width[stop] / 2))
        share = min(1.0, free / sum(need for _n, need in wanted))
        for n, need in wanted:
            if n < stop:
                out[n][1] = out[stop][0] = out[n][1] + need * share
            else:
                out[n][0] = out[stop][1] = out[n][0] - need * share
    return [(a, b) for a, b in out]
