"""The /onepager-compare page: two One-Pager Excel lists — a PRIOR and a CURRENT — as one
swimlane slide that shows what moved, and a PowerPoint slide of the same (ADR-0465), with the
operator's own LOGIC LINKS drawn between current positions (ADR-0539).

The page is the SLIDE's preview: ``static/onepager_compare.js`` paints the layout the server
computed (:mod:`schedule_forensics.reports.onepager_compare`) as one ``viewBox`` SVG, and
⤓ POWERPOINT hands back the same layout as native shapes
(:func:`schedule_forensics.reports.pptx.render_onepager_compare_pptx`). Nothing here computes
geometry or a delta.

What the page must never do is guess: which list is PRIOR is the operator's choice at the two
slots (never a file name); when both lists carry the Unique-ID column a task is matched BY ITS
UNIQUE ID, whatever its row, name or swimlane — drawn once, under its current name, the rename
or the move written in the CHANGE LOG (ADR-0545) — and otherwise on its swimlane and name, where
a row with no partner is NEW or REMOVED by name (a rename or a swimlane move then reads as one of
each, and the page says so); a name that repeats under one swimlane pairs only copy-for-copy on
an IDENTICAL date — unchanged, drawn once — and never by elimination, so copies left over in
both lists are DUPLICATE NAME and compared with nothing (ADR-0524); every move is in CALENDAR
days because the list carries no calendar; the status column is read as a STATUS word and every
word it could not read is named. Every one of those rules is on the page, in the open — the
matching mode in a notice of its own, and every change in the change log under the slide.

Layering: ``app`` -> ``onepager_compare`` -> ``htmlkit`` / ``onepager_common`` (std-lib leaves) -> reports.
Nothing here imports ``web.app``, ``chrome``, ``components`` or ``state`` — so the engine never
loads behind this page, which is what lets LODESTAR (ADR-0539) run it with the std-lib alone.
"""

from __future__ import annotations

import datetime as dt
import json
from collections.abc import Callable, Sequence
from dataclasses import replace
from typing import Any

from schedule_forensics.reports.onepager import (
    DATE_STATUS,
    Deck,
    OnePagerDoc,
    Window,
    deck_link_notes,
    deck_links,
    deck_notes,
    item_ident,
    waits_for_fields,
    window_text,
    words,
)
from schedule_forensics.reports.onepager_compare import (
    CompareDoc,
    CompareLayout,
    CompareRow,
    LaneSummary,
    build_compare_deck,
    build_compare_layout,
    change_log,
    change_log_scope,
    compare_deck_json,
    compare_deck_trial,
    compare_layout_json,
    compare_onepager_docs,
    compare_subtitle,
    complete_count,
    delta_text,
    push_words,
    row_label,
    split_problems,
    window_compare,
)
from schedule_forensics.reports.onepager_links import gone_reason
from schedule_forensics.reports.onepager_tiers import timescaled
from schedule_forensics.reports.schedule_push import NOT_HELD, NOT_SCHEDULES
from schedule_forensics.web.htmlkit import _e, _panel_head, _shell_tools, _utility_takeaway
from schedule_forensics.web.onepager import (
    COLUMNS_HELP,
    deck_page_note,
    deck_pages_blob,
    layout_select,
    links_form,
    links_list,
    risk_impacts,
    risks_view,
    today_form,
    today_words,
    what_you_see,
    window_form,
    window_notice,
)
from schedule_forensics.web.onepager_common import (
    COMPARE_EXPLAINER,
    PAGE_GENERATOR,
    cached_layout,
    compare_source,
    dates_at_the_bar,
    ground_choices,
    ids_read,
    lane_choices,
    link_key,
    snapshot,
    uid_card,
)
from schedule_forensics.web.onepager_common import OnePagerSession as SessionState


def _stem(source: str) -> str:
    stem = source.rsplit(".", 1)[0] if "." in source else source
    return stem.replace("_", " ").strip()


def onepager_compare_title(st: SessionState) -> str:
    """The slide title: the operator's own, else ``prior stem → current stem``."""
    if st.onepager_compare_title.strip():
        return st.onepager_compare_title.strip()
    if st.onepager_prior is not None and st.onepager_current is not None:
        return (
            f"{_stem(st.onepager_prior.source) or 'prior'} → "
            f"{_stem(st.onepager_current.source) or 'current'}"
        )
    return "One-Pager compare"


def onepager_compare_doc(st: SessionState) -> CompareDoc | None:
    """The comparison, or ``None`` until BOTH slots hold a list (either may be empty of items —
    an all-NEW or all-REMOVED comparison is an honest one).

    The ONE gate of a pair that waits (LODESTAR 2.5): while either slot holds a schedule with no
    swimlane field or include flag chosen (:func:`~schedule_forensics.reports.onepager.
    waits_for_fields`), NOTHING is compared — the comparison holds no item of either side, as
    two such schedules' always did — so the page, the takeaway, the tables, the change log and
    every export say no "N removed" of tasks that were never drawn. Never ``None`` for it: the
    workbook of such a pair is still written, and restores."""
    prior, current = st.onepager_prior, st.onepager_current
    if prior is None or current is None:
        return None
    if waits_for_fields(prior) or waits_for_fields(current):
        return compare_onepager_docs(_itemless(prior), _itemless(current))
    return compare_onepager_docs(prior, current)


def _itemless(doc: OnePagerDoc) -> OnePagerDoc:
    """``doc`` with no item to compare (itself when it has none)."""
    return replace(doc, items=()) if doc.items else doc


def onepager_compare_view(st: SessionState) -> tuple[CompareDoc | None, list[str]]:
    """``(doc, omitted)``: the comparison scoped to its date window (ADR-0527) — a row stays when
    its prior OR its current position touches the window — with the summaries recounted over what
    stays, and one sentence per row left off. The slide, the PowerPoint, the takeaway, the ▦ DATA
    and per-swimlane tables and ⤓ EXCEL's compared rows and summary read THIS. Without a window,
    the comparison itself. The CHANGE LOG does not read it: :func:`change_log_doc`."""
    doc = onepager_compare_doc(st)
    if doc is None:
        return None, []
    return window_compare(doc, st.onepager_compare_window)


def change_log_doc(st: SessionState) -> CompareDoc | None:
    """The comparison the CHANGE LOG is read from, wherever it is shown or exported — this
    page's panel, LODESTAR's DATA drawer, the Excel export's "Change log" sheet, and the count
    behind a summary box's ``+N more in the change log``: the WHOLE lists', never a date
    window's part of them (ADR-0545; the review of 2026-12-01). The page calls the log the
    complete record that "holds every change, drawn or not" — read from the window's part it was
    short by every change the window left off the slide."""
    return onepager_compare_doc(st)


def linkable_rows(st: SessionState) -> list[tuple[str, str, int | None]]:
    """``(key, label, current sheet row)`` for every compared row with a CURRENT position on the
    slide — what a logic link may join (a REMOVED row has no current position to join)."""
    doc, _omitted = onepager_compare_view(st)
    if doc is None:
        return []
    return [
        (r.key, row_label(r), r.current_row)
        for r in doc.rows
        if r.key and r.current_start is not None
    ]


