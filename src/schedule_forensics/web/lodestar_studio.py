"""LODESTAR 2.0's studio — the page the two One-Pager pages live in (ADR-0543, the "Console"
design handoff, proposal 1e).

One renderer, two ways in. The studio is server-rendered HTML whose two working regions — the
MAIN column (the HUD, the data-date scrubber, the banner, the slide's instrument panel, the DATA
drawer, the notices) and the right RAIL (the session log, the list, shape the slide, logic links,
exports, Show me) — are written here. With scripting off they are the page: every control is a
plain form posting to a v1 route, which redirects back. With scripting on,
``static/lodestar_studio.js`` posts the same changes to ``/api/…`` and swaps in the two regions
this module renders for the answer (:func:`studio_state`) — so a sentence, a control or a notice
exists ONCE, in Python, never again in the browser.

Everything a sentence says about an EXCEL LIST comes from the SAME shared pieces Polaris² renders
its One-Pager pages from (:mod:`schedule_forensics.web.onepager` /
:mod:`~schedule_forensics.web.onepager_compare` / :mod:`~schedule_forensics.reports`): the
takeaway, the provenance chip, every notice, the column help, the matching rules and the
explainer. LODESTAR also takes a SCHEDULE — a native ``.mpp`` or its MS Project XML — which
Polaris²'s pages do not, so two things are LODESTAR's own (LODESTAR 2.5; CONTRACT G30, G32): its
INVITATIONS, each Polaris²'s sentence plus what a schedule adds (:data:`TIMELINE_EMPTY`,
:data:`COMPARE_EMPTY_HEAD`, :data:`COMPARE_EMPTY_SUB`, :data:`SCHEDULE_HELP`, the tour's first
step), and what it says ABOUT a schedule, in a schedule's words — through the one helper
(:func:`~schedule_forensics.reports.onepager.words`) and
:mod:`~schedule_forensics.web.lodestar_schedule`. The slide's geometry is the server's layout,
handed to the browser as data (``layout``) for ``static/lodestar_slide.js`` to paint.

Std-lib only (``htmlkit`` and the One-Pager page modules are), so ``LODESTAR.pyz`` carries it.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import html
import re
from collections.abc import Callable, Collection, Iterable, Sequence
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any

from schedule_forensics.lodestar import mpp_bridge
from schedule_forensics.reports.onepager import (
    CONTINUED,
    EXCEL_WORDS,
    FROM_SCHEDULE,
    HAND_NAME_MAX,
    LANE_COLORS,
    LANE_COLOUR_NAMES,
    LANE_GROUND_NAMES,
    Deck,
    Layout,
    OnePagerDoc,
    OnePagerItem,
    Words,
    colour_key,
    deck_lanes,
    deck_link_notes,
    deck_links,
    deck_notes,
    item_done,
    item_when,
    layout_json,
    mdy,
    nothing_drawn,
    words,
)
from schedule_forensics.reports.onepager_compare import (
    PUSH_HEADERS,
    SCHEDULE_HEADERS,
    SLACK_HEADERS,
    SLIPPED,
    CompareDoc,
    CompareLayout,
    CompareRow,
    PlacedCompare,
    change_log,
    change_log_scope,
    compare_layout_json,
    extras_headers,
    has_slack,
    push_cells,
    same_slack_day,
    slack_day_note,
    split_problems,
    traces_pushes,
)
from schedule_forensics.reports.onepager_links import LINK_NAMES, LINK_TYPES, MAX_LINKS, Link
from schedule_forensics.reports.onepager_risks import PROB_NAMES, RiskDoc
from schedule_forensics.reports.onepager_tiers import (
    FISCAL_NAMED,
    USUAL,
    YEARS_RUN,
    row_offers,
    row_word,
    timescale_notes,
)
from schedule_forensics.reports.schedule_push import NOT_HELD, NOT_SCHEDULES
from schedule_forensics.reports.schedule_read import MAX_EXTRAS, MAX_SCHEDULE_BYTES, FieldMapping
from schedule_forensics.reports.schedule_slack import (
    MINUS,
    format_days,
    format_signed_days,
    note_sentence,
)
from schedule_forensics.web.htmlkit import _e
from schedule_forensics.web.lodestar_actions import item_name
from schedule_forensics.web.lodestar_history import History
from schedule_forensics.web.lodestar_icons import icon
from schedule_forensics.web.lodestar_schedule import (
    DERIVED,
    LEFT_OUT_CAP,
    MAX_PARTS,
    NO_STATUS_DATE,
    NO_STOP,
    NOT_SAID_UNDER,
    STOP_NOT_AFTER,
    UNDONE_AT_START,
    Part,
    card_line,
    chosen_labels,
    compare_waits,
    counts,
    differently_headed,
    extra_offer,
    holds_parts,
    include_offer,
    lane_offer,
    left_out_listed,
    part_key,
    parts_extra_offer,
    parts_offer,
    refusal_sentence,
    reuse_mapping,
    shown_names,
    slack_valued,
    slot_line,
    target_name,
    timeline_parts,
    timeline_waits,
    unread_named,
    unshaded_named,
)
from schedule_forensics.web.lodestar_shell import (
    MARCO,
    NAME,
    VIEWS,
    Program,
    frame,
    json_block,
    marking_info,
    program_of,
)
from schedule_forensics.web.onepager import (
    COLUMNS_HELP,
    EMPTY_HEAD,
    EMPTY_SENTENCES,
    LAYOUT_OPTIONS,
    WINDOW_LEAVES_OFF,
    WINDOW_STILL_HELD,
    linkable_items,
    linkable_lanes,
    linkable_places,
    onepager_deck,
    onepager_title,
    onepager_view,
    option_label,
    risks_view,
)
from schedule_forensics.web.onepager import slide_sentences as timeline_sentences
from schedule_forensics.web.onepager import window_empty_sentences as timeline_window_empty
from schedule_forensics.web.onepager_actions import TYPED_YEAR_FROM
from schedule_forensics.web.onepager_common import (
    COMPARE_EXPLAINER,
    OnePagerSession,
    basis_words,
    compare_source,
    data_date_basis,
    ground_choices,
    hand_mark,
    lane_choices,
    page_status_date,
    percent_on,
    status_words,
    timeline_doc,
    timeline_source,
    uid_card,
)
from schedule_forensics.web.onepager_compare import (
    _RULES,
    DUPLICATES_HEAD,
    EMPTY_SUB,
    MATCHING_HEAD,
    NO_CHANGES,
    REPEATED_IDS_HEAD,
    change_log_doc,
    change_log_rows,
    has_ids,
    linkable_row_lanes,
    linkable_row_places,
    linkable_rows,
    matching_notice,
    onepager_compare_deck,
    onepager_compare_doc,
    onepager_compare_title,
    onepager_compare_view,
    push_needs,
    push_on,
    push_said,
)
from schedule_forensics.web.onepager_compare import empty_head as compare_empty_head
from schedule_forensics.web.onepager_compare import slide_sentences as compare_sentences
from schedule_forensics.web.onepager_compare import (
    window_empty_sentences as compare_window_empty,
)

#: The two pages: ``api name -> (v1 path, tab label, tab icon, panel eyebrow)``.
PAGES: dict[str, tuple[str, str, str, str]] = {
    "timeline": ("/onepager", "Timeline", "rows-3", "ONE-PAGER TIMELINE"),
    "compare": ("/onepager-compare", "Compare", "git-compare-arrows", "ONE-PAGER COMPARE"),
}

#: The design's "Show me" demos, ``(id, label, blurb)`` — run on a PREVIEW, never committed.
DEMOS: tuple[tuple[str, str, str], ...] = (
    ("links", "Draw a logic link", "Watch a predecessor and a successor get picked and linked."),
    ("drag", "Drag to link", "Drag one item onto another — the type you chose is used."),
    ("datadate", "Move the data date", "The red line walks across the slide as the date changes."),
    ("window", "Narrow the date window", "Two dates scope the slide; items left off are named."),
    ("compare", "Compare two lists", "What slipped, what pulled in, what is new and what is gone."),
)

#: The design's link-helper hints, by how far the pick has got.
HINT_NONE = "Click a predecessor on the slide, then a successor — or drag one onto the other."

# ── LODESTAR's own invitations (LODESTAR 2.5, CONTRACT G32) ────────────────────────────────────
# Polaris²'s pages take an Excel list and nothing else, and their sentences keep their bytes.
# LODESTAR also takes a schedule, so each of its invitations is Polaris²'s BASE plus what a
# schedule adds — never a second wording of the base.

#: The Timeline with nothing to draw, ``(takeaway, its line)``: the shared head, then LODESTAR's
#: own invitation; Polaris²'s line, then what a schedule gives in its place.
TIMELINE_EMPTY: tuple[str, str] = (
    f"{EMPTY_HEAD}drop an Excel list, or a .mpp or MS Project XML schedule, to build the "
    "one-pager.",
    f"{EMPTY_SENTENCES[1]} A schedule gives the same from its own fields: you choose the field "
    "that names each task's swimlane and the flag that marks the tasks to draw.",
)
#: Compare with nothing loaded: its takeaway, and its line — Polaris²'s whole, then LODESTAR's.
COMPARE_EMPTY_HEAD = (
    "Drop two One-Pager lists, or two schedules (.mpp or MS Project XML) — a PRIOR and a "
    "CURRENT — to see what moved."
)
COMPARE_EMPTY_SUB = (
    f"{EMPTY_SUB} Two schedules are compared the same way, matched by their tasks' Unique IDs."
)
#: What a schedule gives, beside "What the Excel list holds" (which stays true of an Excel list).
SCHEDULE_HELP = (
    "A native <b>.mpp</b> file or its <b>MS Project XML</b> (.xml), at most "
    f"{MAX_SCHEDULE_BYTES // (1024 * 1024)} MB: the file you drop and, for a .mpp, the MS "
    "Project XML it converts to. You choose its swimlane field from its Text fields (Text1 to "
    "Text30) and the include flag that marks the tasks to draw from its Flag fields (Flag1 to "
    f"Flag20), and you may add up to {MAX_EXTRAS} more fields, which are added as columns to the "
    "Excel export (never to the slide, the PowerPoint or the PDF); the slide draws those tasks with the start and finish dates the schedule stores — a diamond for a "
    "task the file marks as a milestone, a check beside a task at 100 % complete; the part of "
    "a task's bar done through its Stop date is shaded, to whole days (the whole bar once the "
    "task is complete). A summary's bar is shaded to the file's status date, or to the first day "
    "work under it was left undone. A bar in progress, a summary's too, has the "
    "file's own <b>% complete</b> after its name. Both look the same in every swimlane. The two "
    "can differ: the shading ends at a date, and time in which the work stopped counts in it. “Hide % complete” in the Format menu takes "
    "both off the slide. A task is "
    "known by its <b>Unique ID</b>, and Compare matches two schedules by it: a schedule has no "
    "header to set up. With a .mpp in both slots of Compare, set a target task to see each "
    "task's <b>driving slack</b>: how far it can slip before it pushes the target task to the "
    "right. A .mpp needs Java 17 or later and Marco's converter folder (mpxj); an .xml needs "
    "nothing more."
)


def schedule_help(program: Program) -> str:
    """:data:`SCHEDULE_HELP`, naming the converter of the program that serves the page."""
    return SCHEDULE_HELP.replace(MARCO.converter, program.converter)


@dataclass(frozen=True)
class Notice:
    """One caveat the page states — ``status`` is the A1 caveat tone (``fail`` / ``warn`` /
    ``info``), ``title`` its heading, ``text`` a lead sentence and ``items`` its list."""

    key: str
    status: str
    title: str
    text: str = ""
    items: tuple[str, ...] = ()

    def as_json(self) -> dict[str, Any]:
        return {
            "key": self.key,
            "status": self.status,
            "title": self.title,
            "text": self.text,
            "items": list(self.items),
        }


@dataclass
class PageModel:
    """Everything one page shows, computed once from the session — the regions render it and the
    state API serialises it. ``kind`` is ``empty`` (nothing to draw), ``window`` (a date window
    that holds no item), ``unusable`` (a list with no usable row) or ``slide``. ``deck`` — the
    slides the list needs (LODESTAR 2.5, stage P): ``layout`` is its page 1, and nothing is left off
    any of them; ``None`` exactly when ``layout`` is."""

    page: str
    kind: str
    head: str
    sub_html: str
    prov: str = ""
    layout: Layout | CompareLayout | None = None
    notices: list[Notice] = field(default_factory=list)
    hud: list[tuple[str, str, str]] = field(default_factory=list)
    window: tuple[dt.date, dt.date] | None = None
    title: str = ""
    banner: tuple[str, bool] | None = None
    links_msg: tuple[str, bool] | None = None
    #: While a schedule draws nothing: ``(card id, link text)`` of each card the main column
    #: points at — where its fields are chosen (stage C) — in place of the Excel invitations.
    cards: tuple[tuple[str, str], ...] = ()
    deck: Deck | None = None


# ── the two pages' models (the shared sentences, in one place for the studio) ──────────────────


def _consume(
    st: OnePagerSession, page: str
) -> tuple[tuple[str, bool] | None, tuple[str, bool] | None]:
    """The page's one-shot banner and link message — read once, then cleared (as the v1 pages
    do: a message describes the action just taken, never the next page view)."""
    if page == "compare":
        banner = (
            (st.onepager_compare_msg, st.onepager_compare_is_error)
            if st.onepager_compare_msg
            else None
        )
        links = (
            (st.onepager_compare_links_msg, st.onepager_compare_links_is_error)
            if st.onepager_compare_links_msg
            else None
        )
        st.onepager_compare_msg, st.onepager_compare_is_error = None, False
        st.onepager_compare_links_msg, st.onepager_compare_links_is_error = None, False
        return banner, links
    banner = (st.onepager_msg, st.onepager_is_error) if st.onepager_msg else None
    links = (st.onepager_links_msg, st.onepager_links_is_error) if st.onepager_links_msg else None
    st.onepager_msg, st.onepager_is_error = None, False
    st.onepager_links_msg, st.onepager_links_is_error = None, False
    return banner, links


#: What a window leaves off besides the slide, said of SCHEDULES (a schedule is no list: what the
#: window leaves off is its tasks) — beside Polaris²'s ``onepager.WINDOW_LEAVES_OFF``, which an
#: Excel list and a mixed pair keep byte for byte.
_SCHEDULE_LEAVES_OFF = {
    False: WINDOW_LEAVES_OFF[False],
    True: "the compared tasks of ▦ DATA — the change log keeps every one that changed.",
}


def window_head(
    window: tuple[dt.date, dt.date],
    shown: int,
    total: int,
    omitted: int,
    log: bool = False,
    said: Words = EXCEL_WORDS,
) -> str:
    """The date window, stated — how many items it shows, that the ones left off are named, and that
    an exported file still holds them (LAW 1: ``onepager.WINDOW_STILL_HELD``).
    ``log`` (Compare): the DATA drawer's change log is not narrowed by the window, so the
    sentence does not say the items are left off ▦ DATA (``onepager.WINDOW_LEAVES_OFF``).
    ``said``: the words of the document(s) on the page — a schedule's (or a pair of them) speak
    of tasks."""
    leaves = _SCHEDULE_LEAVES_OFF if said.schedule else WINDOW_LEAVES_OFF
    return (
        f"Date window {window[0].isoformat()} to {window[1].isoformat()}: showing {shown} of "
        f"{total} item(s)"
        + (
            f"; {omitted} wholly outside it are left off the slide and {leaves[log]} "
            f"{WINDOW_STILL_HELD}"
            if omitted
            else " — none lies wholly outside it."
        )
    )


def _risk_notices(st: OnePagerSession, window: tuple[dt.date, dt.date] | None) -> list[Notice]:
    """The risk register's own caveats (ADR-0544): the rows it skipped, what it read under an
    assumption, and the risks a date window leaves off the slide — each by row, never silent."""
    register: RiskDoc | None = st.onepager_risks
    if register is None:
        return []
    out: list[Notice] = []
    if register.problems:
        out.append(Notice("risk-skipped", "fail", "Risk rows skipped", items=register.problems))
    if register.notes:
        out.append(
            Notice(
                "risk-read", "info", "Risk register — read with an assumption", items=register.notes
            )
        )
    _kept, omitted = risks_view(st, window)
    if omitted:
        out.append(
            Notice(
                "risk-window",
                "info",
                "Risks outside the date window",
                f"{len(omitted)} risk(s) dated outside the window are left off the slide:",
                tuple(omitted),
            )
        )
    return out


def _risk_hud(
    st: OnePagerSession, window: tuple[dt.date, dt.date] | None
) -> list[tuple[str, str, str]]:
    if st.onepager_risks is None:
        return []
    kept, _omitted = risks_view(st, window)
    return [("RISKS", str(len(kept)), "warn")]


def _drawn(deck: Deck | None) -> set[tuple[str, str, str]]:
    """``(pred, succ, kind)`` of every link the deck DRAWS, on any of its slides — a link whose
    ends sit on two slides is drawn on neither (:func:`~.reports.onepager.deck_links`)."""
    return {(d.pred, d.succ, d.kind) for d in (deck_links(deck) if deck is not None else [])}


def _link_notices(links: Sequence[Link], deck: Deck) -> list[Notice]:
    """The links the deck does not draw: the title counts the links drawn on NO slide, of all of
    them; the items are the deck's link notes, each once — a link across two slides is named at
    both its ends ("is on slide m"). NUMBERS (LEAD-RULINGS-A178 R-29)."""
    notes = deck_link_notes(deck)
    if not notes:
        return []
    drawn = _drawn(deck)
    undrawn = sum((ln.pred, ln.succ, ln.kind) not in drawn for ln in links)
    return [
        Notice(
            "links",
            "warn",
            f"Logic links not drawn — {undrawn} of {len(links)}",
            items=tuple(notes),
        )
    ]


#: The notice of the bars at 0 % whose work records could not be read (LODESTAR 2.9, R-A193-13;
#: default words): they have no shading to lose, but from 2.9 on a solid bar says the file records
#: no stop, which LODESTAR cannot say of these.
STOPS_UNREAD_TITLE = "Work stops that could not be read"
STOPS_UNREAD = "Marco could not read where work stops on this bar."


#: Why a bar in progress has no shading though its work records were read: what the page's sentence
#: says of it (after "it is" / "each is"), and its line in the list. A task with no Stop is debt A
#: (LODESTAR 2.7), one whose Stop is not after its Start verify F6; the three of a summary, 3.1.0.
_UNSHADED: dict[str, tuple[str, str]] = {
    NO_STOP: (
        "in progress and the file records no Stop date for it, so there is no date to shade to.",
        "in progress, the file records no Stop date",
    ),
    STOP_NOT_AFTER: (
        "in progress and the Stop date the file records for it is not after its Start, so there is "
        "nothing to shade.",
        "in progress, the file's Stop date is not after its Start",
    ),
    NO_STATUS_DATE: (
        "a summary task in progress and the file records no status date, so there is no date to "
        "shade to.",
        "summary task in progress, the file records no status date",
    ),
    NOT_SAID_UNDER: (
        "a summary task in progress and the file does not say how far the work under it is done, "
        "so there is no date to shade to.",
        "summary task in progress, the file does not say how far the work under it is done",
    ),
    UNDONE_AT_START: (
        "a summary task in progress and the status date, or work left undone under it, is not "
        "after its Start, so there is nothing to shade.",
        "summary task in progress, the status date or work left undone under it is not after its "
        "Start",
    ),
}


def _bar_keys(deck: Deck) -> set[str]:
    """The keys of the items whose OWN shape stands on the slide. A Compare row whose CURRENT bar
    the date window leaves off stands by its PRIOR outline alone (``x0`` is None): it is no "this
    bar" (V3-5, LODESTAR 2.10.0)."""
    return {
        p.key
        for lay in deck.pages
        for p in lay.items
        if p.kind == "item" and p.key and p.x0 is not None
    }


def _unshaded_notices(st: OnePagerSession, model: PageModel) -> list[Notice]:
    """The bars the slide DRAWS without shading because LODESTAR could not read their work records
    or tell how much of them is done — PAGE ONLY, while the schedule is held
    (``lodestar_schedule.unshaded_named``, built as the left-out list is: its cap, ``_e`` in
    :func:`caveat`); it enters no export, record, workbook or document. A restored list still
    names the bars whose work records could not be read, by the Unique IDs its record carries
    (R-A193-24). Since LODESTAR 2.7 (debt
    A) it also names a bar in progress whose file records no Stop date (``NO_STOP``: never
    shaded, no span derived), with a sentence and a reason of its own (:data:`_UNSHADED`), and
    since 3.1.0 a summary in progress that has no dark part. The schedule is the
    Timeline's, and on Compare the CURRENT one: only the current bar is shaded there (the PRIOR's
    outlines: :func:`_prior_unread_notices`). A task that is not drawn is neither named nor counted. A bar at 0 % whose work records could not be
    read stands in a notice of its own (:data:`STOPS_UNREAD`)."""
    doc = st.onepager_current if model.page == "compare" else st.onepager
    if doc is None or model.deck is None:
        return []
    keys = _bar_keys(model.deck)
    if model.page != "compare" and holds_parts(st):
        # a Timeline of several schedules (item 9): each part's own bars, by its own keys, the
        # file's name before each Unique ID
        parts = timeline_parts(st)
        names = shown_names(part.doc.source for part in parts)
        found = tuple(
            (uid, name, why, f"{shown}: ", str(uid) in _not_started(part.doc))
            for part, shown in zip(parts, names, strict=True)
            for uid, name, why in unshaded_named(
                part.doc,
                (it.key for it in part.doc.items if part_key(part.ordinal, it.key) in keys),
            )
        )
    else:
        idle = _not_started(doc)
        found = tuple(
            (uid, name, why, "", str(uid) in idle) for uid, name, why in unshaded_named(doc, keys)
        )
    # at 0 % only withheld records name a bar; and with the % complete hidden (LODESTAR 2.10) no
    # bar is shaded, so a bar's missing shading is no news — where its work stops still is
    hidden = not percent_on(st, model.page)
    unread = [line[:4] for line in found if line[4] or (hidden and line[2] not in _UNSHADED)]
    named = [] if hidden else [line[:4] for line in found if not line[4]]
    notices = _stops_unread(unread)
    if not named:
        return notices

    def bars(n: int) -> tuple[str, str]:
        return (f"{n:,} bar is", "it") if n == 1 else (f"{n:,} bars are", "them")

    def told(n: int) -> str:  # LODESTAR 2.10: the number after the name needs no Stop date
        whose = "The number after its name is" if n == 1 else "The number after each name is"
        return f"{whose} the file's own % complete."

    said = []
    for why, (sentence, _line) in _UNSHADED.items():
        if count := sum(line[2] == why for line in named):
            head, _them = bars(count)
            each = "it is" if count == 1 else "each is"
            said.append(f"{head} drawn without shading: {each} {sentence} {told(count)}")
    if unreadable := sum(line[2] not in _UNSHADED for line in named):
        head, them = bars(unreadable)
        said.append(
            f"{head} drawn without shading: the file's records of the work on {them} could not "
            "be read."
        )

    def reason(why: str) -> str:
        return _UNSHADED[why][1] if why in _UNSHADED else _not_read(why)

    # in the order of the sentences, the unread last
    rank = {why: at for at, why in enumerate(_UNSHADED)}
    ordered = sorted(named, key=lambda n: rank.get(n[2], len(rank)))
    items = [
        " — ".join([f"{file}Unique ID {uid}", *([name] if name else []), reason(why)])
        for uid, name, why, file in ordered[:LEFT_OUT_CAP]
    ]
    more: dict[str, int] = {}
    for _uid, _name, why, _file in ordered[LEFT_OUT_CAP:]:
        more[reason(why)] = more.get(reason(why), 0) + 1
    if more:
        items.append(f"And more, by reason: {', '.join(f'{n:,} {w}' for w, n in more.items())}.")
    shading = Notice("unshaded", "warn", "Bars drawn without shading", " ".join(said), tuple(items))
    return [shading, *notices]


