"""LODESTAR 2.10: the rows of a slide's timeline as DATA, and record format 9 (lead A195's rulings
R-A195-2, -4, -13 and -15). What a slide draws of it is ``test_lodestar_timescale_exports.py``'s and
``test_lodestar_timescale_browser.py``'s; of the box that offers it,
``test_lodestar_timescale_box.py``'s.

* **One value per slide**: one to three rows, each a unit and a form, the longest unit on top, and
  whether the years are fiscal (October 1 to September 30: no other start month anywhere). The
  usual rows are NO choice.
* **Per slide, as the date window**: Clear drops it, Swap keeps it, a restore touches its own
  slide only; it is undone and redone; and the page's cached slide is not served over it.
* **Format 9** is written only with a choice. It may hold what a 6, a 7 and an 8 hold. Every record
  of a session without a choice is what 2.9.0 wrote, byte for byte.
* **Every way in refuses what no export writes**, by name, with the session untouched.

THE ORACLES are typed here, or DERIVED from the RELEASED archives, never from this tree:
2.9.0 (``git show bee6f306:lodestar/LODESTAR.pyz``, sha256 ecfeb12dce8cb0ae…, FORMATS (1, 2, 4, 5,
6, 7, 8)) and 2.8.1 (``efa90cea``, sha256 1f469392bbfe6fe0…, FORMATS (1, 2, 4, 5, 6, 7)), run with
``python -I`` on 2026-12-24 (:data:`RECORDS_OF_2_9_0`, :data:`REFUSED_BY`).
"""

from __future__ import annotations

import calendar
import copy
import dataclasses
import datetime as dt
import hashlib
import json
import re
from collections.abc import Callable, Iterator
from typing import Any

import pytest
import test_lodestar_hand_items as hand
import test_lodestar_record_pieces as rp
import timescale_kit as kit
from lodestar_probe import form, request
from schedule_page import Server
from test_lodestar_lane_colours import _exports, _restore
from test_lodestar_lane_grounds import _title, based_on, carried, compare_exports, dress

from schedule_forensics.lodestar import server as server_mod
from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager_tiers as ot
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.tableset import TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import lodestar_actions as la
from schedule_forensics.web import lodestar_desk as desk_mod
from schedule_forensics.web import lodestar_studio
from schedule_forensics.web import onepager as web_onepager
from schedule_forensics.web import onepager_actions as oa
from schedule_forensics.web import onepager_compare as web_compare
from schedule_forensics.web.lodestar_history import capture
from schedule_forensics.web.onepager import onepager_deck, onepager_layout
from schedule_forensics.web.onepager_compare import onepager_compare_deck, onepager_compare_layout
from schedule_forensics.web.state import SessionState

TODAY = dt.date(2026, 12, 20)
GEN = "Marco"
PAGES = ("timeline", "compare")
KINDS = ("pptx", "pdf", "xlsx", "stripped")
ATTR = {"timeline": "onepager_timescale", "compare": "onepager_compare_timescale"}
act = hand.act

#: The operator's own first ask: fiscal years, quarters and months.
FYQM = ot.Timescale((("years", "long"), ("quarters", "long"), ("months", "short")), fiscal=True)
FYQM_FORM = {
    "row1": "years:long",
    "row2": "quarters:long",
    "row3": "months:short",
    "years": "fiscal",
}
#: ...as the record says it, typed.
FYQM_RECORD = {
    "rows": [["years", "long"], ["quarters", "long"], ["months", "short"]],
    "years": "fiscal",
}


def both() -> LodestarState:
    """The example list on the Timeline and the example pair on Compare."""
    st = hand.example()
    act(st, "example", "compare")
    return st


def held(st: Any, page: str) -> ot.Timescale | None:
    got: ot.Timescale | None = getattr(st, ATTR[page])
    return got


def exports(st: LodestarState, page: str) -> dict[str, bytes]:
    return _exports(st) if page == "timeline" else compare_exports(st)


def record(st: Any, page: str = "timeline", program: str = GEN) -> dict[str, Any]:
    rec: dict[str, Any] = sp.build_payload(st, page, program=program)["lodestar"]
    return rec


# ── the value ─────────────────────────────────────────────────────────────────────────────────


def test_the_units_their_forms_and_their_words_are_these() -> None:
    """The one table, typed from the lead's rulings (R-A195-13): the unit, its form, what the
    analyst reads. The words agree with the calendar: the week's example is a Sunday, the day's a
    Monday, and the fiscal year's first month is the one its sentence names."""
    assert ot.UNITS == {
        "years": ("Years", {"long": "2027", "short": "'27"}),
        "halves": ("Half years", {"long": "1st Half", "short": "H1"}),
        "quarters": ("Quarters", {"long": "Qtr 1", "short": "Q1"}),
        "months": ("Months", {"long": "January", "short": "Jan", "letter": "J"}),
        "weeks": ("Weeks", {"long": "Jan 3", "short": "1/3"}),
        "days": ("Days", {"long": "Mon 4", "short": "4"}),
    }
    assert list(ot.UNITS) == ["years", "halves", "quarters", "months", "weeks", "days"]
    assert dt.date(2027, 1, 3).strftime("%a") == "Sun" and dt.date(2027, 1, 4).weekday() == 0
    assert ot.YEARS_RUN == {
        "calendar": "January to December (calendar years)",
        # lead note: R-A195-26: what the year is named for stands under the list, not in it.
        "fiscal": "October to September (fiscal years)",
    }
    assert ot.FISCAL_NAMED == "FY2027 ends September 30, 2027."
    assert ot.FISCAL_FIRST_MONTH == 10
    assert ot.YEARS_RUN["fiscal"].startswith(calendar.month_name[ot.FISCAL_FIRST_MONTH])


def test_a_choice_puts_the_longest_unit_on_top_and_the_usual_rows_are_none() -> None:
    picked = [("days", "short"), ("years", "short"), ("months", "letter")]
    got = ot.choose(picked, True)
    assert got is not None and got.fiscal and got.years == "fiscal"
    assert got.rows == (("years", "short"), ("months", "letter"), ("days", "short"))
    usual = [("years", "long"), ("months", "short")]
    assert ot.choose(usual, False) is None and ot.choose(usual[::-1], False) is None
    # one thing apart from it is a choice: the years, a form, a row more, a row less
    assert ot.choose(usual, True) is not None
    assert ot.choose([("years", "short"), ("months", "short")], False) is not None
    assert ot.choose([*usual, ("quarters", "long")], False) is not None
    assert ot.choose(usual[:1], False) is not None


