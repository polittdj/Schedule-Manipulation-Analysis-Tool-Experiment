"""Every change LODESTAR's studio makes, through ONE door (ADR-0543).

LODESTAR 2.0 edits a slide two ways: the studio's script posts a small JSON body to ``/api/…``
and repaints from the answer, and — with scripting off — the very same controls are plain forms
that post to the v1 routes and redirect. Both land in :func:`perform`. It calls the SAME shared
action Polaris² calls (:mod:`schedule_forensics.web.onepager_actions` — one copy of every refusal,
rule and sentence), and around it does the two things only LODESTAR does:

* **the session log** — the change is logged for undo with the label the studio's log shows
  (:class:`~schedule_forensics.web.lodestar_history.History`; a refused action changes nothing
  and logs nothing), and
* **the toast** — the one-line confirmation or warning the studio floats bottom-right (every
  refusal is also the page's banner, as it always was: never silent, never half-applied).

A schedule's slot (LODESTAR 2.5) has three actions of its own: ``mapping`` — the fields that draw
it — and, on Compare, ``target`` and ``slack`` — the pair's driving-slack target and its two
switches, held as identical copies in both documents (CONTRACT G23). Each is ONE step of the log,
labelled by what it did, which slot and at most a Unique ID — never a field's alias, a task's name
or a value — and refused by name, changing nothing, where it cannot be made.

It also owns the two example lists LODESTAR offers a newcomer: the template's own six rows as a
list, and a PRIOR / CURRENT pair built from them that shows every kind of move. They are read
through the real reader from a real workbook — exactly what downloading the template and
dropping it back would do — and named as examples everywhere they appear.

Std-lib only (the shared actions are), so ``LODESTAR.pyz`` carries it verbatim.
"""

from __future__ import annotations

import datetime as dt
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from schedule_forensics.reports.onepager import (
    HAND_KEY_RE,
    HAND_NAME_MAX,
    LANE_COLOUR_NAMES,
    LANE_GROUND_NAMES,
    MAX_HAND,
    OUTSIDE_DRAWN,
    OnePagerDoc,
    can_draw,
    colour_key,
    hand_key,
    key_aliases,
    parse_date,
)
from schedule_forensics.reports.onepager_compare import same_slack_day
from schedule_forensics.reports.onepager_links import rebind
from schedule_forensics.reports.onepager_tiers import (
    MOST_ROWS,
    UNITS,
    USUAL,
    YEARS_RUN,
    RefusedChoice,
    Timescale,
    choose,
    read_row,
    row_word,
)
from schedule_forensics.reports.schedule_read import FieldMapping, Schedule
from schedule_forensics.reports.session_payload import (
    MAX_COLOURS,
    NOT_XML_CHAR,
    hand_item,
    page_lanes,
)
from schedule_forensics.reports.tableset import Cell, Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import lodestar_schedule
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web.lodestar_history import History, capture
from schedule_forensics.web.onepager import (
    TEMPLATE_HEADER,
    TEMPLATE_ROWS,
    link_idents,
    onepager_deck,
)
from schedule_forensics.web.onepager_common import OnePagerSession, timeline_doc
from schedule_forensics.web.onepager_compare import (
    compare_link_idents,
    onepager_compare_deck,
    push_needs,
)

#: The studio's two pages, by the name its API uses.
PAGES: tuple[str, str] = ("timeline", "compare")
#: What :func:`perform` accepts (``upload`` is a file — a list, the risk register or an export to
#: restore, by its ``kind`` field; the rest are small JSON / form bodies; ``risks`` clears the
#: register, ADR-0544; ``mapping``, ``target`` and ``slack`` are a schedule's, LODESTAR 2.5;
#: ``colours`` the colour of each swimlane's bars and milestones, LODESTAR 2.8, item 11; ``grounds``
#: the colour behind each swimlane, LODESTAR 2.8.1; ``manual`` the items added by hand on
#: the Timeline and the switch of their mark, LODESTAR 2.8, item 8; ``push`` Compare's "Pushed by /
#: Why" switch, LODESTAR 2.8.1; ``timescale`` the rows of a slide's timeline and ``percent``
#: whether it shows the % complete, LODESTAR 2.10).
ACTIONS: frozenset[str] = frozenset(
    {
        "upload",
        "example",
        "title",
        "window",
        "today",
        "clear",
        "links",
        "swap",
        "marking",
        "risks",
        "mapping",
        "target",
        "slack",
        "parts",
        "colours",
        "grounds",
        "manual",
        "push",
        "timescale",
        "percent",
    }
)
#: An upload's kinds: a One-Pager list (the default), the risk register, an export to restore.
UPLOAD_KINDS: tuple[str, ...] = ("list", "risks", "restore")
#: A Timeline schedule part's number, as the remove form sends it (ASCII digits, a few of them).
_ORDINAL = re.compile(r"[1-9][0-9]{0,5}")
#: What "Add another schedule" says of a file it cannot add (LODESTAR 2.7, item 9) — default words.
_ADD_EXCEL = (
    "{name} was not added: “Add another schedule” takes a schedule — a .mpp or its MS Project "
    "XML. Drop an Excel list on the list slot to replace the Timeline with it."
)
_NOT_A_PART = "That schedule is not one the Timeline draws from any more. Nothing changed."
_PARTS_ACTION = "Say which schedule to remove from the Timeline. Nothing changed."

#: A typed driving-slack target: a Unique ID's digits, as MS Project shows it (ASCII only — Python's
#: ``int`` would also take other scripts' digits and underscores — and at most 18 of them: the
#: record's reader takes a whole number of 18 digits, so every target set here round-trips).
_UNIQUE_ID = re.compile(r"[0-9]{1,18}")
#: ``extra1`` … ``extraN``: the mapping's extra fields, in N's order (a list travels as strings).
_EXTRA = re.compile(r"extra([1-9][0-9]{0,2})")
#: The words a driving-slack switch takes: the page's own forms send one of them in a hidden
#: field (no checkbox anywhere: a box and its hidden twin post one name twice).
_SWITCH_WORDS = {"on": True, "off": False}
_COMPARE_ONLY = (
    "Driving slack is the Compare page's: its target and switches need a PRIOR and a CURRENT "
    "schedule."
)
_NOT_A_UID = (
    "The driving-slack target must be a task's Unique ID — a whole number such as 152. "
    "Nothing changed."
)
_TYPE_A_UID = "Type the task's Unique ID — a whole number such as 152. Nothing changed."
_NO_FIELD = "Say which field to change. Nothing changed."
_NOT_SHOWN = "The field to remove is not one of the fields shown. Nothing changed."
_EXTRAS_OR_ONE = (
    "Send the whole list of extra fields, or add or remove one — not both. Nothing changed."
)
_SWITCH_WORD = "A driving-slack switch is set on or off. Nothing changed."
#: A marking request naming neither word: refused, nothing changed (R-108 Nd — it toggled, so it
#: could LOWER a CUI session). Public: the tests pin it by name.
MARKING_REFUSED = "The marking is set to CUI or Unclassified. Nothing changed."
_SWITCH_NONE = (
    "Say which driving-slack switch to set — show or change — and on or off. Nothing changed."
)
_UNKNOWN_SLOT = "Unknown slot — choose the fields of the PRIOR or the CURRENT schedule."
_DAY_LENGTHS = (
    "The change from PRIOR cannot be shown: the PRIOR and CURRENT schedules' project calendars "
    "count a working day differently, and driving slack in two day lengths is never subtracted. "
    "Nothing changed."
)

#: The example list's and the example pair's file names — named as examples wherever they show.
EXAMPLE_LIST = "example-list.xlsx"
EXAMPLE_PRIOR, EXAMPLE_CURRENT = "example-prior.xlsx", "example-current.xlsx"
#: The example PRIOR list: last month's version of the template's rows, so the pair shows every
#: kind of move — Boots 1 slips, the lander campaign pulls in, MET Testing slips and is newly
#: complete, Boots 2 and MET On-Dock stand still, the CDR is new and the readiness review is gone.
#: Column B is each task's Unique ID (ADR-0545) — the SAME id as the template's row for the same
#: task, so the pair is matched the way the operator's own lists now are; the CDR's 104 is in
#: the current list only and the readiness review's 107 in this one only.
EXAMPLE_PRIOR_ROWS: tuple[tuple[Cell, ...], ...] = (
    ("Flight Manifests", 101, "Boots 1", "6/1/2027", "6/1/2027", ""),
    ("Flight Manifests", 102, "Boots 2", "3/28/2028", "3/28/2028", ""),
    ("Dallas", 103, "Uncrewed Lander Campaign", "4/20/2027", "7/15/2027", ""),
    ("Crew Life", 105, "MET Testing", "12/1/2026", "3/31/2027", "In Progress"),
    ("Crew Life", 106, "MET On-Dock", "10/15/2026", "10/15/2026", "Complete"),
    ("Crew Life", 107, "Crew Readiness Review", "2/1/2027", "2/1/2027", ""),
)


@dataclass(frozen=True)
class Outcome:
    """What one action did: the label it was logged under (``None`` when nothing changed — a
    refusal, or a no-op), and the toast the studio floats (``""`` for none) with its status
    (``pass`` / ``warn`` / ``info``). ``page`` is the page the outcome belongs to when it is
    not the page the action was posted from — a restore lands on the page the export came from
    (ADR-0544); ``None`` otherwise."""

    label: str | None
    toast: str = ""
    status: str = "info"
    page: str | None = None