#: The PRIOR's side of it (default words): a prior outline is drawn whole when nobody could read
#: where its work stopped, and beside a CURRENT bar in pieces it reads as a stop that is new.
PRIOR_UNREAD = (
    "Marco could not read where work stopped on this prior outline, so it is drawn whole. "
    "A stop that looks new beside it may not be."
)


def _prior_unread_notices(st: OnePagerSession, model: PageModel) -> list[Notice]:
    """:data:`PRIOR_UNREAD`: the PRIOR tasks whose work records could not be read and whose OUTLINE
    the Compare slide draws — beside a bar that moved, or a REMOVED task's own; a task that did not
    move has none. By the PRIOR's Unique ID and name, live or restored; capped, and PAGE ONLY, as
    :func:`_unshaded_notices`, which asks the CURRENT side. A comparison pairs a row to the
    PRIOR's by its place in that list, so a CURRENT Excel list with no Unique IDs is asked too."""
    prior = st.onepager_prior
    if model.page != "compare" or model.deck is None or prior is None or not prior.unread:
        return []
    drawn = {
        (p.key, p.uid, p.name, p.prior_start, p.prior_finish)
        for lay in model.deck.pages
        for p in lay.items
        if isinstance(p, PlacedCompare) and p.ghost_x0 is not None and not p.ghost_milestone
    }
    compared = onepager_compare_doc(st)
    outlined = {
        r.prior_row
        for r in (compared.rows if compared is not None else ())
        if r.prior_start is not None
        and r.prior_finish is not None
        and (r.key, r.uid, r.name, r.prior_start.isoformat(), r.prior_finish.isoformat()) in drawn
    }
    named = unread_named(prior, (it.key for it in prior.items if it.row in outlined))
    if not named:
        return []
    text = PRIOR_UNREAD
    if len(named) > 1:
        text = (
            f"Marco could not read where work stopped on these {len(named):,} prior outlines, "
            "so they are drawn whole. A stop that looks new beside one may not be."
        )
    lines = _unread_lines([(uid, name, why, "") for uid, name, why in named])
    return [Notice("prior-stops-unread", "warn", STOPS_UNREAD_TITLE, text, lines)]


def _not_read(why: str) -> str:
    """How a bar whose work records could not be read is named: with the reader's reason, which a
    restored list does not carry (``""``)."""
    return f"not read: {why}" if why else "not read"


def _not_started(doc: OnePagerDoc) -> set[str]:
    """The Unique IDs of ``doc``'s tasks at 0 %, or with no percent at all."""
    return {it.uid for it in doc.items if not it.percent}


def _stops_unread(named: Sequence[tuple[int, str, str, str]]) -> list[Notice]:
    """The notice of the drawn bars at 0 % whose work records could not be read — ``(Unique ID,
    name, the reader's reason, file)`` each; none without one."""
    if not named:
        return []
    text = STOPS_UNREAD
    if len(named) > 1:
        text = STOPS_UNREAD.replace("this bar", f"these {len(named):,} bars")
    return [Notice("stops-unread", "warn", STOPS_UNREAD_TITLE, text, _unread_lines(named))]


def _unread_lines(named: Sequence[tuple[int, str, str, str]]) -> tuple[str, ...]:
    """One line a bar, and how many more past the cap."""
    items = [
        " — ".join([f"{file}Unique ID {uid}", *([name] if name else []), _not_read(why)])
        for uid, name, why, file in named[:LEFT_OUT_CAP]
    ]
    if len(named) > LEFT_OUT_CAP:
        items.append(f"And {len(named) - LEFT_OUT_CAP:,} more.")
    return tuple(items)


#: What the page says of a list whose rows carry a year before 1000 (LODESTAR 2.7, build 2, debt
#: B; default words, the operator's to change). Such a year is LEGAL — a slide draws 0002-01-01 …
#: (ADR-0570), and a list of early years is real data — so it is drawn as written, never refused;
#: but a year typed short ("0026", "3/1/0026") reads as the year 26, not 2026, so the page names
#: each row. The bound is the typed data date's (:data:`TYPED_YEAR_FROM`, build 1's F1).
EARLY_YEAR_TITLE = f"Years before {TYPED_YEAR_FROM}"


def _early_year_notices(st: OnePagerSession, model: PageModel) -> list[Notice]:
    """The Excel list rows — the Timeline's list, Compare's PRIOR and CURRENT — whose start or
    finish is in a year before :data:`TYPED_YEAR_FROM`, each by row, swimlane, name and dates
    (debt B) — PAGE ONLY: no export, record or document gains a word. A schedule's tasks are not
    listed (a schedule is read by its own reader, not typed)."""
    docs = (
        (("PRIOR: ", st.onepager_prior), ("CURRENT: ", st.onepager_current))
        if model.page == "compare"
        else (("", st.onepager),)
    )
    rows = [
        (said, it)
        for said, doc in docs
        if doc is not None and not words(doc.derived).schedule
        for it in doc.items
        if min(it.start, it.finish).year < TYPED_YEAR_FROM
    ]
    if not rows:
        return []

    def when(it: OnePagerItem) -> str:
        first, last = it.start.isoformat(), it.finish.isoformat()
        return first if first == last else f"{first} to {last}"

    items = [
        f"{said}row {it.row} ({it.lane} · {it.name}): {when(it)}"
        for said, it in rows[:LEFT_OUT_CAP]
    ]
    if len(rows) > LEFT_OUT_CAP:
        items.append(f"And {len(rows) - LEFT_OUT_CAP:,} more.")
    head = "1 row carries" if len(rows) == 1 else f"{len(rows):,} rows carry"
    text = (
        f"{head} a date in a year before {TYPED_YEAR_FROM}. Marco draws each date in the "
        "year the list writes — a year of four digits is read as written, so 0026 is the year "
        "26, not 2026. Check the list if a year was meant to be in the 2000s."
    )
    return [Notice("early-year", "warn", EARLY_YEAR_TITLE, text, tuple(items))]


#: What the page says over a slide RESTORED from a file that holds no split task (LODESTAR 2.9,
#: R-A193-13; it replaces R-160's sentence about the shading, whose question it answers). No record
#: says which version wrote it, and one 2.9 writes for a schedule with no split is, byte for byte,
#: what 2.8.1 — which never recorded a stop — would have written for one that has some. So it says
#: "may", and it is true of both.
RESTORED_STOPS_TITLE = "Work stops the restored file may not hold"
RESTORED_STOPS = (
    "This slide was restored from a file that may not say where work stopped (LODESTAR 2.8.1 and "
    "earlier never recorded it), so a solid bar may hide a stop. Load the schedule file to check."
)
#: ...and on Compare of the PRIOR side alone (R-A193-25): its outline drawn whole beside a CURRENT
#: bar drawn in pieces reads as a stop that is new.
RESTORED_PRIOR_STOPS = (
    "The prior dates on this slide were restored from a file that may not say where work stopped, "
    "so a stop that looks new may not be. Load the prior schedule to check."
)


def _restored_silent(doc: OnePagerDoc | None) -> bool:
    """Whether ``doc`` is a schedule's list RESTORED from a file that may not say where work
    stopped. Read off the document alone: it holds no schedule AND no digest — one read from its
    file holds its schedule, and one the session log let go past ``MAX_HELD`` keeps the digest
    (``lodestar_schedule.not_held`` tells the same states apart the same way) — and no item of it
    has pieces: a file that recorded one stop recorded them all. Never an Excel list."""
    return (
        doc is not None
        and doc.derived == DERIVED
        and doc.schedule is None
        and not doc.schedule_digest
        and not any(it.pieces for it in doc.items)
    )


def stops_unrecorded(doc: OnePagerDoc | None, keys: Collection[str]) -> bool:
    """Whether ``doc`` is a :func:`_restored_silent` list with a bar among the items the slide
    draws (``keys``, the document's own)."""
    return (
        doc is not None
        and _restored_silent(doc)
        and any(it.key in keys and not it.milestone for it in doc.items)
    )


def _draws_prior(deck: Deck) -> bool:
    """Whether a Compare deck draws a bar at its PRIOR dates: the outline beside a bar that moved,
    or a REMOVED task's own. A task that did not move is drawn once, at its CURRENT dates, and a
    milestone's diamond hides no stop."""
    return any(
        isinstance(p, PlacedCompare) and p.ghost_x0 is not None and not p.ghost_milestone
        for lay in deck.pages
        for p in lay.items
    )


def _restored_notices(st: OnePagerSession, model: PageModel) -> list[Notice]:
    """:data:`RESTORED_STOPS`, ONCE, while a list whose bars the slide draws is
    :func:`stops_unrecorded`: on the Timeline ANY of the schedules it draws from, each asked for
    itself — one list's stops say nothing of another's — and on Compare the CURRENT. Where on
    Compare that is not so but the PRIOR is :func:`_restored_silent` and a bar stands at its dates
    (:func:`_draws_prior`), :data:`RESTORED_PRIOR_STOPS` instead (R-A193-25): one notice, never two.
    PAGE ONLY, as :func:`_unshaded_notices` is: computed from the session on every render, so a
    reload keeps it and reading the file again takes it away; it enters no export, record, workbook,
    document note or the slide's layout."""
    if model.deck is None:
        return []
    keys = _bar_keys(model.deck)
    if model.page != "compare" and holds_parts(st):
        silent = any(
            stops_unrecorded(
                part.doc,
                {it.key for it in part.doc.items if part_key(part.ordinal, it.key) in keys},
            )
            for part in timeline_parts(st)
        )
    else:
        silent = stops_unrecorded(
            st.onepager_current if model.page == "compare" else st.onepager, keys
        )
    if silent:
        said = RESTORED_STOPS
    elif (
        model.page == "compare" and _restored_silent(st.onepager_prior) and _draws_prior(model.deck)
    ):
        said = RESTORED_PRIOR_STOPS
    else:
        return []
    return [Notice("restored-stops", "warn", RESTORED_STOPS_TITLE, said)]


#: What the Compare page says over two schedules that head one field differently (E-11-F1, lead
#: ruling R-91 — never a silent pairing; default words, the operator's to change at close-out).
HEADED_DIFFERENTLY = (
    "Marco pairs a field of the two files by MS Project's field number, not by its name. "
    "These fields are headed differently in the two files, so check that each holds the same "
    "thing on both sides; every table heads each side's values with its own file's heading."
)


#: ...and the Timeline's over several schedules that head a field they share differently (LODESTAR
#: 2.7, item 9; default words): one column, one swimlane field, one include flag across them.
HEADED_APART = (
    "Marco matches a field of the schedules by MS Project's field number, not by its name. "
    "These fields are headed differently in these files, so check that each holds the same thing "
    "in every file; an Excel column of such a field is headed by every heading it has."
)


def _headed_notices(st: OnePagerSession, model: PageModel) -> list[Notice]:
    """The Compare page's notice while the two schedule documents head a field they BOTH choose
    differently (:func:`~.lodestar_schedule.differently_headed`): ``PRIOR “…” — CURRENT “…”``
    per field. PAGE ONLY (computed on every render; escaped by :func:`caveat`), as the other
    notices are: the headings themselves already stand on the page and in every table."""
    prior, current = st.onepager_prior, st.onepager_current
    if model.page != "compare" and holds_parts(st):
        # a Timeline of several schedules (item 9): each later file against the first, by the
        # fields they share (the swimlane field, the include flag, the Excel columns)
        parts = timeline_parts(st)
        names = shown_names(part.doc.source for part in parts)
        said = tuple(
            f"{names[0]} “{a}” — {name} “{b}”"
            for part, name in zip(parts[1:], names[1:], strict=True)
            for a, b in differently_headed(parts[0].doc, part.doc)
        )
        if not said:
            return []
        return [Notice("headed", "warn", "Fields headed differently", HEADED_APART, said)]
    if model.page != "compare" or prior is None or current is None:
        return []
    pairs = differently_headed(prior, current)
    if not pairs:
        return []
    items = tuple(f"PRIOR “{a}” — CURRENT “{b}”" for a, b in pairs)
    return [Notice("headed", "warn", "Fields headed differently", HEADED_DIFFERENTLY, items)]


def timeline_model(st: OnePagerSession, today: dt.date, made: dt.date) -> PageModel:
    """The Timeline page's model — the sentences the v1 page body says, in the same words. The
    Timeline is the one DRAWN: with the items added by hand (LODESTAR 2.8, item 8)."""
    doc = timeline_doc(st)
    chosen = st.onepager_today is not None
    win = st.onepager_window
    deck = onepager_deck(st, today, made)
    lay = deck.pages[0] if deck is not None else None
    view, omitted = onepager_view(st)
    title = onepager_title(st)
    notices: list[Notice] = []
    if doc is not None and doc.problems:
        # a list's rows are skipped; a schedule skips none — its flagged tasks are left out
        said = words(doc.derived)
        key = "left-out" if said.schedule else "skipped"
        notices.append(Notice(key, "fail", said.left_out, items=tuple(doc.problems)))
    if lay is None and doc is not None and doc.items and win is not None:
        notices.append(
            Notice(
                "window",
                "info",
                "Date window",
                window_head(win, 0, len(doc.items), len(omitted), said=words(doc.derived)),
                tuple(omitted),
            )
        )
        return PageModel(
            "timeline",
            "window",
            *timeline_window_empty(doc, win),
            notices=notices,
            window=win,
            title=title,
        )
    if deck is None or lay is None or doc is None or view is None:
        if doc is not None and words(doc.derived).schedule:
            # a schedule that draws no task yet: what was read and what to choose — never
            # "no list loaded", which would be false (CONTRACT G30)
            several = len(doc.files) >= 2  # item 9: the merged document (verify F8)
            head, line = timeline_waits(
                doc, tuple(part.doc for part in timeline_parts(st)) if several else ()
            )
            return PageModel(
                "timeline",
                "unusable",
                head,
                _e(line),
                notices=notices,
                window=win,
                title=title,
                cards=(
                    (
                        _CARD_IDS["list"],
                        "Choose these schedules' fields"
                        if several
                        else "Choose this schedule's fields",
                    ),
                ),
            )
        return PageModel(
            "timeline",
            "unusable" if doc is not None else "empty",
            *TIMELINE_EMPTY,
            notices=notices,
            window=win,
            title=title,
        )
    # the headline counts the DECK: its slides and every swimlane on any of them (ZF-09, R-27)
    lanes = deck_lanes(deck)
    head, sub, prov = timeline_sentences(
        lay,
        view,
        doc,
        win,
        today,
        chosen,
        slides=len(deck.pages),
        lanes=lanes,
        basis=basis_words(
            data_date_basis(st, "timeline", today), False, status_words(st, "timeline")
        ),
    )
    ms = sum(i.milestone for i in view.items)
    # nothing is left off for space (ruling 23): the deck's notes, its K-slides sentence first
    assumed = (
        tuple(deck_notes(deck))
        + ((doc.layout_note,) if doc.layout_note else ())
        + tuple(doc.notes)
        + tuple(doc.completion_notes)
    )
    if assumed:
        notices.append(Notice("assumed", "info", "Read with an assumption", items=assumed))
    if win is not None:
        notices.append(
            Notice(
                "window",
                "info",
                "Date window",
                window_head(
                    win, len(view.items), len(doc.items), len(omitted), said=words(doc.derived)
                ),
                tuple(omitted),
            )
        )
    if lay.today_note:
        notices.append(Notice("today", "info", "Data date", lay.today_note))
    notices += _link_notices(st.onepager_links, deck)
    notices += _risk_notices(st, win)
    hud = [
        ("SWIMLANES", str(lanes), ""),
        ("ACTIVITIES", str(len(view.items) - ms), ""),
        ("MILESTONES", str(ms), ""),
        ("LOGIC LINKS", str(len(st.onepager_links)), "accent"),
        *_risk_hud(st, win),
        ("WINDOW", "set" if win is not None else "all", "gold"),
    ]
    return PageModel("timeline", "slide", head, sub, prov, lay, notices, hud, win, title, deck=deck)


def compare_model(st: OnePagerSession, today: dt.date, made: dt.date) -> PageModel:
    """The Compare page's model — the v1 Compare body's sentences, in the same words."""
    chosen = st.onepager_today is not None
    prior, current = st.onepager_prior, st.onepager_current
    full = onepager_compare_doc(st)
    cdoc, omitted = onepager_compare_view(st)
    deck = onepager_compare_deck(st, today, made)
    lay = deck.pages[0] if deck is not None else None
    win = st.onepager_compare_window
    title = onepager_compare_title(st)
    notices: list[Notice] = []
    # what each file did not draw, under its own words: a list's rows skipped, a schedule's
    # flagged tasks left out — two notices when the pair is one of each
    for key, kind in (("skipped", words()), ("left-out", words(FROM_SCHEDULE))):
        undrawn = tuple(
            f"{name}: {p}"
            for name, doc in (("PRIOR", prior), ("CURRENT", current))
            if doc is not None and words(doc.derived) == kind
            for p in doc.problems
        )
        if undrawn:
            notices.append(Notice(key, "fail", kind.left_out, items=undrawn))
    if full is not None and full.rows and cdoc is not None and not cdoc.rows and win is not None:
        notices.append(
            Notice(
                "window",
                "info",
                "Date window",
                window_head(win, 0, len(full.rows), len(omitted), log=True, said=full.said),
                tuple(omitted),
            )
        )
        return PageModel(
            "compare",
            "window",
            *compare_window_empty(full, win),
            notices=notices,
            window=win,
            title=title,
        )
    if cdoc is None or deck is None or lay is None:
        have = sum(d is not None for d in (prior, current))
        # with a schedule in a slot the page says which file is loaded and what each lacks —
        # never that "lists are empty of usable rows" (CONTRACT G30)
        waits = compare_waits(prior, current)
        return PageModel(
            "compare",
            "empty" if have < 2 else "unusable",
            (COMPARE_EMPTY_HEAD if not have else compare_empty_head(have))
            if waits is None
            else waits[0],
            COMPARE_EMPTY_SUB if waits is None else _e(waits[1]),
            notices=notices,
            window=win,
            title=title,
            cards=tuple(
                (_CARD_IDS[slot], f"Choose the {slot.upper()} schedule's fields")
                for slot, doc in (("prior", prior), ("current", current))
                if doc is not None and words(doc.derived).schedule and not doc.items
            ),
        )
    t = cdoc.totals
    head, sub, prov = compare_sentences(
        cdoc,
        win,
        today,
        chosen,
        basis=basis_words(data_date_basis(st, "compare", today), True, status_words(st, "compare")),
    )
    # the notices' headings name the pair as it is: two lists, two schedules, or two files
    said = cdoc.said
    files = "schedules" if said.schedule else "files" if said.mixed else "lists"
    # two different facts, two notices (ADR-0545): DUPLICATE NAME rows are compared with
    # nothing; rows whose Unique ID repeats ARE compared — by swimlane and name
    duplicates, repeated = split_problems(cdoc.problems)
    if duplicates:
        notices.append(Notice("dup", "warn", DUPLICATES_HEAD, items=duplicates))
    if repeated:
        notices.append(Notice("uid-repeat", "warn", REPEATED_IDS_HEAD, items=repeated))
    if cdoc.flags:
        notices.append(
            Notice(
                "flags", "warn", f"Completion changes between the {files}", items=tuple(cdoc.flags)
            )
        )
    # the matching mode, said outright: by Unique ID (and for how many), or by name and why —
    # a WARNING when both lists carry Unique IDs and none of them pairs an item
    level, matching = matching_notice(prior, current, full or cdoc)
    matched = MATCHING_HEAD if files == "lists" else f"How the {files} were matched"
    notices.append(Notice("matching", level, matched, matching))
    assumed = tuple(deck_notes(deck)) + tuple(cdoc.notes)
    if assumed:
        notices.append(Notice("assumed", "info", "Read with an assumption", items=assumed))
    if cdoc.sheet_notes:
        notices.append(
            Notice("read", "info", f"How each {files[:-1]} was read", items=tuple(cdoc.sheet_notes))
        )
    if win is not None and full is not None:
        notices.append(
            Notice(
                "window",
                "info",
                "Date window",
                window_head(win, len(cdoc.rows), len(full.rows), len(omitted), log=True, said=said),
                tuple(omitted),
            )
        )
    if lay.today_note:
        notices.append(Notice("today", "info", "Data date", lay.today_note))
    if pushed := push_said(st):
        # LODESTAR 2.8.1: the switch is on and nothing can be traced — said ONCE, never per line
        notices.append(Notice("push", "info", "Pushed by / Why", pushed))
    notices += _link_notices(st.onepager_compare_links, deck)
    notices += _risk_notices(st, win)
    hud = [
        ("SLIPPED", str(t.slipped), "fail"),
        ("PULLED IN", str(t.pulled_in), "pass"),
        ("START MOVED", str(t.start_moved), "warn"),
        ("UNCHANGED", str(t.unchanged), "muted"),
        ("NEW", str(t.new), "info"),
        *_risk_hud(st, win),
    ]
    return PageModel("compare", "slide", head, sub, prov, lay, notices, hud, win, title, deck=deck)


def page_model(st: OnePagerSession, page: str, today: dt.date, made: dt.date) -> PageModel:
    model = compare_model(st, today, made) if page == "compare" else timeline_model(st, today, made)
    model.notices += _unshaded_notices(st, model)
    model.notices += _prior_unread_notices(st, model)
    model.notices += _restored_notices(st, model)
    model.notices += _early_year_notices(st, model)
    if model.page == "compare":
        # DD W6 (R-88 L5): the CURRENT schedule's status date earlier than the PRIOR's is said
        # WHATEVER the data date is — the operator's rule is unconditional ("if it is then alert
        # the user", R-178 answer 3; R-180 F1): the roles drive every slip on the slide, typed
        # date or not. Under a typed date the clause about the data date is false, so it goes.
        # Page-only, never on the slide (R-88 L6). Since LODESTAR 2.6 the data date starts at the
        # LATER status date — here the PRIOR's — and the clause says so.
        p = getattr(st.onepager_prior, "status_date", None)
        c = getattr(st.onepager_current, "status_date", None)
        if p is not None and c is not None and c < p:
            follows = (
                " The data date is the later one, the PRIOR's." if st.onepager_today is None else ""
            )
            model.notices.append(
                Notice(
                    "roles",
                    "warn",
                    "Status dates",
                    f"The CURRENT schedule's status date ({c.isoformat()}) is earlier than the "
                    f"PRIOR's ({p.isoformat()}).{follows} Swap if the roles are reversed.",
                )
            )
    model.notices += _headed_notices(st, model)
    model.banner, model.links_msg = _consume(st, page)
    return model


