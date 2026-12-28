"""The % complete after a bar's name (LODESTAR 2.10), judged against the schedule FILE. Tests only.

THE TRUTH (:func:`tasks`) is read here from the raw XML, tag by tag, never through the program's
own reader: each task's name, percent, Milestone, Summary and dates. :func:`due` says what the
operator asked to see (R-A195-18): the file's own percent on every task and summary above 0 and
below 100, and on no milestone.

READ BACK, never the layout: :func:`from_pptx` reads the shapes of a PowerPoint slide,
:func:`from_pdf` the text a PDF page shows, :func:`from_page` the elements of LODESTAR's page
(:data:`PAGE`). Each gives one :class:`Reading` a bar: the lines of its label, its two dates as
written, and where the bar stands.

:func:`problems` names each way the two disagree; the first word is the rule:
``wrong`` ``missing`` ``extra`` a number · ``alone`` a number that starts a line, without its name ·
``unknown`` a label no task has with those dates, so a number on another's bar · ``absent`` a bar ·
``twice`` a bar · ``place`` a bar that does not stand at its dates · ``legend``."""

from __future__ import annotations

import datetime as dt
import math
import re
import xml.etree.ElementTree as ET
from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import accumulate
from typing import Any

NS = "{http://schemas.microsoft.com/project}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
EMU = 12700
#: The legend's words, typed from R-A195-20.
LEGEND = "The file's own % complete"
#: How far a bar's end may be from its date: the carriers' rounding, and a bar widened to be seen.
NEAR, FLOOR = 0.05, 3.0


# ── the truth ─────────────────────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class Task:
    """One task as the file writes it."""

    uid: str
    name: str
    percent: int
    milestone: bool
    summary: bool
    start: dt.date
    finish: dt.date


@dataclass(frozen=True)
class Due:
    """One bar the slide must have, and the number its name must carry (``""``: none)."""

    uid: str
    name: str
    number: str
    start: dt.date
    finish: dt.date
    milestone: bool = False


def tasks(xml: bytes) -> dict[str, Task]:
    """Every task of the file that has a name and both dates, by Unique ID."""
    out = {}
    for node in ET.fromstring(xml).iter(f"{NS}Task"):
        got = {
            k: node.findtext(NS + k) or ""
            for k in ("UID", "Name", "PercentComplete", "Milestone", "Summary", "Start", "Finish")
        }
        if got["Start"] and got["Finish"]:
            out[got["UID"]] = Task(
                got["UID"],
                got["Name"],
                int(got["PercentComplete"] or 0),
                got["Milestone"] == "1",
                got["Summary"] == "1",
                dt.date.fromisoformat(got["Start"][:10]),
                dt.date.fromisoformat(got["Finish"][:10]),
            )
    return out


def flagged(xml: bytes, field: str) -> set[str]:
    """The Unique IDs whose custom flag ``field`` (its FieldID) is Yes."""
    return {
        node.findtext(f"{NS}UID") or ""
        for node in ET.fromstring(xml).iter(f"{NS}Task")
        for ext in node.iter(f"{NS}ExtendedAttribute")
        if ext.findtext(f"{NS}FieldID") == field and ext.findtext(f"{NS}Value") == "1"
    }


def active(xml: bytes) -> set[str]:
    """The Unique IDs of the tasks that are not made inactive."""
    return {
        node.findtext(f"{NS}UID") or ""
        for node in ET.fromstring(xml).iter(f"{NS}Task")
        if node.findtext(f"{NS}Active") != "0"
    }


