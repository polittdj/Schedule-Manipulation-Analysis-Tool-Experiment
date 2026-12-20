"""Lane R, R3 (E-11-F1 + ATTACK-R A-4, E-11-F2; DESIGN-R-v2 §2-§3; rulings R-91, R-180 Q3 / Q4 /
Q6 / Q12 / Q13): each side of a Compare table is headed by ITS OWN file's heading for a field, the
Compare page SAYS where the two files head a field they both choose differently, and a duration
extra's heading names the day its ``d`` is counted in.

Measured on LODESTAR 2.5's tree before R3 (0b4dac7): PRIOR heading Text2 "Stage" and CURRENT
"Phase" — the page's DATA drawer and the workbook headed PRIOR's values "Prior Phase (Text2)" (the
CURRENT file's word over the PRIOR file's values) and nothing said so; one stored 4,560 minutes
showed as ``9.5 d`` beside ``7.6 d`` (an 8- and a 10-hour day) under one heading "Duration" that
named no day.

THE ORACLES are written by hand: the headings, the days and the notice's words are literals here.
Default words, the operator's to change at close-out.
"""

from __future__ import annotations

import html
import io
import json
import re
import zipfile
from typing import Any

import pytest
from lodestar_probe import request
from schedule_page import CURRENT_XML, PHASE, PRIOR_XML, Server, map_slot, schedule

from schedule_forensics.web import lodestar_schedule as ls

DURATION = "std:Duration"
NOTICE_TITLE = "Fields headed differently"
NOTICE_TEXT = (
    "LODESTAR pairs a field of the two files by MS Project's field number, not by its name. "
    "These fields are headed differently in the two files, so check that each holds the same "
    "thing on both sides; every table heads each side's values with its own file's heading."
)
#: task 1 ("Design") stores 4,560 minutes (76 h): 9.5 d on an 8-hour day, 7.6 d on a 10-hour day
DESIGN = b"<UID>1</UID><Name>Design</Name>"
STORED = b"<Duration>PT76H0M0S</Duration>"


def stage(xml: bytes) -> bytes:
    """The file with Text2 headed "Stage" (its alias) instead of "Phase"."""
    out = xml.replace(b"<Alias>Phase</Alias>", b"<Alias>Stage</Alias>")
    assert out != xml
    return out


def with_duration(xml: bytes, minutes_per_day: int | None = None) -> bytes:
    """The file with task 1 storing 4,560 minutes and, given, a declared ``MinutesPerDay``."""
    out = xml.replace(DESIGN, DESIGN + STORED, 1)
    assert out != xml
    if minutes_per_day is not None:
        out = out.replace(
            b"<CalendarUID>", b"<MinutesPerDay>%d</MinutesPerDay><CalendarUID>" % minutes_per_day, 1
        )
    return out


@pytest.fixture()
def srv() -> Any:
    s = Server.start()
    yield s
    s.close()


#: LODESTAR 2.6 (the operator's request of 2026-12-18): every compared table carries the file
#: each side is in after the extras this module reads, which were the last columns before; and
#: LODESTAR 2.7 (item 2): a pair of SCHEDULES' table — every pair here — then ENDS with what
#: pushed each slipped task (appended after the files)
FILES = ["Prior schedule", "Current schedule"]
PUSHED = ["Pushed by (Unique ID)", "Why"]


def _before_files(heads: list[str]) -> list[str]:
    """``heads`` without the file columns and the two push columns that end them — asserted
    there, never assumed."""
    assert heads[-4:] == [*FILES, *PUSHED], heads[-6:]
    return heads[:-4]


def drawer_heads(s: Server) -> list[str]:
    """The Compare page's DATA drawer's column headings, as the page writes them — up to the two
    file columns and the two push columns that end them (:func:`_before_files`)."""
    text = request(s.port, "GET", "/onepager-compare", timeout=60).text
    drawer = text[text.index("<caption>Compared") :]
    drawer = drawer[: drawer.index("</table>")]
    return _before_files([html.unescape(h) for h in re.findall(r"<th>(.*?)</th>", drawer)])


