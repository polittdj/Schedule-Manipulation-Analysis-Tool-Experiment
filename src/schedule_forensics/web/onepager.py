"""The /onepager page: an Excel list becomes a swimlane one-pager and a PowerPoint slide
(ADR-0446) — columns A swimlane · B Unique ID · C item · D start · E finish · F complete since
ADR-0545 (a list without the Unique-ID column, A swimlane · B item · C start · D finish · E
complete since ADR-0539, and the older C date-or-range · D status layout are still read and
named) — with the operator's own LOGIC LINKS drawn between the items they pick (ADR-0539).

The page is the SLIDE's preview: ``static/onepager.js`` paints the layout the server computed
(:mod:`schedule_forensics.reports.onepager`) as one ``viewBox`` SVG in the slide's own
coordinates, and ⤓ POWERPOINT hands back the same layout as native shapes
(:mod:`schedule_forensics.reports.pptx`). Nothing here computes geometry.

Every decision the parser made is on the page by row number — the rows it skipped and why, the
swimlanes it merged, the swimlane a blank cell inherited — because a one-pager that silently
dropped a milestone is worse than one that refused the file. Strict CSP: the layout travels in
a non-executable JSON block (the ``launch.py`` idiom), never an inline script.

Layering: ``app`` -> ``onepager`` -> ``htmlkit`` / ``onepager_common`` (std-lib leaves) -> reports.
Nothing here imports ``web.app``, ``chrome``, ``components`` or ``state`` — so the engine never
loads behind this page, which is what lets LODESTAR (ADR-0539) run it with the std-lib alone.
"""

from __future__ import annotations

import datetime as dt
import json
from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING, Any

from schedule_forensics.reports.onepager import (
    DATE_STATUS,
    EXCEL_WORDS,
    FROM_SCHEDULE,
    START_FINISH,
    Deck,
    Layout,
    OnePagerDoc,
    Window,
    Words,
    _lane_key,
    build_deck,
    build_layout,
    deck_json,
    deck_lanes,
    deck_link_notes,
    deck_links,
    deck_notes,
    deck_trial,
    item_ident,
    item_label,
    layout_json,
    left_off_note,
    mdy,
    subtitle_for,
    window_text,
    windowed_doc,
    words,
)
from schedule_forensics.reports.onepager_links import (
    LINK_NAMES,
    LINK_TYPES,
    MAX_LINKS,
    Link,
    PlacedLink,
    gone_reason,
)
from schedule_forensics.reports.onepager_risks import OnePagerRisk, impact_label
from schedule_forensics.reports.onepager_tiers import months_said
from schedule_forensics.reports.tableset import Cell, Table, TableSet
from schedule_forensics.web.htmlkit import _e, _panel_head, _shell_tools, _utility_takeaway
from schedule_forensics.web.onepager_common import (
    PAGE_GENERATOR,
    cached_layout,
    dates_at_the_bar,
    ground_choices,
    hand_mark,
    lane_choices,
    link_key,
    snapshot,
    timeline_doc,
    timeline_source,
    with_rows,
)
from schedule_forensics.web.onepager_common import OnePagerSession as SessionState

if TYPE_CHECKING:
    from schedule_forensics.reports.onepager_compare import CompareLayout

#: The columns the intake expects — the page explains them, and the template export ships them.
#: Column B is each task's Unique ID (operator request 2026-11-30, ADR-0545): the number that
#: stays with the task from one month's list to the next, whatever its row or its name.
TEMPLATE_ROWS: tuple[tuple[Cell, ...], ...] = (
    ("Flight Manifests", 101, "Boots 1", "6/27/2027", "6/27/2027", ""),
    ("Flight Manifests", 102, "Boots 2", "3/28/2028", "3/28/2028", ""),
    ("Dallas", 103, "Uncrewed Lander Campaign", "4/20/2027", "6/20/2027", ""),
    ("Dallas", 104, "CDR", "9/25/2027", "9/25/2027", ""),
    ("Crew Life", 105, "MET Testing", "12/1/2026", "4/30/2027", "Complete"),
    ("Crew Life", 106, "MET On-Dock", "10/15/2026", "10/15/2026", "Complete"),
)
#: The header row the template ships — the one that settles the layout for the reader, and whose
#: column-B heading is what declares the Unique-ID column (``reports.onepager.has_uid_column``).
TEMPLATE_HEADER = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")


def onepager_template() -> TableSet:
    """A fill-in workbook in the intake's shape: swimlane · Unique ID · task or milestone · start
    · finish · complete (ADR-0545). The set's title heads Polaris²'s Word template; the Excel
    template — the one LODESTAR serves — carries only the table's own title, so LODESTAR never
    shows it."""
    return TableSet(
        "POLARIS² — One-Pager list",
        (Table("One-Pager list", TEMPLATE_HEADER, TEMPLATE_ROWS),),
    )


#: The upload's layout choice (ADR-0539): detect it, or say which one the workbook uses. The
#: choice is made BEFORE the workbook is read, so it names no column letter (ADR-0545): the same
#: two layouts sit one column to the right in a list with the Unique-ID column, and the page
#: states the letters it read (:func:`~schedule_forensics.reports.onepager.layout_name`).
LAYOUT_OPTIONS = (
    ("auto", "Detect the layout"),
    (START_FINISH, "Start · finish · complete (the template)"),
    (DATE_STATUS, "Older: one date or a range · status"),
)


def layout_select(select_id: str) -> str:
    """The upload form's layout choice — a plain select the drop submits with the file."""
    opts = "".join(f'<option value="{v}">{_e(label)}</option>' for v, label in LAYOUT_OPTIONS)
    return (
        f"<label class=op-layout-pick>Layout <select name=layout id={select_id}>{opts}"
        "</select></label>"
    )


