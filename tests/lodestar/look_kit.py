"""The decks the one look of the % complete is read back from (LODESTAR 2.10, R-A196-1 to 3): a
schedule written here with a swimlane in each of the ten colours, and in each the bars that can go
wrong. Shared by the exports' tests and the painted page's."""

from __future__ import annotations

import datetime as dt
from collections.abc import Callable
from dataclasses import replace
from functools import cache
from typing import Any
from xml.sax.saxutils import escape

import test_lodestar_hand_items as hand
from test_lodestar_stopped_tasks import _DEFS, _WEEK, FLAG1, NS, TEXT1

from reports import percent_oracle as po
from schedule_forensics.lodestar.server import LodestarState

LANE, INCLUDE = f"ext:{TEXT1}", f"ext:{FLAG1}"
#: The ten colours by the names the page offers, typed here in the palette's order.
COLOURS = ("Blue", "Orange", "Green", "Purple", "Gold", "Teal", "Rose", "Olive", "Steel", "Brown")
#: The swimlane backgrounds, one after the other down the lanes: the tint, White, Grey.
GROUNDS = ("", "White", "Grey")
FIRST = dt.date(2025, 1, 6)
WRAPPED = (
    "Independent verification of the flight software, the ground software and the simulators, with "
    "every report of every board, all actions closed, all waivers signed and all of the lessons "
    "written down for the programme that follows this one, in the words of the people who did the "
    "work and with the names of those who checked it"
)
#: ``(name, first day, days, percent, share of the bar's days done, a stop after this many days
#: and its length)``, day 0 being :data:`FIRST`. ``None``: a summary, whose Stop says nothing.
Plan = tuple[str, int, int, int, float | None, tuple[int, int] | None]
KINDS: tuple[Plan, ...] = (
    ("Propulsion module assembly and integration", 40, 500, 0, 0.0, None),  # the end crosses it
    ("Reach 58% of the test points", 60, 420, 43, 0.4, None),  # a name that holds a number
    ("Both dates inside", 0, 720, 62, 0.03, None),
    ("Finished long ago", 20, 380, 100, 1.0, None),
    ("Stopped and resumed", 30, 560, 71, 0.8, (168, 119)),
    ("Summary of the phase", 90, 360, 35, None, None),
    ("Short", 300, 20, 50, 0.5, None),
)
#: The split bars whose finished part a text runs over: one done for a few days only, so its mark
#: stands under its name; one that stopped at once, so its name stands on a LATER finished piece.
SPLITS: tuple[Plan, ...] = (
    ("Stopped later in its life", 25, 560, 9, 0.09, (300, 60)),
    ("Resumed after a false start", 90, 500, 22, 0.24, (12, 40)),
)
#: Bars done for a day or two: the finished part is about as wide as the 1-pt mark at its end, or
#: narrower than twice that (R-A196-7), whole bars and split ones, on the first piece and on a later
#: one, short bars and long ones with a date over the mark.
SHORT: tuple[Plan, ...] = (
    ("Three days, one done", 300, 3, 33, 0.4, None),
    ("One day of many", 30, 600, 1, 1 / 600, None),
    ("Two days of many", 40, 600, 1, 2 / 600, None),
    ("Two days of twenty", 200, 20, 10, 0.1, None),
    ("Stopped after a day", 25, 560, 1, 1 / 560, (300, 60)),
    ("A day after the stop", 90, 500, 20, 141 / 500, (100, 40)),
)
#: Names with letters written right to left (R-A196-8): Arabic, Hebrew, the two mixed with Latin, an
#: Arabic digit first; inside a bar, beside one, before one at the slide's right edge, and wrapped.
#: The last is Latin, and must stay as it was.
_AR, _HE = (
    "\u0645\u0631\u0627\u062c\u0639\u0629 \u0627\u0644\u062a\u0635\u0645\u064a\u0645",
    "\u05e1\u05e7\u05d9\u05e8\u05ea \u05d4\u05ea\u05db\u05df",
)
RIGHT_TO_LEFT: tuple[Plan, ...] = (
    (_AR, 20, 500, 33, 0.14, None),
    (_HE, 300, 30, 33, 0.3, None),
    (f"Review {_AR}", 690, 30, 33, 0.3, None),
    (f"\u0663 {_AR}", 300, 30, 33, 0.3, None),
    (f"{_AR} the design", 690, 30, 33, 0.3, None),
    (" ".join([_AR, _HE] * 9), 8, 700, 33, 0.45, None),
    ("Plain review", 300, 30, 33, 0.3, None),
)
#: Three bars a swimlane with both dates and the name inside, the finished part ending under
#: whichever text the test says (:func:`swept`): letters thin, wide and kerned, a digit, a stroke.
SWEPT: tuple[Plan, ...] = tuple((f"LTV jill {n}/7", 0, 720, 62, 0.03, None) for n in (1, 2, 3))