def page_of(value: str | None) -> str:
    """``"compare"`` for the Compare page (by its API name or its v1 path), else ``"timeline"``."""
    v = (value or "").strip().lower()
    return "compare" if v in ("compare", "onepager-compare", "/onepager-compare") else "timeline"


def item_name(label: str) -> str:
    """The item's own name out of a link label ``swimlane · item (dates)`` — what the log and the
    toasts say (the swimlane and the dates are on the slide already)."""
    name = label.split(" · ", 1)[1] if " · " in label else label
    head, sep, tail = name.rpartition(" (")
    return head if sep and tail.endswith(")") else name


def _workbook(rows: tuple[tuple[Cell, ...], ...]) -> bytes:
    return render_xlsx(
        TableSet("One-Pager list", (Table("One-Pager list", TEMPLATE_HEADER, rows),))
    )


def _message(st: OnePagerSession, page: str) -> tuple[str | None, bool]:
    if page == "compare":
        return st.onepager_compare_msg, st.onepager_compare_is_error
    return st.onepager_msg, st.onepager_is_error


def _links_message(st: OnePagerSession, page: str) -> tuple[str | None, bool]:
    if page == "compare":
        return st.onepager_compare_links_msg, st.onepager_compare_links_is_error
    return st.onepager_links_msg, st.onepager_links_is_error


def _refused(st: OnePagerSession, page: str, *, links: bool = False) -> Outcome:
    """A refusal: logged as nothing, toasted as its own sentence (the banner carries it too)."""
    msg, _error = _links_message(st, page) if links else _message(st, page)
    return Outcome(None, msg or "Nothing changed.", "warn")


def perform(
    st: OnePagerSession,
    history: History,
    action: str,
    params: Mapping[str, str],
    *,
    max_bytes: int,
    upload: tuple[str | None, bytes] | None = None,
    schedule: tuple[Schedule, str] | str | None = None,
    dates: tuple[dt.date, dt.date] | None = None,
) -> Outcome:
    """Do ``action`` with ``params`` (every value a string, as a form or a JSON body gives it) on
    ``params["page"]``, log it, and say how it went. ``upload`` is ``(file name, bytes)`` for the
    ``upload`` action. ``schedule`` is what LODESTAR's intake made of a LIST upload that is not a
    workbook (CONTRACT G31): the schedule read and the digest of the uploaded bytes — landed as an
    unmapped schedule document — or the sentence that refused it; ``None`` (a workbook) takes
    today's path. ``dates`` is the page's data date and the day its slide is made, as the slide is
    about to be drawn with them: ``timescale`` then says which rows are DRAWN. An unknown action
    changes nothing and says so."""
    page = page_of(params.get("page"))
    get = params.get
    before = capture(st)
    compare = page == "compare"
    if action == "upload":
        if upload is None:
            return Outcome(None, "No file arrived — choose the file again.", "warn")
        name, data = upload
        layout = get("layout", "auto") or "auto"
        kind = (get("kind") or "list").strip().lower()
        if kind == "risks":
            had_risks = st.onepager_risks
            actions.load_risks(st, page, name, data, max_bytes=max_bytes)
            if st.onepager_risks is had_risks or st.onepager_risks is None:
                return _refused(st, page)
            label = f"Risks loaded: {st.onepager_risks.source}"
            history.record(label, before, st, always=True)
            return _loaded(st, page, label)
        if kind == "restore":
            # a schedule's slide (record format 4) is rebuilt with the ONE function that wrote
            # its sentences, which the shared actions sit below and may not import (B4)
            got = actions.restore_export(
                st,
                page,
                name,
                data,
                max_bytes=max_bytes,
                schedule_sentences=lodestar_schedule.schedule_sentences,
                merge_parts=lodestar_schedule.assemble,
            )
            if isinstance(got, str):
                _tell(st, page, got)
                return Outcome(None, got, "warn")
            label = f"Restored from {actions.source_name(name)}"
            # the restore's sentence — the marking and data date it applied included — goes on
            # the LANDED page's banner too: with scripting off there is no toast, and a restore
            # that changed the marking said nothing (E-14-F2; ADR-0544 "and SAYS so")
            if got.page == "compare":
                st.onepager_compare_msg, st.onepager_compare_is_error = got.message, False
            else:
                st.onepager_msg, st.onepager_is_error = got.message, False
            history.record(label, before, st, always=True)
            return Outcome(label, got.message, "pass", page=got.page)
        if isinstance(schedule, str):
            _tell(st, page, schedule)
            return Outcome(None, schedule, "warn")
        if not compare and (get("add") or "").strip() == "1":
            # "Add another schedule" (LODESTAR 2.7, item 9): a part ADDED to the Timeline's
            # schedules — never a workbook, never a replacement of what it draws
            if schedule is None:
                return _warn(st, page, _ADD_EXCEL.format(name=actions.source_name(name)))
            return _part_added(st, history, name, schedule, before)
        if schedule is not None:
            return _schedule_loaded(st, history, page, get("slot"), name, schedule, before)
        if compare:
            slot = (get("slot") or "current").strip().lower()
            had = st.onepager_prior if slot == "prior" else st.onepager_current
            actions.load_compare(st, slot, name, data, max_bytes=max_bytes, layout=layout)
            now = st.onepager_prior if slot == "prior" else st.onepager_current
            if now is had or now is None:
                return _refused(st, page)
            history.record(f"{slot.upper()} list loaded", before, st, always=True)
            return _loaded(st, page, f"{slot.upper()} list loaded")
        had_doc = st.onepager
        actions.load_list(st, name, data, max_bytes=max_bytes, layout=layout)
        if st.onepager is had_doc or st.onepager is None:
            return _refused(st, page)
        _no_parts(st)  # an Excel list replaces every schedule the Timeline drew from
        label = f"List loaded: {st.onepager.source}"
        history.record(label, before, st, always=True)
        return _loaded(st, page, label)
    if action == "example":
        if compare:
            # the real path, twice: each list read from a real workbook and dropped on its slot,
            # so the operator's Compare links re-bind exactly as they would to any new pair
            actions.load_compare(
                st, "prior", EXAMPLE_PRIOR, _workbook(EXAMPLE_PRIOR_ROWS), max_bytes=max_bytes
            )
            actions.load_compare(
                st, "current", EXAMPLE_CURRENT, _workbook(TEMPLATE_ROWS), max_bytes=max_bytes
            )
            prior, current = st.onepager_prior, st.onepager_current
            if prior is None or current is None:  # pragma: no cover — a fixed workbook
                return _refused(st, page)
            st.onepager_compare_msg = (
                f"Loaded the example pair: {prior.source} as PRIOR ({len(prior.items)} items) and "
                f"{current.source} as CURRENT ({len(current.items)} items) — the template's own "
                "rows, last month and this month."
            )
            st.onepager_compare_is_error = False
            history.record("Both lists loaded", before, st, always=True)
            return Outcome("Both lists loaded", "Example pair loaded — PRIOR and CURRENT.", "pass")
        actions.load_list(st, EXAMPLE_LIST, _workbook(TEMPLATE_ROWS), max_bytes=max_bytes)
        _no_parts(st)
        label = f"List loaded: {EXAMPLE_LIST}"
        history.record(label, before, st, always=True)
        return _loaded(st, page, label)
    if action == "title":
        (actions.set_compare_title if compare else actions.set_title)(st, get("title", "") or "")
        return _logged(history, "Slide title changed", before, st)
    if action == "window":
        verb = (get("action") or "apply").strip().lower()
        setter = actions.set_compare_window if compare else actions.set_window
        setter(st, get("start", "") or "", get("end", "") or "", verb)
        win = st.onepager_compare_window if compare else st.onepager_window
        if verb == "clear":
            return _logged(history, "Date window cleared", before, st)
        if _message(st, page)[1] or win is None:
            return _refused(st, page)
        label = f"Date window {win[0].isoformat()} → {win[1].isoformat()}"
        return _logged(history, label, before, st)
    if action == "today":
        verb = (get("action") or "apply").strip().lower()
        actions.set_today(st, "compare" if compare else "onepager", get("today", "") or "", verb)
        if verb == "clear":
            return _logged(history, "Data date cleared", before, st, toast=_message(st, page)[0])
        if _message(st, page)[1] or st.onepager_today is None:
            return _refused(st, page)
        iso = st.onepager_today.isoformat()
        toast = (
            f"Data date {iso} — the red line, caption and legend follow it on both pages and in "
            "every PowerPoint."
        )
        return _logged(history, f"Data date {iso}", before, st, toast=toast)
    if action == "clear":
        return _clear(st, history, page, before)
    if action == "links":
        return _links(st, history, page, before, params)
    if action == "risks":
        verb = (get("action") or "clear").strip().lower()
        if verb != "clear":
            return Outcome(None, f"Unknown risks action “{verb[:20]}” — nothing changed.", "warn")
        actions.clear_risks(st, page)
        return _logged(history, "Risks cleared", before, st, toast=_message(st, page)[0])
    if action == "swap":
        actions.swap_compare(st)
        return _logged(history, "Prior and current swapped", before, st)
    if action == "mapping":
        return _mapping(st, history, page, params, before)
    if action == "target":
        return _target(st, history, page, params, before)
    if action == "slack":
        return _slack(st, history, page, params, before)
    if action == "parts":
        return _parts(st, history, page, params, before)
    if action == "colours":
        return _colours(st, history, page, params, before)
    if action == "grounds":
        return _grounds(st, history, page, params, before)
    if action == "manual":
        return _manual(st, history, page, params, before)
    if action == "push":
        return _push(st, history, page, params, before)
    if action == "timescale":
        return _timescale(st, history, page, params, before, dates)
    if action == "percent":
        return _percent(st, history, page, params, before)
    if action == "marking":
        want = (get("marking") or "").strip().lower()
        if want not in ("cui", "unclassified"):
            # a request naming neither word changes NOTHING (R-108 Nd: it used to TOGGLE, so any
            # other word — or none — lowered a CUI session); fixed words, nothing of it echoed,
            # on the page's banner too: with scripting off there is no toast (R-113 (2))
            return _warn(st, page, MARKING_REFUSED)
        unclassified = want == "unclassified"
        set_unclassified(st, unclassified)
        word = "Unclassified" if unclassified else "CUI"
        toast = (
            f"Marked {word} — the page bars and every PowerPoint, PDF and Excel export now "
            "carry it."
        )
        return _logged(history, f"Marking switched to {word}", before, st, toast=toast)
    return Outcome(None, f"Unknown action “{action[:20]}” — nothing changed.", "warn")


