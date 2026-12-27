"""The CHOSEN timeline rows (LODESTAR 2.10), judged from a SECOND calendar — tests only.

Written from the lead's rulings (R-A195-1 to -15, -27 and -34), never from
``reports/onepager_tiers.py``: this module imports nothing of the product but the committed advance
tables, and it finds every period by WALKING, one day at a time, from a day it knows. It never
divides, never asks what period a day "should" be in, and never sees the product's arithmetic.

* :func:`walk` — what each day of a span belongs to: its year (calendar, or fiscal from October 1,
  named for the year it ends in), half year, quarter, month, week (from Sunday) and day.
* :func:`periods` — a unit's periods that touch ``[t0, t1)``, each with the days it shows and
  whether it is whole.
* :func:`names` — everything a period may truly be called, by form.
* :func:`tier_faults` — a slide's ``tiers`` against all of it (:data:`TIER_FAULT_KINDS`); read by
  ``page_space_oracle.judge`` with the boxes a painter really drew.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from functools import cache, lru_cache
from itertools import groupby, pairwise
from typing import Any

from schedule_forensics.reports import onepager_metrics as om

DAY = dt.timedelta(days=1)
ORDER = ("years", "halves", "quarters", "months", "weeks", "days")
MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")

#: What a chosen timeline row is held to.
TIER_FAULT_KINDS: tuple[str, ...] = (
    "tier_row",  # a row not at its place in the strip, not in its size, or out of order
    "tier_edge",  # a band whose edges are not the first days of its period and of the next
    "tier_name",  # a band not called what the second calendar calls it, or a row with no name
    "tier_label",  # a label past its band, or not where its unit's labels stand
    "tier_touch",  # two labels of one row closer than a point
    "tier_line",  # a stroke away from a band's edge, or through the letters of a label
)
#: The strip (R-A195-1): each row's top and bottom, by how many rows are drawn.
PLACES: Mapping[int, tuple[tuple[float, float], ...]] = {
    1: ((60.0, 72.0),),
    2: ((48.0, 60.0), (60.0, 72.0)),
    3: ((48.0, 56.0), (56.0, 64.0), (64.0, 72.0)),
}
#: ... and the sizes a row may have: ``(page size, letter-spacing, export size, bold)``.
_YEAR = (7.0, 0.8, 8.0, True)
_LOW2 = ((6.5, 0.0, 6.5, False), (5.5, 0.0, 5.5, False))
_LOW3 = ((6.0, 0.0, 6.0, False), (5.5, 0.0, 5.5, False))
_TOP3 = (6.0, 0.0, 6.0, True)
SIZES: Mapping[int, tuple[tuple[tuple[float, float, float, bool], ...], ...]] = {
    1: ((_YEAR, _TOP3),),
    2: ((_YEAR, _TOP3), _LOW2),
    3: ((_TOP3,), _LOW3, _LOW3),
}
#: Air either side of a label in its band; how far the first day's label may reach left of the
#: chart (the gap between the swimlane names and the chart).
AIR, LEFT_GAP = 1.0, 4.0
#: A band as wide as its label and the air, to the last digit, holds it.
SAME = 1e-6
#: The strip's foot: under it a stroke is behind the swimlanes and the same rules do not apply.
STRIP_FOOT = 72.0
TOL = 0.011


# ── the second calendar ───────────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class Day:
    """What one day belongs to, each a key that changes exactly where the unit's period does."""

    years: int
    halves: tuple[int, int]
    quarters: tuple[int, int]
    months: tuple[int, int]
    weeks: dt.date | None
    days: dt.date