def onepager_title(st: SessionState) -> str:
    """The slide title: the operator's own, else the workbook's name without its extension."""
    if st.onepager_title.strip():
        return st.onepager_title.strip()
    if st.onepager is not None and len(st.onepager.files) >= 2:
        # a Timeline of several schedules (LODESTAR 2.7, item 9): each file's name, joined
        stems = (name.rsplit(".", 1)[0] if "." in name else name for name in st.onepager.files)
        return " + ".join(stem.replace("_", " ").strip() for stem in stems) or "One-Pager"
    if st.onepager is not None:
        stem = (
            st.onepager.source.rsplit(".", 1)[0]
            if "." in st.onepager.source
            else st.onepager.source
        )
        return stem.replace("_", " ").strip() or "One-Pager"
    return "One-Pager"


def onepager_view(st: SessionState) -> tuple[OnePagerDoc | None, list[str]]:
    """``(doc, omitted)``: the session's list scoped to its date window (ADR-0527) — the slide,
    the PowerPoint, the takeaway, ▦ DATA and ⤓ EXCEL all read THIS — and one sentence per item
    the window left off. Without a window, the list itself and nothing omitted. The list is the
    Timeline as DRAWN (:func:`timeline_doc`): with the items added by hand (LODESTAR 2.8)."""
    doc = timeline_doc(st)
    if doc is None:
        return None, []
    return windowed_doc(doc, st.onepager_window)


def risks_view(st: SessionState, window: Window | None) -> tuple[list[OnePagerRisk], list[str]]:
    """``(kept, omitted)``: the session's risk register scoped to ``window`` (ADR-0544) — a
    risk whose date lies outside it is left off the slide, and NAMED, as an item would be."""
    reg = getattr(st, "onepager_risks", None)
    if reg is None:
        return [], []
    if window is None:
        return list(reg.risks), []
    kept = [r for r in reg.risks if window[0] <= r.date <= window[1]]
    gone = [r for r in reg.risks if not window[0] <= r.date <= window[1]]
    return kept, [f"risk: {r.lane} · {r.name} ({mdy(r.date)}, row {r.row})" for r in gone]


def risk_impacts(risks: list[OnePagerRisk]) -> dict[str, str]:
    """Each risk's impact text, by its key — what the slide sets after the risk's label."""
    return {r.key: impact_label(r) for r in risks}


def linkable_items(st: SessionState) -> list[tuple[str, str, int | None]]:
    """``(key, label, sheet row)`` for every item ON THE SLIDE — what a logic link may join, in
    sheet order."""
    view, _omitted = onepager_view(st)
    # an item added by hand stands on no sheet row (LODESTAR 2.8, item 8)
    return (
        [(it.key, item_label(it), None if it.manual else it.row) for it in view.items]
        if view is not None
        else []
    )


def linkable_lanes(st: SessionState) -> dict[str, str]:
    """Every item ON THE SLIDE by key -> its swimlane's name, whole — what
    :func:`option_label` must never cut."""
    view, _omitted = onepager_view(st)
    return {it.key: it.lane for it in view.items} if view is not None else {}


def linkable_places(st: SessionState) -> dict[str, str]:
    """Every item ON THE SLIDE of a SCHEDULE's document by key -> where it stands in the
    document's own words (:func:`~schedule_forensics.reports.onepager.words`): a task has no
    sheet row, and a picker tells two same-named ones apart by ``Unique ID 152`` (LODESTAR 2.5,
    CONTRACT G48; :func:`option_label`). ``{}`` for an Excel list: its picker names the sheet
    row, as it always did."""
    view, _omitted = onepager_view(st)
    said = words(view.derived if view is not None else "")
    if view is None or not said.schedule:
        return {}
    # a Timeline of several schedules: one Unique ID may stand in two files (LODESTAR 2.7, item 9)
    return {
        it.key: said.where(it) + (f" · {it.file}" if it.file and not it.manual else "")
        for it in view.items
    }


def link_idents(st: SessionState) -> dict[str, tuple[str, ...]]:
    """Every item of the list by key -> its identity (:func:`item_ident`) — what a logic link
    stores, and re-binds by when the list is uploaded again — the items added by hand too."""
    doc = timeline_doc(st)
    if doc is None:
        return {}
    return {it.key: item_ident(it.lane, it.name, it.start, it.finish) for it in doc.items}


def _link_context(st: SessionState) -> tuple[dict[str, str], dict[str, str]]:
    """``(names, absent)`` for the router: every item of the list by key, and the TRUE reason
    each link end not on the slide is missing — the date window hides it, its item is gone, or
    its name now matches other copies (:func:`gone_reason`)."""
    full, (view, _omitted) = timeline_doc(st), onepager_view(st)
    if full is None or view is None:
        return {}, {}
    names = {it.key: item_label(it) for it in full.items}
    shown = {it.key for it in view.items}
    absent = {k: "is outside the date window" for k in names if k not in shown}
    idents = link_idents(st)
    for ln in st.onepager_links:
        for key, ident in ((ln.pred, ln.pred_ident), (ln.succ, ln.succ_ident)):
            if key not in names:
                absent[key] = gone_reason(ident, idents)
    return names, absent


def onepager_layout(
    st: SessionState, today: dt.date, prepared: dt.date | None = None
) -> Layout | None:
    """The laid-out slide for the session's list, or ``None`` with nothing (usable) loaded — or
    nothing inside the date window. The operator's logic links are routed on it (ADR-0539).
    ``today`` is the slide's DATA DATE (the operator's, else the computer's — ADR-0541; in
    LODESTAR, the schedule's status date before the computer's — DD) and
    ``prepared`` the day the slide is made (``today`` when not given): the subtitle says both
    when they differ. Laid out once per state (ADR-0540, :func:`cached_layout`): the key is the
    whole list, the window, the title, both dates and every field of the links — read from ONE
    snapshot of the session, the same snapshot the layout reads (:func:`snapshot`), so a POST
    landing while the slide is laid out can never leave its state's slide under this key. The
    chosen timeline rows are no part of it: they are laid over the slide (:func:`with_rows`)."""
    snap = snapshot(st)
    made = today if prepared is None else prepared
    key = (
        snap.onepager,
        snap.onepager_window,
        snap.onepager_title,
        today,
        made,
        link_key(snap.onepager_links),
        snap.onepager_risks,
        snap.onepager_lane_colours,
        snap.onepager_lane_grounds,
        snap.onepager_manual,
        snap.onepager_manual_mark,
        snap.onepager_percent,
    )
    usual = cached_layout(st, "onepager", key, lambda: _onepager_layout(snap, today, made))
    return with_rows(st, "onepager", usual, snap.onepager_timescale)


