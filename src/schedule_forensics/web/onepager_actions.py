"""What the One-Pager routes DO, with no web framework in sight (ADR-0539).

Polaris² serves /onepager and /onepager-compare through FastAPI; LODESTAR — the standalone
One-Pager program — serves the SAME two pages through a standard-library server. Both are thin
adapters over the functions here: an adapter reads the request (the upload's bytes, a form's
fields), calls one of these, and turns the result into its own response. So an upload refusal, a
date-window rule, a logic link's validation or an export's file name cannot drift between the two
programs — there is only one copy of each.

Every function takes the session as :class:`~schedule_forensics.web.onepager_common.
OnePagerSession` (a protocol Polaris²'s session and LODESTAR's both satisfy) and reports the way
the pages always have: a one-shot message plus whether it is a FAILURE (the ADR-0313 rule).

Layering: ``onepager_actions`` -> ``onepager`` / ``onepager_compare`` -> ``htmlkit`` /
``onepager_common`` -> reports. Std-lib only below it, so LODESTAR imports it unchanged.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from types import SimpleNamespace
from typing import Any
from urllib.parse import quote

from schedule_forensics.reports.onepager import (
    DATE_STATUS,
    OUTSIDE_DRAWN,
    START_FINISH,
    Deck,
    OnePagerDoc,
    Window,
    can_draw,
    deck_links,
    deck_notes,
    has_uid_column,
    item_label,
    key_aliases,
    layout_notes,
    nothing_drawn,
    onepager_tableset,
    parse_date,
    parse_numbered_workbook,
    uid_remedy_of,
    waits_for_fields,
    words,
)
from schedule_forensics.reports.onepager_compare import (
    UNCHANGED,
    PlacedCompare,
    compare_tableset,
    row_label,
)
from schedule_forensics.reports.onepager_links import (
    Link,
    PlacedLink,
    check_link,
    links_table,
    rebind,
)
from schedule_forensics.reports.onepager_risks import (
    RiskDoc,
    header_roles,
    parse_risk_workbook,
    read_risks,
    risks_table,
)
from schedule_forensics.reports.pdf import (
    render_onepager_compare_deck_pdf,
    render_onepager_deck_pdf,
)
from schedule_forensics.reports.pdf_read import read_pdf_payload
from schedule_forensics.reports.pptx import (
    render_onepager_compare_deck_pptx,
    render_onepager_deck_pptx,
)
from schedule_forensics.reports.pptx_read import read_pptx
from schedule_forensics.reports.session_payload import (
    DERIVED,
    FORMAT,
    HEADINGS,
    OPTIONS_KEYS,
    PARTS_FORMAT,
    PIECES_FORMAT,
    ROOT,
    SCHEDULE_FORMAT,
    VALUES_WIDTH,
    VIEW_FORMAT,
    VIEW_KEYS,
    MergeParts,
    PayloadError,
    Restored,
    ScheduleSentences,
    _percent_text,
    base_format,
    build_payload,
    check_format,
    check_format_read,
    check_sheets,
    export_refusal,
    extend_record,
    may_hold_pieces,
    options,
    parse_payload,
    payload_bytes,
    payload_from_sheets,
    payload_tables,
    pieced,
    restore_payload,
    sniff_export,
    viewed,
)
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx_read import XlsxError, read_xlsx_numbered
from schedule_forensics.web.onepager import (
    link_idents,
    linkable_items,
    onepager_deck,
    onepager_view,
    risks_view,
)
from schedule_forensics.web.onepager_common import (
    OnePagerSession,
    compare_source,
    hand_mark,
    page_status_date,
    status_unrecorded,
    status_words,
    timeline_doc,
    timeline_source,
    unstated_files,
    unstated_restored,
)
from schedule_forensics.web.onepager_compare import (
    change_log_doc,
    compare_link_idents,
    linkable_rows,
    onepager_compare_deck,
    onepager_compare_doc,
    onepager_compare_view,
    push_said,
)

PPTX_MEDIA = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
PDF_MEDIA = "application/pdf"
#: The columns the risk register's reader looks at (A to H — a header may put the date anywhere).
RISK_COLUMNS = 8
#: The columns an export workbook's restore sheets use (the links sheet is the widest, 13).
RESTORE_COLUMNS = 13
#: What a file dropped on a LIST slot is told when it is an export (ADR-0544): never guessed into
#: a slot, never read as a list.
_EXPORT_ON_SLOT = {
    "pptx": (
        "That is a PowerPoint, not a list — drop it on “Restore a slide” to bring its slide back."
    ),
    "pdf": ("That is a PDF, not a list — drop it on “Restore a slide” to bring its slide back."),
}
#: The columns a One-Pager list can use: A to F — a swimlane, the Unique ID (ADR-0545), the task,
#: its start, its finish and complete. A cell further right is never read, so it can never widen
#: a row (the reader's width budget, ADR-0539).
ONEPAGER_COLUMNS = 6
#: ...and the columns of a list WITHOUT the Unique-ID column (A to E): every workbook is read at
#: this width first, as LODESTAR 2.1 read it — so such a list parses, and is stored in the
#: session record, cell for cell as it always was, whatever sits in its column F.
LEGACY_COLUMNS = 5
#: The upload form's layout choice -> the parser's forced layout (``None``: detect it).
_LAYOUT_CHOICES = {"auto": None, START_FINISH: START_FINISH, DATE_STATUS: DATE_STATUS}
#: The longest file name the page and the exports carry (the ADR-0263 cap). A longer name is cut
#: to its first ``SOURCE_NAME_MAX`` characters — and the upload says so (:func:`name_cut_notice`).
SOURCE_NAME_MAX = 120


def _clean_name(name: str | None) -> str:
    """A file name as the page would carry it, before the cap: the path stripped, control
    characters removed (the ADR-0263 rule), the ends trimmed."""
    base = (name or "list.xlsx").replace("\\", "/").rsplit("/", 1)[-1]
    return "".join(ch for ch in base if ch.isprintable() and ch not in "\x1f").strip()


def source_name(name: str | None) -> str:
    """The workbook's own name for the page and the exports: the path stripped, control
    characters removed (the ADR-0263 rule), length-capped. Escaped at every render site."""
    return _clean_name(name)[:SOURCE_NAME_MAX] or "list.xlsx"


def name_cut_notice(name: str | None) -> str:
    """The sentence an upload adds to its one-shot message when the file's name is longer than
    the page carries (ADR-0545; the review of 2026-12-01) — ``""`` when the name is carried
    whole. The cap stays; what went was the SILENCE: a 127-character name read "…Quarterly
    Review CURRE" in the title, the subtitle and every export with no mark and no word anywhere.
    It counts the name the page would carry (path and control characters gone), and starts with
    the space that joins it to the sentence before it."""
    whole = len(_clean_name(name))
    if whole <= SOURCE_NAME_MAX:
        return ""
    return (
        f" The file name is {whole} characters long: the page and the exports show its first "
        f"{SOURCE_NAME_MAX}, so its last {whole - SOURCE_NAME_MAX} are not shown."
    )


def parse_window(start: str, end: str) -> Window | str:
    """The two date inputs -> an inclusive ``(first, last)`` window, or the refusal sentence.
    The date input sends ISO; a typed date the One-Pager itself reads (``5/1/27``, ``05/2027``
    — a month-only first date is its first day, a month-only last date its last) is taken
    too. Nothing is guessed: a blank or unreadable side, a date no slide can draw (R-110 N3),
    or a last date before the first, is refused by name and the page keeps its current window."""
    a, b = parse_date(start.strip()[:40]), parse_date(end.strip()[:40])
    if a is None or b is None:
        bad = [f"“{v.strip()[:40] or 'blank'}”" for v, p in ((start, a), (end, b)) if p is None]
        return f"Date window not applied — enter both dates ({' and '.join(bad)} not read)."
    if not can_draw(a[0], a[1], b[0], b[1]):  # R-110 N3
        return f"Date window not applied — {OUTSIDE_DRAWN}."
    if b[1] < a[0]:
        return (
            f"Date window not applied — the last date {b[1].isoformat()} is before the first "
            f"{a[0].isoformat()}."
        )
    return (a[0], b[1])


def read_list(
    data: bytes, filename: str | None, *, max_bytes: int, layout: str = "auto"
) -> OnePagerDoc | str:
    """An uploaded workbook -> its One-Pager document, or the sentence saying why not. Only a
    workbook the reader REFUSES (:class:`XlsxError`) is a sentence; anything else propagates —
    exactly as the routes always behaved."""
    if len(data) > max_bytes:
        return f"List not loaded — file exceeds the {max_bytes // (1024 * 1024)} MB cap."
    refusal = _EXPORT_ON_SLOT.get(sniff_export(data))
    if refusal is not None:
        return refusal
    try:
        # the numbered reader: every row the page cites is the row Excel shows (ADR-0524), and a
        # typed TRUE / FALSE (or a checkbox) reads as the word Excel shows, never as 1 / 0
        sheets = read_xlsx_numbered(data, max_columns=LEGACY_COLUMNS, booleans_as_text=True)
        # column F belongs to a list only when its header declares the Unique-ID column in B
        # (ADR-0545) — which columns A to C alone decide. So the workbook is read at the 2.1
        # width FIRST, exactly as 2.1 read it, and only a sheet that declares the column is
        # taken from a second, wider read: a list without it costs, and reads, what it always did.
        with_ids = {
            name for name, numbered in sheets.items() if has_uid_column([c for _n, c in numbered])
        }
        if with_ids:
            wide = read_xlsx_numbered(data, max_columns=ONEPAGER_COLUMNS, booleans_as_text=True)
            sheets = {
                name: wide[name] if name in with_ids else numbered
                for name, numbered in sheets.items()
            }
    except XlsxError as exc:
        return f"Could not read that file: {exc}"
    if _is_risk_register(sheets):
        return (
            "That workbook is a risk register (its header names a probability and an impact), "
            "not a list — drop it on the Risks slot."
        )
    exported = _export_record(data)
    if exported is not None:
        if base_format(exported) == SCHEDULE_FORMAT or any(
            item.get("derived") for item in exported["lists"].values()
        ):
            # a schedule's slide: its "List (restore)" sheet is a schedule's rows, which the
            # sheet parser misreads (G29) — so no invitation to drop it as a list (G45 d)
            return (
                "That workbook is a Marco export, not a list — drop it on “Restore a slide” "
                "to bring its slide back."
            )
        return (
            "That workbook is a Marco export, not a list — drop it on “Restore a slide” to "
            "bring its slide back, or drop its “List (restore)” sheet as a list of its own."
        )
    return parse_numbered_workbook(
        sheets, source_name(filename), _LAYOUT_CHOICES.get(layout.strip().lower())
    )


def _is_risk_register(sheets: dict[str, list[tuple[int, list[str]]]]) -> bool:
    """Whether the first sheet with content heads a RISK REGISTER — its first content row binds
    the probability and impact roles (:func:`~.onepager_risks.header_roles`) — so a register
    dropped on a list slot (the Timeline takes a drop anywhere) is refused by name, never read
    as a list of unreadable dates that replaces the loaded one (ADR-0544)."""
    for numbered in sheets.values():
        for _n, cells in numbered:
            if any(c.strip() for c in cells):
                roles = header_roles([c.strip() for c in cells])
                return "prob" in roles and "impact" in roles
    return False


def _is_export_workbook(data: bytes) -> bool:
    """Whether the workbook carries the settings sheet every LODESTAR export does (ADR-0544)."""
    return _export_record(data) is not None


def _export_record(data: bytes) -> dict[str, Any] | None:
    """The record an export workbook's settings sheet describes, read at two columns — the
    tolerant door (:func:`payload_from_sheets` refuses no number it can read, whole or not, so a
    list slot still knows an export for one) — or ``None`` when the workbook is not an export."""
    try:
        sheets = read_xlsx_numbered(data, max_columns=2)
    except XlsxError:
        return None
    try:
        record: dict[str, Any] = payload_from_sheets(sheets)[ROOT]
    except PayloadError:
        return None
    return record


def _why_empty(doc: OnePagerDoc) -> str:
    """Why a list drew nothing, TRUE either way: the rows it skipped are listed on the page below
    the message; with none skipped, the sheet held no task or milestone row at all (a header
    alone, or rows carrying only a status) — and there is no list to point at. A sheet whose
    columns look like a Unique-ID list and whose header row declares no such column (or is not
    there) is told the remedy here too (ADR-0545: the empty page shows only the skipped rows,
    and the remedy is what the operator needs)."""
    if doc.problems:
        said = uid_remedy_of(doc.notes)
        remedy = f" {said[0].upper()}{said[1:]}." if said else ""
        return f"{len(doc.problems)} row(s) skipped; see the list below.{remedy}"
    return "the sheet has no task or milestone rows."


# ── /onepager ─────────────────────────────────────────────────────────────────────────────────


def load_list(
    st: OnePagerSession, filename: str | None, data: bytes, *, max_bytes: int, layout: str = "auto"
) -> None:
    """Parse the list into the session with a one-shot summary. A bad workbook, an over-cap
    upload or a list with no usable rows is reported by name, never silently — and so is a file
    name cut at the cap (:func:`name_cut_notice`; the Compare slots and the risk register say
    it the same way). The operator's logic links are KEPT (a re-uploaded list keeps every link
    whose items it still holds)."""
    parsed = read_list(data, filename, max_bytes=max_bytes, layout=layout)
    if isinstance(parsed, str):
        st.onepager_msg, st.onepager_is_error = parsed, True
        return
    if st.onepager is not None:
        # a new list REPLACING the list: the items added by hand went with the list they were
        # added to (LODESTAR 2.8, item 8) — a Timeline of hand items alone keeps them
        drop_hand(st)
    st.onepager = parsed
    st.onepager_title = ""
    # a link whose item's key changed form (its name started or stopped repeating) finds it
    # again, and every link takes its items' identity and label as they are NOW
    st.onepager_links = rebind(
        st.onepager_links, link_idents(st), _labels(st), key_aliases(parsed.items)
    )
    cut = name_cut_notice(filename)
    if not parsed.items:
        st.onepager_msg = f"No usable rows in {parsed.source} — {_why_empty(parsed)}{cut}"
        st.onepager_is_error = True
        return
    skipped = f"; {len(parsed.problems)} row(s) skipped" if parsed.problems else ""
    st.onepager_msg = f"Loaded {len(parsed.items)} item(s) from {parsed.source}{skipped}.{cut}"
    st.onepager_is_error = bool(parsed.problems)


def _labels(st: OnePagerSession) -> dict[str, str]:
    """Every item of the list by key -> ``swimlane · item (date)``, as a link names it."""
    doc = timeline_doc(st)  # the items added by hand too (LODESTAR 2.8, item 8)
    return {it.key: item_label(it) for it in doc.items} if doc is not None else {}


def _compare_aliases(st: OnePagerSession) -> dict[str, str]:
    """The keys the CURRENT list's items answered to before they had Unique IDs (ADR-0545) — a
    Compare link attaches to a row's current side."""
    current = st.onepager_current
    return key_aliases(current.items) if current is not None else {}


