"""The schedule card's and the driving-slack section's rest (LODESTAR 2.5, stage C, sub-stage P2).

Every test drives a LIVE server as a browser with scripting OFF would (the reader of
``test_lodestar_studio_schedule_controls``: it knows nothing of the module that wrote the page):

* **take-fields** — a schedule that waits beside a mapped one takes that schedule's fields where
  THIS file carries them, by ONE form that sends the whole mapping, and the pair then compares;
* **what the tables do** with an extra field the other slot does not show, said on each card;
* **the help** says what the card offers, the size a schedule may be and what driving slack is;
* **the picker** (R-L1 (2), LAW 1) lists ONLY the tasks the CURRENT schedule selects — never the
  schedule's tasks — at most 300, and sets the target by its bare Unique ID;
* **the box** takes 1-18 digits, as the action does; **an 8-hour day**;
* **every state stage C's core built and never tested**.

Every sentence and id below is TYPED here, never read out of the modules under test.
"""

from __future__ import annotations

import html
import io
import json
import re
import socketserver
import threading
import zipfile
from collections.abc import Iterator

import pytest
import test_lodestar_studio_schedule_controls as cc
from lodestar_probe import multipart, request

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.web import lodestar_studio as studio
from schedule_forensics.web.lodestar_schedule import MAX_HELD

LANE, PHASE, AREA, PICKER, FLAG = cc.LANE, cc.PHASE, cc.AREA, cc.PICKER, cc.FLAG
MARKS, LEFT_NAME, TITLE, UNFLAGGED = cc.MARKS, cc.LEFT_NAME, cc.TITLE, cc.UNFLAGGED
TEXT1, TEXT4 = cc.TEXT1, cc.TEXT4

# --- the words, typed (the oracle) ---

#: LEAD NOTE (anti-weakening, ADR-0564): RE-PINNED BY NAME for LODESTAR 2.7 (build 2, item 10 —
#: added fields go to the Excel export only). The old clause, kept: "and you may add up to 6 more
#: fields to show beside each task; the slide draws those tasks …".
HELP = (
    "A native .mpp file or its MS Project XML (.xml), at most 64 MB: the file you drop and, for "
    "a .mpp, the MS Project XML it converts to. You choose its swimlane field from its Text "
    "fields (Text1 to Text30) and the include flag that marks the tasks to draw from its Flag "
    "fields (Flag1 to Flag20), and you may add up to 6 more fields, which are added as columns "
    "to the Excel export (never to the slide, the PowerPoint or the PDF); the slide draws those "
    "tasks with the start and finish dates the schedule stores — a diamond for "
    "a task the file marks as a milestone, a check beside a task at 100 % complete; the part of a "
    "task's bar done through its Stop date is shaded, to whole days (the whole bar once the task "
    "is complete). "
    # lead note (2026-12-28, ADR-0598): WAS "(the whole bar once the task is complete; a summary's
    # bar never is)."
    "A summary's bar is shaded to the file's status date, or to the first day work under it was "
    "left undone. "
    # lead note: the next three sentences are LODESTAR 2.10's, on the number after a name
    "A bar in progress, a summary's too, has the file's own % complete after its name. Both "
    "look the same in every swimlane. The two can "
    "differ: the shading ends at a date, and time in which the work stopped counts in it. “Hide % "
    "complete” in the Format menu takes both off the slide. A task is "
    "known by its Unique ID, and Compare matches two schedules by it: a schedule has no header "
    "to set up. With a .mpp in both slots of Compare, set a target task to see each task's "
    "driving slack: how far it can slip before it pushes the target task to the right. A .mpp "
    "needs Java 17 or later and Marco's converter folder (mpxj); an .xml needs nothing more."
)
PICK_MORE = "Any other task: type its Unique ID above."
OUTSIDE = "The target, Unique ID {}, is not one of these tasks."
TWO_DAYS = "The change is not shown: PRIOR counts an 8-hour day and CURRENT a 10-hour day."
PRIOR_LACKS = "CURRENT does not show 1 of these fields: the tables show a PRIOR field only where "
PRIOR_LACKS += "CURRENT shows it too."
CURRENT_LACKS = "PRIOR does not show 2 of these fields: the tables leave them blank for PRIOR."
NEEDS_FILE = cc.NEEDS_FILE
SLACK_WHERE = (
    "Driving-slack values are in the tables under the slide (DATA) and in the Excel export "
    "whenever a target is set."
)


# --- the schedules ---


