"""The WHOLE schedule page with scripting OFF (LODESTAR 2.5, stage C's C10; no browser): every
option in every state, every control pressed, the stale form, the ways out.

Every state is one of ``schedule_page.STATES``, brought about through the real routes of a live
in-process server; the page is read by ``schedule_page.NoScriptReader`` (what a browser with
scripting off shows and posts) and every press goes to the form's own ``action``. The census's
expectations are TYPED below — per slot kind and per pair kind, from CONTRACT D5, ruling 15 (as
the session-7 map C-M4 §1 tables it) and the rule "what turns an option ON or sets it is hidden
where it cannot work, with ONE plain line; what turns it OFF or clears it is shown wherever a
document holds the state" — and never read off the page judged.

The answers a press may give (item 4): (i) a 303 to its own anchor, ONE log step, one undo gives
back exactly the session before and one redo the session after; (ii) a 303, nothing changed,
nothing logged, the refusal's sentence on the next page; (iii) a no-op (nothing changed, nothing
logged, no sentence); (iv) "posts nothing" (a ``required`` control empty, a value its ``pattern``
refuses); (v) "no press" (a disabled button). Never a 404 / 500, never a silent change, never two
steps. The header's Undo and Redo are the log's own moves (a step back / forward, exactly); Quit
is not pressed — it stops the server and the bridge for the whole process (``conftest.py``).
"""

from __future__ import annotations

import gzip
import html
import json
import re
import time
import zipfile
from collections.abc import Callable, Iterator
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from typing import Any

import pytest
from lodestar_probe import HEAD, multipart, request, twin_xlsx
from schedule_page import (
    _MESSAGE_ATTRS,
    AREA,
    CROWD,
    CURRENT_XML,
    FLAG,
    FLAG_DEFS,
    LANE,
    LEFT_NAME,
    MARKS,
    NO_PRESS,
    NOTES,
    PATH,
    PHASE,
    PICKER,
    PICKER_ALIAS,
    POSTS_NOTHING,
    PRIOR_XML,
    PROPERTIES,
    REGION,
    STATES,
    T5,
    T6,
    T7,
    TEXT_DEFS,
    UNFLAGGED,
    WIDER,
    NoScriptReader,
    PageForm,
    PageView,
    Scope,
    Server,
    built,
    close_all,
    lend,
    put_back,
    snapshot,
    text_of,
)
from test_lodestar_studio_schedule_controls import (
    NEEDS_FILE,
    NOBODY,
    WAITS_CURRENT,
    WAITS_PRIOR,
    _leaks,
)

from schedule_forensics.reports import onepager as op
from schedule_forensics.web.lodestar_history import capture
from schedule_forensics.web.lodestar_schedule import counts


@pytest.fixture(scope="module", autouse=True)
def _servers() -> Iterator[None]:
    yield
    close_all()


@pytest.fixture
def scope(request: pytest.FixtureRequest) -> Iterator[Scope]:
    yield from lend(request.param)


# --- the census's oracle, TYPED ------------------------------------------------------------------

#: The options a slot's card offers, and the pair's (each switch ON and OFF, two rows).
CARD_OPTIONS = ("lane", "include", "add", "remove", "take-fields")
SLACK_OPTIONS = ("target-set", "target-clear", "show-on", "show-off", "change-on", "change-off")
OPTIONS = CARD_OPTIONS + SLACK_OPTIONS
#: C = the control; L = exactly ONE plain line naming the option; N = neither. The answer of a
#: hand-made POST: "+" done (one step), "x" refused by name (nothing changed or logged), "0" a
#: no-op; "0x" either (an OFF or a clear with nothing to turn off or clear).
SLOT_TABLE: dict[str, dict[str, tuple[str, str]]] = {
    # no document: no card and no line of its own (the drop zone invites the file)
    "empty": dict.fromkeys(CARD_OPTIONS, ("N", "x")),
    # an Excel list has no fields: hidden, one line
    "excel": {**dict.fromkeys(CARD_OPTIONS[:4], ("L", "x")), "take-fields": ("N", "x")},
    # an Excel pair: the PAGE's one line stands for every option (the pair table counts it)
    "excel-in-pair": dict.fromkeys(CARD_OPTIONS, ("N", "x")),
    # a held schedule whose fields are not chosen: the card is the only place to choose them
    "unmapped": {
        "lane": ("C", "+"),
        "include": ("C", "+"),
        "add": ("C", "+"),
        "remove": ("N", "x"),
        "take-fields": ("N", "+"),
    },
    # the same, waiting beside a HELD schedule whose fields are chosen: "use its fields" offered
    "waits": {
        "lane": ("C", "+"),
        "include": ("C", "+"),
        "add": ("C", "+"),
        "remove": ("N", "x"),
        "take-fields": ("C", "+"),
    },
    # swimlane, include and one extra (Phase) chosen
    "mapped": {
        "lane": ("C", "+"),
        "include": ("C", "+"),
        "add": ("C", "+"),
        "remove": ("C", "+"),
        "take-fields": ("N", "0"),
    },
    # six extras: no seventh, one line; each can still be removed
    "six": {
        "lane": ("C", "+"),
        "include": ("C", "+"),
        "add": ("L", "x"),
        "remove": ("C", "+"),
        "take-fields": ("N", "+"),
    },
    # restored, rebuilt or let go: no control, one line asking for the file
    "notheld": {**dict.fromkeys(CARD_OPTIONS[:4], ("L", "x")), "take-fields": ("N", "x")},
    # no Text and no Flag field: neither select, a line each; "add" still offers the standard fields
    "nofields": {
        "lane": ("L", "x"),
        "include": ("L", "x"),
        "add": ("C", "x"),
        "remove": ("N", "x"),
        "take-fields": ("N", "x"),
    },
    # Text fields but no Flag field: no include select, one line
    "noflag": {
        "lane": ("C", "+"),
        "include": ("L", "x"),
        "add": ("C", "+"),
        "remove": ("N", "x"),
        "take-fields": ("N", "x"),
    },
}
_OFF = ("N", "0x")
PAIR_TABLE: dict[str, dict[str, tuple[str, str]]] = {
    # the Timeline: no section; a schedule's card says driving slack is on Compare (one line)
    "timeline-none": dict.fromkeys(SLACK_OPTIONS, ("N", "x")),
    # NOTE ZF-04: a Timeline schedule NOT held (restored, let go) has no such line (the card's
    # "drop the file again" line stands for its fields only) — typed as the tree has it
    "timeline-notheld": dict.fromkeys(SLACK_OPTIONS, ("N", "x")),
    "timeline-schedule": {
        "target-set": ("L", "x"),
        "target-clear": ("N", "x"),
        "show-on": ("L", "x"),
        "show-off": ("N", "x"),
        "change-on": ("L", "x"),
        "change-off": ("N", "x"),
    },
    "empty": {
        "target-set": ("N", "x"),
        "target-clear": _OFF,
        "show-on": ("N", "x"),
        "show-off": _OFF,
        "change-on": ("N", "x"),
        "change-off": _OFF,
    },
    # a pair with no schedule (two Excel lists) and a schedule beside an empty slot or an Excel
    # list that holds no target: what sets or turns on is hidden, one line
    "excel": {
        "target-set": ("L", "x"),
        "target-clear": _OFF,
        "show-on": ("L", "x"),
        "show-off": _OFF,
        "change-on": ("L", "x"),
        "change-off": _OFF,
    },
    "one": {
        "target-set": ("L", "x"),
        "target-clear": _OFF,
        "show-on": ("L", "x"),
        "show-off": _OFF,
        "change-on": ("L", "x"),
        "change-off": _OFF,
    },
    # the same, its schedule STILL holding target 4 and both switches ON: the ways out stay
    "one-held": {
        "target-set": ("L", "x"),
        "target-clear": ("C", "+"),
        "show-on": ("L", "0x"),
        "show-off": ("C", "+"),
        "change-on": ("L", "0x"),
        "change-off": ("C", "+"),
    },
    # two held schedules, no target: set it; no switch can be turned on from the page (one
    # line) — a hand-made POST that turns one ON is DONE (the lead's ruling on ZF-03, below)
    "held-none": {
        "target-set": ("C", "+"),
        "target-clear": _OFF,
        "show-on": ("L", "+"),
        "show-off": _OFF,
        "change-on": ("L", "+"),
        "change-off": _OFF,
    },
    "target": {
        "target-set": ("C", "+"),
        "target-clear": ("C", "+"),
        "show-on": ("C", "+"),
        "show-off": ("N", "0"),
        "change-on": ("C", "+"),
        "change-off": ("N", "0"),
    },
    "target-on": {
        "target-set": ("C", "+"),
        "target-clear": ("C", "+"),
        "show-on": ("N", "0"),
        "show-off": ("C", "+"),
        "change-on": ("N", "0"),
        "change-off": ("C", "+"),
    },
    # both ON, the target then cleared: the Hides stay (G39's trap)
    "on-no-target": {
        "target-set": ("C", "+"),
        "target-clear": _OFF,
        "show-on": ("L", "0x"),
        "show-off": ("C", "+"),
        "change-on": ("L", "0x"),
        "change-off": ("C", "+"),
    },
    # 480 / 600 minutes a day: "show the change" cannot work — hidden, one line
    "two-days": {
        "target-set": ("C", "+"),
        "target-clear": ("C", "+"),
        "show-on": ("C", "+"),
        "show-off": ("N", "0"),
        "change-on": ("L", "x"),
        "change-off": ("N", "0"),
    },
    # the same reached AFTER the change was ON: its Hide stays, and ONE line says the change is
    # not computed across two day lengths (ZF-01: no line while it reads "shown")
    "two-days-change-on": {
        "target-set": ("C", "+"),
        "target-clear": ("C", "+"),
        "show-on": ("N", "0"),
        "show-off": ("C", "+"),
        "change-on": ("L", "0x"),
        "change-off": ("C", "+"),
    },
    # a pair not held (restored; PRIOR restored, CURRENT dropped again) still holding target 4
    # and both switches ON: no new target (one line); the clear and the Hides stay
    "notheld-target": {
        "target-set": ("L", "x"),
        "target-clear": ("C", "+"),
        "show-on": ("N", "0"),
        "show-off": ("C", "+"),
        "change-on": ("N", "0"),
        "change-off": ("C", "+"),
    },
    # a pair not held with no target (rebuilt from a deck that lost its record; let go): the
    # same ruling — a switch turned ON by a hand-made POST is DONE
    "notheld-none": {
        "target-set": ("L", "x"),
        "target-clear": _OFF,
        "show-on": ("L", "+"),
        "show-off": _OFF,
        "change-on": ("L", "+"),
        "change-off": _OFF,
    },
}
#: THE LEAD'S RULING ON ZF-03 (typed above, rows ``held-none`` and ``notheld-none``): a switch is a
#: setting of the documents, set "with or without a target" (``_slack``'s docstring, stage C's
#: core). The page hides "Show" with one line; a hand-made POST that turns a switch ON with no
#: target is ACCEPTED — ONE undoable step that paints nothing until a target is set. D5's
#: backstop is for what a loaded FILE cannot support, and a missing target is not a file's limit.
#: The WORDS of a plain line, typed where they are a state's own (pair kind, option): the two
#: day lengths of the ``two-days`` states (CURRENT a 10-hour day) — while the change is OFF, and
#: while it is ON (ZF-01: true of that state, the Hide its way out).
LINE_WORDS: dict[tuple[str, str], str] = {
    ("two-days", "change-on"): (
        "The change is not shown: PRIOR counts an 8-hour day and CURRENT a 10-hour day."
    ),
    ("two-days-change-on", "change-on"): (
        "The change is not computed: PRIOR counts an 8-hour day and CURRENT a 10-hour day. "
        "Hide it, or load schedules that count the same day."
    ),
}
#: The pair kinds whose page holds ONE line standing for the card's options too (an Excel pair).
PAIR_FIELD_LINE = frozenset({"excel"})
#: The hand-made POST of each option (a slot's options name the slot).
CARD_BODY: dict[str, dict[str, str]] = {
    "lane": {"lane": REGION},
    "include": {"include": WIDER},
    "add": {"add": PICKER},
    "remove": {"remove": PHASE},
    "take-fields": {"lane": LANE, "include": FLAG, "extra1": PHASE},
}
SLACK_BODY: dict[str, tuple[str, dict[str, str]]] = {
    "target-set": ("target", {"target": "3"}),
    "target-clear": ("target", {"action": "clear"}),
    "show-on": ("slack", {"show": "on"}),
    "show-off": ("slack", {"show": "off"}),
    "change-on": ("slack", {"change": "on"}),
    "change-off": ("slack", {"change": "off"}),
}
#: Where each schedule form lands (``server._FIELDS_LANDING`` / ``_LANDING``, typed).
LANDING = {
    ("/onepager/mapping", "list"): "/onepager#lsFields",
    ("/onepager-compare/mapping", "prior"): "/onepager-compare#lsFieldsPrior",
    ("/onepager-compare/mapping", "current"): "/onepager-compare#lsFieldsCurrent",
    ("/onepager-compare/target", ""): "/onepager-compare#lsSlack",
    ("/onepager-compare/slack", ""): "/onepager-compare#lsSlack",
}
CARD_ID = {"list": "lsFields", "prior": "lsFieldsPrior", "current": "lsFieldsCurrent"}