def linkable_row_lanes(st: SessionState) -> dict[str, str]:
    """Every linkable row by key -> its CURRENT swimlane's name, whole — what
    :func:`~schedule_forensics.web.onepager.option_label` must never cut."""
    doc, _omitted = onepager_compare_view(st)
    if doc is None:
        return {}
    return {r.key: r.lane for r in doc.rows if r.key and r.current_start is not None}


def linkable_row_places(st: SessionState) -> dict[str, str]:
    """Every linkable row of a CURRENT document that is a SCHEDULE's, by key -> where its task
    stands in that document's own words (:func:`~schedule_forensics.reports.onepager.words`):
    ``Unique ID 152`` — it has no sheet row (LODESTAR 2.5, CONTRACT G48). ``{}`` when the
    CURRENT document is an Excel list: its picker names the sheet row, as it always did."""
    doc, _omitted = onepager_compare_view(st)
    said = words(doc.current_derived if doc is not None else "")
    if doc is None or not said.schedule:
        return {}
    return {
        r.key: said.at(r.current_row or 0, r.uid)
        for r in doc.rows
        if r.key and r.current_start is not None
    }


def compare_link_idents(st: SessionState) -> dict[str, tuple[str, ...]]:
    """Every compared row with a CURRENT side by key -> its current identity (``item_ident``) —
    what a Compare logic link stores, and re-binds by when a CURRENT list arrives."""
    doc = onepager_compare_doc(st)
    if doc is None:
        return {}
    return {
        r.key: item_ident(r.lane, r.name, r.current_start, r.current_finish)
        for r in doc.rows
        if r.key and r.current_start is not None and r.current_finish is not None
    }


def push_on(st: SessionState) -> bool:
    """Whether the session shows "Pushed by / Why" in the slide's CHANGE SUMMARY (LODESTAR 2.8.1:
    ``onepager_compare_push``) — ``False`` where it says nothing."""
    return bool(getattr(st, "onepager_compare_push", False))


def push_key(st: SessionState) -> tuple[bool, ...]:
    """What "Pushed by / Why" adds to both layout-cache keys: the switch and, while it is on,
    whether each side HOLDS its schedule. A document does not compare on the schedule it holds
    (``OnePagerDoc.schedule``), and one the memory bound let go is EQUAL to the same file dropped
    again — so without this a slide laid out while a side was let go would be served after both
    files are loaded, asking for them again."""
    if not push_on(st):
        return (False,)
    sides = (st.onepager_prior, st.onepager_current)
    return (True, *(d is not None and d.schedule is not None for d in sides))


def push_needs(st: SessionState) -> str:
    """What "Pushed by / Why" needs before it can be shown, in one sentence: two schedules, where
    a slot is empty or holds a list (:data:`~schedule_forensics.reports.schedule_push.
    NOT_SCHEDULES`); their files again, where a slot's schedule was restored, rebuilt or let go
    (:data:`~schedule_forensics.reports.schedule_push.NOT_HELD`). ``""`` when it needs nothing."""
    sides = (st.onepager_prior, st.onepager_current)
    if any(d is None or not words(d.derived).schedule for d in sides):
        return NOT_SCHEDULES
    return NOT_HELD if any(d is not None and d.schedule is None for d in sides) else ""


def push_said(st: SessionState) -> str:
    """The ONE note of a comparison whose "Pushed by / Why" is on and cannot be shown
    (:func:`push_needs`) — for the page's notes and the workbook's; ``""`` while the switch is
    off, while the slide shows it, and with nothing compared."""
    if not push_on(st) or not (needs := push_needs(st)):
        return ""
    doc = onepager_compare_doc(st)
    return needs if doc is not None and doc.rows else ""


def onepager_compare_layout(
    st: SessionState, today: dt.date, prepared: dt.date | None = None
) -> CompareLayout | None:
    """The laid-out compare slide, laid out once per state (ADR-0540, :func:`cached_layout`):
    the key is both lists, the window, the title, the data date ``today`` and the ``prepared``
    date (ADR-0541; ``today`` when not given) and every field of the links — read from ONE
    snapshot of the session, the same snapshot the layout reads (:func:`snapshot`), so a POST
    landing while the slide is laid out can never leave its state's slide under this key."""
    snap = snapshot(st)
    made = today if prepared is None else prepared
    key = (
        snap.onepager_prior,
        snap.onepager_current,
        snap.onepager_compare_window,
        snap.onepager_compare_title,
        today,
        made,
        link_key(snap.onepager_compare_links),
        snap.onepager_risks,
        snap.onepager_lane_colours,
        snap.onepager_lane_grounds,
        push_key(snap),
        snap.onepager_compare_timescale,
        snap.onepager_compare_percent,
    )
    return cached_layout(st, "compare", key, lambda: _onepager_compare_layout(snap, today, made))


def _onepager_compare_layout(
    st: SessionState, today: dt.date, prepared: dt.date | None = None
) -> CompareLayout | None:
    doc, _omitted = onepager_compare_view(st)
    if doc is None or not doc.rows:
        return None
    win = st.onepager_compare_window
    full = onepager_compare_doc(st)
    shown = {r.key for r in doc.rows}
    absent = {
        r.key: "is outside the date window"
        for r in (full.rows if full is not None else ())
        if r.key and r.key not in shown
    }
    idents = compare_link_idents(st)
    for ln in st.onepager_compare_links:
        for key, ident in ((ln.pred, ln.pred_ident), (ln.succ, ln.succ_ident)):
            if key not in idents:
                absent[key] = gone_reason(ident, idents)
    risks, _omitted_risks = risks_view(st, win)
    slide = build_compare_layout(
        doc,
        today,
        onepager_compare_title(st),
        compare_subtitle(doc, today, win, prepared, len(risks)),
        window=win,
        links=st.onepager_compare_links,
        absent=absent,
        risks=risks,
        risk_impacts=risk_impacts(risks),
        full=change_log_doc(st),
        lane_colours=lane_choices(st),
        lane_grounds=ground_choices(st),
        pushed=push_words(doc) if push_on(st) else None,
        show_percent=st.onepager_compare_percent,
    )
    return timescaled((slide,), st.onepager_compare_timescale)[0]


def onepager_compare_deck(
    st: SessionState, today: dt.date, prepared: dt.date | None = None
) -> Deck | None:
    """THE PAGES of the session's comparison (LODESTAR 2.5, stage P —
    :func:`~.reports.onepager_compare.build_compare_deck`), or ``None`` exactly when
    :func:`onepager_compare_layout` has nothing to draw: the old slide's snapshot and key, in the
    deck's OWN cache slot (``"onepager-compare-deck"``)."""
    return _cached_compare_deck(st, today, prepared)