def _two_days() -> bytes:
    """CURRENT on a 10-hour day: the project calendar's afternoon ends at 19:00 (per_day 600)."""
    out = cc.CURRENT_XML.replace(b"<ToTime>17:00:00</ToTime>", b"<ToTime>19:00:00</ToTime>")
    assert out != cc.CURRENT_XML
    return out


def _without_text(data: bytes, field_id: int) -> bytes:
    """The schedule with one custom field taken out: its definition and every value."""
    text = data.decode()
    text = re.sub(
        rf"<ExtendedAttribute><FieldID>{field_id}</FieldID>.*?</ExtendedAttribute>", "", text
    )
    assert str(field_id) not in text
    return text.encode()


def _renamed(data: bytes, old: str, new: str) -> bytes:
    out = data.replace(f"<Name>{old}</Name>".encode(), f"<Name>{new}</Name>".encode())
    assert out != data
    return out


def _aliased(data: bytes, old: str, new: str) -> bytes:
    """The schedule with one custom field's ALIAS (its label) changed: the same field, another
    name for it."""
    out = data.replace(f"<Alias>{old}</Alias>".encode(), f"<Alias>{new}</Alias>".encode())
    assert out != data
    return out


def _many(selected: int, left: int = 0) -> bytes:
    """``selected`` flagged tasks in one swimlane, then ``left`` flagged tasks with no swimlane
    value (``select()`` leaves them out); a chain 1 → 2 → … so a target has a path."""
    tasks = [
        cc._task(n, f"Task {n}", cc.MON, "Lane", *((cc._link(n - 1),) if n > 1 else ()))
        for n in range(1, selected + 1)
    ]
    tasks += [cc._task(n, f"Gone {n}", cc.TUE, "") for n in range(1000, 1000 + left)]
    text = cc.PRIOR_XML.decode()
    head = text.split("<Tasks>")[0]
    return f"{head}<Tasks>{''.join(tasks)}</Tasks></Project>".encode()


# --- the live server ---


@pytest.fixture
def live() -> Iterator[cc.Live]:
    st = LodestarState(onepager_today=None)
    srv = LodestarServer(0, st, cc.TODAY)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield cc.Live(srv, st, thread)
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def _pair(live: cc.Live, prior: bytes = cc.PRIOR_XML, current: bytes = cc.CURRENT_XML) -> None:
    cc._drop(live, "March.xml", prior, "prior")
    cc._drop(live, "April.xml", current, "current")


def _section(live: cc.Live) -> str:
    return cc._text(live.page("compare").block("lsSlack", "section"))


def _card(live: cc.Live, slot: str) -> str:
    page = "timeline" if slot == "list" else "compare"
    return cc._text(live.page(page).block(cc.CARD[slot], "details"))


def _restore(live: cc.Live, deck: bytes, page: str = "compare") -> None:
    body, ctype = multipart({}, "deck.pptx", deck)
    route = "/onepager-compare/restore/upload" if page == "compare" else "/onepager/restore/upload"
    got = request(live.port, "POST", route, body=body, headers=[("Content-Type", ctype)])
    assert got.status == 303, got.text[:200]


def _picker(page: cc.Page) -> cc.Form:
    (got,) = [f for f in page.reader.forms if f.attrs.get("id") == "lsTargetPickForm"]
    return got


# --- 1. take-fields ---