def _slots(page: str) -> tuple[str, ...]:
    return ("list",) if page == "timeline" else ("prior", "current")


# --- what a press did -----------------------------------------------------------------------------


def _said(s: Server, page: str) -> tuple[Any, bool]:
    st = s.state
    if page == "compare":
        return st.onepager_compare_msg, bool(st.onepager_compare_is_error)
    return st.onepager_msg, bool(st.onepager_is_error)


def _outcome(s: Server, page: str, act: Callable[[], Any]) -> tuple[str, str]:
    """``(answer, why)``: what ``act`` did to the session — "+" ONE step and a change, "x" a
    refusal by name (nothing changed or logged, the sentence on the next page), "0" a no-op —
    or a description of what it did instead (a silent change, two steps, …)."""
    before, steps = capture(s.state), len(s.state.history.past)
    reply = act()
    status = getattr(reply, "status", 200)
    if status not in (200, 303):
        return "!", f"answered {status}"
    after, now = capture(s.state), len(s.state.history.past)
    moved = any(a is not b and a != b for a, b in zip(before, after, strict=True))
    msg, error = _said(s, page)
    if isinstance(reply, dict):
        # the studio's own door answers with the page's state: its banner is the sentence (the
        # page's script shows it), taken as a page view takes it
        assert msg is None, ("an /api answer left a sentence for the next page view", msg)
        said = reply.get("banner") or {}
        msg, error = said.get("text") or None, said.get("status") == "warn"
        if error and msg and not moved and now == steps:
            return "x", str(msg)
    if moved and now == steps + 1:
        return "+", ""
    if moved:
        return "!", f"a change logged as {now - steps} steps"
    if now != steps:
        return "!", f"{now - steps} steps logged and nothing changed"
    if error and msg:
        shown = s.page(page).banner()
        if text_of(str(msg)) not in shown:
            return "!", f"refused, but the page does not say it: {msg!r} / {shown!r}"
        return "x", str(msg)
    if msg:
        return "!", f"nothing changed but a sentence was left: {msg!r}"
    return "0", ""


def _post_card(s: Server, page: str, slot: str, option: str) -> Any:
    route = f"{PATH[page]}/mapping"
    return s.post(route, {"slot": slot, **CARD_BODY[option]})


def _post_slack(s: Server, page: str, option: str) -> Any:
    verb, body = SLACK_BODY[option]
    if page == "timeline":
        # the Timeline has no form route for them: the studio's own door, as the page would call
        return s.api(verb, page="timeline", **body)
    return s.post(f"/onepager-compare/{verb}", body)


# --- 3: THE CENSUS (ruling 15) --------------------------------------------------------------------


def _forms_inside(page_text: str, markup: str, forms: list[Any]) -> list[Any]:
    """The forms whose own ``id`` appears inside ``markup`` (a card, the section)."""
    return [f for f in forms if f.ident and re.search(rf'\bid="?{re.escape(f.ident)}[" >]', markup)]


CENSUS = [(name, option) for name in STATES for option in OPTIONS]


@pytest.mark.parametrize(
    ("scope", "option"),
    CENSUS,
    ids=[f"{n}-{o}" for n, o in CENSUS],
    indirect=["scope"],
)
def test_every_option_is_a_control_or_one_plain_line_in_every_state(
    scope: Scope, option: str
) -> None:
    """Per (state, option): the control, or exactly ONE ``ls-plain`` line whose
    ``data-ls-stands-for`` names the option, or neither — as the typed tables say; and what the
    action answers when asked anyway by a hand-made POST (done, refused by name with nothing
    changed and nothing logged, or a no-op)."""
    s = scope.server
    state = scope.state
    page = s.page(state.page)
    with_option = [f for f in page.forms if option in f.options]
    lines = [text for stands, text in page.plain() if option in stands]
    if option in CARD_OPTIONS:
        wants = [SLOT_TABLE[kind][option] for kind in state.slots]
        held = 0
        for slot, (presence, _answer) in zip(_slots(state.page), wants, strict=True):
            card = page.block(CARD_ID[slot], "details")
            here = _forms_inside(page.text, card, with_option) if card else []
            held += len(here)
            assert bool(here) == (presence == "C"), (slot, presence, [f.ident for f in here])
        assert held == len(with_option), ("a control outside its card", option)
        expected_lines = sum(p == "L" for p, _a in wants) + (
            state.pair in PAIR_FIELD_LINE and option != "take-fields"
        )
    else:
        presence, _answer = PAIR_TABLE[state.pair][option]
        section = page.block("lsSlack", "section")
        here = _forms_inside(page.text, section, with_option) if section else []
        assert len(here) == len(with_option), ("a control outside the section", option)
        assert bool(here) == (presence == "C"), (presence, [f.ident for f in here])
        expected_lines = int(presence == "L")
    assert len(lines) == expected_lines, (expected_lines, lines)
    if (state.pair, option) in LINE_WORDS:
        assert lines == [LINE_WORDS[state.pair, option]], lines
    # asked anyway, by a hand-made POST
    if option in CARD_OPTIONS:
        for slot, kind in zip(_slots(state.page), state.slots, strict=True):
            put_back(s, scope.snap)
            want = SLOT_TABLE[kind][option][1]
            got, why = _outcome(
                s, state.page, lambda slot=slot: _post_card(s, state.page, slot, option)
            )
            assert got in want, (slot, kind, option, want, got, why)
    else:
        want = PAIR_TABLE[state.pair][option][1]
        got, why = _outcome(s, state.page, lambda: _post_slack(s, state.page, option))
        assert got in want, (state.pair, option, want, got, why)


# --- 4: every control does its job (scripting off) ------------------------------------------------

#: FINDING ZF-06 (a note, 2.4.0's Swap and Clear both): on an empty pair each changes nothing
#: and logs nothing, yet leaves "Prior and current swapped." / "Both lists cleared." for the
#: next page view.
SAYS_SO_AND_DOES_NOTHING = frozenset(
    {("c-empty", "/onepager-compare/swap"), ("c-empty", "/onepager-compare/clear")}
)
#: The header's Quit stops this process's server and bridge: never pressed here (``conftest``).
NOT_PRESSED = frozenset({"/quit"})
_INTERACTIVE = frozenset({"button", "input", "select", "textarea"})


def _press_form(s: Server, form: Any, body: list[tuple[str, str]]) -> Any:
    if "multipart" in form.attrs.get("enctype", ""):
        # a file box with no file chosen: the browser sends the part with an empty file name
        fields = dict(body)
        data, ctype = multipart(fields, "", b"")
        return request(
            s.port, "POST", form.action, body=data, headers=[("Content-Type", ctype)], timeout=60
        )
    return s.post(form.action, body)


def _landing_of(form: Any, body: list[tuple[str, str]]) -> str | None:
    slot = dict(body).get("slot", "") if form.action.endswith("/mapping") else ""
    return LANDING.get((form.action, slot))


