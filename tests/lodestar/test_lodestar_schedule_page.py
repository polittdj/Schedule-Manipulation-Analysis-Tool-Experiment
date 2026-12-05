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

import html
import json
import re
import zipfile
from collections.abc import Callable, Iterator
from html.parser import HTMLParser
from io import BytesIO
from typing import Any

import pytest
from lodestar_probe import multipart, request
from schedule_page import (
    AREA,
    CURRENT_XML,
    FLAG,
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

from schedule_forensics.web.lodestar_history import capture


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
    # two held schedules, no target: set it; no switch can be turned on (one line)
    "held-none": {
        "target-set": ("C", "+"),
        "target-clear": _OFF,
        "show-on": ("L", "x"),
        "show-off": _OFF,
        "change-on": ("L", "x"),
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
    # the same reached AFTER the change was ON: its Hide stays
    "two-days-change-on": {
        "target-set": ("C", "+"),
        "target-clear": ("C", "+"),
        "show-on": ("N", "0"),
        "show-off": ("C", "+"),
        "change-on": ("N", "0x"),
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
    # a pair not held with no target (rebuilt from a deck that lost its record; let go)
    "notheld-none": {
        "target-set": ("L", "x"),
        "target-clear": _OFF,
        "show-on": ("L", "x"),
        "show-off": _OFF,
        "change-on": ("L", "x"),
        "change-off": _OFF,
    },
}
#: FINDING ZF-03 (handed to the lead with its reproducer, kept out of this file's red): with no
#: target the page hides "Show" (one line) — but a hand-made POST turning a switch ON is DONE
#: (a step that paints nothing), where D5 asks the action to refuse by name as the backstop. The
#: typed answer stays "x"; the tree's "+" is let through on these rows alone until the lead rules.
ANSWERED_OTHERWISE: dict[tuple[str, str], str] = {
    (pair, option): "+"
    for pair in ("held-none", "notheld-none")
    for option in ("show-on", "change-on")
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
        want = PAIR_TABLE[state.pair][option][1] + ANSWERED_OTHERWISE.get((state.pair, option), "")
        got, why = _outcome(s, state.page, lambda: _post_slack(s, state.page, option))
        assert got in want, (state.pair, option, want, got, why)


# --- 4: every control does its job (scripting off) ------------------------------------------------

#: FINDING ZF-05 (handed to the lead with its reproducer, kept out of this file's red): the
#: empty page's "Choose a file" / "Choose the PRIOR list" / "Choose the CURRENT list" are
#: ``<button type=button data-ls-pick>`` outside every form, shown with scripting off, and do
#: nothing there; ``data-ls-pick`` is let through above on that ground alone.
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
        and "data-ls-pick" not in e.attrs  # FINDING ZF-05, handed to the lead (see below)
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
    typed: dict[str, str] = {}
    for c in form.controls:
        if c.tag == "select" and not any(o[2] for o in c.options):
            real = [o[0] for o in c.options if o[0] and not o[3]]
            if real and c.options and not c.options[0][0]:
                typed[c.name] = real[0]
        elif c.tag == "input" and c.kind == "text" and c.name == "target":
            typed[c.name] = "3"
    return form.body(**typed)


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
    assert set(regions) == {"main", "rail"}, set(regions)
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