def _onepager_layout(
    st: SessionState, today: dt.date, prepared: dt.date | None = None
) -> Layout | None:
    doc, _omitted = onepager_view(st)
    if doc is None or not doc.items:
        return None
    win = st.onepager_window
    names, absent = _link_context(st)
    risks, _omitted_risks = risks_view(st, win)
    impacts = risk_impacts(risks)
    lay = build_layout(
        doc.items,
        today,
        onepager_title(st),
        window=win,
        risks=risks,
        risk_impacts=impacts,
        derived=doc.derived,
        extra_fields=doc.extra_fields,
        lane_colours=lane_choices(st),
        lane_grounds=ground_choices(st),
        hand_mark=hand_mark(st),
        show_percent=st.onepager_percent,
    )
    return build_layout(
        doc.items,
        today,
        lay.title,
        subtitle_for(doc, len(lay.lanes), today, win, prepared, len(risks)),
        window=win,
        links=st.onepager_links,
        names=names,
        absent=absent,
        status_column=doc.status_column,
        risks=risks,
        risk_impacts=impacts,
        derived=doc.derived,
        extra_fields=doc.extra_fields,
        lane_colours=lane_choices(st),
        lane_grounds=ground_choices(st),
        hand_mark=hand_mark(st),
        show_percent=st.onepager_percent,
    )


def onepager_deck(st: SessionState, today: dt.date, prepared: dt.date | None = None) -> Deck | None:
    """THE PAGES of the session's list (LODESTAR 2.5, stage P — :func:`build_deck`), or ``None``
    exactly when :func:`onepager_layout` has nothing to draw: the old slide's snapshot and key,
    in the deck's OWN cache slot (``"onepager-deck"``: the old slide and the deck never evict
    each other). The subtitle counts the DECK's swimlanes — every swimlane of the list and of
    its risks (:func:`~.reports.onepager.deck_lanes`) — not those the old first build drew."""
    return _cached_deck(st, today, prepared)


def _cached_deck(st: SessionState, today: dt.date, prepared: dt.date | None = None) -> Deck | None:
    """:func:`onepager_deck`'s body — the trial (:func:`_deck_trial`) reads the SAME cached deck
    through it, never through the public name."""
    snap = snapshot(st)
    made = today if prepared is None else prepared
    key = (
        snap.onepager,
        snap.onepager_window,
        snap.onepager_title,
        today,
        made,
        link_key(snap.onepager_links),
        snap.onepager_risks,
        snap.onepager_lane_colours,
        snap.onepager_lane_grounds,
        snap.onepager_manual,
        snap.onepager_manual_mark,
        snap.onepager_percent,
    )
    usual = cached_layout(st, "onepager-deck", key, lambda: _onepager_deck(snap, today, made))
    return with_rows(st, "onepager-deck", usual, snap.onepager_timescale)


def _deck_inputs(
    st: SessionState, today: dt.date, prepared: dt.date | None = None
) -> dict[str, Any] | None:
    """:func:`build_deck`'s arguments for the session's list (``None``: nothing to draw) — ONE
    place, read by the deck and by its trial (:func:`_deck_trial`)."""
    doc, _omitted = onepager_view(st)
    if doc is None or not doc.items:
        return None
    win = st.onepager_window
    names, absent = _link_context(st)
    risks, _omitted_risks = risks_view(st, win)
    lanes = len({*(_lane_key(i.lane) for i in doc.items), *(_lane_key(r.lane) for r in risks)})
    return {
        "items": doc.items,
        "today": today,
        "title": onepager_title(st),
        "subtitle": subtitle_for(doc, lanes, today, win, prepared, len(risks)),
        "window": win,
        "links": st.onepager_links,
        "names": names,
        "absent": absent,
        "status_column": doc.status_column,
        "risks": risks,
        "risk_impacts": risk_impacts(risks),
        "derived": doc.derived,
        "extra_fields": doc.extra_fields,
        "lane_colours": lane_choices(st),
        "lane_grounds": ground_choices(st),
        "hand_mark": hand_mark(st),
        "show_percent": st.onepager_percent,
    }


def _onepager_deck(
    st: SessionState, today: dt.date, prepared: dt.date | None = None
) -> Deck | None:
    args = _deck_inputs(st, today, prepared)
    if args is None:
        return None
    return build_deck(**args)


def _deck_trial(
    st: SessionState, today: dt.date, prepared: dt.date | None = None
) -> Callable[[Sequence[str]], bool] | None:
    """The deck's OWN one-page trial (:func:`~.reports.onepager.deck_trial`; the deck oracle's
    ``slide_minimal`` (a), NOT independent): do two consecutive pages' items, by key, fit one
    page at the deck's size and in its column."""
    snap = snapshot(st)
    made = today if prepared is None else prepared
    deck = _cached_deck(st, today, prepared)
    args = _deck_inputs(snap, today, made)
    return None if deck is None or args is None else deck_trial(deck, **args)


#: A dropdown option names an item in at most this many characters — a long task name made the
#: whole page scroll sideways (ADR-0539's red team, measured at 1440 px).
_OPTION_NAME = 56
#: ... and the ITEM part (its name and dates) always keeps at least this many of them, however
#: long the swimlane's name before it is (ADR-0545).
_OPTION_ITEM = 24


