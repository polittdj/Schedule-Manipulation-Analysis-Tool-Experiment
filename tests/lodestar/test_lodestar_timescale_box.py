"""LODESTAR 2.10: Format ▸ Timescale, the box that chooses the rows above the swimlanes, as the
page SERVES it (lead A195's rulings R-A195-2, -4, -5, -13 and -15). What a browser does with it is
``test_lodestar_timescale_box_browser.py``'s; what the choice is, ``test_lodestar_timescale.py``'s.

* On both pages, while a slide is drawn, each page's own choice; Top, Middle and Bottom row and
  "Years run"; "Back to the usual timeline" always there. Two rows stand as Top and Bottom.
* The box posts what it shows: pressing Apply on it as served changes nothing.
* Under a row the slide could not show as asked: what became of it, in the words of the page's own
  notes. A refusal is on the page's banner AND in the box, once; no other refusal is in the box.
  It leaves the lists as they were set, and the box says that they are not applied (R-A195-32).

THE ORACLES are typed here: every entry of the lists, every sentence.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import re
from typing import Any

import pytest
import test_lodestar_hand_items as hand
import timescale_kit as kit
from schedule_page import NoScriptReader, PageForm, PageView, Server, text_of
from test_lodestar_timescale import FYQM, FYQM_FORM, REFUSALS, both, held

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager_tiers as ot
from schedule_forensics.web import lodestar_studio
from schedule_forensics.web.lodestar_history import capture

TODAY = dt.date(2026, 12, 20)
PAGES = ("timeline", "compare")
ROUTE = {"timeline": "/onepager/timescale", "compare": "/onepager-compare/timescale"}
act = hand.act

LINE = (
    "The rows above the swimlanes. The Timeline and the Compare each keep their own. The longest "
    "unit is always on top. Months, weeks and days follow the calendar. Weeks start on Sunday."
)
# lead note: R-A195-26: the second sentence is new, because the usual timeline shortens its months.
USUAL = (
    "This is the usual timeline. Its months shorten to one letter by themselves when they have to."
)
UNSENT = "These choices are not on the slide yet. Change them as you like, then press Apply."
ON_APPLY = "A choice in these lists is on the slide only after you press Apply."
#: Each row's entries, typed: ``(what is posted, what is read)``.
ROWS = [
    ("", "Not shown"),
    ("years:long", "Years: 2027"),
    ("years:short", "Years: '27"),
    ("halves:long", "Half years: 1st Half"),
    ("halves:short", "Half years: H1"),
    ("quarters:long", "Quarters: Qtr 1"),
    ("quarters:short", "Quarters: Q1"),
    ("months:long", "Months: January"),
    ("months:short", "Months: Jan"),
    ("months:letter", "Months: J"),
    ("weeks:long", "Weeks: Jan 3"),
    ("weeks:short", "Weeks: 1/3"),
    ("days:long", "Days: Mon 4"),
    ("days:short", "Days: 4"),
]
FISCAL_ROWS = [
    ROWS[0],
    ("years:long", "Years: FY2027"),
    ("years:short", "Years: FY27"),
    *ROWS[3:],
]
RUNS = [
    ("calendar", "January to December (calendar years)"),
    # lead note: R-A195-26: the longer entry was cut off in the closed list; its tail is under it.
    ("fiscal", "October to September (fiscal years)"),
]


def view(st: LodestarState, page: str) -> PageView:
    """The page as a browser with scripting off reads it (it takes the one-shot banner)."""
    text = lodestar_studio.studio_page(st, st.history, page, TODAY, TODAY)
    reader = NoScriptReader()
    reader.feed(text)
    reader.close()
    return PageView(text, reader)


def the_form(got: PageView, page: str) -> PageForm:
    (form,) = [f for f in got.forms if f.action == ROUTE[page]]
    return form


def shown(got: PageView, page: str) -> dict[str, str]:
    """What the four lists show."""
    out = {}
    for c in the_form(got, page).controls:
        if c.tag == "select":
            (value,) = [v for v, _label, selected, _off in c.options if selected]
            out[c.name] = value
    return out


def on_the_slide(got: PageView, page: str) -> dict[str, str]:
    """What each list says the slide holds."""
    lists = [c for c in the_form(got, page).controls if c.tag == "select"]
    return {c.name: c.attrs["data-ls-held"] for c in lists}


def off(got: PageView, ident: str) -> bool:
    """Whether the box's line ``ident`` is served hidden."""
    return " hidden" in got.block(ident, "div").split(">")[0]