# ── A1 components, as plain markup (the design-system-markup/*.jsx DOM, ADR-0543) ──────────────


def button(
    label: str,
    *,
    variant: str = "primary",
    size: str = "md",
    left: str = "",
    right: str = "",
    full: bool = False,
    attrs: str = "",
    kind: str = "button",
    href: str = "",
) -> str:
    """An A1 Button — ``<button>`` (``kind`` its type) or, with ``href``, an ``<a>`` styled as
    one (an export or a download, which must work with scripting off)."""
    isize = 18 if size == "lg" else 14 if size == "sm" else 16
    cls = f"aismat-btn aismat-btn--{variant} aismat-btn--{size}" + (
        " aismat-btn--full" if full else ""
    )
    inner = (
        (icon(left, isize) if left else "")
        + f"<span>{_e(label)}</span>"
        + (icon(right, isize) if right else "")
    )
    if href:
        return f'<a class="{cls}" href="{_e(href)}"{attrs}>{inner}</a>'
    return f'<button type={kind} class="{cls}"{attrs}>{inner}</button>'


def icon_button(
    name: str,
    label: str,
    *,
    size: str = "sm",
    attrs: str = "",
    kind: str = "button",
    href: str = "",
) -> str:
    """An A1 IconButton — always named (its label is its accessible name and tooltip)."""
    isize = 15 if size == "sm" else 17
    cls = f"aismat-iconbtn aismat-iconbtn--{size}"
    if href:
        return (
            f'<a class="{cls}" href="{_e(href)}" aria-label="{_e(label)}" title="{_e(label)}"'
            f"{attrs}>{icon(name, isize)}</a>"
        )
    return (
        f'<button type={kind} class="{cls}" aria-label="{_e(label)}" title="{_e(label)}"{attrs}>'
        f"{icon(name, isize)}</button>"
    )


_CAVEAT_ICON = {"warn": "triangle-alert", "fail": "circle-alert", "info": "info"}
_TOAST_ICON = {
    "pass": "circle-check",  # nosec B105 — a toast status and its icon, not a secret
    "warn": "triangle-alert",
    "fail": "circle-alert",
    "info": "info",
}


def caveat(n: Notice) -> str:
    """An A1 CaveatBanner for one :class:`Notice` (its heading in capitals, as the design sets
    every caveat's). A warning or a failure is an alert, as a toast's is; the rest is a note."""
    lis = "".join(f"<li>{_e(x)}</li>" for x in n.items)
    body = (f"<div>{_e(n.text)}</div>" if n.text else "") + (f"<ul>{lis}</ul>" if lis else "")
    return (
        f'<div class="aismat-caveat aismat-caveat--{n.status}" '
        f'role={"alert" if n.status in ("warn", "fail") else "note"} data-notice="{n.key}">'
        f'<span class="aismat-caveat__icon">{icon(_CAVEAT_ICON.get(n.status, "info"), 17)}</span>'
        f'<div><div class="aismat-caveat__title">{_e(n.title.upper())}</div>'
        f'<div class="aismat-caveat__text">{body}</div></div></div>'
    )


def toast_html(text: str, status: str, *, closable: bool = True, attrs: str = "") -> str:
    """An A1 Toast — the inline page banner, and the floating confirmations the script raises."""
    # the script alone can dismiss: with scripting off the button hides and the notice stays
    close = icon_button("x", "Dismiss", attrs=" data-ls-dismiss data-ls-jsonly") if closable else ""
    role = "alert" if status in ("warn", "fail") else "status"
    return (
        f'<div class="aismat-toast aismat-toast--{status}" role={role}{attrs}>'
        f'<span class="aismat-toast__icon">{icon(_TOAST_ICON.get(status, "info"), 16)}</span>'
        f'<div class="aismat-toast__body"><div class="aismat-toast__msg">{_e(text)}</div></div>'
        f"{close}</div>"
    )


def select_html(
    name: str,
    options: Iterable[tuple[str, str]],
    *,
    value: str = "",
    label: str = "",
    sid: str = "",
    attrs: str = "",
    titles: dict[str, str] | None = None,
) -> str:
    """An A1 Select (small), optionally labelled."""
    titles = titles or {}
    opts = "".join(
        f'<option value="{_e(v)}"{" selected" if v == value else ""}'
        + (f' title="{_e(titles[v])}"' if v in titles else "")
        + f">{_e(lab)}</option>"
        for v, lab in options
    )
    ident = f" id={sid}" if sid else ""
    control = (
        f'<div class="aismat-selectwrap"><select name="{_e(name)}"{ident} '
        f'class="aismat-select aismat-select--sm"{attrs}>{opts}</select>'
        f'<span class="aismat-selectwrap__chev">{icon("chevron-down", 16)}</span></div>'
    )
    if not label:
        return control
    return f'<div class="aismat-field"><label class="aismat-label"{f" for={sid}" if sid else ""}>{_e(label)}</label>{control}</div>'


def input_html(
    name: str,
    *,
    label: str = "",
    value: str = "",
    kind: str = "text",
    sid: str = "",
    attrs: str = "",
    mono: bool = False,
) -> str:
    """An A1 Input (small), optionally labelled."""
    cls = "aismat-input aismat-input--sm" + (" aismat-input--mono" if mono else "")
    ident = f" id={sid}" if sid else ""
    control = (
        f'<div class="aismat-inputwrap"><input type={kind} name="{_e(name)}"{ident} '
        f'class="{cls}" value="{_e(value)}"{attrs}></div>'
    )
    if not label:
        return control
    return f'<div class="aismat-field"><label class="aismat-label"{f" for={sid}" if sid else ""}>{_e(label)}</label>{control}</div>'


#: The teaching animation's sheet: the template's SIX columns (ADR-0545 — A swimlane · B Unique ID
#: · C task · D start · E finish · F complete), ``letter -> (cell x, cell width)``, every cell
#: inside the sheet's own rectangle (x 6 … 124). The five-column sheet's last cell ended at
#: x 112; a sixth at the same 22-px pitch would have run to 134, past the sheet's edge.
_L2S_SHEET = (6, 118)
_L2S_COLS: tuple[tuple[str, int, int], ...] = (
    ("A", 12, 12),
    ("B", 30, 8),
    ("C", 46, 16),
    ("D", 68, 12),
    ("E", 86, 12),
    ("F", 104, 12),
)
#: ... and the column whose cell flies to the slide: C, the task's name.
_L2S_NAME = 2


def list_to_slide() -> str:
    """The teaching animation — an Excel list turning into the slide (the design's list→slide,
    a 7 s CSS loop; a still frame under reduced motion). Inline SVG, every colour a token."""
    rows = ((0, 22, 2), (1, 40, 1), (1, 18, 3), (2, 30, 0), (2, 14, 4), (3, 26, 1))
    lane_y = (22, 58, 94, 130)
    name_x, name_w = _L2S_COLS[_L2S_NAME][1:]
    out = ['<svg class=ls-l2s viewBox="0 0 320 176" aria-hidden=true focusable=false>']
    out.append(
        f"<rect class=ls-l2s-sheet x={_L2S_SHEET[0]} y=8 width={_L2S_SHEET[1]} height=160 rx=4>"
        "</rect>"
    )
    for col, x, w in _L2S_COLS:
        out.append(f'<text class=ls-l2s-col x="{x + w / 2:g}" y=20 text-anchor=middle>{col}</text>')
    for i, (lane, _w, _c) in enumerate(rows):
        y = 30 + i * 22
        out.append(f'<line class=ls-l2s-rule x1=8 y1="{y + 14}" x2=122 y2="{y + 14}"></line>')
        for c, (_col, x, w) in enumerate(_L2S_COLS):
            if c == 0:
                out.append(
                    f'<rect class="ls-v{lane + 1}" x={x} y="{y + 3}" width={w} height=5 rx=1 opacity=.9></rect>'
                )
            else:
                out.append(
                    f'<rect class=ls-l2s-cell x="{x}" y="{y + 3}" width="{w}" height=5 rx=1></rect>'
                )
    out.append("<rect class=ls-l2s-slide x=150 y=8 width=164 height=160 rx=4></rect>")
    out.append("<rect class=ls-l2s-title x=158 y=16 width=60 height=4 rx=1></rect>")
    for i, ly in enumerate(lane_y):
        out.append(
            f'<rect class="ls-l2s-band ls-v{i + 1}" x=158 y="{ly + 6}" width=150 height=30></rect>'
            f'<rect class="ls-l2s-edge ls-v{i + 1}" x=158 y="{ly + 6}" width=2 height=30></rect>'
        )
    for i in range(6):
        out.append(
            f'<line class=ls-l2s-grid x1="{186 + i * 24}" y1=28 x2="{186 + i * 24}" y2=166></line>'
        )
    for i, (lane, w, c) in enumerate(rows):
        y = 30 + i * 22
        tx, ty, ms = 176 + c * 22, lane_y[lane] + 12 + (i % 2) * 12, w < 16
        style = (
            f"--dx:{tx - name_x}px;--dy:{ty - y - 3}px;--sx:{1 if ms else w / name_w};"
            f"transform-origin:{name_x}px {y + 3}px;animation-delay:{i * 0.18:.2f}s"
        )
        out.append(
            f'<rect class="ls-l2s-fly ls-v{lane + 1}" x={name_x} y="{y + 3}" '
            f'width="{6 if ms else name_w}" '
            f'height="{6 if ms else 5}" rx=1 style="{style}"></rect>'
        )
    out.append("<line class=ls-l2s-dd x1=226 y1=26 x2=226 y2=166></line>")
    out.append(
        "<g class=ls-l2s-pptx><rect x=236 y=138 width=70 height=22 rx=3></rect>"
        "<text x=271 y=152 text-anchor=middle>⤓ PPTX</text></g>"
    )
    out.append("<text class=ls-l2s-cap x=65 y=174 text-anchor=middle>YOUR LIST</text>")
    out.append(
        "<text class=ls-l2s-cap x=232 y=174 text-anchor=middle>ONE SLIDE · ONE POWERPOINT</text>"
    )
    out.append("</svg>")
    return "".join(out)


# ── the MAIN column ────────────────────────────────────────────────────────────────────────────


def _hud(model: PageModel) -> str:
    cells = "".join(
        f"<div class=ls-hud-cell><div class=ls-hud-k>{_e(k)}</div>"
        f'<div class="ls-hud-v{f" is-{tone}" if tone else ""}">{_e(v)}</div></div>'
        for k, v, tone in model.hud
    )
    return f'<div class=ls-hud role=group aria-label="The slide at a glance">{cells}</div>'


def scrub_range(lay: Layout | CompareLayout, today: dt.date) -> tuple[dt.date, dt.date, int, int]:
    """``(first day, last day, span in days, the data date's offset)`` of the slide the scrubber
    walks — its plotted span ``[t0, t1)``, the offset clamped to it."""
    first = dt.date.fromisoformat(lay.t0)
    last = dt.date.fromisoformat(lay.t1) - dt.timedelta(days=1)
    span = max(0, (last - first).days)
    return first, last, span, min(span, max(0, (today - first).days))


def _scrubber(model: PageModel, today: dt.date, chosen: bool, *, model_status: bool = False) -> str:
    """The DATA DATE row: the date (a real date input — the no-script path), the range the script
    walks across the slide, the slide's span and, once one is set, the way back to the page's own
    default — the file's status date where the page's document carries one (``model_status``,
    DD), else the computer's date. ONE data date for both pages (ADR-0541)."""
    lay = model.layout
    if lay is None:
        return ""
    first, last, span, value = scrub_range(lay, today)
    action = PAGES[model.page][0] + "/today"
    back = (
        button(
            "File's status date" if model_status else "Computer's date",
            variant="ghost",
            size="sm",
            kind="submit",
            attrs=" name=action value=clear",
        )
        if chosen
        else ""
    )
    return (
        f'<form class=ls-scrub action="{action}" method=post data-tour=datadate id=lsScrub>'
        "<span class=ls-scrub-k>DATA DATE</span>"
        f'<input type=date name=today value="{today.isoformat()}" required '
        'class="aismat-input aismat-input--sm aismat-input--mono ls-scrub-date" '
        'aria-label="The data date — the red line on both slides and in every PowerPoint" id=lsToday>'
        f'<input type=range min=0 max="{span}" value="{value}" id=lsScrubRange class=ls-js-only '
        f'data-first="{first.isoformat()}" aria-label="Drag the data date across the slide">'
        f"<span class=ls-scrub-range>{_e(mdy(first))} \u2013 {_e(mdy(last))}</span>"
        "<span class=ls-scrub-set>"
        + button(
            "Apply",
            variant="secondary",
            size="sm",
            kind="submit",
            attrs=" name=action value=apply data-ls-nojs",
        )
        + back
        + "</span></form>"
    )


def _history_panel(history: History) -> str:
    labels = history.labels()
    body = (
        "<ol>" + "".join(f"<li>{_e(x)}</li>" for x in labels) + "</ol>"
        if labels
        else "<div class=ls-log-empty>No changes yet — every change you make lands here and can be undone.</div>"
    )
    return (
        '<section class=ls-history id=lsHistory hidden aria-label="Change history">'
        f"<div class=ls-kicker>Change history · newest first</div>{body}</section>"
    )


#: The one line under an empty slide frame with scripting off (ZF-10): why it is empty, and that
#: the downloads are whole without the script. It names no file, no field and no task.
NO_SCRIPT_SLIDE = (
    "The slide is drawn by this page's script, and scripting is off. The downloads in the File "
    "menu are complete without it."
)


def _banner(model: PageModel) -> str:
    if model.banner is None:
        return ""
    text, error = model.banner
    return f"<div class=ls-banner id=lsBanner>{toast_html(text, 'warn' if error else 'pass')}</div>"


def _empty(model: PageModel, program: Program) -> str:
    """The empty studio: the teaching animation, the takeaway head, and the ways in."""
    compare = model.page == "compare"
    if model.cards:
        return _waiting(model, program)
    # the three "Choose …" buttons open the rail's file box by script: with scripting off they
    # are hidden (``data-ls-jsonly``) — the rail's upload form is the plain way in (ZF-05)
    if compare:
        ways = button(
            "Choose the PRIOR list", left="upload", attrs=" data-ls-pick=prior data-ls-jsonly"
        ) + button(
            "Choose the CURRENT list",
            variant="secondary",
            left="upload",
            attrs=" data-ls-pick=current data-ls-jsonly",
        )
        example = ("/onepager-compare/example", "Load the example pair")
    else:
        ways = button("Choose a file", left="upload", attrs=" data-ls-pick=list data-ls-jsonly")
        example = ("/onepager/example", "Load the example list")
    template = button(
        "Download the template",
        variant="secondary",
        left="file-down",
        href="/export/xlsx/onepager-template",
        attrs=" download",
    )
    ex = (
        f'<form action="{example[0]}" method=post class=ls-inline>'
        + button(example[1], variant="ghost", left="play", kind="submit", attrs=" data-ls-example")
        + "</form>"
    )
    return (
        "<section class=ls-empty aria-labelledby=lsEmptyHead><div class=ls-empty-in>"
        f"<div class=ls-empty-anim>{list_to_slide()}</div>"
        f"<h2 id=lsEmptyHead>{_e(model.head)}</h2><p>{model.sub_html}</p>"
        f'<div class="ls-row" style="justify-content:center">{ways}{template}{ex}</div>'
        "<details><summary>What the Excel list holds</summary>"
        f'<p style="margin:8px 0 0">{COLUMNS_HELP}</p></details>'
        "<details><summary>What a schedule gives</summary>"
        f'<p style="margin:8px 0 0">{schedule_help(program)}</p></details>'
        '<div class="ls-slidebox ls-demo-box" id=lsDemoBox hidden>'
        '<div id=lsSlide class=ls-slide role=img aria-label="The example slide (a demonstration)"></div>'
        "<div class=ls-demo-note id=lsDemoNote hidden role=status aria-live=polite>"
        '<span class="ls-dot ls-dot-gold"></span><span class=ls-demo-text id=lsDemoText></span>'
        + button("Stop", variant="ghost", size="sm", attrs=" data-ls-demo-stop")
        + "</div></div>"
        "</div></section>"
    )


def _waiting(model: PageModel, program: Program) -> str:
    """The main column while a schedule draws nothing: what the page says to choose, and a link
    to each card where it is chosen — never the Excel invitations (the template, the example,
    "What the Excel list holds"): a schedule is loaded, and none of them is its next step."""
    links = "".join(
        button(text, variant="primary" if n == 0 else "secondary", href=f"#{cid}")
        for n, (cid, text) in enumerate(model.cards)
    )
    return (
        "<section class=ls-empty aria-labelledby=lsEmptyHead><div class=ls-empty-in>"
        f"<h2 id=lsEmptyHead>{_e(model.head)}</h2><p>{model.sub_html}</p>"
        f'<div class="ls-row ls-centered">{links}</div>'
        "<details><summary>What a schedule gives</summary>"
        f"<p class=ls-help-p>{schedule_help(program)}</p></details>"
        "</div></section>"
    )


def _page_json(lay: Layout | CompareLayout) -> dict[str, Any]:
    if isinstance(lay, CompareLayout):
        return compare_layout_json(lay)
    return layout_json(lay)


def _layout_blob(model: PageModel) -> dict[str, Any] | None:
    lay = model.layout
    if lay is None:
        return None
    return _page_json(lay)


def deck_blob(deck: Deck | None) -> dict[str, Any]:
    """The state's three PAGES keys (LODESTAR 2.5, stage P; LEAD-RULINGS-A178 R-28): ``pages`` —
    every page's layout JSON, page 1 included (the state's ``layout`` IS page 1); ``continued`` /
    ``more`` — the deck's own lists. All three ``None`` for a deck of ONE slide and with no
    slide: a list that fits one slide adds nothing to what the studio is handed."""
    if deck is None or len(deck.pages) < 2:
        return {"pages": None, "continued": None, "more": None}
    return {
        "pages": [_page_json(p) for p in deck.pages],
        "continued": [list(c) for c in deck.continued],
        "more": [list(m) for m in deck.more],
    }


def _panel(model: PageModel, said: Words = EXCEL_WORDS) -> str:
    """The slide's A1 InstrumentPanel: eyebrow, takeaway, the fixed toolbar (? DATA ⤓ ⛶), the
    sub-sentence, the provenance chip and the 16:9 slide box the script paints. ``said``: the
    words of the page's document(s) — a schedule's (or a pair of them) toolbar speaks of tasks
    and tables, never rows."""
    eyebrow = PAGES[model.page][3]
    stem = "onepager-compare" if model.page == "compare" else "onepager"
    has_slide = model.layout is not None
    if said.schedule:
        grid = (
            "Data grid — the compared tasks and the change log"
            if model.page == "compare"
            else "Data grid — the selected tasks"
        )
        export = "Export the tables to Excel"
    else:
        grid = (
            "Data grid — the compared rows and the change log"
            if model.page == "compare"
            else "Data grid — the parsed rows"
        )
        export = "Export the rows to Excel"
    tools = (
        icon_button(
            "circle-help",
            "How to read this — run the demo",
            attrs=" data-ls-explain data-ls-jsonly",
        )
        + icon_button(
            "grid-3x3",
            grid,
            attrs=" data-ls-data data-ls-jsonly aria-pressed=false",
        )
        + icon_button("download", export, href=f"/export/xlsx/{stem}", attrs=" download")
        + (
            icon_button("maximize-2", "Full-screen slide", attrs=" data-ls-full data-ls-jsonly")
            if has_slide
            else ""
        )
    )
    slide = ""
    if has_slide:
        slide = (
            '<div class="ls-slidebox ls-print-zone" id=lsSlideBox>'
            '<div class="ls-mark-bar ls-print-mark" data-ls-mark></div>'
            f'<div id=lsSlide class=ls-slide role=img aria-label="{_e(model.title)}"></div>'
            '<div class="ls-mark-bar ls-print-mark" data-ls-mark></div>'
            "<div class=ls-demo-note id=lsDemoNote hidden role=status aria-live=polite>"
            '<span class="ls-dot ls-dot-gold"></span><span class=ls-demo-text id=lsDemoText></span>'
            + button("Stop", variant="ghost", size="sm", attrs=" data-ls-demo-stop")
            + "</div></div>"
            # with scripting off the frame above stays empty: ONE plain line says why, and that
            # the downloads do not need the script (ZF-10); hidden with scripting on and in print
            + f"<p class=ls-noscript-slide id=lsNoScriptSlide data-ls-nojs>{_e(NO_SCRIPT_SLIDE)}</p>"
        )
    elif model.kind == "window":
        slide = caveat(
            Notice(
                "nothing", "warn", "Nothing in the window", "Widen the window, or show all dates."
            )
        )
    prov = f"<div class=ls-prov data-no-i18n>{_e(model.prov)}</div>" if model.prov else ""
    return (
        f'<section class=aismat-panel id=lsPanel aria-label="{_e(eyebrow.title())}">'
        f"<div class=aismat-panel__head><div class=aismat-panel__eyebrow>{_e(eyebrow)}</div>"
        f"<div class=aismat-panel__tools data-noprint>{tools}</div></div>"
        f'<h1 class=aismat-panel__takeaway id=lsTakeaway style="margin:0">{_e(model.head)}</h1>'
        "<div class=aismat-panel__body><div class=ls-panel-body>"
        f"<div class=ls-sub>{model.sub_html}</div>{prov}{slide}"
        "</div></div></section>"
    )


def _td(value: object, num: bool = False) -> str:
    return f"<td{' class=ls-num' if num else ''}>{_e(value)}</td>"


def _risk_rows(st: OnePagerSession, window: tuple[dt.date, dt.date] | None) -> str:
    """The DATA drawer's second table: the risk register's rows on the slide (ADR-0544)."""
    register: RiskDoc | None = st.onepager_risks
    if register is None:
        return ""
    kept, _omitted = risks_view(st, window)
    rows = "".join(
        "<tr>"
        + _td(r.lane)
        + _td(r.name)
        + _td(r.date.isoformat(), True)
        + _td(r.impact_text)
        + _td(r.impact_days if r.impact_days is not None else "—", True)
        + _td(PROB_NAMES.get(r.prob, r.prob))
        + _td(r.row, True)
        + "</tr>"
        for r in kept
    )
    return (
        "<table class=ls-table><caption>Risks on the slide — swimlane, risk, date of occurrence, "
        "potential impact as typed and in calendar days, probability, sheet row</caption>"
        "<thead><tr><th>Swimlane</th><th>Risk</th><th>Date</th><th>Impact</th><th>cal d</th>"
        f"<th>Probability</th><th>Row</th></tr></thead><tbody>{rows}</tbody></table>"
    )