def option_label(label: str, row: int | None, lane: str = "", place: str = "") -> str:
    """``swimlane · item (date) — row N``; the row tells two same-named items apart, as every
    other sentence on these pages does. A long label is cut with an ellipsis IN ITS ITEM PART
    ONLY: the swimlane's name is never abbreviated (operator ruling 2026-11-30, ADR-0545) — the
    cut once took a long swimlane name with it. ``lane`` is the item's swimlane as the label
    starts with it; with it the item part keeps what is left of :data:`_OPTION_NAME` characters
    after the swimlane, and never fewer than :data:`_OPTION_ITEM`. Without it (a label that
    names no swimlane) the whole label is the item part, as it always was. The option's
    ``title`` carries the whole label either way. ``place`` is where the item stands in its
    document's own words (:func:`linkable_places`) and stands in the row's place: a schedule's
    task has no sheet row, and reads ``— Unique ID 152``."""
    head = f"{lane} · " if lane and label.startswith(f"{lane} · ") else ""
    item = label[len(head) :]
    room = max(_OPTION_ITEM, _OPTION_NAME - len(head)) if head else _OPTION_NAME
    if len(item) > room:
        item = item[: room - 1] + "…"
    if place:
        return f"{head}{item} — {place}"
    return f"{head}{item} — row {row}" if row else f"{head}{item}"


def links_form(
    action: str,
    prefix: str,
    linkable: list[tuple[str, str, int | None]],
    message: str | None,
    is_error: bool,
    lanes: dict[str, str] | None = None,
) -> str:
    """The Logic links control ABOVE the slide (ADR-0539), the same on both pages: pick a From
    and a To — or click them on the slide, first From then To (``static/onepager_links.js``
    fills these very selects) — choose the type, add. A plain POST form: it works with no
    script at all, and the selects are the keyboard path. ``data-sf-nopersist`` keeps
    ``persist.js`` from restoring the pair just added (it would be re-submitted as a duplicate).
    The result of the last link action shows HERE, where the browser lands after it. ``lanes``
    (key -> swimlane) lets an option keep its swimlane's name whole (:func:`option_label`)."""
    if not linkable:
        return ""
    lanes = lanes or {}
    opts = "".join(
        f'<option value="{_e(k)}" title="{_e(label)}">'
        f"{_e(option_label(label, row, lanes.get(k, '')))}</option>"
        for k, label, row in linkable
    )
    kinds = "".join(
        f'<option value="{k}"{" selected" if k == "FS" else ""}>{_e(LINK_NAMES[k])} ({k})</option>'
        for k in LINK_TYPES
    )
    shown = ""
    if message:
        cls, role = ("notice warn", "alert") if is_error else ("notice ok", "status")
        shown = f'<div class="{cls}" role={role}>{_e(message)}</div>'
    return f"""<section class=op-links id={prefix}Links data-noprint=1 data-sf-nopersist aria-labelledby={prefix}LinksHead>
<h3 id={prefix}LinksHead class=op-links-head>Logic links</h3>
<p class=muted>Show the logic between two items — and only that logic. Pick the <b>From</b> (the predecessor) and
the <b>To</b> (the successor), or click them on the slide, first From then To; choose the type and add the link.
Add as many pairs as you need (up to {MAX_LINKS}): a link whose two items are on the same slide is drawn on it as an arrow
and exported to PowerPoint as one; any other link is named under the slide, with the reason.</p>
{shown}<form action="{action}" method=post class=op-link-form id={prefix}LinkForm data-sf-nopersist>
<input type=hidden name=action value=add>
<label>From <select name=pred id={prefix}LinkFrom required data-no-i18n data-sf-nopersist><option value="">— pick the predecessor —</option>{opts}</select></label>
<label>To <select name=succ id={prefix}LinkTo required data-no-i18n data-sf-nopersist><option value="">— pick the successor —</option>{opts}</select></label>
<label>Type <select name=kind id={prefix}LinkKind data-sf-nopersist>{kinds}</select></label>
<button type=submit>Add logic link</button>
<span class=op-link-hint id={prefix}LinkHint role=status aria-live=polite></span>
</form>
</section>"""  # nosec B608 (HTML, not SQL)


def links_list(
    action: str,
    prefix: str,
    links: tuple[Link, ...],
    drawn: list[PlacedLink],
    notes: list[str],
    slides: int = 1,
) -> str:
    """BELOW the slide: every link the operator made, each with its own Remove, and — in a block
    of its own, because a link not drawn is an omission, not an assumption — every link the
    slide does NOT draw, with the reason. Every other link IS drawn: its shaft runs under the
    items and its head over them (ADR-0543), so none is ever drawn "over" anything.

    A DECK (LODESTAR 2.5, stage Pq) hands its ``slides``, every link drawn on ANY of them
    (:func:`~.reports.onepager.deck_links`) and its notes, each once
    (:func:`~.reports.onepager.deck_link_notes`). The header counts LINKS not drawn — a link
    joining two slides is drawn on neither and carries a note at each end, so a count of the
    notes would say "2 of 2" for one link (A178's R-29). NUMBERS."""
    if not links:
        return ""
    on_slide = {(d.pred, d.succ, d.kind) for d in drawn}
    not_drawn = sum(1 for ln in links if (ln.pred, ln.succ, ln.kind) not in on_slide)
    items = ""
    for ln in links:
        shown = (ln.pred, ln.succ, ln.kind) in on_slide
        state = "" if shown else ' <span class="op-link-off">— not drawn (see below)</span>'
        what = f"{ln.pred_label} → {ln.succ_label} ({ln.kind})"
        items += (
            f"<li><span data-no-i18n>{_e(ln.pred_label)} → {_e(ln.succ_label)}</span> · "
            f"{_e(LINK_NAMES.get(ln.kind, ln.kind))}{state}"
            f'<form action="{action}" method=post class=op-link-remove data-noprint=1 data-sf-nopersist>'
            "<input type=hidden name=action value=remove>"
            f'<input type=hidden name=pred value="{_e(ln.pred)}">'
            f'<input type=hidden name=succ value="{_e(ln.succ)}">'
            f'<input type=hidden name=kind value="{_e(ln.kind)}">'
            f'<button type=submit class=linkbtn aria-label="Remove logic link {_e(what)}">Remove</button>'
            "</form></li>"
        )
    missing = (
        f'<div class="notice warn" role=alert><b>Logic links not drawn — {not_drawn} of '
        f"{len(links)}</b><ul class=op-notes>"
        + "".join(f"<li>{_e(n)}</li>" for n in notes)
        + "</ul></div>"
        if notes
        else ""
    )
    where = "this slide" if slides < 2 else "these slides"
    return f"""<section class=op-link-listing id={prefix}LinkList aria-label="Logic links on {where}">
<ul class=op-link-list>{items}</ul>
<form action="{action}" method=post class=op-link-clear data-noprint=1 data-sf-nopersist><input type=hidden name=action value=clear>
<button type=submit>Remove all links</button></form>
{missing}
</section>"""