def _days(t0: dt.date, t1: dt.date, fiscal: bool) -> Iterator[Day]:
    """Every day of ``[t0, t1)``, counted up from a year's first day before ``t0``."""
    if t0.year < 3:  # nothing to count up from before the calendar's own first day
        d = dt.date(1, 1, 1)
        year, month_of_year, sunday = 1, 3 if fiscal else 0, None
    else:
        d = dt.date(t0.year - 2, 10 if fiscal else 1, 1)
        year, month_of_year, sunday = d.year + (1 if fiscal else 0), 0, None
    first = True
    while d < t1:
        if d.day == 1 and not first:
            month_of_year += 1
            if month_of_year == 12:
                month_of_year, year = 0, year + 1
        if d.isoweekday() == 7:
            sunday = d
        if d >= t0:
            half = 1 if month_of_year < 6 else 2
            quarter = (1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4)[month_of_year]
            yield Day(year, (year, half), (year, quarter), (d.year, d.month), sunday, d)
        first = False
        d += DAY


@lru_cache(maxsize=32)  # a few slides at a time: a whole population of them slows every pass
def walk(t0: dt.date, t1: dt.date, fiscal: bool) -> tuple[Day, ...]:
    return tuple(_days(t0, t1, fiscal))


@dataclass(frozen=True)
class Period:
    """One period of a unit as far as ``[t0, t1)`` shows it: its first shown day, the day after
    its last, its key, and whether its true first day and its true last day are shown."""

    first: dt.date
    after: dt.date
    key: Any
    opens: bool
    closes: bool

    @property
    def whole(self) -> bool:
        return self.opens and self.closes


def periods(t0: dt.date, t1: dt.date, unit: str, fiscal: bool) -> list[Period]:
    """``unit``'s periods that touch ``[t0, t1)``: runs of days with one key, in order. The day
    before and the day after the span say whether its first and last period are whole."""
    shown = walk(t0, t1, fiscal)
    runs = [(k, list(g)) for k, g in groupby(shown, key=lambda d: getattr(d, unit))]
    before = None if t0 == dt.date.min else next(iter(walk(t0 - DAY, t0, fiscal)))
    beyond = next(iter(walk(t1, t1 + DAY, fiscal)))
    out = []
    for n, (key, days) in enumerate(runs):
        if before is None:  # January 1 of year 1: a fiscal year or half year began before it
            opens = n > 0 or not (fiscal and unit in ("years", "halves"))
        else:
            opens = n > 0 or getattr(before, unit) != key
        if unit == "weeks" and key is None:
            opens = False
        closes = n < len(runs) - 1 or getattr(beyond, unit) != key
        out.append(Period(days[0].days, days[-1].days + DAY, key, opens, closes))
    return out


# ── what a period may be called ───────────────────────────────────────────────────────────────


def _two_digits(shown: Sequence[Day]) -> bool:
    """Two digits name a year only when every year on the slide is 2000 to 2068."""
    ends = (shown[0], shown[-1])
    return all(2000 <= y <= 2068 for d in ends for y in (d.years, d.days.year))


def names(
    p: Period, unit: str, fiscal: bool, *, top: bool, months: bool, two: bool
) -> dict[str, str]:
    """``{form: the one true name of the period}`` as a row writes it. ``top``: the row that
    carries the year itself; ``months``: a Months row stands above; ``two``: two-digit years."""

    def year(y: int, short: bool, fy: bool) -> str:
        if short and two:
            return ("FY" if fy else "'") + str(y)[-2:]
        return ("FY" if fy else "") + str(y).rjust(4, "0")

    if unit == "years":
        out = {"long": year(p.key, False, fiscal), "short": year(p.key, True, fiscal)}
        return out if two else {"long": out["long"]}
    if unit in ("halves", "quarters"):
        y, n = p.key
        long = {1: "1st Half", 2: "2nd Half"}[n] if unit == "halves" else f"Qtr {n}"
        short = ("H" if unit == "halves" else "Q") + str(n)
        if top:
            return {
                "long": f"{long} {year(y, False, fiscal)}",
                "short": f"{short} {year(y, True, fiscal)}",
            }
        return {"long": long, "short": short}
    if unit == "months":
        y, m = p.key
        word = MONTHS[m - 1]
        if top:
            return {
                "long": f"{word} {year(y, False, False)}",
                "short": f"{word[:3]} {year(y, True, False)}",
            }
        return {"long": word, "short": word[:3], "letter": word[:1]}
    d = p.first
    numbers = f"{d.month}/{d.day}"
    dated = f"{numbers}/{year(d.year, True, False).lstrip(chr(39))}"
    if unit == "weeks":
        word = f"{MONTHS[d.month - 1][:3]} {d.day}"
        if top:
            return {"long": f"{word}, {year(d.year, True, False)}", "short": dated}
        return {"long": word, "short": numbers}
    plain = dated if top else str(d.day) if months else numbers
    return {"long": f"{WEEKDAYS[d.weekday()]} {plain}", "short": plain}