def _cached_compare_deck(
    st: SessionState, today: dt.date, prepared: dt.date | None = None
) -> Deck | None:
    """:func:`onepager_compare_deck`'s body — the trial (:func:`_compare_deck_trial`) reads the
    SAME cached deck through it, never through the public name."""
    snap = snapshot(st)
    made = today if prepared is None else prepared
    key = (
        snap.onepager_prior,
        snap.onepager_current,
        snap.onepager_compare_window,
        snap.onepager_compare_title,
        today,
        made,
        link_key(snap.onepager_compare_links),
        snap.onepager_risks,
        snap.onepager_lane_colours,
        snap.onepager_lane_grounds,
        push_key(snap),
        snap.onepager_compare_timescale,
        snap.onepager_compare_percent,
    )
    return cached_layout(
        st, "onepager-compare-deck", key, lambda: _onepager_compare_deck(snap, today, made)
    )


def _compare_deck_inputs(
    st: SessionState, today: dt.date, prepared: dt.date | None = None
) -> dict[str, Any] | None:
    """:func:`~.reports.onepager_compare.build_compare_deck`'s arguments for the session's
    comparison (``None``: nothing to draw) — ONE place, read by the deck and by its trial."""
    doc, _omitted = onepager_compare_view(st)
    if doc is None or not doc.rows:
        return None
    win = st.onepager_compare_window
    full = onepager_compare_doc(st)
    shown = {r.key for r in doc.rows}
    absent = {
        r.key: "is outside the date window"
        for r in (full.rows if full is not None else ())
        if r.key and r.key not in shown
    }
    idents = compare_link_idents(st)
    for ln in st.onepager_compare_links:
        for key, ident in ((ln.pred, ln.pred_ident), (ln.succ, ln.succ_ident)):
            if key not in idents:
                absent[key] = gone_reason(ident, idents)
    risks, _omitted_risks = risks_view(st, win)
    return {
        "doc": doc,
        "today": today,
        "title": onepager_compare_title(st),
        "subtitle": compare_subtitle(doc, today, win, prepared, len(risks)),
        "window": win,
        "links": st.onepager_compare_links,
        "absent": absent,
        "risks": risks,
        "risk_impacts": risk_impacts(risks),
        "full": change_log_doc(st),
        "lane_colours": lane_choices(st),
        "lane_grounds": ground_choices(st),
        "pushed": push_words(doc) if push_on(st) else None,
        "show_percent": st.onepager_compare_percent,
    }


def _onepager_compare_deck(
    st: SessionState, today: dt.date, prepared: dt.date | None = None
) -> Deck | None:
    args = _compare_deck_inputs(st, today, prepared)
    if args is None:
        return None
    deck = build_compare_deck(**args)
    return replace(deck, pages=timescaled(deck.pages, st.onepager_compare_timescale))


def _compare_deck_trial(
    st: SessionState, today: dt.date, prepared: dt.date | None = None
) -> Callable[[Sequence[str]], bool] | None:
    """The comparison deck's OWN one-page trial (the deck oracle's ``slide_minimal`` (a), NOT
    independent)."""
    snap = snapshot(st)
    made = today if prepared is None else prepared
    deck = _cached_compare_deck(st, today, prepared)
    args = _compare_deck_inputs(snap, today, made)
    return None if deck is None or args is None else compare_deck_trial(deck, **args)


def _notice_list(heading: str, items: tuple[str, ...] | list[str], cls: str, role: str) -> str:
    if not items:
        return ""
    lis = "".join(f"<li>{_e(x)}</li>" for x in items)
    return f'<div class="notice {cls}" role={role}><b>{_e(heading)}</b><ul class=op-notes>{lis}</ul></div>'


def _d(value: dt.date | None) -> str:
    return value.isoformat() if value else "—"


def _n(value: int | None) -> str:
    return "—" if value is None else f"{value:+d}"


def _yes(done: bool | None) -> str:
    return "—" if done is None else ("yes" if done else "no")


def has_ids(doc: CompareDoc) -> bool:
    """Whether any compared row carries a Unique ID (ADR-0545) — what decides if the tables show
    the Unique ID, prior-name and prior-swimlane columns (a pair of lists without the column
    shows the tables it always did)."""
    return any(r.uid for r in doc.rows)


def _data_table(doc: CompareDoc) -> str:
    """The ▦ DATA drawer: every compared row with its prior, current and delta columns and both
    sides of the status column — the cells the takeaway and the slide quote — and, when the
    lists carry Unique IDs (ADR-0545), each row's id and what a matched task was called and
    which swimlane it sat under in the prior list."""
    ids = has_ids(doc)

    def more(r: CompareRow) -> str:
        if not ids:
            return ""
        return (
            f"<td data-no-i18n>{_e(r.uid) or '—'}</td><td>{_e(r.prior_name) or '—'}</td>"
            f"<td>{_e(r.prior_lane) or '—'}</td>"
        )

    rows = "".join(
        f"<tr><td>{_e(r.lane)}</td><td>{_e(r.name)}</td>"
        f'<td class="opc-status-{r.status.replace(" ", "-")}">{_e(r.status)}</td>'
        f"<td data-no-i18n>{_d(r.prior_start)}</td><td data-no-i18n>{_d(r.prior_finish)}</td>"
        f"<td data-no-i18n>{_d(r.current_start)}</td><td data-no-i18n>{_d(r.current_finish)}</td>"
        f"<td data-no-i18n>{_n(r.start_delta_days)}</td><td data-no-i18n>{_n(r.finish_delta_days)}</td>"
        f"<td data-no-i18n>{r.prior_row if r.prior_row else '—'}</td>"
        f"<td data-no-i18n>{r.current_row if r.current_row else '—'}</td>"
        f"<td>{_yes(r.prior_complete)}</td><td>{_yes(r.current_complete)}</td>{more(r)}</tr>"
        for r in doc.rows
    )
    extra_caption = (
        ", and each row's Unique ID with the name and swimlane a matched task had in the prior list"
        if ids
        else ""
    )
    extra_head = "<th>Unique ID</th><th>Prior name</th><th>Prior swimlane</th>" if ids else ""
    return (
        '<div class=sf-drawer hidden><table class="op-table opc-table sf-datatable">'
        "<caption>Compared rows — swimlane, item, status, prior and current dates, start and finish "
        "deltas in calendar days, sheet rows, and whether the status column marks each side complete"
        f"{extra_caption}</caption>"
        "<thead><tr><th>Swimlane</th><th>Item</th><th>Status</th><th>Prior start</th>"
        "<th>Prior finish</th><th>Current start</th><th>Current finish</th>"
        "<th>Start Δ (cal d)</th><th>Finish Δ (cal d)</th><th>Prior row</th><th>Current row</th>"
        f"<th>Prior complete</th><th>Current complete</th>{extra_head}"
        f"</tr></thead><tbody>{rows}</tbody></table></div>"
    )


#: The change log's one line when nothing changed — a table that is empty must say why.
NO_CHANGES = "No item changed between the two lists."