def window_form(action: str, window: Window | None) -> str:
    """The date-window control (ADR-0527): two dates and Apply, plus "Show all dates" once a window
    is set. A plain POST form — no script, so it works under the strict CSP and without JS."""
    start = window[0].isoformat() if window else ""
    end = window[1].isoformat() if window else ""
    clear = "<button type=submit name=action value=clear>Show all dates</button>" if window else ""
    return (
        f'<form action="{action}" method=post class="op-title-form op-window-form">'
        f'<label>From <input type=date name=start value="{start}" required></label>'
        f'<label>To <input type=date name=end value="{end}" required></label>'
        f"<button type=submit name=action value=apply>Apply dates</button>{clear}</form>"
    )


def today_form(action: str, today: dt.date, chosen: bool) -> str:
    """The DATA DATE control (ADR-0541): the date the slide's red line, its caption and its
    legend entry are drawn at — ONE setting for both One-Pager pages. ``today`` is the date in
    force (the operator's when ``chosen``, else the computer's), shown in the input; "Use the
    computer's date" appears once one is set. A plain POST form, as the window's."""
    clear = (
        "<button type=submit name=action value=clear>Use the computer's date</button>"
        if chosen
        else ""
    )
    return (
        f'<form action="{action}" method=post class="op-title-form op-today-form" '
        'title="The data date: the red line on both One-Pager slides, their caption and legend, and every PowerPoint">'
        f'<label>Data date <input type=date name=today value="{today.isoformat()}" required></label>'
        f"<button type=submit name=action value=apply>Apply data date</button>{clear}</form>"
    )


def today_words(today: dt.date, chosen: bool, *, basis: str = "") -> str:
    """How the takeaway names the data date in force: set by the operator, else ``basis`` (DD:
    where the date came from, when it was not the computer's — LODESTAR only), else the
    computer's."""
    return f"the data date is {today.isoformat()}" + (
        " (set with the Data date control)"
        if chosen
        else f" ({basis})"
        if basis
        else " (the computer's date)"
    )


#: What a date window leaves its omitted items off, after "the slide and " — by whether the page has
#: a CHANGE LOG (Compare, ADR-0545). The log is the complete record and no window narrows it, so on
#: Compare the notice says which rows of "▦ DATA" are the window's (the review of 2026-12-01).
WINDOW_LEAVES_OFF = {
    False: "▦ DATA.",
    True: "the compared rows of ▦ DATA — the change log keeps every one that changed.",
}
#: ... and what it does NOT leave them off, said right after (LAW 1; LODESTAR 2.10.1, ADR-0584).
#: Until then the notice named the PowerPoint and the Excel list among the things they are off,
#: and every file either program exports holds them: in its record, and in a workbook (or its Word
#: twin) in plain view too. "File" and no list of formats: true of each one, today's and the next.
WINDOW_STILL_HELD = "An exported file still holds them, with their names and dates:"


def window_notice(
    window: Window | None, shown: int, total: int, omitted: list[str], log: bool = False
) -> str:
    """The window, stated: how many items it shows, that an exported file still holds the others,
    and every one it left off, by name. ``log``: the page has a change log the window does not
    narrow (:data:`WINDOW_LEAVES_OFF`)."""
    if window is None:
        return ""
    head = (
        f"Date window {window[0].isoformat()} to {window[1].isoformat()}: showing {shown} of "
        f"{total} item(s)"
        + (
            f"; {len(omitted)} wholly outside it are left off the slide and "
            f"{WINDOW_LEAVES_OFF[log]} {WINDOW_STILL_HELD}"
            if omitted
            else " — none lies wholly outside it."
        )
    )
    return (
        _notice_list(head, tuple(omitted), "ok", "status")
        if omitted
        else (f'<div class="notice ok" role=status>{_e(head)}</div>')
    )


def _notice_list(heading: str, items: tuple[str, ...], cls: str, role: str) -> str:
    if not items:
        return ""
    lis = "".join(f"<li>{_e(x)}</li>" for x in items)
    return f'<div class="notice {cls}" role={role}><b>{_e(heading)}</b><ul class=op-notes>{lis}</ul></div>'


def _data_table(doc: OnePagerDoc) -> str:
    """The ▦ DATA drawer: the parsed list, one row per item, in sheet order — with each task's
    Unique ID when the list has the column (ADR-0545; a list without it shows the table it
    always did)."""
    ids = bool(doc.uid_column)
    rows = "".join(
        f"<tr><td>{_e(i.lane)}</td>"
        + (f"<td data-no-i18n>{_e(i.uid) or '—'}</td>" if ids else "")
        + f"<td>{_e(i.name)}</td>"
        f"<td>{'Milestone' if i.milestone else 'Activity'}</td>"
        f"<td data-no-i18n>{i.start.isoformat()}</td><td data-no-i18n>{i.finish.isoformat()}</td>"
        f"<td data-no-i18n>{i.row}</td></tr>"
        for i in doc.items
    )
    return (
        '<div class=sf-drawer hidden><table class="op-table sf-datatable">'
        f"<caption>Parsed rows — swimlane, {'Unique ID, ' if ids else ''}item, type, start, "
        "finish, sheet row</caption>"
        f"<thead><tr><th>Swimlane</th>{'<th>Unique ID</th>' if ids else ''}<th>Item</th>"
        "<th>Type</th><th>Start</th><th>Finish</th>"
        f"<th>Row</th></tr></thead><tbody>{rows}</tbody></table></div>"
    )