def _data_drawer(st: OnePagerSession, model: PageModel) -> str:
    """The DATA drawer — the parsed (Timeline) or compared (Compare) rows, as the v1 ▦ DATA;
    on Compare the CHANGE LOG after them (ADR-0545: every item that is not plainly unchanged,
    and what changed — the complete record the slide's CHANGE SUMMARY draws from); and the risks
    on the slide when a register is loaded (ADR-0544). A list with the Unique-ID column shows
    each task's id; a list without it shows the tables it always did. The compared rows are the
    date window's; the change log never is (``onepager_compare.change_log_doc``).

    A document derived from a SCHEDULE (LODESTAR 2.5, CONTRACT G34) has no sheet the operator
    saw: no "Row" column; its complete column answers from the task's % complete, as the slide's
    check does (``item_done``); and one column per selected field follows, read by its KEY."""
    if model.page == "compare":
        cdoc, _omitted = onepager_compare_view(st)
        if cdoc is None:
            return ""
        full = change_log_doc(st) or cdoc
        # LODESTAR 2.7 (item 2): what pushed each slipped task, traced ONCE for both tables
        pushed = push_cells(cdoc, full)
        return (
            "<div class=ls-data id=lsData hidden>"
            f"{_compare_rows(cdoc, pushed)}{_change_log(full, cdoc, pushed)}"
            f"{_risk_rows(st, model.window)}</div>"
        )
    view, _omitted = onepager_view(st)
    if view is None or not view.items:
        return ""
    ids = bool(view.uid_column)
    said = words(view.derived)
    sheet = said.row_column
    fields = view.extra_fields
    rows = "".join(
        "<tr>"
        + _td(i.lane)
        + (_td(i.uid or "—", True) if ids else "")
        + _td(i.name)
        + _td("Milestone" if i.milestone else "Activity")
        + _td(i.start.isoformat(), True)
        + _td(i.finish.isoformat(), True)
        + _td(_yes(item_done(i)))
        + (_td("—" if i.manual else i.row, True) if sheet else "")
        + "".join(_td(v) for v in _extras(i, fields))
        # the FILE each task came from — per task on a Timeline of several schedules (item 9)
        + _td(i.file or view.source)
        + "</tr>"
        for i in view.items
    )
    held = (
        "complete, sheet row"
        if sheet
        else "complete (yes at 100 %)" + (", and each selected field" if fields else "")
    )
    return (
        "<div class=ls-data id=lsData hidden><table class=ls-table>"
        f"<caption>{'Selected tasks' if said.schedule else 'Parsed rows'} — swimlane, "
        f"{'Unique ID, ' if ids else ''}item, type, start, "
        f"finish, {held}, and the file it came from</caption>"
        f"<thead><tr><th>Swimlane</th>{'<th>Unique ID</th>' if ids else ''}<th>Item</th>"
        "<th>Type</th><th>Start</th><th>Finish</th>"
        f"<th>Complete</th>{'<th>Row</th>' if sheet else ''}"
        f"{''.join(f'<th>{_e(label)}</th>' for _key, label in fields)}"
        "<th>Schedule</th>"
        f"</tr></thead><tbody>{rows}</tbody></table>"
        f"{_risk_rows(st, model.window)}</div>"
    )


def _extras(item: OnePagerItem, fields: Sequence[tuple[str, str]]) -> list[str]:
    """``item``'s value of each selected field, by the field's KEY (never its label: two fields
    may share one), an em dash where the task holds none."""
    held = dict(item.extras)
    return [held.get(key) or "—" for key, _label in fields]


def _d(value: dt.date | None) -> str:
    return value.isoformat() if value else "—"


def _signed(value: int | None) -> str:
    return "—" if value is None else f"{value:+d}".replace("-", "\u2212")


def _days(value: Decimal | None) -> str:
    """A driving slack as the drawer writes it: two decimals, half up (``format_days``, so a
    zero is ``0.00``, never ``-0.00``), a negative with the minus sign U+2212 as every other
    figure of the drawer; an em dash where the value is missing (CONTRACT G34)."""
    return "—" if value is None else format_days(value).removesuffix(" d").replace("-", MINUS)


def _signed_days(value: Decimal | None) -> str:
    """A CHANGE of driving slack — :func:`_signed`'s two-decimal form: always a sign, ``+`` or
    U+2212, and ``+0.00`` when there is none (``format_signed_days``); an em dash where the
    change is missing (a side has no value, or the two count a day differently: CONTRACT G34)."""
    return "—" if value is None else format_signed_days(value).removesuffix(" d")


def _yes(done: bool | None) -> str:
    return "—" if done is None else ("yes" if done else "no")


def _files(cdoc: CompareDoc, prior: bool, current: bool) -> str:
    """The two FILE cells a compared row ends with (LODESTAR 2.6, :data:`SCHEDULE_HEADERS`): the
    file each side of the row is in, an em dash where it has no such side."""
    return _td(cdoc.prior_source if prior else "—") + _td(cdoc.current_source if current else "—")


def _pushed(traced: bool, pushed: dict[str, tuple[str, str]], status: str, uid: str) -> str:
    """The two cells a pair of schedules' row ends with (LODESTAR 2.7, item 2:
    :data:`PUSH_HEADERS`): the Unique IDs that pushed a SLIPPED task and, where none did, why —
    an em dash where a cell has nothing to say; nothing at all for a pair with a list in it."""
    if not traced:
        return ""
    cells = pushed.get(uid, ("", "")) if status == SLIPPED else ("", "")
    return "".join(_td(cell or "—") for cell in cells)


def _compare_rows(cdoc: CompareDoc, pushed: dict[str, tuple[str, str]] | None = None) -> str:
    """The compared rows as one table — with each row's Unique ID and what a matched task was
    called, and which swimlane it sat under, in the prior list when the lists carry ids.

    What two SCHEDULE documents add (LODESTAR 2.5, CONTRACT G34; a pair of lists keeps the table
    it had): a side derived from a schedule has no row column; with a driving-slack target set
    (whether or not the slide shows it: G38) each side's slack and the change follow, then a
    "Prior <label>" / "Current <label>" pair per field the CURRENT document selects."""
    ids = has_ids(cdoc)
    keep_prior = words(cdoc.prior_derived).row_column
    keep_current = words(cdoc.current_derived).row_column
    slack = has_slack(cdoc)
    fields = cdoc.extra_fields
    traced = traces_pushes(cdoc)
    pushed = push_cells(cdoc) if pushed is None else pushed

    def tail(r: CompareRow) -> str:
        cells = (
            _td(_days(r.prior_slack_days), True)
            + _td(_days(r.current_slack_days), True)
            + _td(_signed_days(r.slack_change_days), True)
            if slack
            else ""
        )
        was, now = dict(r.prior_extras), dict(r.current_extras)
        return (
            cells
            + "".join(_td(was.get(key) or "—") + _td(now.get(key) or "—") for key, _label in fields)
            + _files(cdoc, r.in_prior, r.in_current)
            + _pushed(traced, pushed, r.status, r.uid)
        )

    rows = "".join(
        "<tr>"
        + _td(r.lane)
        + _td(r.name)
        + f'<td class="ls-st ls-st-{r.status.replace(" ", "-")}">{_e(r.status)}</td>'
        + "".join(
            _td(v, True)
            for v in (
                _d(r.prior_start),
                _d(r.prior_finish),
                _d(r.current_start),
                _d(r.current_finish),
                _signed(r.start_delta_days),
                _signed(r.finish_delta_days),
                *((r.prior_row or "—",) if keep_prior else ()),
                *((r.current_row or "—",) if keep_current else ()),
            )
        )
        + _td(_yes(r.prior_complete))
        + _td(_yes(r.current_complete))
        + (
            _td(r.uid or "—", True) + _td(r.prior_name or "—") + _td(r.prior_lane or "—")
            if ids
            else ""
        )
        + tail(r)
        + "</tr>"
        for r in cdoc.rows
    )
    head = "".join(
        f"<th>{_e(h)}</th>"
        for h in (
            "Swimlane",
            "Item",
            "Status",
            "Prior start",
            "Prior finish",
            "Current start",
            "Current finish",
            "Start Δ",
            "Finish Δ",
            *(("Prior row",) if keep_prior else ()),
            *(("Current row",) if keep_current else ()),
            "Prior done",
            "Current done",
            *(("Unique ID", "Prior name", "Prior swimlane") if ids else ()),
            *(SLACK_HEADERS if slack else ()),
            *extras_headers(fields, cdoc.prior_extra_fields),
            *SCHEDULE_HEADERS,
            *(PUSH_HEADERS if traced else ()),
        )
    )
    more = (
        (
            ", and each task's Unique ID with the name and swimlane a matched task had in the "
            "PRIOR schedule"
            if cdoc.said.schedule
            else ", and each row's Unique ID with the name and swimlane a matched task had in "
            "the prior list"
        )
        if ids
        else ""
    )
    sheet_rows = {
        (True, True): "sheet rows, ",
        (True, False): "the prior list's sheet rows, ",
        (False, True): "the current list's sheet rows, ",
        (False, False): "",
    }[keep_prior, keep_current]
    note = slack_day_note(cdoc)
    added = (
        (
            "; then each side's driving slack to the target and its change, in working days"
            if slack
            else ""
        )
        + ("; then each selected field, prior and current" if fields else "")
        + "; then the file each side is in"
        + (
            "; then, for a slipped task, the Unique IDs of the predecessors that pushed it — or why "
            "none did"
            if traced
            else ""
        )
        + (f". {note}" if note else "")
        + ("" if traced else f". {NOT_SCHEDULES}")
    )
    return (
        '<table class="ls-table ls-table-wide">'
        f"<caption>Compared {'tasks' if cdoc.said.schedule else 'rows'} — prior and current "
        f"dates, deltas in calendar days, {sheet_rows}"
        f"completion{more}{_e(added)}</caption><thead><tr>{head}</tr></thead><tbody>{rows}"
        "</tbody></table>"
    )


def _change_log(
    full: CompareDoc, view: CompareDoc, pushed: dict[str, tuple[str, str]] | None = None
) -> str:
    """The CHANGE LOG table of the DATA drawer (ADR-0545) — the same rows the Polaris² page
    and the Excel export's "Change log" sheet list (``onepager_compare.change_log_rows``):
    ``full``'s, the comparison of the whole lists. ``view`` is the date window's part of it —
    read only to say, in the caption, how many entries the window keeps off the slide."""
    ids, entries = change_log_rows(full)
    # the same entries, for the file each side is in (``change_log_rows`` is the page's too)
    logged = change_log(full)
    sides = [(e.in_prior, e.in_current) for e in logged]
    # LODESTAR 2.7 (item 2): a pair of schedules' entries end with what pushed a slipped task
    traced = traces_pushes(full)
    pushed = push_cells(full) if pushed is None else pushed
    why = [_pushed(traced, pushed, e.status, e.uid) for e in logged]
    scope = change_log_scope(full, view)
    # a side derived from a schedule has no sheet row to name (CONTRACT G34)
    keep_prior = words(full.prior_derived).row_column
    keep_current = words(full.current_derived).row_column
    body = (
        "".join(
            "<tr>"
            + (_td(uid, True) if ids else "")
            + _td(lane)
            + _td(name)
            + f'<td class="ls-st ls-st-{status.replace(" ", "-")}">{_e(status)}</td>'
            + _td(text)
            + (_td(was, True) if keep_prior else "")
            + (_td(now, True) if keep_current else "")
            + _files(full, *side)
            + cells
            + "</tr>"
            for (uid, lane, name, status, text, was, now), side, cells in zip(
                entries, sides, why, strict=True
            )
        )
        or f"<tr><td colspan={6 + ids + keep_prior + keep_current + 2 * traced}>"
        f"{_e(NO_CHANGES)}</td></tr>"
    )
    head = "".join(
        f"<th>{h}</th>"
        for h in (
            *(("Unique ID",) if ids else ()),
            "Swimlane",
            "Item",
            "Status",
            "Change",
            *(("Prior row",) if keep_prior else ()),
            *(("Current row",) if keep_current else ()),
            *SCHEDULE_HEADERS,
            *(PUSH_HEADERS if traced else ()),
        )
    )
    return (
        # not ``ls-table-wide``: that class holds every cell on one line, and a change's
        # sentence (a rename beside both dates) is meant to wrap inside the drawer
        "<table class=ls-table id=lsChangeLog>"
        "<caption>Change log — every compared item that is not plainly unchanged: what changed "
        f"between the prior {words(full.prior_derived).list} and the current one, moves in "
        "calendar days with both dates"
        f"{'. ' + _e(scope) if scope else ''}"
        f"</caption><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"
    )


def _notices(model: PageModel) -> str:
    return f"<div class=ls-notices id=lsNotices>{''.join(caveat(n) for n in model.notices)}</div>"


#: The seven matching rules of two Excel lists, read out of the v1 page's one copy
#: (``onepager_compare._RULES``) — Polaris²'s text, shown verbatim for a pair of Excel lists.
_RULE_PARAS: tuple[str, ...] = tuple(re.findall(r"<p>.*?</p>", _RULES, flags=re.S))

#: LODESTAR's own seven for a pair of SCHEDULES (LODESTAR 2.5, CONTRACT G30): the same seven
#: subjects, each as it is true of two schedules. Polaris²'s say "column B", "the list has no
#: calendar" and "The status column. Column F …" — all false of a schedule, which has no sheet,
#: carries its calendar and is complete at 100 %. The change log's paragraph is true of both and
#: is Polaris²'s own.
_SCHEDULE_RULE_PARAS: tuple[str, ...] = (
    "<p><b>The key.</b> Two schedules are matched by each task's <b>Unique ID</b> — MS "
    "Project's own number, which stays with a task whatever it is called, wherever it stands in "
    "its schedule and whatever swimlane its field names now; the order of the tasks never "
    "matters. A task whose Unique ID is in only one of the two schedules is <b>NEW</b> or "
    "<b>REMOVED</b>. Two tasks are never matched by name: one name under one swimlane with two "
    "Unique IDs is two tasks, and the page says so.</p>",
    "<p><b>A rename or a swimlane move.</b> It is <b>one item</b>: drawn once, under its "
    "CURRENT name and in its CURRENT swimlane, and the change is written in the change log — "
    "<i>renamed (was “the old name”)</i>, <i>swimlane was “the old swimlane”</i>.</p>",
    _RULE_PARAS[2],
    "<p><b>The unit.</b> Calendar days, always: a move is the number of days between the dates "
    "the two schedules store for a task. Any move of one day or more is a change; there is no "
    "threshold below which an item reads unchanged. Driving slack, where a target is set, is "
    "counted in working days of each schedule's own project calendar.</p>",
    "<p><b>Which schedule is prior.</b> Your choice at the two slots — never inferred from a "
    "file name. Swap them with one click if you dropped them the other way round.</p>",
    "<p><b>Complete.</b> A task its schedule holds at <b>100 %</b> complete is complete, and "
    "the slide draws a check beside its current shape; a task below 100 % is not.</p>",
    "<p><b>Logic links.</b> Only the links you add are drawn, between the items' CURRENT "
    "positions; a REMOVED item has none to join, and the schedules' own links are not drawn. A "
    "link keeps its items by their Unique ID — so it survives a rename, a swimlane move, a slip "
    "and next month's schedule; a link whose item is not on the slide is listed as not drawn, "
    "with the reason.</p>",
)
#: ... and what stands before Polaris²'s seven for a pair of one Excel list and one schedule:
#: the seven are then true of the LIST, and this says what is true of the schedule.
_MIXED_RULE_LEAD = (
    "<p><b>One list, one schedule.</b> The schedule's tasks carry MS Project's own Unique IDs — "
    "matched against the list's Unique ID column where it has one — and are complete at "
    "<b>100 %</b>; a schedule has no rows, no columns and no status column, and its dates are "
    "the ones it stores. What follows says how the Excel list is read and matched.</p>"
)
#: How to read a pair of schedules (:func:`compare_explainer`'s second text): Polaris²'s says a
#: check "means the status column marks it complete" and that moves are calendar days "because
#: the list carries no calendar" — both false of a schedule.
_SCHEDULE_PERCENT = "a number after a name is the CURRENT schedule's own % complete; "
_MIXED_PERCENT = "a number after a name is the % complete of a CURRENT schedule; "
_SCHEDULE_HOW = (
    "An arrow pointing right is a slip and one pointing left a pull-in; how far each moved is "
    "written in the CHANGE SUMMARY beside its swimlane (finish +N cal d) and in the change log, "
    "never beside the item. A ghost with no solid shape is REMOVED; a solid shape tagged NEW is "
    "new; an unchanged item is drawn once, solid, at its one date, with no ghost. A check "
    "beside a shape means its schedule holds it at 100 % complete; {percent}"
    "a thin dark arrow between two items is a logic link the "
    "operator drew. Moves are calendar days: the days between the "
    "dates the two schedules store. A task is matched by its Unique ID, so a renamed or "
    "re-homed task is one item under its current name and the change log says what it was "
    "called. Two tasks are never matched by name."
)
_MIXED_HOW = (
    "An arrow pointing right is a slip and one pointing left a pull-in; how far each moved is "
    "written in the CHANGE SUMMARY beside its swimlane (finish +N cal d) and in the change log, "
    "never beside the item. A ghost with no solid shape is REMOVED; a solid shape tagged NEW is "
    "new; an unchanged item is drawn once, solid, at its one date, with no ghost. A check "
    "beside a shape means the list's status column marks it complete, or the schedule holds it "
    "at 100 %; {percent}a thin dark arrow between two items is a logic link the operator drew. Moves are calendar days: the days between the two files' dates. Where the list has a Unique ID "
    "column a task is matched by its id, so a renamed or re-homed task is one item under its "
    "current name and the change log says what it was called; an item of the list with no "
    "usable id is matched by swimlane and name."
)


def rule_paras(said: Words) -> tuple[str, ...]:
    """The matching rules for the pair ``said`` is the words of: Polaris²'s seven, verbatim, for
    two Excel lists (or nothing loaded); LODESTAR's own seven for two schedules; for one of
    each, the lead that says what is true of the schedule, then Polaris²'s seven."""
    if said.schedule:
        return _SCHEDULE_RULE_PARAS
    return (_MIXED_RULE_LEAD, *_RULE_PARAS) if said.mixed else _RULE_PARAS


def compare_explainer(said: Words, percent: bool = True) -> tuple[str, str, str]:
    """LODESTAR's own "How to read this" — ``(what it shows, how to read it, why it matters)``
    — for the pair on the page (CONTRACT G30, G32). Two Excel lists: Polaris²'s three texts,
    the very object. A pair with a schedule in it: a NEW tuple — what it shows is Polaris²'s
    sentence with the pair and the check named as they are (so it follows the dates-at-the-bar
    switch with it), how to read it is LODESTAR's own, why it matters is Polaris²'s. While the
    slide hides its % complete (``percent`` false) nothing is said of the number."""
    if not (said.schedule or said.mixed):
        return COMPARE_EXPLAINER
    what, _how, why = COMPARE_EXPLAINER
    pair = "Two schedules" if said.schedule else "A One-Pager list and a schedule"
    check = (
        "what is 100 % complete"
        if said.schedule
        else "what the list's status column marks complete or the schedule holds at 100 %"
    )
    what = what.replace("Two One-Pager lists", pair, 1)
    what = what.replace("what the status column marks complete", check, 1)
    how, told = (
        (_SCHEDULE_HOW, _SCHEDULE_PERCENT) if said.schedule else (_MIXED_HOW, _MIXED_PERCENT)
    )
    return what, how.format(percent=told if percent else ""), why


def _pair_words(st: OnePagerSession) -> Words:
    """The words of whatever the two Compare slots hold (an empty slot says nothing)."""
    held = [d.derived for d in (st.onepager_prior, st.onepager_current) if d is not None]
    return words(*held)


def _compare_extras(st: OnePagerSession, model: PageModel) -> str:
    said = _pair_words(st)
    matched = (
        "How the two schedules are matched"
        if said.schedule
        else "How the list and the schedule are matched"
        if said.mixed
        else "How the two lists are matched"
    )
    rules = (
        f"<details class=ls-rules id=lsRules><summary class=ls-kicker>{matched}"
        f"</summary>{''.join(rule_paras(said))}</details>"
    )
    cdoc, _omitted = onepager_compare_view(st)
    if model.kind != "slide" or cdoc is None:
        return rules
    ids = has_ids(cdoc)
    head = "".join(
        f"<th>{h}</th>"
        for h in (
            "Swimlane",
            "Slipped",
            "Pulled in",
            "Start moved",
            "Unchanged",
            "New",
            "Removed",
            "Ambiguous",
            "Complete",
            "Worst slip",
            "cal d",
            # tasks followed by their Unique ID through a rename / a swimlane change (ADR-0545)
            *(("Renamed", "Swimlane changed") if ids else ()),
        )
    )

    def row(s: Any, total: bool = False) -> str:
        cells = "".join(
            _td(v, True)
            for v in (
                s.slipped,
                s.pulled_in,
                s.start_moved,
                s.unchanged,
                s.new,
                s.removed,
                s.ambiguous,
                s.complete,
            )
        )
        days = f"+{s.worst_slip_days}" if s.worst_slip_days else "—"
        more = _td(s.renamed, True) + _td(s.rehomed, True) if ids else ""
        return (
            f"<tr{' class=is-total' if total else ''}>{_td(s.lane)}{cells}"
            f"{_td(s.worst_slip_name or '—')}{_td(days, True)}{more}</tr>"
        )

    body = "".join(row(s) for s in cdoc.lanes) + row(cdoc.totals, True)
    what, how, why = compare_explainer(cdoc.said, percent_on(st, "compare"))
    return (
        "<div class=ls-cmp-extras>"
        '<div class=ls-card style="overflow:auto"><div class="ls-card-head ls-kicker">'
        "Per-swimlane summary · calendar days</div>"
        f'<table class="ls-table ls-table-wide"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
        '<div class="ls-card ls-card-pad"><div class=ls-kicker>How to read this</div>'
        f"<p><b>What it shows.</b> {_e(what)}</p><p><b>How to read it.</b> {_e(how)}</p>"
        f"<p><b>Why it matters.</b> {_e(why)}</p></div></div>{rules}"
    )


def main_region(st: OnePagerSession, model: PageModel, history: History, today: dt.date) -> str:
    """The MAIN column's HTML (the region the script swaps)."""
    chosen = st.onepager_today is not None
    parts = []
    if model.kind == "slide":
        parts += [
            _hud(model),
            _scrubber(
                model, today, chosen, model_status=page_status_date(st, model.page) is not None
            ),
        ]
    parts.append(_history_panel(history))
    parts.append(_banner(model))
    if model.kind in ("empty", "unusable"):
        parts.append(_empty(model, program_of(st)))
    else:
        # the toolbar's words are the page's documents' (a schedule's speak of tasks)
        doc = st.onepager
        said = (
            _pair_words(st) if model.page == "compare" else words(*([doc.derived] if doc else []))
        )
        parts.append(_panel(model, said))
        parts.append(_data_drawer(st, model))
    parts.append(_notices(model))
    if model.page == "compare":
        parts.append(_compare_extras(st, model))
    return "".join(p for p in parts if p)


# ── the RAIL ───────────────────────────────────────────────────────────────────────────────────


def _sec(title: str, body: str, *, tour: str = "", count: str = "", attrs: str = "") -> str:
    head = f"<div class=ls-kicker>{_e(title)}</div>"
    if count:
        head = f"<div class=ls-sec-head>{head}<span class=ls-count>{_e(count)}</span></div>"
    t = f" data-tour={tour}" if tour else ""
    return f"<section class=ls-sec{t}{attrs}>{head}{body}</section>"