def change_log_rows(doc: CompareDoc) -> tuple[bool, list[tuple[str, ...]]]:
    """``(the lists carry Unique IDs, the change log's rows)`` — ONE reading of
    :func:`~schedule_forensics.reports.onepager_compare.change_log` for this page's table and
    LODESTAR's DATA drawer: each row is ``(Unique ID, swimlane, item, status, what changed,
    prior row, current row)`` as text, an em dash where a cell has nothing to say."""
    return has_ids(doc), [
        (
            e.uid or "—",
            e.lane,
            e.name,
            e.status,
            e.text,
            str(e.prior_row) if e.prior_row else "—",
            str(e.current_row) if e.current_row else "—",
        )
        for e in change_log(doc)
    ]


def _change_log_table(doc: CompareDoc) -> str:
    """The CHANGE LOG on the page (ADR-0545): one row per compared item that is not plainly
    unchanged — what moved and by how many calendar days (both dates written out), a rename
    (``renamed (was “Old”)``), a swimlane change, new, removed. It is the complete record the
    slide's CHANGE SUMMARY column draws from: an entry a summary box had no room for is here —
    so ``doc`` is the WHOLE comparison (:func:`change_log_doc`), never a date window's part."""
    ids, entries = change_log_rows(doc)
    body = (
        "".join(
            "<tr>"
            + (f"<td data-no-i18n>{_e(uid)}</td>" if ids else "")
            + f"<td>{_e(lane)}</td><td>{_e(name)}</td>"
            f'<td class="opc-status-{status.replace(" ", "-")}">{_e(status)}</td>'
            f"<td class=opc-change>{_e(text)}</td>"
            f"<td data-no-i18n>{_e(was)}</td><td data-no-i18n>{_e(now)}</td></tr>"
            for uid, lane, name, status, text, was, now in entries
        )
        or f"<tr><td colspan={7 if ids else 6}>{_e(NO_CHANGES)}</td></tr>"
    )
    return (
        '<div class=opc-scroll><table class="op-table opc-log-table sf-datatable">'
        "<caption>Change log — every compared item that is not plainly unchanged: what changed "
        "between the prior list and the current one, moves in calendar days with both dates"
        "</caption><thead><tr>"
        + ("<th>Unique ID</th>" if ids else "")
        + "<th>Swimlane</th><th>Item</th><th>Status</th><th>Change</th><th>Prior row</th>"
        f"<th>Current row</th></tr></thead><tbody>{body}</tbody></table></div>"
    )


def _change_log_panel(full: CompareDoc, view: CompareDoc) -> str:
    """The Change log PANEL (DESIGN-SYSTEM §3: head, one-line description, ⤓ EXCEL) — the log
    of ``full``, the comparison of the whole lists, and, when a date window keeps changed items
    off the slide (``view`` is the window's part), the sentence that says how many. It is on the
    page whenever two lists are compared — a window that draws NO item still shows it: the
    record is the lists', not the slide's."""
    tools = _shell_tools(export_title="Export the change log to Excel", big=False)
    scope = change_log_scope(full, view)
    return f"""<div class=panel id=opcLog data-export="/export/xlsx/onepager-compare">
{_panel_head("Change log", tools=tools)}
<p class=muted>Every item that is not plainly unchanged, and what changed about it between the prior list
and the current one — the complete record the slide's CHANGE SUMMARY column draws from.{" " + _e(scope) if scope else ""}</p>
{_change_log_table(full)}
</div>"""


def _summary_table(doc: CompareDoc) -> str:
    """The per-swimlane summary the slide's right-hand column condenses — one row per swimlane
    and a Total row: the counts the takeaway quotes are these cells. With Unique IDs
    (ADR-0545) two more counts: the tasks that were RENAMED and the tasks that came from
    another swimlane, each counted in the swimlane it is in now."""
    ids = has_ids(doc)

    def cells(s: LaneSummary, bold: bool = False) -> str:
        worst = f"{_e(s.worst_slip_name)}" if s.worst_slip_name else "—"
        days = f"{s.worst_slip_days:+d}" if s.worst_slip_days else "—"
        tag = "th" if bold else "td"
        more = f"<td data-no-i18n>{s.renamed}</td><td data-no-i18n>{s.rehomed}</td>" if ids else ""
        return (
            f"<tr><{tag}>{_e(s.lane)}</{tag}><td data-no-i18n>{s.slipped}</td>"
            f"<td data-no-i18n>{s.pulled_in}</td><td data-no-i18n>{s.start_moved}</td>"
            f"<td data-no-i18n>{s.unchanged}</td><td data-no-i18n>{s.new}</td>"
            f"<td data-no-i18n>{s.removed}</td><td data-no-i18n>{s.ambiguous}</td>"
            f"<td data-no-i18n>{s.complete}</td>"
            f"<td>{worst}</td><td data-no-i18n>{days}</td>{more}</tr>"
        )

    body = "".join(cells(s) for s in doc.lanes) + cells(doc.totals, bold=True)
    return (
        '<div class=opc-scroll><table class="op-table opc-summary-table sf-datatable">'
        "<caption>Per-swimlane summary — counts by status, how many the status column marks complete "
        "in the current list, and the worst slip, in calendar days"
        f"{'; tasks renamed and tasks that changed swimlane, by Unique ID' if ids else ''}</caption>"
        "<thead><tr><th>Swimlane</th><th>Slipped</th><th>Pulled in</th><th>Start moved</th>"
        "<th>Unchanged</th><th>New</th><th>Removed</th><th>Ambiguous</th><th>Complete</th>"
        "<th>Worst slip</th>"
        f"<th>cal d</th>{'<th>Renamed</th><th>Swimlane changed</th>' if ids else ''}"
        f"</tr></thead><tbody>{body}</tbody></table></div>"
    )


def _slot(slot: str, doc: OnePagerDoc | None) -> str:
    """One drop slot — its own form, its own zone, the loaded list named."""
    label = "Prior list" if slot == "prior" else "Current list"
    key = slot.capitalize()
    if doc is None:
        loaded = "Nothing loaded yet."
        verb = f"Drop the {slot.upper()} list here, or"
    else:
        skipped = f" · {len(doc.problems)} row(s) skipped" if doc.problems else ""
        done = sum(1 for it in doc.items if it.complete)
        column = (
            f"column {doc.status_column}: {done} complete"
            if doc.completion and doc.status_column
            else "no status column"
        )
        # the older layout is SAID only when the sheet gave evidence of it (a status in D) —
        # a sheet of column C alone reads the same either way
        layout = " · older layout" if doc.layout == DATE_STATUS and doc.layout_note else ""
        # the matching mode starts here: a list that carries the Unique-ID column says so —
        # and says so when the column is there with no id in it (:func:`uid_card`)
        ids = _e(uid_card(doc))
        loaded = f"Loaded <b>{_e(doc.source)}</b> · {len(doc.items)} item(s){ids} · {column}{layout}{skipped}."
        verb = f"Replace the {slot.upper()} list —"
    return f"""<section class="cd-block opc-slot" id=opcSlot{key}>
  <h2>{label}</h2>
  <p class=opc-slot-name>{loaded}</p>
  <form id=opcForm{key} action="/onepager-compare/upload" method=post enctype="multipart/form-data">
  <input type=hidden name=slot value={slot}>
  <div id=opcDrop{key} class=dropzone>
    <div class=dz-icon>&#8682;</div>
    <p class=dz-title>{verb}
      <button type=button class=linkbtn id=opcPick{key}>choose a file&hellip;</button></p>
    <p class=op-layout-row>{layout_select(f"opcLayout{key}")}</p>
    <input type=file id=opcFile{key} name=file accept=".xlsx" hidden>
    <noscript><button type=submit>Upload</button></noscript>
  </div>
  </form>
</section>"""