@pytest.mark.parametrize("scope", list(STATES), indirect=True)
def test_every_control_of_every_state_does_its_job_or_says_why(scope: Scope) -> None:
    """Every visible interactive element is a form's control or a link (rule (v)); every button
    of every form, pressed as the reader says, gives one of the five answers — never a 404 / 500,
    a silent change or two steps; a change is undone whole by one undo and redone by one redo."""
    s = scope.server
    state = scope.state
    page = s.page(state.page)
    dead = [
        (e.tag, e.attrs.get("id", ""), e.attrs.get("class", ""))
        for e in page.reader.elements
        if e.visible
        and (
            (e.tag in _INTERACTIVE and e.form is None)
            or (e.tag == "a" and not e.attrs.get("href"))
            or (e.attrs.get("role") in ("button", "link", "switch") and e.form is None)
        )
    ]
    assert dead == [], dead
    seen: list[tuple[str, str, str]] = []
    for form in page.forms:
        if form.action in NOT_PRESSED:
            continue
        for button in form.buttons:
            put_back(s, scope.snap)
            body = form.body(button)
            if body in (NO_PRESS, POSTS_NOTHING):
                seen.append((form.action, button.label, str(body)))
                continue
            assert isinstance(body, list)
            if form.action in ("/undo", "/redo"):
                _log_move(s, form, body)
                seen.append((form.action, button.label, "the log's move"))
                continue
            before = capture(s.state)
            replies: list[Any] = []
            got, why = _outcome(
                s,
                state.page,
                lambda f=form, b=body, r=replies: r.append(_press_form(s, f, b)) or r[-1],
            )
            if (state.name, form.action) in SAYS_SO_AND_DOES_NOTHING and got == "!":
                continue  # FINDING ZF-06 (a note), handed to the lead
            assert got in "+x0", (form.action, button.label, body, why)
            assert replies[-1].status == 303, (form.action, replies[-1].status)
            where = _landing_of(form, body)
            location = replies[-1].headers["location"]
            if where is not None:
                assert location == where, (form.action, location, where)
            else:
                assert location.split("#")[0] in PATH.values(), (form.action, location)
            if got == "+":
                after = capture(s.state)
                s.undo(state.page)
                assert capture(s.state) == before, (form.action, "one undo")
                s.press("/redo", {"next": PATH[state.page]})
                assert capture(s.state) == after, (form.action, "one redo")
            seen.append((form.action, button.label, got))
    put_back(s, scope.snap)
    assert seen, "no form was pressed"


def _log_move(s: Server, form: Any, body: list[tuple[str, str]]) -> None:
    """Undo (or redo): the session is exactly the step's other side, one step moved across."""
    hist = s.state.history
    past, future = list(hist.past), list(hist.future)
    got = s.post(form.action, body)
    assert got.status == 303, (form.action, got.status)
    if form.action == "/undo":
        assert past, "an undo offered with nothing to undo"
        assert capture(s.state) == past[-1].content and len(hist.past) == len(past) - 1
    else:
        assert future, "a redo offered with nothing to redo"
        assert capture(s.state) == future[0].content and len(hist.future) == len(future) - 1


# --- 4: the STALE form ---------------------------------------------------------------------------


def _facts(s: Server) -> dict[str, Any]:
    st = s.state
    out: dict[str, Any] = {}
    for slot, doc in (
        ("list", st.onepager),
        ("prior", st.onepager_prior),
        ("current", st.onepager_current),
    ):
        m = None if doc is None else doc.mapping
        out[f"{slot}:lane"] = None if m is None else m.lane
        out[f"{slot}:include"] = None if m is None else m.include
        out[f"{slot}:extras"] = None if m is None else tuple(m.extras)
    states = s.slack()
    out["slack"] = tuple(sorted(states, key=repr))
    return out


def _expect(
    stale: dict[str, Any], fresh: dict[str, Any], body: dict[str, str], action: str
) -> dict[str, Any]:
    """The session the stale form may make of ``stale``: its OWN fields as the form sets them
    (``fresh``: the same form on the session it was read from), the rest as they are. ``body``
    holds the form's OWN fields only (:func:`_own`)."""
    want = dict(stale)
    if action.endswith("/mapping"):
        slot = body.get("slot", "list")
        for part in ("lane", "include"):
            if part in body:
                want[f"{slot}:{part}"] = fresh[f"{slot}:{part}"]
        if any(k.startswith("extra") for k in body):
            want[f"{slot}:extras"] = fresh[f"{slot}:extras"]
        extras = list(stale[f"{slot}:extras"] or ())
        if body.get("add") and body["add"] not in extras:
            extras.append(body["add"])
            want[f"{slot}:extras"] = tuple(extras)
        if body.get("remove") in extras:
            extras.remove(body["remove"])
            want[f"{slot}:extras"] = tuple(extras)
    else:
        target, show, change = (None, False, False)
        if stale["slack"]:
            target, show, change = stale["slack"][0]
        if body.get("action") == "clear":
            target = None
        elif "target" in body:
            target = int(body["target"])
        if "show" in body:
            show = body["show"] == "on"
        if "change" in body:
            change = body["change"] == "on"
        want["slack"] = ((target, show, change),) if stale["slack"] else stale["slack"]
    return want


_SCHEDULE_ACTIONS = ("/mapping", "/target", "/slack")


def _own(form: Any, body: dict[str, str]) -> dict[str, str]:
    """The fields a form ACTS on: those its visible controls set (a select, a text box) — or, in a
    one-button form, its hidden fields (a chip's remove, a switch, the clear, "use its fields":
    the button's own purpose). ``slot`` and ``action`` route it. A hidden copy of another field
    in a form that has visible ones is NOT its own: posted stale, it must not put it back."""
    visible = {c.name for c in form.controls if c.tag in ("select", "textarea")} | {
        c.name for c in form.controls if c.tag == "input" and c.kind not in ("hidden", "submit")
    }
    routing = {"slot", "action"} & set(body)
    if visible:
        return {k: v for k, v in body.items() if k in visible or k in routing}
    return dict(body)


def _chosen(form: Any) -> Any:
    """The body an analyst posts who CHOSE something: each select left on its empty first option
    set to the first option that names a field, the target box typed "3"."""
    return form.body(**_typed(form))


def _typed(form: Any) -> dict[str, str]:
    """What :func:`_chosen` types and picks."""
    typed: dict[str, str] = {}
    for c in form.controls:
        if c.tag == "select" and not any(o[2] for o in c.options):
            real = [o[0] for o in c.options if o[0] and not o[3]]
            if real and c.options and not c.options[0][0]:
                typed[c.name] = real[0]
        elif c.tag == "input" and c.kind == "text" and c.name == "target":
            typed[c.name] = "3"
    return typed


@pytest.mark.parametrize("scope", list(STATES), indirect=True)
def test_a_stale_form_changes_only_its_own_field_or_is_refused(scope: Scope) -> None:
    """Each schedule form of a page ONE step old, posted after another change, changes only the
    fields it names (as it would have on the page it came from) — or is refused by name."""
    s = scope.server
    state = scope.state
    page = s.page(state.page)
    forms = [
        (f, _chosen(f))
        for f in page.forms
        if f.action.endswith(_SCHEDULE_ACTIONS) and isinstance(_chosen(f), list)
    ]
    first = None
    for f, body in forms:
        put_back(s, scope.snap)
        got, _why = _outcome(s, state.page, lambda f=f, body=body: s.post(f.action, body))
        if got == "+":
            first = (f, body)
            break
    put_back(s, scope.snap)
    if first is None:
        assert not any(f.action.endswith("/mapping") and f.options & {"lane"} for f, _b in forms)
        return
    checked = 0
    for f, body in forms:
        if f is first[0]:
            continue
        put_back(s, scope.snap)
        s.post(f.action, body)
        fresh = _facts(s)
        put_back(s, scope.snap)
        s.post(first[0].action, first[1])
        s.page(state.page)  # the analyst's next page view takes the first change's sentence
        stale = _facts(s)
        got, why = _outcome(s, state.page, lambda f=f, body=body: s.post(f.action, body))
        if got == "x":
            assert _facts(s) == stale
        else:
            assert got in "+0", (f.ident, why)
            own = _own(f, dict(body))
            assert _facts(s) == _expect(stale, fresh, own, f.action), (f.ident, body, own)
        checked += 1
    put_back(s, scope.snap)
    assert checked or len(forms) == 1


# --- 7: the ways out ------------------------------------------------------------------------------


def _press_option(s: Server, page: str, option: str, **having: str) -> None:
    view = s.page(page)
    found = [
        f
        for f in view.forms
        if option in f.options
        and all(
            dict(f.body() if isinstance(f.body(), list) else []).get(k) == v
            for k, v in having.items()
        )
    ]
    assert found, (option, having, "no way out on the page")
    body = found[0].body()
    assert isinstance(body, list), (option, body)
    got = s.post(found[0].action, body)
    assert got.status == 303, (option, got.status)


@pytest.mark.parametrize("scope", list(STATES), indirect=True)
def test_no_state_is_without_a_way_out(scope: Scope) -> None:
    """From the page, scripting off: a held target can be cleared; a switch that is ON can be
    turned off; a sixth extra removed; a schedule not held is told to drop its file; a schedule
    that waits is told which fields to choose, and no slide or PDF of its pair is written."""
    s = scope.server
    state = scope.state
    st = s.state
    for target, show, change in sorted(s.slack(), key=repr):
        if target is not None:
            put_back(s, scope.snap)
            _press_option(s, state.page, "target-clear")
            assert all(t is None for t, _s, _c in s.slack()), s.slack()
        for name, on in (("show", show), ("change", change)):
            if on:
                put_back(s, scope.snap)
                _press_option(s, state.page, f"{name}-off")
                index = 1 if name == "show" else 2
                assert not any(x[index] for x in s.slack()), s.slack()
    docs = {"list": st.onepager, "prior": st.onepager_prior, "current": st.onepager_current}
    for slot in _slots(state.page):
        doc = docs[slot]
        if doc is None or doc.derived != "schedule":
            continue
        if doc.mapping is not None and len(doc.mapping.extras) == 6 and doc.schedule is not None:
            put_back(s, scope.snap)
            _press_option(s, state.page, "remove", slot=slot)
            now = {
                "list": s.state.onepager,
                "prior": s.state.onepager_prior,
                "current": s.state.onepager_current,
            }[slot]
            assert now is not None and now.mapping is not None and len(now.mapping.extras) == 5
        put_back(s, scope.snap)
        view = s.page(state.page)
        card = text_of(view.block(CARD_ID[slot], "details"))
        if doc.schedule is None:
            assert NEEDS_FILE in card, (slot, card[:300])
        waiting = doc.schedule is not None and not (
            doc.mapping is not None and doc.mapping.lane and doc.mapping.include
        )
        if waiting:
            # its card offers the fields to choose — or, where the file has none, ONE line each
            # says so and what to do (the way out is a new file)
            card_markup = view.block(CARD_ID[slot], "details")
            for part in ("lane", "include"):
                offered = [f for f in view.forms if part in f.options]
                said = [t for stands, t in view.plain(card_markup) if part in stands]
                assert offered or said, (slot, part, "no way to choose it, nothing says why")
        if waiting and state.page == "compare":
            other = docs["current" if slot == "prior" else "prior"]
            mapped = other is not None and other.mapping is not None and other.mapping.lane
            if mapped and other is not None and other.mapping.include:
                # … and beside a schedule whose fields are chosen the page says which slot waits
                said = WAITS_PRIOR if slot == "prior" else WAITS_CURRENT
                assert said in text_of(view.text), (slot, said)
            for fmt in ("pptx", "pdf"):
                got = request(s.port, "GET", f"/export/{fmt}/onepager-compare", timeout=60)
                assert got.status != 200, (fmt, "a pair that waits was exported")
    put_back(s, scope.snap)