def box(got: PageView) -> str:
    return got.block("lsPaneTimescale", "div")


# ── what it is ────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("page", PAGES)
def test_the_box_with_no_choice_shows_the_usual_rows_and_says_so(page: str) -> None:
    st = both()
    act(st, "timescale", PAGES[page == "timeline"], **FYQM_FORM)  # the other slide's is not this's
    got = view(st, page)
    assert shown(got, page) == {
        "row1": "years:long",
        "row2": "",
        "row3": "months:short",
        "years": "calendar",
    }
    form = the_form(got, page)
    lists = [c for c in form.controls if c.tag == "select"]
    assert [[(v, label) for v, label, _s, _o in c.options] for c in lists] == [ROWS] * 3 + [RUNS]
    # lead note: R-A195-32: the lists carried ``data-ls-auto`` (each sent itself). None does now.
    assert not any("data-ls-auto" in c.attrs for c in lists)
    assert on_the_slide(got, page) == shown(got, page)
    labels = re.findall(r'<label class="aismat-label" for=(\w+)>([^<]*)</label>', box(got))
    assert labels == [
        ("lsRow1", "Top row"),
        ("lsRow2", "Middle row"),
        ("lsRow3", "Bottom row"),
        ("lsYearsRun", "Years run"),
    ]
    assert [c.attrs["id"] for c in lists] == [ident for ident, _words in labels]
    buttons = [
        (c.label, c.value, "data-ls-nojs" in c.attrs) for c in form.controls if c.tag == "button"
    ]
    # lead note: R-A195-32: Apply was for a page without scripting only (``data-ls-nojs``).
    assert buttons == [("Apply", "apply", False), ("Back to the usual timeline", "default", False)]
    lines = re.findall(r'<div class="?ls-(?:fine|warnline)[^>]*>(.*?)</div>', box(got))
    # lead note: R-A195-32: the third line is new, and hidden until a list says something else.
    # lead note: stage 5: the fourth is new, for a page without scripting, where nothing can show
    # the third when the browser's Back puts choices into the lists.
    assert [text_of(x) for x in lines] == [LINE, USUAL, UNSENT, ON_APPLY]
    assert off(got, "lsTimescaleUnsent") and not off(got, "lsTimescaleUsual")
    # a screen reader says the third by itself when it appears
    assert " role=status" in got.block("lsTimescaleUnsent", "div").split(">")[0]
    assert " data-ls-nojs" in got.block("lsTimescaleOnApply", "div").split(">")[0]


@pytest.mark.parametrize("page", PAGES)
def test_a_choice_is_shown_sorted_with_the_years_it_runs_by(page: str) -> None:
    st = both()
    act(st, "timescale", page, row1="months:short", row2="years:long", row3="quarters:long",
        years="fiscal")  # fmt: skip
    got = view(st, page)
    assert shown(got, page) == FYQM_FORM
    lists = [c for c in the_form(got, page).controls if c.tag == "select"]
    for c in lists[:3]:  # what a fiscal year is written like
        assert [(v, label) for v, label, _s, _o in c.options] == FISCAL_ROWS
    assert USUAL not in box(got) and "Back to the usual timeline" in box(got)
    # what a fiscal year is named for is under the list, whole
    assert text_of(got.block("lsYearsRunNote", "div")) == "FY2027 ends September 30, 2027."
    assert "aria-describedby" in lists[3].attrs
    act(st, "timescale", page, years="calendar")
    assert "lsYearsRunNote" not in box(view(st, page))