def workbook_heads(s: Server) -> list[str]:
    """The Compare workbook's compared sheet's heading row (first row of sheet 1) — up to the two
    file columns and the two push columns that end it (:func:`_before_files`)."""
    book = s.export("xlsx", "compare")
    with zipfile.ZipFile(io.BytesIO(book)) as z:
        sheet = z.read("xl/worksheets/sheet1.xml").decode()
    first = re.findall(r"<row[^>]*>(.*?)</row>", sheet, re.S)[0]
    return _before_files(
        [
            html.unescape(re.sub(r"<[^>]+>", "", v))
            for v in re.findall(r"<c [^>]*?(?:/>|>(.*?)</c>)", first, re.S)
        ]
    )


def notices(s: Server) -> list[dict[str, Any]]:
    """The Compare page's notices as its state JSON (the studio's boot JSON) carries them."""
    got = request(s.port, "GET", "/api/state?page=compare", timeout=60)
    assert got.status == 200
    return [n for n in json.loads(got.body)["notices"] if n.get("title") == NOTICE_TITLE]


def page_notice(s: Server) -> str:
    """The notice as the page shows it (``""`` when absent)."""
    text = html.unescape(request(s.port, "GET", "/onepager-compare", timeout=60).text)
    at = text.find(NOTICE_TITLE)
    return "" if at < 0 else text[at : at + 2000]


# ── E-11-F1: each side headed by its OWN file; the page says where the files differ ───────────


def test_each_side_is_headed_by_its_own_files_heading_and_the_page_says_so(srv: Server) -> None:
    """W5: PRIOR heads Text2 "Stage", CURRENT "Phase", both chosen. The drawer and the workbook
    head PRIOR's column "Prior Stage (Text2)" (on the tree before R3: "Prior Phase (Text2)"); the
    page's notice names the pair — on the page and in its state JSON (Q6: the boot JSON, as the
    restored-file notices ride it)."""
    srv.drop("March.xml", stage(PRIOR_XML), "prior")
    srv.drop("April.xml", CURRENT_XML, "current")
    map_slot(srv, "prior", PHASE)
    map_slot(srv, "current", PHASE)
    pair = ["Prior Stage (Text2)", "Current Phase (Text2)"]
    assert drawer_heads(srv)[-2:] == pair
    assert workbook_heads(srv)[-2:] == pair
    item = "PRIOR “Stage (Text2)” — CURRENT “Phase (Text2)”"
    got = notices(srv)
    assert len(got) == 1, got
    assert got[0]["text"] == NOTICE_TEXT
    assert got[0]["items"] == [item]
    shown = page_notice(srv)
    assert NOTICE_TEXT in shown and item in shown
    # a typed data date changes nothing of it: the headings are the files', whatever the date
    srv.press("/onepager-compare/today", {"today": "2026-03-04"})
    assert srv.state.onepager_today is not None
    assert [n["items"] for n in notices(srv)] == [[item]]


def test_a_swimlane_field_and_an_include_flag_headed_differently_are_named_too(
    srv: Server,
) -> None:
    """W5b: the swimlane field and the include flag are paired by field number too. PRIOR heads
    Text1 "Lane" and Flag1 "Show"; CURRENT "Swimlane" and "One Pager"; no extra chosen. The
    notice names both, the swimlane field first (on the tree before R3: nothing)."""
    prior = PRIOR_XML.replace(b"<Alias>Swimlane</Alias>", b"<Alias>Lane</Alias>")
    prior = prior.replace(b"<Alias>One Pager</Alias>", b"<Alias>Show</Alias>")
    assert prior.count(b"<Alias>Lane</Alias>") == 1 and prior.count(b"<Alias>Show</Alias>") == 1
    srv.drop("March.xml", prior, "prior")
    srv.drop("April.xml", CURRENT_XML, "current")
    map_slot(srv, "prior")
    map_slot(srv, "current")
    assert [n["items"] for n in notices(srv)] == [
        [
            "PRIOR “Lane (Text1)” — CURRENT “Swimlane (Text1)”",
            "PRIOR “Show (Flag1)” — CURRENT “One Pager (Flag1)”",
        ]
    ]