def _log(history: History) -> str:
    labels = history.labels()
    n = len(labels)
    if labels:
        items = "".join(
            f"<li><span class=ls-log-n>{n - i}</span><span>{_e(x)}</span></li>"
            for i, x in enumerate(labels)
        )
        body = f"<ol class=ls-log id=lsLog>{items}</ol>"
    else:
        body = "<div class=ls-log-empty id=lsLog>Every change lands here. ⌘Z steps back.</div>"
    return _sec("Session log · undo any step", body, count=str(n))


def _layout_pick(sid: str) -> str:
    return select_html(
        "layout",
        ((v, label) for v, label in LAYOUT_OPTIONS),
        value="auto",
        label="Excel layout",
        sid=sid,
    )


def _list_card(st: OnePagerSession) -> str:
    """The Timeline's file card: one per schedule a Timeline of SEVERAL draws from (LODESTAR
    2.7, item 9), each with its own Remove; else the one list's or schedule's card; ``""`` with
    nothing loaded."""
    doc = st.onepager
    parts = timeline_parts(st) if holds_parts(st) else ()
    if parts:
        return _part_cards(parts)
    if doc is None:
        return ""
    lanes = len({it.lane for it in doc.items})
    said = _card_said(doc)
    read_with = _read_with(doc)
    return (
        f'<div class=ls-file>{icon("file-spreadsheet", 20)}<div style="min-width:0;flex:1">'
        f"<div class=ls-file-name data-no-i18n>{_e(doc.source)}</div>"
        f"<div class=ls-file-sub>{said or f'{len(doc.items)} items · {lanes} swimlanes'}"
        f"{'' if said else _e(uid_card(doc))}</div>"
        + (f"<div class=ls-file-sub data-no-i18n>{_e(read_with)}</div>" if read_with else "")
        + "</div></div>"
    )


def _drop_form(st: OnePagerSession) -> str:
    """The Timeline's drop zone — a real upload form (``#lsDrop``), the layout choice and the
    template; its invitation says both kinds of file (CONTRACT D5), and a schedule that stands
    in the slot is called a schedule."""
    doc = st.onepager
    parts = timeline_parts(st) if holds_parts(st) else ()
    verb = (
        "Drop the Excel list, or a schedule (.mpp or .xml), here, or"
        if doc is None
        else "Replace the schedules — drop a schedule or a workbook here, or"
        if parts
        else "Replace the schedule — drop a schedule or a workbook here, or"
        if words(doc.derived).schedule
        else "Replace the list — drop a workbook or a schedule here, or"
    )
    return (
        '<form class=ls-drop id=lsDrop data-ls-drop=list action="/onepager/upload" method=post '
        'enctype="multipart/form-data">'
        f"<span>{verb}</span>"
        '<input type=file name=file accept=".xlsx,.mpp,.xml" id=lsFile class=ls-file-input>'
        '<div class=ls-row style="justify-content:center">'
        '<label for=lsFile class="aismat-btn aismat-btn--secondary aismat-btn--sm" data-ls-choose=list>'
        f"{icon('upload', 14)}<span>Choose a file</span></label>"
        + button("Upload", variant="primary", size="sm", kind="submit", attrs=" data-ls-nojs")
        + "</div>"
        f"{_layout_pick('lsLayout')}"
        '<a href="/export/xlsx/onepager-template" download>Download the template</a>'
        "</form>"
    )


def _example_form(page: str) -> str:
    """ "Load the example list" (or pair) — the other way in while nothing is loaded."""
    base, label = (
        ("/onepager-compare", "Load the example pair")
        if page == "compare"
        else ("/onepager", "Load the example list")
    )
    return (
        f'<form action="{base}/example" method=post class=ls-inline>'
        + button(
            label, variant="ghost", size="sm", left="play", kind="submit", attrs=" data-ls-example"
        )
        + "</form>"
    )


def _list_waits(st: OnePagerSession) -> bool:
    """The Timeline's schedule waits for its swimlane field or its include flag (REQUIRED)."""
    doc = st.onepager
    return doc is not None and words(doc.derived).schedule and _mapped(doc) is None


def _list_section(st: OnePagerSession) -> str:
    """The side panel's ``1 · The list`` (LODESTAR 2.8, item 12: REQUIRED fields only) — the
    drop zone and the example while the Timeline draws nothing; the schedule's fields card while
    its swimlane field or include flag is not chosen; ``""`` once both are satisfied (every
    other control is in a menu or a pane)."""
    if timeline_doc(st) is None:
        return _sec(
            "1 · The list",
            f"{_drop_form(st)}<div class=ls-row>{_example_form('timeline')}</div>",
            tour="drop",
        )
    doc = st.onepager
    if doc is not None and _list_waits(st):
        parts = timeline_parts(st) if holds_parts(st) else ()
        return _sec("1 · The list", _schedule_card(doc, "list", parts=parts))
    return ""


def _open_timeline(st: OnePagerSession) -> str:
    """File ▸ Open (the pane): the file card(s), the drop zone that REPLACES what the Timeline
    draws — unless the side panel holds it (nothing drawn) — and "Add another schedule"."""
    in_rail = timeline_doc(st) is None
    body = _list_card(st) + ("" if in_rail else _drop_form(st)) + _add_schedule(st)
    return _sec("Open a list or a schedule", body, tour="" if in_rail else "drop") if body else ""


def _columns_timeline(st: OnePagerSession) -> str:
    """Data ▸ Excel columns (the pane): a schedule's fields card once its swimlane field and
    include flag are chosen (the extra Excel columns, the tasks left out); an Excel list's one
    plain line; ``""`` with nothing loaded or while the card is the side panel's."""
    doc = st.onepager
    if doc is None or _list_waits(st):
        return ""
    if words(doc.derived).schedule:
        parts = timeline_parts(st) if holds_parts(st) else ()
        return _sec("Excel columns", _schedule_card(doc, "list", parts=parts))
    return _sec("Excel columns", _plain_line(_FIELD_OPTIONS, _EXCEL_PAGE_LINE))


def _slot_form(slot: str, doc: Any) -> str:
    """One Compare slot's upload form (``#lsSlotPrior`` / ``#lsSlotCurrent``) — the page never
    guesses which list is which."""
    sid = f"lsFile{slot.capitalize()}"
    return (
        f"<form class=ls-slot data-ls-drop={slot} id=lsSlot{slot.capitalize()} "
        'action="/onepager-compare/upload" method=post enctype="multipart/form-data">'
        f"<input type=hidden name=slot value={slot}>"
        f'<input type=file name=file accept=".xlsx,.mpp,.xml" id={sid} class=ls-file-input>'
        f"<div class=ls-slot-head><b>{slot.upper()}</b><span class=ls-row>"
        f'<label for={sid} class="aismat-btn aismat-btn--secondary aismat-btn--sm" data-ls-choose={slot}>'
        f"{icon('upload', 14)}<span>Choose</span></label>"
        + button("Upload", variant="primary", size="sm", kind="submit", attrs=" data-ls-nojs")
        + "</span></div>"
        f"<div class=ls-slot-info data-no-i18n>{_e(_slot_info(doc))}</div>"
        f"{_layout_pick(f'lsLayout{slot.capitalize()}')}"
        "</form>"
    )


def _pair(st: OnePagerSession) -> tuple[tuple[str, Any], tuple[str, Any]]:
    return (("prior", st.onepager_prior), ("current", st.onepager_current))


def _slot_waits(doc: Any) -> bool:
    """A Compare slot's schedule waits for its swimlane field or include flag (REQUIRED)."""
    return doc is not None and words(doc.derived).schedule and _mapped(doc) is None


_DROP_HINT = (
    "<div class=ls-fine>Drop onto a slot — the page never guesses which list is PRIOR.</div>"
    "<div class=ls-warnline id=lsDropHint hidden role=alert></div>"
)
_TEMPLATE_LINK = (
    '<a href="/export/xlsx/onepager-template" download style="font-size:12px">'
    "Download the template</a>"
)


def _two_lists_section(st: OnePagerSession) -> str:
    """The side panel's ``1 · The two lists`` (item 12: REQUIRED fields only) — both slots'
    upload forms and the example while a slot is empty, each with its schedule's card when that
    card waits; the waiting cards alone once both slots hold a file; ``""`` once every field is
    chosen. A slot's card is a SIBLING of its upload form (a form in a form is dropped by the
    browser)."""
    pair = _pair(st)
    other = dict(pair)
    if any(doc is None for _slot, doc in pair):
        slots = ""
        for slot, doc in pair:
            slots += _slot_form(slot, doc)
            if _slot_waits(doc):
                slots += _schedule_card(doc, slot, other["current" if slot == "prior" else "prior"])
        return _sec(
            "1 · The two lists",
            f"{slots}<div class=ls-row>{_example_form('compare')}</div>{_DROP_HINT}{_TEMPLATE_LINK}",
            tour="drop",
        )
    cards = "".join(
        _schedule_card(doc, slot, other["current" if slot == "prior" else "prior"])
        for slot, doc in pair
        if _slot_waits(doc)
    )
    return _sec("1 · The two lists", cards) if cards else ""


def _open_compare(st: OnePagerSession) -> str:
    """File ▸ Open (the pane) on Compare: both slots' upload forms — unless the side panel holds
    them (a slot is empty)."""
    pair = _pair(st)
    if any(doc is None for _slot, doc in pair):
        return ""
    slots = "".join(_slot_form(slot, doc) for slot, doc in pair)
    return _sec("Open the PRIOR and CURRENT", f"{slots}{_DROP_HINT}{_TEMPLATE_LINK}", tour="drop")


def _columns_compare(st: OnePagerSession) -> str:
    """Data ▸ Excel columns (the pane) on Compare: each schedule's card once its fields are
    chosen, and the plain lines of what an Excel list cannot choose (ruling 15)."""
    pair = _pair(st)
    other = dict(pair)
    any_schedule = any(d is not None and words(d.derived).schedule for _slot, d in pair)
    body = ""
    for slot, doc in pair:
        if doc is not None and words(doc.derived).schedule and not _slot_waits(doc):
            body += _schedule_card(doc, slot, other["current" if slot == "prior" else "prior"])
        elif doc is not None and not words(doc.derived).schedule and any_schedule:
            body += _plain_line(_FIELD_OPTIONS, _EXCEL_SLOT_LINE)
    if not any_schedule and any(d is not None for _slot, d in pair):
        # a page of Excel lists says ONCE what a .mpp would add (the operator's ruling 15)
        body += _plain_line(f"{_FIELD_OPTIONS} {_SLACK_OPTIONS}", _EXCEL_PAIR_LINE)
    return _sec("Excel columns", body) if body else ""


#: What "Add another schedule" says under its drop zone (LODESTAR 2.7, item 9; default words).
_ADD_FINE = (
    f"It uses this Timeline's swimlane field and include flag. Up to {MAX_PARTS} schedules; "
    "each task keeps its file's name in ▦ DATA and the Excel export."
)
_ADD_FULL = f"{MAX_PARTS} schedules are drawn — remove one to add another."


def _add_schedule(st: OnePagerSession) -> str:
    """ "Add another schedule" — a drop zone of its own (a real upload form posting ``add=1``)
    under the fields card, while the Timeline draws a schedule whose swimlane field and include
    flag are chosen; at :data:`MAX_PARTS` schedules one plain line instead. ``""`` otherwise:
    the list slot's own drop zone REPLACES what the Timeline draws, as it always did."""
    parts = timeline_parts(st)
    mapping = st.onepager.mapping if st.onepager is not None else None
    if not parts or mapping is None or not (mapping.lane and mapping.include):
        return ""
    if len(parts) >= MAX_PARTS:
        return _plain_line("add-schedule", _ADD_FULL)
    return (
        '<form class=ls-drop id=lsDropAdd data-ls-drop=add action="/onepager/upload" method=post '
        'enctype="multipart/form-data">'
        "<input type=hidden name=add value=1>"
        "<span>Add another schedule — drop a .mpp or .xml here, or</span>"
        '<input type=file name=file accept=".mpp,.xml" id=lsFileAdd class=ls-file-input>'
        '<div class=ls-row style="justify-content:center">'
        '<label for=lsFileAdd class="aismat-btn aismat-btn--secondary aismat-btn--sm" data-ls-choose=add>'
        f"{icon('upload', 14)}<span>Add a schedule</span></label>"
        + button("Upload", variant="primary", size="sm", kind="submit", attrs=" data-ls-nojs")
        + "</div>"
        f"<div class=ls-fine>{_e(_ADD_FINE)}</div>"
        "</form>"
    )


def _part_cards(parts: Sequence[Part]) -> str:
    """One file card per schedule a Timeline of several draws from: its shown name, its own line
    (:func:`card_line`), the converter that read it while it is held, and a Remove of its own —
    ONE form per schedule, posting its stable number."""
    names = shown_names(part.doc.source for part in parts)
    out = ""
    for part, name in zip(parts, names, strict=True):
        read_with = _read_with(part.doc)
        out += (
            f"<div class=ls-file data-ls-part={part.ordinal}>{icon('file-spreadsheet', 20)}"
            '<div style="min-width:0;flex:1">'
            f"<div class=ls-file-name data-no-i18n>{_e(name)}</div>"
            f"<div class=ls-file-sub>{_e(card_line(part.doc))}</div>"
            + (f"<div class=ls-file-sub data-no-i18n>{_e(read_with)}</div>" if read_with else "")
            + "</div>"
            '<form action="/onepager/parts" method=post class=ls-inline>'
            "<input type=hidden name=action value=remove>"
            f"<input type=hidden name=part value={part.ordinal}>"
            + button(
                "Remove",
                variant="ghost",
                size="sm",
                kind="submit",
                attrs=f' aria-label="Remove {_e(name)} from the Timeline"',
            )
            + "</form></div>"
        )
    return out


def _card_said(doc: OnePagerDoc) -> str:
    """A SCHEDULE's line on the Timeline's file card, escaped — ``""`` for an Excel list, whose
    card says its items, its swimlanes and the column its Unique IDs were read from."""
    return _e(card_line(doc)) if words(doc.derived).schedule else ""


def _read_with(doc: OnePagerDoc) -> str:
    """Which ``.mpp`` converter read the document's schedule — its folder and its class file's
    SHA-256 (lane CONV, R-139 D4 (a)) — while that schedule is HELD; ``""`` for an Excel list,
    an ``.xml``, a document restored from an export and one whose schedule was let go: like the
    unshaded notice, the page says only what the schedule it holds says. Plain text (the caller
    escapes it); page-only — no export, record or document note ever carries it."""
    held = doc.schedule
    if held is None or held.converted_by is None:
        return ""
    path, sha = held.converted_by
    return mpp_bridge.Converter(path, sha).said()


def _slot_info(doc: Any) -> str:
    if doc is None:
        return "Nothing loaded yet."
    if words(doc.derived).schedule:
        # a schedule has no column B, no status column and no skipped rows: its own line — and,
        # read from a .mpp and held, the converter that read it
        read_with = _read_with(doc)
        return f"{slot_line(doc)} {read_with}" if read_with else slot_line(doc)
    done = sum(1 for it in doc.items if it.complete)
    column = (
        f"column {doc.status_column}: {done} complete"
        if doc.completion and doc.status_column
        else "no status column"
    )
    older = " · older layout" if doc.layout == "date-status" and doc.layout_note else ""
    skipped = f" · {len(doc.problems)} row(s) skipped" if doc.problems else ""
    # the matching mode starts here: a list that carries the Unique-ID column says so
    # (ADR-0545) — and says so when the column is there with no id in it
    return (
        f"Loaded {doc.source} · {len(doc.items)} item(s){uid_card(doc)} · {column}{older}{skipped}."
    )


def drawn_lanes(deck: Deck | None) -> list[tuple[str, int]]:
    """Every swimlane the deck draws, once, in deck order: ``(name, default colour)`` — its
    FIRST spelling (a later page's part without :data:`~.onepager.CONTINUED`) and the colour it
    draws in when none is chosen, its deck index modulo :data:`~.onepager.LANE_COLORS`."""
    seen: dict[int, str] = {}
    for page in deck.pages if deck is not None else ():
        for lane in page.lanes:
            if lane.index not in seen:
                seen[lane.index] = lane.name.removesuffix(CONTINUED)
    return [(name, index % LANE_COLORS) for index, name in sorted(seen.items())]


#: The two things a swimlane's looks are chosen by, each named for WHAT it colours and offered in a
#: pane of its own (LODESTAR 2.8.1, R-A192-14, the operator's words: "They are two different
#: things"): the pane's title — its Format entry is it and an ellipsis —, the heading row's second
#: column, the one line under the title and the reset. Default words, the operator's to change.
GROUNDS_WORDS = (
    "Swimlane background colour",
    "Background colour",
    "The colour behind each swimlane, on both pages and in every export. Its bars and milestones "
    "do not change.",
    "Default background colours",
)
COLOURS_WORDS = (
    "Bar and milestone colour",
    "Bar and milestone colour",
    "The colour of each swimlane's bars and milestones, and of its left edge, on both pages and in "
    "every export. A swimlane's light tint follows it.",
    "Default bar and milestone colours",
)


def _lanes_form(
    model: PageModel,
    action: str,
    ident: str,
    words: tuple[str, str, str, str],
    select: Callable[[int, str, int], str],
) -> str:
    """One of those two panes' form: the line that says what it colours, ONE heading row, then a
    row per swimlane drawn — its name, the real label of its one list (``select``: its number,
    name and default colour) — and Apply (with scripting off; a choice commits at once with it on)
    and the reset, which clears this form's choices alone, on both pages. ``""`` with no swimlane
    drawn. A plain form: it works with scripting off."""
    lanes = drawn_lanes(model.deck)
    if not lanes:
        return ""
    _title, column, line, reset = words
    rows = "".join(
        f'<input type=hidden name=lane{n} value="{_e(name)}">' + select(n, name, default)
        for n, (name, default) in enumerate(lanes, start=1)
    )
    return (
        f'<form action="{PAGES[model.page][0]}/{action}" method=post class="ls-form ls-lanes" '
        f"id={ident}><div class=ls-fine>{_e(line)}</div>"
        f"<div class=ls-lanes-head><span>Swimlane</span><span>{_e(column)}</span></div>"
        + rows
        + "<div class=ls-row>"
        + button(
            "Apply",
            variant="secondary",
            size="sm",
            kind="submit",
            attrs=" name=action value=apply data-ls-nojs",
        )
        + button(
            reset,
            variant="ghost",
            size="sm",
            kind="submit",
            attrs=" name=action value=default",
        )
        + "</div></form>"
    )


def _grounds_form(st: OnePagerSession, model: PageModel) -> str:
    """The colour BEHIND each swimlane (LODESTAR 2.8.1): the light tint of its bar colour — no
    choice —, White or Grey."""
    chosen = ground_choices(st)
    return _lanes_form(
        model,
        "grounds",
        "lsGrounds",
        GROUNDS_WORDS,
        lambda n, name, _default: select_html(
            f"ground{n}",
            [("", "Light tint of its bar colour")] + [(g, g) for g in LANE_GROUND_NAMES],
            value=chosen.get(colour_key(name), ""),
            label=name,
            sid=f"lsGround{n}",
            attrs=" data-ls-auto data-no-i18n",
        ),
    )


def _colours_form(st: OnePagerSession, model: PageModel) -> str:
    """The colour of each swimlane's bars and milestones (LODESTAR 2.8, item 11): one of the ten
    named colours; "Default (…)" is no choice, the colour its place gives it."""
    chosen = lane_choices(st)
    return _lanes_form(
        model,
        "colours",
        "lsColours",
        COLOURS_WORDS,
        lambda n, name, default: select_html(
            f"colour{n}",
            [("", f"Default ({LANE_COLOUR_NAMES[default]})")] + [(c, c) for c in LANE_COLOUR_NAMES],
            value=(
                LANE_COLOUR_NAMES[chosen[colour_key(name)]] if colour_key(name) in chosen else ""
            ),
            label=name,
            sid=f"lsColour{n}",
            attrs=" data-ls-auto data-no-i18n",
        ),
    )


def _manual_section(st: OnePagerSession, model: PageModel) -> str:
    """Items added by hand (LODESTAR 2.8, item 8) — the Timeline's only: a plain form to add a
    task or a milestone (its name, its kind, its dates, a swimlane the slide draws or a new one,
    drawn last), each one held listed with its own Remove, "Remove all added by hand", and the
    switch of the mark (a dashed outline and one legend entry). Every one a plain form: it works
    with scripting off, and lands back here (``#lsManual``)."""
    hand = tuple(getattr(st, "onepager_manual", ()) or ())
    lanes = [name for name, _colour in drawn_lanes(model.deck)]
    add = (
        '<form action="/onepager/manual" method=post class=ls-form id=lsManual>'
        "<input type=hidden name=action value=add>"
        "<div class=ls-fine>Add a task or a milestone by hand — the slide re-flows to hold "
        "it, and marks it as added by hand.</div>"
        + input_html(
            "name",
            label="Name",
            sid="lsHandName",
            attrs=(
                f" maxlength={HAND_NAME_MAX} autocomplete=off spellcheck=false"
                " writingsuggestions=false"
            ),
        )
        + select_html(
            "kind",
            [("task", "Task"), ("milestone", "Milestone")],
            value="task",
            label="Kind",
            sid="lsHandKind",
        )
        + "<div class=ls-grid2>"
        + input_html("start", label="Start", kind="date", sid="lsHandStart", mono=True)
        + input_html("finish", label="Finish (a task)", kind="date", sid="lsHandFinish", mono=True)
        + "</div>"
        + (
            select_html(
                "lane",
                [("", "New swimlane (below)")] + [(name, name) for name in lanes],
                label="Swimlane",
                sid="lsHandLane",
                attrs=" data-no-i18n",
            )
            if lanes
            else ""
        )
        + input_html(
            "newlane",
            label="New swimlane — drawn last",
            sid="lsHandNewLane",
            attrs=(
                f" maxlength={HAND_NAME_MAX} autocomplete=off spellcheck=false"
                " writingsuggestions=false"
            ),
        )
        + "<div class=ls-row>"
        + button("Add", variant="secondary", size="sm", kind="submit")
        + "</div></form>"
    )
    held = "".join(
        '<li class=ls-hand-item><form action="/onepager/manual" method=post class=ls-inline>'
        f"<input type=hidden name=action value=remove><input type=hidden name=key value={it.key}>"
        f"<span data-no-i18n>{_e(it.lane)} · {_e(it.name)} ({_e(item_when(it))})</span>"
        + icon_button("x", f"Remove the item added by hand {it.name}", kind="submit")
        + "</form></li>"
        for it in hand
    )
    listed = (
        f"<ul class=ls-hand-list>{held}</ul>"
        '<form action="/onepager/manual" method=post class=ls-inline>'
        + button(
            "Remove all added by hand",
            variant="ghost",
            size="sm",
            kind="submit",
            attrs=" name=action value=clear",
        )
        + "</form>"
        if hand
        else ""
    )
    shown = hand_mark(st)
    mark = (
        '<form action="/onepager/manual" method=post class=ls-form id=lsHandMark>'
        "<input type=hidden name=action value=mark>"
        f"<div class=ls-fine>The added-by-hand mark is {'shown' if shown else 'hidden'} on the "
        "slide, the PowerPoint and the PDF; the export's record, the DATA table and Excel always "
        "mark these items.</div>"
        + button(
            "Hide the mark" if shown else "Show the mark",
            variant="ghost",
            size="sm",
            kind="submit",
            attrs=f" name=mark value={'off' if shown else 'on'}",
        )
        + "</form>"
    )
    count = str(len(hand)) if hand else ""
    return _sec("Added by hand", add + listed + mark, count=count, attrs=" id=lsHand")


