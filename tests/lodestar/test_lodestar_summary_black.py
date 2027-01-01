"""Marco 3.1.0 (ADR-0598): the dark part of a SUMMARY's bar. The operator, 2026-12-28: "If all of
the work to the left of the status date is updated properly the % complete of a summary task should
go up to the status date as well. If there are subtasks that have not been completed and have work
in the past then I would agree that the % complete would show to the left of the status date."

So a finished summary is dark whole; one in progress from its start to the file's status date, or
to the first day work under it was left undone; and one whose file does not say has none, and the
page names it. Until 3.0.0 a summary was never shaded.

THE ORACLES. The branches of the rule: dates typed by hand (:data:`CASES`), each expected part the
number of days counted on a calendar. The real files: ``percent_oracle.black``, which reads their
XML itself and finds a summary's tasks by OutlineNumber (the program: OutlineLevel). The two bars
the operator was shown: typed from the picture they confirmed. What is drawn: read back out of the
PowerPoint and the PDF."""

from __future__ import annotations

import html
import re
from dataclasses import replace
from functools import cache
from typing import Any

import percent_kit as pk
import pytest
import test_lodestar_hand_items as hand
import test_lodestar_record_pieces as rp
import timescale_kit as kit
from schedule_page import Server
from test_lodestar_lane_colours import _restore
from test_lodestar_options_marking import _exports
from test_lodestar_stopped_tasks import _DEFS, _WEEK, FLAG1, MAP, NS, TEXT1

from reports import percent_oracle as po
from reports import split_paint
from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web import lodestar_studio
from schedule_forensics.web.onepager import onepager_deck

STATUS = "2026-03-13T17:00:00"  # a Friday, 11 days after the bar's first day


def _at(day: int, clock: str = "08:00") -> str:
    return f"2026-03-{day:02d}T{clock}:00"


def task(uid: int, level: int, percent: int | None, first: int, last: int, **also: Any) -> str:
    """One task of March 2026, from 08:00 of ``first`` to 17:00 of ``last``. ``also``: any other
    field of the file, by its own name; one given as ``None`` is left out."""
    said = {
        "UID": uid,
        "ID": uid,
        "Name": f"Task {uid}",
        "OutlineLevel": level,
        "Start": _at(first),
        "Finish": _at(last, "17:00"),
        "PercentComplete": percent,
        **also,
    }
    fields = "".join(f"<{k}>{v}</{k}>" for k, v in said.items() if v is not None)
    return (
        f"<Task>{fields}"
        f"<ExtendedAttribute><FieldID>{TEXT1}</FieldID><Value>Build</Value></ExtendedAttribute>"
        f"<ExtendedAttribute><FieldID>{FLAG1}</FieldID><Value>1</Value></ExtendedAttribute></Task>"
    )


def phase(
    uid: int, level: int, percent: int | None, first: int = 2, last: int = 27, **a: Any
) -> str:
    """A summary: 2 to 27 March unless said, a bar of 25 days."""
    return task(uid, level, percent, first, last, **{"Summary": 1, **a})


def plan(*tasks: str, status: str | None = STATUS, bookings: str = "") -> bytes:
    dated = f"<StatusDate>{status}</StatusDate>" if status else ""
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {NS}><Name>plan</Name>'
        f"<StartDate>{_at(2)}</StartDate>{dated}<MinutesPerDay>480</MinutesPerDay>"
        f"<CalendarUID>1</CalendarUID><ExtendedAttributes>{_DEFS}</ExtendedAttributes>"
        f"<Calendars><Calendar><UID>1</UID><Name>Standard</Name><IsBaseCalendar>1</IsBaseCalendar>"
        f"<WeekDays>{_WEEK}</WeekDays></Calendar></Calendars><Tasks>{''.join(tasks)}</Tasks>"
        f"<Assignments>{bookings}</Assignments></Project>"
    ).encode()


def document(data: bytes) -> op.OnePagerDoc:
    return ls.document(sr.read_mspdi(data, "plan.xml"), MAP, source="plan.xml", digest="d")