def _schedule_loaded(
    st: OnePagerSession,
    history: History,
    page: str,
    slot: str | None,
    name: str | None,
    schedule: tuple[Schedule, str],
    before: tuple[object, ...],
) -> Outcome:
    """A schedule dropped on a list slot lands as a schedule document with its own sentence: the
    file read, how many tasks, what it started from or what to choose next. A NEW document every
    time, so the same file dropped twice is loaded twice (``perform`` decides a load by identity).
    Logged and undoable like any load; the operator's logic links are re-bound exactly as a
    list's load re-binds them.

    A schedule dropped on a slot that holds a SCHEDULE document — every monthly update — starts
    from THAT document's fields where this file carries them
    (:func:`~schedule_forensics.web.lodestar_schedule.reuse_mapping`, D5: by KEY), a document
    restored from its record too (it holds no schedule, but its fields' keys); else, on Compare,
    from the OTHER slot's (A1, plan L4); else UNMAPPED — no swimlane field, no include flag:
    nothing drawn yet. On the Timeline only the replaced document's fields count. The pair's
    driving-slack state (G23) comes from the other slot's document when it holds one
    (:func:`~.lodestar_schedule.adopt`), else from the replaced document's: a Compare schedule
    document always holds the state, so its record restores field for field. The sentence says
    which document the load started from — by counts, never a field's label (Law 1)."""
    read, sign = schedule
    source = actions.source_name(name)
    count = len(read.tasks)
    tasks = f"{count:,} task" + ("" if count == 1 else "s")
    choose = "Nothing is drawn yet: choose the swimlane field and the include field."
    cut = actions.name_cut_notice(name)
    if page == "compare":
        which = (slot or "current").strip().lower()
        if which not in ("prior", "current"):
            msg = f"Unknown slot “{which[:20]}” — drop the schedule onto PRIOR or CURRENT."
            _tell(st, page, msg)
            return Outcome(None, msg, "warn")
        # it starts from the fields of the schedule document it REPLACES where this file carries
        # them, else from the other slot's (A1; D5), and it takes the pair's driving-slack state
        # from the other slot's document, else the replaced one's (G23) — a Compare schedule
        # document always holds one, so its record restores field for field
        other = st.onepager_current if which == "prior" else st.onepager_prior
        replaced = st.onepager_prior if which == "prior" else st.onepager_current
        mine, theirs = _fields_of(replaced), _fields_of(other)
        kept = lodestar_schedule.reuse_mapping(read, mine)
        taken = kept if kept.lane else lodestar_schedule.reuse_mapping(read, theirs)
        # the pair's state: the other slot's document holds it, else the document replaced
        holder = other if other is not None and other.slack is not None else replaced
        doc = lodestar_schedule.adopt(
            lodestar_schedule.document(read, taken, source=source, digest=sign), holder
        )
        said = (
            _started(mine, taken, "replaced")
            if kept.lane or not (theirs and theirs.lane and theirs.include)
            else ""
        ) or _started(theirs, taken, "PRIOR" if which == "current" else "CURRENT")
        said = said or choose
        if doc.slack is not None and doc.slack.target is not None:
            said += f" It takes the pair's driving-slack target, Unique ID {doc.slack.target}."
        if which == "prior":
            st.onepager_prior = doc
        else:
            st.onepager_current = doc
            st.onepager_compare_links = rebind(
                st.onepager_compare_links,
                compare_link_idents(st),
                actions._compare_labels(st),
                actions._compare_aliases(st),
            )
        st.onepager_compare_title = ""
        st.onepager_compare_msg = (
            f"Read {source} as the {which.upper()} schedule: {tasks}. {said}{cut}"
        )
        st.onepager_compare_is_error = False
        label = f"{which.upper()} schedule loaded"
    else:
        mine = _fields_of(st.onepager)
        taken = lodestar_schedule.reuse_mapping(read, mine)
        doc = lodestar_schedule.document(read, taken, source=source, digest=sign)
        if st.onepager is not None:
            # it REPLACES a list: the items added by hand went with it (LODESTAR 2.8, item 8);
            # a Timeline of hand items alone keeps them
            actions.drop_hand(st)
        st.onepager = doc
        _no_parts(st)  # a schedule dropped on the list slot REPLACES what the Timeline draws
        st.onepager_title = ""
        st.onepager_links = rebind(
            st.onepager_links, link_idents(st), actions._labels(st), key_aliases(doc.items)
        )
        said = _started(mine, taken, "replaced") or choose
        st.onepager_msg = f"Read {source}: {tasks}. {said}{cut}"
        st.onepager_is_error = False
        label = f"Schedule loaded: {source}"
    history.record(label, before, st, always=True)
    return _loaded(st, page, label)


def _no_parts(st: OnePagerSession) -> None:
    """The Timeline draws from one document now: no parts (LODESTAR 2.7, item 9)."""
    if getattr(st, "onepager_parts", ()):
        st.onepager_parts = ()  # type: ignore[attr-defined]


def _put_parts(st: OnePagerSession, parts: tuple[lodestar_schedule.Part, ...]) -> None:
    """The Timeline draws from ``parts``: two or more are kept with their merged document in the
    list slot; one is a one-file Timeline — its own document, its bare keys — and keeps none."""
    merged = lodestar_schedule.merge(parts)
    st.onepager = merged
    if len(parts) >= 2:
        st.onepager_parts = parts  # type: ignore[attr-defined]
    else:
        _no_parts(st)


def _part_aliases(parts: tuple[lodestar_schedule.Part, ...]) -> dict[str, str]:
    """The keys the Timeline's items answered to before (ADR-0545's aliases, each part's own
    behind its ordinal), so a link made on a 2.1 slide of one file still finds its item."""
    return {
        lodestar_schedule.part_key(part.ordinal, old): lodestar_schedule.part_key(part.ordinal, new)
        for part in parts
        for old, new in key_aliases(part.doc.items).items()
    }


def _part_added(
    st: OnePagerSession,
    history: History,
    name: str | None,
    schedule: tuple[Schedule, str],
    before: tuple[object, ...],
) -> Outcome:
    """A schedule ADDED to the Timeline's (LODESTAR 2.7, item 9): derived under the shared
    swimlane field and include flag, given the next ordinal, merged with the rest — or refused
    by name, nothing changed. The title, the window and the links stay: no existing item's key
    moves (:func:`~schedule_forensics.web.lodestar_schedule.part_key`)."""
    read, sign = schedule
    source = actions.source_name(name)
    parts = lodestar_schedule.timeline_parts(st)
    try:
        now = lodestar_schedule.add_part(parts, read, source=source, digest=sign)
    except lodestar_schedule.Refused as refused:
        return _warn(st, "timeline", str(refused))
    _put_parts(st, now)
    st.onepager_links = rebind(
        st.onepager_links, link_idents(st), actions._labels(st), _part_aliases(now)
    )
    added = now[-1].doc
    shown = lodestar_schedule.shown_names(part.doc.source for part in now)[-1]
    count = len(read.tasks)
    tasks = f"{count:,} task" + ("" if count == 1 else "s")
    drawn = len(added.items)
    st.onepager_msg = (
        f"Added {shown} to the Timeline: {tasks}, {drawn:,} drawn with the Timeline's swimlane "
        f"field and include flag. The Timeline now draws from {len(now)} schedules."
        f"{actions.name_cut_notice(name)}"
    )
    st.onepager_is_error = False
    label = f"Schedule added: {shown}"
    history.record(label, before, st, always=True)
    return _loaded(st, "timeline", label)