def _links_section(st: OnePagerSession, model: PageModel) -> str:
    """Edit ▸ Logic links (a pane since LODESTAR 2.8, item 12) — the pick (two selects the slide's clicks and drags fill), the type, Add,
    the last link message, and every link made with its state and its own Remove."""
    compare = model.page == "compare"
    base = PAGES[model.page][0]
    linkable = linkable_rows(st) if compare else linkable_items(st)
    links = st.onepager_compare_links if compare else st.onepager_links
    drawn = _drawn(model.deck)
    lanes = linkable_row_lanes(st) if compare else linkable_lanes(st)
    # where each item stands, in its document's words: a sheet row — a schedule's Unique ID
    places = linkable_row_places(st) if compare else linkable_places(st)
    opts = [("", "— pick an item —")] + [
        (k, option_label(label, row, lanes.get(k, ""), places.get(k, "")))
        for k, label, row in linkable
    ]
    titles = {k: label for k, label, _row in linkable}
    kinds = "".join(
        f'<label class="aismat-tab{" aismat-tab--active" if k == "FS" else ""}" title="{_e(LINK_NAMES[k])}">'
        f"<input type=radio name=kind value={k}{' checked' if k == 'FS' else ''} class=ls-kind-select>{k}</label>"
        for k in LINK_TYPES
    )
    msg = ""
    if model.links_msg is not None:
        text, error = model.links_msg
        msg = (
            f'<div class="ls-msg{" is-error" if error else ""}" '
            f"role={'alert' if error else 'status'} id=lsLinksMsg>{_e(text)}</div>"
        )
    form = (
        f'<form action="{base}/links" method=post class=ls-form id=lsLinkForm>'
        "<input type=hidden name=action value=add>"
        + select_html(
            "pred",
            opts,
            label="From (predecessor)",
            sid="lsFrom",
            titles=titles,
            attrs=" data-no-i18n",
        )
        + select_html(
            "succ", opts, label="To (successor)", sid="lsTo", titles=titles, attrs=" data-no-i18n"
        )
        + f'<div class="aismat-tabs ls-kind" role=radiogroup aria-label="Link type" id=lsKind>{kinds}</div>'
        + f"<div class=ls-helper id=lsLinkHint aria-live=polite><span id=lsKindName>{_e(LINK_NAMES['FS'])}</span> · <span id=lsHintText>{_e(HINT_NONE)}</span></div>"
        + button(
            "Add logic link",
            size="sm",
            left="link-2",
            full=True,
            kind="submit",
            attrs=" id=lsAddLink",
        )
        + "</form>"
    )
    rows = ""
    for ln in links:
        on = (ln.pred, ln.succ, ln.kind) in drawn
        what = f"{ln.pred_label} → {ln.succ_label} ({ln.kind})"

        rows += (
            f'<li class=ls-link data-pred="{_e(ln.pred)}" data-succ="{_e(ln.succ)}" data-kind="{_e(ln.kind)}">'
            f'<span class=ls-chip title="{_e(LINK_NAMES.get(ln.kind, ln.kind))}">{_e(ln.kind)}</span>'
            f'<div class=ls-link-what><div data-no-i18n title="{_e(what)}">{_e(item_name(ln.pred_label))} → {_e(item_name(ln.succ_label))}</div>'
            f'<div class="ls-link-state{"" if on else " is-off"}">{"drawn" if on else "not drawn"}</div></div>'
            f'<form action="{base}/links" method=post class=ls-inline>'
            "<input type=hidden name=action value=remove>"
            f'<input type=hidden name=pred value="{_e(ln.pred)}"><input type=hidden name=succ value="{_e(ln.succ)}">'
            f'<input type=hidden name=kind value="{_e(ln.kind)}">'
            + icon_button("x", f"Remove the logic link {what}", kind="submit")
            + "</form></li>"
        )
    listing = ""
    if rows:
        listing = (
            f"<ul class=ls-links id=lsLinks>{rows}</ul>"
            f'<form action="{base}/links" method=post class=ls-inline><input type=hidden name=action value=clear>'
            + button("Remove all links", variant="ghost", size="sm", kind="submit")
            + "</form>"
        )
    return _sec(
        "Logic links", form + msg + listing, tour="links", count=f"{len(links)} of {MAX_LINKS}"
    )


#: The risk register's columns, stated once (ADR-0544).
RISK_COLUMNS_HELP = (
    "<b>A</b> the swimlane name, <b>B</b> the risk, <b>C</b> the potential impact in days "
    "(<code>30</code>, <code>30 d</code>, <code>6 wk</code>, <code>2 mo</code> — anything else "
    "is kept as typed), <b>D</b> the probability — <b>High</b>, <b>Medium</b> or <b>Low</b> — "
    "and <b>E</b> the date of occurrence. With a header row the columns may stand in any order. "
    "A risk is drawn in its swimlane at its date as a triangle — red, amber or green by its "
    "probability — labelled RISK, its name, its date and its impact; it is never a task or a "
    "milestone, and never a link's end."
)


def _risks_section(st: OnePagerSession, page: str) -> str:
    """Risks (optional) — the register's card, its drop zone, Clear, the template (ADR-0544).
    ONE register for both pages; the section stands on each."""
    base = PAGES[page][0]
    register: RiskDoc | None = st.onepager_risks
    card = ""
    if register is not None:
        counts = {p: 0 for p in PROB_NAMES}
        for r in register.risks:
            counts[r.prob] = counts.get(r.prob, 0) + 1
        by_prob = " · ".join(f"{n} {PROB_NAMES.get(p, p)}" for p, n in counts.items() if n)
        skipped = f" · {len(register.problems)} row(s) skipped" if register.problems else ""
        card = (
            f'<div class=ls-file>{icon("triangle-alert", 20)}<div style="min-width:0;flex:1">'
            f"<div class=ls-file-name data-no-i18n>{_e(register.source)}</div>"
            f"<div class=ls-file-sub>{len(register.risks)} risk(s) · {_e(by_prob)}{skipped}</div>"
            "</div></div>"
        )
    verb = (
        "Replace the risks — drop a workbook here, or"
        if register
        else "Drop the risk register here, or"
    )
    clear = (
        f'<form action="{base}/risks" method=post class=ls-inline>'
        "<input type=hidden name=action value=clear>"
        + button("Clear risks", variant="ghost", size="sm", kind="submit")
        + "</form>"
        if register
        else ""
    )
    form = (
        f'<form class=ls-drop id=lsDropRisks data-ls-drop=risks action="{base}/risks/upload" '
        'method=post enctype="multipart/form-data">'
        f"<span>{verb}</span>"
        '<input type=file name=file accept=".xlsx" id=lsFileRisks class=ls-file-input>'
        '<div class=ls-row style="justify-content:center">'
        '<label for=lsFileRisks class="aismat-btn aismat-btn--secondary aismat-btn--sm" data-ls-choose=risks>'
        f"{icon('upload', 14)}<span>Choose a file</span></label>"
        + button("Upload", variant="primary", size="sm", kind="submit", attrs=" data-ls-nojs")
        + "</div>"
        '<a href="/export/xlsx/risks-template" download>Download the risk template</a>'
        "</form>"
    )
    help_ = (
        "<details><summary>What the risk register holds</summary>"
        f'<p style="margin:8px 0 0">{RISK_COLUMNS_HELP}</p></details>'
    )
    return _sec(
        "Risks (optional)", f"{card}{form}<div class=ls-row>{clear}</div>{help_}", tour="risks"
    )


#: Who verified that a PowerPoint re-save restores, and when — the operator, on their own
#: machine with real PowerPoint (2026-10-02; recorded in ADR-0544's addendum and the handoff).
#: It replaces "PowerPoint is unverified", which the copy said until LODESTAR 2.2 (ADR-0545).
#: A build session has no PowerPoint: this is the operator's observation, dated, not ours.
POWERPOINT_VERIFIED = "verified by the operator in PowerPoint, 2026-10-02"

#: What LibreOffice's export was MEASURED doing with a deck that carries a slide — a
#: measurement of the versions measured, and it NAMES them (ADR-0546). LODESTAR 2.2.0 said
#: "LibreOffice's export keeps the record and drops the alt text": true of 24.2, the one version
#: measured when it was written, and stale the day CI's runner moved to 26.2, which keeps both.
#: The record (the custom XML part) came back byte for byte from both; every shape's alt text
#: was gone from 24.2's re-save (CI run 36895548857, 2026-10-01; the build container's 24.2.7.2,
#: re-measured 2026-12-01 on a Timeline and a Compare deck) and kept by 26.2's (CI runs
#: 46635517998 and 46641128114, 2026-12-01, Ubuntu 26.04's 26.2.7.3). No version between the two
#: was measured. ``tests/reports/test_pptx_libreoffice_interop.py`` pins the behaviour to the
#: version; ``tests/lodestar/test_lodestar_surface_uid.py`` holds the versions named here to that
#: pin's two, and holds the README to this sentence. What was measured is LibreOffice headless
#: (``--convert-to pptx``), in a build session and on CI — never a person's File ▸ Save As.
LIBREOFFICE_MEASURED = (
    "LibreOffice's export, measured in versions 24.2 and 26.2, kept the record in both; 24.2 "
    "dropped the alt text and 26.2 kept it"
)


def _restore_section(page: str, program: Program) -> str:
    """Restore a slide — a drop zone for any file LODESTAR exported (ADR-0544): the slide,
    its dates, its logic links and its risks come back, on the page the export came from. What a
    restore does to the marking and the data date is said as it is."""
    base = PAGES[page][0]
    form = (
        f'<form class=ls-drop id=lsDropRestore data-ls-drop=restore action="{base}/restore/upload" '
        'method=post enctype="multipart/form-data">'
        "<span>Drop a PowerPoint, PDF or Excel file Marco exported, or</span>"
        '<input type=file name=file accept=".pptx,.pdf,.xlsx" id=lsFileRestore class=ls-file-input>'
        '<div class=ls-row style="justify-content:center">'
        '<label for=lsFileRestore class="aismat-btn aismat-btn--secondary aismat-btn--sm" data-ls-choose=restore>'
        f"{icon('upload', 14)}<span>Choose a file</span></label>"
        + button("Restore", variant="primary", size="sm", kind="submit", attrs=" data-ls-nojs")
        + "</div></form>"
        # what comes back, and no more (LODESTAR 2.10.1, ADR-0584): a file may raise the marking,
        # never lower it (R-105); an export made with no data date set holds none to bring back
        "<div class=ls-fine>The slide comes back as it was exported — its lists, title, dates, "
        "the data date you set, logic links and risks — and lands on the page it came from. "
        f"{_e(program.restore_marking)} An "
        f"export re-saved by PowerPoint restores ({POWERPOINT_VERIFIED}). A PowerPoint re-saved by "
        "another program restores only if that program kept the record or the alt text on its "
        f"shapes ({LIBREOFFICE_MEASURED}). A PDF saved from "
        "the browser's Print dialog carries no slide data.</div>"
    )
    return _sec("Restore a slide", form, tour="restore")


# ── a schedule's controls (LODESTAR 2.5, stage C; CONTRACT D5, the operator's ruling 15) ───────
# Every control is a plain form that works with scripting off: a select or a text box with ONE
# submit button, or a hidden field with ONE button whose own words say what it acts on — never a
# checkbox (a box and its hidden twin post one name twice, and the form door keeps the first).
# What the loaded files cannot do is HIDDEN, with one plain line in its place (``ls-plain``);
# what turns a state OFF or clears it stays wherever a document still holds it (G39).
# PAGE-ONLY, never in an export, the record, a log label or a print: a field's label in a
# picker, a left-out task's name, the name of a target that is not drawn (R-L1 (2)).

#: A schedule card's id by slot — where a ``mapping`` form post lands (``server._FIELDS_LANDING``).
_CARD_IDS = {"list": "lsFields", "prior": "lsFieldsPrior", "current": "lsFieldsCurrent"}
#: ``data-ls-stands-for`` of a line that stands for the card's options / the section's.
_FIELD_OPTIONS = "lane include add remove"
_SLACK_OPTIONS = "target-set show-on change-on"
_EXCEL_PAGE_LINE = "Load a .mpp to choose its swimlane field, its include flag and extra fields."
_EXCEL_PAIR_LINE = (
    "Load a .mpp to choose its swimlane field, its include flag and extra fields — and, with a "
    ".mpp in both slots, to see driving slack."
)
_EXCEL_SLOT_LINE = (
    "This is an Excel list: it has no fields to choose. Load a .mpp here to choose a swimlane "
    "field, an include flag and extra fields."
)
_NO_TEXT_FIELD = "This schedule has no Text1 to Text30 field to use as the swimlane."
_NO_FLAG_FIELD = (
    "This schedule has no Flag1 to Flag20 field, so nothing marks the tasks to draw. Set a flag in "
    "MS Project and load the file again."
)
_SIX_SHOWN = "Six Excel columns are added — remove one to add another."
_NEEDS_FILE = (
    "To change these fields or see the left-out names, drop the schedule's file here again."
)
_SLACK_ON_COMPARE = (
    "Driving slack is on the Compare page: load last month's and this month's .mpp there."
)
_SET_A_TARGET = "Set a target to show driving slack."
#: The most tasks the target picker lists (the lead's ruling L-b: 300) — past it, one line.
PICK_CAP = 300
_PICK_MORE = "Any other task: type its Unique ID above."
_PICK_OUTSIDE = "The target, Unique ID {}, is not one of these tasks."
_SLACK_WHERE = (
    "Driving-slack values are in the tables under the slide (DATA) and in the Excel export "
    "whenever a target is set. The two switches are kept with the slides and their exports; "
    "while driving slack is shown and both slots hold a schedule, a task that has a CURRENT "
    "value carries it after its label on its slide (DS, in working days) — the target task "
    "marked as the target, any other with PRIOR's value and the change when the change is shown "
    "and PRIOR has a value."
)


def _plain_line(stands_for: str, text: str) -> str:
    """ONE plain line standing in the place of options the loaded files cannot support
    (ruling 15) — never greyed-out controls, never an alert."""
    return f'<div class=ls-plain data-ls-stands-for="{_e(stands_for)}">{_e(text)}</div>'


def _press(
    label: str,
    option: str,
    sid: str,
    *,
    said: str = "",
    variant: str = "secondary",
    more: str = "",
) -> str:
    """The ONE submit button of a form: nameless (it must not ride on the script's submitter),
    its words — or ``said``, its accessible name — saying what it acts on. ``more``: the
    script's hooks (``data-ls-nojs``, ``data-ls-focus-next``), already escaped."""
    name = f' aria-label="{_e(said)}" title="{_e(said)}"' if said else ""
    return button(
        label,
        variant=variant,
        size="sm",
        kind="submit",
        attrs=f' id="{_e(sid)}"' + (f" data-ls-option={option}" if option else "") + name + more,
    )


def _counts_line(doc: OnePagerDoc) -> str:
    """A card's ONE counts line — "selected": what ``select()`` keeps; the slide may leave some
    OFF, which its own notice says. With no flagged task, the document's own words."""
    c = counts(doc)
    if not c.flagged:
        return nothing_drawn(doc)
    lanes = f"{c.lanes:,} swimlane{'' if c.lanes == 1 else 's'}"
    return f"{c.flagged:,} flagged: {c.selected:,} selected in {lanes}, {c.left_out:,} left out"


def _left_out_block(doc: OnePagerDoc, suffix: str, whose: str = "") -> str:
    """The flagged tasks left out, each by Unique ID, NAME and reason — page only (G35). The
    project summary task is shown by its reason, never "(no name)" and never its name (often
    the schedule's Title: G51); a schedule that is not held gives Unique IDs and reasons."""
    listed, rest = left_out_listed(doc)
    if not listed:
        return ""
    lines = ""
    for uid, name, reasons in listed:
        project = "the project summary task" in reasons
        parts = [f"Unique ID {uid}"]
        if name and not project:
            parts.append(name)
        parts.append("the project summary task" if project else "; ".join(reasons))
        lines += f"<li>{_e(' — '.join(parts))}</li>"
    more = ""
    if rest:
        tally = ", ".join(f"{n:,} {why}" for why, n in rest)
        more = f"<div class=ls-fine>And more, by reason: {_e(tally)}.</div>"
    total = counts(doc).left_out
    head = f"{total:,} flagged task{'' if total == 1 else 's'} left out — shown on this page only"
    if whose:  # a Timeline of several schedules: which file's (LODESTAR 2.7, item 9)
        head = f"{whose}: {head}"
    return (
        f"<details class=ls-sched-out data-ls-keep id=lsLeftOut{suffix}{' open' if total <= 5 else ''}>"
        f"<summary>{_e(head)}</summary><ul class=ls-sched-list>{lines}</ul>{more}</details>"
    )


def _field_select(
    name: str, sid: str, label: str, first: str, offer: Sequence[tuple[str, str]], value: str
) -> str:
    """One of the card's two selects: an empty first option, then the offer — each option's
    ``title`` its full label, and the select's own ``title`` the label of the field in force
    (a closed select cuts the part that says WHICH field)."""
    labels = dict(offer)
    chosen = labels.get(value, "")
    return select_html(
        name,
        (("", first), *offer),
        value=value,
        label=label,
        sid=sid,
        attrs=f" data-ls-option={name} data-ls-auto" + (f' title="{_e(chosen)}"' if chosen else ""),
        titles=labels,
    ) + (f"<div class=ls-fine>{_e(label)}: {_e(chosen)}</div>" if chosen else "")


def _mapped(doc: OnePagerDoc | None) -> FieldMapping | None:
    """A SCHEDULE document's mapping when its swimlane field and include flag are both chosen;
    ``None`` for anything else (an Excel list, an empty slot, a schedule that waits)."""
    if doc is None or not words(doc.derived).schedule or doc.mapping is None:
        return None
    return doc.mapping if doc.mapping.lane and doc.mapping.include else None


def _take_fields(doc: OnePagerDoc, slot: str, other: OnePagerDoc | None) -> str:
    """ "Use the PRIOR schedule's fields" (or CURRENT's): on a Compare card whose schedule waits
    for its swimlane field or include flag, beside a HELD schedule whose fields are chosen and
    where THIS file carries them (:func:`reuse_mapping` keeps the swimlane) — ONE form that sends
    the whole mapping on purpose (every field of :class:`FieldMapping`, a list as ``extra1`` …,
    an empty one as one empty ``extra1``) and ONE nameless button. Beside it the labels of those
    fields in THIS file (page only: LAW 1) and, where this file lacks some extras, how many it
    keeps. ``""`` where it cannot work."""
    mine, theirs = doc.mapping or FieldMapping(), _mapped(other)
    if doc.schedule is None or (mine.lane and mine.include) or theirs is None:
        return ""
    if other is None or other.schedule is None:
        return ""
    taken = reuse_mapping(doc.schedule, theirs)
    if not taken.lane or taken == mine:
        return ""
    whose = "CURRENT" if slot == "prior" else "PRIOR"
    suffix = slot.capitalize()
    sent = f"<input type=hidden name=slot value={slot}>"
    for one in dataclasses.fields(FieldMapping):
        got = getattr(taken, one.name)
        if isinstance(got, tuple):
            stem = one.name.removesuffix("s")
            for at, key in enumerate(got or ("",), start=1):
                sent += f'<input type=hidden name={stem}{at} value="{_e(key)}">'
        else:
            sent += f'<input type=hidden name={one.name} value="{_e(got)}">'
    labels = {f.key: f.label for f in doc.schedule.fields}
    said = f"Swimlane field: {labels.get(taken.lane, taken.lane)}; include flag: " + labels.get(
        taken.include, taken.include
    )
    if taken.extras:
        said += "; extra fields: " + ", ".join(labels.get(k, k) for k in taken.extras)
    had, kept = len(theirs.extras), len(taken.extras)
    lacks = (
        f"<div class=ls-fine>This file carries {kept} of its {had} extra fields: the rest are "
        "left out.</div>"
        if kept < had
        else ""
    )
    return (
        f'<form action="/onepager-compare/mapping" method=post class=ls-sched-form '
        f"id=lsTakeForm{suffix}>{sent}"
        + _press(
            f"Use the {whose} schedule's fields",
            "take-fields",
            f"lsTake{suffix}",
            more=f' data-ls-focus-next="lsLane{suffix}"',
        )
        + f"</form><div class=ls-fine data-no-i18n>{_e(said)}</div>{lacks}"
    )


def _extras_unpaired(doc: OnePagerDoc, slot: str, other: OnePagerDoc | None) -> str:
    """What the Compare tables do with this card's extra fields that the OTHER slot does not
    show (G34; extras pair by key): they show a "Prior / Current" pair per field CURRENT shows
    — so a PRIOR field CURRENT lacks is not in them, and a CURRENT field PRIOR lacks is blank
    for PRIOR (executed: the DATA drawer's "—", no value in the workbook). One line, only while
    the pair compares. ``""`` when every field is shown by both."""
    mine, theirs = _mapped(doc), _mapped(other)
    if slot == "list" or mine is None or theirs is None:
        return ""
    n = sum(1 for key in mine.extras if key not in theirs.extras)
    if not n:
        return ""
    these = f"{n} of these fields"
    if slot == "prior":
        said = (
            f"CURRENT does not show {these}: the tables show a PRIOR field only where CURRENT "
            "shows it too."
        )
    else:
        said = (
            f"PRIOR does not show {these}: the tables leave {'it' if n == 1 else 'them'} blank "
            "for PRIOR."
        )
    return f"<div class=ls-fine>{_e(said)}</div>"


#: A Timeline of several schedules one of which is not held (restored, or let go): its fields
#: change only with every file held (LODESTAR 2.7, item 9; default words).
_NEEDS_FILES = (
    "To change these fields, every schedule's file must be held: remove each that is not and add "
    "its file again with “Add another schedule”."
)


def _parts_counts_line(parts: Sequence[Part]) -> str:
    """A Timeline of several schedules' ONE counts line: every file's selected and left-out
    tasks summed, its swimlanes counted by NAME across the files (one band each)."""
    merged = [counts(part.doc) for part in parts]
    flagged = sum(c.flagged for c in merged)
    if not flagged:
        return nothing_drawn(parts[0].doc)
    names = {it.lane for part in parts for it in part.doc.items}
    lanes = f"{len(names):,} swimlane{'' if len(names) == 1 else 's'}"
    return (
        f"{flagged:,} flagged in {len(parts)} schedules: {sum(c.selected for c in merged):,} "
        f"selected in {lanes}, {sum(c.left_out for c in merged):,} left out"
    )