@cache
def widest(text: str, size: tuple[float, float, float, bool]) -> float:
    """A label's width in the widest face a painter sets it in: 0.6 em a character plus its
    tracking on the page (one width in every weight), Helvetica in the exports."""
    pt, track, export, bold = size
    face = om.HELVETICA_BOLD if bold else om.HELVETICA
    return max(len(text) * (0.6 * pt + track), om.text_width(text, export, face))


# ── reading a layout's rows ───────────────────────────────────────────────────────────────────


def _get(obj: Any, name: str) -> Any:
    return obj.get(name) if isinstance(obj, Mapping) else getattr(obj, name, None)


@dataclass(frozen=True)
class Label:
    """One label as the layout places it. ``owner`` is what a painter's box answers to."""

    owner: str
    text: str
    x: float
    base: float
    pt: float
    track: float
    export_pt: float
    bold: bool
    anchor: str
    width: float


def labels(layout: Any) -> list[Label]:
    """Every label of the chosen rows, top row first, each row left to right: the order every
    painter draws them in."""
    out = []
    for i, t in enumerate(_get(layout, "tiers") or ()):
        for j, b in enumerate(_get(t, "bands")):
            if _get(b, "label_x") is not None:
                out.append(
                    Label(
                        f"tier:{i}:{j}",
                        str(_get(b, "label")),
                        float(_get(b, "label_x")),
                        float(_get(t, "base")),
                        float(_get(t, "pt")),
                        float(_get(t, "track")),
                        float(_get(t, "export_pt")),
                        bool(_get(t, "bold")),
                        str(_get(t, "anchor")),
                        float(_get(b, "label_w")),
                    )
                )
    return out


#: A painted text: ``(x0, y0, x1, y1)``.
Rect = tuple[float, float, float, float]