DONE = task(2, 2, 100, 2, 6)
LATER = task(3, 2, 0, 16, 27)
#: In progress, worked to the status date and going on the next working day, as MS Project writes a
#: task brought up to date.
UP_TO_DATE = task(4, 2, 60, 9, 20, Stop=STATUS, Resume=_at(16))
WHOLE, NOTHING = 1.0, None
#: Work whose time in the file cannot be read: a block that is no date.
UNREADABLE = (
    "<Assignment><UID>1</UID><TaskUID>4</TaskUID><ResourceUID>-65535</ResourceUID><TimephasedData>"
    "<Type>2</Type><UID>1</UID><Start>soon</Start><Finish>later</Finish><Unit>2</Unit>"
    "<Value>PT8H0M0S</Value></TimephasedData></Assignment>"
)

#: What the case is -> (the file, the days of summary 1's bar that are dark, of how many; or
#: ``WHOLE`` or ``NOTHING``). Counted from 2 March: the 13th is day 11.
CASES: dict[str, tuple[bytes, Any]] = {
    "all up to date: the status date": (plan(phase(1, 1, 50), DONE, UP_TO_DATE, LATER), (11, 25)),
    "up to date and nothing finished": (plan(phase(1, 1, 50), UP_TO_DATE, LATER), (11, 25)),
    "its own Stop, the earliest under it, says nothing": (
        plan(phase(1, 1, 50, Stop=_at(6, "17:00"), Resume=_at(9)), DONE, UP_TO_DATE, LATER),
        (11, 25),
    ),
    "0 %": (plan(phase(1, 1, 0), task(3, 2, 0, 16, 27)), NOTHING),
    "no percent": (plan(phase(1, 1, None), DONE, LATER), NOTHING),
    "100 %": (plan(phase(1, 1, 100), DONE), WHOLE),
    "100 % and no status date": (plan(phase(1, 1, 100), DONE, status=None), WHOLE),
    "not started, and it should have been": (
        plan(phase(1, 1, 50), DONE, UP_TO_DATE, task(5, 2, 0, 10, 12)),
        (8, 25),
    ),
    "in progress, behind": (
        plan(phase(1, 1, 50), DONE, task(4, 2, 20, 3, 20, Stop=_at(5, "17:00"), Resume=_at(6))),
        (4, 25),
    ),
    "stopped, and moved past the status date": (
        plan(phase(1, 1, 50), DONE, task(4, 2, 20, 3, 27, Stop=_at(5, "17:00"), Resume=_at(23))),
        (11, 25),
    ),
    "no Resume: its Stop": (
        plan(phase(1, 1, 50), DONE, task(4, 2, 20, 3, 20, Stop=_at(5, "17:00"))),
        (3, 25),
    ),
    "a milestone left undone": (
        plan(phase(1, 1, 50), DONE, UP_TO_DATE, task(5, 2, 0, 10, 10, Milestone=1)),
        (8, 25),
    ),
    "a finished milestone": (
        plan(phase(1, 1, 50), UP_TO_DATE, task(5, 2, 100, 4, 4, Milestone=1)),
        (11, 25),
    ),
    "an inactive task is no work": (
        plan(phase(1, 1, 50), DONE, UP_TO_DATE, task(5, 2, 0, 3, 4, Active=0)),
        (11, 25),
    ),
    "under a summary under it": (
        plan(phase(1, 1, 50), DONE, phase(6, 2, 40, 3, 27), task(7, 3, 0, 10, 12), UP_TO_DATE),
        (8, 25),
    ),
    "the summary under it is no work of its own": (
        plan(phase(1, 1, 50), DONE, phase(6, 2, 0, 3, 27), task(7, 3, 0, 16, 27), UP_TO_DATE),
        (11, 25),
    ),
    "the next summary's task is not under it": (
        plan(phase(1, 1, 50), DONE, UP_TO_DATE, phase(8, 1, 0, 2, 27), task(9, 2, 0, 2, 4)),
        (11, 25),
    ),
    "the WBS says nothing": (
        plan(phase(1, 1, 50, WBS="A"), DONE, UP_TO_DATE, task(5, 1, 0, 3, 4, WBS="A.1")),
        (11, 25),
    ),
    "no further than its own finish": (
        plan(phase(1, 1, 90, 2, 10), DONE, task(4, 2, 60, 9, 27, Stop=STATUS, Resume=_at(16))),
        WHOLE,
    ),
    "left undone from its first hour": (plan(phase(1, 1, 50), task(3, 2, 0, 2, 4), DONE), NOTHING),
    "the status date is before it": (
        plan(phase(1, 1, 5, 16, 27), task(3, 2, 10, 16, 20, Stop=_at(16, "17:00"))),
        NOTHING,
    ),
    "no status date": (plan(phase(1, 1, 50), DONE, UP_TO_DATE, LATER, status=None), NOTHING),
    "a task in progress with neither date": (
        plan(phase(1, 1, 50), DONE, task(4, 2, 60, 9, 20)),
        NOTHING,
    ),
    "a Resume that is no date": (
        plan(phase(1, 1, 50), DONE, task(4, 2, 60, 9, 20, Stop=STATUS, Resume="soon")),
        NOTHING,
    ),
    "a task with no Start": (
        plan(phase(1, 1, 50), DONE, task(3, 2, 0, 16, 27, Start=None)),
        NOTHING,
    ),
    "a task whose work cannot be read": (
        plan(phase(1, 1, 50), DONE, UP_TO_DATE, bookings=UNREADABLE),
        NOTHING,
    ),
    "a FINISHED task whose work cannot be read": (
        plan(phase(1, 1, 50), task(4, 2, 100, 3, 4), LATER, bookings=UNREADABLE),
        (11, 25),
    ),
    # the four below: the independent check of 2026-12-28 (one untrue reason, three quiet mutants)
    "work not started that cannot be read begins at its Start": (
        plan(phase(1, 1, 50), DONE, task(4, 2, 0, 10, 20), LATER, bookings=UNREADABLE),
        (8, 25),
    ),
    "a milestone left undone with a length counts from its Start": (
        plan(phase(1, 1, 50), DONE, UP_TO_DATE, task(5, 2, 0, 10, 12, Milestone=1)),
        (8, 25),
    ),
    "one day long, two hours of nine done": (
        plan(phase(1, 1, 20, 13, 13), task(4, 2, 20, 13, 13, Stop=_at(13, "10:00"))),
        NOTHING,
    ),
    "one day long, seven hours of nine done": (
        plan(phase(1, 1, 80, 13, 13), task(4, 2, 80, 13, 13, Stop=_at(13, "15:00"))),
        WHOLE,
    ),
    "nothing under it": (plan(phase(1, 1, 50), task(3, 1, 0, 16, 27)), NOTHING),
    "a summary under it with nothing under IT": (
        plan(phase(1, 1, 50), DONE, phase(6, 2, 30, 3, 27, Stop=STATUS)),
        NOTHING,
    ),
    "the file marks it a milestone": (plan(phase(1, 1, 50, Milestone=1), DONE, LATER), NOTHING),
}