def _compare_labels(st: OnePagerSession) -> dict[str, str]:
    """Every compared row with a CURRENT side by key -> how a Compare link names it."""
    doc = onepager_compare_doc(st)
    return {r.key: row_label(r) for r in doc.rows if r.key} if doc is not None else {}


def set_title(st: OnePagerSession, title: str) -> None:
    st.onepager_title = title.strip()[:120]


def set_window(st: OnePagerSession, start: str, end: str, action: str) -> None:
    """Set or clear the slide's date window (ADR-0527) — a refusal is reported, never a
    silently half-applied window."""
    if action == "clear":
        st.onepager_window = None
        st.onepager_msg, st.onepager_is_error = "Showing all dates.", False
        return
    win = parse_window(start, end)
    if isinstance(win, str):
        st.onepager_msg, st.onepager_is_error = win, True
        return
    st.onepager_window = win
    st.onepager_msg = f"Date window set: {win[0].isoformat()} to {win[1].isoformat()}."
    st.onepager_is_error = False


def _cleared_words(st: OnePagerSession, page: str) -> str:
    """DD (R-84 (3), R-88 L1 / L4): the clear message when a document of the session carries a
    status date, or the page draws a restored list whose export recorded none; "" keeps today's."""
    compare = page == "compare"
    here = st.onepager_current if compare else st.onepager
    sd = page_status_date(st, page)  # on Compare the later of the two (LODESTAR 2.6)
    if sd is not None:
        whose = status_words(st, page)  # "the PRIOR schedule's status date, the later of the two"
        return (
            f"Data date cleared — on this page the red line is drawn at {whose}, "
            f"{sd.isoformat()}; each page follows its own schedule's status date, "
            "or the computer's date where it has none."
        )
    if not compare and unstated_files(st):
        # a Timeline of several schedules, one with no status date (LODESTAR 2.7, item 9); a
        # restored record's: the schedules themselves are needed again (verify F9)
        again, restored = "", unstated_restored(st)
        if restored:  # re-verify N6: the restored ones, a live file added or not
            again = (
                " Load the schedule itself to use it."
                if len(restored) == 1
                else " Load the schedules themselves to use them."
            )
        return f"Data date cleared — the red line is drawn at {status_words(st, page)}.{again}"
    if status_unrecorded(here):
        return (
            "Data date cleared — the red line is drawn at the computer's date: the restored file "
            "does not record "
            + ("the CURRENT schedule's" if compare else "this schedule's")
            + " status date. Load the schedule itself to use it."
        )
    docs = (st.onepager, st.onepager_prior, st.onepager_current)
    if any(getattr(d, "status_date", None) is not None for d in docs if d is not None):
        return (
            "Data date cleared — on this page the red line is drawn at the computer's date; each "
            "page follows its own schedule's status date, or the computer's date where it has none."
        )
    return ""