def left_off_notice(
    lay: Layout | CompareLayout, said: Words = EXCEL_WORDS
) -> tuple[str, tuple[str, ...], tuple[str, ...]]:
    """``(lead sentence, the rows left off, the layout's other notes)`` — ADR-0545, capacity.

    A list that does not fit one slide at the smallest size leaves its LAST rows off it, and the
    layout names them (``left_off``). That is an omission, not an assumption: both programs give
    it a notice of its own — the layout's sentence saying how many rows and why, then one line
    per row — and keep it out of "Read with an assumption". ``("", (), notes)`` when the slide
    holds its whole list.

    The layout says its one-sentence form of the names in its document's words — a list's, or a
    schedule's tasks (:func:`~schedule_forensics.reports.onepager.left_off_note`) — and a layout
    carries no word of which: the note is recognised in EITHER wording (attack SK8A-01). ``said``
    (:func:`~schedule_forensics.reports.onepager.words`) is only the fallback lead's: a caller
    that names no document keeps today's words."""
    gone = tuple(lay.left_off)
    if not gone:
        return "", (), tuple(lay.notes)
    # the layout's own one-sentence form of the same names, in a list's words or a schedule's
    named = {*left_off_note(gone), *left_off_note(gone, words(FROM_SCHEDULE))}
    notes = [n for n in lay.notes if n not in named]
    lead = next((n for n in notes if "does not fit one slide" in n), "")
    rest = tuple(n for n in notes if n != lead)
    return lead or (LEFT_OFF_LEAD_TASKS if said.schedule else LEFT_OFF_LEAD), gone, rest


#: What the left-off notice says when the layout's own density sentence is not among its notes.
LEFT_OFF_LEAD = (
    "The slide cannot hold every row at the smallest size: the rows below are left off it. "
    "Every row is still in the data and in the Excel export."
)
#: ... of a schedule's slide, or a pair of schedules' (a schedule holds no rows).
LEFT_OFF_LEAD_TASKS = (
    "The slide cannot hold every selected task at the smallest size: the tasks below are left "
    "off it. Every task is still in the data and in the Excel export."
)


def left_off_block(lay: Layout | CompareLayout) -> tuple[str, tuple[str, ...]]:
    """``(the left-off notice as HTML — "" when nothing is left off, the layout's other
    notes)`` for the two Polaris² pages (:func:`left_off_notice`)."""
    lead, gone, rest = left_off_notice(lay)
    if not gone:
        return "", rest
    lis = "".join(f"<li>{_e(x)}</li>" for x in gone)
    return (
        f'<div class="notice warn" role=alert id=opLeftOff><b>Rows left off the slide — '
        f"{len(gone)}</b><p>{_e(lead)}</p><ul class=op-notes>{lis}</ul></div>",
        rest,
    )


#: What a page that draws ONE slide of a deck of ``k`` says, ``k >= 2`` only (LODESTAR 2.5, stage
#: Pq — A178's R-33): its own status notice, counts only. G5's pager (Pj) removes it when it
#: shows every slide; until then the page paints slide 1 and the export and ▦ DATA hold the rest.
DECK_PAGE_NOTE = (
    "This page draws slide 1 of {k}. ⤓ POWERPOINT holds all {k} slides, and ▦ DATA lists every "
    "item."
)


def deck_page_note(k: int, prefix: str) -> str:
    """The page's notice of :data:`DECK_PAGE_NOTE` (``id={prefix}DeckNote``), ``""`` at ``k < 2``."""
    if k < 2:
        return ""
    return f'<div class="notice ok" role=status id={prefix}DeckNote>{_e(DECK_PAGE_NOTE.format(k=k))}</div>'


def deck_pages_blob(prefix: str, pages: dict[str, Any] | None) -> str:
    """Every page of a deck of two or more for G5's pager (``<script id={prefix}Pages>``: the
    whole deck JSON, page 1 included — A178's R-28), escaped as the slide's own blob; ``""``
    when ``pages`` is ``None`` (one slide: the page is H's)."""
    if pages is None:
        return ""
    blob = json.dumps(pages).replace("<", "\\u003c")
    return f'\n<script id={prefix}Pages type="application/json">{blob}</script>'


def what_you_see(k: int) -> str:
    """The read-me's first words: the one slide, or one slide of the deck's ``k``."""
    return "What you see is the slide:" if k < 2 else f"What you see is one slide of the {k}:"


#: The intake's columns, stated once for both pages and both programs (ADR-0539; the Unique-ID
#: column since ADR-0545 — the operator's request of 2026-11-30).
COLUMNS_HELP = """<b>A</b> the swimlane name, <b>B</b> the task's <b>Unique ID</b>, <b>C</b>
      the task or milestone name, <b>D</b> the <b>start</b> date, <b>E</b> the <b>finish</b>
      date, <b>F</b> complete. The Unique ID is the number or code that stays with a task from
      one list to the next &mdash; Compare matches two lists by it, whatever row a task sits on
      and whatever it is called now &mdash; and row 1 must be the header row: its column-B
      heading (Unique ID, UID, ID, Task ID or Activity ID) is what says the column is there. A
      row whose start and finish are the same day &mdash; or that has only one date &mdash; is a
      <b>milestone</b> (a diamond), except that a lone month such as <code>Jan 2027</code> is
      drawn across the whole month; otherwise it is an <b>activity</b> (a bar). Column <b>F</b>
      is a status word: Complete, Completed, Done, Finished, Closed, Yes, X, TRUE, a check mark
      (&#10003; &#10004; &#9745; &#9989;) or 100% stored as text draws a check beside the item. A
      number is not read as complete &mdash; Excel keeps a typed 100% as the number 1 &mdash; and
      the page names that cell. A list <b>without</b> the Unique ID column &mdash; <b>A</b>
      swimlane, <b>B</b> name, <b>C</b> start, <b>D</b> finish, <b>E</b> complete &mdash; is still
      read exactly as before, and so is the older layout (one date or a range such as
      <code>04/20/2027 - 06/20/2027</code>, then the status): the page says so when it reads that
      one, and the slide names the column it read the status from."""