def tier_faults(layout: Any, painted: Mapping[str, Rect]) -> list[tuple[str, str, str]]:
    """``(kind, where, what)`` of everything wrong with ``layout``'s chosen rows. ``painted`` is
    each label's ink box by :attr:`Label.owner` — the model's, or what a painter really drew."""
    tiers = list(_get(layout, "tiers") or ())
    if not tiers:
        return []
    out: list[tuple[str, str, str]] = []

    def fault(kind: str, where: str, what: str) -> None:
        out.append((kind, where, what))

    t0, t1 = (dt.date.fromisoformat(str(_get(layout, k))) for k in ("t0", "t1"))
    x0, x1 = float(_get(layout, "x0")), float(_get(layout, "x1"))
    foot = float(_get(layout, "lanes_y1"))
    units = [str(_get(t, "unit")) for t in tiers]
    where_of = [f"row {i + 1} ({u})" for i, u in enumerate(units)]
    if len(tiers) > 3 or units != sorted(set(units), key=ORDER.index):
        fault("tier_row", "rows", f"{units} are not one to three units, longest first")
        return out
    first_words = [str(_get(b, "label") or "") for b in _get(tiers[0], "bands")]
    today = _get(layout, "today_x")
    fiscal = any("FY" in w for w in first_words)
    span = (t1 - t0).days
    shown = walk(t0, t1, fiscal)
    two = _two_digits(shown)

    def x(d: dt.date) -> float:
        return x0 + (d - t0).days / span * (x1 - x0)

    if (
        abs(float(_get(layout, "year_y0")) - PLACES[len(tiers)][0][0]) > TOL
        or abs(float(_get(layout, "year_y1")) - PLACES[len(tiers)][-1][0]) > TOL
    ):
        fault("tier_row", "strip", "year_y0 / year_y1 are not the first and the last row's tops")

    named_tops: list[tuple[float, float]] = []
    rows_seen: list[list[Period]] = []
    for i, t in enumerate(tiers):
        where, unit, top = where_of[i], units[i], i == 0
        y0, y1 = float(_get(t, "y0")), float(_get(t, "y1"))
        if abs(y0 - PLACES[len(tiers)][i][0]) > TOL or abs(y1 - PLACES[len(tiers)][i][1]) > TOL:
            fault("tier_row", where, f"stands at {y0:g} to {y1:g}")
        size = (
            float(_get(t, "pt")),
            float(_get(t, "track")),
            float(_get(t, "export_pt")),
            bool(_get(t, "bold")),
        )
        if size not in SIZES[len(tiers)][i]:
            fault("tier_row", where, f"is set {size}")
        if abs(float(_get(t, "base")) - (y0 + y1) / 2 - 0.35 * size[0]) > TOL:
            fault("tier_row", where, f"baseline {_get(t, 'base')} is not its centre's")
        if str(_get(t, "anchor")) != ("start" if unit == "weeks" else "middle"):
            fault("tier_row", where, f"anchor {_get(t, 'anchor')!r}")
        rule = _get(t, "rule")
        want_rule = None if top else (x0, x1, y0)
        if (rule is None) != (want_rule is None) or (
            rule is not None and max(abs(a - b) for a, b in zip(rule, want_rule, strict=True)) > TOL
        ):
            fault("tier_line", where, f"hairline {rule}, not {want_rule}")

        # the bands: the second calendar's own periods, edge for edge
        bands = list(_get(t, "bands"))
        want = periods(t0, t1, unit, fiscal)
        rows_seen.append(want)
        if len(bands) != len(want):
            fault("tier_edge", where, f"{len(bands)} bands, the calendar has {len(want)}")
            continue
        for b, p in zip(bands, want, strict=True):
            got = float(_get(b, "x0")), float(_get(b, "x1"))
            if abs(got[0] - x(p.first)) > TOL or abs(got[1] - x(p.after)) > TOL:
                fault(
                    "tier_edge",
                    where,
                    f"band {got[0]:.2f}..{got[1]:.2f} is not {p.first} to {p.after}"
                    f" ({x(p.first):.2f}..{x(p.after):.2f})",
                )
        if [int(_get(b, "shade")) for b in bands] != [n % 2 for n in range(len(bands))]:
            fault("tier_row", where, "its bands do not alternate")

        # the names: ONE form over the whole row, each band's own true name in it
        months = "months" in units[:i]
        written = [
            (b, p) for b, p in zip(bands, want, strict=True) if _get(b, "label_x") is not None
        ]
        if any(_get(b, "label") for b in bands if _get(b, "label_x") is None):
            fault("tier_name", where, "a band has words and no place for them")
        if not written:
            fault("tier_name", where, "the row is drawn and says nothing")
        if top:
            line = None if today is None else float(today)
            written, wrong_bare = _yearless(bands, want, written, t, unit, fiscal, two, line)
            for what in wrong_bare:
                fault("tier_name", where, what)
        said = [names(p, unit, fiscal, top=top, months=months, two=two) for _b, p in written]
        forms = [
            f
            for f in ("long", "short", "letter")
            if all(n.get(f) == _get(b, "label") for (b, _p), n in zip(written, said, strict=True))
        ]
        if written and str(_get(t, "form")) not in forms:
            wrong = next(
                (
                    f"{_get(b, 'label')!r} over {p.first} to {p.after}"
                    for (b, p), n in zip(written, said, strict=True)
                    if n.get(str(_get(t, "form"))) != _get(b, "label")
                ),
                "",
            )
            fault("tier_name", where, f"{wrong} is not its {_get(t, 'form')!r} name")
        shown = [(b, p) for b, p in zip(bands, want, strict=True) if _get(b, "label_x") is not None]
        for b, p in shown:
            mid = (float(_get(b, "x0")) + float(_get(b, "x1"))) / 2
            under = any(a - TOL <= mid <= c + TOL for a, c in named_tops)
            if unit in ("halves", "quarters") and not top and not under:
                fault("tier_name", where, f"a bare {_get(b, 'label')!r} under no named year")
            if unit == "weeks" and not p.opens:
                fault("tier_name", where, f"{_get(b, 'label')!r}: its Sunday is not on the slide")
        if top:
            named_tops = [(float(_get(b, "x0")), float(_get(b, "x1"))) for b, _p in shown]

        # the labels as painted: inside their own bands, where their unit's labels stand
        last: tuple[float, str] | None = None
        for j, b in enumerate(bands):
            if _get(b, "label_x") is None:
                continue
            box = painted.get(f"tier:{i}:{j}")
            text, at = str(_get(b, "label")), float(_get(b, "label_x"))
            if box is None:
                continue  # the painter's own reader names a label it never drew
            bx0, bx1 = float(_get(b, "x0")), float(_get(b, "x1"))
            if unit == "days":
                off = abs((box[0] + box[2]) / 2 - bx0)
                if off > 0.5 or box[0] < x0 - LEFT_GAP - TOL:
                    fault("tier_label", where, f"{text!r} is not on its own day's line")
                if box[2] - box[0] > bx1 - bx0 - 2 * AIR + 0.05:
                    fault("tier_label", where, f"{text!r} is wider than its day")
            elif box[0] < bx0 + AIR - 0.05 or box[2] > bx1 - AIR + 0.05:
                fault("tier_label", where, f"{text!r} {box[0]:.2f}..{box[2]:.2f} leaves its band")
            elif unit == "weeks" and abs(at - bx0 - AIR) > TOL:
                fault("tier_label", where, f"{text!r} does not begin at its Sunday")
            elif not top and unit != "weeks" and abs(at - (bx0 + bx1) / 2) > TOL:
                fault("tier_label", where, f"{text!r} is not in the middle of its band")
            if box[1] < y0 - 0.05 or box[3] > y1 + 0.05:
                fault("tier_label", where, f"{text!r} leaves its row")
            if float(_get(b, "label_w")) + TOL < widest(text, size):
                fault("tier_label", where, f"{text!r} is given less than its widest face takes")
            if last is not None and box[0] - last[0] < 1.0 - 0.05:
                fault(
                    "tier_touch",
                    where,
                    f"{last[1]!r} and {text!r} are {box[0] - last[0]:.2f} apart",
                )
            last = box[2], text

    # the strokes: at the bands' own edges, down as far as the unit goes, never through a letter
    placed = labels(layout)
    for i, t in enumerate(tiers):
        if i >= len(rows_seen):
            break
        where = where_of[i]
        edges = [x(p.first) for p in rows_seen[i]] + ([x1] if i == 0 else [])
        style = "solid" if i == 0 else "dotted" if i == len(tiers) - 1 else "header"
        if str(_get(t, "style")) != style:
            fault("tier_line", where, f"style {_get(t, 'style')!r}, not {style!r}")
        strokes = [(float(a), float(b), float(c)) for a, b, c in _get(t, "lines")]
        y0, y1 = float(_get(t, "y0")), float(_get(t, "y1"))
        end = y1 if style == "header" else foot
        for at in edges:
            mine = sorted((b, c) for a, b, c in strokes if abs(a - at) < TOL)
            if any(q[0] < p[1] - TOL for p, q in pairwise(mine)):
                fault("tier_line", where, f"two strokes over each other at {at:.2f}")
            # what is not stroked, from the row's own top to where its strokes end, is the height
            # of a row whose label stands across the edge, and nothing else
            y, holes = y0, []
            for b, c in [*mine, (end, end)]:
                if b - y > TOL:
                    holes.append((y, b))
                y = max(y, c)
            if y > end + TOL:
                fault("tier_line", where, f"the stroke at {at:.2f} runs on to {y:.2f}, not {end:g}")
            crossed = [
                (float(_get(tiers[k], "y0")), float(_get(tiers[k], "y1")))
                for k in range(i, len(tiers))
                if any(
                    lb.x - lb.width * (0.5 if lb.anchor == "middle" else 0.0) - 0.6
                    < at
                    < lb.x + lb.width * (0.5 if lb.anchor == "middle" else 1.0) + 0.6
                    for lb in placed
                    if lb.owner.startswith(f"tier:{k}:")
                )
            ]
            for a, b in holes:
                left = b - a - sum(max(0.0, min(b, d) - max(a, c)) for c, d in crossed)
                if left > TOL:
                    fault("tier_line", where, f"no stroke at {at:.2f} from {a:.2f} to {b:.2f}")
        for at, b, c in strokes:
            if min(abs(at - e) for e in edges) > TOL:
                fault("tier_line", where, f"a stroke at {at:.2f} is on no band's edge")
            if b < y0 - TOL or c <= b:
                fault("tier_line", where, f"a stroke at {at:.2f} runs {b:.2f} to {c:.2f}")
            for owner, box in painted.items():
                if box[0] < at < box[2] and b < box[3] - 0.05 and c > box[1] + 0.05:
                    fault("tier_line", where, f"a stroke at {at:.2f} runs through {owner}")
        rule = _get(t, "rule")
        if rule is not None:
            for owner, box in painted.items():
                if box[1] + 0.05 < float(rule[2]) < box[3] - 0.05:
                    fault("tier_line", where, f"its hairline runs through {owner}")
    return out