@pytest.mark.parametrize("waits", ["prior", "current"])
def test_a_schedule_that_waits_beside_a_mapped_one_takes_its_fields_in_one_press(
    live: cc.Live, waits: str
) -> None:
    """Both schedules loaded unmapped; the OTHER slot's fields chosen with two extras. The card
    that waits offers ONE form, ``lsTakeForm<Sfx>``, that sends the whole mapping on purpose —
    ``slot``, ``lane``, ``include``, ``extra1``, ``extra2`` — and ONE nameless button "Use the
    <OTHER> schedule's fields" whose keyboard goes next to the card's swimlane select; beside it
    the labels of those fields in THIS file (page only). Pressed: ONE step, the pair compares.
    Red before P2: no form carried ``take-fields``."""
    other = "current" if waits == "prior" else "prior"
    sfx = waits.capitalize()
    # the waiting file calls Text2 by its OWN alias: the line beside the button says THIS file's
    # label, never the other file's ("Phase") — P2V-2
    own = "ZQXWAITPHASEQZX"
    waiting = _aliased(cc.PRIOR_XML if waits == "prior" else cc.CURRENT_XML, "Phase", own)
    _pair(live, **{waits: waiting})
    live.press("/onepager-compare/mapping", {"slot": other, "lane": LANE, "include": FLAG})
    for key in (PHASE, AREA):
        live.press("/onepager-compare/mapping", {"slot": other, "add": key})
    page = live.page("compare")
    take = page.one("/onepager-compare/mapping", "take-fields")
    assert take.attrs["id"] == f"lsTakeForm{sfx}"
    assert take.buttons == [f"Use the {other.upper()} schedule's fields"]
    assert take.body() == {
        "slot": waits,
        "lane": LANE,
        "include": FLAG,
        "extra1": PHASE,
        "extra2": AREA,
    }
    button = cc._attrs_of(page, f"lsTake{sfx}")
    assert button["data-ls-focus-next"] == f"lsLane{sfx}" and not button.get("name")
    card = _card(live, waits)
    said = "Swimlane field: Swimlane (Text1); include flag: One Pager (Flag1); extra fields: "
    said += f"{own} (Text2), {MARKS} (Text3)"
    assert said in card, card
    assert "Phase (Text2)" not in card, "the other file's label, not this file's"
    assert "<b>'s" not in page.block(cc.CARD[waits], "details")
    assert live.api("compare")["kind"] == "unusable"
    steps = len(live.log())
    assert live.press("/onepager-compare/mapping", take.body()) == (
        f"/onepager-compare#{cc.CARD[waits]}"
    )
    docs = dict(zip(("prior", "current"), live.docs(), strict=True))
    assert docs[waits] is not None and docs[other] is not None
    assert docs[waits].mapping == docs[other].mapping
    assert (
        len(live.log()) == steps + 1
        and live.log()[-1] == f"{waits.upper()} schedule fields changed"
    )
    assert live.api("compare")["kind"] == "slide"
    assert live.page("compare").forms("/onepager-compare/mapping", "take-fields") == []
    # nothing of the labels leaves: the log names the slot alone
    assert [x for x in live.log() if "Text" in x or "Phase" in x or own in x] == []


def test_take_fields_is_not_offered_where_this_file_lacks_the_fields(live: cc.Live) -> None:
    """A file that lacks the other schedule's SWIMLANE field is offered nothing to take; a file
    that lacks one of its EXTRAS is offered the rest, says how many it keeps, and the form never
    sends the field it lacks. Not offered on a card whose fields are chosen, nor on the
    Timeline."""
    _pair(live, current=_without_text(cc.CURRENT_XML, TEXT1))
    cc._choose(live, "prior")
    page = live.page("compare")
    assert page.forms("/onepager-compare/mapping", "take-fields") == []
    # partly chosen (P2V-1): its OWN swimlane chosen, its include flag not. Taking the other
    # fields would keep no swimlane, so nothing is offered — a form here would post an empty
    # mapping over the swimlane the person chose.
    live.press("/onepager-compare/mapping", {"slot": "current", "lane": PHASE, "include": ""})
    _prior, current = live.docs()
    assert current is not None and current.mapping is not None and current.mapping.lane == PHASE
    assert live.page("compare").forms("/onepager-compare/mapping", "take-fields") == []
    live.press("/onepager-compare/clear", {})
    _pair(live, current=_without_text(cc.CURRENT_XML, TEXT4))
    cc._choose(live, "prior")
    for key in (PHASE, PICKER):
        live.press("/onepager-compare/mapping", {"slot": "prior", "add": key})
    take = live.page("compare").one("/onepager-compare/mapping", "take-fields")
    assert take.body() == {"slot": "current", "lane": LANE, "include": FLAG, "extra1": PHASE}
    assert "This file carries 1 of its 2 extra fields: the rest are left out." in _card(
        live, "current"
    )
    live.press("/onepager-compare/mapping", take.body())
    _prior, current = live.docs()
    assert current is not None and current.mapping is not None
    assert current.mapping.extras == (PHASE,)
    assert live.page("compare").forms("/onepager-compare/mapping", "take-fields") == []
    cc._drop(live, "March.xml", cc.PRIOR_XML)
    assert live.page("timeline").forms("/onepager/mapping", "take-fields") == []


# --- 2. what the tables do with an extra the other slot lacks ---


def _compared_xlsx(live: cc.Live) -> list[list[tuple[str, str]]]:
    """The workbook's compared sheet: each row's (column letter, text) cells."""
    book = cc._export(live, "xlsx", "onepager-compare")
    with zipfile.ZipFile(io.BytesIO(book)) as z:
        x = z.read("xl/worksheets/sheet1.xml").decode()
    return [
        [(ref, html.unescape(re.sub(r"<[^>]+>", "", v))) for ref, v in cells]
        for cells in (
            re.findall(r'<c r="([A-Z]+)\d+"[^>]*?(?:/>|>(.*?)</c>)', row, re.S)
            for row in re.findall(r"<row[^>]*>(.*?)</row>", x, re.S)
        )
    ]