def black(xml: bytes) -> dict[str, tuple[int, int] | None]:
    """The dark part each SUMMARY of the file must have (3.1.0, ADR-0598), by Unique ID, as
    ``(days done, days of the bar)``; ``None``: none. From the XML alone, and by the file's
    OutlineNumber (the program goes by OutlineLevel): a finished summary is dark whole; one in
    progress to the file's status date, or to the first day work under it is left undone; one
    whose file does not say has no dark part."""
    root = ET.fromstring(xml)
    said = [{f.tag[len(NS) :]: f.text or "" for f in node} for node in root.iter(f"{NS}Task")]
    status = root.findtext(f"{NS}StatusDate")
    out: dict[str, tuple[int, int] | None] = {}
    for one in said:
        if one.get("Summary") != "1" or not one.get("Start") or not one.get("Finish"):
            continue
        start, finish = (dt.datetime.fromisoformat(one[k]) for k in ("Start", "Finish"))
        days, percent = (finish.date() - start.date()).days, int(one.get("PercentComplete") or 0)
        out[one["UID"]] = None
        if percent == 100 and one.get("Milestone") != "1":
            out[one["UID"]] = (max(days, 1), max(days, 1))
        if not 0 < percent < 100 or one.get("Milestone") == "1" or not status:
            continue
        number = one["OutlineNumber"]
        under = [
            t
            for t in said
            if (number == "0" or t.get("OutlineNumber", "").startswith(f"{number}."))
            and t is not one
            and t.get("Summary") != "1"
            and t.get("Active") != "0"
        ]
        undone = [t for t in under if int(t.get("PercentComplete") or 0) < 100]
        since = [
            (t.get("Resume") or t.get("Stop"))
            if int(t.get("PercentComplete") or 0)
            else t.get("Start")
            for t in undone
        ]
        if not under or not all(since):
            continue
        end = min(dt.datetime.fromisoformat(d) for d in [status, *since] if d)
        if end > start and finish > start:
            k = _days(end - start, finish - start, days)
            out[one["UID"]] = (min(k, days), days) if k else None
    return out