def _cut(p: Period, unit: str) -> bool:
    """R-A195-34: whether the slide's edge cuts ``p``, a half year, a quarter or a month. (Years
    keep their own rule; a week is named by its Sunday, a day is never cut.)"""
    return unit in ("halves", "quarters", "months") and not p.whole


def _beside(
    unit: str, a: float, b: float, w: float, mark: float | None
) -> tuple[float | None, bool]:
    """``(where a top row's label w wide stands in its band a to b, whether the data-date marker
    is why it stands nowhere)``. A band too narrow for it is not asked."""
    at = {"weeks": a + AIR, "days": a}.get(unit, (a + b) / 2)
    if mark is None:
        return at, False
    start = at if unit == "weeks" else at - w / 2
    if not start - MARKER_AIR < mark < start + w + MARKER_AIR:
        return at, False
    aside = [mark - MARKER_AIR - w / 2, mark + MARKER_AIR + w / 2]
    aside = [c for c in aside if a + AIR <= c - w / 2 and c + w / 2 <= b - AIR]
    if unit in ("weeks", "days") or not aside:
        return None, True
    return min(aside, key=lambda c: abs(c - at)), False


def _yearless(
    bands: Sequence[Any],
    want: Sequence[Period],
    written: list[tuple[Any, Period]],
    tier: Any,
    unit: str,
    fiscal: bool,
    two: bool,
    mark: float | None,
) -> tuple[list[tuple[Any, Period]], list[str]]:
    """R-A195-27 and -34: ``(the top row's written bands without those that say no year, what is
    wrong with those)``. A band may leave its year out only where the marker, or the slide's edge
    that cuts its period, truly leaves no room for the name with it, only beside a band that says
    its year, only in its own true name, and never a year."""
    form = str(_get(tier, "form"))
    size = tuple(_get(tier, k) for k in ("pt", "track", "export_pt", "bold"))
    full = [names(p, unit, fiscal, top=True, months=False, two=two).get(form) for p in want]
    kept, wrong = [], []
    says = [_get(b, "label_x") is not None and _get(b, "label") == f
            for b, f in zip(bands, full, strict=True)]  # fmt: skip
    for n, (b, p) in enumerate(zip(bands, want, strict=True)):
        if _get(b, "label_x") is None:
            continue
        short = names(p, unit, fiscal, top=False, months=False, two=two)
        text = str(_get(b, "label"))
        if says[n] or unit == "years" or text not in short.values():
            kept.append((b, p))
            continue
        a, c = float(_get(b, "x0")), float(_get(b, "x1"))
        w = widest(str(full[n]), size)  # type: ignore[arg-type]
        at, _taken = _beside(unit, a, c, w, mark)
        if at is not None and not (_cut(p, unit) and c - a < w + 2 * AIR - SAME):
            wrong.append(f"{text!r} says no year, and {full[n]!r} has room")
        if not any(says[max(0, n - 1) : n + 2]):
            wrong.append(f"{text!r} says no year, and no band beside it says one")
    return kept, wrong