@pytest.mark.parametrize(
    ("rows", "want"),
    [
        (("weeks:long",), ("weeks:long", "", "")),
        (("weeks:long", "years:short"), ("years:short", "", "weeks:long")),
        (
            ("days:short", "years:long", "months:letter"),
            ("years:long", "months:letter", "days:short"),
        ),
    ],
    ids=["one", "two", "three"],
)
def test_the_rows_stand_from_the_top_and_apply_on_the_box_as_served_changes_nothing(
    rows: tuple[str, ...], want: tuple[str, str, str]
) -> None:
    """...for one, two and three rows, on the usual timeline too: with scripting off, Apply posts
    every list as it stands, and that is what is held."""
    s = Server.start()
    try:
        act(s.state, "example")
        for chosen in (False, True):
            if chosen:
                sent = dict(zip(("row1", "row2", "row3"), (*rows, "", ""), strict=False))
                act(s.state, "timescale", **sent)
                assert shown(s.page("timeline"), "timeline") == {
                    **dict(zip(("row1", "row2", "row3"), want, strict=True)),
                    "years": "calendar",
                }
            before, steps = capture(s.state), s.state.history.labels()
            form = the_form(s.page("timeline"), "timeline")
            (press,) = [c for c in form.controls if c.label == "Apply"]
            body = form.body(press)
            assert s.press(ROUTE["timeline"], dict(body)) == "/onepager#lsTimescale"
            assert capture(s.state) == before and s.state.history.labels() == steps
    finally:
        s.close()


def test_there_is_no_box_where_no_slide_is_drawn() -> None:
    """...and no entry: nothing loaded, half a pair, and a date window that holds nothing."""
    half = LodestarState()
    act(half, "example")
    empty = both()
    for page in PAGES:
        act(empty, "window", page, start="2001-01-01", end="2001-02-01")
    for st, page in (
        (LodestarState(), "timeline"),
        (LodestarState(), "compare"),
        (half, "compare"),
        (empty, "timeline"),
        (empty, "compare"),
    ):
        assert "imescale" not in view(st, page).block("lsBar", "div"), page
    assert "imescale" in view(half, "timeline").block("lsBar", "div")


# ── what became of a row ──────────────────────────────────────────────────────────────────────


def notes_under(got: PageView, page: str) -> dict[str, str]:
    """``{a list's name: the sentence it is described by}``, each standing right under its list
    and before the next."""
    out = {}
    text = box(got)
    for c in the_form(got, page).controls:
        ident = c.attrs.get("aria-describedby", "")
        if ident and c.name.startswith("row"):
            note = got.block(ident, "div")
            at = text.index(note)
            nxt = text.find("<select", text.index(f'name="{c.name}"'))
            assert text.index(f'name="{c.name}"') < at < nxt, ident
            out[c.name] = text_of(note)
    assert len(re.findall(r"id=lsRow\dNote", text)) == len(out)
    return out


LONG = "Months are not shown. This slide covers 11 years and 5 months. Months written “Jan” fit up "
LONG += "to 5 years, and written “J” up to 10 years. Quarters fit."


@pytest.mark.parametrize("name", ["the long list", "the long pair"])
def test_a_row_that_does_not_fit_is_said_under_its_own_list_and_stays_chosen(name: str) -> None:
    st, _plain, _deck = kit.built(name)
    page = kit.DECKS[name][0]
    got = view(st, page)
    assert shown(got, page)["row3"] == "months:short"
    said = notes_under(got, page)
    assert list(said) == ["row3"]
    if page == "timeline":
        assert said["row3"] == LONG
    # the page's own note, word for word but for the "Timeline:" the box has no need of
    (note,) = [n for n in kit.built(name)[2].pages[0].notes if "months are not shown" in n]
    assert "Timeline: " + said["row3"][0].lower() + said["row3"][1:] == note