def _parts(
    st: OnePagerSession,
    history: History,
    page: str,
    params: Mapping[str, str],
    before: tuple[object, ...],
) -> Outcome:
    """``parts``: ``action=remove`` and ``part=<ordinal>`` take one schedule off a Timeline that
    draws from several (LODESTAR 2.7, item 9). The rest keep their ordinals — and so their keys:
    no other part is renumbered — and one left is the one-file Timeline of that file, whose
    links find their items again by the part's own keys. Refused by name, nothing changed, on
    Compare, for any other action, or for a schedule the Timeline does not draw from."""
    if page == "compare":
        return _warn(st, page, _PARTS_ACTION)
    verb = (params.get("action") or "").strip().lower()
    typed = (params.get("part") or "").strip()
    if verb != "remove" or _ORDINAL.fullmatch(typed) is None:
        return _warn(st, page, _PARTS_ACTION)
    parts = lodestar_schedule.timeline_parts(st)
    names = lodestar_schedule.shown_names(part.doc.source for part in parts)
    gone = [at for at, part in enumerate(parts) if part.ordinal == int(typed)]
    if len(parts) < 2 or not gone:
        return _warn(st, page, _NOT_A_PART)
    shown = names[gone[0]]
    now = tuple(part for part in parts if part.ordinal != int(typed))
    _put_parts(st, now)
    # one left: its items take their bare keys back — a link finds its item by the part's key
    aliases = _part_aliases(now)
    if len(now) == 1:
        aliases.update(
            {lodestar_schedule.part_key(now[0].ordinal, it.key): it.key for it in now[0].doc.items}
        )
    st.onepager_links = rebind(st.onepager_links, link_idents(st), actions._labels(st), aliases)
    left = (
        f"The Timeline now draws from {len(now)} schedules."
        if len(now) >= 2
        else f"The Timeline now draws from {now[0].doc.source} alone."
    )
    st.onepager_msg, st.onepager_is_error = f"Removed {shown} from the Timeline. {left}", False
    label = f"Schedule removed: {shown}"
    history.record(label, before, st, always=True)
    return Outcome(label, st.onepager_msg, "pass")


def _fields_of(doc: OnePagerDoc | None) -> FieldMapping | None:
    """The fields a slot's document can pass on: a SCHEDULE document's mapping — held or not (a
    restored one keeps its fields' keys) — and nothing of an Excel list or an empty slot."""
    if doc is None or doc.derived != lodestar_schedule.DERIVED:
        return None
    return doc.mapping


def _started(theirs: FieldMapping | None, taken: FieldMapping, whose: str) -> str:
    """What a loaded schedule started from: the fields of the schedule it replaced (``whose``
    ``"replaced"``: it KEEPS them) or of the other slot's (``"PRIOR"`` / ``"CURRENT"``: it STARTS
    from them) where this file carries them, or why it did not (``""``: that document had no
    fields chosen to offer). Counts only — never a field's label (Law 1)."""
    if theirs is None or not (theirs.lane and theirs.include):
        return ""
    if not taken.lane:
        return (
            f"The {whose} schedule's swimlane field or include flag is not a field of this file. "
            "Nothing is drawn yet: choose the swimlane field and the include field."
        )
    had, kept = len(theirs.extras), len(taken.extras)
    extras = ""
    if had and kept == had:
        extras = f" and its {had} extra field" + ("" if had == 1 else "s")
    elif had:
        extras = f" and {kept} of its {had} extra fields — this file does not carry the rest"
    verb = "keeps" if whose == "replaced" else "starts from"
    return f"It {verb} the {whose} schedule's swimlane field and include flag{extras}."


def _clear(st: OnePagerSession, history: History, page: str, before: tuple[object, ...]) -> Outcome:
    """``clear``: the page's slots emptied, said by what they held — a schedule is not "a list"
    (the lead's ruling on B11's V3). A schedule's slot: "Schedule cleared"; Compare: "Both
    schedules cleared" when both slots hold schedules, "Both slots cleared" when a schedule is
    beside an Excel list or an empty slot. With no schedule an Excel list keeps its words, byte
    for byte: "List cleared", "Both lists cleared". The label and the page's sentence alike."""
    if page == "compare":
        held = [
            doc is not None and doc.derived == lodestar_schedule.DERIVED
            for doc in (st.onepager_prior, st.onepager_current)
        ]
        actions.clear_compare(st)
        said = "Both lists cleared"
        if all(held):
            said = "Both schedules cleared"
        elif any(held):
            said = "Both slots cleared"
        msg = st.onepager_compare_msg or ""
        st.onepager_compare_msg = said + msg.removeprefix("Both lists cleared")
        return _logged(history, said, before, st)
    schedule = st.onepager is not None and st.onepager.derived == lodestar_schedule.DERIVED
    several = lodestar_schedule.holds_parts(st)
    actions.clear_list(st)
    _no_parts(st)
    said = "Schedules cleared" if several else "Schedule cleared" if schedule else "List cleared"
    st.onepager_msg = said + (st.onepager_msg or "").removeprefix("List cleared")
    return _logged(history, said, before, st)


# ── a schedule's actions (LODESTAR 2.5): its fields; the pair's driving-slack target, switches ──


def _warn(st: OnePagerSession, page: str, msg: str) -> Outcome:
    """A schedule action refused: nothing changed, nothing logged; the page's banner and the toast
    say why."""
    _tell(st, page, msg)
    return Outcome(None, msg, "warn")


def _done(
    st: OnePagerSession,
    history: History,
    page: str,
    before: tuple[object, ...],
    label: str,
    toast: str,
) -> Outcome:
    """A schedule action that changed the session: ONE step of the log, the banner and the toast
    its sentence."""
    if page == "compare":
        st.onepager_compare_msg, st.onepager_compare_is_error = toast, False
    else:
        st.onepager_msg, st.onepager_is_error = toast, False
    history.record(label, before, st)
    return Outcome(label, toast, "pass")


def _differs(was: OnePagerDoc | None, now: OnePagerDoc | None) -> bool:
    """Whether ``now`` is a change from ``was`` — an equal re-derivation is none, and is never put
    in the slot (a new object there would move the slot's generation for nothing)."""
    return now is not was and now != was


def _mapping(
    st: OnePagerSession,
    history: History,
    page: str,
    params: Mapping[str, str],
    before: tuple[object, ...],
) -> Outcome:
    """``mapping``: the swimlane field (``lane``), the include flag (``include``) and the extras
    of the slot's schedule — the Timeline's, or the Compare slot named in ``slot`` (``current``
    when none is) — each a field KEY of that file. **The action keeps what a body does not
    name** (the switches' rule, stage C): ``lane`` / ``include`` ABSENT is kept, PRESENT sets,
    present and EMPTY clears — so a form that sends one field cannot empty the others, and a
    form drawn before another change undoes nothing. The extras: ``extra1`` … (in their order)
    REPLACE them; ``add=<key>`` appends ONE and ``remove=<key>`` removes ONE; none of the three
    keeps them. ``extraN`` beside ``add`` or ``remove``, a ``remove`` of a field not shown and a
    body that names no field at all are refused by name. The document is derived again from the
    schedule it holds, its driving slack with it, and the logic links re-bound as a load of that
    slot re-binds them."""
    get = params.get
    compare = page == "compare"
    if compare:
        slot = (get("slot") or "current").strip().lower()
        if slot not in ("prior", "current"):
            return _warn(st, page, _UNKNOWN_SLOT)
        doc = st.onepager_prior if slot == "prior" else st.onepager_current
        where, whose = f"the {slot.upper()} slot", f"the {slot.upper()} schedule"
    else:
        slot, doc = "list", st.onepager
        where, whose = "the list slot", "the schedule on the list slot"
    # a Timeline of several schedules (LODESTAR 2.7, item 9): ONE mapping, every part's
    several = not compare and lodestar_schedule.holds_parts(st)
    parts = lodestar_schedule.timeline_parts(st) if several else ()
    if doc is None:
        return _warn(
            st,
            page,
            f"{where[0].upper()}{where[1:]} holds no schedule: drop a .mpp or MS Project XML "
            "file on it to choose its fields.",
        )
    if not parts and doc.derived == lodestar_schedule.DERIVED and doc.schedule is None:
        # WHY it is not held is the document's to say: restored from its record, rebuilt from a
        # deck that lost it, or let go by the session log (never one sentence for all three)
        return _warn(
            st,
            page,
            f"{whose[0].upper()}{whose[1:]} is not held: {lodestar_schedule.not_held(doc)}. "
            f"Drop its file on {where} again to change its fields.",
        )
    numbered = sorted(
        (int(match.group(1)), value.strip())
        for key, value in params.items()
        if (match := _EXTRA.fullmatch(key)) is not None
    )
    add, remove = (get("add") or "").strip(), (get("remove") or "").strip()
    named = [key for key in ("lane", "include", "add", "remove") if key in params]
    if not named and not numbered:
        return _warn(st, page, _NO_FIELD)
    if numbered and ("add" in params or "remove" in params):
        return _warn(st, page, _EXTRAS_OR_ONE)
    had = doc.mapping or FieldMapping()
    extras = tuple(value for _n, value in numbered if value) if numbered else had.extras
    if remove:
        if remove not in extras:
            return _warn(st, page, _NOT_SHOWN)
        extras = tuple(key for key in extras if key != remove)
    if add:
        extras = (*extras, add)
    remapped: tuple[lodestar_schedule.Part, ...] = ()
    try:
        mapping = FieldMapping(
            (get("lane") or "").strip() if "lane" in params else had.lane,
            (get("include") or "").strip() if "include" in params else had.include,
            extras,
        )
        if parts:
            remapped = lodestar_schedule.remap_parts(parts, mapping)
            now = lodestar_schedule.merge(remapped) or doc  # two parts or more: never None
        else:
            now = lodestar_schedule.remap(doc, mapping)
    except ValueError as refused:  # Refused, or the mapping's own seventh-extra refusal (B1)
        return _warn(st, page, str(refused))
    if not _differs(doc, now):
        return Outcome(None)
    if slot == "prior":
        st.onepager_prior = now
    elif slot == "current":
        st.onepager_current = now
        st.onepager_compare_links = rebind(
            st.onepager_compare_links,
            compare_link_idents(st),
            actions._compare_labels(st),
            actions._compare_aliases(st),
        )
    elif remapped:
        _put_parts(st, remapped)
        st.onepager_links = rebind(
            st.onepager_links, link_idents(st), actions._labels(st), _part_aliases(remapped)
        )
    else:
        st.onepager = now
        st.onepager_links = rebind(
            st.onepager_links, link_idents(st), actions._labels(st), key_aliases(now.items)
        )
    what = "the schedules" if remapped else "the schedule"
    if now.notes:
        toast = f"Fields chosen for {whose if compare else what}. {' '.join(now.notes)}"
    else:
        # "selected", the card's word: the slide may still leave some of them off (A9)
        drawn = len(now.items)
        left = sum(
            len({uid for uid, _reason in one.left_out})
            for one in ([part.doc for part in remapped] if remapped else [now])
        )
        counts = f"{drawn:,} task" + ("" if drawn == 1 else "s") + " selected"
        if left:
            counts += f", {left:,} flagged task" + ("" if left == 1 else "s") + " left out"
        toast = f"Fields chosen for {whose if compare else what}: {counts}."
    kind = _kind(had, mapping)
    if kind is None:
        label = f"{slot.upper()} schedule fields changed" if compare else "Schedule fields changed"
    else:
        label = f"{slot.upper()}: {kind}" if compare else kind[:1].upper() + kind[1:]
    return _done(st, history, page, before, label, toast)