# ── what a choice must give: worked out from the rulings, every form and size tried ───────────


@dataclass(frozen=True)
class Expected:
    """One row a choice must draw: its form, its type, and each label with its place, in order
    (``None``: that band says nothing). ``taken``: how many bands had room for a name and lost it
    to the data-date marker. ``edge``: the first day's name would stand over the swimlane names.
    ``cut``: how many bands of a top row the slide's edge cuts too short for its name and leaves
    blank. ``alone``: one of those has room for a name without its year, but no band beside it says
    one."""

    unit: str
    form: str
    size: tuple[float, float, float, bool]
    labels: tuple[tuple[str, float] | None, ...]
    taken: int = 0
    edge: bool = False
    cut: int = 0
    alone: bool = False


#: Each unit's forms, longest first.
FORMS: Mapping[str, tuple[str, ...]] = {u: ("long", "short") for u in ORDER} | {
    "months": ("long", "short", "letter")
}
#: What a top-row label keeps clear of the data-date line: its marker's half width and 2 pt.
MARKER_AIR = 5.0


def expected(
    layout: Any, choice: Sequence[tuple[str, str]], fiscal: bool
) -> tuple[list[Expected], list[str]]:
    """``(the rows, the units left out)`` for ``choice`` on ``layout``'s axis. The finest row that
    cannot be written goes first and the rest are set again; a row takes the first form, and in it
    the first size, in which every whole band has room and some label shows. Where the data-date
    marker costs that one a label, the next shorter form of that size that it costs none; and where
    there is none, the first with the lost name written without its year (R-A195-27). A period of
    the top row that the slide's edge cuts too short for its name is written so too (R-A195-34)."""
    rows, left = list(choice), []
    while rows:
        got: list[Expected] = []
        failed = []
        for i, (unit, form) in enumerate(rows):
            row = _expected_row(layout, unit, form, fiscal, got, SIZES[len(rows)][i])
            if row is None:
                failed.append(unit)
            else:
                got.append(row)
        if not failed:
            return got, left
        left = [failed[-1], *left]
        rows = [r for r in rows if r[0] != failed[-1]]
    return [], left