def test_what_the_tables_do_with_an_extra_the_other_slot_lacks_is_said_on_each_card(
    live: cc.Live,
) -> None:
    """The tables show a "Prior / Current" pair per field CURRENT shows (G34; extras pair by
    key). CURRENT shows Phase and Text4's, PRIOR shows Area and Text4's: PRIOR's Area is in no
    table, CURRENT's Phase is blank for PRIOR — on the page and in the workbook (EXECUTED here,
    the oracle of the two sentences). Each card says it in one line; fields both show say
    nothing."""
    cc._mapped_pair(live)
    for slot, keys in (("current", (PHASE, PICKER)), ("prior", (AREA, PICKER))):
        for key in keys:
            live.press("/onepager-compare/mapping", {"slot": slot, "add": key})
    page = live.page("compare")
    drawer = page.text[page.text.index("<caption>Compared") :]
    drawer = drawer[: drawer.index("</table>")]
    heads = [html.unescape(h) for h in re.findall(r"<th>(.*?)</th>", drawer)]
    # LODESTAR 2.6 (the operator's request of 2026-12-18): the file each side is in follows the
    # pairs (which were the last four columns); LODESTAR 2.7 (item 2): a pair of schedules' table
    # then ENDS with what pushed each slipped task — appended, so the pairs sit at -8:-4
    assert heads[-4:] == ["Prior schedule", "Current schedule", "Pushed by (Unique ID)", "Why"]
    assert heads[-8:-4] == [
        "Prior Phase (Text2)",
        "Current Phase (Text2)",
        f"Prior {cc.PICKER_ALIAS} (Text4)",
        f"Current {cc.PICKER_ALIAS} (Text4)",
    ]
    assert not [h for h in heads if "Text3" in h]
    first = re.findall(r"<td[^>]*>(.*?)</td>", drawer.split("<tbody>")[1].split("</tr>")[0])
    assert [cc._text(c) for c in first[-8:-4]] == ["—", "Phase 1", "Kept", "Kept"]
    sheet = _compared_xlsx(live)
    head = dict((text, ref) for ref, text in sheet[0])
    prior_phase = head["Prior Phase (Text2)"]
    assert [dict(row).get(prior_phase) for row in sheet[1:5]] == [None] * 4
    assert [dict(row).get(head["Current Phase (Text2)"]) for row in sheet[1:5]] == [
        "Phase 1",
        "Phase 2",
        "Phase 3",
        "Phase 4",
    ]
    assert not [t for t in head if "Text3" in t]
    # ... and so each card says
    assert PRIOR_LACKS in _card(live, "prior")
    assert "PRIOR does not show 1 of these fields: the tables leave it blank for PRIOR." in _card(
        live, "current"
    )
    live.press("/onepager-compare/mapping", {"slot": "current", "add": "std:Actual Start"})
    assert CURRENT_LACKS in _card(live, "current")
    # the same fields on both: neither card says anything
    for key in (PHASE, "std:Actual Start"):
        live.press("/onepager-compare/mapping", {"slot": "current", "remove": key})
    live.press("/onepager-compare/mapping", {"slot": "current", "add": AREA})
    live.press("/onepager-compare/mapping", {"slot": "current", "remove": PICKER})
    live.press("/onepager-compare/mapping", {"slot": "current", "add": PICKER})
    text = cc._text(live.page("compare").text)
    assert "does not show" not in text, text[text.find("does not show") - 80 :][:200]


# --- 3. the help ---


def test_the_help_says_what_the_card_offers_the_size_and_driving_slack(live: cc.Live) -> None:
    """The help said "the Yes / No field" (the card offers Flag fields) and no size. Now it names
    the Text and Flag fields, the six extras, the 64 MB a schedule may be — the dropped file and
    the XML a .mpp converts to (``MAX_SCHEDULE_BYTES`` caps both: the server's body cap and the
    converter's stop) — and driving slack in ruling 17's words. On both empty pages. Since stage
    D2e (LODESTAR 2.5, R-46) it also says what the shading on a bar is: the part done through the
    Stop date, to whole days (``HELP`` gained that clause; red on 7c0fed12, which lacks it)."""
    assert html.unescape(re.sub(r"<[^>]*>", "", studio.SCHEDULE_HELP)) == HELP
    for page in ("timeline", "compare"):
        text = " ".join(html.unescape(re.sub(r"<[^>]*>", "", live.page(page).text)).split())
        assert HELP in text, page


# --- 4. the picker (LAW 1) ---