# --- 1: each state is what it was built to be -----------------------------------------------------


@pytest.mark.parametrize("scope", list(STATES), indirect=True)
def test_each_state_is_what_its_kinds_say(scope: Scope) -> None:
    """The kinds a state declares (the census's input) hold of the SESSION it was built to —
    read from its documents, never from the page."""
    s = scope.server
    state = scope.state
    st = s.state
    docs = {"list": st.onepager, "prior": st.onepager_prior, "current": st.onepager_current}
    for slot, kind in zip(_slots(state.page), state.slots, strict=True):
        doc = docs[slot]
        if kind == "empty":
            assert doc is None, slot
            continue
        assert doc is not None, (slot, kind)
        if kind in ("excel", "excel-in-pair"):
            assert doc.derived != "schedule", (slot, kind)
            continue
        assert doc.derived == "schedule", (slot, kind)
        m = doc.mapping
        held = doc.schedule is not None
        chosen = m is not None and bool(m.lane and m.include)
        n = 0 if m is None else len(m.extras)
        assert {
            "unmapped": held and not chosen,
            "waits": held and not chosen,
            "mapped": held and chosen and n == 1,
            "six": held and chosen and n == 6,
            "notheld": not held,
            "nofields": held and not chosen,
            "noflag": held and not chosen,
        }[kind], (slot, kind, held, chosen, n)
    slack = s.slack()
    want = {
        "target": {(4, False, False)},
        "target-on": {(4, True, True)},
        "on-no-target": {(None, True, True)},
        "two-days": {(4, False, False)},
        "two-days-change-on": {(4, True, True)},
        "notheld-target": {(4, True, True)},
        "one-held": {(4, True, True)},
    }.get(state.pair)
    if want is not None:
        assert slack == want, (state.pair, slack)
    elif state.pair not in ("timeline-none", "timeline-schedule", "empty", "excel"):
        assert slack <= {(None, False, False)}, (state.pair, slack)


# --- 2: the reader, held to the HTML rules on a hand-built page ---------------------------------

_HAND = """
<form action=/a id=f1><input type=hidden name=h value=1><input name=t value=x>
<input name=off value=y disabled><select name=s><option value=p>P</option><option value=q>Q</option>
</select><select name=s2><option value=a>A</option><option value=b selected>B</option></select>
<button name=b value=v>Go</button><button>Plain</button><button disabled>Off</button></form>
<form action=/b id=f2><input name=r required value=""><button>Go</button></form>
<form action=/c id=f3><input name=n pattern="[0-9]{1,3}" value=12a><button>Go</button></form>
<form action=/d id=f4 novalidate><input name=r required value=""><button>Go</button></form>
<form action=/e id=f5><fieldset disabled><input name=z value=1></fieldset>
<button type=button>Not a submit</button><button>Go</button></form>
"""


def test_the_reader_posts_what_the_html_rules_say_on_a_hand_built_page() -> None:
    """Typed from the HTML standard's form-submission rules: successful controls in tree order;
    a select's selected option, else its first; the pressed button only if named; a disabled
    control (or one in a disabled fieldset) never; "no press" for a disabled button or a
    non-submit one; "posts nothing" for a ``required`` control empty or a value its ``pattern``
    refuses (unless the form says ``novalidate``)."""
    r = NoScriptReader()
    r.feed(_HAND)
    f1, f2, f3, f4, f5 = r.forms
    named, plain, off = f1.buttons
    assert f1.body(named) == [("h", "1"), ("t", "x"), ("s", "p"), ("s2", "b"), ("b", "v")]
    assert f1.body(plain) == [("h", "1"), ("t", "x"), ("s", "p"), ("s2", "b")]
    assert f1.body(plain, s="q", t="typed") == [("h", "1"), ("t", "typed"), ("s", "q"), ("s2", "b")]
    assert f1.body(off) == NO_PRESS
    assert f2.body() == POSTS_NOTHING and f2.body(r="1") == [("r", "1")]
    assert f3.body() == POSTS_NOTHING and f3.body(n="123") == [("n", "123")]
    assert f4.body() == [("r", "")]
    not_submit, go = f5.buttons
    assert f5.body(not_submit) == NO_PRESS and f5.body(go) == []


def test_the_census_tables_name_every_kind_and_every_option() -> None:
    """The typed tables cover every kind a state may declare and every option, each row once."""
    from schedule_page import PAIR_KINDS, SLOT_KINDS

    assert set(SLOT_TABLE) == set(SLOT_KINDS)
    assert set(PAIR_TABLE) == set(PAIR_KINDS)
    for row in SLOT_TABLE.values():
        assert tuple(row) == CARD_OPTIONS or set(row) == set(CARD_OPTIONS)
    for row in PAIR_TABLE.values():
        assert set(row) == set(SLACK_OPTIONS)
    assert len(CENSUS) == len(STATES) * len(OPTIONS) == len(set(CENSUS))


# --- 5: THE TWO DOORS (Z-b) ---------------------------------------------------------------------

JSON = "application/json"
FORMATS = ("pptx", "pdf", "xlsx")

#: Each form route's studio verb, TYPED (never read off ``server._FORM_ROUTES``: an oracle that
#: read the table under test would follow a route patched to another action).
DOOR_VERB = {
    "/onepager/mapping": "mapping",
    "/onepager/clear": "clear",
    "/onepager-compare/mapping": "mapping",
    "/onepager-compare/target": "target",
    "/onepager-compare/slack": "slack",
    "/onepager-compare/swap": "swap",
    "/onepager-compare/clear": "clear",
}


def _form_by(view: PageView, ident: str) -> PageForm:
    """The page's form by its id, by an id's prefix (``…-``), or by its action (``/…``)."""
    if ident.startswith("/"):
        found = [f for f in view.forms if f.action == ident]
    elif ident.endswith("-"):
        found = [f for f in view.forms if f.ident.startswith(ident)]
    else:
        found = [f for f in view.forms if f.ident == ident]
    assert len(found) == 1, (ident, [f.ident or f.action for f in view.forms])
    return found[0]


def _session(s: Server) -> tuple[object, list[str], list[str]]:
    st = s.state
    return capture(st), s.log(), [step.label for step in st.history.future]


#: A whole schedule session, each step a form of the page (its id, an id's prefix ``…-`` for a
#: chip's Remove — the first chip's — or its action) and the values typed or picked in it; each
#: is ONE log step. ``undo`` / ``redo`` are the header's moves, repeated to the end of the log.
_TIMELINE_STEPS: tuple[tuple[str, dict[str, str]], ...] = (
    ("lsFieldsForm", {"lane": LANE, "include": FLAG}),
    ("lsAddForm", {"add": PHASE}),
    ("lsAddForm", {"add": AREA}),
    ("lsRmForm-", {}),
    ("/onepager/clear", {}),
)
_COMPARE_STEPS: tuple[tuple[str, dict[str, str]], ...] = (
    ("lsFieldsFormPrior", {"lane": LANE, "include": FLAG}),
    ("lsAddFormPrior", {"add": PHASE}),
    ("lsTakeFormCurrent", {}),
    ("lsAddFormCurrent", {"add": AREA}),
    ("lsRmFormCurrent-", {}),
    ("lsTargetForm", {"target": " 4 "}),
    ("lsTargetPickForm", {"target": "8"}),
    ("lsShowForm", {}),
    ("lsChangeForm", {}),
    ("/onepager-compare/swap", {}),
    ("lsShowForm", {}),
    ("lsTargetClearForm", {}),
    ("/onepager-compare/clear", {}),
)


def _door_step(
    by_form: Server, by_api: Server, page: str, ident: str, typed: dict[str, str]
) -> list[tuple[str, str]]:
    view = by_form.page(page)
    if ident.endswith("-"):
        rm = [f for f in view.forms if f.ident.startswith(ident)]
        assert rm, (ident, [f.ident for f in view.forms])
        form = rm[0]
    else:
        form = _form_by(view, ident)
    body = form.body(**typed)
    assert isinstance(body, list), (ident, body)
    got = by_form.post(form.action, body)
    assert got.status == 303, (ident, got.status)
    by_api.api(DOOR_VERB[form.action], page=page, **dict(body))
    return body


