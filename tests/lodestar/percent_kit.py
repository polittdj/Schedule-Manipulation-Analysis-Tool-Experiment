"""The decks the % complete (LODESTAR 2.10) is read back from: real sessions of committed
schedules, each with the bars the FILES say it must have (``percent_oracle``). Shared by the
exports' tests and the painted page's."""

from __future__ import annotations

import datetime as dt
from collections.abc import Callable
from dataclasses import dataclass
from functools import cache
from typing import Any

import test_lodestar_hand_items as hand
import test_lodestar_record_pieces as rp
import timescale_kit as kit

from reports import percent_oracle as po
from schedule_forensics.lodestar.server import LodestarState

TODAY = kit.TODAY
TWIN, LTF2 = "ssi_uid152/Large_Test_File", "fuse_ltf/Large_Test_File2"
OPERATORS = tuple(str(uid) for uid in kit.OPERATORS_18)
UCP9, HANDOFF = (field.removeprefix("ext:") for field in (rp.UCP9, rp.HANDOFF))
Window = tuple[dt.date, dt.date]


def _days(ends: tuple[str, str]) -> Window:
    return dt.date.fromisoformat(ends[0]), dt.date.fromisoformat(ends[1])


SPRING, TWO_MONTHS = _days(kit.SPRING), _days(("2025-01-15", "2025-03-15"))


@cache
def _marked(name: str) -> dict[str, po.Task]:
    """The operator's own file: one of the two conversions his 18 tasks were marked in."""
    return po.tasks(kit._operators(name))


@cache
def _tasks(name: str) -> dict[str, po.Task]:
    return po.tasks(rp._data(name))


@cache
def _flag(name: str, field: str) -> set[str]:
    return po.flagged(rp._data(name), field)


def _active(name: str) -> set[str]:
    """Every active task of the Hard File but its project row."""
    return po.active(rp._data(name)) - {"0"}


def _swapped() -> LodestarState:
    st = kit.operators_pair()
    hand.act(st, "swap", "compare")
    return st


def _windowed(make: Callable[[], LodestarState], page: str, window: Window) -> LodestarState:
    return kit._window(make, page, *(d.isoformat() for d in window))


@dataclass(frozen=True)
class Deck:
    page: str
    make: Callable[[], LodestarState]
    want: Callable[[], list[po.Due]]
    #: the names of the bars that come from no schedule
    others: tuple[str, ...] = ()
    #: no bar is cut by a date window
    whole: bool = True


def _the_18(window: Window | None = None) -> list[po.Due]:
    return po.timeline(_marked(TWIN), OPERATORS, window)


def _the_pair(window: Window | None = None, *, back: bool = False) -> list[po.Due]:
    prior, current = (LTF2, TWIN) if back else (TWIN, LTF2)
    return po.compare(_marked(prior), _marked(current), OPERATORS, OPERATORS, window)


def _long_pair() -> list[po.Due]:
    return po.compare(_tasks("ltf"), _tasks("ltf2"), _flag("ltf", HANDOFF), _flag("ltf2", HANDOFF))


def _two_schedules() -> list[po.Due]:
    return [
        one for name in ("twin", "ltf2") for one in po.timeline(_tasks(name), _flag(name, UCP9))
    ]


def _dressed_pair() -> list[po.Due]:
    return po.compare(_tasks("twin"), _tasks("ltf2"), _flag("twin", UCP9), _flag("ltf2", UCP9))


def _hard_pair() -> list[po.Due]:
    return po.compare(_tasks("hard2"), _tasks("hard1"), _active("hard2"), _active("hard1"))


DECKS: dict[str, Deck] = {
    "his 18 tasks": Deck("timeline", kit.operators_list, _the_18),
    "his 18, three months": Deck(
        "timeline",
        lambda: _windowed(kit.operators_list, "timeline", SPRING),
        lambda: _the_18(SPRING),
        whole=False,
    ),
    "the long list": Deck(
        "timeline",
        kit._long_one,
        lambda: po.timeline(_tasks("ltf2"), _flag("ltf2", HANDOFF)),
    ),
    "the Hard File": Deck(
        "timeline", rp.hard, lambda: po.timeline(_tasks("hard2"), _active("hard2"))
    ),
    "several schedules and a bar by hand": Deck(
        "timeline", rp._dressed_timeline, _two_schedules, others=("By hand",)
    ),
    "his pair": Deck("compare", kit.operators_pair, _the_pair),
    "his pair, swapped": Deck("compare", _swapped, lambda: _the_pair(back=True)),
    "his pair, two months": Deck(
        "compare",
        lambda: _windowed(kit.operators_pair, "compare", TWO_MONTHS),
        lambda: _the_pair(TWO_MONTHS),
        whole=False,
    ),
    "the long pair": Deck("compare", kit._long_pair, _long_pair),
    "the Hard File's pair": Deck("compare", rp.hard_pair, _hard_pair),
    "a pair with its reasons": Deck("compare", rp._dressed_pair, _dressed_pair),
}


@cache
def made(name: str) -> LodestarState:
    """The session, never changed by a test."""
    return DECKS[name].make()


def problems(name: str, slides: list[po.Slide], *, numbers: bool = True) -> list[str]:
    deck = DECKS[name]
    return po.problems(slides, deck.want(), others=deck.others, numbers=numbers, whole=deck.whole)


def deck_of(name: str, st: LodestarState | None = None) -> Any:
    return kit.deck_of(st or made(name), DECKS[name].page)