def _slots(st: SessionState) -> str:
    return f"""<div class="cd-grid cd-grid-2 opc-slots">
{_slot("prior", st.onepager_prior)}
{_slot("current", st.onepager_current)}
</div>
<p class=opc-hint id=opcHint hidden></p>
<p class=muted>Both lists take the One-Pager's shape — one sheet: {COLUMNS_HELP}
  <a href="/export/xlsx/onepager-template" download>Download the template</a>.</p>"""


#: The matching rules, on the page in the open — including the ones the operator has not yet
#: ruled on (a slip threshold, single-version slides), stated as the CURRENT rule. Since ADR-0545
#: (the operator's request of 2026-11-30) the key is the task's UNIQUE ID wherever both lists
#: carry one, and a rename or a swimlane move is then ONE item with a change-log entry. Where the
#: slide writes an item's own dates (``{own_dates}``) follows the switch as the module is
#: imported (:func:`~.onepager_common.dates_at_the_bar`; LODESTAR's studio reads these very
#: paragraphs at its own import).
_RULES = """<section class="cd-block cd-read opc-rules"><h2>How the two lists are matched</h2>
<p><b>The key.</b> When both lists have the <b>Unique ID</b> column (column B, declared by its heading in row 1), a task is matched by its Unique ID — whatever row it sits on, whatever it is called and whatever swimlane it is under now; the order of the rows never matters. A row with no Unique ID, or whose Unique ID sits on two different rows of one list (the page names those rows), is matched as every row of a list without the column is: on the swimlane and the item name, spacing, case and dash or quote style ignored. Two rows that each carry their own Unique ID are never matched by name. The same row twice in one list is drawn once. When a name repeats under one swimlane, each copy with an identical date in both lists pairs as <b>unchanged</b> and is drawn once; the copies left over are never paired by elimination — left over in one list only they are <b>NEW</b> or <b>REMOVED</b>, left over in both they are <b>DUPLICATE NAME</b>, reported by sheet and row and compared with nothing. So are several copies on one date that no Unique ID tells apart: which is which is never decided by the order of the rows.</p>
<p><b>A rename or a swimlane move.</b> Matched by Unique ID it is <b>one item</b>: drawn once, under its CURRENT name and in its CURRENT swimlane, and the change is written in the change log — <i>renamed (was “the old name”)</i>, <i>swimlane was “the old swimlane”</i>. Where a row is matched by name instead — a list without the column, or a row without a usable Unique ID — a rename or a move reads as one <b>REMOVED</b> and one <b>NEW</b>, because the name is then the only thing to follow; the page counts the names it sees on both sides under different swimlanes and says so; it never infers the move.</p>
<p><b>The change log.</b> Every item that is not plainly unchanged has one entry: how far its finish and its start moved, in calendar days, with both dates written out; a rename; a swimlane change; new; removed. The slide writes no variance beside an item — {own_dates} — and lists the changes in the <b>CHANGE SUMMARY</b> column beside each swimlane: renames and swimlane changes first, then the largest finish moves, and, where a swimlane has more than its box holds, how many more are in the change log. The whole log is the <b>Change log</b> table on the page and a sheet of the Excel export; it holds every change, drawn or not. A date window narrows the slide and the counts beside it, never the log: the page says how many of the log's entries are for items the window leaves off the slide.</p>
<p><b>The unit.</b> Calendar days, always — the list has no calendar, so a working-day figure would be invented. Any move of one day or more is a change; there is no threshold below which an item reads unchanged.</p>
<p><b>Which list is prior.</b> Your choice at the two slots — never inferred from a file name. Swap them with one click if you dropped them the other way round.</p>
<p><b>The status column.</b> Column F in a list with the Unique ID column, column E in a list without it (one column earlier still in the older layout) holds a status word. Complete, Completed, Done, Finished or Closed — with anything after it, such as a date or (late) — or Yes, X, TRUE, a check mark (&#10003; &#10004; &#9745; &#9989;) or 100% stored as text marks the item complete, and the slide draws a check beside its current shape. A blank, a negation such as Not Started, an open status such as In Progress, or a number does not — Excel keeps a typed 100% as the number 1. A number or a word this page does not know is listed under <b>How each list was read</b>, by value and row, so you can see it.</p>
<p><b>Logic links.</b> Only the links you add are drawn, between the items' CURRENT positions; a REMOVED item has none to join. A link keeps its items by their Unique ID where the list has one — so it survives a rename, a swimlane move, a slip and next month's list — and otherwise by swimlane and name (a name that repeats under one swimlane only by its exact dates); a link whose item is not on the slide is listed as not drawn, with the reason.</p>
</section>""".replace(
    "{own_dates}",
    "it writes each item's own dates, a bar's at its two ends and a diamond's after its name"
    if dates_at_the_bar()
    else "its label carries the item's own dates",
)

#: The panel toolkit (▦ / ⤓ / ⛶, a per-page include like every converted page) and the painter +
#: two-slot intake, one static file each (strict CSP: never inline).
_SCRIPT = (
    '<script src="/static/panelkit.js"></script><script src="/static/onepager_links.js"></script>'
    '<script src="/static/onepager_compare.js"></script>'
)


def _reading_block() -> str:
    what, how, why = COMPARE_EXPLAINER
    return (
        '<section class="cd-block cd-read"><h2>How to read this</h2>'
        f"<p><b>What it shows.</b> {_e(what)}</p><p><b>How to read it.</b> {_e(how)}</p>"
        f"<p><b>Why it matters.</b> {_e(why)}</p></section>"
    )


#: What Compare says while it cannot draw (its line under the takeaway): this page's sentence
#: about two Excel lists, and the BASE of LODESTAR's own — its studio says it whole and adds
#: that two schedules compare the same way (``lodestar_studio.COMPARE_EMPTY_SUB``; with a
#: schedule in a slot it says the schedule's own: ``lodestar_schedule.compare_waits``).
EMPTY_SUB = (
    "The same sheet the One-Pager takes, twice — with an optional status column. Tasks are "
    "matched by their Unique ID when both lists carry the column (a renamed or re-homed task is "
    "then one item, not a removal and an addition), otherwise by swimlane and name. The slide "
    "draws the current position solid (an unchanged item once), the prior as a ghost where it "
    "moved, and an arrow for every finish that moved; how far, in calendar days, is in the "
    "CHANGE SUMMARY beside each swimlane and in the change log. NEW and REMOVED items are "
    "tagged by name, and a check marks what is complete."
)