def _drive_both(page: str, files: list[tuple[str, bytes, str]]) -> None:
    by_form, by_api = Server.start(), Server.start()
    try:
        for name, data, slot in files:
            by_form.drop(name, data, slot)
            by_api.drop(name, data, slot)
        assert _session(by_form) == _session(by_api), "the two uploads differ"
        steps = _TIMELINE_STEPS if page == "timeline" else _COMPARE_STEPS
        for ident, typed in steps:
            before = len(by_form.log())
            body = _door_step(by_form, by_api, page, ident, typed)
            assert _session(by_form) == _session(by_api), (ident, body)
            # every step of the session CHANGES it (two doors doing nothing alike prove nothing)
            assert len(by_form.log()) == before + 1, (ident, body, by_form.log()[before:])
        done = len(by_form.log())
        assert done >= len(steps) + len(files)
        for verb in ("undo", "redo"):
            for _ in range(done):
                by_form.press(f"/{verb}", {"next": PATH[page]})
                by_api.api(verb, page=page)
                assert _session(by_form) == _session(by_api), verb
            empty = by_form.state.history.past if verb == "undo" else by_form.state.history.future
            assert list(empty) == [], verb
    finally:
        by_form.close()
        by_api.close()


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_whole_schedule_session_is_the_same_by_form_and_by_api(page: str) -> None:
    """Item 5: a pair (a schedule) loaded, its fields chosen, the other's fields taken, an extra
    added and removed, a target typed and then picked, both switches flipped, a swap, the target
    cleared, the page cleared; undo to the start, redo to the end — once through the page's own
    forms (the body each form posts, as a browser with scripting off posts it), once through
    ``/api/*`` with the same fields: the two sessions — content, log and redo list — are EQUAL
    at every step, and every step is ONE step. Seen red under a form route patched to another
    action (scratch mutant D1: ``/onepager-compare/target`` → ``slack``)."""
    if page == "timeline":
        _drive_both(page, [("March.xml", PRIOR_XML, "")])
    else:
        files = [("March.xml", PRIOR_XML, "prior"), ("April.xml", CURRENT_XML, "current")]
        _drive_both(page, files)


def test_a_field_named_twice_the_form_door_keeps_the_first_and_the_json_door_refuses() -> None:
    """The form door keeps the FIRST of a repeated field (``parse_qs``'s ``v[0]``); the JSON door
    refuses the call by name — 400 "a request field is repeated" — with nothing changed and
    nothing logged."""
    s = built("c-mapped")
    snap = snapshot(s)
    try:
        got = s.post("/onepager-compare/target", [("target", "4"), ("target", "8")])
        assert got.status == 303 and s.slack() == {(4, False, False)}, s.slack()
        put_back(s, snap)
        for raw in (
            b'{"page": "compare", "target": "4", "target": "8"}',
            b'{"page": "compare", "show": "off", "show": "on"}',
            b'{"page": "compare", "slot": "prior", "add": "%s", "add": "%s"}'
            % (PHASE.encode(), AREA.encode()),
        ):
            verb = "slack" if b"show" in raw else "mapping" if b"add" in raw else "target"
            before = _session(s)
            got = request(
                s.port, "POST", f"/api/{verb}", body=raw, headers=[("Content-Type", JSON)]
            )
            assert (got.status, json.loads(got.body)) == (
                400,
                {"error": "a request field is repeated"},
            ), (raw, got.status, got.body[:200])
            assert _session(s) == before, raw
    finally:
        put_back(s, snap)


# --- 6: THE SURFACE (R-L1 (2), (7); LAW 1) — Z-b --------------------------------------------------

#: The six exports: each page's deck, PDF and workbook.
EXPORTS = tuple(
    f"/export/{fmt}{path}" for path in ("/onepager", "/onepager-compare") for fmt in FORMATS
)
#: A value of each Text field (``schedule_page.schedule`` writes them) — on a page only where
#: some slot SELECTED that field (Text8's value is its own label: not judged).
VALUE_OF = {
    PHASE: r"\bPhase \d+\b",
    AREA: r"\bNorth\b",
    PICKER: r"\bKept\b",
    T5: r"\bfive\b",
    T6: r"\bsix\b",
    T7: r"\bseven\b",
}
#: On no page, in no state answer, in no export — ever (G35, ruling 13).
NEVER = (*PROPERTIES.values(), NOTES)
#: Page-only: never in an export, the record included.
PAGE_ONLY = (LEFT_NAME, "ZQXLEFTMARKSQZX", "ZQXTARGETQZX", PICKER_ALIAS, UNFLAGGED)
#: The slot kinds whose card draws tasks / lists its left-out names / offers the file's labels.
DRAWS = frozenset({"mapped", "six", "notheld"})
LISTS_LEFT_OUT = frozenset({"mapped", "six"})
OFFERS_LABELS = frozenset({"unmapped", "waits", "mapped", "six", "noflag"})


def _get(s: Server, path: str) -> Any:
    got = request(s.port, "GET", path, timeout=120)
    assert got.headers.get("cache-control") == "no-store", (path, got.status)
    return got


def _selected(s: Server) -> set[str]:
    st = s.state
    found: set[str] = set()
    for d in (st.onepager, st.onepager_prior, st.onepager_current):
        if d is not None and d.mapping is not None:
            found |= {d.mapping.lane, d.mapping.include, *d.mapping.extras}
    return found


def _witness(name: str) -> str:
    return "Crowd 0" if name == "t-crowded" else "ZQXDRAWNQZX"


@pytest.mark.parametrize("scope", list(STATES), indirect=True)
def test_a_get_shows_what_the_rule_allows_and_nothing_more(scope: Scope) -> None:
    """Item 6 (a), PASSIVE (LAW 1 — the lead's model checks this): over both pages, ``/api/state``
    for both and the six exports, in every state. ALLOWED on a page (and, where the state holds
    it, PRESENT — the witness that the absences below can fail): the selected tasks' names, a
    left-out flagged task's name, the fields' labels. NEVER on a page: an unflagged task's name,
    a value of a field nobody selected, the nine properties, a task's Notes. NEVER in an export:
    a left-out name, an undrawn target's name, a label of a field nobody selected, an unflagged
    name. Every answer ``Cache-Control: no-store``. Seen red under a picker built from every task
    (scratch mutant S1)."""
    s, state = scope.server, scope.state
    kinds = set(state.slots)
    include = {d.mapping.include for d in _docs(s) if d.mapping is not None}
    assert include <= {FLAG, ""}, include  # an include that flags every task would draw them
    chosen = _selected(s)
    seen: dict[str, str] = {}
    for page in ("timeline", "compare"):
        seen[page] = s.page(page).text
        got = _get(s, f"/api/state?page={page}")
        assert got.status == 200
        seen[f"api {page}"] = json.dumps(json.loads(got.body), ensure_ascii=False)
    for where, text in seen.items():
        assert [w for w in NEVER if w in text] == [], where
        assert UNFLAGGED not in text, where
        found = [k for k, rx in VALUE_OF.items() if k not in chosen and re.search(rx, text)]
        assert found == [], (where, found, sorted(chosen))
    mine = seen[state.page] + seen[f"api {state.page}"]
    # the page draws where every slot holds a drawable document and one of them is a schedule's
    draws = bool(kinds & DRAWS) and kinds <= DRAWS | {"excel"}
    if draws:
        assert _witness(scope.name) in mine, "the page draws nothing: the absences prove nothing"
    if kinds & LISTS_LEFT_OUT:
        assert LEFT_NAME in mine, "no left-out name on the page"
    if kinds & OFFERS_LABELS:
        assert PICKER_ALIAS in mine, "no field's label on the page"
    for path in EXPORTS:
        got = _get(s, path)
        if got.status != 200:
            continue  # nothing to export on that page (an error answer, no-store all the same)
        assert _leaks(got.body, *NEVER, *PAGE_ONLY) == [], path
        if draws and path.endswith(PATH[state.page]):
            assert _leaks(got.body, _witness(scope.name)) != [], (path, "draws nothing")


def _docs(s: Server) -> list[Any]:
    st = s.state
    return [d for d in (st.onepager, st.onepager_prior, st.onepager_current) if d is not None]


#: Every task of ``schedule_page.schedule()`` by Unique ID: its name, and whether Flag1 flags it.
TASK_NAMES = {
    0: PROPERTIES["Title"],
    1: "Design",
    2: "Build",
    3: "Test",
    4: "Ship",
    5: LEFT_NAME,
    7: UNFLAGGED,
    8: "ZQXDRAWNQZX",
    9: "ZQXLEFTMARKSQZX",
    10: "ZQXTARGETQZX",
    11: "Inactive step",
    12: "Undated step",
    13: "Reversed step",
    15: "Twice left",
    16: "Elapsed cure",
}
NOT_FLAGGED = frozenset({7, 10})
#: What a hand-made call might try for the properties and the Notes (none may bring them).
_PROBES = (
    {"slot": "current", "add": "std:Notes"},
    {"slot": "current", "add": "std:Name"},
    {"slot": "current", "add": "std:Title"},
    {"slot": "current", "add": "std:Subject"},
    {"slot": "current", "add": "std:Comments"},
    {"slot": "current", "lane": "std:Notes"},
    {"slot": "current", "lane": "std:Name"},
    {"slot": "current", "include": "std:Notes"},
    {"slot": "current", "add": "Notes"},
    {"slot": "current", "add": "ext:0"},
)


def _names_on(text: str) -> set[int]:
    return {uid for uid, name in TASK_NAMES.items() if re.search(rf"\b{re.escape(name)}\b", text)}