@pytest.mark.parametrize(
    ("rows", "said"),
    [
        ([], "A timeline shows at least one row"),
        (
            [("weeks", "long"), ("weeks", "short")],
            "Weeks are chosen for two rows, and a unit stands in one",
        ),
        (
            [("years", "long"), ("quarters", "long"), ("months", "long"), ("days", "long")],
            "A timeline shows at most 3 rows",
        ),
        ([("years", "letter")], "A row is not one of the timeline's"),
        ([("hours", "long")], "A row is not one of the timeline's"),
        ([(1, "long")], "A row is not one of the timeline's"),
    ],
)
def test_no_timeline_that_cannot_be_is_ever_made(rows: list[Any], said: str) -> None:
    with pytest.raises(ValueError, match=re.escape(said)):
        ot.choose(rows, False)
    with pytest.raises(ValueError, match=re.escape(said)):
        ot.Timescale(tuple(rows))


def test_the_value_itself_refuses_a_wrong_order_and_a_third_kind_of_year() -> None:
    with pytest.raises(ValueError, match="The longest unit stands on top"):
        ot.Timescale((("months", "short"), ("years", "long")))
    with pytest.raises(ValueError, match="calendar or fiscal"):
        ot.Timescale((("years", "long"),), 10)  # type: ignore[arg-type]
    assert [f.name for f in dataclasses.fields(ot.Timescale)] == ["rows", "fiscal"]  # no month


def test_every_row_reads_back_from_its_word() -> None:
    for unit, (_name, forms) in ot.UNITS.items():
        for name in forms:
            word = ot.row_word((unit, name))
            assert word == f"{unit}:{name}" and ot.read_row(word) == (unit, name)
    for bad in ("", "years", "years:", ":long", "years:letter", "Years:long", "years:long:x"):
        assert ot.read_row(bad) is None, bad


# ── the action ────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("page", PAGES)
def test_a_choice_is_one_step_on_its_own_slide(page: str) -> None:
    st = both()
    steps = len(st.history.past)
    other = PAGES[page == "timeline"]
    got = act(st, "timescale", page, **FYQM_FORM)
    assert got.label == "Timescale changed" and got.status != "warn"
    assert got.toast == (
        f"Timescale of the {page.capitalize()} slide: years, quarters, months. "
        "Years run October to September."
    )
    assert held(st, page) == FYQM and held(st, other) is None
    assert len(st.history.past) == steps + 1
    assert act(st, "timescale", page, **FYQM_FORM).label is None  # the same again: no step
    assert len(st.history.past) == steps + 1
    assert st.history.undo(st) == "Timescale changed" and held(st, page) is None
    assert st.history.redo(st) == "Timescale changed" and held(st, page) == FYQM
    back = act(st, "timescale", page, action="default")
    assert back.label == "Timescale back to usual" and held(st, page) is None
    assert back.toast == (
        f"The {page.capitalize()} slide is back to the usual timeline: years over months."
    )
    assert act(st, "timescale", page, action="default").label is None  # nothing to go back from


def test_a_field_not_sent_keeps_what_is_held() -> None:
    """With no choice what is held is the usual timeline, so one row added keeps years and months;
    each later call moves its own row alone."""
    st = both()
    act(st, "timescale", row3="quarters:short")
    want = (("years", "long"), ("quarters", "short"), ("months", "short"))
    assert held(st, "timeline") == ot.Timescale(want)
    act(st, "timescale", years="fiscal")
    assert held(st, "timeline") == ot.Timescale(want, True)
    act(st, "timescale", row2="")  # the middle row goes: the quarters
    assert held(st, "timeline") == ot.Timescale((want[0], want[2]), True)
    act(st, "timescale", years="calendar")  # ...and this IS the usual timeline
    assert held(st, "timeline") is None


def test_a_row_sent_alone_joins_the_rows_of_its_own_slide() -> None:
    """While the two slides hold different rows, on both pages: what is not sent is THIS slide's."""
    st = both()
    act(st, "timescale", "timeline", row1="months:long", row2="weeks:long", row3="", years="fiscal")
    act(st, "timescale", "compare", row1="years:short", row2="halves:long", row3="")
    act(st, "timescale", "compare", row3="months:letter")
    assert held(st, "compare") == ot.Timescale(
        (("years", "short"), ("halves", "long"), ("months", "letter"))
    )
    act(st, "timescale", "timeline", row3="days:short")
    want = (("months", "long"), ("weeks", "long"), ("days", "short"))
    assert held(st, "timeline") == ot.Timescale(want, True)


def test_a_row_word_sent_with_spaces_round_it_is_that_row() -> None:
    st = both()
    act(st, "timescale", row1=" years:long ", row2="quarters:long\t", row3="  ", years=" fiscal ")
    assert held(st, "timeline") == ot.Timescale((("years", "long"), ("quarters", "long")), True)


def test_a_row_picked_out_of_order_goes_where_its_unit_belongs() -> None:
    st = both()
    act(st, "timescale", row1="days:long", row2="months:long", row3="weeks:short")
    got = held(st, "timeline")
    assert got is not None
    assert got.rows == (("months", "long"), ("weeks", "short"), ("days", "long"))


def test_the_toast_says_how_years_run_only_where_a_row_says_a_year() -> None:
    st = both()
    got = act(st, "timescale", row1="months:long", row2="weeks:long", row3="", years="fiscal")
    assert got.toast == "Timescale of the Timeline slide: months, weeks."
    assert held(st, "timeline") == ot.Timescale((("months", "long"), ("weeks", "long")), True)
    for unit, name in (("years", "years"), ("quarters", "quarters"), ("halves", "half years")):
        got = act(st, "timescale", row1=f"{unit}:long", row2="", row3="", years="fiscal")
        assert got.toast == (
            f"Timescale of the Timeline slide: {name}. Years run October to September."
        )


def _said_live(st: LodestarState, page: str = "timeline", **params: str) -> dict[str, Any]:
    """The page's answer to a choice sent as the page sends it."""
    s = Server.start()
    s.server.state = st
    try:
        body = json.dumps({"page": page, **params}).encode()
        got = request(s.port, "POST", "/api/timescale", body=body,
                      headers=[("Content-Type", "application/json")])  # fmt: skip
        answer: dict[str, Any] = json.loads(got.body)
        return answer
    finally:
        s.close()