def test_after_using_the_prior_schedules_fields_the_notice_names_the_pair(srv: Server) -> None:
    """W6: PRIOR ("Stage") mapped with Text2; CURRENT ("Phase") waits — and "Use the PRIOR
    schedule's fields" PRESSED (the form the page offers, posted as a browser with scripting off
    posts it). The pairing by field number is then said (on the tree before R3: nothing)."""
    srv.drop("March.xml", stage(PRIOR_XML), "prior")
    srv.drop("April.xml", CURRENT_XML, "current")
    map_slot(srv, "prior", PHASE)
    take = [f for f in srv.page("compare").forms if f.ident == "lsTakeFormCurrent"]
    assert len(take) == 1
    body = take[0].body()
    assert isinstance(body, list) and ("extra1", PHASE) in body
    srv.press("/onepager-compare/mapping", dict(body))
    assert [n["items"] for n in notices(srv)] == [
        ["PRIOR “Stage (Text2)” — CURRENT “Phase (Text2)”"]
    ]


def test_two_files_that_head_every_field_alike_get_no_notice_whatever_their_days(
    srv: Server,
) -> None:
    """W7 (the A-4 witness): both files head Text2 "Phase" and Duration "Duration", under an 8-
    and a 10-hour day. No notice (the day is LODESTAR's words, not the file's); the non-duration
    headings byte-for-byte as before R3; each duration side names its own day."""
    srv.drop("March.xml", with_duration(PRIOR_XML), "prior")
    srv.drop("April.xml", with_duration(schedule(slipped=True, day_end="19:00:00")), "current")
    map_slot(srv, "prior", PHASE, DURATION)
    map_slot(srv, "current", PHASE, DURATION)
    want = [
        "Prior Phase (Text2)",
        "Current Phase (Text2)",
        "Prior Duration (d = 8 h)",
        "Current Duration (d = 10 h)",
    ]
    assert drawer_heads(srv)[-4:] == want
    assert workbook_heads(srv)[-4:] == want
    assert notices(srv) == []
    assert page_notice(srv) == ""


def test_differently_headed_reads_each_files_own_heading_never_the_day(srv: Server) -> None:
    """W7b, in process: ``differently_headed`` of two files headed alike under 8 and 10 hours is
    ``()``; PRIOR "Stage" / CURRENT "Phase" gives exactly that pair (Duration alike, not named)."""
    srv.drop("March.xml", with_duration(stage(PRIOR_XML)), "prior")
    srv.drop("April.xml", with_duration(schedule(slipped=True, day_end="19:00:00")), "current")
    map_slot(srv, "prior", PHASE, DURATION)
    map_slot(srv, "current", PHASE, DURATION)
    prior, current = srv.state.onepager_prior, srv.state.onepager_current
    assert prior is not None and current is not None
    differently_headed = getattr(ls, "differently_headed")  # noqa: B009 — absent before R3
    assert differently_headed(prior, current) == (("Stage (Text2)", "Phase (Text2)"),)
    alike = Server.start()
    try:
        alike.drop("March.xml", with_duration(PRIOR_XML), "prior")
        alike.drop(
            "April.xml", with_duration(schedule(slipped=True, day_end="19:00:00")), "current"
        )
        map_slot(alike, "prior", PHASE, DURATION)
        map_slot(alike, "current", PHASE, DURATION)
        p, c = alike.state.onepager_prior, alike.state.onepager_current
        assert p is not None and c is not None
        assert differently_headed(p, c) == ()
    finally:
        alike.close()