def _swapped_words(st: OnePagerSession) -> str:
    """DD (R-84 (3), R-88 L1; LODESTAR 2.6): what Swap did to the Compare page's data date, said
    only when nothing is typed. The page starts at the LATER of the two status dates, whichever
    slot holds it, so Swap usually leaves it where it was — and says so, naming whose it now is;
    where a restored list's export recorded none (the 2.5 rule, kept by the lead's ruling) Swap
    can move it: to the new CURRENT's status date, or the computer's date (and why)."""
    if st.onepager_today is not None:
        return ""
    swapped_back = SimpleNamespace(
        onepager_prior=st.onepager_current, onepager_current=st.onepager_prior
    )
    before = page_status_date(swapped_back, "compare")  # the date the page started at
    after = page_status_date(st, "compare")
    if after is not None:
        verb = "stays at" if after == before else "is now"
        return f" The data date {verb} {status_words(st, 'compare')}, {after.isoformat()}."
    if after == before:
        return ""
    if status_unrecorded(st.onepager_current):
        return (
            " The data date is now the computer's date: the restored file does not record the "
            "CURRENT schedule's status date. Load the schedule itself to use it."
        )
    return " The data date is now the computer's date."


#: The first year a TYPED data date may carry (LODESTAR 2.6, build 1, item 6): the date box
#: commits what the browser holds when the analyst leaves it, and ``0 3 1 4 2`` then Tab holds
#: 0002-03-14 — taken silently on 2.6.0's first tree (verifier F1). A typed year before 1000 is
#: refused by name. A RESTORED record keeps ADR-0570's bounds (:data:`OUTSIDE_DRAWN`).
TYPED_YEAR_FROM = 1000


def holds_early_year(st: OnePagerSession) -> bool:
    """Whether any document the session holds (the Timeline's list, Compare's PRIOR and CURRENT)
    carries a date — an item's start or finish, or a schedule's status date — in a year before
    :data:`TYPED_YEAR_FROM`. Only then is a data date before that year taken (ADR-0577, verifier
    F1 and its CI regression): the slider commits through :func:`set_today` too, so on a list
    whose dates really are in such a year (ADR-0570 lets a slide draw 0002-01-01 …) it must still
    commit; with no such date loaded, a year before 1000 is a partly typed year and is refused."""
    parts = tuple(part.doc for part in getattr(st, "onepager_parts", ()))  # LODESTAR 2.7, item 9
    for doc in (st.onepager, st.onepager_prior, st.onepager_current, *parts):
        if doc is None:
            continue
        if doc.status_date is not None and doc.status_date.year < TYPED_YEAR_FROM:
            return True
        if any(min(it.start, it.finish).year < TYPED_YEAR_FROM for it in doc.items):
            return True
    return False


def set_today(st: OnePagerSession, page: str, value: str, action: str) -> None:
    """Set or clear the operator's DATA DATE — the red line both One-Pager slides draw, its
    caption and its legend entry (ADR-0541). ONE setting for both pages: ``page``
    (``"onepager"`` or ``"compare"``) only says whose banner carries the one-shot message. A
    date the One-Pager itself reads (ISO from the date input, ``3/1/27``, ``March 1, 2027``) is
    taken; anything else — a date no slide draws, or one whose year is before
    :data:`TYPED_YEAR_FROM` (a partly typed year) while no loaded document holds a date in such a
    year (:func:`holds_early_year`) — is refused by name and the setting stays as it was.
    ``"clear"`` returns each page to its own default: the status date of the schedule that page
    draws (Compare: the later of the two, LODESTAR 2.6; DD, R-84 (3)), else the computer's date —
    an Excel list, a schedule without one, and every POLARIS² page, whose lists never carry one.
    The message says which."""
    if action == "clear":
        st.onepager_today = None
        msg, error = "Data date cleared — the red line is drawn at the computer's date.", False
        msg = _cleared_words(st, page) or msg
    else:
        got = parse_date(value.strip()[:40])
        if got is None:
            msg = f"Data date not applied — “{value.strip()[:40] or 'blank'}” not read."
            error = True
        elif not can_draw(got[0]):  # R-110 N3 (ATTACK-R A-2): the data date is a drawn date too
            msg = f"Data date not applied — {OUTSIDE_DRAWN}."
            error = True
        elif got[0].year < TYPED_YEAR_FROM and not holds_early_year(st):  # a partly typed year
            msg = (
                f"Data date not applied — {got[0].isoformat()} has a year before "
                f"{TYPED_YEAR_FROM}: type the year with four digits ({TYPED_YEAR_FROM} or later)."
            )
            error = True
        else:
            st.onepager_today = got[0]
            msg = (
                f"Data date set: {got[0].isoformat()}. The red line, its caption and the legend "
                "follow it on both One-Pager pages and in every PowerPoint."
            )
            error = False
    if page == "compare":
        st.onepager_compare_msg, st.onepager_compare_is_error = msg, error
    else:
        st.onepager_msg, st.onepager_is_error = msg, error


def drop_hand(st: OnePagerSession) -> None:
    """The items added by hand go (LODESTAR 2.8, item 8) — where the session holds any — and
    every logic link naming one: a hand item never comes back under its key, so a link left
    behind could only ever attach to a later item that took the key."""
    hand = getattr(st, "onepager_manual", ())
    if hand:
        keys = {it.key for it in hand}
        st.onepager_manual = ()
        st.onepager_links = tuple(
            ln for ln in st.onepager_links if ln.pred not in keys and ln.succ not in keys
        )


def clear_list(st: OnePagerSession) -> None:
    """The list, its window, its timescale (LODESTAR 2.10), its title AND its logic links go — they
    described that list — and the items added by hand to it (LODESTAR 2.8, item 8)."""
    gone = len(st.onepager_links)
    drop_hand(st)
    st.onepager = None
    st.onepager_window = None
    st.onepager_timescale = None  # chosen for this list's dates (LODESTAR 2.10, R-A195-4)
    st.onepager_title = ""
    st.onepager_links = ()
    st.onepager_msg = "List cleared." + (f" Its {gone} logic link(s) went with it." if gone else "")
    st.onepager_is_error = False


# ── /onepager-compare ─────────────────────────────────────────────────────────────────────────


def load_compare(
    st: OnePagerSession,
    slot: str,
    filename: str | None,
    data: bytes,
    *,
    max_bytes: int,
    layout: str = "auto",
) -> None:
    """Parse the list into the slot it was dropped on, with a one-shot summary. The slot is the
    operator's statement of which list is PRIOR — never inferred."""
    slot = slot.strip().lower()
    if slot not in ("prior", "current"):
        st.onepager_compare_msg = f"Unknown slot “{slot}” — drop the list onto PRIOR or CURRENT."
        st.onepager_compare_is_error = True
        return
    parsed = read_list(data, filename, max_bytes=max_bytes, layout=layout)
    if isinstance(parsed, str):
        st.onepager_compare_msg, st.onepager_compare_is_error = parsed, True
        return
    if slot == "prior":
        st.onepager_prior = parsed
    else:
        st.onepager_current = parsed
        st.onepager_compare_links = rebind(
            st.onepager_compare_links,
            compare_link_idents(st),
            _compare_labels(st),
            _compare_aliases(st),
        )
    st.onepager_compare_title = ""
    cut = name_cut_notice(filename)
    if not parsed.items:
        st.onepager_compare_msg = (
            f"No usable rows in {parsed.source} ({slot.upper()}) — {_why_empty(parsed)}{cut}"
        )
        st.onepager_compare_is_error = True
        return
    skipped = f"; {len(parsed.problems)} row(s) skipped" if parsed.problems else ""
    st.onepager_compare_msg = (
        f"Loaded {len(parsed.items)} item(s) from {parsed.source} as the {slot.upper()} "
        f"list{skipped}.{cut}"
    )
    st.onepager_compare_is_error = bool(parsed.problems)


def swap_compare(st: OnePagerSession) -> None:
    st.onepager_prior, st.onepager_current = st.onepager_current, st.onepager_prior
    st.onepager_compare_links = rebind(
        st.onepager_compare_links,
        compare_link_idents(st),
        _compare_labels(st),
        _compare_aliases(st),
    )
    st.onepager_compare_title = ""
    st.onepager_compare_msg = "Prior and current swapped."
    st.onepager_compare_msg += _swapped_words(st)
    st.onepager_compare_is_error = False


def set_compare_title(st: OnePagerSession, title: str) -> None:
    st.onepager_compare_title = title.strip()[:120]