def _schedule_card(
    doc: OnePagerDoc, slot: str, other: OnePagerDoc | None = None, parts: Sequence[Part] = ()
) -> str:
    """A schedule's card on its slot — the Timeline's (``list``) or a Compare slot: the swimlane
    field and the include flag (ONE form), the chosen extra fields — each with its own remove —,
    "add an Excel column", ONE counts line and the tasks left out by name. Shown whatever the page's
    kind (the fields are chosen while nothing is drawn). A schedule that is not held offers no
    control: what the document still knows, as text, and one line asking for the file again.

    The card is a SIBLING of its slot's upload form, never inside it. It is NOT a drop zone
    (no ``data-ls-drop``): the studio's script hands a drop zone to ``FormData`` as a form, and
    the card is none — a file is dropped on the slot above it, as before.

    ``parts`` (LODESTAR 2.7, item 9): the schedules a Timeline of SEVERAL draws from, whose
    merged document ``doc`` is. Its fields are theirs — ONE swimlane field and include flag
    offered as every file carries them (:func:`~.lodestar_schedule.parts_offer`), the Excel
    columns any file carries — and every file's left-out tasks under its own name; with one of
    them not held the card offers no control."""
    compare = slot != "list"
    suffix = slot.capitalize() if compare else ""
    route = "/onepager-compare/mapping" if compare else "/onepager/mapping"
    hidden = f"<input type=hidden name=slot value={slot}>"
    title = f"{slot.upper()} schedule — its fields" if compare else "This schedule's fields"
    mapping = doc.mapping
    labels = chosen_labels(doc)
    if parts:
        title = "These schedules' fields"
        held = [part.doc for part in parts if part.doc.schedule is not None]
        labels = {**(chosen_labels(held[0]) if held else {}), **dict(doc.extra_fields)}
    extras = () if mapping is None else mapping.extras
    body = ""
    if parts and any(part.doc.schedule is None for part in parts):
        shown = ", ".join(labels.get(key, "") for key in extras if labels.get(key))
        if shown:
            body += f"<div class=ls-fine>Extra fields shown: {_e(shown)}</div>"
        body += _parts_left_out(parts) + _plain_line(_FIELD_OPTIONS, _NEEDS_FILES)
    elif doc.schedule is None and not parts:
        shown = ", ".join(labels.get(key, "") for key in extras if labels.get(key))
        if shown:
            body += f"<div class=ls-fine>Extra fields shown: {_e(shown)}</div>"
        body += _extras_unpaired(doc, slot, other)
        body += _left_out_block(doc, suffix) + _plain_line(_FIELD_OPTIONS, _NEEDS_FILE)
    else:
        if parts:
            lanes, flags = parts_offer(parts, "lane"), parts_offer(parts, "include")
        else:
            lanes, flags = lane_offer(doc), include_offer(doc)
        body += _take_fields(doc, slot, other) if compare else ""
        picks = ""
        if lanes:
            picks += _field_select(
                "lane",
                f"lsLane{suffix}",
                "Swimlane field",
                "Choose the swimlane field…",
                lanes,
                "" if mapping is None else mapping.lane,
            )
        if flags:
            picks += _field_select(
                "include",
                f"lsInclude{suffix}",
                "Include flag",
                "Choose the include flag…",
                flags,
                "" if mapping is None else mapping.include,
            )
        if picks:
            body += (
                f'<form action="{route}" method=post class=ls-sched-form '
                f"id=lsFieldsForm{suffix}>{hidden}{picks}"
                + _press(
                    "Apply fields", "", f"lsApply{suffix}", variant="primary", more=" data-ls-nojs"
                )
                + "</form>"
            )
        if not lanes:
            body += _plain_line("lane", _NO_TEXT_FIELD)
        if not flags:
            body += _plain_line("include", _NO_FLAG_FIELD)
        chips = ""
        # where the keyboard goes when a chip's Remove is gone: the next chip's Remove, else
        # "Add an Excel column", else the swimlane — ids tried in order by the script's swap
        rm_ids = [f"lsRm{suffix}-{key.encode('utf-8').hex()}" for key in extras]
        for at, key in enumerate(extras):
            label = labels.get(key, key)
            nxt = " ".join([*rm_ids[at + 1 : at + 2], f"lsAdd{suffix}", f"lsLane{suffix}"])
            chips += (
                f"<div class=ls-field-chip><span data-no-i18n>{_e(label)}</span>"
                f'<form action="{route}" method=post class=ls-inline id="lsRmForm{suffix}-'
                f'{key.encode("utf-8").hex()}">{hidden}'
                f'<input type=hidden name=remove value="{_e(key)}">'
                + _press(
                    "Remove",
                    "remove",
                    rm_ids[at],
                    said=f"Remove {label}",
                    variant="ghost",
                    more=f' data-ls-focus-next="{_e(nxt)}"',
                )
                + "</form></div>"
            )
        if chips:
            body += (
                f"<div class=ls-kicker>Extra fields</div><div class=ls-sched-chips>{chips}</div>"
            )
        body += _extras_unpaired(doc, slot, other)
        offer = parts_extra_offer(parts) if parts else extra_offer(doc)
        if len(extras) >= MAX_EXTRAS:
            body += _plain_line("add", _SIX_SHOWN)
        elif offer:
            groups = "".join(
                f'<optgroup label="{_e(group)}">'
                + "".join(
                    f'<option value="{_e(key)}" title="{_e(label)}">{_e(label)}</option>'
                    for key, label in found
                )
                + "</optgroup>"
                for group, found in offer
            )
            sid = f"lsAdd{suffix}"
            body += (
                f'<form action="{route}" method=post class=ls-sched-form id=lsAddForm{suffix}>'
                f'{hidden}<div class="aismat-field"><label class="aismat-label" for={sid}>'
                f'Add an Excel column</label><div class="aismat-selectwrap"><select name=add '
                f'id={sid} class="aismat-select aismat-select--sm" data-ls-option=add data-ls-auto>'
                f'<option value="">Add an Excel column…</option>{groups}</select>'
                f'<span class="aismat-selectwrap__chev">{icon("chevron-down", 16)}</span></div></div>'
                + _press("Add column", "add", f"lsAddGo{suffix}", more=" data-ls-nojs")
                + "</form>"
            )
        body += _parts_left_out(parts) if parts else _left_out_block(doc, suffix)
        if not compare:
            body += _plain_line(_SLACK_OPTIONS, _SLACK_ON_COMPARE)
    said = _parts_counts_line(parts) if parts else _counts_line(doc)
    return (
        f"<details open data-ls-keep class=ls-sched id={_CARD_IDS[slot]} data-ls-slot={slot}>"
        f"<summary><b>{_e(title)}</b><span class=ls-sched-counts>{_e(said)}</span>"
        f"</summary><div class=ls-sched-body>{body}</div></details>"
    )


def _parts_left_out(parts: Sequence[Part]) -> str:
    """Every schedule's flagged tasks left out, each file's list under its own name and with an
    id of its own (``lsLeftOut`` and the part's stable number) — page only, as one file's."""
    names = shown_names(part.doc.source for part in parts)
    return "".join(
        _left_out_block(part.doc, f"P{part.ordinal}", whose=name)
        for part, name in zip(parts, names, strict=True)
    )


def _day_hours(minutes: int) -> str:
    """``an 8-hour`` / ``a 7.5-hour``: a project calendar's day with its article, as the line
    about two day lengths says it — "an" where the number is said with a vowel first (8, 11, 18;
    a day is at most 24 hours)."""
    hours = f"{(Decimal(minutes) / Decimal(60)).normalize():f}"
    whole = hours.split(".")[0]
    vowel = whole.startswith("8") or whole in ("11", "18")
    return f"{'an' if vowel else 'a'} {hours}-hour"


def _switch_form(name: str, on: bool, sid: str, what: str) -> str:
    """One switch's ONE form: a hidden field and one button that says what it acts on. The form's
    id and the button's do not change as it flips (the script's swap keeps the keyboard on it)."""
    verb, value, option = ("Show", "on", f"{name}-on") if on else ("Hide", "off", f"{name}-off")
    return (
        '<form action="/onepager-compare/slack" method=post class=ls-inline '
        f"id=ls{name.capitalize()}Form>"
        f"<input type=hidden name={name} value={value}>"
        + _press(f"{verb} {what}", option, sid)
        + "</form>"
    )


def _target_picker(current: OnePagerDoc, target: int | None) -> str:
    """The PICKER of the target (R-L1 (2), LAW 1): a select of the tasks the CURRENT schedule
    SELECTS — its ``items``, never the schedule's tasks — each by its bare Unique ID, labelled
    "<Unique ID> — <name>"; no empty option and no ``data-ls-auto`` (a choice is posted by its
    one button alone); :data:`PICK_CAP` options at most, then one line for any other task, and
    one line, by Unique ID alone, where the target in force is not among the options. Page
    only: the names are those the slide's own document holds. ``""`` with nothing selected."""
    found = [(it.uid, f"{it.uid} — {it.name}") for it in current.items if it.uid]
    if not found:
        return ""
    shown = found[:PICK_CAP]
    # a target in force that is no option (typed, or past the cap): a browser shows the first
    # option, so ONE line says the target is not among them — by its Unique ID alone (LAW 1)
    outside = target is not None and str(target) not in {uid for uid, _label in shown}
    return (
        '<form action="/onepager-compare/target" method=post class=ls-sched-form '
        "id=lsTargetPickForm>"
        + select_html(
            "target",
            shown,
            value="" if target is None else str(target),
            label="Or pick a task the CURRENT schedule selects",
            sid="lsTargetPick",
            attrs=" data-ls-option=target-set data-no-i18n",
            titles=dict(shown),
        )
        + _press("Use this task", "target-set", "lsTargetUse")
        + "</form>"
        + (f"<div class=ls-fine>{_e(_PICK_OUTSIDE.format(target))}</div>" if outside else "")
        + (f"<div class=ls-fine>{_e(_PICK_MORE)}</div>" if len(found) > PICK_CAP else "")
    )


def _slack_section(st: OnePagerSession) -> str:
    """The DRIVING SLACK section of Compare — ``""`` on a page that holds no schedule. The
    target is a TYPED Unique ID, and the section then names that ONE task (no list of the
    schedule's tasks is ever served: R-L1 (2)); "Clear the target" stands wherever a document
    still holds one; each switch is its state in words and one button — a switch that is ON
    always has its Hide. What a pair cannot do (an Excel list or an empty slot beside a
    schedule, a schedule that is not held, no target yet, two day lengths) is hidden, with one
    plain line; why no slack shows is said per side."""
    sides = (("PRIOR", st.onepager_prior), ("CURRENT", st.onepager_current))
    schedules = [(side, d) for side, d in sides if d is not None and words(d.derived).schedule]
    if not schedules:
        return ""
    state = next((d.slack for _side, d in schedules if d.slack is not None), None)
    target = None if state is None else state.target
    show = state is not None and state.show_slack
    change = state is not None and state.show_change
    both = len(schedules) == 2
    held = both and all(d.schedule is not None for _side, d in schedules)
    parts: list[str] = []
    if target is not None:
        if both:
            # a DRAWN target is named as the slide names it; one that is not drawn by the PAGE
            # alone, from the schedule it holds (G49); task 0 and a task no file holds by none
            drawn = next((d.slack.target_name for _s, d in reversed(schedules) if d.slack), "")
            name = drawn or next(
                (n for n in (target_name(d) for _s, d in reversed(schedules)) if n), ""
            )
            said = f"Target: Unique ID {target}" + (f" — {name}" if name else "")
        else:
            said = f"The target is still Unique ID {target}."
        parts.append(
            f"<div class=ls-slack-target data-no-i18n>{_e(said)}</div>"
            '<form action="/onepager-compare/target" method=post class=ls-inline '
            "id=lsTargetClearForm><input type=hidden name=action value=clear>"
            + _press(
                "Clear the target",
                "target-clear",
                "lsTargetClear",
                variant="ghost",
                # the keyboard's next stop once it is gone: the box, else the section's first
                # control (a switch left on)
                more=' data-ls-focus-next="'
                + ("lsTarget" if held else "lsShowSwitch lsChangeSwitch")
                + '"',
            )
            + "</form>"
        )
    if held:
        parts.append(
            '<form action="/onepager-compare/target" method=post class=ls-sched-form '
            "id=lsTargetForm>"
            + input_html(
                "target",
                label="Target task's Unique ID",
                sid="lsTarget",
                mono=True,
                attrs=(
                    ' required inputmode=numeric pattern="\\s*[0-9]{1,18}\\s*" '
                    'title="digits only, such as 152" autocomplete=off spellcheck=false '
                    "writingsuggestions=false data-ls-keep data-ls-option=target-set"
                ),
            )
            + _press("Set target", "target-set", "lsTargetSet", variant="primary")
            + "</form>"
            + _target_picker(schedules[1][1], target)
        )
    elif both:
        gone = [side for side, d in schedules if d.schedule is None]
        where = (
            "both schedules' files on their slots"
            if len(gone) == 2
            else f"the {gone[0]} schedule's file on its slot"
        )
        # "another" only where a target stands (a deck rebuilt from its shapes holds none)
        which = "a" if target is None else "another"
        parts.append(_plain_line("target-set", f"To choose {which} target, drop {where} again."))
    else:
        side, other = next((s, d) for s, d in sides if d is None or not words(d.derived).schedule)
        holds = f"the {side} slot is empty" if other is None else f"{side} holds an Excel list"
        parts.append(
            _plain_line(_SLACK_OPTIONS, f"Driving slack needs a schedule in both slots — {holds}.")
        )
    same_day = True
    if both and target is not None:
        why: list[str] = []
        for side, d in schedules:
            slack = d.slack
            if slack is None:
                continue
            if slack.refusal:
                why.append(refusal_sentence(slack.refusal, target, side))
                continue
            if d.items and not slack_valued(d):
                n = len(d.items)
                why.append(
                    f"None of the {n:,} selected task{'' if n == 1 else 's'} of the {side} "
                    f"schedule has a logic path to Unique ID {target}."
                )
            why += [f"{side}: {note_sentence(kind, count)}" for kind, count in slack.notes]
        p, c = schedules[0][1].slack, schedules[1][1].slack
        if p is not None and c is not None and p.per_day and c.per_day:
            same_day = same_slack_day(p, c)
        if why:
            parts.append(
                "<ul class=ls-slack-why>" + "".join(f"<li>{_e(x)}</li>" for x in why) + "</ul>"
            )
    can_show = both and target is not None
    for name, word, on, what, can in (
        ("show", "Driving slack", show, "driving slack", can_show),
        ("change", "Change from PRIOR", change, "the change from PRIOR", can_show and same_day),
    ):
        act = _switch_form(name, not on, f"ls{name.capitalize()}Switch", what) if on or can else ""
        parts.append(
            f"<div class=ls-slack-switch><span>{_e(word)}: {'shown' if on else 'hidden'}</span>"
            f"{act}</div>"
        )
    if both and target is None:
        parts.append(_plain_line("show-on change-on", _SET_A_TARGET))
    elif can_show and not same_day:
        # the switch ON or OFF: no change is computed across two day lengths (G35) — while it is
        # ON the line says so and that its Hide (above) is the way out (ZF-01)
        p, c = schedules[0][1].slack, schedules[1][1].slack
        if p is not None and c is not None:
            days = (
                f"PRIOR counts {_day_hours(p.per_day)} day and CURRENT {_day_hours(c.per_day)} day."
            )
            parts.append(
                _plain_line(
                    "change-on",
                    f"The change is not computed: {days} Hide it, or load schedules that count "
                    "the same day."
                    if change
                    else f"The change is not shown: {days}",
                )
            )
    parts.append(f"<div class=ls-fine>{_e(_SLACK_WHERE)}</div>")
    return _sec("Driving slack", "".join(parts), attrs=" id=lsSlack")


# ── the MENU BAR and its PANES (LODESTAR 2.8, item 12: the region ``bar``) ────────────────────
# The operator's request (2026-12-18): "Mirror the way Microsoft uses drop down menus and title
# bars … If it is not a required field then put it in a drop down menu in a title bar." Six
# menus, each a ``<details>`` (the compliance drawer's no-script pattern) holding REAL controls:
# a pane's link, a plain form, a download link — never a form in a form. A control that needs
# typing or choosing sits in a PANE under the bar, hidden unless it is the ``:target`` (or holds
# it: the 303 landings ``#lsLinkForm``, ``#lsTimescale``, ``#lsGrounds``, ``#lsColours``, ``#lsManual``, ``#lsSlack``, ``#lsFields*``),
# which the script shows as a dialog. Every id the rail held lives in ONE place per state.

#: The six menus, in order.
MENUS: tuple[str, ...] = ("File", "Edit", "View", "Format", "Data", "Help")
#: Help ▸ Keyboard shortcuts — what the studio's script answers (``lodestar_studio.js``).
KEYS: tuple[tuple[str, str], ...] = (
    ("⌘K or Ctrl+K", "Run a command (the command palette)"),
    ("⌘Z or Ctrl+Z", "Undo"),
    ("⇧⌘Z, ⌘Y or Ctrl+Y", "Redo"),
    ("← and →", "The previous or next slide, when the list needs more than one"),
    ("Enter or Space", "Open a menu; ↑ and ↓ move in it"),
    ("Esc", "Close a menu, a pane, the palette, the tour or the full-screen slide"),
)


def _item_link(label: str, href: str, *, pane: str = "", attrs: str = "") -> str:
    """A menu entry that is a link — to a pane (``data-ls-pane``: the script opens it as a
    dialog; with scripting off the fragment shows it) or to the side panel."""
    p = f" data-ls-pane={pane}" if pane else ""
    return f'<a class=ls-menu-item href="{_e(href)}"{p}{attrs}>{_e(label)}</a>'


def _item_form(label: str, action: str, fields: Sequence[tuple[str, str]] = (), **kw: str) -> str:
    """A menu entry that is a plain form of its own: hidden fields and ONE submit button."""
    hidden = "".join(
        f'<input type=hidden name={k} value="{_e(v)}"{" data-ls-next" if k == "next" else ""}>'
        for k, v in fields
    )
    attrs = kw.get("attrs", "")
    return (
        f'<form action="{_e(action)}" method=post class=ls-menu-form>{hidden}'
        f"<button type=submit class=ls-menu-item{attrs}>{_e(label)}</button></form>"
    )


def _item_js(label: str, attrs: str) -> str:
    """A menu entry only the studio's script can work (hidden with scripting off)."""
    return f"<button type=button class=ls-menu-item{attrs} data-ls-jsonly>{_e(label)}</button>"


def _menu(name: str, items: Sequence[str]) -> str:
    return (
        f"<details class=ls-menu id=lsMenu{name}><summary class=ls-menu-head>{_e(name)}</summary>"
        f"<div class=ls-menu-list>{''.join(i for i in items if i)}</div></details>"
    )


def _pane(ident: str, label: str, body: str) -> str:
    """One pane: hidden unless it is (or holds) the ``:target`` — or the script opened it — with
    a close link (``href="#"``: with scripting off it leaves the fragment, so the pane hides)."""
    if not body:
        return ""
    return (
        f'<div class=ls-pane id={ident} role=region aria-label="{_e(label)}">'
        f'<a class=ls-pane-close href="#" data-ls-pane-close aria-label="Close {_e(label)}" '
        f'title="Close">{icon("x", 15)}</a>{body}</div>'
    )


def _title_section(model: PageModel) -> str:
    """Format ▸ Title — the slide's title (commits on blur / Enter)."""
    base = PAGES[model.page][0]
    form = (
        f'<form action="{base}/title" method=post class=ls-form data-tour=title id=lsTitleForm>'
        + input_html(
            "title",
            label="Slide title",
            value=model.title,
            sid="lsTitle",
            attrs=" maxlength=120 autocomplete=off spellcheck=false writingsuggestions=false",
        )
        + button("Apply", variant="secondary", size="sm", kind="submit", attrs=" data-ls-nojs")
        + "</form>"
    )
    return _sec("Title", form)


def _window_section(model: PageModel) -> str:
    """Format ▸ Date window — two dates scope the slide; "Show all dates" while one is set."""
    base = PAGES[model.page][0]
    win = model.window
    clear = (
        button(
            "Show all dates",
            variant="ghost",
            size="sm",
            kind="submit",
            attrs=" name=action value=clear",
        )
        if win
        else ""
    )
    form = (
        f'<form action="{base}/window" method=post class=ls-form data-tour=window id=lsWindowForm>'
        "<div class=ls-grid2>"
        + input_html(
            "start",
            label="From",
            kind="date",
            value=win[0].isoformat() if win else "",
            sid="lsWinFrom",
            mono=True,
        )
        + input_html(
            "end",
            label="To",
            kind="date",
            value=win[1].isoformat() if win else "",
            sid="lsWinTo",
            mono=True,
        )
        + "</div><div class=ls-row>"
        + button(
            "Apply dates",
            variant="secondary",
            size="sm",
            kind="submit",
            attrs=" name=action value=apply",
        )
        + clear
        + "</div></form>"
    )
    return _sec("Date window", form)


#: What the Timescale box says first, and while nothing is chosen (LODESTAR 2.10): default words,
#: the operator's to change.
TIMESCALE_LINE = (
    "The rows above the swimlanes. The Timeline and the Compare each keep their own. The longest "
    "unit is always on top. Months, weeks and days follow the calendar. Weeks start on Sunday."
)
TIMESCALE_USUAL = (
    "This is the usual timeline. Its months shorten to one letter by themselves when they have to."
)
#: ...and while its lists show choices that are not applied (R-A195-32).
TIMESCALE_UNSENT = (
    "These choices are not on the slide yet. Change them as you like, then press Apply."
)
#: ...and in its place on a page without scripting, where the browser's Back can put choices into
#: the lists and nothing can show the line above: always true, so it can always stand.
TIMESCALE_ON_APPLY = "A choice in these lists is on the slide only after you press Apply."