def test_the_picker_lists_only_the_selected_tasks_and_sets_the_target(live: cc.Live) -> None:
    """The picker lists CURRENT's SELECTED tasks — its ``items`` — by bare Unique ID, labelled
    "<Unique ID> — <name>": never task 0 (the Title), 5 (left out) or 7 (unflagged, whose name
    is on no page and in no ``/api/state``). No empty option, no ``data-ls-auto``; ONE nameless
    button "Use this task". Pressed: the target, one step, labelled by Unique ID alone. A name
    with the five marks makes no element. Nothing of the picker leaves: the exports carry no
    name the slide does not carry. Red before P2: no picker."""
    _pair(live, current=_renamed(cc.CURRENT_XML, "Design", html.escape(MARKS, quote=False)))
    cc._choose(live, "prior")
    cc._choose(live, "current")
    page = live.page("compare")
    pick = _picker(page)
    assert pick.action == "/onepager-compare/target"
    assert pick.offers["target"] == [
        ("1", f"1 — {MARKS}"),
        ("2", "2 — Build"),
        ("3", "3 — Test"),
        ("4", "4 — Ship"),
    ]
    _prior, current = live.docs()
    assert current is not None
    assert [v for v, _l in pick.offers["target"]] == [it.uid for it in current.items]
    select = cc._attrs_of(page, "lsTargetPick")
    assert "data-ls-auto" not in select and select["name"] == "target"
    assert pick.buttons == ["Use this task"] and "target-set" in pick.options
    assert "<b>'s" not in page.block("lsSlack", "section")
    cc._nowhere(live, UNFLAGGED, TITLE)
    assert LEFT_NAME not in page.block("lsTargetPickForm", "form")
    steps = len(live.log())
    assert live.press(pick.action, pick.body(target="3")) == "/onepager-compare#lsSlack"
    assert cc._slack(live)[0] == 3 and len(live.log()) == steps + 1
    assert live.log()[-1] == "Driving-slack target: Unique ID 3"
    after = _picker(live.page("compare"))
    assert after.body() == {"target": "3"}, "the picker shows the target in force"
    cc._nowhere(live, UNFLAGGED, TITLE)
    for fmt in ("pptx", "pdf", "xlsx"):
        data = cc._export(live, fmt, "onepager-compare")
        assert cc._leaks(data, UNFLAGGED, TITLE, LEFT_NAME, cc.PICKER_ALIAS) == [], fmt
    assert [x for x in live.log() if "Build" in x or "Test" in x or "Ship" in x] == []


def test_the_picker_stops_at_its_cap_and_says_how_to_reach_any_other_task(live: cc.Live) -> None:
    """305 selected tasks: the picker lists the first 300 in the schedule's order, then ONE line
    says how to reach any other; the typed box still sets task 305. Under the cap, no line."""
    data = _many(305)
    _pair(live, data, data)
    cc._choose(live, "prior")
    cc._choose(live, "current")
    page = live.page("compare")
    offers = _picker(page).offers["target"]
    assert len(offers) == 300 and offers[0] == ("1", "1 — Task 1") and offers[-1][0] == "300"
    assert PICK_MORE in _section(live)
    live.press("/onepager-compare/target", {"target": "305"})
    assert cc._slack(live)[0] == 305
    live.press("/onepager-compare/clear", {})
    cc._mapped_pair(live)
    assert PICK_MORE not in _section(live)


@pytest.mark.parametrize("typed", ["7", "5"])
def test_a_target_outside_the_selected_tasks_is_said_beside_the_picker(
    live: cc.Live, typed: str
) -> None:
    """P2V-4: a TYPED target that is not one of CURRENT's selected tasks (7 unflagged, 5 left
    out) is no option of the picker, so a browser shows the picker's first task; ONE line beside
    the picker says so, by the Unique ID alone (no name: LAW 1), and the picker still has no
    empty option. A target the picker holds is shown selected and draws no such line; no target,
    no line. Red before the fix: no line ("152" on the SSI pair beside a picker reading 5538)."""
    cc._mapped_pair(live)
    assert "is not one of these tasks" not in _section(live)
    live.press("/onepager-compare/target", {"target": typed})
    assert cc._slack(live)[0] == int(typed)
    pick = _picker(live.page("compare"))
    assert typed not in [v for v, _l in pick.offers["target"]]
    assert "" not in [v for v, _l in pick.offers["target"]]
    assert OUTSIDE.format(typed) in _section(live)
    live.press(pick.action, pick.body(target="3"))
    assert cc._slack(live)[0] == 3
    assert _picker(live.page("compare")).body() == {"target": "3"}
    assert "is not one of these tasks" not in _section(live)