def set_compare_window(st: OnePagerSession, start: str, end: str, action: str) -> None:
    """Set or clear the compare slide's date window (ADR-0527), as :func:`set_window`."""
    if action == "clear":
        st.onepager_compare_window = None
        st.onepager_compare_msg, st.onepager_compare_is_error = "Showing all dates.", False
        return
    win = parse_window(start, end)
    if isinstance(win, str):
        st.onepager_compare_msg, st.onepager_compare_is_error = win, True
        return
    st.onepager_compare_window = win
    st.onepager_compare_msg = f"Date window set: {win[0].isoformat()} to {win[1].isoformat()}."
    st.onepager_compare_is_error = False


def clear_compare(st: OnePagerSession) -> None:
    st.onepager_prior = None
    st.onepager_current = None
    st.onepager_compare_window = None
    st.onepager_compare_timescale = None  # as the Timeline's (LODESTAR 2.10, R-A195-4)
    st.onepager_compare_title = ""
    gone = len(st.onepager_compare_links)
    st.onepager_compare_links = ()
    st.onepager_compare_msg = "Both lists cleared." + (
        f" Their {gone} logic link(s) went with them." if gone else ""
    )
    st.onepager_compare_is_error = False


# ── the risk register (both pages, ADR-0544) ──────────────────────────────────────────────────


def _say(st: OnePagerSession, page: str, msg: str, error: bool) -> None:
    if page == "compare":
        st.onepager_compare_msg, st.onepager_compare_is_error = msg, error
    else:
        st.onepager_msg, st.onepager_is_error = msg, error


def load_risks(
    st: OnePagerSession, page: str, filename: str | None, data: bytes, *, max_bytes: int
) -> None:
    """Parse the risk register into the session — ONE register for both pages — with a one-shot
    summary on ``page``. A bad workbook, an over-cap upload, an export dropped here, or a
    register with no usable row is reported by name; the register already loaded stays."""
    if len(data) > max_bytes:
        _say(
            st,
            page,
            f"Risks not loaded — file exceeds the {max_bytes // (1024 * 1024)} MB cap.",
            True,
        )
        return
    refusal = _EXPORT_ON_SLOT.get(sniff_export(data))
    if refusal is not None:
        _say(st, page, refusal, True)
        return
    parsed = read_risks(data, source_name(filename), max_bytes=max_bytes)
    if isinstance(parsed, str):
        _say(st, page, parsed, True)
        return
    cut = name_cut_notice(filename)
    if not parsed.risks:
        why = (
            f"{len(parsed.problems)} row(s) skipped; see the list below."
            if parsed.problems
            else "the sheet has no risk rows."
        )
        _say(st, page, f"No usable risks in {parsed.source} — {why}{cut}", True)
        return
    st.onepager_risks = parsed
    skipped = f"; {len(parsed.problems)} row(s) skipped" if parsed.problems else ""
    has_list = (
        timeline_doc(st) is not None
        if page != "compare"
        else st.onepager_prior is not None and st.onepager_current is not None
    )
    where = (
        "drawn on both slides as triangles, in the colour of each risk's probability"
        if has_list
        else "drawn as triangles once the list the risks threaten is loaded"
    )
    _say(
        st,
        page,
        f"Loaded {len(parsed.risks)} risk(s) from {parsed.source}{skipped} — {where}.{cut}",
        bool(parsed.problems),
    )


def clear_risks(st: OnePagerSession, page: str) -> None:
    had = st.onepager_risks
    st.onepager_risks = None
    _say(
        st,
        page,
        f"Risks cleared — {len(had.risks)} risk(s) from {had.source} no longer drawn."
        if had is not None
        else "No risk register is loaded.",
        False,
    )


# ── restoring a slide from an export (ADR-0544) ───────────────────────────────────────────────

#: What a browser-printed PDF — or any file that is none of LODESTAR's exports — is told.
_NOT_AN_EXPORT = (
    "That file carries no slide record — drop a PowerPoint, PDF or Excel file that Marco, or "
    "LODESTAR 2.1 or later, exported (an older export, or a PDF saved from the browser's Print "
    "dialog, carries none; load the original list instead)."
)
#: The header rows a list REBUILT from a deck's alt text is written under (the alt-text
#: fallback, ADR-0544): the template's own when any shape names a Unique ID (ADR-0545), else the
#: five-column header of a list without the column — so the rebuilt rows read as a dropped list
#: of the same kind would.
_TEMPLATE_HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
_LEGACY_HEAD = ("Swimlane Name", "Task", "Start", "Finish", "Complete")


def _names_ids(items: list[dict[str, Any]]) -> bool:
    """Whether any item shape of a deck names a Unique ID (ADR-0545) — what decides if the
    rebuilt lists carry the column, and what the restore sentence must then say about it."""
    return any(str(it.get("uid") or "").strip() for it in items if it.get("kind", "item") == "item")


def _from_shapes(page: str, ids: bool = False, schedules: Collection[str] = ()) -> str:
    """What a restore from a deck's SHAPES says it could not bring back (ADR-0544; reworded
    for ADR-0545). A shape's alt text names its row — swimlane, item, dates, completion, and
    since ADR-0545 its Unique ID and, on a Compare slide, the name and swimlane a renamed or
    moved task had — so the sentence names only what NO shape carries: a row the slide did not
    draw (skipped by the reader, outside the date window, or past what one slide holds), the
    risk register, and on a Compare slide the PRIOR list's Complete column (a ghost says where
    the task was, never whether it was done). LODESTAR 2.5 (R-21): a deck whose Title marks a
    schedule slot (``schedules``) was written by a program that reads schedules — none released
    before 2.5, and 2.5 leaves nothing off for space — so its sentence drops "past what one slide
    holds"; every other deck keeps it (it may be a released crowded deck: the 2.4 promise).

    And, when the shapes name ids (``ids``), the PRIOR list's OWN Unique IDs (the review of
    2026-12-01): an item's record carries one id — its CURRENT row's when it has one — so the
    prior row of every matched item is rebuilt with that id. Where the two rows' ids differed
    (a pair matched by swimlane and name: a blank cell, an id repeated in the prior list) the
    restored page then counts the pair as matched by Unique ID and no longer reports the
    repeat (unless the current rows repeat an id too). The slide is the same; the sentence
    names what was rebuilt.

    ``schedules`` are the slots the deck's Title marks as derived from a schedule (LODESTAR 2.5,
    CONTRACT G27). Such a slot's shapes carry each task's shape and percent complete — so a PRIOR
    schedule loses no completion — and its own Unique IDs, which a schedule never repeats and
    which an item's record carries whenever its CURRENT row has none or the same; what the deck
    lost with its record is NAMED: the extra fields, the driving slack, and the fields chosen as
    swimlane and include flag with the tasks the selection left out — and, where the slide shaded
    a schedule's bars (the Timeline's schedule; on Compare the CURRENT side only), each task's
    finished part (LODESTAR 2.5: the record's done part; the alt text never carries it). With no
    schedule slot the sentence is the Excel list's, word for word."""
    marked = set(schedules)
    every = marked >= ({"prior", "current"} if page == "compare" else {"list"})
    # LODESTAR 2.5 (R-21): a deck whose Title marks a schedule slot was written by a program that
    # reads schedules — none released before 2.5, which leaves no row off for space — so its
    # shapes lack only what lay outside the window; any other deck may be a released crowded one
    held = "outside its window" if marked else "outside its window, or past what one slide holds"
    lost = [
        f"tasks the slide left off ({held})"
        if every
        else f"rows the slide left off (skipped, {held})"
    ]
    lost.append("the risk register")
    if page == "compare" and "prior" not in marked:
        lost.append("the PRIOR list's Complete column")
    if page == "compare" and ids and "prior" not in marked:
        lost.append(
            "the PRIOR list's own Unique IDs — the prior row of every matched item was rebuilt "
            "with the Unique ID its CURRENT row carries, so a pair the lists matched by swimlane "
            "and name may read here as matched by Unique ID, and a Unique ID repeated in the "
            "PRIOR list may go unreported"
        )
    said = (
        " Rebuilt from the deck's shapes — its record was gone — so what no shape carries is not "
        f"restored: {', '.join(lost[:-1])} and {lost[-1]}."
    )
    if not marked:
        return said
    if page == "compare":
        whose = "each schedule's" if every else f"the {sorted(marked)[0].upper()} schedule's"
        if "current" in marked:
            # a Compare slide shades the CURRENT bars only: their finished parts were drawn
            return (
                f"{said} Any extra fields, each task's finished part (where its shading ends) and "
                "the driving slack were in the record this deck has lost, with "
                f"{whose} swimlane field, include flag and left-out tasks."
            )
        return (
            f"{said} Any extra fields and the driving slack were in the record this deck has "
            f"lost, with {whose} swimlane field, include flag and left-out tasks."
        )
    return (
        f"{said} Any extra fields and each task's finished part (where its shading ends) were in "
        "the record this deck has lost, with the schedule's swimlane field, include flag and "
        "left-out tasks."
    )