@pytest.mark.parametrize("case", list(CASES))
def test_the_dark_part_by_hand(case: str) -> None:
    data, want = CASES[case]
    (it,) = [i for i in document(data).items if i.uid == "1"]
    part = round(want[0] / want[1], 6) if isinstance(want, tuple) else want
    assert it.done_part == part
    (lay,) = op.build_deck([it], pk.TODAY, "t").pages
    (p,) = lay.items
    if part is None:
        assert p.progress_x is None and "progress" not in [e.kind for e in lay.legend]
    else:
        assert p.progress_x == pytest.approx(p.x0 + part * (p.x1 - p.x0), abs=1e-9)
        assert "progress" in [e.kind for e in lay.legend]


#: Why the page names it: the reasons a summary has no dark part though it is in progress.
WHY = {
    "no status date": ls.NO_STATUS_DATE,
    "a task in progress with neither date": ls.NOT_SAID_UNDER,
    "a Resume that is no date": ls.NOT_SAID_UNDER,
    "a task with no Start": ls.NOT_SAID_UNDER,
    "a task whose work cannot be read": ls.NOT_SAID_UNDER,
    "nothing under it": ls.NOT_SAID_UNDER,
    "a summary under it with nothing under IT": ls.NOT_SAID_UNDER,
    "left undone from its first hour": ls.UNDONE_AT_START,
    "the status date is before it": ls.UNDONE_AT_START,
}