def empty_head(have: int) -> str:
    """The takeaway while Compare cannot draw, by how many of its two lists are loaded."""
    if have == 0:
        return "Drop two One-Pager lists — a PRIOR and a CURRENT — to see what moved."
    if have == 1:
        return "One list loaded — drop the other slot to compare."
    return "Both lists are empty of usable rows — nothing to compare."


def window_empty_sentences(full: CompareDoc, win: Window) -> tuple[str, str]:
    """``(takeaway, its line — HTML)`` when the date window holds no compared item."""
    return (
        f"No compared item of {len(full.rows)} falls inside the date window "
        f"{window_text(win)} — neither its prior nor its current position.",
        f"{_e(full.prior_source)} → {_e(full.current_source)}. Widen the window, or show "
        "all dates.",
    )


#: The notice that states HOW the two lists were matched (ADR-0545) — its heading, on this page
#: and in LODESTAR's studio for two Excel lists (a pair with a schedule in it is headed as what
#: it is: "How the schedules were matched", "How the files were matched").
MATCHING_HEAD = "How the lists were matched"
#: ... and the heading of the rows whose Unique ID could not be used (it is on two different
#: rows of one list): they ARE compared — by swimlane and name — so they are never listed under
#: "Duplicate names — compared with nothing".
REPEATED_IDS_HEAD = "Repeated Unique IDs — matched by swimlane and name"
DUPLICATES_HEAD = "Duplicate names — compared with nothing"


def _id_column(doc: OnePagerDoc | None) -> str:
    """One list's state, of three: ``"ids"`` — at least one Unique ID was read from it;
    ``"empty"`` — its header declares the column and no id was read (blank cells, placeholders);
    ``""`` — it has no such column. The file cards speak from the same two facts."""
    if ids_read(doc):
        return "ids"
    return "empty" if doc is not None and doc.uid_column else ""


def matching_notice(
    prior: OnePagerDoc | None, current: OnePagerDoc | None, full: CompareDoc
) -> tuple[str, str]:
    """``(level, sentence)`` — how the two lists were matched (ADR-0545): by Unique ID, and how
    many of the matched items that covers, or by swimlane and name and WHY. ``full`` is the
    comparison of the whole lists, never a date window's part of it: the sentence is about the
    lists. A list "carries Unique IDs" when at least one id was read from it — the matcher's
    own rule (:func:`~schedule_forensics.web.onepager_common.ids_read`).

    The level is ``"warn"`` in ONE case, ``"info"`` in every other: both lists carry Unique IDs
    and not one item is paired by them (the two lists number their tasks differently) — every
    task that carries an id then reads NEW and REMOVED, which the operator must see before the
    slide (it read "0 of the 0 matched item(s) are paired by the Unique ID", as information).

    And a list whose Unique-ID column holds no id is said to HAVE the column (it read "neither
    list has a Unique ID column … Add the column", beside a card that showed the column)."""
    states = [_id_column(d) for d in (prior, current)]
    col = next((d.uid_column for d in (prior, current) if d is not None and d.uid_column), "B")
    no_id = f"has the Unique ID column (column {col}) but no id in it"
    lost = "so no task could be followed by its id — a rename or a swimlane move reads as one removed and one new"
    said = words(*(doc.derived for doc in (prior, current) if doc is not None))
    if said.schedule or said.mixed:
        # a schedule's Unique IDs are in no column: the pair's own sentence (CONTRACT G30)
        return _schedule_matching(prior, current, full, states, lost)
    if states == ["ids", "ids"]:
        matched = sum(1 for r in full.rows if r.matched)
        by_name = matched - full.uid_pairs
        if not full.uid_pairs:
            rest = (
                f"The {matched} matched item(s) are matched by swimlane and name."
                if matched
                else "No item is matched."
            )
            return "warn", (
                "No item is paired by its Unique ID: both lists carry Unique IDs, but no id "
                "identifies a row in both, so no task could be followed by its id — two rows "
                "that each carry their own Unique ID are never matched by name, and read as one "
                f"removed and one new. {rest} If the two lists number the same tasks "
                "differently, correct the ids, or remove the column from both lists to match by "
                "swimlane and name."
            )
        rest = f"; the other {by_name} matched by swimlane and name" if by_name > 0 else ""
        return "info", (
            f"By Unique ID: {full.uid_pairs} of the {matched} matched item(s) are paired by the "
            "Unique ID in column B — whatever row each sits on, whatever it is called and "
            f"whatever swimlane it is under now{rest}. A row with no usable Unique ID is matched "
            "by its swimlane and name; two rows that each carry their own Unique ID are never "
            "matched by name."
        )
    if "ids" in states:
        which, other = ("PRIOR", "current") if states[0] == "ids" else ("CURRENT", "prior")
        # inside the sentence's own brackets the column letter is set off by commas
        has = (
            f"has the Unique ID column, column {col}, but no id in it"
            if "empty" in states
            else "has none"
        )
        return "info", (
            f"By swimlane and name: only the {which} list carries Unique IDs (the {other} list "
            f"{has}), {lost}."
        )
    if states == ["empty", "empty"]:
        return "info", (
            f"By swimlane and name: both lists have the Unique ID column (column {col}) but no "
            f"id in it, {lost}. Fill the column in both lists and a renamed or re-homed task is "
            "followed as one item."
        )
    if "empty" in states:
        which, other = ("PRIOR", "CURRENT") if states[0] == "empty" else ("CURRENT", "PRIOR")
        return "info", (
            f"By swimlane and name: the {which} list {no_id} and the {other} list has no Unique "
            f"ID column, {lost}. Give both lists the column (column B, headed Unique ID — the "
            "template has it) with each task's id in it and a renamed or re-homed task is "
            "followed as one item."
        )
    return "info", (
        "By swimlane and name: neither list has a Unique ID column, so a rename or a swimlane "
        "move reads as one removed and one new. Add the column to both lists (column B, headed "
        "Unique ID — the template has it) and a renamed or re-homed task is followed as one item."
    )