def _kind(had: FieldMapping, now: FieldMapping) -> str | None:
    """The KIND of a mapping change that changes exactly ONE part (A10) — the swimlane field or
    the include flag CHOSEN, one extra field added or removed, the others in their order — for
    the log; ``None`` for anything else (several parts, a field cleared, the extras re-ordered).
    Never a field's label, alias or key (Law 1)."""
    parts: list[str] = []
    if now.lane != had.lane:
        parts.append("swimlane field chosen" if now.lane else "")
    if now.include != had.include:
        parts.append("include flag chosen" if now.include else "")
    added = [key for key in now.extras if key not in had.extras]
    removed = [key for key in had.extras if key not in now.extras]
    parts += ["a field added"] * len(added) + ["a field removed"] * len(removed)
    stayed = [key for key in now.extras if key in had.extras]
    if stayed != [key for key in had.extras if key in now.extras]:
        parts.append("")  # the extras re-ordered
    return parts[0] if len(parts) == 1 and parts[0] else None


def _pair_refusal(
    prior: OnePagerDoc | None, current: OnePagerDoc | None, what: str, *, held: bool
) -> str:
    """Why the pair cannot take ``what`` (``""`` when it can): it needs a schedule document in
    BOTH slots — every slot at fault is named — and, with ``held``, the schedules themselves
    (a document restored from its record holds none: its file is needed again)."""
    pair = (("PRIOR", prior), ("CURRENT", current))
    faults = [
        f"the {slot} slot holds {'nothing' if doc is None else 'an Excel list'}"
        for slot, doc in pair
        if doc is None or doc.derived != lodestar_schedule.DERIVED
    ]
    if faults:
        return f"{what} a schedule in both slots: {' and '.join(faults)}."
    gone = [
        (slot, lodestar_schedule.not_held(doc))
        for slot, doc in pair
        if held and doc is not None and doc.schedule is None
    ]
    if len(gone) == 2 and gone[0][1] == gone[1][1]:
        return (
            f"The PRIOR and CURRENT schedules are not held: {gone[0][1]}. Drop each one's file "
            "on its slot again to set a driving-slack target."
        )
    if len(gone) == 2:  # each for its own reason
        return (
            f"The PRIOR schedule is not held: {gone[0][1]}. The CURRENT schedule is not held: "
            f"{gone[1][1]}. Drop each one's file on its slot again to set a driving-slack target."
        )
    if gone:
        slot, why = gone[0]
        return (
            f"The {slot} schedule is not held: {why}. Drop its file on the {slot} slot "
            "again to set a driving-slack target."
        )
    return ""


def _commit_pair(
    st: OnePagerSession,
    history: History,
    page: str,
    before: tuple[object, ...],
    pair: tuple[OnePagerDoc | None, OnePagerDoc | None],
    label: str,
    toast: str,
) -> Outcome:
    """Both documents of a pair-wide change put back together — ONE step — or, when neither
    differs, nothing at all."""
    prior, current = pair
    moved = False
    if _differs(st.onepager_prior, prior):
        st.onepager_prior, moved = prior, True
    if _differs(st.onepager_current, current):
        st.onepager_current, moved = current, True
    if not moved:
        return Outcome(None)
    return _done(st, history, page, before, label, toast)


def _target(
    st: OnePagerSession,
    history: History,
    page: str,
    params: Mapping[str, str],
    before: tuple[object, ...],
) -> Outcome:
    """``target``: a typed Unique ID sets the pair's driving-slack target in BOTH documents — each
    side derived from its own file, a side whose file lacks it holding the refusal's kind.
    **Only ``action=clear`` clears it** (stage C; attack SKC3-04) — wherever a document holds
    the state, a mixed or a restored pair's too (G39 as amended), whatever else the body says.
    Without it a ``target`` that is absent or empty is refused by name: "set" and "clear" once
    posted the same bytes, parted by the browser's ``required`` alone. Setting one needs a
    schedule held in both slots."""
    if page != "compare":
        return _warn(st, page, _COMPARE_ONLY)
    typed = (params.get("target") or "").strip()
    prior, current = st.onepager_prior, st.onepager_current
    if (params.get("action") or "apply").strip().lower() == "clear":
        pair = lodestar_schedule.retarget(prior, current, None)
        cleared = "Driving-slack target cleared"
        return _commit_pair(st, history, page, before, pair, cleared, f"{cleared}.")
    if not typed:
        return _warn(st, page, _TYPE_A_UID)
    if _UNIQUE_ID.fullmatch(typed) is None:
        return _warn(st, page, _NOT_A_UID)
    why = _pair_refusal(prior, current, "A driving-slack target needs", held=True)
    if why:
        return _warn(st, page, why)
    target = int(typed)
    try:
        pair = lodestar_schedule.retarget(prior, current, target)
    except lodestar_schedule.Refused as refused:  # the derivation's own guard, behind the above
        return _warn(st, page, str(refused))
    label = f"Driving-slack target: Unique ID {target}"
    # SET whatever the files hold (G13), and the toast says why a side shows nothing: each
    # refusing side's sentence — its kind, the target's Unique ID and the slot, never a name
    reasons = [
        lodestar_schedule.refusal_sentence(doc.slack.refusal, target, side)
        for side, doc in zip(("PRIOR", "CURRENT"), pair, strict=True)
        if doc is not None and doc.slack is not None and doc.slack.refusal
    ]
    toast = " ".join([f"Driving-slack target set: Unique ID {target}.", *reasons])
    out = _commit_pair(st, history, page, before, pair, label, toast)
    if out.label is not None and len(reasons) == 2:
        return Outcome(out.label, out.toast, "warn")
    return out


def _slack(
    st: OnePagerSession,
    history: History,
    page: str,
    params: Mapping[str, str],
    before: tuple[object, ...],
) -> Outcome:
    """``slack``: the switches "show driving slack" (``show``) and "show the change from PRIOR"
    (``change``), each ``on`` or ``off`` and each set alone (absent keeps it), as identical copies
    in both documents — with or without a target, a restored pair's too. They change the painting
    only: no value is derived, added or dropped (G38). Turning one ON needs a schedule document
    in both slots; turning one OFF is ALWAYS accepted wherever a document holds the state — a
    schedule beside an Excel list or an empty slot too (stage C; G39's amendment: a state no
    control could empty). A body that turns one on and the other off in such a pair is refused
    whole."""
    if page != "compare":
        return _warn(st, page, _COMPARE_ONLY)
    wanted: dict[str, bool] = {}
    for name in ("show", "change"):
        typed = (params.get(name) or "").strip().lower()
        if typed and typed not in _SWITCH_WORDS:
            return _warn(st, page, _SWITCH_WORD)
        if typed:
            wanted[name] = _SWITCH_WORDS[typed]
    if not wanted:
        return _warn(st, page, _SWITCH_NONE)
    prior, current = st.onepager_prior, st.onepager_current
    why = _pair_refusal(prior, current, "The driving-slack switches need", held=False)
    if why and any(wanted.values()):
        return _warn(st, page, why)
    if wanted.get("change") and _two_day_lengths(prior, current):
        # the change is a subtraction, and two day lengths are never subtracted (G35): ON is
        # refused by name — the whole body, "show" with it — and OFF stays always accepted
        return _warn(st, page, _DAY_LENGTHS)
    pair = lodestar_schedule.switch(
        prior, current, show=wanted.get("show"), change=wanted.get("change")
    )
    was, now = _switches(prior, current), _switches(*pair)
    said = [
        f"{what} {'shown' if on else 'hidden'}"
        for what, on, before_on in zip(
            ("driving slack", "change from PRIOR"), now, was, strict=True
        )
        if on != before_on
    ]
    label = "; ".join(said)
    label = label[:1].upper() + label[1:]
    return _commit_pair(st, history, page, before, pair, label, f"{label}.")