#: R-A195-33 on the example's slide of 33 months: what is sent, and the message.
DRAWN: dict[str, tuple[dict[str, str], str]] = {
    "all drawn": (
        FYQM_FORM,
        "Timescale of the {page} slide: years, quarters, months. Years run October to September.",
    ),
    "days do not fit": (
        {"row1": "years:long", "row2": "quarters:long", "row3": "days:short"},
        "Timescale of the {page} slide: years, quarters. Years run January to December. "
        "Days are not shown. The Timescale box says why.",
    ),
    "two do not, and the one left says no year of its kind": (
        {"row1": "months:letter", "row2": "weeks:long", "row3": "days:short", "years": "fiscal"},
        "Timescale of the {page} slide: months. "
        "Weeks and days are not shown. The Timescale box says why.",
    ),
    "none does": (
        {"row1": "weeks:long", "row2": "days:short", "row3": "", "years": "fiscal"},
        "Weeks and days are not shown, so the {page} slide has the usual timeline. "
        "The Timescale box says why.",
    ),
}


@pytest.mark.parametrize("page", PAGES)
@pytest.mark.parametrize("which", list(DRAWN))
def test_the_message_names_the_rows_drawn_and_by_name_the_ones_that_are_not(
    which: str, page: str
) -> None:
    params, want = DRAWN[which]
    got = _said_live(both(), page, **params)
    assert got["toast"]["text"] == want.format(page=page.capitalize())
    drawn = [tier["unit"] for tier in got["layout"].get("tiers", ())]
    left = re.findall(r"([^.]*) are not shown", got["toast"]["text"])
    rows = [params[f"row{n}"].split(":")[0] for n in (1, 2, 3) if params[f"row{n}"]]
    missing = " and ".join(unit for unit in rows if unit not in drawn)
    # and the slide it speaks of is the one in the same answer
    assert " ".join(left).strip().lower() == missing


def test_the_message_says_no_fiscal_year_of_a_slide_that_has_none() -> None:
    """Quarters and months on nine years: neither is drawn, and the usual timeline that is has
    calendar years, and months: "years over months. ... months are not shown" cannot stand."""
    nine = kit._window(kit._long_one, "timeline", "2018-10-01", "2027-09-30")
    sent = {"row1": "quarters:short", "row2": "months:letter", "row3": "", "years": "fiscal"}
    got = _said_live(nine, **sent)
    assert got["layout"].get("tiers", []) == []
    assert got["toast"]["text"] == (
        "Quarters and months are not shown, so the Timeline slide has the usual timeline. "
        "The Timescale box says why."
    )


def test_the_message_is_true_of_the_slides_own_dates() -> None:
    """A slide that starts nowhere near today, and one whose window holds nothing."""
    st = both()
    act(st, "window", start="2026-10-01", end="2026-12-31")
    got = _said_live(st, row1="months:long", row2="weeks:long", row3="days:short")
    assert got["toast"]["text"] == "Timescale of the Timeline slide: months, weeks, days."
    act(st, "window", start="2001-01-01", end="2001-02-01")
    got = _said_live(st, row1="days:long", row2="", row3="")
    assert got["layout"] is None
    assert got["toast"]["text"] == "Timescale of the Timeline slide: days."


def test_compares_message_is_true_at_compares_own_data_date() -> None:
    """The operator's pair has its data date from its files, March 10, 2025; the Timeline, empty
    here, would have the computer's. In a window of that day and the one before it neither day has a
    name, and only because the red line stands on the second."""
    st = kit._window(kit.operators_pair, "compare", "2025-03-09", "2025-03-10")
    got = _said_live(st, "compare", row1="days:short", row2="", row3="")
    assert got["dataDate"] == "2025-03-10"
    assert got["layout"].get("tiers", []) == []
    assert got["toast"]["text"] == (
        "Days are not shown, so the Compare slide has the usual timeline. "
        "The Timescale box says why."
    )
    # with the data date elsewhere the second day has its name, and the message says days
    act(st, "today", today=TODAY.isoformat())
    got = _said_live(st, "compare", row1="days:short", row2="", row3="", years="fiscal")
    assert [t["unit"] for t in got["layout"]["tiers"]] == ["days"]
    assert got["toast"]["text"] == "Timescale of the Compare slide: days."