def _parts_lost(settings: Mapping[str, Any]) -> str:
    """What a deck of a Timeline drawn from SEVERAL schedules (LODESTAR 2.7, item 9) lost with
    its record, said when its shapes rebuild it as ONE list: the Title counts its files
    (:func:`_record`), and nothing else of them — ``""`` for every other deck."""
    files = settings.get("schedules")
    if isinstance(files, bool) or not isinstance(files, int) or files < 2:
        return ""
    return (
        f" The slide was drawn from {files} schedules: which file each task came from, and the "
        "schedules' fields, were in the record this deck has lost — it comes back as one list."
    )


#: What a deck that lost its record says when its Title names format 8 (LODESTAR 2.9, R-A193-14):
#: its slide held split tasks, and no shape says where their work stopped. Fixed words.
PIECES_LOST = (
    " Where work stopped was in the record this deck has lost, so a split task comes back as one "
    "solid bar."
)


#: The key of a format-9 deck's Title that says its slide held split tasks (LODESTAR 2.10): an 8
#: says it by its number alone, and keeps its bytes.
SPLIT_MARK = "split"


def _held_splits(settings: Mapping[str, Any]) -> bool:
    """Whether a deck's Title says its slide held split tasks: an 8 does, and a 9 that is marked."""
    return settings.get("format") == PIECES_FORMAT or settings.get(SPLIT_MARK) is True


def restore_export(
    st: OnePagerSession,
    page: str,
    filename: str | None,
    data: bytes,
    *,
    max_bytes: int,
    schedule_sentences: ScheduleSentences | None = None,
    merge_parts: MergeParts | None = None,
) -> Restored | str:
    """Put the slide an export carries back on the session — the lists through the parser,
    the settings, the logic links, the risk register — or the sentence saying why not. The
    export's kind is read from its BYTES; the slide lands on the page it came from.

    A list derived from a schedule (format 4) is rebuilt by the record's positional reader, its
    sentences by ``schedule_sentences`` — ``web.lodestar_schedule.schedule_sentences``, which this
    module may not import (it sits above it in the view layer), so LODESTAR's one door hands it in;
    with none such a record is refused by name. A Timeline of several schedules (format 5) is
    rebuilt through ``merge_parts`` (``web.lodestar_schedule.assemble``) the same way. A record
    refused for what it holds leaves the session as it was."""
    if len(data) > max_bytes:
        return f"Nothing restored — file exceeds the {max_bytes // (1024 * 1024)} MB cap."
    kind = sniff_export(data)
    name = source_name(filename)
    try:
        if kind == "pdf":
            raw = read_pdf_payload(data)
            if raw is None:
                return _NOT_AN_EXPORT
            payload = parse_payload(raw)
        elif kind == "pptx":
            deck = read_pptx(data)
            if deck.problem:
                return f"Nothing restored from {name}: {deck.problem}"
            if deck.payload is not None:
                payload = parse_payload(deck.payload)
            elif deck.items:
                payload = _payload_from_deck(deck.settings or {}, deck.items, page, name)
                got = restore_payload(
                    st,
                    payload,
                    risks_reader=parse_risk_workbook,
                    schedule_sentences=schedule_sentences,
                    merge_parts=merge_parts,
                )
                # the slots the Title marks as a schedule's — and, with none, the call (and the
                # sentence) an Excel list's deck always had
                marked = _marked(deck.settings or {}, got.page)
                ids = _names_ids(deck.items)
                said = (
                    _from_shapes(got.page, ids, marked) if marked else _from_shapes(got.page, ids)
                )
                said += _parts_lost(deck.settings or {})
                if _held_splits(deck.settings or {}):
                    said += PIECES_LOST
                return Restored(got.page, got.message + said, got.counts)
            else:
                return _NOT_AN_EXPORT
        elif kind == "xlsx":
            try:
                sheets = read_xlsx_numbered(data, max_columns=RESTORE_COLUMNS)
            except XlsxError as exc:
                return f"Could not read that file: {exc}"
            payload = payload_from_sheets(sheets)
            # the Excel carrier's record is checked like the other two (ADR-0545): a workbook
            # from a later program is refused by name, never restored as an empty slide
            check_format(payload[ROOT])
            check_sheets(sheets, payload[ROOT])
        else:
            return _NOT_AN_EXPORT
        # a schedule's list is refused here when its record is one no export writes — before
        # the session is touched (every list is read first)
        return restore_payload(
            st,
            payload,
            risks_reader=parse_risk_workbook,
            schedule_sentences=schedule_sentences,
            merge_parts=merge_parts,
        )
    except PayloadError as exc:
        return f"Nothing restored from {name}: {exc}."


#: The sheet a schedule's rows stand in for — ``web.lodestar_schedule.SHEET``, which this module
#: may not import (it sits above it in the view layer); a schedule rebuilt from a deck names it too.
_SCHEDULE_SHEET = "Schedule"


def _marked(settings: Mapping[str, Any], page: str) -> tuple[str, ...]:
    """The slots of ``page`` a deck's Title marks as derived from a schedule — the ``derived``
    key ``_record`` writes into the settings (CONTRACT G27, attack SK1-03): what a deck that lost
    its record rebuilds by position, never through the sheet parser."""
    derived = settings.get("derived")
    if not isinstance(derived, dict):
        return ()
    slots = ("prior", "current") if page == "compare" else ("list",)
    return tuple(slot for slot in slots if derived.get(slot) == DERIVED)


def _text(value: Any) -> str:
    return "" if value is None else str(value)