def _two_day_lengths(prior: OnePagerDoc | None, current: OnePagerDoc | None) -> bool:
    """Whether both documents hold a target and their files count a working day differently —
    where "show the change from PRIOR" cannot be turned on (A4 (i))."""
    if prior is None or current is None or prior.slack is None or current.slack is None:
        return False
    if prior.slack.target is None or current.slack.target is None:
        return False
    return not same_slack_day(prior.slack, current.slack)


def _switches(*docs: OnePagerDoc | None) -> tuple[bool, bool]:
    """The pair's two switches as its documents hold them (identical copies: the first one's)."""
    for doc in docs:
        if doc is not None and doc.slack is not None:
            return doc.slack.show_slack, doc.slack.show_change
    return False, False


def st_unclassified(st: object) -> bool:
    """The session's marking choice (LODESTAR's own attribute, not part of the shared protocol)."""
    return bool(getattr(st, "unclassified", False))


def set_unclassified(st: object, value: bool) -> None:
    st.unclassified = value  # type: ignore[attr-defined]


# ── a swimlane's two colours, each its own action (LODESTAR 2.8, item 11; 2.8.1, R-A192-14) ─────

#: What the two say — default words, the operator's to change: ``{what}`` is the name the menu, the
#: pane, the palette and the log all give it.
_COLOURS_WHAT = "Bar and milestone colours"
_GROUNDS_WHAT = "Swimlane background colours"
_LANES_ACTION = "Say whether to apply the {what} or go back to the defaults. Nothing changed."
_LANES_TOAST = "{what} applied — on both pages, and in every PowerPoint and PDF."
_COLOURS_NONE = "Choose a colour for a swimlane's bars and milestones. Nothing changed."
_GROUNDS_NONE = "Choose a background colour for a swimlane. Nothing changed."
_COLOURS_DEFAULT_TOAST = (
    "Every swimlane's bars and milestones are back to their default colour, on both pages."
)
_GROUNDS_DEFAULT_TOAST = (
    "Every swimlane's background is back to the light tint of its bar colour, on both pages."
)


def _lane_picks(
    st: OnePagerSession,
    page: str,
    params: Mapping[str, str],
    field: str,
    names: Sequence[str],
    what: str,
) -> tuple[list[tuple[str, str | None]], str]:
    """The choices a form of one of the two sent, judged: ``lane1`` / ``{field}1``, ``lane2`` … —
    a swimlane of THIS page by name and one of ``names``, ``""`` (no choice) or None (not sent) —
    as ``(lane key, name)`` pairs; or, beside them, the sentence that refuses the lot by name: a
    swimlane this page does not draw, or a name that is not one of ``names``."""
    docs = (st.onepager_prior, st.onepager_current) if page == "compare" else (timeline_doc(st),)
    lanes = page_lanes(docs, st.onepager_risks)
    picks: list[tuple[str, str | None]] = []
    for n in range(1, MAX_COLOURS + 1):
        lane = params.get(f"lane{n}")
        if lane is None:
            break
        sent = params.get(f"{field}{n}")
        name = None if sent is None else sent.strip()
        if colour_key(lane) not in lanes:
            return [], f"The swimlane “{lane[:60]}” is not on this slide. Nothing changed."
        if name and name not in names:
            said = f"“{name[:20]}” is not one of the {what}: {', '.join(names)}. Nothing changed."
            return [], said
        picks.append((colour_key(lane), name))
    return picks, ""


def _colours(
    st: OnePagerSession,
    history: History,
    page: str,
    params: Mapping[str, str],
    before: tuple[object, ...],
) -> Outcome:
    """``colours``: the colour of each swimlane's bars and milestones (LODESTAR 2.8, item 11), ONE
    setting for both pages. ``action=default`` clears every choice of it — and no background.
    ``action=apply`` (the default) takes ``lane1`` / ``colour1``, ``lane2`` … — a swimlane of THIS
    page by name, and one of the ten colour names or ``""`` (or none sent): no choice, the colour
    its place gives it. Everything is judged before any is taken (:func:`_lane_picks`). A choice is
    keyed by the lane's name (:func:`~.reports.onepager.colour_key`), so it follows the swimlane
    through a re-map and onto the other page. One step of the log; a no-op is none."""
    verb = (params.get("action") or "apply").strip().lower()
    if verb == "default":
        st.onepager_lane_colours = ()
        label = f"{_COLOURS_WHAT} back to default"
        return _logged(history, label, before, st, toast=_COLOURS_DEFAULT_TOAST)
    what = _COLOURS_WHAT[0].lower() + _COLOURS_WHAT[1:]
    if verb != "apply":
        return _warn(st, page, _LANES_ACTION.format(what=what))
    picks, refused = _lane_picks(st, page, params, "colour", LANE_COLOUR_NAMES, what)
    if refused or not picks:
        return _warn(st, page, refused or _COLOURS_NONE)
    chosen = dict(st.onepager_lane_colours)
    for key, colour in picks:
        if colour:
            chosen[key] = LANE_COLOUR_NAMES.index(colour)
        else:
            chosen.pop(key, None)
    st.onepager_lane_colours = tuple(sorted(chosen.items()))
    toast = _LANES_TOAST.format(what=_COLOURS_WHAT)
    return _logged(history, f"{_COLOURS_WHAT} changed", before, st, toast=toast)


def _grounds(
    st: OnePagerSession,
    history: History,
    page: str,
    params: Mapping[str, str],
    before: tuple[object, ...],
) -> Outcome:
    """``grounds``: the colour BEHIND each swimlane (LODESTAR 2.8.1), ONE setting for both pages,
    as :func:`_colours` in every rule: ``lane1`` / ``ground1``, ``lane2`` … — ``White`` or
    ``Grey``, or ``""``: no choice, the light tint of its bar colour; a ``ground`` not sent leaves
    that swimlane as it is. ``action=default`` clears every background — and no bar's colour."""
    verb = (params.get("action") or "apply").strip().lower()
    if verb == "default":
        st.onepager_lane_grounds = ()
        label = f"{_GROUNDS_WHAT} back to default"
        return _logged(history, label, before, st, toast=_GROUNDS_DEFAULT_TOAST)
    what = _GROUNDS_WHAT[0].lower() + _GROUNDS_WHAT[1:]
    if verb != "apply":
        return _warn(st, page, _LANES_ACTION.format(what=what))
    picks, refused = _lane_picks(st, page, params, "ground", LANE_GROUND_NAMES, what)
    if refused or not picks:
        return _warn(st, page, refused or _GROUNDS_NONE)
    chosen = dict(st.onepager_lane_grounds)
    for key, ground in picks:
        if ground:
            chosen[key] = ground
        elif ground is not None:
            chosen.pop(key, None)
    st.onepager_lane_grounds = tuple(sorted(chosen.items()))
    toast = _LANES_TOAST.format(what=_GROUNDS_WHAT)
    return _logged(history, f"{_GROUNDS_WHAT} changed", before, st, toast=toast)


# ── "Pushed by / Why" on the slide (LODESTAR 2.8.1 — Compare only) ────────────────────────────

#: Every sentence of it — default words, the operator's to change.
_PUSH_COMPARE = (
    "“Pushed by / Why” is on the Compare page only — a Timeline has no slipped task. "
    "Nothing changed."
)
_PUSH_WORD = "Say whether to show “Pushed by / Why”: on or off. Nothing changed."


def _push(
    st: OnePagerSession,
    history: History,
    page: str,
    params: Mapping[str, str],
    before: tuple[object, ...],
) -> Outcome:
    """``push``: Compare's "Pushed by / Why" switch — ``push`` ``on`` / ``off``: whether each
    slipped task's line in the CHANGE SUMMARY says what pushed it, on the slide, the PowerPoint
    and the PDF. One step of the log; a no-op is none. Switched on where nothing can be traced,
    the toast says what it needs (:func:`~.onepager_compare.push_needs`)."""
    if page != "compare":
        return _warn(st, page, _PUSH_COMPARE)
    want = (params.get("push") or "").strip().lower()
    if want not in ("on", "off"):
        return _warn(st, page, _PUSH_WORD)
    st.onepager_compare_push = want == "on"
    word = "shown" if want == "on" else "hidden"
    needs = push_needs(st) if want == "on" else ""
    toast = (
        f"“Pushed by / Why” is on. {needs}"
        if needs
        else f"“Pushed by / Why” is {word} in the CHANGE SUMMARY on the slide, the PowerPoint and "
        "the PDF. The DATA table and Excel give it either way."
    )
    return _logged(history, f"Pushed by / Why {word}", before, st, toast=toast)


# ── the rows of a slide's timeline (LODESTAR 2.10 — each slide its own) ────────────────────────

#: Every sentence of it — default words, the operator's to change.
_SCALE_VERB = (
    "Say whether to apply the timescale or go back to the usual timeline. Nothing changed."
)
_SCALE_NONE = "Choose what a row of the timeline shows, or how its years run. Nothing changed."
_SCALE_ROW = "“{sent}” is not one of the timeline's rows. Nothing changed."
_SCALE_YEARS = "Say how the years run: calendar or fiscal. Nothing changed."
_SCALE_USUAL_TOAST = "The {slide} slide is back to the usual timeline: years over months."
_SCALE_TOAST = "Timescale of the {slide} slide: {rows}."
_SCALE_RUN_TOAST = " Years run {run}."
_SCALE_LEFT_TOAST = " {rows} are not shown. The Timescale box says why."
_SCALE_NONE_TOAST = (
    "{rows} are not shown, so the {slide} slide has the usual timeline. The Timescale box says why."
)