def test_a_restored_pair_keeps_its_headings_and_still_says_so(srv: Server) -> None:
    """A RESTORED pair (the Compare deck of W5's pair): the headings travel in the record, the
    drawer heads PRIOR's column with PRIOR's word, and the notice still names the pair (a restored
    side's heading is its recorded label without the day LODESTAR adds)."""
    srv.drop("March.xml", with_duration(stage(PRIOR_XML)), "prior")
    srv.drop("April.xml", with_duration(CURRENT_XML, 600), "current")
    map_slot(srv, "prior", PHASE, DURATION)
    map_slot(srv, "current", PHASE, DURATION)
    deck = srv.export("pptx", "compare")
    fresh = Server.start()
    try:
        fresh.drop("r.pptx", deck, "compare", kind="restore")
        assert fresh.state.onepager_prior is not None
        assert fresh.state.onepager_prior.schedule is None  # restored: no file held
        assert drawer_heads(fresh)[-4:] == [
            "Prior Stage (Text2)",
            "Current Phase (Text2)",
            "Prior Duration (d = 8 h)",
            "Current Duration (d = 10 h)",
        ]
        assert [n["items"] for n in notices(fresh)] == [
            ["PRIOR “Stage (Text2)” — CURRENT “Phase (Text2)”"]
        ]
    finally:
        fresh.close()


# ── E-11-F2: a duration extra's heading names the day its d is counted in ───────────────────────


def _slide_text(deck: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(deck)) as z:
        xml = z.read("ppt/slides/slide1.xml").decode()
    return html.unescape("".join(re.findall(r"<a:t>(.*?)</a:t>", xml)))


@pytest.mark.parametrize(
    ("day_end", "declared", "day", "shown"),
    [
        ("17:00:00", None, "8", "9.5 d"),  # an 8-hour calendar, no option: 4,560 / 480
        ("17:00:00", 600, "10", "7.6 d"),  # case A: the file's MinutesPerDay 600
        ("19:00:00", 480, "8", "9.5 d"),  # case B: a 10-hour calendar, the option at 8 hours
    ],
    ids=["calendar-8h", "declared-600", "10h-calendar-declared-480"],
)
def test_a_duration_extras_heading_names_the_day_its_d_is_counted_in(
    srv: Server, day_end: str, declared: int | None, day: str, shown: str
) -> None:
    """W8: the Timeline with Duration chosen — the page's drawer and the workbook head it
    ``Duration (d = N h)`` with the day ``display()`` counts in (the file's declared day first,
    else its calendar's), and the values do not move (on the tree before R3: "Duration", no day
    anywhere). Since LODESTAR 2.7 (build 2, item 10; ADR-0575 open question 3 settled: the day
    lives in headings only) the slide carries neither the heading nor the value.

    LEAD NOTE (anti-weakening, ADR-0564): the slide half asserted the extras run
    `` · Duration (d = N h) 9.5 d`` on the slide; item 10 INVERTS it (no extra on any slide) and
    the value is now asserted in the workbook beside its heading (red on ``abc21c37``: the run
    was on the slide)."""
    xml = with_duration(schedule(day_end=day_end), declared)
    srv.drop("Plan.xml", xml)
    map_slot(srv, "list", DURATION)
    heading = f"Duration (d = {day} h)"
    doc = srv.state.onepager
    assert doc is not None
    assert doc.extra_fields == ((DURATION, heading),)
    design = [it for it in doc.items if it.name == "Design"]
    assert [dict(it.extras)[DURATION] for it in design] == [shown]
    page = html.unescape(request(srv.port, "GET", "/onepager", timeout=60).text)
    assert heading in page
    book = srv.export("xlsx", "timeline")
    with zipfile.ZipFile(io.BytesIO(book)) as z:
        strings = (
            html.unescape(z.read("xl/sharedStrings.xml").decode())
            if ("xl/sharedStrings.xml" in z.namelist())
            else ""
        )
        sheets = "".join(
            html.unescape(z.read(n).decode())
            for n in z.namelist()
            if n.startswith("xl/worksheets/")
        )
    assert heading in strings + sheets
    assert shown in strings + sheets  # the value, in its column
    slide = _slide_text(srv.export("pptx", "timeline"))
    assert "Design" in slide  # the grep sees the slide's words
    assert heading not in slide and "(d = " not in slide and shown not in slide