def _payload_from_deck(
    settings: dict[str, Any], items: list[dict[str, Any]], page: str, name: str
) -> dict[str, Any]:
    """A record rebuilt from a deck's alt text alone — a deck re-saved by an app that dropped
    the custom XML part (ADR-0544): every item shape names its swimlane, item, dates and status,
    the Title shape the settings and the links. The rows are written in the template's layout,
    so the parser reads them as a dropped list would — WITH the Unique-ID column when any shape
    names an id (``uid``; ADR-0545), and then the record is format 2, as an export of such a
    list is. A deck whose shapes name none rebuilds the five-column list it always did.

    A slot the Title marks as derived from a schedule (:func:`_marked`, LODESTAR 2.5, CONTRACT
    G27) is rebuilt as a schedule's list instead — format 4, read back by the record's POSITIONAL
    reader, never the sheet parser (G29): its rows the shapes' swimlane, Unique ID, name and
    STORED dates, each row's values its shape and percent complete as the shape's alt text says
    them. What no shape carries is never made up: no field's key (the swimlane field and the
    include flag are ``""``), no extra field, no left-out task, and on Compare the pair's state
    with no target and both switches off — the restore's sentence names each as lost
    (:func:`_from_shapes`)."""
    landed = str(settings["page"]) if settings.get("page") in ("timeline", "compare") else page
    # a shape the deck says was ADDED BY HAND (LODESTAR 2.8, item 8) is no row of any list: the
    # Title carries every hand item, and they come back from there
    real = [it for it in items if it.get("kind", "item") == "item" and it.get("manual") is not True]
    with_ids = _names_ids(items)
    marked = _marked(settings, landed)

    def rows(selected: list[dict[str, Any]]) -> list[list[Any]]:
        out: list[list[Any]] = [[1, list(_TEMPLATE_HEAD if with_ids else _LEGACY_HEAD)]]
        for n, it in enumerate(selected, start=2):
            done = it.get("complete")
            cells = [
                str(it.get("lane", "")),
                str(it.get("name", "")),
                str(it.get("start", "")),
                str(it.get("finish", "")),
                "Complete" if done is True else "",
            ]
            if with_ids:
                cells.insert(1, str(it.get("uid") or ""))
            out.append([n, cells])
        return out

    def listed(slot: str, selected: list[dict[str, Any]], source: str) -> dict[str, Any]:
        if slot not in marked:
            return {"source": source, "sheet": "Sheet1", "layout": None, "rows": rows(selected)}
        written: list[list[Any]] = [[1, list(HEADINGS)]]
        values: list[list[str]] = []
        for n, it in enumerate(selected, start=2):
            uid = _text(it.get("uid"))
            cells = [_text(it.get(k)) for k in ("lane", "name", "start", "finish")]
            written.append([n, [cells[0], uid, cells[1], cells[2], cells[3], ""]])
            shown = [_text(it.get("percent")), _text(it.get("shape"))]
            values.append([str(n), uid, *shown, *[""] * (VALUES_WIDTH - 4)])
        out: dict[str, Any] = {
            "source": source,
            "sheet": _SCHEDULE_SHEET,
            "layout": None,
            "rows": written,
            "derived": DERIVED,
            "lane": "",
            "include": "",
            "extras": [],
            "values": values,
            "left_out": [],
        }
        if landed == "compare":
            out["slack"] = {"target": None, "show": False, "change": False}
        status = settings.get("status")
        if isinstance(status, dict) and slot in status:
            out["status_date"] = status[slot]  # validated by schedule_from_record, the one reader
        return out

    raw_sources = settings.get("sources")
    sources: dict[str, Any] = raw_sources if isinstance(raw_sources, dict) else {}
    lists: dict[str, Any] = {}
    if landed == "compare":
        current = [it for it in real if it.get("side", "current") == "current"]

        def was(it: dict[str, Any]) -> dict[str, Any]:
            # the PRIOR list's row of a shape: under the name and swimlane the task HAD, when
            # the shape says so (``prior_name`` / ``prior_lane`` — a pair matched by Unique ID
            # that was renamed or moved, ADR-0545). Never the current ones written back into
            # the prior list: that would launder the rename away. A schedule's row drawn once
            # says its PRIOR shape and percent the same way, where they differ (LODESTAR 2.5).
            return {
                **it,
                "name": it.get("prior_name") or it.get("name", ""),
                "lane": it.get("prior_lane") or it.get("lane", ""),
                "shape": it.get("prior_shape") or it.get("shape"),
                "percent": it.get("prior_percent") or it.get("percent"),
            }

        # a moved row's ghost is the prior row; an UNCHANGED row is drawn once, so its prior
        # row is rebuilt from its current shape
        prior = [was(it) for it in real if it.get("side") == "prior"] + [
            was(it) for it in current if it.get("status") == "unchanged"
        ]
        lists["prior"] = listed("prior", prior, str(sources.get("prior") or f"{name} (prior)"))
        lists["current"] = listed(
            "current", current, str(sources.get("current") or f"{name} (current)")
        )
    elif real or "list" in sources or "manual" not in settings:
        lists["list"] = listed("list", real, str(sources.get("list") or name))
    links = settings.get("links") if isinstance(settings.get("links"), list) else []
    fmt = SCHEDULE_FORMAT if marked else FORMAT if with_ids else 1
    rec: dict[str, Any] = {
        "format": fmt,
        "program": str(settings.get("program", "")),
        "page": landed,
        "title": str(settings.get("title", "")),
        "window": settings.get("window"),
        "today": settings.get("today"),
        "marking": settings.get("marking", "cui"),
        "lists": lists,
        "links": links,
        "risks": None,
    }
    if "colours" in settings:
        # the swimlane colours the Title carries (LODESTAR 2.8, item 11), judged by the
        # restore's own reader (``colours_of``), refused by name if bent
        rec["colours"] = settings["colours"]
    if "manual" in settings:
        # the items added by hand the Title carries (LODESTAR 2.8, item 8), each marked as one,
        # judged by the restore's own reader (``hand_of``), refused by name if bent
        rec["manual"] = settings["manual"]
        rec["manual_mark"] = settings.get("manual_mark")
    for key in (*OPTIONS_KEYS, *VIEW_KEYS):
        # the swimlane backgrounds and Compare's "Pushed by / Why" switch (LODESTAR 2.8.1), and the
        # timeline's rows and the % complete's switch (2.10), judged the same way (``grounds_of``,
        # ``push_of``, ``timescale_of``, ``percent_of``)
        if key in settings:
            rec[key] = settings[key]
    extend_record(rec, fmt)  # its format, once every key is in — the record writer's own rule
    if "format" in settings:
        # a Title names its record's format from LODESTAR 2.8.1 on, where that is 7 or later: one
        # this program does not read is refused by name, and so is one its keys do not make —
        # but an 8, which no Title's keys can make (LODESTAR 2.9: the pieces were in the record
        # alone), is rebuilt without them, and the restore says so (:data:`PIECES_LOST`); an 8
        # that holds a key of a 9 is no deck's
        named = settings["format"]
        check_format_read(named)
        if named != rec["format"] and (named != PIECES_FORMAT or viewed(rec)):
            raise PayloadError("the deck's Title names a format its settings are not in")
    if SPLIT_MARK in settings and (settings[SPLIT_MARK] is not True or not viewed(rec)):
        raise PayloadError("the deck's Title marks split tasks in a way no export does")
    return {"lodestar": rec}


def _record(st: OnePagerSession, page: str, generator: str) -> tuple[bytes, dict[str, Any]] | str:
    """The export's record as bytes, and the settings the PowerPoint's Title shape also carries
    (the record's settings plus the links and the sources — what the alt-text fallback needs) —
    or the sentence refusing the export: a schedule's record larger than any reader takes
    (:func:`~schedule_forensics.reports.session_payload.export_refusal`, G24).

    A slot derived from a schedule is MARKED in those settings, ``derived: {slot: "schedule"}``
    (CONTRACT G27, attack SK1-03: the painter writes what it is handed), so a deck that loses its
    record can still say which of its slots was a schedule; an Excel list's settings carry no such
    key, and keep their bytes (B0's pins)."""
    payload = build_payload(st, page, program=generator, today=st.onepager_today)
    rec = payload["lodestar"]
    raw = payload_bytes(payload)
    refused = export_refusal(payload, raw)
    if refused:
        return refused
    settings = {
        "page": rec["page"],
        "title": rec["title"],
        "window": rec["window"],
        "today": rec["today"],
        "marking": rec["marking"],
        "program": rec["program"],
        "links": rec["links"],
        "sources": {slot: item["source"] for slot, item in rec["lists"].items()},
    }
    if "colours" in rec:
        # LODESTAR 2.8 (item 11): the swimlane colours chosen, as the record carries them — so a
        # deck that loses its record still restores the colours it was drawn in
        settings["colours"] = rec["colours"]
    if "manual" in rec:
        # LODESTAR 2.8 (item 8): the items added by hand, EVERY one (a shape is only drawn for
        # those on the slide), each marked as one, and the mark's switch — as the record has them
        settings["manual"] = rec["manual"]
        settings["manual_mark"] = rec["manual_mark"]
    if options(rec) or may_hold_pieces(rec):
        # LODESTAR 2.8.1 (format 7): the backgrounds and Compare's "Pushed by / Why" switch, as the
        # record has them — and the record's FORMAT, so a program that does not know it can refuse
        # the deck by name even when its record is gone (2.8.0's Title named none, and 2.8.0 reads
        # none: it drops the two without a word — a disclosed limit). LODESTAR 2.9: an 8 too, and
        # of a Timeline of several schedules, whose settings end early below
        settings["format"] = rec["format"]
        settings.update({key: rec[key] for key in (*OPTIONS_KEYS, *VIEW_KEYS) if key in rec})
        if rec["format"] == VIEW_FORMAT and pieced(rec):
            # LODESTAR 2.10: a 9 no longer says by its number that the slide held split tasks
            settings[SPLIT_MARK] = True
    if base_format(rec) == PARTS_FORMAT and st.onepager is not None:
        # a Timeline of several schedules (LODESTAR 2.7, item 9): a deck that loses its record
        # can rebuild no schedule from its shapes — one Unique ID may stand in two files, and no
        # shape says which — so its Title marks none, and its shapes rebuild ONE list of the
        # merged slide, named by all its files; no status date rides with it
        settings["sources"] = {"list": st.onepager.source}
        settings["schedules"] = len(st.onepager.files)
        return raw, settings
    derived = {
        slot: DERIVED for slot, item in rec["lists"].items() if item.get("derived") == DERIVED
    }
    if derived:
        settings["derived"] = derived
    # DD (R-88 L2): the Title carries the record's status dates — the record's own keys, so the
    # two can never say different dates — so a deck that loses its record restores the date it
    # drew (ATTACK-DD G-1). Never under a typed date (the record has none). On Compare each
    # slot's own (LODESTAR 2.6, lead ruling A187).
    drawn = {s: i["status_date"] for s, i in rec["lists"].items() if "status_date" in i}
    if drawn:
        settings["status"] = drawn
    return raw, settings


# ── logic links (both pages) ──────────────────────────────────────────────────────────────────


def edit_links(
    st: OnePagerSession, page: str, action: str, pred: str = "", succ: str = "", kind: str = "FS"
) -> None:
    """Add, remove or clear the operator's logic links on ``page`` (``"onepager"`` or
    ``"compare"``), with a one-shot message. An add is validated against the items ON THE SLIDE
    (:func:`~schedule_forensics.reports.onepager_links.check_link`); a remove names the link it
    removed; nothing is ever changed silently."""
    compare = page == "compare"
    links = list(st.onepager_compare_links if compare else st.onepager_links)
    names = {k: label for k, label, _row in (linkable_rows(st) if compare else linkable_items(st))}
    kind = (kind or "FS").strip().upper()[:4]
    msg, error = "", False
    if action == "clear":
        links, msg = [], f"All {len(links)} logic link(s) removed."
    elif action == "remove":
        target = Link(pred, succ, kind)
        if target in links:
            gone = links[links.index(target)]
            links.remove(target)
            p = gone.pred_label or names.get(pred, "?")
            s = gone.succ_label or names.get(succ, "?")
            msg = f"Removed the logic link {p} → {s} ({kind})."
        else:
            msg, error = "That logic link is not on this page any more — nothing removed.", True
    elif action == "add":
        new = Link(pred.strip()[:64], succ.strip()[:64], kind)
        why = check_link(links, new, names)
        if why is not None:
            msg, error = why, True
        else:
            idents = compare_link_idents(st) if compare else link_idents(st)
            new = Link(
                new.pred,
                new.succ,
                new.kind,
                names[new.pred],
                names[new.succ],
                idents.get(new.pred, ()),
                idents.get(new.succ, ()),
            )
            links.append(new)
            msg = f"Logic link added: {new.pred_label} → {new.succ_label} ({new.kind})."
    else:
        msg, error = f"Unknown link action “{action[:20]}”.", True
    if compare:
        st.onepager_compare_links = tuple(links)
        st.onepager_compare_links_msg, st.onepager_compare_links_is_error = msg, error
    else:
        st.onepager_links = tuple(links)
        st.onepager_links_msg, st.onepager_links_is_error = msg, error