def _day(n: int, clock: str = "08:00") -> str:
    return f"{FIRST + dt.timedelta(days=n)}T{clock}:00"


def _task(uid: int, lane: str, plan: Plan) -> tuple[str, str]:
    """One task of the file and its booking."""
    name, first, days, percent, share, stop = plan
    last = first + days
    done = "" if not share else f"<Stop>{_day(first + round(days * share), '17:00')}</Stop>"
    if percent == 100:
        done = f"<Stop>{_day(last, '17:00')}</Stop>"
    said = f"{escape(name)} {lane}" if len(name) < 60 and name.isascii() else escape(name)
    task = (
        f"<Task><UID>{uid}</UID><ID>{uid}</ID><Name>{said}</Name>"
        f"<Summary>{int(share is None)}</Summary>"
        f"<Start>{_day(first)}</Start><Finish>{_day(last, '17:00')}</Finish>"
        f"<PercentComplete>{percent}</PercentComplete>{done}"
        f"<ExtendedAttribute><FieldID>{TEXT1}</FieldID><Value>{lane}</Value></ExtendedAttribute>"
        f"<ExtendedAttribute><FieldID>{FLAG1}</FieldID><Value>1</Value></ExtendedAttribute></Task>"
    )
    if stop is None:
        return task, ""
    blocks = "".join(
        f"<TimephasedData><Type>{kind}</Type><UID>1</UID><Start>{_day(a)}</Start>"
        f"<Finish>{_day(b, '17:00')}</Finish><Unit>2</Unit><Value>PT40H0M0S</Value>"
        "</TimephasedData>"
        for kind, a, b in ((2, first, first + stop[0]), (1, first + sum(stop), last))
    )
    return task, (
        f"<Assignment><UID>{uid}</UID><TaskUID>{uid}</TaskUID><ResourceUID>-65535</ResourceUID>"
        f"{blocks}</Assignment>"
    )


@cache
def ten_colours(later: int = 0, kinds: tuple[Plan, ...] = KINDS) -> bytes:
    """The schedule: ten swimlanes, each with :data:`KINDS`, the finished part of the first ending
    further along its name in each. ``later``: every task that many days later."""
    tasks = []
    for n, lane in enumerate(COLOURS):
        for k, (name, first, days, percent, share, stop) in enumerate(kinds):
            if k == 0 and kinds is KINDS:
                percent, share = 31 + n, 0.05 + 0.03 * n
            plan = (name, first + later, days, percent, share, stop)
            tasks.append(_task(100 * (n + 1) + k, lane, plan))
    if kinds is KINDS:
        tasks.append(_task(9000, COLOURS[-1], (WRAPPED, 8 + later, 700, 44, 0.45, None)))
    return _project(tasks)


def _project(tasks: list[tuple[str, str]]) -> bytes:
    """The file of ``tasks``, each with its booking."""
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {NS}><Name>ten colours</Name>'
        f"<StartDate>{_day(0)}</StartDate><MinutesPerDay>480</MinutesPerDay>"
        f"<CalendarUID>1</CalendarUID><ExtendedAttributes>{_DEFS}</ExtendedAttributes>"
        "<Calendars><Calendar><UID>1</UID><Name>Standard</Name><IsBaseCalendar>1</IsBaseCalendar>"
        f"<WeekDays>{_WEEK}</WeekDays></Calendar></Calendars>"
        f"<Tasks>{''.join(t for t, _b in tasks)}</Tasks>"
        f"<Assignments>{''.join(b for _t, b in tasks)}</Assignments></Project>"
    ).encode()


def _painted(st: LodestarState, page: str) -> LodestarState:
    """Each swimlane in the colour it is named for, on the three backgrounds in turn."""
    lanes = {f"lane{n}": lane for n, lane in enumerate(COLOURS, 1)}
    picks = {f"colour{n}": lane for n, lane in enumerate(COLOURS, 1)}
    assert hand.act(st, "colours", page, action="apply", **lanes, **picks).label
    grounds = {f"ground{n}": GROUNDS[n % 3] for n in range(1, 11) if GROUNDS[n % 3]}
    on = {k: v for k, v in lanes.items() if k.replace("lane", "ground") in grounds}
    assert hand.act(st, "grounds", page, action="apply", **on, **grounds).label
    return st