@pytest.mark.parametrize("case", list(CASES))
def test_the_page_is_told_why_there_is_none(case: str) -> None:
    doc = document(CASES[case][0])
    named = {uid: why for uid, _name, why in ls.unshaded_named(doc, [i.key for i in doc.items])}
    assert named.get(1) == WHY.get(case)


# ── the operator's own files ──────────────────────────────────────────────────────────────────


def test_the_two_bars_of_the_operators_picture() -> None:
    """Typed from the picture: 10/8/24 to 3/31/25 and 11/18/24 to 7/30/25, each dark to the red
    line at 2/7/25."""
    doc = pk.made("his 18 tasks").onepager
    assert doc is not None
    parts = {i.uid: i.done_part for i in doc.items}
    assert (parts["6528"], parts["5570"], parts["6446"]) == (
        round(122 / 174, 6),
        round(81 / 254, 6),
        None,
    )


@cache
def _everything(name: str) -> op.OnePagerDoc:
    """Every active task of a committed schedule, drawn."""
    fields = sr.FieldMapping(lane="std:Outline Level", include="std:Active")
    return ls.document(rp._schedule(name), fields, source=name, digest="d")


#: file -> (summaries, with a dark part, those in progress that stop before the status date).
POPULATION = {
    "twin": (402, 264, 0),
    "ltf": (402, 264, 0),
    "ltf2": (402, 258, 68),
    "leveled": (402, 264, 3),
    "hard1": (31, 7, 0),
    "hard2": (31, 12, 5),
}


@pytest.mark.parametrize("name", list(rp.FILES))
def test_every_summary_of_the_real_files_against_their_own_xml(name: str) -> None:
    doc = _everything(name)
    want = po.black(rp._data(name))
    got = {i.uid: i.done_part for i in doc.items if i.uid in want}
    assert got == {
        uid: None if want[uid] is None else round(want[uid][0] / want[uid][1], 6)  # type: ignore[index]
        for uid in got
    }
    dark = [uid for uid in got if want[uid] is not None]
    held = po.tasks(rp._data(name))
    assert doc.status_date is not None
    short = [
        uid
        for uid in dark
        if held[uid].percent < 100
        and want[uid][0] < min((doc.status_date - held[uid].start).days, want[uid][1])  # type: ignore[index]
    ]
    assert (len(got), len(dark), len(short)) == POPULATION[name]


# ── what is drawn ─────────────────────────────────────────────────────────────────────────────


def _dark(data: bytes, kind: str) -> dict[str, float]:
    """The share of each bar of the file that is painted dark, by the task's name."""
    shapes: list[tuple[str, list[split_paint.Run]]] = []
    for slide in split_paint.slides(data) if kind == "pptx" else []:
        for sp in slide.iter(f"{split_paint.P}sp"):
            name = next(sp.iter(f"{split_paint.P}cNvPr")).get("name", "")
            if name.startswith(("Activity: ", "Done part: ")):
                sppr = sp.find(f"{split_paint.P}spPr")
                assert sppr is not None
                shapes.append((name, split_paint._pptx_runs(sppr)))
    for page in split_paint.pages(data) if kind == "pdf" else []:
        for name, ops in page:
            if name.startswith(("Activity: ", "Done part: ")):
                runs = [run for line in ops.split("\n") for run in split_paint._subpaths(line)]
                shapes.append((name, runs))
    bars = {n.removeprefix("Activity: "): r for n, r in shapes if n.startswith("Activity: ")}
    ends = {n.removeprefix("Done part: "): r[-1][1] for n, r in shapes if n.startswith("Done")}
    return {
        n: (ends[n] - r[0][0]) / (r[-1][1] - r[0][0]) if n in ends else 0.0 for n, r in bars.items()
    }