# ── exports ───────────────────────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class Download:
    """A file to hand back: its bytes, media type and ``Content-Disposition`` header value."""

    content: bytes
    media_type: str
    disposition: str


def attachment(title: str, fallback: str, ext: str) -> str:
    """A ``Content-Disposition`` value that ALWAYS encodes: an ASCII-safe ``filename`` (a slide
    title of "Ωmega" or "日程" used to put a non-Latin-1 character in the header and 500 the
    export) plus the real title as RFC 5987 ``filename*`` for the browsers that read it.

    The ``filename`` is the one Polaris² always sent — every character but an ASCII letter,
    digit, ``.``, ``_`` or ``-`` becomes ``_``, nothing trimmed — for every title it could
    export. A title with a letter or digit outside ASCII (exactly the titles it could not: a
    500) has the underscores standing for them trimmed from the ends: "Ωmega" is ``mega``."""
    safe = "".join(ch if ch.isascii() and (ch.isalnum() or ch in "._-") else "_" for ch in title)
    if any(ch.isalnum() and not ch.isascii() for ch in title):
        safe = safe.strip("_")
    real = quote(f"{title}.{ext}", safe="")
    return f"attachment; filename=\"{safe or fallback}.{ext}\"; filename*=UTF-8''{real}"


def _facts(doc: OnePagerDoc | None) -> dict[str, dict[str, str]]:
    """What a schedule's item shapes add to their alt text (LODESTAR 2.5, CONTRACT G27): by
    Unique ID, each drawn task's ``shape`` and its ``percent`` complete as the RECORD writes it
    (``0`` is ``"0"``) — taken from the DOCUMENT, never from the layout, which carries neither
    (attack SK1-01). An Excel list's document adds nothing: ``{}``."""
    if doc is None or doc.derived != DERIVED or doc.files:
        # a Timeline of several schedules: one Unique ID may stand in two files, so a fact by
        # Unique ID could describe another file's task — its deck's Title marks no schedule
        # either (:func:`_record`), and no shape needs one
        return {}
    return {it.uid: {"shape": it.shape, "percent": _percent_text(it.percent)} for it in doc.items}


def _compare_facts(
    st: OnePagerSession, items: Sequence[PlacedCompare]
) -> dict[tuple[str, str], dict[str, str]] | None:
    """The Compare slide's facts by ``(side, Unique ID)``: a ghost's from the PRIOR document, a
    solid shape's from the CURRENT one. A row drawn ONCE (unchanged: its ghost would sit under its
    bar) has no PRIOR shape, so its one shape also says the PRIOR side's shape and percent where
    they differ from its own (``prior_shape`` / ``prior_percent``, ADR-0545's rule for a renamed
    pair's ``prior_name``) — a deck that lost its record then rebuilds the PRIOR row as the PRIOR
    document had it, never as a copy of the CURRENT one. ``None`` when neither slot is a
    schedule: the deck is written exactly as before. ``items`` are the drawn rows of EVERY page of
    the deck (LODESTAR 2.5): a row on slide 2 is described as a row on slide 1 is."""
    prior, current = _facts(st.onepager_prior), _facts(st.onepager_current)
    if not prior and not current:
        return None
    out = {("prior", uid): dict(fact) for uid, fact in prior.items()}
    out.update({("current", uid): dict(fact) for uid, fact in current.items()})
    for p in items:
        if p.status != UNCHANGED or p.uid not in prior:
            continue
        mine = current.get(p.uid, {})
        was = {f"prior_{key}": text for key, text in prior[p.uid].items() if mine.get(key) != text}
        if was:
            out.setdefault(("current", p.uid), {}).update(was)
    return out


def _no_timeline_slide(doc: OnePagerDoc | None) -> str:
    """Why the Timeline has no slide to export: a date window that holds no item; a SCHEDULE
    that draws no task yet — said in the document's own words (what to choose, or that no task
    is flagged: CONTRACT G30), never that a list is missing; or nothing loaded at all."""
    if doc is not None and doc.items:
        return "no item falls inside the date window — there is no slide to export"
    if doc is not None and words(doc.derived).schedule:
        return f"{nothing_drawn(doc)} There is no slide to export."
    return "load a one-pager list first — there is no slide to export"


def _no_compare_slide(st: OnePagerSession) -> str:
    """Why Compare has no slide to export — as :func:`_no_timeline_slide`: with a SCHEDULE in a
    slot the sentence says which slot is empty, or why each file draws nothing."""
    full = onepager_compare_doc(st)
    if full is not None and full.rows:
        return "no compared item falls inside the date window — there is no slide"
    slots = (("PRIOR", st.onepager_prior), ("CURRENT", st.onepager_current))
    if not any(doc is not None and words(doc.derived).schedule for _slot, doc in slots):
        return "load a PRIOR and a CURRENT one-pager list first — there is no slide"
    empty = _empty_slot(st)
    if empty:
        return f"{empty} — there is no slide"
    waiting = [slot for slot, doc in slots if waits_for_fields(doc)]
    if waiting and any(doc is not None and doc.items for _slot, doc in slots):
        # the pair's gate (LODESTAR 2.5): one file draws items, and nothing is compared while
        # the schedule beside it has no swimlane field or include flag chosen
        return (
            f"the {waiting[0]} schedule waits for its swimlane field and include flag — "
            "nothing is compared yet, so there is no slide"
        )
    why = " ".join(
        f"{slot}: {nothing_drawn(doc) if words(doc.derived).schedule else _NO_ITEMS_IN_LIST}"
        for slot, doc in slots
        if doc is not None
    )
    return f"no task is drawn yet — there is no slide. {why}"


def _empty_slot(st: OnePagerSession) -> str:
    """``the CURRENT slot is empty: Compare needs a PRIOR and a CURRENT`` when one slot holds a
    SCHEDULE and the other nothing — ``""`` otherwise (two documents; or no schedule, where
    today's "load a PRIOR and a CURRENT one-pager list first" stands)."""
    slots = (("PRIOR", st.onepager_prior), ("CURRENT", st.onepager_current))
    if not any(doc is not None and words(doc.derived).schedule for _slot, doc in slots):
        return ""
    empty = [slot for slot, doc in slots if doc is None]
    return f"the {empty[0]} slot is empty: Compare needs a PRIOR and a CURRENT" if empty else ""


#: What :func:`_no_compare_slide` says of an Excel list that stands beside a schedule and holds
#: no item either.
_NO_ITEMS_IN_LIST = "The list has no usable item."


def onepager_pptx(
    st: OnePagerSession,
    today: dt.date,
    marking: str,
    generator: str,
    prepared: dt.date | None = None,
) -> Download | str:
    """The slide /onepager previews, as native PowerPoint shapes — or the refusal sentence
    (never a blank deck) with nothing loaded or nothing inside the date window. ``today`` is
    the slide's data date, ``prepared`` the computer's date the deck says it was generated on
    (``today`` when not given — ADR-0541)."""
    made = today if prepared is None else prepared
    deck = onepager_deck(st, today, made)
    doc, _omitted = onepager_view(st)
    if deck is None or doc is None:
        return _no_timeline_slide(timeline_doc(st))
    source = timeline_source(doc, made, generator, mark=hand_mark(st))
    recorded = _record(st, "timeline", generator)
    if isinstance(recorded, str):
        return recorded
    payload, settings = recorded
    return Download(
        render_onepager_deck_pptx(
            deck,
            marking=marking,
            source=source,
            product=generator,
            payload=payload,
            settings=settings,
            facts=_facts(st.onepager) or None,
        ),
        PPTX_MEDIA,
        attachment(deck.pages[0].title, "one-pager", "pptx"),
    )


def onepager_pdf(
    st: OnePagerSession,
    today: dt.date,
    marking: str,
    generator: str,
    prepared: dt.date | None = None,
) -> Download | str:
    """The Timeline slides as a PDF carrying its record (ADR-0544) — one page per slide of the
    deck (LODESTAR 2.5) — or the refusal."""
    made = today if prepared is None else prepared
    deck = onepager_deck(st, today, made)
    doc, _omitted = onepager_view(st)
    if deck is None or doc is None:
        return _no_timeline_slide(timeline_doc(st))
    source = timeline_source(doc, made, generator, mark=hand_mark(st))
    recorded = _record(st, "timeline", generator)
    if isinstance(recorded, str):
        return recorded
    payload, _settings = recorded
    return Download(
        render_onepager_deck_pdf(
            deck, marking=marking, source=source, product=generator, payload=payload
        ),
        PDF_MEDIA,
        attachment(deck.pages[0].title, "one-pager", "pdf"),
    )