def timeline(kinds: tuple[Plan, ...] = KINDS) -> LodestarState:
    st = LodestarState()
    assert hand.upload(st, "ten.xml", ten_colours(0, kinds)).label
    assert hand.act(st, "mapping", lane=LANE, include=INCLUDE).status != "warn"
    return _painted(st, "timeline")


def compare(kinds: tuple[Plan, ...] = KINDS) -> LodestarState:
    st = LodestarState()
    for slot, later in (("prior", 0), ("current", 21)):
        assert hand.upload(st, "ten.xml", ten_colours(later, kinds), "compare", slot=slot).label
        got = hand.act(st, "mapping", "compare", slot=slot, lane=LANE, include=INCLUDE)
        assert got.status != "warn", got.toast
    return _painted(st, "compare")


@cache
def dated(page: str, bars: int, lanes: int) -> LodestarState:
    """``bars`` bars that begin on 11/6/25, the date written inside each: the fewer there are, the
    larger the type. The same file on both sides of a Compare."""
    plan: Plan = ("Review", 304, 600, 10, 0.1, None)
    x = _project([_task(n + 1, COLOURS[n % lanes], plan) for n in range(bars)])
    st = LodestarState()
    for slot in ("",) if page == "timeline" else ("prior", "current"):
        side = {"slot": slot} if slot else {}
        assert hand.upload(st, "dates.xml", x, page, **side).label
        assert hand.act(st, "mapping", page, lane=LANE, include=INCLUDE, **side).status != "warn"
    return st


@cache
def stems(bars: int) -> LodestarState:
    """``bars`` bars in one swimlane whose names and start dates begin and end with a stroke: a
    white letter beside the white line could be taken for more of it (R-A196-13)."""
    plans: list[Plan] = [
        (("Phase II", "Illicit")[n % 2], (304, 359)[n // 2 % 2], 600, 10, 0.1, None)
        for n in range(bars)
    ]
    x = _project([_task(n + 1, COLOURS[0], plan) for n, plan in enumerate(plans)])
    st = LodestarState()
    assert hand.upload(st, "stems.xml", x).label
    assert hand.act(st, "mapping", lane=LANE, include=INCLUDE).status != "warn"
    return st


def swept(deck: Any, ends: Callable[[int], float]) -> Any:
    """``deck`` with the finished part of its n-th bar ending at ``ends(n)`` and nothing else moved:
    a point no day falls on, so every place of the end under a letter can be looked at. A split bar
    is finished on its pieces up to there, with its mark where that is inside one."""
    n, pages = 0, []
    for lay in deck.pages:
        items = []
        for p in lay.items:
            end = ends(n)
            if p.pieces:
                done = [(a, min(b, end)) for a, b in p.pieces if a < end]
                mark = (end - 1, end) if done[-1][1] < p.pieces[len(done) - 1][1] else None
                items.append(replace(p, shaded=done, mark=mark))
            else:
                items.append(replace(p, progress_x=end))
            n += 1
        pages.append(replace(lay, items=type(lay.items)(items)))
    return replace(deck, pages=type(deck.pages)(pages))


def _due(kinds: tuple[Plan, ...] = KINDS) -> list[po.Due]:
    held = po.tasks(ten_colours(0, kinds))
    return po.timeline(held, held)


def _due_pair() -> list[po.Due]:
    was, held = po.tasks(ten_colours()), po.tasks(ten_colours(21))
    return po.compare(was, held, held, held)


#: ``name -> (the session, the bars its slides must have)``; a name ends with its page.
MAKERS: dict[str, tuple[Callable[[], LodestarState], Callable[[], list[po.Due]]]] = {
    "ten colours, timeline": (timeline, _due),
    "ten colours, compare": (compare, _due_pair),
    "split bars, timeline": (lambda: timeline(SPLITS), lambda: _due(SPLITS)),
    "short parts, timeline": (lambda: timeline(SHORT), lambda: _due(SHORT)),
    "right to left, timeline": (lambda: timeline(RIGHT_TO_LEFT), lambda: _due(RIGHT_TO_LEFT)),
}