# --- 5. the box, 6. an 8-hour day ---


def test_the_target_box_takes_eighteen_digits_and_spaces_around_them(live: cc.Live) -> None:
    """The box's pattern is the action's: 1-18 digits, spaces around them (A: a target takes
    1-18 digits). Read as a browser reads ``pattern`` — anchored whole; and the action takes
    what the box lets through."""
    cc._mapped_pair(live)
    page = live.page("compare")
    pattern = cc._attrs_of(page, "lsTarget")["pattern"]
    assert pattern == r"\s*[0-9]{1,18}\s*"
    let = [v for v in ("4", " 4 ", "1" * 18, " " + "9" * 18 + " ") if re.fullmatch(pattern, v)]
    assert len(let) == 4
    assert [v for v in ("", "1" * 19, "4a", "-4", "4.0") if re.fullmatch(pattern, v)] == []
    live.press("/onepager-compare/target", {"target": " " + "9" * 18 + " "})
    assert cc._slack(live)[0] == int("9" * 18)


def test_the_two_day_lengths_line_reads_an_8_hour_day(live: cc.Live) -> None:
    """PRIOR on an 8-hour day, CURRENT on a 10-hour one: "PRIOR counts AN 8-hour day". Red before
    P2: "PRIOR counts a 8-hour day" (executed)."""
    _pair(live, current=_two_days())
    cc._choose(live, "prior")
    cc._choose(live, "current")
    live.press("/onepager-compare/target", {"target": "4"})
    assert ("change-on", TWO_DAYS) in live.page("compare").plain()


def test_a_day_length_takes_an_where_its_number_is_said_with_a_vowel() -> None:
    """The article of the two-day-lengths line, for every number said with a vowel first that a
    day can hold — 8 (and 8.5), 11 and 18 — and for the rest: "a". P2V-3: with 11 and 18
    dropped from the rule the line read "a 11-hour" / "a 18-hour" and every other test held."""
    minutes = (480, 510, 660, 1080, 450, 600, 420, 1440)
    assert [studio._day_hours(m) for m in minutes] == [
        "an 8-hour",
        "an 8.5-hour",
        "an 11-hour",
        "an 18-hour",
        "a 7.5-hour",
        "a 10-hour",
        "a 7-hour",
        "a 24-hour",
    ]


# --- 7. every state stage C's core left untested ---


STATES = [
    "two-days",
    "restored-section",
    "one-empty-slot",
    "rebuilt-card",
    "let-go-card",
    "left-out-past-cap",
    "no-path",
    "note",
    "swap-reason",
    "undo-each",
]