def _scale_warn(st: OnePagerSession, page: str, params: Mapping[str, str], msg: str) -> Outcome:
    """A refusal of the box: on the page's banner, and kept with what was chosen, for the box to
    say the one and go on showing the other."""
    rows = [params.get(f"row{n}") for n in range(1, MOST_ROWS + 1)]
    words = [None if word is None else word.strip() for word in rows]
    run = (params.get("years") or "").strip()
    st.onepager_timescale_refused = RefusedChoice(
        page,
        msg,
        tuple(word if word == "" or (word and read_row(word)) else None for word in words),
        run if run in YEARS_RUN else None,
    )
    return _warn(st, page, msg)


def _scale_toast(
    st: OnePagerSession, page: str, chosen: Timescale, dates: tuple[dt.date, dt.date] | None
) -> str:
    """What the slide shows now that ``chosen`` is held (R-A195-33): the rows DRAWN, and by name
    the ones that are not. With no slide drawn, or its ``dates`` not given: the rows chosen."""
    deck = None
    if dates is not None:
        deck = (onepager_compare_deck if page == "compare" else onepager_deck)(st, *dates)
    units = [unit for unit, _form in chosen.rows]
    drawn = units if deck is None else [tier.unit for tier in deck.pages[0].tiers or ()]
    slide = page.capitalize()
    left = _lowered([unit for unit in units if unit not in drawn], " and ")
    left = left[:1].upper() + left[1:]
    if not drawn:  # said as the box says it: the usual timeline has months too
        return _SCALE_NONE_TOAST.format(slide=slide, rows=left)
    toast = _SCALE_TOAST.format(slide=slide, rows=_lowered(drawn, ", "))
    if {"years", "halves", "quarters"} & set(drawn):  # the only units the choice changes
        toast += _SCALE_RUN_TOAST.format(run=YEARS_RUN[chosen.years].split(" (")[0])
    return toast + (_SCALE_LEFT_TOAST.format(rows=left) if left else "")


def _lowered(units: Sequence[str], last: str) -> str:
    """``units`` by the names people read: ``weeks, days``, or with ``last`` before the last."""
    names = [UNITS[unit][0].lower() for unit in units]
    return last.join(filter(None, (", ".join(names[:-1]), *names[-1:])))


def _timescale(
    st: OnePagerSession,
    history: History,
    page: str,
    params: Mapping[str, str],
    before: tuple[object, ...],
    dates: tuple[dt.date, dt.date] | None,
) -> Outcome:
    """``timescale``: the rows of THIS page's timeline (LODESTAR 2.10), each slide its own, as its
    date window is. ``action=default`` goes back to the usual one. ``action=apply`` (the default)
    takes ``row1``, ``row2``, ``row3`` — ``unit:form`` (:data:`~.reports.onepager_tiers.UNITS`) or
    ``""``, not shown — and ``years``, ``calendar`` or ``fiscal``; one not sent keeps what is
    held. The longest unit goes on top, whatever row it was picked for. Judged whole before any of
    it is taken: a word that is none of them, one unit twice or no row at all is refused by name.
    One step of the log; a no-op is none, and the usual rows ARE the usual timeline. The toast
    names the rows the slide draws (:func:`_scale_toast`)."""
    compare = page == "compare"
    verb = (params.get("action") or "apply").strip().lower()
    slide = page.capitalize()
    now = (st.onepager_compare_timescale if compare else st.onepager_timescale) or USUAL
    if verb == "default":
        label, toast = "Timescale back to usual", _SCALE_USUAL_TOAST.format(slide=slide)
        return _scaled(st, history, page, None, before, label, toast)
    if verb != "apply":
        return _scale_warn(st, page, params, _SCALE_VERB)
    held = [*(row_word(row) for row in now.rows), "", ""]
    sent = [params.get(f"row{n}") for n in range(1, MOST_ROWS + 1)]
    run = params.get("years")
    if run is None and all(word is None for word in sent):
        return _scale_warn(st, page, params, _SCALE_NONE)
    rows = []
    for word, was in zip(sent, held, strict=False):
        text = was if word is None else word.strip()
        row = read_row(text)
        if text and row is None:
            return _scale_warn(st, page, params, _SCALE_ROW.format(sent=text[:20]))
        if row is not None:
            rows.append(row)
    run = now.years if run is None else run.strip()
    if run not in YEARS_RUN:
        return _scale_warn(st, page, params, _SCALE_YEARS)
    try:
        chosen = choose(rows, run == "fiscal")
    except ValueError as exc:
        return _scale_warn(st, page, params, f"{exc}. Nothing changed.")
    label = "Timescale changed"
    toast = _SCALE_USUAL_TOAST.format(slide=slide)
    return _scaled(st, history, page, chosen, before, label, toast, dates)


def _scaled(
    st: OnePagerSession,
    history: History,
    page: str,
    chosen: Timescale | None,
    before: tuple[object, ...],
    label: str,
    toast: str,
    dates: tuple[dt.date, dt.date] | None = None,
) -> Outcome:
    """``chosen`` held, as one step; ``toast`` is what is said of the usual timeline."""
    if page == "compare":
        st.onepager_compare_timescale = chosen
    else:
        st.onepager_timescale = chosen
    if chosen is not None:
        toast = _scale_toast(st, page, chosen, dates)
    return _logged(history, label, before, st, toast=toast)


# ── the % complete (LODESTAR 2.10 — each slide its own) ───────────────────────────────────────

#: Every sentence of it — default words, the operator's to change.
_PERCENT_WORD = "Say whether to show the % complete: on or off. Nothing changed."
_PERCENT_TOAST = {
    "on": "The {slide} slide shows the % complete: the number after a bar's name, and the shading.",
    # short, for it stands for four seconds: what the slide shows by itself is not said (R-A195-35)
    "off": "The % complete is off the {slide} slide. An exported file still holds the numbers, so "
    "that LODESTAR can show them again.",
}


def _percent(
    st: OnePagerSession,
    history: History,
    page: str,
    params: Mapping[str, str],
    before: tuple[object, ...],
) -> Outcome:
    """``percent``: whether THIS page's slide shows its schedule's % complete (R-A195-19) —
    ``percent`` ``on`` / ``off``: the number after a bar's name, its finished part and their two
    legend entries, together. One step of the log; a no-op is none. That a file still holds what is
    hidden goes on the page's banner too: with scripting off there is no toast (R-A195-35)."""
    want = (params.get("percent") or "").strip().lower()
    if want not in _PERCENT_TOAST:
        return _warn(st, page, _PERCENT_WORD)
    if page == "compare":
        st.onepager_compare_percent = want == "on"
    else:
        st.onepager_percent = want == "on"
    label = f"% complete {'shown' if want == 'on' else 'hidden'}"
    toast = _PERCENT_TOAST[want].format(slide=page.capitalize())
    out = _logged(history, label, before, st, toast=toast)
    if out.label and want == "off" and page == "compare":
        st.onepager_compare_msg, st.onepager_compare_is_error = toast, False
    elif out.label and want == "off":
        st.onepager_msg, st.onepager_is_error = toast, False
    return out


# ── items added by hand (LODESTAR 2.8, item 8 — the Timeline only) ─────────────────────────────

#: What the manual action says — default words, the operator's to change. Every refusal ends
#: "Nothing changed."; none echoes more of what was typed than the 60 characters a name shows.
_HAND_COMPARE = (
    "Items are added by hand on the Timeline only — a Compare slide compares two files. "
    "Nothing changed."
)
_HAND_VERB = (
    "Say whether to add, remove or clear items added by hand, or switch their mark. "
    "Nothing changed."
)
_HAND_FULL = f"A Timeline holds at most {MAX_HAND} items added by hand. Nothing changed."
_HAND_NAME = "Name the item. Nothing changed."
_HAND_LONG = f"An item's name is at most {HAND_NAME_MAX} characters. Nothing changed."
_HAND_KIND = "Say whether the item is a task or a milestone. Nothing changed."
_HAND_LANE = "Choose a swimlane, or name a new one. Nothing changed."
_HAND_LANE_LONG = f"A swimlane's name is at most {HAND_NAME_MAX} characters. Nothing changed."


def _not_xml(text: str, whose: str) -> str | None:
    """The refusal of ``text`` (a name ``whose`` says) when it holds a character XML 1.0 cannot
    carry — the FIRST such, by its code point — else ``None``."""
    bad = NOT_XML_CHAR.search(text)
    if bad is None:
        return None
    return (
        f"{whose} name holds a character no export can carry (U+{ord(bad.group()):04X}). "
        "Nothing changed."
    )


_HAND_NO_START = "Give the start date. Nothing changed."
_HAND_NO_FINISH = (
    "Give the finish date — a task runs from its start to its finish. Nothing changed."
)
_HAND_ONE_DAY = "A milestone falls on one date: give the start date only. Nothing changed."
_HAND_BACKWARDS = "The finish date is before the start date. Nothing changed."
_HAND_UNDRAWN = f"Not added: {OUTSIDE_DRAWN}. Nothing changed."
_HAND_GONE = "That item added by hand is not on the Timeline. Nothing changed."
_HAND_NONE = "There is no item added by hand. Nothing changed."
_HAND_MARK = "Say whether to show the added-by-hand mark: on or off. Nothing changed."
_HAND_ADDED = (
    "Added by hand — drawn on the Timeline with a dashed outline while the mark is on, and "
    "always marked as added by hand in the export's record, the DATA table and Excel."
)