def _expected_row(
    layout: Any,
    unit: str,
    form: str,
    fiscal: bool,
    above: list[Expected],
    sizes: Sequence[tuple[float, float, float, bool]],
) -> Expected | None:
    t0, t1 = (dt.date.fromisoformat(str(_get(layout, k))) for k in ("t0", "t1"))
    x0, x1 = float(_get(layout, "x0")), float(_get(layout, "x1"))
    today = _get(layout, "today_x")
    top, months = not above, any(r.unit == "months" for r in above)
    mark = float(today) if top and today is not None else None
    days, two = (t1 - t0).days, _two_digits(walk(t0, t1, fiscal))

    def x(d: dt.date) -> float:
        return x0 + (d - t0).days / days * (x1 - x0)

    parents: list[Period] = []
    if above:
        over = periods(t0, t1, above[0].unit, fiscal)
        parents = [p for p, lb in zip(over, above[0].labels, strict=True) if lb is not None]
    mine = periods(t0, t1, unit, fiscal)
    said = [names(p, unit, fiscal, top=top, months=months, two=two) for p in mine]
    order = [f for f in FORMS[unit] if f in said[0]]
    forms = order[order.index(form) :] if form in order else order[-1:]
    held: Expected | None = None
    for f, size in [(f, size) for f in forms for size in sizes]:
        if held is not None and size != held.size:
            continue  # the marker's cost is mended by a shorter form, never by smaller type
        labels: list[tuple[str, float] | None] = []
        room, lost, edge, cuts = True, [], False, []
        for n, (p, called) in enumerate(zip(mine, said, strict=True)):
            a, b = x(p.first), x(p.after)
            w = widest(called[f], size)
            fits = b - a >= w + 2 * AIR - SAME
            room = room and (fits or not p.whole)
            cuts += [n] if top and _cut(p, unit) and not fits else []
            cut = unit == "weeks" and not p.opens
            far = unit == "days" and a - w / 2 < x0 - LEFT_GAP
            edge = edge or (far and fits)
            bare = (
                unit in ("halves", "quarters")
                and not top
                and not any(q.first <= p.first and p.after <= q.after for q in parents)
            )
            at: float | None = None
            if fits and not cut and not far and not bare:
                at, taken = _beside(unit, a, b, w, mark)
                lost += [n] if taken else []
            labels.append(None if at is None else (called[f], at))
        if not room or not any(labels):
            continue
        row = Expected(unit, f, size, tuple(labels), 0, edge)
        named, by_line = _mended(row, [*lost, *cuts], mine, unit, fiscal, two, x, mark)
        taken = [n for n in {*lost, *by_line} if named[n] is None]
        cut = [n for n in cuts if named[n] is None and n not in taken]
        alone = any(
            x(mine[n].after) - x(mine[n].first) >= widest(plain, size) + 2 * AIR - SAME
            for n in cut
            for g, plain in names(mine[n], unit, fiscal, top=False, months=False, two=two).items()
            if FORMS[unit].index(g) >= FORMS[unit].index(f)
        )
        row = replace(row, labels=named, taken=len(taken), cut=len(cut), alone=alone)
        if not lost:
            return row
        held = held or row
    return held