def compare_pptx(
    st: OnePagerSession,
    today: dt.date,
    marking: str,
    generator: str,
    prepared: dt.date | None = None,
) -> Download | str:
    """The compare slides, as native PowerPoint shapes — one slide per page of the deck
    (LODESTAR 2.5) — or the refusal sentence."""
    made = today if prepared is None else prepared
    deck = onepager_compare_deck(st, today, made)
    doc, _omitted = onepager_compare_view(st)
    if deck is None or doc is None:
        return _no_compare_slide(st)
    source = compare_source(doc, made, generator)
    recorded = _record(st, "compare", generator)
    if isinstance(recorded, str):
        return recorded
    payload, settings = recorded
    return Download(
        render_onepager_compare_deck_pptx(
            deck,
            marking=marking,
            source=source,
            product=generator,
            payload=payload,
            settings=settings,
            facts=_compare_facts(st, [p for page in deck.pages for p in page.items]),
        ),
        PPTX_MEDIA,
        attachment(deck.pages[0].title, "one-pager-compare", "pptx"),
    )


def compare_pdf(
    st: OnePagerSession,
    today: dt.date,
    marking: str,
    generator: str,
    prepared: dt.date | None = None,
) -> Download | str:
    """The Compare slides as a PDF carrying its record (ADR-0544) — one page per slide of the
    deck (LODESTAR 2.5) — or the refusal."""
    made = today if prepared is None else prepared
    deck = onepager_compare_deck(st, today, made)
    doc, _omitted = onepager_compare_view(st)
    if deck is None or doc is None:
        return _no_compare_slide(st)
    source = compare_source(doc, made, generator)
    recorded = _record(st, "compare", generator)
    if isinstance(recorded, str):
        return recorded
    payload, _settings = recorded
    return Download(
        render_onepager_compare_deck_pdf(
            deck, marking=marking, source=source, product=generator, payload=payload
        ),
        PDF_MEDIA,
        attachment(deck.pages[0].title, "one-pager-compare", "pdf"),
    )


def _deck_notes(deck: Deck | None) -> list[str]:
    """What the workbook's Notes table says about the slides (LODESTAR 2.5, stage P): nothing is
    left off for space on any export, so no left-off sentence — and on a deck of two or more
    slides its one sentence saying how many and why (page 1's first note, the deck's own words:
    :func:`~schedule_forensics.reports.onepager.slides_note`). ``[]`` for one slide, or none."""
    if deck is None or len(deck.pages) < 2:
        return []
    return deck_notes(deck)[:1]


def _push_notes(st: OnePagerSession) -> list[str]:
    """What the Compare workbook's Notes say while "Pushed by / Why" (LODESTAR 2.8.1) is on and
    the slide cannot show it: the page's one note, headed by the switch's name. ``[]`` else."""
    said = push_said(st)
    return [f"“Pushed by / Why”: {said}"] if said else []


def _deck_link_parts(deck: Deck | None, why: str) -> tuple[list[PlacedLink], list[str]]:
    """The workbook's "Logic links" inputs over EVERY page of the deck (LODESTAR 2.5): the links
    drawn on any slide, and every page's link notes in page order — a link across two slides is
    drawn on neither and named from each end; a link handed to one page is noted once. With no
    deck, nothing drawn and ``why``."""
    if deck is None:
        return [], [why]
    return deck_links(deck), [n for page in deck.pages for n in page.link_notes]


def onepager_workbook(
    st: OnePagerSession, today: dt.date, prepared: dt.date | None = None, generator: str = ""
) -> TableSet | str:
    """The parsed list (scoped to the window), every parser decision, the sheet's layout and the
    operator's logic links — or the refusal sentence with nothing loaded."""
    doc, omitted = onepager_view(st)
    if doc is None:
        return "load a one-pager list first — there is nothing to export"
    deck = onepager_deck(st, today, prepared)
    ts = onepager_tableset(
        doc,
        st.onepager_window,
        omitted,
        extra_notes=(*layout_notes(doc), *_deck_notes(deck)),
    )
    # no slide at all: the window hid every item — or the list has none to show (review SKL-5)
    # — or it is a schedule that draws no task yet, which is no list without a usable item
    said = words(doc.derived)
    drawn = timeline_doc(st)
    if drawn is not None and drawn.items:
        why = _NO_SLIDE_TASKS if said.schedule else _NO_SLIDE
    else:
        why = _NO_TASKS if said.schedule else _NO_ITEMS
    ts = _with_links(ts, st.onepager_links, *_deck_link_parts(deck, why))
    return _with_record(st, "timeline", ts, st.onepager_window, generator)


def compare_workbook(
    st: OnePagerSession, today: dt.date, prepared: dt.date | None = None, generator: str = ""
) -> TableSet | str:
    """The compared rows, summary, decisions and the operator's logic links — or the refusal.
    The rows and the summary are the date window's (:func:`onepager_compare_view`); the "Change
    log" sheet is the whole comparison's (:func:`change_log_doc` — the complete record)."""
    doc, omitted = onepager_compare_view(st)
    if doc is None:
        empty = _empty_slot(st)
        if empty:
            return f"{empty} — nothing to export"
        return "load a PRIOR and a CURRENT one-pager list first — nothing to export"
    deck = onepager_compare_deck(st, today, prepared)
    ts = compare_tableset(
        doc,
        st.onepager_compare_window,
        omitted,
        extra_notes=(*_deck_notes(deck), *_push_notes(st)),
        full=change_log_doc(st),
    )
    full = onepager_compare_doc(st)
    with_schedule = doc.said.schedule or doc.said.mixed
    if full is not None and full.rows:
        why = _NO_SLIDE_FILES if with_schedule else _NO_SLIDE
    elif waits_for_fields(st.onepager_prior) or waits_for_fields(st.onepager_current):
        why = _WAITS_FOR_FIELDS
    else:
        why = _NO_FILE_ROWS if with_schedule else _NO_ROWS
    ts = _with_links(ts, st.onepager_compare_links, *_deck_link_parts(deck, why))
    return _with_record(st, "compare", ts, st.onepager_compare_window, generator)


def _with_record(
    st: OnePagerSession,
    page: str,
    ts: TableSet,
    window: Window | None,
    generator: str = "",
) -> TableSet | str:
    """``ts`` plus the risk register's table (when one is loaded) and the record's sheets —
    what makes the workbook a slide LODESTAR can restore (ADR-0544) — or the sentence refusing
    the export, when a schedule's record is larger than any reader takes (G24)."""
    tables = list(ts.tables)
    register: RiskDoc | None = st.onepager_risks
    if register is not None:
        tables.append(risks_table(register))
        _kept, omitted = risks_view(st, window)
        if omitted:
            tables.append(
                Table(
                    "Risks outside the window",
                    ("Risk",),
                    tuple((o,) for o in omitted),
                )
            )
    program = generator or ts.title.split(" — ", 1)[0]
    payload = build_payload(st, page, program=program, today=st.onepager_today)
    refused = export_refusal(payload)
    if refused:
        return refused
    return TableSet(ts.title, (*tables, *payload_tables(payload)))


#: The one note when there is no slide at all to draw a link on, by its cause: a date window
#: that leaves no item on it, or a list (both Compare lists) with no usable item at all.
_NO_SLIDE = "No item of the list falls inside the date window, so no logic link is drawn."
_NO_ITEMS = "The list has no usable item, so no logic link is drawn."
_NO_ROWS = "Neither list has a usable item, so no logic link is drawn."
#: ... and the same of a schedule (LODESTAR 2.5): it has no "usable items" to lack — no task of
#: it is drawn — and a pair with a schedule in it is two FILES, not two lists.
_NO_TASKS = "No task of the schedule is drawn, so no logic link is drawn."
_NO_FILE_ROWS = "Neither file draws an item, so no logic link is drawn."
_NO_SLIDE_TASKS = "No task of the schedule falls inside the date window, so no logic link is drawn."
_NO_SLIDE_FILES = "No compared item falls inside the date window, so no logic link is drawn."
#: ... and of a pair that is not compared because a schedule has no fields chosen yet.
_WAITS_FOR_FIELDS = (
    "Nothing is compared while a schedule waits for its swimlane field and include flag, so no "
    "logic link is drawn."
)


def _with_links(
    ts: TableSet, links: tuple[Link, ...], drawn: list[PlacedLink], notes: list[str]
) -> TableSet:
    """``ts`` plus a "Logic links" table when the operator drew any (ADR-0539)."""
    if not links:
        return ts
    return TableSet(ts.title, (*ts.tables, links_table(links, drawn, notes)))