def _manual(
    st: OnePagerSession,
    history: History,
    page: str,
    params: Mapping[str, str],
    before: tuple[object, ...],
) -> Outcome:
    """``manual``: the items ADDED BY HAND on the Timeline (LODESTAR 2.8, item 8). ``action=add``
    (the default) takes ``name`` (at most :data:`~.onepager.HAND_NAME_MAX` characters, stripped,
    never empty), ``kind`` (``task`` or ``milestone``), ``start`` and — for a task — ``finish``,
    each read by the data date's own reader (:func:`~.onepager.parse_date`), and the swimlane:
    ``newlane`` (a new one, at most :data:`~.onepager.HAND_NAME_MAX` characters, drawn last) or
    ``lane`` (one the Timeline draws, by name) — a name or a new swimlane's name holding a
    character XML 1.0 cannot carry is refused by name (:data:`NOT_XML_CHAR`; V-A190-6). At most
    :data:`~.onepager.MAX_HAND`. The item is
    keyed ``m{n}`` (one more than the highest held), no Unique ID, ``Added by hand`` its file.
    ``action=remove`` takes ``key`` and drops that item AND every logic link naming it (it never
    comes back under that key); ``action=clear`` drops every one and their links; ``action=mark``
    takes ``mark`` ``on`` / ``off``. Every refusal names why and ends "Nothing changed."; one
    step of the log each; a no-op is none. Held apart from the list (``onepager_manual``), so no
    re-derivation of the list loses them."""
    if page == "compare":
        return _warn(st, page, _HAND_COMPARE)
    get = params.get
    verb = (get("action") or "add").strip().lower()
    hand = tuple(st.onepager_manual)
    if verb == "mark":
        want = (get("mark") or "").strip().lower()
        if want not in ("on", "off"):
            return _warn(st, page, _HAND_MARK)
        st.onepager_manual_mark = want == "on"
        word = "shown" if want == "on" else "hidden"
        toast = (
            f"The added-by-hand mark is {word} on the slide, the PowerPoint and the PDF. The "
            "export's record, the DATA table and Excel mark the items whatever it says."
        )
        return _logged(history, f"Added-by-hand mark {word}", before, st, toast=toast)
    if verb == "clear":
        if not hand:
            return _warn(st, page, _HAND_NONE)
        _drop_hand_items(st, {it.key for it in hand})
        return _logged(history, "Items added by hand cleared", before, st)
    if verb == "remove":
        key = (get("key") or "").strip()
        if key not in {it.key for it in hand}:
            return _warn(st, page, _HAND_GONE)
        _drop_hand_items(st, {key})
        return _logged(history, "Item added by hand removed", before, st)
    if verb != "add":
        return _warn(st, page, _HAND_VERB)
    if len(hand) >= MAX_HAND:
        return _warn(st, page, _HAND_FULL)
    name = (get("name") or "").strip()
    if not name:
        return _warn(st, page, _HAND_NAME)
    if len(name) > HAND_NAME_MAX:
        return _warn(st, page, _HAND_LONG)
    if (said := _not_xml(name, "An item's")) is not None:
        return _warn(st, page, said)
    kind = (get("kind") or "").strip().lower()
    if kind not in ("task", "milestone"):
        return _warn(st, page, _HAND_KIND)
    start_text, finish_text = (get("start") or "").strip(), (get("finish") or "").strip()
    if not start_text:
        return _warn(st, page, _HAND_NO_START)
    if kind == "task" and not finish_text:
        return _warn(st, page, _HAND_NO_FINISH)
    if (
        kind == "milestone"
        and finish_text
        and parse_date(finish_text[:40]) != parse_date(start_text[:40])
    ):
        return _warn(st, page, _HAND_ONE_DAY)
    first = parse_date(start_text[:40])
    if first is None:
        return _warn(st, page, f"Start date “{start_text[:40]}” not read. Nothing changed.")
    start = first[0]
    finish = start
    if kind == "task":
        last = parse_date(finish_text[:40])
        if last is None:
            return _warn(st, page, f"Finish date “{finish_text[:40]}” not read. Nothing changed.")
        finish = last[1]
    if not can_draw(start, finish):
        return _warn(st, page, _HAND_UNDRAWN)
    if finish < start:
        return _warn(st, page, _HAND_BACKWARDS)
    new_lane = (get("newlane") or "").strip()
    if new_lane:
        if len(new_lane) > HAND_NAME_MAX:
            return _warn(st, page, _HAND_LANE_LONG)
        if (said := _not_xml(new_lane, "A swimlane's")) is not None:
            return _warn(st, page, said)
        lane = new_lane
    else:
        chosen = (get("lane") or "").strip()
        drawn = page_lanes((timeline_doc(st),), st.onepager_risks)
        if not chosen:
            return _warn(st, page, _HAND_LANE)
        if colour_key(chosen) not in drawn:
            return _warn(
                st, page, f"The swimlane “{chosen[:60]}” is not on this slide. Nothing changed."
            )
        lane = drawn[colour_key(chosen)]  # its FIRST spelling: the band it joins
    n = 1 + max((int(it.key[1:]) for it in hand if HAND_KEY_RE.fullmatch(it.key)), default=0)
    item = hand_item(hand_key(n), lane, name, kind, start, finish)
    st.onepager_manual = (*hand, item)
    return _logged(history, "Item added by hand", before, st, toast=_HAND_ADDED)


def _drop_hand_items(st: OnePagerSession, keys: set[str]) -> None:
    """The hand items keyed ``keys`` go, and every logic link that names one of them: a removed
    hand item never comes back under its key, so a link left behind could only ever attach to a
    later item that took the key."""
    st.onepager_manual = tuple(it for it in st.onepager_manual if it.key not in keys)
    st.onepager_links = tuple(
        ln for ln in st.onepager_links if ln.pred not in keys and ln.succ not in keys
    )


def _tell(st: OnePagerSession, page: str, msg: str) -> None:
    """A refusal on the page's own banner — what a page view with scripting off shows."""
    if page == "compare":
        st.onepager_compare_msg, st.onepager_compare_is_error = msg, True
    else:
        st.onepager_msg, st.onepager_is_error = msg, True


def _logged(
    history: History, label: str, before: tuple[object, ...], st: object, toast: str | None = None
) -> Outcome:
    """Log ``label`` when the action changed something; a no-op is not a step."""
    if history.record(label, before, st):
        return Outcome(label, toast or "", "info" if toast else "pass")
    return Outcome(None)


def _loaded(st: OnePagerSession, page: str, label: str) -> Outcome:
    """A list landed: its summary sentence is the toast — a warning when rows were skipped."""
    msg, error = _message(st, page)
    return Outcome(label, msg or "", "warn" if error else "pass")


def _links(
    st: OnePagerSession,
    history: History,
    page: str,
    before: tuple[object, ...],
    params: Mapping[str, str],
) -> Outcome:
    compare = page == "compare"
    get = params.get
    verb = (get("action") or "add").strip().lower()
    pred, succ = (get("pred") or "").strip(), (get("succ") or "").strip()
    kind = (get("kind") or "FS").strip().upper()[:4]
    had = st.onepager_compare_links if compare else st.onepager_links
    actions.edit_links(st, "compare" if compare else "onepager", verb, pred, succ, kind)
    now = st.onepager_compare_links if compare else st.onepager_links
    if now == had and verb != "clear":
        return _refused(st, page, links=True)
    if verb == "add":
        new = now[-1]
        what = f"{item_name(new.pred_label)} → {item_name(new.succ_label)} ({new.kind})"
        history.record(f"Add link {what}", before, st)
        return Outcome(f"Add link {what}", f"Link added: {what}", "pass")
    if verb == "remove":
        gone = next(ln for ln in had if ln not in now)
        what = f"{item_name(gone.pred_label)} → {item_name(gone.succ_label)} ({gone.kind})"
        history.record(f"Remove link {what}", before, st)
        return Outcome(f"Remove link {what}", f"Link removed: {what}", "info")
    if verb == "clear" and had:
        history.record("Remove all links", before, st)
        return Outcome("Remove all links", f"All {len(had)} logic link(s) removed.", "info")
    return Outcome(None)


def example_session(st: OnePagerSession, page: str, *, max_bytes: int) -> None:
    """Put the example list (Timeline) or pair (Compare) on ``st`` — for a PREVIEW copy (the
    Show-me demos on an empty studio), never the session itself: no log."""
    if page == "compare":
        actions.load_compare(
            st, "prior", EXAMPLE_PRIOR, _workbook(EXAMPLE_PRIOR_ROWS), max_bytes=max_bytes
        )
        actions.load_compare(
            st, "current", EXAMPLE_CURRENT, _workbook(TEMPLATE_ROWS), max_bytes=max_bytes
        )
    else:
        actions.load_list(st, EXAMPLE_LIST, _workbook(TEMPLATE_ROWS), max_bytes=max_bytes)


def today_or(value: str, fallback: dt.date) -> dt.date:
    """A preview's data date: the ISO date given, else ``fallback`` (never an error — a preview
    of an unreadable date is the slide as it is)."""
    try:
        return dt.date.fromisoformat(value.strip()[:10])
    except ValueError:
        return fallback