@cache
def _files(name: str) -> dict[str, bytes]:
    return _exports(pk.made(name), pk.DECKS[name].page)


#: deck -> the conversion its bars are dark by: the list's, and on Compare the CURRENT schedule's.
DRAWN = {
    "his 18 tasks": lambda: kit._operators(pk.TWIN),
    "the long list": lambda: rp._data("ltf2"),
    "the Hard File": lambda: rp._data("hard2"),
    "his pair": lambda: kit._operators(pk.LTF2),
    "his pair, swapped": lambda: kit._operators(pk.TWIN),
    "the long pair": lambda: rp._data("ltf2"),
    "the Hard File's pair": lambda: rp._data("hard1"),
}
SUMMARIES = {
    "his 18 tasks": 2,
    "the long list": 1,
    "the Hard File": 12,
    "his pair": 2,
    "his pair, swapped": 2,
    "the long pair": 1,
    "the Hard File's pair": 7,
}


@pytest.mark.parametrize("kind", ["pptx", "pdf"])
@pytest.mark.parametrize("name", list(DRAWN))
def test_the_dark_part_read_back_out_of_the_exports(name: str, kind: str) -> None:
    """Every summary's, to a hundredth of its bar, and as many as the file gives. On Compare each
    bar goes by the CURRENT schedule and ITS status date, both ways round."""
    data = DRAWN[name]()
    want, held = po.black(data), po.tasks(data)
    names = [t.name.strip() for t in held.values()]
    painted = _dark(_files(name)[kind], kind)
    seen = 0
    for uid, part in want.items():
        name_of = held[uid].name.strip()
        if name_of not in painted or names.count(name_of) > 1:
            continue
        got = painted[name_of]
        assert got == pytest.approx(part[0] / part[1] if part else 0.0, abs=0.01), (uid, got, part)
        seen += part is not None
    assert seen == SUMMARIES[name]


def test_several_schedules_each_by_its_own_status_date() -> None:
    early = plan(phase(1, 1, 50), DONE, UP_TO_DATE, LATER)
    late = plan(
        phase(1, 1, 80), DONE, task(4, 2, 60, 9, 27, Stop=_at(20, "17:00"), Resume=_at(23)),
        status=_at(20, "17:00"),
    )  # fmt: skip
    st = LodestarState()
    st.onepager_parts, st.onepager = ls.assemble([(1, document(early)), (2, document(late))])
    assert st.onepager is not None
    assert [i.done_part for i in st.onepager.items if i.uid == "1"] == [0.44, 0.72]


@pytest.mark.parametrize("kind", ["pptx", "pdf", "xlsx"])
@pytest.mark.parametrize("name", ["his 18 tasks", "his pair", "the Hard File"])
def test_a_restore_gives_back_the_same_dark_parts(name: str, kind: str) -> None:
    page = pk.DECKS[name].page
    back, got = _restore(_files(name)[kind], kind)
    assert got.label, got.toast
    slot = "onepager" if page == "timeline" else "onepager_current"
    was, now = getattr(pk.made(name), slot), getattr(back, slot)
    assert [(i.uid, i.done_part) for i in now.items] == [(i.uid, i.done_part) for i in was.items]
    summaries = {t.uid for t in was.schedule.tasks if t.summary}
    assert any(i.done_part is not None for i in now.items if int(i.uid) in summaries)
    if (page, kind) != ("compare", "xlsx"):  # its workbook says what pushed a task, live alone
        assert _exports(back, page)[kind] == _files(name)[kind]


def test_an_older_export_keeps_its_plain_summaries() -> None:
    """A file of 3.0.0 or before holds no done part for a summary; nothing is added to it."""
    st = kit.operators_list()
    assert st.onepager is not None
    items = [
        replace(i, done_part=None) if i.uid in ("6528", "5570") else i for i in st.onepager.items
    ]
    st.onepager = replace(st.onepager, items=tuple(items))
    for kind, data in _exports(st, "timeline").items():
        back, _got = _restore(data, kind)
        assert back.onepager is not None
        assert [i.done_part for i in back.onepager.items] == [i.done_part for i in items], kind