@pytest.mark.parametrize("state", STATES)
def test_every_state_the_core_left_untested(live: cc.Live, state: str) -> None:
    """The states stage C's core built and never tested (its notes, UNVERIFIED), each by form."""
    if state == "two-days":
        _pair(live, current=_two_days())
        cc._choose(live, "prior")
        cc._choose(live, "current")
        live.press("/onepager-compare/target", {"target": "4"})
        page = live.page("compare")
        assert page.forms("/onepager-compare/slack", "change-on") == []
        assert page.forms("/onepager-compare/slack", "show-on") != []
        assert ("change-on", TWO_DAYS) in page.plain()
        # a change left ON (same days), then a CURRENT on a 10-hour day: its Hide stays
        live.press("/onepager-compare/clear", {})
        cc._mapped_pair(live)
        live.press("/onepager-compare/target", {"target": "4"})
        live.press("/onepager-compare/slack", {"change": "on"})
        cc._drop(live, "May.xml", _two_days(), "current")
        assert cc._slack(live)[2] is True
        hide = live.page("compare").one("/onepager-compare/slack", "change-off")
        assert hide.buttons == ["Hide the change from PRIOR"]
        live.press("/onepager-compare/slack", hide.body())
        assert cc._slack(live)[2] is False
    elif state == "restored-section":
        cc._mapped_pair(live)
        live.press("/onepager-compare/target", {"target": "4"})
        live.press("/onepager-compare/slack", {"show": "on"})
        deck = cc._export(live, "pptx", "onepager-compare")
        live.press("/onepager-compare/clear", {})
        _restore(live, deck)
        assert [d is not None and d.schedule is None for d in live.docs()] == [True, True]
        page = live.page("compare")
        section = _section(live)
        assert "Target: Unique ID 4 — Ship" in section and "Driving slack: shown" in section
        assert (
            "target-set",
            "To choose another target, drop both schedules' files on their slots again.",
        ) in page.plain()
        assert page.forms("/onepager-compare/target", "target-set") == []
        assert page.one("/onepager-compare/slack", "show-off").buttons == ["Hide driving slack"]
        assert page.one("/onepager-compare/target", "target-clear").body() == {"action": "clear"}
        # a target posted there is refused: nothing holds the schedules
        steps = live.log()
        live.press("/onepager-compare/target", {"target": "3"})
        assert cc._slack(live)[0] == 4 and live.log() == steps
    elif state == "one-empty-slot":
        # CURRENT alone: no target and no switch can be set (SK8L-05) — the section's line, and
        # a target posted there is refused
        cc._drop(live, "April.xml", cc.CURRENT_XML, "current")
        cc._choose(live, "current")
        page = live.page("compare")
        line = "Driving slack needs a schedule in both slots — the PRIOR slot is empty."
        assert ("target-set show-on change-on", line) in page.plain()
        assert page.forms("/onepager-compare/target") == []
        assert page.forms("/onepager-compare/slack") == []
        steps = live.log()
        live.press("/onepager-compare/target", {"target": "4"})
        assert live.log() == steps
        assert [d.slack.target for d in live.docs() if d is not None and d.slack] in ([], [None])
    elif state == "rebuilt-card":
        import test_lodestar_schedule_words as census

        cc._mapped_pair(live)
        deck = census._without_record(cc._export(live, "pptx", "onepager-compare"))
        live.press("/onepager-compare/clear", {})
        _restore(live, deck)
        _prior, current = live.docs()
        assert current is not None and current.schedule is None and not current.schedule_digest
        page = live.page("compare")
        assert page.forms("/onepager-compare/mapping") == []
        card = _card(live, "current")
        assert "4 flagged: 4 selected in 2 swimlanes, 0 left out" in card, card
        assert ("lane include add remove", NEEDS_FILE) in page.plain()
        # the card says nothing of WHY; a change asked for says it, by the document's own state
        live.press("/onepager-compare/mapping", {"slot": "current", "lane": LANE})
        said = (
            "The CURRENT schedule is not held: the slide was rebuilt from the shapes of a deck "
            "that had lost its record. Drop its file on the CURRENT slot again to change its "
            "fields."
        )
        assert said in cc._text(live.page("compare").text)
        # no target stands: the line asks for "a" target, never "another"
        assert (
            "target-set",
            "To choose a target, drop both schedules' files on their slots again.",
        ) in page.plain()
    elif state == "let-go-card":
        import test_lodestar_schedule_words as census

        # MOVED BY NAME (LODESTAR 2.7, item 9, A188): the bound keeps EIGHT; nine is one past it
        for n in range(1, MAX_HELD + 2):
            cc._drop(live, f"plan{n}.xml", census._variant(n))
            live.press("/onepager/mapping", {"slot": "list", **census.MAP})
        for _ in range(2 * MAX_HELD + 4):
            live.press("/undo", {"next": "/onepager"})
            doc = live.state.onepager
            if doc is not None and doc.source == "plan1.xml":
                break
        doc = live.state.onepager
        assert doc is not None and doc.schedule is None and doc.schedule_digest
        page = live.page("timeline")
        assert page.forms("/onepager/mapping") == []
        assert ("lane include add remove", NEEDS_FILE) in page.plain()
        live.press("/onepager/mapping", {"slot": "list", "lane": LANE})
        said = (
            # MOVED BY NAME (LODESTAR 2.7, item 9, A188): the sentence names the bound, now eight
            "The schedule on the list slot is not held: Marco keeps at most 8 schedules in "
            "memory at a time, and this one was let go. Drop its file on the list slot again to "
            "change its fields."
        )
        assert said in cc._text(live.page("timeline").text)
    elif state == "left-out-past-cap":
        cc._drop(live, "Big.xml", _many(2, left=105))
        cc._choose(live, "list")
        card = _card(live, "list")
        assert "107 flagged: 2 selected in 1 swimlane, 105 left out" in card, card[:200]
        assert "Unique ID 1099 — Gone 1099 — no swimlane value" in card
        assert "Unique ID 1100 —" not in card
        assert "And more, by reason: 5 no swimlane value." in card
        block = live.page("timeline").block("lsLeftOut", "details")
        assert block.startswith("<details class=ls-sched-out data-ls-keep id=lsLeftOut>")
    elif state == "no-path":
        cc._mapped_pair(live)
        live.press("/onepager-compare/target", {"target": "7"})
        section = _section(live)
        for side in ("PRIOR", "CURRENT"):
            said = f"None of the 4 selected tasks of the {side} schedule has a logic path to "
            assert said + "Unique ID 7." in section, section
    elif state == "note":
        cur = cc.CURRENT_XML.replace(
            b"<UID>3</UID>", b"<UID>3</UID><CalendarUID>9</CalendarUID>", 1
        )
        _pair(live, current=cur)
        cc._choose(live, "prior")
        cc._choose(live, "current")
        live.press("/onepager-compare/target", {"target": "4"})
        said = (
            "CURRENT: 1 task on this path names a calendar the file does not define; the project "
            "calendar is used for them."
        )
        assert said in _section(live)
        assert "PRIOR: 1 task on this path" not in _section(live)
    elif state == "swap-reason":
        extra = cc._task(8, "Extra", cc.FRI, "Verification", cc._link(4))
        cur = cc.CURRENT_XML.replace(b"</Tasks>", extra.encode() + b"</Tasks>")
        _pair(live, current=cur)
        cc._choose(live, "prior")
        cc._choose(live, "current")
        live.press("/onepager-compare/target", {"target": "8"})
        assert "Unique ID 8 is not a task of the PRIOR schedule." in _section(live)
        assert [v for v, _l in _picker(live.page("compare")).offers["target"]][-1] == "8"
        live.press("/onepager-compare/swap", {})
        section = _section(live)
        assert "Unique ID 8 is not a task of the CURRENT schedule." in section
        assert "Unique ID 8 is not a task of the PRIOR schedule." not in section
        # the picker follows the NEW current: task 8 is no longer one of its selected tasks
        assert "8" not in [v for v, _l in _picker(live.page("compare")).offers["target"]]
    else:
        assert state == "undo-each"
        cc._mapped_pair(live)
        live.press("/onepager-compare/target", {"target": "4"})
        live.press("/onepager-compare/slack", {"show": "on"})
        live.press("/onepager-compare/slack", {"change": "on"})
        assert cc._slack(live) == (4, True, True)
        seen = []
        for _ in range(3):
            live.press("/undo", {"next": "/onepager-compare"})
            seen.append(cc._slack(live))
        assert seen == [(4, True, False), (4, False, False), (None, False, False)]
        assert "Target: Unique ID" not in _section(live)
    assert SLACK_WHERE in _section(live) or state in ("let-go-card", "left-out-past-cap")