def test_each_row_has_its_own_sentence_and_a_choice_that_draws_nothing_says_so() -> None:
    st = both()
    act(st, "timescale", row1="years:long", row2="halves:long", row3="weeks:long")
    said = notes_under(view(st, "timeline"), "timeline")
    assert list(said) == ["row3"] and said["row3"].startswith("Weeks are not shown. This slide")
    four = kit._window(kit._long_one, "timeline", "2022-01-01", "2025-12-31")
    act(four, "timescale", row1="years:long", row2="months:long", row3="days:long")
    said = notes_under(view(four, "timeline"), "timeline")
    assert list(said) == ["row2", "row3"]
    assert said["row2"].startswith("Months are written “Jan”. “January” fits a slide of up to ")
    assert said["row3"].startswith("Days are not shown. This slide")
    act(st, "timescale", row1="weeks:long", row2="days:long", row3="")
    said = notes_under(view(st, "timeline"), "timeline")
    assert list(said) == ["row1"]  # both, once, under the first of them
    assert said["row1"].startswith("Weeks and days are not shown, so the usual timeline is drawn.")
    assert USUAL not in box(view(st, "timeline"))  # a choice is held, whatever is drawn


def test_the_box_says_a_true_limit_and_how_to_have_the_rows() -> None:
    """R-A195-28 on verifier 2's own case: the long list, quarters over months, a window of nine
    years. "Months written “J” fit up to 10 years" stood there, and neither row on the slide."""
    nine = kit._window(kit._long_one, "timeline", "2018-10-01", "2027-09-30")
    act(nine, "timescale", row1="quarters:short", row2="months:letter", row3="", years="fiscal")
    said = notes_under(view(nine, "timeline"), "timeline")
    assert said == {
        "row1": "Quarters and months are not shown, so the usual timeline is drawn. This slide "
        "covers 9 years. Quarters written “Q1 FY27” fit up to 7 years. Months written “J” fit up "
        "to 7 years. Half years fit. Quarters and months are missing only because no row above "
        "them carries the year. Show Years above them."
    }
    act(nine, "timescale", row1="quarters:short", row2="months:letter", row3="years:long")
    assert not notes_under(view(nine, "timeline"), "timeline")
    act(nine, "window", start="2018-10-01", end="2025-09-30")  # seven years, as it says
    act(nine, "timescale", row1="quarters:short", row2="months:letter", row3="", years="fiscal")
    assert not notes_under(view(nine, "timeline"), "timeline")


# ── refused ───────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("page", PAGES)
@pytest.mark.parametrize("which", list(REFUSALS))
def test_a_refusal_is_on_the_banner_and_in_the_box_once(which: str, page: str) -> None:
    """With scripting off the box stands over the start of the banner. The lists keep what was
    chosen, a word that is none of theirs apart; the other page says nothing; the next view of this
    one neither, and it shows what is held."""
    params, said = REFUSALS[which]
    st = both()
    act(st, "timescale", page, **params)
    other = view(st, PAGES[page == "timeline"])
    assert "lsTimescaleRefused" not in other.text and other.banner() != said
    got = view(st, page)
    assert got.banner() == said
    assert text_of(got.block("lsTimescaleRefused", "div")) == said
    assert got.block("lsTimescaleRefused", "div") in got.block("lsTimescale", "form")
    # lead note: R-A195-32: the lists showed what is held here; they keep what was chosen now.
    usual = {"row1": "years:long", "row2": "", "row3": "months:short", "years": "calendar"}
    assert on_the_slide(got, page) == usual
    offered = {name: {v for v, _label in RUNS if name == "years"} or {v for v, _l in ROWS}
               for name in usual}  # fmt: skip
    kept = usual | {k: v for k, v in params.items() if v in offered.get(k, ())}
    assert shown(got, page) == kept
    waiting = kept != usual
    assert off(got, "lsTimescaleUnsent") is not waiting and off(got, "lsTimescaleUsual") is waiting
    again = view(st, page)
    assert not again.banner() and "lsTimescaleRefused" not in again.text
    assert shown(again, page) == usual and off(again, "lsTimescaleUnsent")