def _dropzone(st: SessionState, *, loaded: bool) -> str:
    verb = "Replace the list" if loaded else "Drop the Excel list here, or"
    return f"""<div class=panel>
  <form id=opForm action="/onepager/upload" method=post enctype="multipart/form-data">
  <div id=opDrop class=dropzone>
    <div class=dz-icon>&#8682;</div>
    <p class=dz-title>{verb}
      <button type=button class=linkbtn id=opPick>choose a file&hellip;</button></p>
    <p class=muted>One sheet: {COLUMNS_HELP} Any number of rows per swimlane; blank rows between
      swimlanes are fine. <a href="/export/xlsx/onepager-template" download>Download the template</a>.</p>
    <p class=op-layout-row>{layout_select("opLayout")}</p>
    <input type=file id=opFile name=file accept=".xlsx" hidden>
    <noscript><button type=submit>Upload</button></noscript>
  </div>
  </form>
</div>"""


#: The panel toolkit (▦ / ⤓ / ⛶, a per-page include like every converted page) and the painter +
#: drop-zone intake, one static file each (strict CSP: never inline).
_SCRIPT = (
    '<script src="/static/panelkit.js"></script><script src="/static/onepager_links.js"></script>'
    '<script src="/static/onepager.js"></script>'
)


#: How the Timeline's empty takeaway BEGINS in both programs — the part they share. What follows
#: it is each program's own invitation: this page takes an Excel list and nothing else; LODESTAR
#: also takes a schedule and says so (``lodestar_studio.TIMELINE_EMPTY`` — LODESTAR 2.5, CONTRACT
#: G32: the change falls mid-sentence, so the shared base is the head alone).
EMPTY_HEAD = "No list loaded — "
#: What THIS page says with no usable list: ``(takeaway, its line)``. The line is the base of
#: LODESTAR's own, which adds what a schedule gives; the takeaway is Polaris²'s alone.
EMPTY_SENTENCES: tuple[str, str] = (
    f"{EMPTY_HEAD}drop an Excel list to build the one-pager.",
    "Swimlane · Unique ID · task or milestone · start · finish · complete. The page draws the slide, "
    "draws the logic links you pick, and exports it to PowerPoint as editable shapes.",
)


def window_empty_sentences(doc: OnePagerDoc, win: Window) -> tuple[str, str]:
    """``(takeaway, its line — HTML)`` when the date window holds no item of the list."""
    return (
        f"No item of {len(doc.items)} falls inside the date window {window_text(win)}.",
        f"From <b>{_e(doc.source)}</b>. Widen the window, or show all dates.",
    )


def slide_sentences(
    lay: Layout,
    view: OnePagerDoc,
    doc: OnePagerDoc,
    win: Window | None,
    today: dt.date,
    chosen: bool,
    slides: int = 1,
    lanes: int | None = None,
    *,
    basis: str = "",
) -> tuple[str, str, str]:
    """``(takeaway — plain text, its line — HTML, provenance — plain text)`` of a drawn slide:
    ONE copy of the sentences, read by this page and by LODESTAR's studio (ADR-0543). A DECK
    (LODESTAR 2.5) passes its ``slides`` and its swimlanes (``lanes``,
    :func:`~.reports.onepager.deck_lanes`); the defaults are the one slide's own words."""
    ms = sum(i.milestone for i in view.items)
    drawn = len(lay.lanes) if lanes is None else lanes
    on = "one slide" if slides < 2 else f"{slides} slides"
    span = (
        f"the date window {window_text(win)}"
        if win is not None
        # with timeline rows of the analyst's own the slide may show no calendar year: its months
        else months_said(lay)
        if lay.tiers
        else f"{lay.years[0].label} to {lay.years[-1].label}"
    )
    head = (
        f"{drawn} swimlanes, {ms} milestones and {len(view.items) - ms} activities on {on} "
        f"— {span}."
    )
    # where an item's dates are on the slide — said as the slide draws them (the switch,
    # :func:`~.onepager_common.dates_at_the_bar`; LODESTAR 2.4: at a bar's two ends)
    bars = (
        "Every bar carries its name, its start date at its left end and its finish date at its "
        "right end — beside the bar, or inside it where there is no room beside it (a bar with "
        "no room for its dates either way keeps both after its name); every diamond carries its "
        "name and its date"
        if dates_at_the_bar()
        else "Every bar is labelled with its name and its start and finish dates, every diamond "
        "with its name and its date"
    )
    sub = (
        f"From <b>{_e(doc.source)}</b>; {today_words(today, chosen, basis=basis)}. {bars}, and every swimlane "
        "name is set whole; ⤓ POWERPOINT exports "
        + ("the same slide" if slides < 2 else f"the {slides} slides")
        + " as native, editable shapes."
    )
    wtag = f" · WINDOW {win[0].isoformat()} to {win[1].isoformat()}" if win is not None else ""
    return head, sub, f"SOURCE: {doc.source} · DATA DATE {today.isoformat()}{wtag}"