def test_a_field_that_is_no_duration_keeps_its_heading(srv: Server) -> None:
    """W9: a text extra and a percent extra beside it are headed exactly as before R3."""
    srv.drop("Plan.xml", with_duration(schedule(day_end="19:00:00")))
    map_slot(srv, "list", PHASE, "std:% Complete", DURATION)
    doc = srv.state.onepager
    assert doc is not None
    assert doc.extra_fields == (
        (PHASE, "Phase (Text2)"),
        ("std:% Complete", "% Complete"),
        (DURATION, "Duration (d = 10 h)"),
    )


# ── R34-FIX1 (R-193, R34-V1's T4 … T6): where, when and how the notice stands ────────────────────


def timeline_notices(s: Server) -> list[dict[str, Any]]:
    """The notices of the TIMELINE page's state JSON (every one it carries)."""
    got = request(s.port, "GET", "/api/state?page=timeline", timeout=60)
    assert got.status == 200
    return list(json.loads(got.body)["notices"])


def test_the_timeline_page_never_carries_the_headed_notice(srv: Server) -> None:
    """F6 (R34-V1): the notice is the COMPARE page's. A pair headed differently held on Compare
    (it SAYS so there: the check has something to refuse) and a schedule on the Timeline — the
    Timeline's state and page carry no "Fields headed differently" (it would name two files
    that page does not draw)."""
    srv.drop("March.xml", stage(PRIOR_XML), "prior")
    srv.drop("April.xml", CURRENT_XML, "current")
    map_slot(srv, "prior", PHASE)
    map_slot(srv, "current", PHASE)
    srv.drop("Plan.xml", PRIOR_XML)
    map_slot(srv, "list", PHASE)
    assert len(notices(srv)) == 1
    assert [n for n in timeline_notices(srv) if n.get("title") == NOTICE_TITLE] == []
    page = html.unescape(request(srv.port, "GET", "/onepager", timeout=60).text)
    assert NOTICE_TITLE not in page and "headed differently" not in page


def test_a_restored_pair_whose_day_is_not_whole_hours_gets_no_false_notice(srv: Server) -> None:
    """F10 (R34-V1): both files head Duration alike, under a 450-minute day (``d = 7.5 h``) and a
    480-minute one (``d = 8 h``). Held, and again after a restore of the Compare deck (a restored
    side's heading is its recorded label WITHOUT the day LODESTAR added, a half hour included):
    no notice, each side naming its own day (A-4's false notice came back when a day of 7.5 hours
    was not taken off)."""
    srv.drop("March.xml", with_duration(PRIOR_XML, 450), "prior")
    srv.drop("April.xml", with_duration(CURRENT_XML, 480), "current")
    map_slot(srv, "prior", DURATION)
    map_slot(srv, "current", DURATION)
    want = ["Prior Duration (d = 7.5 h)", "Current Duration (d = 8 h)"]
    assert drawer_heads(srv)[-2:] == want
    assert notices(srv) == []
    deck = srv.export("pptx", "compare")
    fresh = Server.start()
    try:
        fresh.drop("r.pptx", deck, "compare", kind="restore")
        assert fresh.state.onepager_prior is not None
        assert fresh.state.onepager_prior.schedule is None  # restored: no file held
        assert drawer_heads(fresh)[-2:] == want
        assert notices(fresh) == []
        assert page_notice(fresh) == ""
    finally:
        fresh.close()


def test_the_headed_notice_is_a_warning_under_its_own_key(srv: Server) -> None:
    """F18 + F19 (R34-V1): the notice asks the reader to CHECK something, so it is a ``warn``
    (not an ``info`` or a ``fail``), and it stands under its own key ``headed`` in the page's
    state — the one key no other notice (``left-out``, ``matching``, …) shares."""
    srv.drop("March.xml", stage(PRIOR_XML), "prior")
    srv.drop("April.xml", CURRENT_XML, "current")
    map_slot(srv, "prior", PHASE)
    map_slot(srv, "current", PHASE)
    got = notices(srv)
    assert len(got) == 1
    assert got[0]["status"] == "warn"
    assert got[0]["key"] == "headed"
    keys = [
        n["key"]
        for n in json.loads(request(srv.port, "GET", "/api/state?page=compare").body)["notices"]
    ]
    assert keys.count("headed") == 1