def test_a_refusal_hides_what_is_said_of_a_row_its_list_no_longer_shows() -> None:
    four = kit._window(kit._long_one, "timeline", "2022-01-01", "2025-12-31")
    act(four, "timescale", row1="years:long", row2="months:long", row3="days:long", years="fiscal")
    act(four, "timescale", row3="months:short", years="calendar")
    got = view(four, "timeline")
    assert "Months are chosen for two rows" in got.block("lsTimescaleRefused", "div")
    assert not off(got, "lsRow2Note") and off(got, "lsRow3Note") and off(got, "lsYearsRunNote")
    said = {c.name for c in the_form(got, "timeline").controls if "aria-describedby" in c.attrs}
    assert said == {"row2"}


def test_a_refused_word_with_spaces_round_it_is_that_row_still() -> None:
    st = both()
    act(st, "timescale", row1=" years:short ", row2="years:long", years=" fiscal ")
    got = shown(view(st, "timeline"), "timeline")
    assert (got["row1"], got["row2"], got["years"]) == ("years:short", "years:long", "fiscal")


def test_a_refusal_is_not_the_other_pages_though_its_words_are() -> None:
    """Both slides refused in the same words, one after the other: the Timeline's box, viewed
    last, shows no choice that was made on Compare."""
    st = both()
    act(st, "timescale", "timeline", row2="years:short")
    act(st, "timescale", "compare", row1="years:short", row2="years:long", row3="")
    got = view(st, "timeline")
    assert got.banner() and shown(got, "timeline")["row3"] == "months:short"
    assert shown(view(st, "compare"), "compare")["row1"] == "years:short"


def test_no_other_refusal_and_no_good_news_is_said_in_the_box() -> None:
    """The same words are kept, so each of these comes after a refusal of the box itself."""
    for verb, params in (
        ("window", {"start": "2027-01-01", "end": "2026-01-01"}),
        ("grounds", {"action": "none"}),
        ("example", {}),
        ("timescale", FYQM_FORM),
    ):
        st = both()
        act(st, "timescale", row1="hours:long")
        assert view(st, "timeline").banner()
        act(st, verb, **params)
        got = view(st, "timeline")
        assert "lsTimescaleRefused" not in got.text, verb
        assert bool(got.banner()) == (verb != "timescale"), verb


def test_a_refusal_is_no_part_of_what_undo_restores() -> None:
    st = both()
    act(st, "timescale", **FYQM_FORM)
    act(st, "timescale", row1="hours:long")
    st.history.undo(st)
    got = view(st, "timeline")
    assert held(st, "timeline") is None and "lsTimescaleRefused" not in got.text


# ── the doors ─────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("page", PAGES)
def test_the_box_pressed_as_a_browser_without_scripting_does(page: str) -> None:
    """Every list set and Apply, then "Back to the usual timeline": the 303 lands on the box."""
    s = Server.start()
    try:
        for one in PAGES:
            act(s.state, "example", one)
        form = the_form(s.page(page), page)
        apply, back = form.buttons
        landing = ROUTE[page].replace("/timescale", "#lsTimescale")
        assert s.press(form.action, dict(form.body(apply)) | FYQM_FORM) == landing
        assert held(s.state, page) == FYQM and held(s.state, PAGES[page == "timeline"]) is None
        assert shown(s.page(page), page) == FYQM_FORM
        assert s.press(form.action, dict(form.body(back)) | FYQM_FORM) == landing
        assert held(s.state, page) is None
    finally:
        s.close()


def test_the_words_of_the_lists_come_from_the_one_table() -> None:
    assert ot.row_offers(False) == ROWS[1:] and ot.row_offers(True) == FISCAL_ROWS[1:]
    assert list(ot.YEARS_RUN.items()) == RUNS


def test_the_words_are_plain_and_name_no_release() -> None:
    st: Any = both()
    act(st, "timescale", **FYQM_FORM)
    model = lodestar_studio.timeline_model(st, TODAY, TODAY)
    words = text_of(lodestar_studio._timescale_section(st, model))
    assert not re.search(r"\d\.\d|format|snapshot|tier", words), words
    none = dataclasses.replace(model, deck=None, kind="window")
    assert lodestar_studio._timescale_section(st, none) == ""