def _onepager_body(st: SessionState, today: dt.date, prepared: dt.date | None = None) -> str:
    """The page body. ``today`` is the data date in force (the operator's when the session holds
    one, else the computer's); ``prepared`` the computer's date (``today`` when not given)."""
    doc = st.onepager
    chosen = st.onepager_today is not None
    banner = ""
    if st.onepager_msg:
        cls, role = ("notice warn", "alert") if st.onepager_is_error else ("notice ok", "status")
        banner = f'<div class="{cls}" role={role}>{_e(st.onepager_msg)}</div>'
        st.onepager_msg = None
        st.onepager_is_error = False
    # the page lays out the DECK (LODESTAR 2.5, stage Pq): page 1 is the slide it paints; a deck
    # of two or more also hands every page to the pager (G5) — nothing is left off for space
    deck = onepager_deck(st, today, prepared)
    lay = None if deck is None else deck.pages[0]
    win = st.onepager_window
    view, omitted = onepager_view(st)
    if lay is None and doc is not None and doc.items and win is not None:
        # the window holds nothing: say so, and keep the control that clears it on the page
        take = _utility_takeaway(*window_empty_sentences(doc, win))
        return (
            f'{take}{banner}<div class="viz-controls" data-noprint=1>'
            f"{window_form('/onepager/window', win)}</div>"
            f"{window_notice(win, 0, len(doc.items), omitted)}"
            f"{_dropzone(st, loaded=True)}{_SCRIPT}"
        )
    if deck is None or lay is None or doc is None or view is None:
        take = _utility_takeaway(*EMPTY_SENTENCES)
        problems = _notice_list("Rows skipped", doc.problems, "warn", "alert") if doc else ""
        return f"{take}{banner}{problems}{_dropzone(st, loaded=False)}{_SCRIPT}"
    k = len(deck.pages)
    head, sub, prov_text = slide_sentences(
        lay, view, doc, win, today, chosen, slides=k, lanes=deck_lanes(deck)
    )
    take = _utility_takeaway(head, sub)
    blob = json.dumps(layout_json(lay)).replace("<", "\\u003c")
    pages = deck_pages_blob("op", deck_json(deck) if k > 1 else None)
    prov = f"<span class=prov-chip data-no-i18n>{_e(prov_text)}</span>"
    # the exports' own source line, on the slide's host at every K (LAW 1; LODESTAR 2.5, stage
    # Ps). Stage Ps writes the word and prints nothing: the attribute is what the print of stage
    # G5 (Pj, ruling R-44) is to read and set beside the marking, and until that stage no
    # printed sheet of this page says it. Its date is taken as the export actions take it:
    # ``prepared`` whenever it is given — every route of both programs gives it, and gives the
    # computer's date — and, with no ``prepared``, the date this was given as ``today`` (the
    # data date, if that is what it was given)
    source = timeline_source(view, today if prepared is None else prepared, PAGE_GENERATOR)
    tools = _shell_tools(export_title="Export the parsed list (swimlane · item · dates) to Excel")
    data_btn = (
        '<button type=button data-sf-data aria-pressed=false aria-label="Show the parsed rows">'
        "▦ DATA</button>"
    )
    tools = tools.replace(
        "<div class=sf-tools data-noprint=1>", f"<div class=sf-tools data-noprint=1>{data_btn}", 1
    )
    controls = f"""<div class=viz-controls data-noprint=1>
<form action="/onepager/title" method=post class=op-title-form>
<label>Slide title <input type=text name=title value="{_e(onepager_title(st))}" maxlength=120 size=48></label>
<button type=submit>Apply</button></form>
{window_form("/onepager/window", win)}
{today_form("/onepager/today", today, chosen)}
<a class="btn op-pptx" id=opPptx href="/export/pptx/onepager" download>&#11015; POWERPOINT</a>
<form action="/onepager/clear" method=post class=op-clear-form><button type=submit>Clear the list</button></form>
</div>"""
    link_msg, link_error = st.onepager_links_msg, st.onepager_links_is_error
    st.onepager_links_msg, st.onepager_links_is_error = None, False
    # a deck leaves nothing off: its notes (page 1's first — the K-slides sentence) are read as
    # assumptions; a page that paints slide 1 of K says so in a notice of its own
    deck_note = deck_page_note(k, "op")
    notes = _notice_list(
        "Read with an assumption",
        tuple(deck_notes(deck)) + ((doc.layout_note,) if doc.layout_note else ()) + doc.notes,
        "ok",
        "status",
    )
    # the status column's words it could not read — named by the column the sheet used
    notes += _notice_list(
        f"Column {doc.status_column}" if doc.status_column else "Status column",
        doc.completion_notes,
        "ok",
        "status",
    )
    problems = _notice_list("Rows skipped", doc.problems, "warn", "alert")
    notes += window_notice(win, len(view.items), len(doc.items), omitted)
    if lay.today_note:
        notes += f'<div class="notice ok" role=status>{_e(lay.today_note)}</div>'
    # what the read-me says of an item's dates, as the slide draws them (dates_at_the_bar)
    labelled = (
        "each with its name and its dates, a bar's start date at its left end and its finish "
        "date at its right end (inside the bar where there is no room beside it)"
        if dates_at_the_bar()
        else "each labelled with its name and its dates"
    )
    return f"""{take}{banner}{problems}{deck_note}{notes}
<div class=panel data-export="/export/xlsx/onepager">
{_panel_head("One-Pager timeline", tools=tools, prov=prov)}
<p class=muted>{what_you_see(k)} 16:9, one tinted band per swimlane with its name set whole, bars
for activities and diamonds for milestones, {labelled}, a check beside
what the status column marks complete, the logic links you add
as arrows, dotted month lines under a month/year header, the red line at the data date (the computer's
date unless you set one), and the legend along the bottom. Hover any bar or diamond for its dates; click
two of them to link them.</p>
{controls}
{links_form("/onepager/links", "op", linkable_items(st), link_msg, link_error, linkable_lanes(st))}
<div id=opHost class="op-host chart-host" role=img aria-label="{_e(lay.title)}" data-source="{_e(source)}"></div>
<script id=opData type="application/json">{blob}</script>{pages}
{links_list("/onepager/links", "op", st.onepager_links, deck_links(deck), deck_link_notes(deck), k)}
{_data_table(view)}
</div>
{_dropzone(st, loaded=True)}{_SCRIPT}"""