# ── SRC-FIX (R-195; R34-V2 P1): a day too long to round names NO day — never an HTTP 500 ────────

#: every GET a day in a heading reaches (the page, its state, its three exports — both pages)
_ROUTES = (
    "/onepager",
    "/onepager-compare",
    "/api/state?page=timeline",
    "/api/state?page=compare",
    "/export/pptx/onepager",
    "/export/pdf/onepager",
    "/export/xlsx/onepager",
    "/export/pptx/onepager-compare",
    "/export/pdf/onepager-compare",
    "/export/xlsx/onepager-compare",
)
#: ``(MinutesPerDay as the file writes it, the heading)``: the last day ``_trim`` can round (28
#: digits of hours) keeps its day; 6e27 minutes and a 4,300-digit day name none (on the tree
#: before SRC-FIX each answered HTTP 500 "LODESTAR hit an unexpected error." — R34-V2 P1)
_LONG_DAYS = [
    ("5999999999999999999999999999", "Duration (d = 99999999999999999999999999.98 h)"),
    ("6000000000000000000000000000", "Duration"),
    ("1" + "0" * 4299, "Duration"),
]
_LONG_IDS = ["last-day-that-rounds", "6e27-minutes", "4300-digits"]


def _long_day(xml: bytes, minutes: str) -> bytes:
    """The file with task 1 storing 4,560 minutes and ``<MinutesPerDay>`` written as ``minutes``."""
    out = with_duration(xml).replace(
        b"<CalendarUID>",
        b"<MinutesPerDay>" + minutes.encode() + b"</MinutesPerDay><CalendarUID>",
        1,
    )
    assert minutes.encode() in out
    return out


def _five_hundreds(s: Server) -> list[str]:
    return [r for r in _ROUTES if request(s.port, "GET", r, timeout=300).status == 500]


@pytest.mark.parametrize(("minutes", "heading"), _LONG_DAYS, ids=_LONG_IDS)
def test_a_day_too_long_to_round_names_no_day_at_the_mapping_doors(
    srv: Server, minutes: str, heading: str
) -> None:
    """P1 at the MAPPING doors: Duration added through the Timeline's form door, the Compare
    form door (CURRENT) and the studio's JSON door — each answers (303 / 200), the heading is
    ``heading``, and no route answers 500."""
    xml = _long_day(schedule(), minutes)
    srv.drop("Plan.xml", xml)
    map_slot(srv, "list")
    got = srv.post("/onepager/mapping", {"slot": "list", "add": DURATION})
    assert got.status == 303, got.status
    doc = srv.state.onepager
    assert doc is not None
    assert doc.extra_fields == ((DURATION, heading),)
    srv.drop("March.xml", PRIOR_XML, "prior")
    srv.drop("April.xml", xml, "current")
    map_slot(srv, "prior")
    map_slot(srv, "current")
    got = srv.post("/onepager-compare/mapping", {"slot": "current", "add": DURATION})
    assert got.status == 303, got.status
    current = srv.state.onepager_current
    assert current is not None
    assert current.extra_fields == ((DURATION, heading),)
    assert _five_hundreds(srv) == []
    fresh = Server.start()
    try:
        fresh.drop("Plan.xml", xml)
        map_slot(fresh, "list")
        fresh.api("mapping", page="timeline", slot="list", add=DURATION)  # asserts 200
        held = fresh.state.onepager
        assert held is not None
        assert held.extra_fields == ((DURATION, heading),)
        assert _five_hundreds(fresh) == []
    finally:
        fresh.close()