def _timescale_section(st: OnePagerSession, model: PageModel) -> str:
    """Format ▸ Timescale (LODESTAR 2.10): what each row above THIS page's swimlanes shows and how
    it is written, how the years run, and the way back, always there. ``""`` with no slide drawn.
    Two rows stand as Top and Bottom. Under a row the slide could not show as asked, what became
    of it and what fits (:func:`~.onepager_tiers.timescale_notes`, the page's own notes); above
    them the box's own refusal, which with scripting off would stand behind the open box.

    A plain form with one Apply, as the Date window's: nothing is sent, sorted or refused before
    it (R-A195-32). A refusal leaves the lists as they were set. Each list names what the slide
    HOLDS (``data-ls-held``), so that the script keeps choices not applied over a redraw, says
    that they are not, and takes away a sentence about a row that its list no longer shows."""
    if model.deck is None:
        return ""
    chosen = st.onepager_compare_timescale if model.page == "compare" else st.onepager_timescale
    shown = chosen or USUAL
    rows = (*shown.rows[:1], *(None,) * (3 - len(shown.rows)), *shown.rows[1:])
    notes = timescale_notes(model.deck.pages[0], chosen)
    offers = [("", "Not shown"), *row_offers(shown.fiscal)]
    held = (*(row_word(row) if row else "" for row in rows), shown.years)
    refused = st.onepager_timescale_refused
    if refused and (model.page != refused.page or model.banner != (refused.said, True)):
        refused = None
    sent = (*refused.rows, refused.years) if refused else (None,) * len(held)
    picks = [was if pick is None else pick for pick, was in zip(sent, held, strict=True)]

    def attrs(sid: str, was: str, pick: str, note: str) -> str:
        said = f" aria-describedby={sid}Note" if note and pick == was else ""
        return f' data-ls-held="{_e(was)}" data-no-i18n{said}'

    def noted(sid: str, was: str, pick: str, note: str) -> str:
        off = "" if pick == was else " hidden"
        said = f'<div class="ls-fine ls-row-note" id={sid}Note data-no-i18n{off}>{_e(note)}</div>'
        return said if note else ""

    selects = ""
    for n, (label, row) in enumerate(zip(("Top", "Middle", "Bottom"), rows, strict=True), start=1):
        note = notes.get(row[0], "").removeprefix("Timeline: ") if row else ""
        at = (f"lsRow{n}", held[n - 1], picks[n - 1], note[:1].upper() + note[1:])
        selects += select_html(
            f"row{n}",
            offers,
            value=picks[n - 1],
            label=f"{label} row",
            sid=f"lsRow{n}",
            attrs=attrs(*at),
        ) + noted(*at)
    run = ("lsYearsRun", shown.years, picks[-1], FISCAL_NAMED if shown.fiscal else "")
    waiting = tuple(picks) != held
    form = (
        f'<form action="{PAGES[model.page][0]}/timescale" method=post class=ls-form id=lsTimescale>'
        f"<div class=ls-fine>{_e(TIMESCALE_LINE)}</div>"
        + (
            f"<div class=ls-warnline id=lsTimescaleRefused>{_e(refused.said)}</div>"
            if refused
            else ""
        )
        + (
            ""
            if chosen
            else f"<div class=ls-fine id=lsTimescaleUsual{' hidden' if waiting else ''}>"
            f"{_e(TIMESCALE_USUAL)}</div>"
        )
        + selects
        + select_html(
            "years",
            list(YEARS_RUN.items()),
            value=picks[-1],
            label="Years run",
            sid="lsYearsRun",
            attrs=attrs(*run),
        )
        + noted(*run)
        + '<div class="ls-fine ls-row-note" id=lsTimescaleUnsent role=status'
        + ("" if waiting else " hidden")
        + f">{_e(TIMESCALE_UNSENT)}</div>"
        + (
            ""
            if waiting
            else '<div class="ls-fine ls-row-note" id=lsTimescaleOnApply data-ls-nojs>'
            f"{_e(TIMESCALE_ON_APPLY)}</div>"
        )
        + "<div class=ls-row>"
        + button(
            "Apply",
            variant="secondary",
            size="sm",
            kind="submit",
            attrs=" name=action value=apply id=lsTimescaleApply",
        )
        + button(
            "Back to the usual timeline",
            variant="ghost",
            size="sm",
            kind="submit",
            attrs=" name=action value=default id=lsTimescaleBack",
        )
        + "</div></form>"
    )
    return _sec("Timescale", form)


def _lanes_section(form: str, words: tuple[str, str, str, str]) -> str:
    """Format ▸ Swimlane background colour, or Bar and milestone colour: the form under its title."""
    return _sec(words[0], form) if form else ""


#: What every export carries (the rail's "Take it with you" words since R-169), now said in the
#: Restore pane beside the drop zone it names.
EXPORT_FINE = (
    "Every export carries every slide — their lists, dates, logic links and risks — so dropping it "
    "on “Restore a slide” brings the slides back. Print makes a page for each slide in Microsoft "
    "Edge or Google Chrome (another browser prints one page that says it cannot mark every page); "
    "a PDF saved from the Print dialog cannot be restored."
)


def _export_items(model: PageModel) -> list[str]:
    """File ▸ Export PowerPoint / Excel / PDF (download links — they work with scripting off)
    and Print (the script's), while there is a slide."""
    if model.kind != "slide":
        return []
    stem = "onepager-compare" if model.page == "compare" else "onepager"
    return [
        f'<a class=ls-menu-item href="/export/pptx/{stem}" download id=lsPptx data-tour=export>'
        "Export PowerPoint</a>",
        f'<a class=ls-menu-item href="/export/xlsx/{stem}" download id=lsXlsx>Export Excel</a>',
        f'<a class=ls-menu-item href="/export/pdf/{stem}" download id=lsPdf>Export PDF</a>',
        "<button type=button class=ls-menu-item data-ls-print data-ls-jsonly id=lsPrint "
        'aria-label="Print every slide (Microsoft Edge or Google Chrome)">Print every slide</button>',
    ]


def _keys_section() -> str:
    rows = "".join(f"<dt>{_e(k)}</dt><dd>{_e(what)}</dd>" for k, what in KEYS)
    return _sec("Keyboard shortcuts", f"<dl class=ls-keys>{rows}</dl>")


def _push_item(st: OnePagerSession) -> str:
    """Format's Show / Hide "Pushed by / Why" (LODESTAR 2.8.1, Compare only) — a plain form, as
    the added-by-hand mark's is. Where the comparison cannot be traced the entry itself says what
    it needs, before it is pressed."""
    on = push_on(st)
    needs = {NOT_SCHEDULES: " (needs two schedules)", NOT_HELD: " (load both schedules again)"}
    return _item_form(
        f'{"Hide" if on else "Show"} "Pushed by / Why"{needs.get(push_needs(st), "")}',
        "/onepager-compare/push",
        (("push", "off" if on else "on"),),
    )


def _percent_item(st: OnePagerSession, model: PageModel) -> str:
    """Format's "Hide % complete" / "Show % complete" (LODESTAR 2.10, R-A195-19), each slide its
    own: ``""`` with no slide, and where the list whose bars are drawn has no percent — an Excel
    list; Compare's is the CURRENT one."""
    doc = st.onepager_current if model.page == "compare" else st.onepager
    if model.kind != "slide" or doc is None or all(it.percent is None for it in doc.items):
        return ""
    on = percent_on(st, model.page)
    return _item_form(
        f"{'Hide' if on else 'Show'} % complete",
        f"{PAGES[model.page][0]}/percent",
        (("percent", "off" if on else "on"),),
    )


def bar_region(st: OnePagerSession, model: PageModel, history: History) -> str:
    """The MENU BAR's HTML — the third region the script swaps (P9) — and its panes."""
    page = model.page
    program = program_of(st)
    compare = page == "compare"
    base = PAGES[page][0]
    slide = model.kind == "slide"
    shaped = model.kind in ("slide", "window")
    panel = model.kind not in ("empty", "unusable")
    hand = tuple(getattr(st, "onepager_manual", ()) or ())
    links = st.onepager_compare_links if compare else st.onepager_links
    loaded = (
        st.onepager_prior is not None or st.onepager_current is not None
        if compare
        else timeline_doc(st) is not None
    )
    # the panes, built first: an entry names a pane only where the pane has something
    opened = _open_compare(st) if compare else _open_timeline(st)
    columns = _columns_compare(st) if compare else _columns_timeline(st)
    slack = _slack_section(st) if compare else ""
    timescale = _timescale_section(st, model)
    grounds = _lanes_section(_grounds_form(st, model), GROUNDS_WORDS) if shaped else ""
    colours = _lanes_section(_colours_form(st, model), COLOURS_WORDS) if shaped else ""
    restore = _restore_section(page, program).replace(
        "</section>", f"<div class=ls-fine>{_e(EXPORT_FINE)}</div></section>", 1
    )
    panes = [
        _pane("lsPaneOpen", "Open", opened),
        _pane("lsPaneRestore", "Restore a slide", restore),
        _pane("lsPaneTitle", "Title", _title_section(model) if shaped else ""),
        _pane("lsPaneWindow", "Date window", _window_section(model) if shaped else ""),
        _pane("lsPaneTimescale", "Timescale", timescale),
        _pane("lsPaneGrounds", GROUNDS_WORDS[0], grounds),
        _pane("lsPaneColours", COLOURS_WORDS[0], colours),
        _pane(
            "lsPaneHand", "Add a task or milestone", "" if compare else _manual_section(st, model)
        ),
        _pane("lsPaneLinks", "Logic links", _links_section(st, model) if slide else ""),
        _pane("lsPaneColumns", "Excel columns", columns),
        _pane("lsPaneRisks", "Risks", _risks_section(st, page)),
        _pane("lsPaneSlack", "Driving slack", slack),
        _pane("lsPaneLog", "Session log", _log(history)),
        _pane("lsPaneKeys", "Keyboard shortcuts", _keys_section()),
    ]
    where_open = (
        ("#lsPaneOpen", "lsPaneOpen")
        if opened
        else ("#lsSlotPrior", "")
        if compare
        else ("#lsDrop", "")
    )
    nxt = (("next", base),)
    file_items = [
        _item_link(
            "Open the PRIOR and CURRENT…" if compare else "Open a list or a schedule…",
            where_open[0],
            pane=where_open[1],
        ),
        _item_link("Add another schedule…", "#lsPaneOpen", pane="lsPaneOpen")
        if not compare and _add_schedule(st).startswith("<form")
        else "",
        _item_form(
            "Load the example pair" if compare else "Load the example list", f"{base}/example"
        ),
        _item_link("Restore a slide…", "#lsPaneRestore", pane="lsPaneRestore"),
        _item_form("Clear both" if compare else "Clear", f"{base}/clear") if loaded else "",
        *_export_items(model),
        _item_form("Quit", "/quit", attrs=' title="Stop Marco"') if program.stands_alone else "",
        _item_link(program.back, program.home) if program.back else "",
    ]
    edit_items = [
        _item_form(
            "Undo",
            program.undo,
            nxt,
            attrs=f' title="{_e(history.undo_label)}"' if history.past else " disabled",
        ),
        _item_form(
            "Redo",
            program.redo,
            nxt,
            attrs=f' title="{_e(history.redo_label)}"' if history.future else " disabled",
        ),
        "" if compare else _item_link("Add a task or milestone…", "#lsPaneHand", pane="lsPaneHand"),
        _item_form("Remove the items added by hand", "/onepager/manual", (("action", "clear"),))
        if hand and not compare
        else "",
        _item_link("Logic links…", "#lsPaneLinks", pane="lsPaneLinks") if slide else "",
        _item_form("Remove all links", f"{base}/links", (("action", "clear"),))
        if slide and links
        else "",
    ]
    view_items = [
        *(_item_js(label, f" data-ls-setview={v}") for v, label in VIEWS),
        _item_js("Full screen", " data-ls-cmd=full") if panel else "",
        _item_js("DATA table", " data-ls-cmd=data") if panel else "",
        _item_js("Change history", " data-ls-history aria-pressed=false"),
        _item_link("Session log…", "#lsPaneLog", pane="lsPaneLog"),
    ]
    shown = hand_mark(st)
    format_items = [
        _item_link("Title…", "#lsPaneTitle", pane="lsPaneTitle") if shaped else "",
        _item_link("Date window…", "#lsPaneWindow", pane="lsPaneWindow") if shaped else "",
        _item_link("Timescale…", "#lsPaneTimescale", pane="lsPaneTimescale") if timescale else "",
        _percent_item(st, model),
        _item_link(f"{GROUNDS_WORDS[0]}…", "#lsPaneGrounds", pane="lsPaneGrounds")
        if grounds
        else "",
        _item_link(f"{COLOURS_WORDS[0]}…", "#lsPaneColours", pane="lsPaneColours")
        if colours
        else "",
        _push_item(st)
        if compare
        else _item_form(
            f'{"Hide" if shown else "Show"} the "added by hand" mark',
            "/onepager/manual",
            (("action", "mark"), ("mark", "off" if shown else "on")),
        ),
    ]
    data_items = [
        _item_link("Excel columns…", "#lsPaneColumns", pane="lsPaneColumns") if columns else "",
        _item_link("Risks…", "#lsPaneRisks", pane="lsPaneRisks"),
        _item_form("Swap PRIOR and CURRENT", "/onepager-compare/swap")
        if compare and loaded
        else "",
        _item_link("Driving slack…", "#lsPaneSlack", pane="lsPaneSlack") if slack else "",
    ]
    help_items = [
        _item_js("Tour", " data-ls-tour"),
        *(_item_js(f"Show me: {label}", f' data-ls-demo="{d}"') for d, label, _blurb in DEMOS),
        _item_link("Keyboard shortcuts…", "#lsPaneKeys", pane="lsPaneKeys"),
        _item_link("Handling & export control", "#complianceDrawer", attrs=" data-ls-drawer"),
    ]
    menus = "".join(
        _menu(name, items)
        for name, items in zip(
            MENUS,
            (file_items, edit_items, view_items, format_items, data_items, help_items),
            strict=True,
        )
    )
    return (
        f'<nav class=ls-menubar aria-label="{NAME} menus">{menus}</nav>'
        f"<div class=ls-panes>{''.join(panes)}</div>"
    )


def rail_region(st: OnePagerSession, model: PageModel, history: History) -> str:
    """The SIDE PANEL's HTML (the region the script swaps) — REQUIRED fields only (LODESTAR 2.8,
    item 12): a file while the page draws nothing, a schedule's swimlane field and include flag
    while they are not chosen. ``""`` once they are satisfied: the panel is hidden and the slide
    takes the width; everything else is in the menu bar (:func:`bar_region`)."""
    del history  # the session log is a pane of the menu bar now
    return _two_lists_section(st) if model.page == "compare" else _list_section(st)


# ── the page, and the state the studio's script paints from ────────────────────────────────────

#: The guided tour, ``(target, title, body)`` — the design handoff's seven steps; the first
#: names the template's six columns since ADR-0545 (it named five) and, since LODESTAR 2.5, ends
#: on LODESTAR's own invitation of a schedule; the second says "the file's name" (a schedule is
#: no workbook); the rest are verbatim.
TOUR: tuple[tuple[str, str, str], ...] = (
    (
        "drop",
        "Start with your list",
        "Drop the Excel list here — one sheet: A swimlane · B Unique ID · C task · D start · E "
        "finish · F complete. Download the template for the header row ready-made — its column-B "
        "heading is what tells Marco the Unique IDs are there. A list without that column is "
        "still read. Or drop a schedule — a .mpp or its MS Project XML — and choose the fields "
        "that give its swimlanes and mark the tasks to draw.",
    ),
    (
        "title",
        "Name the slide",
        "The title is the file's name until you type your own. Every change redraws the slide "
        "at once — no reload.",
    ),
    (
        "datadate",
        "Set the data date",
        "The red line, its caption and the legend follow the date you set here on both pages and "
        "in every PowerPoint. Leave it blank and each page starts at its schedule's status date "
        "(on Compare, the later of the two) — "
        "or, for a list or a schedule without one, the computer's date.",
    ),
    (
        "window",
        "Narrow the dates",
        "Two dates scope the slide. Items wholly outside the window are named on the page — never "
        "silently dropped.",
    ),
    (
        "links",
        "Draw the logic you mean",
        "Click a predecessor, then a successor — or drag one item onto another on the slide. Only "
        "the links you add are drawn; one whose two items share a slide is an arrow in PowerPoint "
        "too.",
    ),
    (
        "export",
        "Take it to the review board",
        "POWERPOINT hands back every slide the page shows, as native, editable shapes. EXCEL "
        "returns the parsed list with every decision the page made.",
    ),
    (
        "marking",
        "Mark it right",
        "The pages, every PowerPoint and PDF, and the Excel files' printed header and footer "
        "carry the CUI marking until you switch it. Nothing you load leaves this computer, and "
        "there is no AI in it.",
    ),
)


def studio_config(program: Program) -> dict[str, Any]:
    """The studio's fixed copy and tables — the tour, the demos, the link types, the views —
    handed to the script once per page (one copy, here)."""

    return {
        "tour": [
            {"target": t, "title": ti, "body": (t == "marking" and program.tour_marking) or b}
            for t, ti, b in TOUR
        ],
        "demos": [{"id": d, "label": lab, "blurb": bl} for d, lab, bl in DEMOS],
        "linkNames": dict(LINK_NAMES),
        "linkTypes": list(LINK_TYPES),
        "maxLinks": MAX_LINKS,
        "views": [{"value": v, "label": lab} for v, lab in VIEWS],
        "hintNone": HINT_NONE,
        "pages": {k: {"path": v[0], "label": v[1]} for k, v in PAGES.items()},
        "api": program.api,
        "tab": program.tab,
        "gone": program.gone,
        "standsAlone": program.stands_alone,
        "home": {"path": program.home, "label": program.back},
    }


def _plain(html_text: str) -> str:
    """A sentence's text without its emphasis markup (for the JSON readers and the tests)."""

    return html.unescape(re.sub(r"<[^>]+>", "", html_text))


def source_line(st: OnePagerSession, page: str, deck: Deck | None, made: dt.date) -> str | None:
    """The SOURCE LINE of the slides ``page`` shows (LAW 1; LEAD-RULINGS-A178 R-43): the very
    string the export of that page hands its renderer — ``timeline_source`` / ``compare_source``
    of the session's own view (the list, or the comparison, scoped to its date window), the day
    ``made`` and LODESTAR's name, as ``onepager_actions``' four export actions build it. The
    studio's script writes it on every page it prints, beside the two marking strips. ``None``
    with no slide (``deck`` is ``None``: nothing loaded, nothing to draw, nothing inside the
    window) — the exports refuse there, and nothing is printed to carry a line. File names,
    counts, a date and the program's name: nothing of a task."""
    if deck is None:
        return None
    if page == "compare":
        pair = onepager_compare_view(st)[0]
        return None if pair is None else compare_source(pair, made, program_of(st).maker)
    view = onepager_view(st)[0]
    maker = program_of(st).maker
    return None if view is None else timeline_source(view, made, maker, mark=hand_mark(st))


def _status_key(st: OnePagerSession, page: str) -> dict[str, str]:
    sd = page_status_date(st, page)
    return {} if sd is None else {"dataDateStatus": sd.isoformat()}


def studio_state(
    st: OnePagerSession,
    history: History,
    page: str,
    today: dt.date,
    made: dt.date,
    *,
    regions: bool = True,
    reveal: bool = False,
) -> dict[str, Any]:
    """Everything the studio's script paints one page from — the design handoff's ``/api/state``
    (``layout``, ``takeaway``, ``sub``, ``prov``, ``banner``, ``notices``, ``links``,
    ``linkable``, ``history``, ``canUndo``, ``canRedo``, ``marking``, ``dataDate``, ``window``,
    ``title``) plus the HUD, the scrubber's range, ``source`` (:func:`source_line`: what every
    printed page says beside its marking; null with no slide), the deck's ``pages`` /
    ``continued`` / ``more`` (:func:`deck_blob`: null at one slide) and — with ``regions`` — the
    MAIN, RAIL and BAR (the menu bar and its panes, LODESTAR 2.8) HTML the script swaps in. Reading it consumes the page's one-shot banner, as a page view
    always has."""

    model = page_model(st, page, today, made)
    compare = page == "compare"
    lay = model.layout
    linkable = linkable_rows(st) if compare else linkable_items(st)
    links = st.onepager_compare_links if compare else st.onepager_links
    drawn = _drawn(model.deck)
    scrub = None
    if lay is not None:
        first, last, span, value = scrub_range(lay, today)
        scrub = {
            "first": first.isoformat(),
            "last": last.isoformat(),
            "span": span,
            "value": value,
            "caption": f"{mdy(first)} \u2013 {mdy(last)}",
        }
    state: dict[str, Any] = {
        "page": page,
        "path": PAGES[page][0],
        "kind": model.kind,
        "title": model.title,
        "takeaway": model.head,
        "sub": _plain(model.sub_html),
        "prov": model.prov,
        "banner": (
            {"text": model.banner[0], "status": "warn" if model.banner[1] else "pass"}
            if model.banner
            else None
        ),
        "notices": [n.as_json() for n in model.notices],
        "hud": [{"label": k, "value": v, "tone": tone} for k, v, tone in model.hud],
        "layout": _layout_blob(model),
        "linkable": [{"key": k, "label": label, "row": row} for k, label, row in linkable],
        "links": [
            {
                "pred": ln.pred,
                "succ": ln.succ,
                "kind": ln.kind,
                "pred_label": ln.pred_label,
                "succ_label": ln.succ_label,
                "drawn": (ln.pred, ln.succ, ln.kind) in drawn,
            }
            for ln in links
        ],
        "history": history.labels(),
        "canUndo": bool(history.past),
        "canRedo": bool(history.future),
        "undoLabel": history.undo_label,
        "redoLabel": history.redo_label,
        "marking": marking_info(bool(getattr(st, "unclassified", False))),
        "dataDate": today.isoformat(),
        "dataDateChosen": st.onepager_today is not None,
        # DD: present ONLY while this page's document carries a status date — the date the clear
        # control returns to; an Excel list's state gains no key (F-4 of ATTACK-DD2)
        **_status_key(st, page),
        "window": [model.window[0].isoformat(), model.window[1].isoformat()]
        if model.window
        else None,
        "scrub": scrub,
        "loaded": {
            "timeline": timeline_doc(st) is not None,
            "prior": st.onepager_prior is not None,
            "current": st.onepager_current is not None,
            "risks": st.onepager_risks is not None,
        },
        "reveal": reveal,
        # the exports' source line, for the print (R-43): just before the pages keys
        "source": source_line(st, page, model.deck, made),
        # the deck's pages (R-28): LAST, all three null at one slide
        **deck_blob(model.deck),
    }
    if regions:
        state["regions"] = {
            "main": main_region(st, model, history, today),
            "rail": rail_region(st, model, history),
            # LODESTAR 2.8, item 12 (P9 fell: the header was never swapped): the menu bar
            "bar": bar_region(st, model, history),
        }
    return state


#: The studio's scripts, in load order: the painter, then the controller.
SCRIPTS: tuple[str, ...] = ("lodestar_slide.js", "lodestar_studio.js")


def studio_page(
    st: OnePagerSession,
    history: History,
    page: str,
    today: dt.date,
    made: dt.date,
) -> str:
    """The whole studio document for ``page`` — every control a working form (scripting off),
    and the state the script boots from in a non-executable JSON block."""

    state = studio_state(st, history, page, today, made)
    regions = state.pop("regions")
    # the boot block carries no pages (the page's own weight bound, R-28): with two or more
    # slides the script asks /api/state for them once, and takes nothing else from it. It KEEPS
    # ``source`` (R-50): a page of one slide never asks, and prints the line from this block
    state.pop("pages")
    work = (
        f"<main class=ls-main id=lsMain aria-live=polite>{regions['main']}</main>"
        f'<aside class=ls-rail id=lsRail aria-label="Studio controls">{regions["rail"]}</aside>'
    )
    path, label, _icon, _eyebrow = PAGES[page]
    program = program_of(st)
    return frame(
        label,
        work,
        bar=regions["bar"],
        path=path,
        unclassified=bool(getattr(st, "unclassified", False)),
        undo=history.undo_label,
        redo=history.redo_label,
        data=json_block("lsConfig", studio_config(program)) + json_block("lsState", state),
        scripts=SCRIPTS,
        page=page,
        program=program,
    )