@pytest.mark.parametrize("page", PAGES)
def test_the_message_costs_no_layout_of_its_own(page: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """It asks for the very slide the answer shows: the same data date and day it is made, so the
    one already laid out (R-A195-30: a long list takes half a minute)."""
    module: Any = web_onepager if page == "timeline" else web_compare
    name = "build_deck" if page == "timeline" else "build_compare_deck"
    real, built = getattr(module, name), []

    def counted(*args: Any, **kw: Any) -> Any:
        built.append(name)
        return real(*args, **kw)

    monkeypatch.setattr(module, name, counted)
    st = both()
    _said_live(st, page, **FYQM_FORM)
    first = len(built)
    assert first > 0
    _said_live(st, page, **DRAWN["days do not fit"][0])
    assert len(built) == first


REFUSALS: dict[str, tuple[dict[str, str], str]] = {
    "a unit twice": (
        {"row1": "months:long", "row2": "months:short", "row3": "days:short"},
        "Months are chosen for two rows, and a unit stands in one. Nothing changed.",
    ),
    "a unit twice, one of them held": (
        {"row3": "years:short"},
        "Years are chosen for two rows, and a unit stands in one. Nothing changed.",
    ),
    "no row": (
        {"row1": "", "row2": "", "row3": ""},
        "A timeline shows at least one row. Nothing changed.",
    ),
    "a unit nobody has": (
        {"row1": "hours:long", "years": "fiscal"},
        "“hours:long” is not one of the timeline's rows. Nothing changed.",
    ),
    "another unit's form": (
        {"row1": "years:letter"},
        "“years:letter” is not one of the timeline's rows. Nothing changed.",
    ),
    "the example text": (
        {"row2": "Jan"},
        "“Jan” is not one of the timeline's rows. Nothing changed.",
    ),
    "a long word": (
        {"row2": "x" * 500},
        f"“{'x' * 20}” is not one of the timeline's rows. Nothing changed.",
    ),
    "a month for the years": (
        {"row1": "years:short", "years": "10"},
        "Say how the years run: calendar or fiscal. Nothing changed.",
    ),
    "nothing sent": (
        {},
        "Choose what a row of the timeline shows, or how its years run. Nothing changed.",
    ),
    "another verb": (
        {"action": "clear", **FYQM_FORM},
        "Say whether to apply the timescale or go back to the usual timeline. Nothing changed.",
    ),
}


@pytest.mark.parametrize("page", PAGES)
@pytest.mark.parametrize("which", list(REFUSALS))
def test_a_refusal_names_what_is_wrong_and_takes_none_of_it(which: str, page: str) -> None:
    """Judged whole: a good field beside a bad one is not taken either. No step, and the page's
    own banner says it (with scripting off there is no toast)."""
    params, said = REFUSALS[which]
    st = both()
    before, steps = capture(st), len(st.history.past)
    got = act(st, "timescale", page, **params)
    assert (got.label, got.toast, got.status) == (None, said, "warn")
    assert capture(st) == before and len(st.history.past) == steps
    said_on = st.onepager_msg if page == "timeline" else st.onepager_compare_msg
    assert said_on == said


@pytest.mark.parametrize("page", PAGES)
def test_a_slide_laid_out_before_the_choice_is_not_served_after_it(page: str) -> None:
    """The four layout caches, each by its own key: a slide of one timeline is never the answer
    for another. (Each key without its value leaves its own reader red.)"""
    readers: tuple[Callable[..., Any], ...] = (
        (onepager_layout, onepager_deck)
        if page == "timeline"
        else (onepager_compare_layout, onepager_compare_deck)
    )
    st = both()
    for read in readers:
        first = read(st, TODAY)
        assert first is not None and read(st, TODAY) is first, "the control: the cache serves it"
        act(st, "timescale", page, **FYQM_FORM)
        after = read(st, TODAY)
        assert after is not first, read.__name__
        act(st, "timescale", PAGES[page == "timeline"], row3="weeks:long")
        assert read(st, TODAY) is after, "the other slide's choice is not this slide's"
        act(st, "timescale", page, action="default")


@pytest.mark.parametrize("page", PAGES)
def test_a_pick_lays_no_slide_out_again(page: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """R-A195-30: the slide and the deck are kept as the usual timeline has them, and the rows are
    a pass over their pages: picking rows, changing them, going back and Undo lay nothing out
    again (a list of 2,500 tasks took 25 to 37 seconds a pick). A change of the list's window
    does, once; and each answer is what a session that never saw another one gives."""
    builders = ("build_layout", "build_deck")
    module: Any = web_onepager
    readers: tuple[Callable[..., Any], ...] = (onepager_layout, onepager_deck)
    if page == "compare":
        builders = ("build_compare_layout", "build_compare_deck")
        module, readers = web_compare, (onepager_compare_layout, onepager_compare_deck)
    built: list[str] = []
    for name in builders:
        real = getattr(module, name)

        def counted(*args: Any, _real: Any = real, _name: str = name, **kw: Any) -> Any:
            built.append(_name)
            return _real(*args, **kw)

        monkeypatch.setattr(module, name, counted)
    st = both()
    usual = [read(st, TODAY) for read in readers]
    first = list(built)
    assert set(first) == set(builders)
    for step in (
        lambda: act(st, "timescale", page, **FYQM_FORM),
        lambda: act(st, "timescale", page, row3=""),
        lambda: act(st, "timescale", page, action="default"),
        lambda: st.history.undo(st),
        lambda: st.history.undo(st),
    ):
        step()
        got = [read(st, TODAY) for read in readers]
        assert built == first
        # the slide's rows and the deck's are kept apart: neither puts the other out
        assert all(read(st, TODAY) is one for read, one in zip(readers, got, strict=True))
        choice = held(st, page)
        new = both()
        if choice is not None:
            words = {f"row{n}": ot.row_word(r) for n, r in enumerate(choice.rows, start=1)}
            blank = dict.fromkeys(("row1", "row2", "row3"), "")
            act(new, "timescale", page, **(blank | words), years=choice.years)
        built.clear()
        assert held(new, page) == choice and [read(new, TODAY) for read in readers] == got
        built[:] = first
    assert held(st, page) == FYQM
    act(st, "timescale", page, action="default")
    assert all(read(st, TODAY) is one for read, one in zip(readers, usual, strict=True))
    assert not [slot for slot in st.onepager_cache if slot.endswith("-rows")]  # let go
    act(st, "timescale", page, **FYQM_FORM)
    old = [read(st, TODAY) for read in readers]
    assert built == first and old[1].pages[0].t0 != "2026-02-01"
    # ...and the rows laid over the old slide are not served over the new one
    act(st, "window", page, start="2026-02-01", end="2027-06-30")
    now = [read(st, TODAY) for read in readers]
    assert len(built) == 2 * len(first)
    assert now[1].pages[0].t0 == "2026-02-01" and now[0].tiers == now[1].pages[0].tiers


def test_clear_drops_it_with_the_window_and_only_on_its_own_page() -> None:
    for page in PAGES:
        st = both()
        for one in PAGES:
            act(st, "timescale", one, **FYQM_FORM)
        act(st, "clear", page)
        other = PAGES[page == "timeline"]
        assert held(st, page) is None and held(st, other) == FYQM
        st.history.undo(st)
        assert held(st, page) == FYQM


def test_swap_and_a_new_list_keep_it() -> None:
    st = both()
    for page in PAGES:
        act(st, "timescale", page, **FYQM_FORM)
    act(st, "swap", "compare")
    act(st, "example")
    act(st, "example", "compare")
    assert held(st, "timeline") == held(st, "compare") == FYQM


# ── the doors ─────────────────────────────────────────────────────────────────────────────────


@pytest.fixture
def server() -> Iterator[Server]:
    s = Server.start()
    try:
        yield s
    finally:
        s.close()


@pytest.mark.parametrize("page", PAGES)
def test_the_form_door_and_the_studio_door_are_one_action(server: Server, page: str) -> None:
    route = "/onepager" if page == "timeline" else "/onepager-compare"
    assert desk_mod._FORM_ROUTES[f"{route}/timescale"] == ("timescale", page)
    got = form(server.port, f"{route}/timescale", FYQM_FORM)
    assert (got.status, got.headers.get("location")) == (303, f"{route}#lsTimescale")
    assert held(server.state, page) == FYQM
    body = json.dumps({"page": page, "action": "default"}).encode()
    kind = [("Content-Type", "application/json")]
    answer = request(server.port, "POST", "/api/timescale", body=body, headers=kind)
    assert answer.status == 200 and json.loads(answer.text)["label"] == "Timescale back to usual"
    assert held(server.state, page) is None


def test_the_page_offers_the_choice_on_both_slides() -> None:
    """Lead note: until the box this test said the page does not offer it. What the box shows is
    ``test_lodestar_timescale_box.py``'s."""
    st = both()
    for page in PAGES:
        model = getattr(lodestar_studio, f"{page}_model")(st, TODAY, TODAY)
        bar = lodestar_studio.bar_region(st, model, st.history)
        assert bar.count("id=lsTimescale>") == 1 and bar.count(">Timescale…</a>") == 1, page
    script = server_mod.load_assets()["lodestar_studio.js"][0].decode("utf-8")
    assert "timescale: 1, percent: 1 };" in script  # the live verb (lead note: the next one joined)


# ── the record: format 9 only with a choice ───────────────────────────────────────────────────

#: The format and the digest (sha256, 16 hex) of the record the RELEASED 2.9.0 writes of each
#: session: a Timeline on each base, plain, with a colour and a hand item, and with a background
#: beside them; and every session of ``test_lodestar_record_pieces`` (the module docstring).
RECORDS_OF_2_9_0: dict[str, tuple[int, str]] = {
    "1 plain": (1, "8e182babbc58f4ba"),
    "1 both": (6, "448c2d8d90a025f0"),
    "1 ground": (7, "e6aa9201fd002dc9"),
    "2 plain": (2, "69366e29a6312b4f"),
    "2 both": (6, "282734dbf905812c"),
    "2 ground": (7, "0f2b96dff63ec3d4"),
    "4 plain": (4, "f08ca2c191685ce9"),
    "4 both": (6, "1d499c173515d38a"),
    "4 ground": (7, "9dddd09186fc107c"),
    "5 plain": (5, "47978cecc1dc1141"),
    "5 both": (6, "006ec414785dda82"),
    "5 ground": (7, "07ae85e2ec923866"),
    "timeline": (8, "ab7ad080266ba239"),
    "windowed": (8, "a2dc765556103da2"),
    "several": (8, "0d553800647f0ecc"),
    "second-only": (8, "946507806eb8770e"),
    "compare": (8, "aa7f1afeebdf9bac"),
    "prior-only": (8, "a28e4c6104568a08"),
    "swapped": (8, "7cbb3e31d67681c7"),
    "dressed": (8, "54f8b432147814de"),
    "dressed-pair": (8, "4037663f325b656b"),
    "unread": (8, "a8a3abbf820aa5c9"),
    "unread-prior": (8, "3754b96113647426"),
}


#: The sessions of those that select a summary with a finished part.
WITH_SUMMARIES = {"timeline", "windowed", "several", "second-only", "compare", "prior-only"}
WITH_SUMMARIES |= {"swapped", "dressed", "dressed-pair", "unread", "unread-prior"}


def _session(name: str) -> tuple[LodestarState, str]:
    """A session of :data:`RECORDS_OF_2_9_0`, made afresh, and its page."""
    if name in rp.SESSIONS:
        page, make, *_rest = rp.SESSIONS[name]
        return make(), page
    base, what = name.split()
    st = based_on(int(base))
    lane = dress(st, "both" if what == "ground" else what)
    if what == "ground":
        act(st, "grounds", lane1=lane, ground1="White")
    return st, "timeline"


def _without_summaries_parts(rec: dict[str, Any], st: LodestarState, page: str) -> dict[str, Any]:
    """The record with the done part of every summary taken off its row: the one thing a record of
    3.1.0 holds that 2.9.0's does not (lead note, 2026-12-28, ADR-0598; WAS the record as it is)."""
    bare = copy.deepcopy(rec)
    for slot, doc in rp._docs(st, page).items():
        tasks = doc.schedule.tasks if doc is not None and doc.schedule is not None else ()
        summaries = {str(t.uid) for t in tasks if t.summary}
        for row in bare["lists"][slot].get("values", []):
            if row[1] in summaries:
                del row[11:]
    return bare


@pytest.mark.parametrize("name", list(RECORDS_OF_2_9_0))
def test_a_session_without_a_choice_writes_2_9_0s_record_and_with_one_a_9(name: str) -> None:
    """No choice for THIS slide, even with one for the other: 2.9.0's record, byte for byte, but
    for the finished part of a summary (:func:`_without_summaries_parts`). With
    one: format 9, its ``base`` the lists' own, the choice, and nothing else of it moves."""
    st, page = _session(name)
    number, digest = RECORDS_OF_2_9_0[name]
    other = PAGES[page == "timeline"]
    for _ in range(2):
        was = record(st, page, "LODESTAR 2.9.0")
        bare = _without_summaries_parts(was, st, page)
        assert (bare != was) == (name in WITH_SUMMARIES)
        raw = sp.payload_bytes({"lodestar": bare})
        assert (was["format"], hashlib.sha256(raw).hexdigest()[:16]) == (number, digest)
        act(st, "timescale", other, **FYQM_FORM)
    act(st, "timescale", page, **FYQM_FORM)
    now = record(st, page, "LODESTAR 2.9.0")
    assert (now["format"], now["base"]) == (9, was.get("base", number))
    assert now["timescale"] == FYQM_RECORD
    skip = ("format", "base", "timescale")
    assert {k: v for k, v in now.items() if k not in skip} == {
        k: v for k, v in was.items() if k not in skip
    }


def test_the_number_is_the_largest_whatever_is_in_the_record() -> None:
    """9 before 8 before 7 before 6 (R: a slide with split tasks AND a choice written as an 8 is one
    2.9.0 opens, dropping the choice without a word)."""
    pieces = {"lists": {"list": {"pieces": [["2", "1", []]]}}}
    keys: dict[str, tuple[dict[str, Any], int]] = {
        "colours": ({"colours": [["A", "Rose"]]}, 6),
        "backgrounds": ({"backgrounds": [["A", "Grey"]]}, 7),
        "pieces": (pieces, 8),
        "timescale": ({"timescale": FYQM_RECORD}, 9),
    }
    for picked in range(16):
        on = [name for n, name in enumerate(keys) if picked >> n & 1]
        want = max([keys[name][1] for name in on], default=4)
        for order in (on, on[::-1]):
            rec: dict[str, Any] = {"format": 4}
            for name in order:
                rec.update(keys[name][0])
            sp.extend_record(rec, 4)
            assert (rec["format"], rec.get("base")) == (want, None if want == 4 else 4), on
    # lead note: the % complete's switch has joined the one tuple
    assert sp.VIEW_KEYS == ("timescale", "percent")


def test_each_rule_of_a_format_is_one_test_of_it() -> None:
    want = {6: (True, False, False), 7: (True, True, False), 8: (True, True, True)}
    want[9] = (True, True, True)
    for got in (1, 2, 4, 5, 6, 7, 8, 9, 10, True, None, "9", [9]):
        rec = {"format": got}
        said = sp.is_extended(rec), sp.may_hold_options(rec), sp.may_hold_pieces(rec)
        listed = isinstance(got, int) and not isinstance(got, bool) and got in want
        assert said == (want[got] if listed else (False,) * 3), got  # type: ignore[index]


# ── every way out and in ──────────────────────────────────────────────────────────────────────

#: Sessions with a choice, each through every carrier: every base bare and dressed, a Compare of
#: lists, and split tasks on one schedule, on several and on both sides of Compare.
TRIPS = (
    "1 plain", "2 ground", "4 both", "5 ground", "lists", "timeline", "dressed", "dressed-pair",
)  # fmt: skip


def _chosen(name: str) -> tuple[LodestarState, str]:
    st, page = (both(), "compare") if name == "lists" else _session(name)
    assert act(st, "timescale", page, **FYQM_FORM).label
    return st, page


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("name", TRIPS)
def test_a_choice_comes_back_through_every_door(name: str, kind: str) -> None:
    """The choice, beside everything else the file holds, and the restore says so by the slide's
    name. A deck that lost its record keeps the choice, and says that its stops are gone exactly
    when it had any: a 9 does not say so by its number."""
    st, page = _chosen(name)
    data, ctype = carried(exports(st, page), kind)
    other = PAGES[page == "timeline"]
    back, got = _restore(data, ctype)
    assert got.label == f"Restored from export.{ctype}", got.toast
    assert held(back, page) == FYQM and held(back, other) is None
    said = f" The file's timescale was applied to the {page.capitalize()} slide."
    assert got.toast.count(said) == 1
    assert back.onepager_lane_grounds == st.onepager_lane_grounds
    assert back.onepager_lane_colours == st.onepager_lane_colours
    assert back.onepager_manual == st.onepager_manual
    if kind == "stripped":
        assert got.toast.count(rp.LOST) == (name in rp.SESSIONS)
    else:
        assert rp.LOST not in got.toast
        mine, theirs = record(st, page), record(back, page)
        if name not in rp.SESSIONS:  # an Excel list's blank last cells do not cross a workbook
            mine, theirs = ({**r, "lists": None} for r in (mine, theirs))
        assert theirs == mine


def test_the_decks_title_says_split_only_beside_a_choice() -> None:
    """An 8 says it by its number, and its Title keeps 2.9.0's bytes."""
    st, _page = _session("timeline")
    title = oa._record(st, "onepager", GEN)
    assert not isinstance(title, str)
    assert title[1]["format"] == 8 and {"split", "timescale"}.isdisjoint(title[1])
    act(st, "timescale", **FYQM_FORM)
    title = oa._record(st, "onepager", GEN)
    assert not isinstance(title, str)
    assert (title[1]["format"], title[1]["split"]) == (9, True)
    assert title[1]["timescale"] == FYQM_RECORD
    plain, _page = _chosen("2 plain")
    title = oa._record(plain, "onepager", GEN)
    assert not isinstance(title, str) and "split" not in title[1]


def test_a_restore_touches_its_own_slide_and_says_what_it_did() -> None:
    """R-A195-4, both ways round. A file that chose none puts ITS slide back to the usual timeline
    and says so where that undid a choice; undo gives it back."""
    weeks = {"row1": "months:long", "row2": "weeks:long", "row3": ""}
    for page in PAGES:
        other = PAGES[page == "timeline"]
        plain = exports(both(), page)["pdf"]
        into = both()
        act(into, "timescale", page, **weeks)
        act(into, "timescale", other, **FYQM_FORM)
        mine = held(into, page)
        back, got = _restore(plain, "pdf", into)
        assert held(back, page) is None and held(back, other) == FYQM
        assert got.toast.endswith(
            f" The {page.capitalize()} slide is back to the usual timeline, years over months: "
            "the file chose no timescale for it."
        )
        back.history.undo(back)
        assert held(back, page) == mine
        # ...and into a slide that chose none it says nothing new
        _back, quiet = _restore(plain, "pdf", both())
        assert "timescale" not in quiet.toast and "timeline," not in quiet.toast


def test_a_session_without_the_setting_restores_as_before() -> None:
    """Lane S restores onto minimal sessions: the choice has nowhere to go, and nothing breaks."""

    @dataclasses.dataclass
    class Small:
        onepager: Any = None
        onepager_title: str = ""
        onepager_window: Any = None
        onepager_links: Any = ()
        onepager_today: Any = None
        onepager_risks: Any = None
        unclassified: bool = False

    st, _page = _chosen("2 plain")
    small = Small()
    got = sp.restore_payload(small, sp.build_payload(st, "timeline", program=GEN))
    assert small.onepager is not None and "timescale" not in got.message
    assert not hasattr(small, "onepager_timescale")
    assert "timescale" not in record(small)


# ── refused: the record ───────────────────────────────────────────────────────────────────────

NOT_ONE = "the record's timescale is not one an export writes"
NO_YEARS = "the record's timescale does not say whether its years are calendar or fiscal"
YM = [["years", "long"], ["months", "short"]]


def _scale(rows: Any, years: Any = "calendar") -> dict[str, Any]:
    return {"timescale": {"rows": rows, "years": years}}


#: ``id -> (change to a good format-9 record, keys dropped, the refusal's words)``.
BENT: dict[str, tuple[dict[str, Any], tuple[str, ...], str]] = {
    "null": ({"timescale": None}, (), NOT_ONE),
    "a-list": ({"timescale": YM}, (), NOT_ONE),
    "a-month-beside-it": ({"timescale": {**FYQM_RECORD, "first_month": 7}}, (), NOT_ONE),
    "no-years": ({"timescale": {"rows": YM}}, (), NOT_ONE),
    "no-rows": (_scale([]), (), "the record's timescale has no row"),
    "rows-no-list": (_scale("years:long"), (), "the record's timescale has no row"),
    "four-rows": (
        _scale([["years", "long"], ["halves", "long"], ["quarters", "long"], ["months", "long"]]),
        (),
        "the record's timescale has more than 3 rows",
    ),
    "a-null-row": (
        _scale([["years", "long"], None]),
        (),
        "row 2 of the record's timescale is missing",
    ),
    "an-unknown-unit": (
        _scale([["hours", "long"]]),
        (),
        "row 1 of the record's timescale is not one this program knows",
    ),
    "the-example-text": (
        _scale([["years", "2027"]]),
        (),
        "row 1 of the record's timescale is not one this program knows",
    ),
    "another-units-form": (
        _scale([["years", "long"], ["weeks", "letter"]]),
        (),
        "row 2 of the record's timescale is not one this program knows",
    ),
    "a-row-of-three": (
        _scale([["years", "long", "x"]]),
        (),
        "row 1 of the record's timescale is not one this program knows",
    ),
    "a-row-of-objects": (
        _scale([[{}, []]]),
        (),
        "row 1 of the record's timescale is not one this program knows",
    ),
    "a-unit-twice": (
        _scale([["years", "long"], ["years", "short"]]),
        (),
        "the record's timescale shows one unit twice",
    ),
    "the-longest-below": (
        _scale([["months", "long"], ["years", "short"]]),
        (),
        "the record's timescale does not put the longest unit on top",
    ),
    "the-usual-rows": (
        _scale(YM),
        (),
        "the record's timescale is the usual one, which is no choice",
    ),
    "a-month-for-years": (_scale(YM, 10), (), NO_YEARS),
    "true-for-years": (_scale(YM, True), (), NO_YEARS),
    "a-list-for-years": (_scale(YM, ["fiscal"]), (), NO_YEARS),
    "an-empty-9": (
        {},
        ("timescale",),
        "the record is format 9 but carries nothing only format 9 carries",
    ),
    "under-8": (
        {"format": 8},
        (),
        "the record is format 8 but carries a chosen timescale, which only format 9 carries",
    ),
    "under-2": (
        {"format": 2},
        ("base", "colours", "backgrounds"),
        "the record is format 2 but carries a chosen timescale, which only format 9 carries",
    ),
    "no-base": (
        {},
        ("base",),
        "the record is format 9 but names no format of its lists this program reads",
    ),
    "base-8": (
        {"base": 8},
        (),
        "the record is format 9 but names no format of its lists this program reads",
    ),
    "base-9": (
        {"base": 9},
        (),
        "the record is format 9 but names no format of its lists this program reads",
    ),
    # a 9 is held to every earlier format's own rules
    "a-bent-colour-in-a-9": (
        {"colours": [["Dallas", "Pink"]]},
        (),
        "the record names a swimlane colour this program does not know",
    ),
    "a-bent-background-in-a-9": (
        {"backgrounds": [["Dallas", "Black"]]},
        (),
        "the record names a swimlane background this program does not know",
    ),
    "push-on-a-9-timeline": (
        {"push": True},
        (),
        "the record switches “Pushed by / Why” on for a Timeline, which has none",
    ),
    "later-than-any": (
        {"format": 10},
        (),
        "the record is format 10; this program reads formats 1, 2, 4, 5, 6, 7, 8 and 9",
    ),
}


def _good() -> dict[str, Any]:
    st = both()
    act(st, "colours", lane1="Dallas", colour1="Rose")
    act(st, "grounds", lane1="Dallas", ground1="Grey")
    act(st, "timescale", **FYQM_FORM)
    return record(st)


def test_the_unbent_record_is_read() -> None:
    rec = _good()
    assert (rec["format"], rec["base"]) == (9, 2)
    assert sp.parse_payload(sp.payload_bytes({"lodestar": rec}))["lodestar"] == rec


@pytest.mark.parametrize("bent", list(BENT))
def test_a_record_no_export_writes_is_refused_by_name(bent: str) -> None:
    """At the record's own door, and through the deck's: the session is untouched."""
    change, drop, said = BENT[bent]
    rec = {k: v for k, v in {**_good(), **change}.items() if k not in drop}
    raw = sp.payload_bytes({"lodestar": rec})
    with pytest.raises(sp.PayloadError) as err:
        sp.parse_payload(raw)
    assert str(err.value).startswith(said), str(err.value)
    into = both()
    before = capture(into)
    back, got = _restore(rp._deck_with(raw), "pptx", into)
    assert got.label is None and got.toast.startswith(f"Nothing restored from export.pptx: {said}")
    assert capture(back) == before


def _pieces_in_a_9(change: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
    st, page = _chosen("timeline")
    rec = copy.deepcopy(record(st, page))
    change(rec)
    return rec


def test_the_rules_of_split_tasks_hold_in_a_9(monkeypatch: pytest.MonkeyPatch) -> None:
    """The cap (which an 8 alone was held to), the slot rule, and a list's own; and a 9 with no
    split task at all is a good one."""
    rec = _pieces_in_a_9(lambda _rec: None)
    sp.check_format(rec)
    monkeypatch.setattr(sp, "MAX_PIECES", sp.pieces_in(rec) - 1)
    with pytest.raises(sp.PayloadError, match="pieces of work"):
        sp.check_format(rec)
    monkeypatch.undo()
    lists = rec["lists"]["list"]
    with pytest.raises(sp.PayloadError, match="was not derived from a schedule"):
        sp.check_format({**rec, "base": 2, "lists": {"list": {"pieces": lists["pieces"]}}})
    none = {**rec, "lists": {"list": {k: v for k, v in lists.items() if k != "pieces"}}}
    sp.check_format(none)
    into = LodestarState()
    bad = copy.deepcopy(rec)
    bad["lists"]["list"]["pieces"][0][2].reverse()
    before = capture(into)
    back, got = _restore(rp._deck_with(sp.payload_bytes({"lodestar": bad})), "pptx", into)
    assert got.label is None and "are out of order" in got.toast and capture(back) == before


# ── refused: the workbook ─────────────────────────────────────────────────────────────────────

ROW = "row {} of the record's timescale is {}"
#: ``id -> ({settings line: its new text, None for a line deleted}, the refusal's words)``.
BENT_LINES: dict[str, tuple[dict[str, str | None], str]] = {
    **{
        f"row {n} deleted": ({f"timescale row {n}": None}, ROW.format(n, "missing"))
        for n in (1, 2, 3)
    },
    "years deleted": ({"timescale years": None}, NO_YEARS),
    "a row unknown": ({"timescale row 2": "Qtr 1"}, ROW.format(2, "not one this program knows")),
    "a row blank": ({"timescale row 2": ""}, ROW.format(2, "")),
    "a hole": ({"timescale row 1": "not shown"}, ROW.format(1, "not one this program knows")),
    "none shown": (
        {f"timescale row {n}": "not shown" for n in (1, 2, 3)},
        "the record's timescale has no row",
    ),
    "a unit twice": (
        {"timescale row 2": "months:long"},
        "the record's timescale shows one unit twice",
    ),
    "years a month": ({"timescale years": "October"}, NO_YEARS),
    # lead note: refused as "nothing only format 9 carries" while the timescale was a 9's one key;
    # now every 9 holds the lines (R-A195-17), so the first one gone is named
    "all four deleted": (
        {**{f"timescale row {n}": None for n in (1, 2, 3)}, "timescale years": None},
        ROW.format(1, "missing"),
    ),
    "a smaller format": (
        {"format": "7"},
        "the record is format 7 but carries a chosen timescale, which only format 9 carries",
    ),
}


def _workbook(change: dict[str, str | None]) -> bytes:
    """The export workbook of :func:`_good`'s session, its settings sheet's lines changed."""
    tables = sp.payload_tables({"lodestar": _good()})
    assert set(change) <= {row[0] for row in tables[0].rows}, "a line the sheet has"
    lines = tuple((k, change.get(str(k), v)) for k, v in tables[0].rows)
    kept = tuple(line for line in lines if line[1] is not None)
    return render_xlsx(TableSet("x", (dataclasses.replace(tables[0], rows=kept), *tables[1:])))


def test_the_workbook_holds_four_fixed_lines_and_the_plain_one_none() -> None:
    lines = dict(sp.payload_tables({"lodestar": _good()})[0].rows)
    assert {k: v for k, v in lines.items() if str(k).startswith("timescale")} == {
        "timescale row 1": "years:long",
        "timescale row 2": "quarters:long",
        "timescale row 3": "months:short",
        "timescale years": "fiscal",
    }
    one = {**_good(), **_scale([["days", "short"]])}
    lines = dict(sp.payload_tables({"lodestar": one})[0].rows)
    assert [lines[k] for k in ("timescale row 2", "timescale row 3")] == ["not shown"] * 2
    plain = dict(sp.payload_tables({"lodestar": record(both())})[0].rows)
    assert not [k for k in plain if "timescale" in str(k)]
    for change in ({}, {"timescale row 3": "not shown"}):  # the control: these lines read back
        back, got = _restore(_workbook(change), "xlsx")
        assert got.label, got.toast
        want = FYQM.rows[:2] if change else FYQM.rows
        assert held(back, "timeline") == ot.Timescale(want, True)


@pytest.mark.parametrize("bent", list(BENT_LINES))
def test_a_workbook_whose_timescale_was_edited_is_refused_by_name(bent: str) -> None:
    """...by the restore; a LIST slot only recognises the export and says where to drop it, as
    ever: LODESTAR's, and POLARIS²'s, whose slot is the only door of its own (it has no restore)."""
    change, said = BENT_LINES[bent]
    data = _workbook(change)
    into = both()
    before = capture(into)
    back, got = _restore(data, "xlsx", into)
    assert got.label is None and got.toast.startswith(f"Nothing restored from export.xlsx: {said}")
    assert capture(back) == before
    for st in (LodestarState(), SessionState()):
        oa.load_list(st, "export.xlsx", data, max_bytes=20 << 20)
        assert st.onepager is None and "is a Marco export, not a list" in (st.onepager_msg or "")


@pytest.mark.parametrize("kind", ["pptx", "pdf", "xlsx"])
def test_a_list_slot_refuses_a_format_9_export_by_name(kind: str) -> None:
    st, page = _chosen("2 plain")
    data = exports(st, page)[kind]
    lodestar, polaris = LodestarState(), SessionState()
    for into in (lodestar, polaris):
        oa.load_list(into, f"export.{kind}", data, max_bytes=20 << 20)
        assert into.onepager is None and into.onepager_timescale is None
        assert into.onepager_is_error and "not a list — drop it on" in (into.onepager_msg or "")
    assert lodestar.onepager_msg == polaris.onepager_msg


# ── refused: a deck that lost its record ──────────────────────────────────────────────────────

UNFIT = "the deck's Title names a format its settings are not in"
MARKED = "the deck's Title marks split tasks in a way no export does"
#: ``id -> (session, change to its Title's settings, keys dropped, the refusal's words)``.
TITLES: dict[str, tuple[str, dict[str, Any], tuple[str, ...], str]] = {
    "an 8 that chose": ("timeline", {"format": 8}, ("split",), UNFIT),
    "a 7 that chose": ("2 plain", {"format": 7}, (), UNFIT),
    "a 9 that chose nothing": ("2 plain", {}, ("timescale",), UNFIT),
    "a 9 that chose nothing, with splits": ("timeline", {}, ("timescale",), UNFIT),
    "a bent choice": ("2 plain", _scale([["years", "2027"]]), (), ROW.format(1, "not one")),
    "the usual rows": ("2 plain", _scale(YM), (), "the record's timescale is the usual one"),
    "split said wrong": ("timeline", {"split": "yes"}, (), MARKED),
    "split said off": ("2 plain", {"split": False}, (), MARKED),
    "a later format": ("2 plain", {"format": 10}, (), "the record is format 10; this program"),
    # a deck's Title reaches the restore without the record's own door: the pair rule is held there
    "pushed by, on two lists": (
        "lists",
        {"push": True},
        (),
        "the record switches “Pushed by / Why”",
    ),
}


@pytest.mark.parametrize("bent", list(TITLES))
def test_a_title_no_export_writes_is_refused_by_name(bent: str) -> None:
    name, change, drop, said = TITLES[bent]
    st, page = _chosen(name)
    deck = exports(st, page)["pptx"]
    into = both()
    before = capture(into)
    back, got = _restore(_title(deck, change, drop), "pptx", into)
    assert got.label is None and got.toast.startswith(f"Nothing restored from export.pptx: {said}")
    assert capture(back) == before
    whole, fine = _restore(_title(deck, {}), "pptx")  # the control: the Title as it was written
    assert fine.label and held(whole, page) == FYQM


def test_a_split_mark_beside_no_choice_is_refused() -> None:
    st, page = _session("timeline")
    _back, got = _restore(_title(exports(st, page)["pptx"], {"split": True}), "pptx")
    assert got.label is None and MARKED in got.toast


# ── what the released programs do with a format 9 ─────────────────────────────────────────────

#: What each RELEASED program says of a format-9 export, whole or stripped of its record (the module
#: docstring): every one of :data:`TRIPS` on the four carriers, 32 of 32 files on each program, no
#: label, its session untouched.
REFUSED_BY = {
    "2.9.0": ((1, 2, 4, 5, 6, 7, 8), "1, 2, 4, 5, 6, 7 and 8"),
    "2.8.1": ((1, 2, 4, 5, 6, 7), "1, 2, 4, 5, 6 and 7"),
}


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("released", list(REFUSED_BY))
def test_the_released_programs_refuse_a_format_9_by_name(
    released: str, kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A SIMULATION of each reader — this tree's with its formats — says the sentence the released
    archive was measured to say."""
    formats, said = REFUSED_BY[released]
    st, page = _chosen("dressed")
    data, ctype = carried(exports(st, page), kind)
    monkeypatch.setattr(sp, "FORMATS", formats)
    back, got = _restore(data, ctype)
    assert got.label is None and back.onepager is None
    assert got.toast == (
        f"Nothing restored from export.{ctype}: the record is format 9; this program reads "
        f"formats {said}."
    )


def test_the_words_an_analyst_reads_are_plain_and_name_no_release() -> None:
    said = [v for k, v in vars(la).items() if k.startswith("_SCALE_") and isinstance(v, str)]
    assert len(said) == 9  # lead note: two sentences of R-A195-33: a row left out, none drawn
    for text in (*said, sp.SCALE_RESTORED, sp.SCALE_DEFAULT):
        assert not re.search(r"\d\.\d|format|snapshot|tier", text), text