def _days(done: dt.timedelta, whole: dt.timedelta, days: int) -> int:
    """``done`` of ``whole`` in whole days of a bar of ``days``, half a day counting as one."""
    second = dt.timedelta(seconds=1)
    return math.floor(Fraction(done // second, whole // second) * days + Fraction(1, 2))


def due(task: Task) -> Due:
    shows = 0 < task.percent < 100 and not task.milestone
    number = f"{task.percent}%" if shows else ""
    return Due(task.uid, task.name, number, task.start, task.finish, task.milestone)


def timeline(
    held: Mapping[str, Task], uids: Iterable[str], window: tuple[dt.date, dt.date] | None = None
) -> list[Due]:
    """The bars of a Timeline of ``uids``, those in ``window`` alone."""
    lo, hi = window or (dt.date.min, dt.date.max)
    return [due(held[u]) for u in uids if held[u].start <= hi and held[u].finish >= lo]


def compare(
    prior: Mapping[str, Task],
    current: Mapping[str, Task],
    was: Collection[str],
    now: Collection[str],
    window: tuple[dt.date, dt.date] | None = None,
) -> list[Due]:
    """The rows of a Compare (R-A195-22): each CURRENT task with its current number, each task of
    PRIOR alone with none; and none for a row in ``window`` by its prior outline alone."""
    lo, hi = window or (dt.date.min, dt.date.max)

    def seen(t: Task | None) -> bool:
        return t is not None and t.start <= hi and t.finish >= lo

    out = []
    for uid in {*was, *now}:
        new, old = (d[uid] if uid in s else None for d, s in ((current, now), (prior, was)))
        if new is not None and (seen(new) or seen(old)):
            row = due(new)
            out.append(row if seen(new) else replace(row, number=""))
        elif old is not None and new is None and seen(old):
            out.append(replace(due(old), number=""))
    return out


# ── what was painted ──────────────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class Reading:
    """One bar as painted: its label's lines (never the delta or the slack run after them), its
    start and finish dates where they stand at its ends, and the bar's own x extent."""

    lines: tuple[str, ...]
    start: str = ""
    finish: str = ""
    bar: tuple[float, float] | None = None
    hover: str = ""


@dataclass(frozen=True)
class Slide:
    readings: list[Reading]
    legend: list[str]


_BAR = ("Activity: ", "Milestone: ")
#: The driving-slack run a Compare row's label ends with. lead note: a line is read WHOLE and this
#: is taken off it (WAS: its first run alone), because since R-A196-2 and 3 a label is several runs:
#: its number is one of its own, and a letter over the finished part has another ink.
_SLACK = re.compile(r" DS \S+( \(.*\))?$")


def _gather(shapes: Iterable[tuple[str, tuple[str, ...], tuple[float, float]]]) -> Slide:
    """``(shape name, its text's lines, its x extent)`` in paint order: a bar, then its label,
    then its dates. A label whose bar is a prior outline alone has no bar."""
    out: list[Reading] = []
    legend: list[str] = []
    bar: tuple[float, float] | None = None
    for name, lines, extent in shapes:
        if name.startswith(_BAR):
            bar = extent
        elif name.startswith("Label: "):
            out.append(Reading((*lines[:-1], _SLACK.sub("", lines[-1])), bar=bar))
            bar = None
        elif name.startswith("Start date: "):
            out[-1] = replace(out[-1], start=lines[0])
        elif name.startswith("Finish date: "):
            out[-1] = replace(out[-1], finish=lines[0])
        elif name.startswith("Legend text: "):
            legend.extend(lines)
    return Slide(out, legend)


def from_pptx(slide: ET.Element) -> Slide:
    shapes = []
    for sp in slide.iter(f"{P}sp"):
        name = next(sp.iter(f"{P}cNvPr")).get("name", "")
        off, ext = next(sp.iter(f"{A}off")), next(sp.iter(f"{A}ext"))
        x = int(off.get("x", "0")) / EMU
        lines = tuple("".join(t.text or "" for t in p.iter(f"{A}t")) for p in sp.iter(f"{A}p"))
        shapes.append((name, lines, (x, x + int(ext.get("cx", "0")) / EMU)))
    return _gather(shapes)


_N = r"(-?[\d.]+)"
_SHOWN = re.compile(rf"BT [\d.]+ Tz 1 0 0 1 {_N} {_N} Tm (.*?) ET Q")
_WORD = re.compile(r"\(((?:\\.|[^\\)])*)\) Tj")


def _unescaped(text: str) -> str:
    out = re.sub(
        r"\\(?:(\d{3})|(.))", lambda m: chr(int(m[1], 8)) if m[1] else m[2], text, flags=re.S
    )
    return out.encode("latin-1").decode("cp1252")


def from_pdf(page: Sequence[tuple[str, str]]) -> Slide:
    """One page's named blocks (``split_paint.pages``). A glow is the same text painted twice; the
    text on a baseline, whole, is the label's line."""
    shapes = []
    for name, ops in page:
        by_line: dict[str, str] = {}
        for m in _SHOWN.finditer(ops):
            by_line.setdefault(m[2], _unescaped("".join(_WORD.findall(m[3]))))
        xs = [
            float(v)
            for m in re.finditer(r"((?:-?[\d.]+ )+)[mlc]\b", ops)
            for v in m[1].split()[-2::-2]
        ]
        shapes.append((name, tuple(by_line.values()), (min(xs, default=0.0), max(xs, default=0.0))))
    return _gather(shapes)


#: Every item of the slide now painted (the argument is the SVG's selector), and the legend.
PAGE = r"""(sel) => {
  const svg = document.querySelector(sel), one = (g, q) => { const e = g.querySelector(q);
    return e ? e.textContent : ''; };
  const own = t => [...t.childNodes].filter(n => n.nodeType === 3 || n.matches('.lss-number'))
    .map(n => n.textContent).join('');  // never the delta or the slack run after them
  return {legend: [...svg.querySelectorAll('.lss-legend text')].map(t => t.textContent),
    items: [...svg.querySelectorAll('.lss-item:not(.is-risk)')].map(g => {
      const s = g.querySelector('.lss-shape:not(.lss-done-span)'), b = s && s.getBBox();
      return {lines: [...g.querySelectorAll('.lss-label')].map(own),
        start: one(g, '.lss-start-date'), finish: one(g, '.lss-finish-date'),
        bar: b ? [b.x, b.x + b.width] : null, hover: one(g, 'title')};
    })};
}"""


def from_page(got: Mapping[str, Any]) -> Slide:
    return Slide(
        [
            Reading(
                tuple(i["lines"]),
                i["start"],
                i["finish"],
                tuple(i["bar"]) if i["bar"] else None,
                i["hover"],
            )
            for i in got["items"]
        ],
        list(got["legend"]),
    )


# ── the judge ─────────────────────────────────────────────────────────────────────────────────

_REST = re.compile(r"(\d[\d.]*%)?(?:\(([\d/]+)(?:\u2013([\d/]+))?\))?")


def _tight(text: str) -> str:
    return re.sub(r"\s+", "", text)


def _written(day: dt.date) -> str:
    year = f"{day:%y}" if 2000 <= day.year <= 2068 else str(day.year)
    return f"{day.month}/{day.day}/{year}"


def _fits(one: Due, r: Reading) -> tuple[str] | None:
    """The number ``r`` writes after ``one``'s name, or ``None`` when ``r`` is not ``one``'s."""
    text, name = _tight("".join(r.lines)), _tight(one.name)
    rest = _REST.fullmatch(text[len(name) :]) if text.startswith(name) else None
    if rest is None:
        return None
    dates = {
        *(d for d in (r.start or rest[2], r.finish or rest[3]) if d),
    }
    want = {_written(one.finish)} if one.milestone else {_written(one.start), _written(one.finish)}
    return (rest[1] or "",) if dates == want else None


def _alone(one: Due, r: Reading) -> bool:
    """Whether the number begins a line of the label: its name stands on another."""
    starts = [0, *accumulate(len(_tight(line)) for line in r.lines)]
    return bool(_tight(one.name)) and len(_tight(one.name)) in starts


def problems(
    slides: Sequence[Slide],
    want: Iterable[Due],
    *,
    others: Collection[str] = (),
    numbers: bool = True,
    whole: bool = True,
) -> list[str]:
    """What the slides show that the schedule does not say. ``others``: the names of bars that come
    from no schedule, which may carry none. ``numbers``: whether the switch is on. ``whole``: no
    bar is cut by a date window, so each must stand at its dates."""
    out: list[str] = []
    left = [one if numbers else replace(one, number="") for one in want]
    seen: list[Due] = []
    for k, slide in enumerate(slides, 1):
        shown = 0
        ends: list[tuple[dt.date, float, dt.date, float, str]] = []
        for r in slide.readings:
            fits = [(o, n[0]) for o in left if (n := _fits(o, r)) is not None]
            fits.sort(key=lambda f: f[0].number != f[1])  # of two alike, the one it is right for
            if not fits:
                text = " / ".join(r.lines)
                if any(_fits(o, r) for o in seen):
                    out.append(f"twice: {text!r} is painted again")
                elif not any(
                    re.fullmatch(re.escape(_tight(n)) + r"(\(.*\))?", _tight("".join(r.lines)))
                    for n in others
                ):
                    out.append(f"unknown: {text!r} {r.start} {r.finish} is no bar of the schedule")
                continue
            one, number = fits[0]
            left.remove(one)
            seen.append(one)
            shown += bool(number)
            if number != one.number:
                rule = "wrong" if number and one.number else "extra" if number else "missing"
                said = f"says {number or 'nothing'}, the file says {one.number or 'nothing'}"
                out.append(f"{rule}: Unique ID {one.uid} {said}")
            if number and _alone(one, r):
                out.append(f"alone: Unique ID {one.uid}'s {number} starts a line")
            if r.hover and (f"{number} complete in the file" in r.hover) != bool(number):
                out.append(f"hover: Unique ID {one.uid} {r.hover!r}")
            if r.hover and not number and "complete in the file" in r.hover:
                out.append(f"hover: Unique ID {one.uid} {r.hover!r}")
            if r.bar is not None and not one.milestone and one.finish > one.start:
                ends.append((one.start, r.bar[0], one.finish, r.bar[1], one.uid))
        true = [e for e in ends if e[3] - e[1] > FLOOR + NEAR]  # none of these was widened
        if whole and true:
            (d0, x0), (d1, x1) = min((e[0], e[1]) for e in true), max((e[2], e[3]) for e in true)
            day = (x1 - x0) / (d1 - d0).days
            for start, a, finish, b, uid in ends:
                u, v = (x0 + (d - d0).days * day for d in (start, finish))
                spare = max(0.0, FLOOR - (v - u)) + NEAR
                if abs(a - u) > spare or abs(b - v) > spare:
                    out.append(
                        f"place: Unique ID {uid} runs {a:.2f}..{b:.2f}, not {u:.2f}..{v:.2f}"
                    )
        if slide.legend.count(LEGEND) != bool(shown):
            out.append(f"legend: slide {k} says {slide.legend}, with {shown} numbers on it")
    return out + [f"absent: Unique ID {one.uid} is on no slide" for one in left]


def rules(said: Iterable[str]) -> set[str]:
    return {line.split(":")[0] for line in said}