def test_hide_takes_it_off_with_the_rest() -> None:
    st = kit.operators_list()
    assert hand.act(st, "percent", percent="off").label
    deck = onepager_deck(st, pk.TODAY)
    assert deck is not None
    assert not [p for lay in deck.pages for p in lay.items if p.progress_x is not None or p.shaded]


def test_the_date_window_cuts_it_with_the_bar() -> None:
    """15 January to 15 April 2025: both summaries are cut on the left and dark to the red line."""
    (lay,) = pk.deck_of("his 18, three months").pages
    held = {p.uid: p for p in lay.items}
    for uid in ("6528", "5570"):
        assert held[uid].x0 == lay.x0
        assert held[uid].progress_x == pytest.approx(held["6998"].progress_x, abs=0.6)


def test_the_shorter_legend_moves_no_bar() -> None:
    """The legend said "Shaded: work done through the Stop date" to 3.0.0, untrue of a summary. Its
    zone is still sized for those words: here they take a row of their own, which is height the
    swimlanes would gain without them, and every bar would move."""
    was = "Shaded: work done through the Stop date"
    names = [("lane", "Structures and mechanisms", n) for n in range(15)]
    then = op.legend_zone([("other", was, -1), *names], op.X1)
    now = [("progress", op.PROGRESS_LEGEND, -1), *names]
    assert op.legend_zone(now, op.X1) == then
    assert op.legend_zone([("other", now[0][1], -1), *names], op.X1) != then, "the control"


# ── the page's words ──────────────────────────────────────────────────────────────────────────


def _notice(data: bytes, page: str = "timeline") -> tuple[str, list[str]]:
    s = Server.start()
    try:
        s.drop("plan.xml", data)
        s.press("/onepager/mapping", {"slot": "list", "lane": MAP.lane, "include": MAP.include})
        got = s.page(page).text
        found = re.search(
            r'<div class="aismat-caveat[^"]*" role=alert data-notice="unshaded">.*?</ul>', got, re.S
        )
        text = html.unescape(found.group(0)) if found else ""
        return text, re.findall(r"<li>(.*?)</li>", text, re.S)
    finally:
        s.close()


SAYS = {
    "no status date": (
        "1 bar is drawn without shading: it is a summary task in progress and the file records no "
        "status date, so there is no date to shade to. The number after its name is the file's own "
        "% complete.",
        "summary task in progress, the file records no status date",
    ),
    "a task with no Start": (
        "1 bar is drawn without shading: it is a summary task in progress and the file does not "
        "say how far the work under it is done, so there is no date to shade to. The number after "
        "its name is the file's own % complete.",
        "summary task in progress, the file does not say how far the work under it is done",
    ),
    "left undone from its first hour": (
        "1 bar is drawn without shading: it is a summary task in progress and the status date, "
        "or work left undone under it, is not after its Start, so there is nothing to shade. The "
        "number after its name is the file's own % complete.",
        "summary task in progress, the status date or work left undone under it is not after its "
        "Start",
    ),
}


@pytest.mark.parametrize("case", list(SAYS))
def test_the_page_names_a_summary_it_cannot_shade(case: str) -> None:
    said, line = SAYS[case]
    text, items = _notice(CASES[case][0])
    assert said in text, text
    assert items == [f"Unique ID 1 — Task 1 — {line}"]


def test_the_page_says_nothing_of_a_summary_it_shades() -> None:
    assert _notice(CASES["all up to date: the status date"][0]) == ("", [])


def test_hidden_the_page_does_not_explain_a_summarys_missing_shading() -> None:
    st = LodestarState(onepager=document(CASES["no status date"][0]))
    model = lodestar_studio.page_model(st, "timeline", pk.TODAY, pk.TODAY)
    assert [n.key for n in model.notices if n.key == "unshaded"] == ["unshaded"]
    assert hand.act(st, "percent", percent="off").label
    model = lodestar_studio.page_model(st, "timeline", pk.TODAY, pk.TODAY)
    assert not [n for n in model.notices if n.key in ("unshaded", "stops-unread")]