def _schedule_matching(
    prior: OnePagerDoc | None,
    current: OnePagerDoc | None,
    full: CompareDoc,
    states: list[str],
    lost: str,
) -> tuple[str, str]:
    """:func:`matching_notice` for a pair with a SCHEDULE in it (LODESTAR 2.5, CONTRACT G30). A
    schedule's Unique IDs are MS Project's own: no column holds them, no row carries them, and
    there is no column to add, fill or remove — so the sentence says whose ids paired what, and
    a schedule that draws no task yet is said to draw none (never to "have the column but no id
    in it")."""
    slots = (("PRIOR", prior), ("CURRENT", current))
    kinds = {slot: words(doc.derived if doc is not None else "") for slot, doc in slots}
    undrawn = [
        slot for slot, doc in slots if kinds[slot].schedule and doc is not None and not doc.items
    ]
    if len(undrawn) == 2:
        return "info", "Nothing is matched: neither schedule draws a task yet."
    if undrawn:
        other = "CURRENT" if undrawn[0] == "PRIOR" else "PRIOR"
        return "info", (
            f"Nothing is matched: the {undrawn[0]} schedule draws no task yet, so every item of "
            f"the {other} {kinds[other].list} reads {'REMOVED' if other == 'PRIOR' else 'NEW'}. "
            "The note on how it was read says why it draws none."
        )
    matched = sum(1 for r in full.rows if r.matched)
    if all(said.schedule for said in kinds.values()):
        if not full.uid_pairs:
            return "warn", (
                "No task is paired by its Unique ID: no Unique ID is in both schedules, so every "
                "task reads as removed or as new. If these are two versions of one project, "
                "check that the right two files are loaded: a Unique ID follows its task only "
                "within one project."
            )
        return "info", (
            f"By Unique ID: {full.uid_pairs} of the {matched} matched item(s) are paired by the "
            "schedules' own Unique IDs — whatever each task is called and whatever swimlane it "
            "is under now. Two tasks are never matched by name."
        )
    # one Excel list and one schedule
    sched, lst = ("PRIOR", "CURRENT") if kinds["PRIOR"].schedule else ("CURRENT", "PRIOR")
    listed = states[0] if lst == "PRIOR" else states[1]
    if listed != "ids":
        column = next((d.uid_column for d in (prior, current) if d is not None), "") or "B"
        has = (
            f"has the Unique ID column, column {column}, but no id in it"
            if listed == "empty"
            else "has no Unique ID column"
        )
        return "info", (
            f"By swimlane and name: only the {sched} schedule carries Unique IDs (the {lst} "
            f"list {has}), {lost}."
        )
    if not full.uid_pairs:
        rest = (
            f"The {matched} matched item(s) are matched by swimlane and name."
            if matched
            else "No item is matched."
        )
        return "warn", (
            f"No item is paired by its Unique ID: the {lst} list and the {sched} schedule both "
            "carry Unique IDs, but no id is in both, so no task could be followed by its id — "
            "two items that each carry their own Unique ID are never matched by name, and read "
            f"as one removed and one new. {rest} If the list numbers its tasks differently from "
            "the schedule, correct its ids, or remove its Unique ID column to match by swimlane "
            "and name."
        )
    by_name = matched - full.uid_pairs
    rest = f"; the other {by_name} matched by swimlane and name" if by_name > 0 else ""
    return "info", (
        f"By Unique ID: {full.uid_pairs} of the {matched} matched item(s) are paired by their "
        f"Unique ID — the {lst} list's Unique ID column against the {sched} schedule's own "
        f"Unique IDs — whatever each is called and whatever swimlane it is under now{rest}. An "
        "item of the list with no usable Unique ID is matched by its swimlane and name; two "
        "items that each carry their own Unique ID are never matched by name."
    )


def matching_sentence(
    prior: OnePagerDoc | None, current: OnePagerDoc | None, full: CompareDoc
) -> str:
    """:func:`matching_notice`'s sentence."""
    return matching_notice(prior, current, full)[1]


def slide_sentences(
    cdoc: CompareDoc, win: Window | None, today: dt.date, chosen: bool, *, basis: str = ""
) -> tuple[str, str, str]:
    """``(takeaway — plain text, its line — HTML, provenance — plain text)`` of a drawn compare
    slide: ONE copy of the sentences, read by this page and by LODESTAR's studio (ADR-0543)."""
    t = cdoc.totals
    worst = (
        f" Worst slip: {t.worst_slip_name} {delta_text(t.worst_slip_days)}."
        if t.worst_slip_name and t.worst_slip_days
        else ""
    )
    done = f" {complete_count(cdoc, marked=True)}." if cdoc.completion else ""
    head = (
        f"{t.slipped} slipped, {t.pulled_in} pulled in, {t.unchanged} unchanged, {t.new} new, "
        f"{t.removed} removed — {cdoc.prior_source} → {cdoc.current_source}.{worst}{done}"
    )
    # the matching mode, as the slide shows it: a rename is one item only where an id was followed
    followed = (
        "Items are matched by Unique ID: a renamed or re-homed task is one item, drawn under its "
        "current name and swimlane."
        if cdoc.uid_pairs
        else "No item was matched by a Unique ID, so a rename or a swimlane move reads as one "
        "removed and one new."
    )
    # where an item's dates are, as the slide draws them (dates_at_the_bar)
    own = (
        "with its own dates, a bar's start at its left end and its finish at its right end"
        if dates_at_the_bar()
        else "labelled with its own dates"
    )
    # the pair's own words (LODESTAR 2.5, CONTRACT G30): two schedules have no status column and
    # carry their calendars — their moves are calendar days because their DATES are compared
    said = cdoc.said
    unit = (
        "Every move is in <b>calendar days</b>, counted between the dates the two schedules store."
        if said.schedule
        else "Every move is in <b>calendar days</b> — a One-Pager list carries no calendar."
    )
    check = (
        "a check marks what is 100 % complete"
        if said.schedule
        else "a check marks what the list's status column says is complete or the schedule "
        "holds at 100 %"
        if said.mixed
        else "a check marks what the status column says is complete"
    )
    sub = (
        f"{unit} Solid is "
        f"the current {words(cdoc.current_derived).list} and an unchanged item is drawn once, "
        f"{own}; a "
        "ghost is where a moved item was and an arrow shows which way its finish moved — how "
        "far is in the <b>CHANGE SUMMARY</b> beside its swimlane and in the change log (on this "
        f"page and in the Excel export). NEW and REMOVED are tagged, and {check}. {followed} "
        f"On this slide {today_words(today, chosen, basis=basis)}."
    )
    wtag = f" · WINDOW {win[0].isoformat()} to {win[1].isoformat()}" if win is not None else ""
    prov = (
        f"PRIOR: {cdoc.prior_source} · CURRENT: {cdoc.current_source} · DATA DATE "
        f"{today.isoformat()}{wtag}"
    )
    return head, sub, prov