@pytest.mark.parametrize(("minutes", "heading"), _LONG_DAYS, ids=_LONG_IDS)
def test_a_day_too_long_to_round_names_no_day_at_the_upload_doors(
    srv: Server, minutes: str, heading: str
) -> None:
    """P1 at the UPLOAD doors: the file dropped on the Timeline's slot that already shows
    Duration, and on Compare's CURRENT while the PRIOR shows Duration (a slot newly loaded starts
    from the other slot's fields) — each upload answers 303 and LOADS the file (on the tree before
    SRC-FIX: 500, nothing loaded), headed ``heading``; no route answers 500."""
    xml = _long_day(schedule(), minutes)
    srv.drop("Plan.xml", with_duration(schedule()))
    map_slot(srv, "list", DURATION)
    srv.drop("Long.xml", xml)  # asserts 303
    doc = srv.state.onepager
    assert doc is not None and doc.source == "Long.xml"
    assert doc.extra_fields == ((DURATION, heading),)
    srv.drop("March.xml", with_duration(PRIOR_XML), "prior")
    map_slot(srv, "prior", DURATION)
    srv.drop("Long.xml", xml, "current")  # asserts 303
    current = srv.state.onepager_current
    assert current is not None and current.source == "Long.xml"
    assert current.extra_fields == ((DURATION, heading),)
    assert _five_hundreds(srv) == []


# ── SRC-FIX (R-195; R34-V2 X2): an EMPTY prior column borrows no day from the CURRENT file ──────


@pytest.mark.parametrize(("minutes", "day"), [(600, "10"), (450, "7.5")], ids=["10h", "7.5h"])
def test_a_prior_column_the_prior_does_not_choose_names_no_day_of_the_current_file(
    srv: Server, minutes: int, day: str
) -> None:
    """X2: PRIOR on an 8-hour day, CURRENT on a 10-hour (a 7.5-hour) day, Duration chosen by the
    CURRENT only. The PRIOR's column holds no value, and its heading names the field WITHOUT the
    CURRENT's day — ``Prior Duration``, not ``Prior Duration (d = 10 h)`` (on the tree before
    SRC-FIX: the CURRENT's day under the word "Prior") — in the drawer and the workbook, held and
    restored."""
    srv.drop("March.xml", with_duration(PRIOR_XML), "prior")
    srv.drop("April.xml", with_duration(CURRENT_XML, minutes), "current")
    map_slot(srv, "prior")
    map_slot(srv, "current", DURATION)
    want = ["Prior Duration", f"Current Duration (d = {day} h)"]
    assert drawer_heads(srv)[-2:] == want
    assert workbook_heads(srv)[-2:] == want
    deck = srv.export("pptx", "compare")
    fresh = Server.start()
    try:
        fresh.drop("r.pptx", deck, "compare", kind="restore")
        assert fresh.state.onepager_prior is not None
        assert fresh.state.onepager_prior.schedule is None  # restored: no file held
        assert drawer_heads(fresh)[-2:] == want
        assert workbook_heads(fresh)[-2:] == want
    finally:
        fresh.close()


# ── RVT-FIX (SRC-RV T-2): an empty prior column borrows no TWO-DECIMAL day either ───────────────


@pytest.mark.parametrize(("minutes", "day"), [(500, "8.33"), (465, "7.75")], ids=["8.33h", "7.75h"])
def test_an_empty_prior_column_borrows_no_two_decimal_day(
    srv: Server, minutes: int, day: str
) -> None:
    """SRC-RV T-2: X2 above is witnessed at 10 h and 7.5 h — a day of at most ONE decimal — so a
    strip of ``(d = N h)`` that took only ONE decimal survived 808 tests. CURRENT on a 500-minute
    day (500 / 60 = 8.333…: ``d = 8.33 h``, by hand) or a 465-minute one (465 / 60 = 7.75 h
    exactly), Duration chosen by the CURRENT only: the PRIOR's empty column is headed
    ``Prior Duration`` — no day, not ``Prior Duration (d = 8.33 h)`` — in the drawer and the
    workbook, held and restored.

    Red under ``_DAY_SUFFIX`` taking one decimal only: in a COPY, change ``[0-9]+(?:\\.[0-9]+)?``
    to ``[0-9]+(?:\\.[0-9])?`` in the pattern of ``reports/onepager_compare.py`` (the twin
    pattern of ``web/lodestar_schedule.py`` is not what this test reaches — measured) and run
    this test (X-c, WP-3: this said "commands in the builder's notes", which are not kept)."""
    srv.drop("March.xml", with_duration(PRIOR_XML), "prior")
    srv.drop("April.xml", with_duration(CURRENT_XML, minutes), "current")
    map_slot(srv, "prior")
    map_slot(srv, "current", DURATION)
    want = ["Prior Duration", f"Current Duration (d = {day} h)"]
    assert drawer_heads(srv)[-2:] == want
    assert workbook_heads(srv)[-2:] == want
    deck = srv.export("pptx", "compare")
    fresh = Server.start()
    try:
        fresh.drop("r.pptx", deck, "compare", kind="restore")
        assert fresh.state.onepager_prior is not None
        assert fresh.state.onepager_prior.schedule is None  # restored: no file held
        assert drawer_heads(fresh)[-2:] == want
        assert workbook_heads(fresh)[-2:] == want
    finally:
        fresh.close()