def test_what_a_client_with_no_browser_header_can_put_on_a_page() -> None:
    """Item 6 (b), BY POST (LAW 1 — the lead's model checks this): a client that sends no fetch
    headers (a program on this machine) and makes ONE call. ONE ``target`` call brings at most
    ONE task's name onto the PAGE — any task's, by its Unique ID (task 0's by none) — and never
    into an export. ONE ``mapping`` call brings onto the page only names of tasks its include
    flag flags, and into an export only tasks it draws. NO call — a target, a mapping, the
    hand-made keys of ``_PROBES`` — ever brings the nine properties or a task's Notes anywhere.
    Seen red under a picker built from every task (scratch mutant S1: the unflagged name is on
    the page before any call)."""
    s = built("c-mapped")
    snap = snapshot(s)
    stem = "/onepager-compare"
    try:
        base_page = _names_on(s.page("compare").text)
        assert 7 not in base_page and 10 not in base_page and 0 not in base_page, base_page
        brought: dict[int, set[int]] = {}
        for uid in TASK_NAMES:
            put_back(s, snap)
            s.api("target", page="compare", target=str(uid))
            text = s.page("compare").text
            brought[uid] = _names_on(text) - base_page
            assert [w for w in NEVER if w in text] == [], uid
            for fmt in FORMATS:
                assert _leaks(_get(s, f"/export/{fmt}{stem}").body, *NEVER, *PAGE_ONLY) == [], uid
        # at most ONE name a call, and it is the named task's; the unflagged and the undrawn
        # target's names DO come onto the page (the rule allows them: by Unique ID, page only)
        assert all(got <= {uid} for uid, got in brought.items()), brought
        assert brought[7] == {7} and brought[10] == {10} and brought[0] == set(), brought
        for include in (FLAG, WIDER, NOBODY):
            put_back(s, snap)
            s.api("mapping", page="compare", slot="current", lane=LANE, include=include)
            text = s.page("compare").text
            assert [w for w in NEVER if w in text] == [], include
            flagged = set(TASK_NAMES) - {0} - (NOT_FLAGGED if include == FLAG else set())
            if include == NOBODY:
                flagged = set()
            assert _names_on(text) - base_page <= flagged, (include, _names_on(text))
            for fmt in FORMATS:
                body = _get(s, f"/export/{fmt}{stem}").body
                assert _leaks(body, *NEVER) == [], (include, fmt)
                if include != WIDER:
                    assert _leaks(body, UNFLAGGED, "ZQXTARGETQZX") == [], (include, fmt)
        for probe in _PROBES:
            put_back(s, snap)
            request(
                s.port,
                "POST",
                "/api/mapping",
                body=json.dumps({"page": "compare", **probe}).encode(),
                headers=[("Content-Type", JSON)],
            )
            s.post(f"{stem}/mapping", probe)
            text = s.page("compare").text + _get(s, "/api/state?page=compare").text
            assert [w for w in NEVER if w in text] == [], probe
            for fmt in FORMATS:
                assert _leaks(_get(s, f"/export/{fmt}{stem}").body, *NEVER) == [], (probe, fmt)
    finally:
        put_back(s, snap)


#: A field as the fixture DEFINES it (``schedule_page.TEXT_DEFS`` / ``FLAG_DEFS``, never read
#: from the product): its key, its raw name and its alias — page-only (LAW 1).
FIELD_WORDS = tuple(
    word for fid, raw, alias in TEXT_DEFS + FLAG_DEFS for word in (f"ext:{fid}", raw, alias)
)
#: Never in what a press SAYS — the log label of the step it made, the one-shot sentence it left
#: (the toast's words and the banner's), its 303's ``Location``, any header of its reply: a
#: field's key, raw name or alias; a task's name (the crowded schedule's ``Crowd n`` too); the
#: nine properties; a task's Notes — and ANY field key's shape (``ext:<id>``, ``std:<name>``:
#: a standard field such as ``std:WBS`` is a key the fixture does not define).
SAID_NEVER = (*FIELD_WORDS, *TASK_NAMES.values(), *NEVER)
_SAID_RX = re.compile(
    "|".join(rf"(?<![\w:]){re.escape(word)}(?!\w)" for word in SAID_NEVER)
    + r"|\bCrowd \d+\b|\b(?:ext|std):\w+"
)


def _said_by(s: Server, steps: int, reply: Any) -> list[tuple[str, str]]:
    """``(where, words)`` of everything a press said: each log label it added, every one-shot
    sentence the session holds for the next page view, every header of its reply."""
    st = s.state
    said = [("log label", label) for label in s.log()[steps:]]
    said += [
        (name, value)
        for name in _MESSAGE_ATTRS
        if isinstance(value := getattr(st, name, None), str)
    ]
    said += [(f"header {key}", value) for key, value in reply.headers.items()]
    return said


def _forbidden_in(words: str) -> list[str]:
    return [m.group(0) for m in _SAID_RX.finditer(words)]


#: HAND-MADE bodies of a schedule's three actions, TYPED here (never read off a page), each
#: posted in every state through its form route (where the page has one) AND ``/api/<verb>``: the
#: page's own presses all come back 303 and reach no refusal of these actions (FV-1), so what a
#: REFUSAL says — the pair's "a schedule in both slots", a typed target's, a mapping's own — is
#: read here. Most are refused in every state; some are accepted in some (a target "3" on a held
#: pair, a switch ON): their answers are read all the same. A body that names a field names one
#: the fixture defines (a refusal that echoed it would be caught).
_HANDMADE: dict[str, tuple[dict[str, str], ...]] = {
    "mapping": (
        {},  # names no field
        {"extra1": PHASE, "add": AREA},  # the whole list AND one added
        {"remove": REGION},  # a field not shown (Text8 is never an extra)
        {"lane": "ext:1"},  # not a field of the file
        {"include": LANE},  # not a Yes / No field
        {"extra1": PHASE, "extra2": PHASE},  # chosen twice
        {"add": REGION},  # a seventh extra where six are shown
    ),
    "target": (
        {"target": ""},  # typed nothing
        {"target": "Design"},  # not a Unique ID
        {"target": "3"},  # an empty slot / an Excel list / a schedule not held
        {"target": "99999"},  # a Unique ID no file holds: each side's refusal sentence
    ),
    "slack": (
        {},  # names no switch
        {"show": "maybe"},  # neither on nor off
        {"show": "on"},  # ON beside an empty slot or an Excel list
        {"change": "on"},  # ON across two day lengths, too
        {"show": "on", "change": "off"},
    ),
}
#: The hand-made bodies REFUSED in every state (nothing changed, nothing logged, a sentence): the
#: sweep's proof that it reaches the refusals it is there to read.
_ALWAYS_REFUSED = (("mapping", {}), ("target", {"target": ""}), ("slack", {}))


def _handmade(page: str) -> Iterator[tuple[str, str, dict[str, str]]]:
    """``(door, verb, body)``: each hand-made body through each door the page has — the form
    route (a Timeline has only its mapping's) and the studio's JSON door — and, on Compare, for
    each slot's mapping, plus one slot that is neither."""
    slots = ("prior", "current") if page == "compare" else ("",)
    for verb, bodies in _HANDMADE.items():
        for body in bodies:
            for slot in slots if verb == "mapping" else ("",):
                sent = {**body, "slot": slot} if slot else dict(body)
                if page == "compare" or verb == "mapping":
                    yield "form", verb, sent
                yield "api", verb, sent
    if page == "compare":
        for door in ("form", "api"):
            yield door, "mapping", {"slot": "middle", "lane": LANE}


def _answered(reply: Any) -> list[tuple[str, str]]:
    """What a reply's BODY says: a JSON answer's log label, toast and banner; any 4xx body."""
    if reply.status >= 400:
        return [("body", reply.text)]
    if "json" not in reply.headers.get("content-type", ""):
        return []
    got = json.loads(reply.body)
    toast, banner = got.get("toast") or {}, got.get("banner") or {}
    return [
        (where, words)
        for where, words in (
            ("json label", got.get("label")),
            ("json toast", toast.get("text")),
            ("json banner", banner.get("text")),
        )
        if isinstance(words, str)
    ]


def _refused_by(s: Server, steps: int, door: str, reply: Any) -> bool:
    """Whether a press was REFUSED with a sentence: no step logged, and the sentence left for
    the next page (the form route) or toasted as a warning (the JSON door)."""
    if len(s.state.history.past) != steps:
        return False
    if door == "form":
        return reply.status == 303 and any(
            isinstance(getattr(s.state, name, None), str) and getattr(s.state, name)
            for name in _MESSAGE_ATTRS
        )
    got = json.loads(reply.body) if reply.status == 200 else {}
    return got.get("label") is None and (got.get("toast") or {}).get("status") == "warn"


@pytest.mark.parametrize("scope", list(STATES), indirect=True)
def test_what_every_press_says_names_no_field_and_no_task(scope: Scope) -> None:
    """Item 6 (c), BESIDE THE WALK (LAW 1 — the lead's model checks this; the lead's ZL-1): every
    button of every form of every state, pressed as the reader says AND as an analyst who chose
    something presses it (each empty select on its first field, the target box typed "3"),
    whatever it answers: the log label it adds, the one-shot sentence it leaves (the toast's
    words), the 303's ``Location`` and every header carry no field's key, raw name or alias, no
    task's name, no property and no Notes (:data:`SAID_NEVER`). And the same of every HAND-MADE
    body (:data:`_HANDMADE`) through the form route AND the JSON door — whose answer's label,
    toast and banner, and any 4xx body, are read too — for the REFUSALS no page press reaches
    (FV-1); the bodies refused in every state are seen refused. Seen red BY NAME under four
    scratch mutants: a field's KEY in the mapping's log label (the lead's), the chosen swimlane
    field's ALIAS in the mapping's toast, the target task's NAME in the target's toast, a
    left-out task's NAME in the pair's refusal ("a schedule in both slots")."""
    s = scope.server
    state = scope.state
    page = s.page(state.page)
    hits: list[tuple[str, str, str, str, list[str]]] = []
    pressed = 0
    for form in page.forms:
        if form.action in NOT_PRESSED:
            continue
        for button in form.buttons:
            bodies: list[list[tuple[str, str]]] = []
            for body in (form.body(button), form.body(button, **_typed(form))):
                if isinstance(body, list) and body not in bodies:
                    bodies.append(body)
            for body in bodies:
                put_back(s, scope.snap)
                steps = len(s.state.history.past)
                reply = _press_form(s, form, body)
                pressed += 1
                for where, words in _said_by(s, steps, reply):
                    found = _forbidden_in(words)
                    if found:
                        hits.append((form.action, button.label, where, words, found))
    unrefused: list[tuple[str, str, dict[str, str], int]] = []
    for door, verb, body in _handmade(state.page):
        put_back(s, scope.snap)
        steps = len(s.state.history.past)
        if door == "form":
            reply = s.post(f"{PATH[state.page]}/{verb}", body)
        else:
            reply = request(
                s.port,
                "POST",
                f"/api/{verb}",
                body=json.dumps({"page": state.page, **body}).encode(),
                headers=[("Content-Type", JSON)],
                timeout=60,
            )
        pressed += 1
        assert reply.status < 500, (door, verb, body, reply.status)
        for where, words in _said_by(s, steps, reply) + _answered(reply):
            found = _forbidden_in(words)
            if found:
                hits.append((f"{door} {verb}", repr(body), where, words, found))
        if (verb, {k: v for k, v in body.items() if k != "slot"}) in _ALWAYS_REFUSED and not (
            _refused_by(s, steps, door, reply)
        ):
            unrefused.append((door, verb, body, reply.status))
    put_back(s, scope.snap)
    assert pressed, "no form was pressed"
    assert unrefused == [], unrefused
    assert hits == [], hits