def _onepager_compare_body(
    st: SessionState, today: dt.date, prepared: dt.date | None = None
) -> str:
    """The page body. ``today`` is the data date in force (the operator's when the session holds
    one, else the computer's); ``prepared`` the computer's date (``today`` when not given)."""
    chosen = st.onepager_today is not None
    banner = ""
    if st.onepager_compare_msg:
        cls, role = (
            ("notice warn", "alert") if st.onepager_compare_is_error else ("notice ok", "status")
        )
        banner = f'<div class="{cls}" role={role}>{_e(st.onepager_compare_msg)}</div>'
        st.onepager_compare_msg = None
        st.onepager_compare_is_error = False
    prior, current = st.onepager_prior, st.onepager_current
    skipped = ""
    for name, doc in (("PRIOR", prior), ("CURRENT", current)):
        if doc is not None:
            skipped += _notice_list(
                f"Rows skipped in the {name} list", doc.problems, "warn", "alert"
            )
    full = onepager_compare_doc(st)
    cdoc, omitted = onepager_compare_view(st)
    # the page lays out the DECK (LODESTAR 2.5, stage Pq): page 1 is the slide it paints; a deck
    # of two or more also hands every page to the pager (G5) — nothing is left off for space
    deck = onepager_compare_deck(st, today, prepared)
    lay = None if deck is None else deck.pages[0]
    win = st.onepager_compare_window
    if full is not None and full.rows and cdoc is not None and not cdoc.rows and win is not None:
        # the window holds nothing: say so, and keep the control that clears it on the page —
        # and the change log, which is the lists' record and not the window's
        take = _utility_takeaway(*window_empty_sentences(full, win))
        return (
            f'{take}{banner}{skipped}<div class="viz-controls" data-noprint=1>'
            f"{window_form('/onepager-compare/window', win)}</div>"
            f"{window_notice(win, 0, len(full.rows), omitted, log=True)}"
            f"{_change_log_panel(change_log_doc(st) or full, cdoc)}{_slots(st)}{_RULES}{_SCRIPT}"
        )
    if cdoc is None or deck is None or lay is None:
        take = _utility_takeaway(
            empty_head(sum(d is not None for d in (prior, current))), EMPTY_SUB
        )
        return f"{take}{banner}{skipped}{_slots(st)}{_RULES}{_SCRIPT}"
    head, sub, prov_text = slide_sentences(cdoc, win, today, chosen)
    take = _utility_takeaway(_e(head), sub)
    blob = json.dumps(compare_layout_json(lay)).replace("<", "\\u003c")
    k = len(deck.pages)
    pages = deck_pages_blob("opc", compare_deck_json(deck) if k > 1 else None)
    prov = f"<span class=prov-chip data-no-i18n>{_e(prov_text)}</span>"
    # the exports' own source line, on the slide's host at every K (LAW 1; LODESTAR 2.5, stage
    # Ps). Stage Ps writes the word and prints nothing: the attribute is what the print of stage
    # G5 (Pj, ruling R-44) is to read and set beside the marking, and until that stage no
    # printed sheet of this page says it. Its date is taken as the export actions take it:
    # ``prepared`` whenever it is given — every route of both programs gives it, and gives the
    # computer's date — and, with no ``prepared``, the date this was given as ``today`` (the
    # data date, if that is what it was given)
    source = compare_source(cdoc, today if prepared is None else prepared, PAGE_GENERATOR)
    tools = _shell_tools(
        export_title="Export the compared rows (prior · current · delta in calendar days) to Excel"
    )
    data_btn = (
        '<button type=button data-sf-data aria-pressed=false aria-label="Show the compared rows">'
        "▦ DATA</button>"
    )
    tools = tools.replace(
        "<div class=sf-tools data-noprint=1>", f"<div class=sf-tools data-noprint=1>{data_btn}", 1
    )
    controls = f"""<div class=viz-controls data-noprint=1>
<form action="/onepager-compare/title" method=post class=op-title-form>
<label>Slide title <input type=text name=title value="{_e(onepager_compare_title(st))}" maxlength=120 size=48></label>
<button type=submit>Apply</button></form>
{window_form("/onepager-compare/window", win)}
{today_form("/onepager-compare/today", today, chosen)}
<a class="btn op-pptx" id=opcPptx href="/export/pptx/onepager-compare" download>&#11015; POWERPOINT</a>
<form action="/onepager-compare/swap" method=post class=opc-swap-form><button type=submit>Swap prior and current</button></form>
<form action="/onepager-compare/clear" method=post class=op-clear-form><button type=submit>Clear both lists</button></form>
</div>"""
    link_msg, link_error = st.onepager_compare_links_msg, st.onepager_compare_links_is_error
    st.onepager_compare_links_msg, st.onepager_compare_links_is_error = None, False
    # two different facts, two headings (ADR-0545): DUPLICATE NAME rows are compared with nothing;
    # rows whose Unique ID repeats ARE compared, by swimlane and name
    duplicates, repeated = split_problems(cdoc.problems)
    problems = _notice_list(DUPLICATES_HEAD, duplicates, "warn", "alert")
    problems += _notice_list(REPEATED_IDS_HEAD, repeated, "warn", "alert")
    flags = _notice_list("Completion changes between the lists", cdoc.flags, "warn", "alert")
    # a deck leaves nothing off: its notes (page 1's first — the K-slides sentence) are read as
    # assumptions; a page that paints slide 1 of K says so in a notice of its own
    deck_note = deck_page_note(k, "opc")
    # ... a WARNING when both lists carry Unique IDs and none of them pairs an item
    level, matching = matching_notice(prior, current, full or cdoc)
    notes = _notice_list(
        MATCHING_HEAD, (matching,), *(("warn", "alert") if level == "warn" else ("ok", "status"))
    )
    notes += _notice_list(
        "Read with an assumption", tuple(deck_notes(deck)) + cdoc.notes, "ok", "status"
    )
    # each list's own reading: an inherited swimlane (the decision that places a task in its
    # lane), a spelling merge, a column-D word it could not read
    notes += _notice_list("How each list was read", cdoc.sheet_notes, "ok", "status")
    if full is not None:
        notes += window_notice(win, len(cdoc.rows), len(full.rows), omitted, log=True)
    if lay.today_note:
        notes += f'<div class="notice ok" role=status>{_e(lay.today_note)}</div>'
    summary_tools = _shell_tools(export_title="Export the per-swimlane summary to Excel", big=False)
    # what the read-me says of an item's dates, as the slide draws them (dates_at_the_bar)
    labelled = (
        "with its name and its own dates, a bar's start date at its left end and its finish date "
        "at its right end (inside the bar where there is no room beside it)"
        if dates_at_the_bar()
        else "labelled with its name and its own dates"
    )
    return f"""{take}{banner}{problems}{flags}{skipped}{deck_note}{notes}
<div class=panel data-export="/export/xlsx/onepager-compare">
{_panel_head("One-Pager compare", tools=tools, prov=prov)}
<p class=muted>{what_you_see(k)} 16:9, one tinted band per swimlane, the current position solid
(an unchanged item drawn once, at its one date) and the prior as a dashed ghost wherever it moved, an
arrow from the old finish to the new one, every item {labelled}, NEW and
REMOVED tags, a check beside what the status column marks complete, the logic links you add as arrows
between current positions, a CHANGE SUMMARY column that lists each swimlane's changes in calendar days,
the red line at the data date (the computer's date unless you set one), and the legend along the bottom.
Hover any item for its dates; click two of them to link them.</p>
{controls}
{links_form("/onepager-compare/links", "opc", linkable_rows(st), link_msg, link_error, linkable_row_lanes(st))}
<div id=opcHost class="op-host chart-host" role=img aria-label="{_e(lay.title)}" data-source="{_e(source)}"></div>
<script id=opcData type="application/json">{blob}</script>{pages}
{links_list("/onepager-compare/links", "opc", st.onepager_compare_links, deck_links(deck), deck_link_notes(deck), k)}
{_data_table(cdoc)}
</div>
{_change_log_panel(change_log_doc(st) or cdoc, cdoc)}
<div class="cd-grid cd-grid-12">
<div class=panel data-export="/export/xlsx/onepager-compare">
{_panel_head("Per-swimlane summary", tools=summary_tools)}
{_summary_table(cdoc)}
</div>
{_reading_block()}
</div>
{_slots(st)}{_RULES}{_SCRIPT}"""