# ── SRC-FIX (R-195; R34-V2 T4, T5): every duration kind names its day, to two decimals; the
# notice compares EVERY common extra ───────────────────────────────────────────────────────────

DUR1 = 188743783  # MS Project's Duration1
EFFORT = f"ext:{DUR1}"


def with_kinds(xml: bytes, minutes_per_day: int) -> bytes:
    """The file with task 1 storing a Duration, a Total Slack, a Work and a custom Duration1
    headed "Effort", and a declared ``MinutesPerDay``."""
    defs = (
        f"<ExtendedAttribute><FieldID>{DUR1}</FieldID><FieldName>Duration1</FieldName>"
        "<Alias>Effort</Alias></ExtendedAttribute>"
    ).encode()
    value = (
        "<TotalSlack>4800</TotalSlack><Work>PT16H0M0S</Work><ExtendedAttribute>"
        f"<FieldID>{DUR1}</FieldID><Value>PT16H0M0S</Value></ExtendedAttribute>"
    ).encode()
    out = with_duration(xml, minutes_per_day).replace(STORED, STORED + value, 1)
    out = out.replace(b"</ExtendedAttributes>", defs + b"</ExtendedAttributes>", 1)
    assert out.count(defs) == 1 and out.count(value) == 1
    return out


def test_every_duration_kind_names_its_day_to_two_decimals(srv: Server) -> None:
    """T4 (R34-V2): E-11-F2's day stands beside EVERY duration kind ``display()`` shows in ``d``
    — Total Slack, Work and a custom Duration1 as well as Duration — and to TWO decimals (R-180
    Q13): a 500-minute day is ``d = 8.33 h`` (500 / 60 = 8.333…, by hand), never ``8.3`` or
    ``8.333``. A text extra beside them keeps its heading."""
    srv.drop("Plan.xml", with_kinds(schedule(), 500))
    map_slot(srv, "list", DURATION, "std:Total Slack", "std:Work", EFFORT, PHASE)
    doc = srv.state.onepager
    assert doc is not None
    assert doc.extra_fields == (
        (DURATION, "Duration (d = 8.33 h)"),
        ("std:Total Slack", "Total Slack (d = 8.33 h)"),
        ("std:Work", "Work (d = 8.33 h)"),
        (EFFORT, "Effort (Duration1) (d = 8.33 h)"),
        (PHASE, "Phase (Text2)"),
    )


def test_the_notice_compares_every_common_extra_not_only_the_first(srv: Server) -> None:
    """T5 (R34-V2): the differently-headed field is the THIRD common extra (Duration and Work
    first, headed alike): the notice still names it — on a check of the first common extra
    alone (R34-V2's m32) it said nothing, R-91's silent pairing back."""
    srv.drop("March.xml", with_kinds(stage(PRIOR_XML), 480), "prior")
    srv.drop("April.xml", with_kinds(CURRENT_XML, 480), "current")
    map_slot(srv, "prior", DURATION, "std:Work", PHASE)
    map_slot(srv, "current", DURATION, "std:Work", PHASE)
    assert [n["items"] for n in notices(srv)] == [
        ["PRIOR “Stage (Text2)” — CURRENT “Phase (Text2)”"]
    ]