# --- 10. the Compare drawer's caption ---


def test_the_compare_drawer_says_compared_tasks_of_a_pair_of_schedules(live: cc.Live) -> None:
    """A pair of SCHEDULES: "Compared tasks —"; a pair of Excel lists keeps "Compared rows —"
    byte for byte."""
    cc._mapped_pair(live)
    text = live.page("compare").text
    assert "<caption>Compared tasks — prior and current dates" in text
    assert "Compared rows" not in text
    live.press("/onepager-compare/clear", {})
    data = cc.twin_xlsx(list(cc.LIST_ROWS))
    cc._drop(live, "a.xlsx", data, "prior")
    cc._drop(live, "b.xlsx", data, "current")
    assert "<caption>Compared rows — prior and current dates" in live.page("compare").text


# --- 11 (7a). a crowded schedule's slides, said in a schedule's words ---


def test_a_crowded_schedule_says_its_slides_in_tasks_and_leaves_none_off(live: cc.Live) -> None:
    """Re-pinned by stage Pb (G4; was ``test_the_left_off_lead_of_a_schedule_slide_is_said_in_
    tasks``, whose left-off plumbing is gone — LEAD-RULINGS-A178 R-30): "nothing is left off the
    studio's slide" (ruling 23). The crowded schedule the OLD seam leaves tasks off is drawn on K
    slides; the state says so ONCE, in a schedule's words ("every flagged task", never a row),
    and nothing on it says a task is left off or that the slide does not fit."""
    from schedule_forensics.web.onepager import onepager_layout

    cc._drop(live, "Big.xml", _many(400))
    cc._choose(live, "list")
    lay = onepager_layout(live.state, cc.TODAY)
    assert lay is not None and lay.left_off, "the OLD seam leaves tasks off this slide"
    state = live.api("timeline")
    k = len(state["pages"])
    assert k >= 2
    # the state's data (its regions carry the static demo blurbs, "items left off are named")
    shown = json.dumps({k: v for k, v in state.items() if k != "regions"}, ensure_ascii=False)
    said = (
        f"This schedule needs {k} slides so that its labels stay readable (at least 5.0 pt): "
        "every flagged task is drawn once."
    )
    (assumed,) = [n for n in state["notices"] if n["key"] == "assumed"]
    assert assumed["items"][0] == said and assumed["items"].count(said) == 1, (k, assumed)
    for gone in ("left off", "does not fit one slide", "every row"):
        assert gone not in shown, gone