#: The five marks as the record carries them (JSON in XML) — for a record edited to carry them.
_RECORD_MARKS = html.escape(json.dumps(MARKS)[1:-1], quote=False)


class _Marks(HTMLParser):
    """Every place the five marks reach: an attribute's value or a text — each must hold the
    WHOLE of them (a mark read as markup cuts it short); and every attribute name well formed (a
    quote read as markup makes one)."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.broken: list[str] = []
        self.whole = 0

    def _judge(self, where: str, text: str) -> None:
        if MARKS in text:
            self.whole += text.count(MARKS)
        if text.count("Area &") != text.count(MARKS):
            self.broken.append(f"{where}: {text[:80]!r}")

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for k, v in attrs:
            if not re.fullmatch(r"[a-z][a-z0-9:_.-]*", k):
                self.broken.append(f"<{tag}> attribute named {k!r}")
            self._judge(f"<{tag} {k}>", v or "")

    def handle_data(self, data: str) -> None:
        if self.lasttag in ("script", "style"):
            return
        self._judge("text", data)


def _marks(markup: str) -> tuple[list[str], int]:
    """``(where the marks broke, how many whole copies)`` of ``markup`` — a page, or each HTML
    string of a state answer."""
    p = _Marks()
    p.feed(markup)
    p.close()
    broken = p.broken + (["a <b> made of the marks"] if "<b>'s" in markup else [])
    return broken, p.whole


def _marks_everywhere(s: Server, page: str) -> int:
    view = s.page(page)
    broken, whole = _marks(view.text)
    assert broken == [], broken
    # the state answer's MARKUP is its regions (the page's script puts them in as HTML); its
    # other strings are data the script sets as text (judged in the browser's DOM, item 8)
    regions = json.loads(_get(s, f"/api/state?page={page}").body)["regions"]
    # LODESTAR 2.8, item 12 (P9): the menu bar is the third region. Was {"main", "rail"}
    assert set(regions) == {"main", "rail", "bar"}, set(regions)
    for markup in regions.values():
        got, _n = _marks(markup)
        assert got == [], got
    return whole


def test_the_five_marks_from_the_file_make_no_element_and_no_attribute() -> None:
    """Item 6 (d), from the FILE: the marks ``Area & "Team" <b>'s`` as a field's label (Text3:
    the swimlane select, the add select, a chip, its Remove's name, the tables' heads), a drawn
    task's name (8: the slide, the picker, the read-back of a drawn target), a left-out task's
    name (9: the card's list) and a task that is not drawn (10: the read-back of its target) —
    every sink stage C added, on both pages and in each state answer: no element and no
    attribute is made of them, and each sink shows them WHOLE. Seen red under a chip whose label
    is not escaped (scratch mutant E1)."""
    s = built("c-mapped")
    snap = snapshot(s)
    try:
        before = _marks_everywhere(s, "compare")
        for slot in ("prior", "current"):
            s.press("/onepager-compare/mapping", {"slot": slot, "add": AREA})
        s.press("/onepager-compare/target", {"target": "8"})
        drawn = _marks_everywhere(s, "compare")
        s.press("/onepager-compare/target", {"target": "10"})
        undrawn = _marks_everywhere(s, "compare")
        # the label in two chips (and their Remove buttons), the drawn target's read-back
        assert drawn > before + 4 and undrawn >= drawn - 1, (before, drawn, undrawn)
        text = text_of(s.page("compare").text)
        assert f"Target: Unique ID 10 — {MARKS} ZQXTARGETQZX" in text
    finally:
        put_back(s, snap)
    s = built("t-mapped")
    snap = snapshot(s)
    try:
        s.press("/onepager/mapping", {"slot": "list", "add": AREA})
        assert _marks_everywhere(s, "timeline") > 3
    finally:
        put_back(s, snap)


def test_the_five_marks_from_an_edited_record_make_no_element_and_no_attribute() -> None:
    """Item 6 (d), from a RECORD edited to carry them: an extra's label and the drawn target's
    name, as the deck's record holds them, replaced by the marks; the deck restored — the chip,
    the tables and the read-back show them WHOLE and make no element and no attribute."""
    s = built("c-target")
    snap = snapshot(s)
    try:
        deck = s.export("pptx", "compare")
        out = BytesIO()
        edits = 0
        with zipfile.ZipFile(BytesIO(deck)) as src, zipfile.ZipFile(out, "w") as dst:
            for info in src.infolist():
                blob = src.read(info.filename)
                if info.filename == "customXml/item1.xml":
                    text = blob.decode("utf-8")
                    edits = text.count('"Phase (Text2)"') + text.count('"name":"Ship"')
                    text = text.replace('"Phase (Text2)"', f'"{_RECORD_MARKS}"')
                    text = text.replace('"name":"Ship"', f'"name":"{_RECORD_MARKS}"')
                    blob = text.encode("utf-8")
                dst.writestr(info, blob)
        assert edits == 4, edits  # the label and the target's name, in each slot
        s.press("/onepager-compare/clear", {})
        s.drop("edited.pptx", out.getvalue(), "prior", kind="restore")
        for d in (s.state.onepager_prior, s.state.onepager_current):
            assert d is not None and d.schedule is None, "not restored"
        assert ("ext:188743734", MARKS) in s.state.onepager_current.extra_fields
        whole = _marks_everywhere(s, "compare")
        text = text_of(s.page("compare").text)
        assert f"Target: Unique ID 4 — {MARKS}" in text, text[:300]
        assert whole >= 3, whole
    finally:
        put_back(s, snap)


#: What another origin's page makes a browser send (R-L1 (4)): an image, a fetch, a frame, a
#: navigation to the state — each refused, and the one-shot sentence still waits.
_FOREIGN = (
    ("/api/state?page=compare", "no-cors", "image"),
    ("/api/state?page=compare", "cors", "empty"),
    ("/api/state?page=compare", "navigate", "document"),
    ("/export/pptx/onepager-compare", "navigate", "document"),
    ("/onepager-compare", "navigate", "iframe"),
    ("/onepager-compare", "no-cors", "image"),
)


def test_a_get_from_another_origin_leaves_the_one_shot_sentence() -> None:
    """Item 6 (e), D's rule on a schedule page: a hand-made POST is refused by name (its
    sentence waits for the analyst's next page view); every GET another origin's page can make
    the browser send — but one — is 403 and leaves the sentence; the page then shows it. The one
    is the NAMED LIMIT (the lead's ruling L-j): a navigation from another site to a PAGE path is
    answered and shows the sentence in THAT window (nothing is readable by the other origin; the
    analyst may miss one sentence). Seen red under a gate that answers every GET (scratch
    mutant G1)."""
    s = built("c-mapped")
    snap = snapshot(s)
    try:
        for site in ("cross-site", "same-site"):
            put_back(s, snap)
            s.press("/onepager-compare/target", {"target": "12x"})
            said, error = _said(s, "compare")
            assert said and error, said
            for path, mode, dest in _FOREIGN:
                got = request(
                    s.port,
                    "GET",
                    path,
                    headers=[
                        ("Sec-Fetch-Site", site),
                        ("Sec-Fetch-Mode", mode),
                        ("Sec-Fetch-Dest", dest),
                    ],
                )
                assert got.status == 403, (site, path, mode, dest, got.status)
                assert _said(s, "compare")[0] == said, (site, path, mode, dest)
            assert text_of(str(said)) in s.page("compare").banner()
            # the named limit: a link followed from another site to the page itself
            s.press("/onepager-compare/target", {"target": "12x"})
            got = request(
                s.port,
                "GET",
                "/onepager-compare",
                headers=[
                    ("Sec-Fetch-Site", site),
                    ("Sec-Fetch-Mode", "navigate"),
                    ("Sec-Fetch-Dest", "document"),
                ],
            )
            assert got.status == 200 and text_of(str(said)) in text_of(got.text)
            assert _said(s, "compare")[0] is None
    finally:
        put_back(s, snap)


# --- the count words of a schedule's slide (F2: ZF-02, P2V-6 — WORDS ONLY, no number moves) ------


def _slide_words(deck: bytes) -> str:
    """Every text run of a deck's slides, in order (entities read)."""
    with zipfile.ZipFile(BytesIO(deck)) as z:
        return " ".join(
            html.unescape(run)
            for part in sorted(z.namelist())
            if re.fullmatch(r"ppt/slides/slide\d+\.xml", part)
            for run in re.findall(r"<a:t>([^<]*)</a:t>", z.read(part).decode("utf-8"))
        )


def _sizes(text: str, whose: str) -> list[str]:
    return sorted(
        {text_of(m.group(0)) for m in re.finditer(rf"This {whose} does not fit[^<\"]*", text)}
    )


def _subtitles(text: str) -> list[str]:
    """Each slide subtitle in ``text``: "Prepared <date> · … activities" (or "… activity")."""
    return re.findall(r"Prepared \d{4}-\d{2}-\d{2} · [^<\"]*?activit(?:y|ies)", text)


#: An Excel list of ONE swimlane that the slide cannot hold — the CONTROL: its words are pinned as
#: 2.4.0 says them (an Excel list's world does not move, "1 swimlanes" included).
_CROWDED_LIST = twin_xlsx(
    [HEAD] + [("Crowd", f"Crowd {n}", "3/2/2026", "3/6/2026", "") for n in range(CROWD)]
)
EXCEL_CROWDED_SIZE = (
    "This list does not fit one slide even at the smallest size: the last 285 rows of the sheet "
    "are left off the slide (named below) and 115 are drawn, in 115 rows across 1 swimlanes. "
    "Split the list into two one-pagers."
)
EXCEL_CROWDED_SUBTITLE = (
    "Prepared 2026-09-01 · 400 items · 1 swimlanes · 0 milestones · 400 activities · 285 rows "
    "left off (does not fit one slide)"
)


def _needs(text: str, whose: str) -> list[str]:
    """The deck's sentence (LODESTAR 2.5): "This <whose> needs K slides …", each wording once."""
    return sorted({text_of(m.group(0)) for m in re.finditer(rf"This {whose} needs [^<\"]*", text)})


def test_a_crowded_schedule_says_one_swimlane_and_an_excel_list_keeps_its_words() -> None:
    """State ``t-crowded`` (ONE swimlane): the exported slides' subtitles and the page's say
    "1 swimlane", never "1 swimlanes" — and an Excel list of one swimlane, crowded the same, keeps
    its 2.4.0 counts (the control: an Excel list's world does not move). Red before F2: "… in 115
    rows across 1 swimlanes." (Z's ZF-02). The PAGE's half re-pinned by stage Pb (G4: nothing is
    left off the studio's slide, ruling 23): the page says the deck's sentence ONCE — in a
    schedule's words for the schedule, a list's for the list — and no size sentence at all."""
    s = built("t-crowded")
    page = s.page("timeline").text
    assert _sizes(page, "schedule") == []
    k = sum(
        1
        for n in zipfile.ZipFile(BytesIO(s.export("pptx", "timeline"))).namelist()
        if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)
    )
    assert k >= 2 and _needs(page, "schedule") == [
        f"This schedule needs {k} slides so that its labels stay readable (at least 5.0 pt): "
        "every flagged task is drawn once."
    ], (k, _needs(page, "schedule"))
    # the slide's subtitle, as the deck draws it and as the page hands it to the slide (the
    # page's takeaway headline is NOT judged here: ZF-09, the lead's stage E)
    for where, text in (("deck", _slide_words(s.export("pptx", "timeline"))), ("page", page)):
        subtitle = _subtitles(text)
        assert subtitle, (where, "no subtitle")
        assert all(" · 1 swimlane · " in sub for sub in subtitle), (where, subtitle)
        assert not any("1 swimlanes" in sub for sub in subtitle), (where, subtitle)
    x = Server.start()
    try:
        x.drop("crowd.xlsx", _CROWDED_LIST)
        listed = x.page("timeline").text
        # H's page said EXCEL_CROWDED_SIZE; the page leaves no row off now (stage Pb)
        assert _sizes(listed, "list") == [] and EXCEL_CROWDED_SIZE not in html.unescape(listed)
        # the EXPORT (LODESTAR 2.5, stage Px): nothing is left off for space — the 400 rows are
        # drawn on K slides, each subtitle the list's 2.4.0 counts, then " · slide k of K"
        deck = x.export("pptx", "timeline")
        parts = zipfile.ZipFile(BytesIO(deck)).namelist()
        k = sum(1 for n in parts if re.fullmatch(r"ppt/slides/slide\d+\.xml", n))
        drawn, counts = _slide_words(deck), EXCEL_CROWDED_SUBTITLE.split(" · 285 rows left")[0]
        assert k >= 2 and "left off" not in drawn and EXCEL_CROWDED_SUBTITLE not in drawn, k
        assert all(f"{counts} · slide {n} of {k}" in drawn for n in range(1, k + 1)), k
        # the PAGE (stage Pb): the list's own words, the same K, and its subtitle's 2.4.0 counts
        assert _needs(listed, "list") == [
            f"This list needs {k} slides so that its labels stay readable (at least 5.0 pt): "
            "every row of the list is drawn once."
        ], (k, _needs(listed, "list"))
        assert f"{counts} · slide 1 of {k}" in html.unescape(listed)
    finally:
        x.close()


def test_every_size_sentence_of_a_schedule_agrees_with_its_count() -> None:
    """``size_notes`` with every count at ONE, for each sentence a schedule can say — the
    left-off one (a Timeline's and a Compare's), "Extremely dense …" and "Dense …": "1 is drawn,
    in 1 row across 1 swimlane", "1 item in 1 row", "1 item across 1 swimlane". An Excel list's
    and a mixed pair's sentences at the same counts keep 2.4.0's bytes (pinned as they are)."""
    sched, mixed = op.words(op.FROM_SCHEDULE), op.words(op.FROM_SCHEDULE, "")
    head = "does not fit one slide even at the smallest size: the last 1"
    drawn = "left off the slide (named below) and 1 is drawn, in 1 row across 1 swimlane."
    assert op.size_notes(1, 5.0, 4.0, 1, 1, 1, "list", sched) == [
        f"This schedule {head} of its flagged tasks is {drawn} Flag fewer tasks, or split them "
        "between two one-pagers."
    ]
    assert op.size_notes(1, 5.0, 4.0, 1, 1, 1, "comparison", sched) == [
        f"This comparison {head} task is {drawn} Flag fewer tasks, or split them between two "
        "one-pagers."
    ]
    assert op.size_notes(0, 1.0, 4.0, 1, 1, 1, "list", sched) == [
        "Extremely dense one-pager: 1 item in 1 row — labels at 4.0 pt are too small to read "
        "comfortably; consider flagging fewer tasks, or splitting them between two one-pagers."
    ]
    assert op.size_notes(0, 6.0, 4.0, 1, 1, 1, "comparison", sched) == [
        "Dense comparison: 1 item across 1 swimlane — labels reduced to 4.0 pt to fit one slide."
    ]
    assert op.size_notes(0, 6.0, 4.0, 2, 2, 2, "list", sched) == [
        "Dense one-pager: 2 items across 2 swimlanes — labels reduced to 4.0 pt to fit one slide."
    ]
    # the CONTROL: an Excel list's and a mixed pair's words at the same counts, as 2.4.0 says them
    were = "left off the slide (named below) and 1 are drawn, in 1 rows across 1 swimlanes."
    for said, of in ((op.EXCEL_WORDS, " of the sheet"), (mixed, "")):
        assert op.size_notes(1, 5.0, 4.0, 1, 1, 1, "comparison", said) == [
            f"This comparison {head} row{of} is {were} Split the lists into two one-pagers."
        ]
        assert op.size_notes(0, 1.0, 4.0, 1, 1, 1, "list", said) == [
            "Extremely dense one-pager: 1 items in 1 rows — labels at 4.0 pt are too small to "
            "read comfortably; consider splitting the list into two one-pagers."
        ]
        assert op.size_notes(0, 6.0, 4.0, 1, 1, 1, "list", said) == [
            "Dense one-pager: 1 items across 1 swimlanes — labels reduced to 4.0 pt to fit one "
            "slide."
        ]


# --- 7b: THE WEIGHT (ZV-4) — the lead's bound -----------------------------------------------------

#: The lead's bounds, TYPED (no environment variable): the Compare page's bytes for the largest
#: pair (measured 1,073,247 B before a swap and 804,643 B after one, on 2026-12-18 at the 2.5.0
#: freeze; the "1,363,357 B" this said was an earlier head's — E-20-F3, WP-3) and the time of the
#: swap's POST — which is only the form's redirect (measured 0.06-0.07 s). The page the swap lands
#: on is where the deck is built again: 5.1-5.9 s there (three runs, the shared 4-CPU box under
#: load; E-20 measured 3.67 s on a quiet one). That page's time is NOT bounded here (E-20-F2: the
#: swap bound times the redirect alone, so +10 s in every Compare deck passes it) — a bound on it
#: needs the lead's ruling (NUM-038 is unruled), not one invented here. The 5.0 s that stands is
#: there to catch a blow-up, not to time the machine.
WEIGHT_BYTES = 2_000_000
WEIGHT_SWAP_S = 5.0
#: G35: the page lists at most 100 left-out tasks a card — TYPED here, never read off the product.
LEFT_OUT_CAP = 100
_GOLDEN = Path(__file__).resolve().parents[1] / "fixtures" / "golden"


def test_an_answer_for_the_largest_pair_stays_within_its_bound() -> None:
    """The SSI pair (2,126 tasks), mapped (Text10 / Flag18, extras Text2 and % Complete), target
    152 (the picker drawn), then included by Active so the left-out list runs past its cap: the
    Compare page's bytes and one swap's time stay within the lead's bound; the cap holds on the
    page. Seen red three ways in a scratch copy: the bytes bound lowered, the swap bound lowered,
    the product's cap raised."""
    prior, current = (
        gzip.decompress((_GOLDEN / p).read_bytes())
        for p in (
            "ssi_uid152/Large_Test_File.mspdi.xml.gz",
            "ssi_uid152_leveled/Large_Test_File_Leveled.mspdi.xml.gz",
        )
    )
    s = Server.start()
    try:
        s.drop("Large_Test_File.xml", prior, "prior")
        s.drop("Large_Test_File_Leveled.xml", current, "current")
        held = s.state.onepager_prior
        assert held is not None and held.schedule is not None
        key = {f.label: f.key for f in held.schedule.fields}
        lane, flag, text2 = (
            next(k for label, k in key.items() if f"({code})" in label)
            for code in ("Text10", "Flag18", "Text2")
        )
        for slot in ("prior", "current"):
            s.press("/onepager-compare/mapping", {"slot": slot, "lane": lane, "include": flag})
            s.press("/onepager-compare/mapping", {"slot": slot, "add": text2})
            s.press("/onepager-compare/mapping", {"slot": slot, "add": "std:% Complete"})
        s.post("/onepager-compare/target", {"target": "152"})
        picker = [
            c
            for f in s.page("compare").forms
            for c in f.controls
            if c.name == "target" and c.tag == "select"
        ]
        assert picker and len(picker[0].options) > 1, "the picker is drawn"
        for slot in ("prior", "current"):
            s.post("/onepager-compare/mapping", {"slot": slot, "include": "std:Active"})
        docs = (s.state.onepager_prior, s.state.onepager_current)
        left = [counts(d) for d in docs if d is not None]
        assert left and all(c.left_out > LEFT_OUT_CAP for c in left), left
        page = request(s.port, "GET", "/onepager-compare", timeout=120)
        assert page.status == 200
        assert page.text.count(" — no swimlane value") <= 2 * LEFT_OUT_CAP, "the cap holds"
        assert len(page.body) <= WEIGHT_BYTES, f"{len(page.body):,} B > {WEIGHT_BYTES:,} B"
        start = time.monotonic()
        s.post("/onepager-compare/swap", {})
        took = time.monotonic() - start
        assert took <= WEIGHT_SWAP_S, f"one swap took {took:.3f} s > {WEIGHT_SWAP_S} s"
        after = request(s.port, "GET", "/onepager-compare", timeout=120)
        assert len(after.body) <= WEIGHT_BYTES, f"after the swap {len(after.body):,} B"
    finally:
        s.close()