def _mended(
    row: Expected,
    lost: Sequence[int],
    mine: Sequence[Period],
    unit: str,
    fiscal: bool,
    two: bool,
    x: Callable[[dt.date], float],
    mark: float | None,
) -> tuple[tuple[tuple[str, float] | None, ...], list[int]]:
    """R-A195-27: ``(row's labels, each lost one named without its year in the first form (the
    row's own, then each shorter one) that has room beside the marker, where a band next to it
    says its year; the bands with room for such a name but for the marker)``. A year has no such
    name."""
    out, by_line = list(row.labels), []
    for n in lost if unit != "years" else ():
        beside = [m for m in (n - 1, n + 1) if 0 <= m < len(mine) and row.labels[m] is not None]
        plain = names(mine[n], unit, fiscal, top=False, months=False, two=two)
        for f in FORMS[unit][FORMS[unit].index(row.form) :] if beside else ():
            a, b, w = x(mine[n].first), x(mine[n].after), widest(plain[f], row.size)
            if b - a < w + 2 * AIR - SAME:
                continue
            at, _taken = _beside(unit, a, b, w, mark)
            if at is not None:
                out[n] = (plain[f], at)
                break
            by_line.append(n)
    return tuple(out), by_line


def unlike(layout: Any, choice: Sequence[tuple[str, str]], fiscal: bool) -> list[str]:
    """Where ``layout``'s ``tiers`` are not what ``choice`` must give: ``[]`` is the pass."""
    want, _left = expected(layout, choice, fiscal)
    got = list(_get(layout, "tiers") or ())
    units = [str(_get(t, "unit")) for t in got]
    if units != [w.unit for w in want]:
        return [f"the rows are {units}, the rulings give {[w.unit for w in want]}"]
    out = []
    for t, w in zip(got, want, strict=True):
        size = tuple(_get(t, k) for k in ("pt", "track", "export_pt", "bold"))
        if (str(_get(t, "form")), size) != (w.form, w.size):
            out.append(f"{w.unit}: {_get(t, 'form')} at {size}, the rulings give {w.form} {w.size}")
            continue
        for b, lb in zip(_get(t, "bands"), w.labels, strict=True):
            at = _get(b, "label_x")
            if (at is None) != (lb is None) or (
                lb is not None and (_get(b, "label") != lb[0] or abs(float(at) - lb[1]) > TOL)
            ):
                out.append(f"{w.unit}: {_get(b, 'label')!r} at {at}, the rulings give {lb}")
                break
    return out
