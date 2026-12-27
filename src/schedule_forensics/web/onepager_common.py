"""What both One-Pager pages share with Polaris²'s chrome and with LODESTAR (ADR-0539).

A std-lib leaf (it imports only the ``reports`` One-Pager types): the session PROTOCOL the page
and action code is typed against — Polaris²'s :class:`~schedule_forensics.web.state.SessionState`
and LODESTAR's own small state both satisfy it structurally, so the page modules never import the
engine-laden session — and the Compare page's three-part explainer, which ``chrome._EXPLAINERS``
reads for the nav and the page reads for its "How to read this" block (one text, never two).

It is also the ONE home of the slides' SOURCE LINE (LODESTAR 2.5, stage Ps):
:func:`timeline_source` and :func:`compare_source` write the sentence every exported slide and PDF
page carries (the Excel and Word exports carry no such line), so a page or a printed sheet that
must carry it too (LAW 1) says the slides' own words, not a copy.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Callable, Sequence
from dataclasses import MISSING, astuple, dataclass, fields, replace
from typing import TYPE_CHECKING, Any, Protocol, TypeVar

from schedule_forensics.reports import onepager as _layout
from schedule_forensics.reports.onepager import Deck, OnePagerDoc, OnePagerItem
from schedule_forensics.reports.onepager_links import Link
from schedule_forensics.reports.onepager_tiers import timescaled
from schedule_forensics.reports.session_payload import status_slot
from schedule_forensics.reports.session_payload import status_unrecorded as status_unrecorded

if TYPE_CHECKING:
    from schedule_forensics.reports.onepager_compare import CompareDoc
    from schedule_forensics.reports.onepager_risks import RiskDoc
    from schedule_forensics.reports.onepager_tiers import RefusedChoice, Timescale

#: The Compare page's title (the rail entry, the kicker and the explainer key).
COMPARE_TITLE = "One-Pager Compare"


def dates_at_the_bar() -> bool:
    """Whether the slides draw a bar's start and finish dates at its own two ends — beside the
    bar, or inside it where there is no room beside it — and its label is its name alone
    (LODESTAR 2.4's switch, :data:`~schedule_forensics.reports.onepager.DATE_RUNS`), read when
    it is asked: every sentence a page says about where an item's dates are follows it, so the
    words say what the slide draws whichever way the switch is set."""
    return bool(_layout.DATE_RUNS)


#: ``(what it shows, how to read it, why it matters)`` for /onepager-compare. Since ADR-0545 the
#: slide writes no variance beside an item (it writes the item's own dates): the move, in
#: calendar days, is in the CHANGE SUMMARY column and the change log, and a task matched by its
#: Unique ID is one item whatever it is called now. Where the dates are written follows the
#: switch (:func:`dates_at_the_bar`) — as the module is imported: ``chrome._EXPLAINERS`` holds
#: this very tuple.
COMPARE_EXPLAINER: tuple[str, str, str] = (
    "Two One-Pager lists — a prior and a current — on one swimlane slide: the current position "
    + (
        "drawn solid with its own dates, a bar's start at its left end and its finish at its "
        "right end, the prior as a ghost wherever it moved, an "
        if dates_at_the_bar()
        else "drawn solid and labelled with its own dates, the prior as a ghost wherever it "
        "moved, an "
    )
    + "arrow from the old finish to the new one, NEW and REMOVED items tagged, a check beside "
    "what the status column marks complete, the logic links the operator adds, and a CHANGE "
    "SUMMARY column per swimlane that counts slips, pull-ins, unchanged items, additions, "
    "removals, renames and completions and lists what changed, in calendar days.",
    "An arrow pointing right is a slip and one pointing left a pull-in; how far each moved is "
    "written in the CHANGE SUMMARY beside its swimlane (finish +N cal d) and in the change log, "
    "never beside the item. A ghost with no solid shape is REMOVED; a solid shape tagged NEW is "
    "new; an unchanged item is drawn once, solid, at its one date, with no ghost. A check "
    "beside a shape means the status column marks it complete; a thin dark arrow between two "
    "items is a logic link the operator drew. Moves are calendar days because the list carries "
    "no calendar. With a Unique ID column in both lists a task is matched by its id, so a "
    "renamed or re-homed task is one item under its current name and the change log says what "
    "it was called. A name repeated under one swimlane pairs copy for copy on an identical "
    "date; copies left over in both lists are DUPLICATE NAME and are compared with nothing.",
    "Decide which swimlanes carry the movement, which single item slipped most, and whether the "
    "new and removed rows are real scope changes — with Unique IDs a rename no longer hides as "
    "one of each — before the slide goes to the review board.",
)


#: The program Polaris²'s two One-Pager PAGES (``web/onepager.py``, ``web/onepager_compare.py``)
#: are served by: the ``generator`` its export routes hand the actions (``web/app.py``), so the
#: source line a page carries is the one its exports carry — ``tests/web/test_onepager_source.py``
#: holds the page's word to the string the route hands the renderer. LODESTAR serves neither
#: page: its EXPORT routes hand the actions its own name (``web/lodestar_shell.py``'s ``NAME``).
#: Its studio's source word is no part of stage Ps — stage D2e builds it (ruling R-43).
PAGE_GENERATOR = "POLARIS²"


#: How many characters of each file's name the source line of a Timeline drawn from SEVERAL
#: schedules carries, between them (LODESTAR 2.7, item 9): it NAMES every file, and must keep to
#: the footer's two lines however long the names (the footer's own rule, ADR-0545) — so the
#: names share this many characters, a name past its share cut with "…". The whole name of
#: each is in the tables and the Excel export, beside every task.
SOURCE_NAMES_CHARS = 240


def _source_names(files: Sequence[str]) -> str:
    """The files of a Timeline of several schedules as its source line names them."""
    share = max(40, SOURCE_NAMES_CHARS // len(files))
    return " + ".join(f if len(f) <= share else f[: share - 1] + "…" for f in files)


def timeline_source(doc: OnePagerDoc, made: dt.date, generator: str, *, mark: bool = True) -> str:
    """The Timeline's SOURCE LINE: the file's name, how many items the slide's document holds,
    the day the slide was made and the program that made it. Every exported slide and PDF page
    carries it, and (LAW 1) so does Polaris²'s page, as the ``data-source`` of the slide's host
    (``#opHost``; the Compare's line on ``#opcHost``). LODESTAR's studio's word and the printed
    sheets of both programs are no part of stage Ps: stage G5 builds them from this line
    (rulings R-43 and R-44).

    ``doc`` is the document the slides are drawn from — the session's list scoped to its date
    window (:func:`~schedule_forensics.web.onepager.onepager_view`), so the count is that
    DOCUMENT's: the items the window keeps, not the whole list's, and not one slide's — every
    slide of a deck says the same count. ``made`` is the date the line says, by the export
    actions' rule: ``prepared`` whenever it is given — every route of both programs gives it,
    and gives the computer's date, so a line made through a route says when the file was
    written (the data date is drawn on the slide) — and, with no ``prepared``, the date the
    caller was given as ``today`` (the data date, if that is what it was given). ``generator``
    is the program's name. FILE NAMES and counts only — nothing of a task; the caller escapes
    it for its own sink.

    A Timeline drawn from SEVERAL schedules (LODESTAR 2.7, item 9) names every file —
    ``Sources: a.mpp + b.mpp`` — each name within its share of :data:`SOURCE_NAMES_CHARS`.

    Items ADDED BY HAND (LODESTAR 2.8, item 8) are counted, and said: ``7 items (1 added by
    hand)``; a Timeline of hand items alone names its source ``Added by hand``. A slide with none
    says what it always said. ``mark`` is the session's added-by-hand switch
    (:func:`hand_mark`): while it is OFF the line counts them among the items and says no more
    (lead ruling R-A190-2 — the switch governs what the export SHOWS; the record, the DATA
    drawer and Excel still mark them)."""
    hand = sum(1 for it in doc.items if it.manual) if mark else 0
    count = f"{len(doc.items)} items" + (f" ({hand} added by hand)" if hand else "")
    if len(doc.files) >= 2:
        return (
            f"Sources: {_source_names(doc.files)} · {count} · generated "
            f"{made.isoformat()} by {generator}"
        )
    return (
        f"Source: {doc.source or _layout.HAND_FILE} · {count} · generated {made.isoformat()} "
        f"by {generator}"
    )


def compare_source(doc: CompareDoc, made: dt.date, generator: str) -> str:
    """The Compare's SOURCE LINE, as :func:`timeline_source`: both files' names, how many
    compared rows the slide's comparison holds (the comparison scoped to its date window,
    :func:`~schedule_forensics.web.onepager_compare.onepager_compare_view`), the unit of every
    move, the day the slide was made and the program that made it."""
    return (
        f"Prior: {doc.prior_source} · Current: {doc.current_source} · {len(doc.rows)} rows · "
        f"moves in calendar days · generated {made.isoformat()} by {generator}"
    )


def ids_read(doc: OnePagerDoc | None) -> bool:
    """Whether at least ONE Unique ID was read from the list — the matcher's own rule for "the
    list carries Unique IDs" (ADR-0545). A list whose header declares the column while every
    cell of it is blank, a placeholder or an error value carries none: ``uid_column`` says the
    column is THERE, this says whether anything is IN it. Every sentence about a list's ids
    (the file cards, the matching notice) speaks from this one function, so no two of them can
    state different facts about one list (the review of 2026-12-01)."""
    return doc is not None and any(it.uid for it in doc.items)


def uid_card(doc: OnePagerDoc) -> str:
    """What a file card says about the list's Unique-ID column — ``""`` for a list without it,
    `` · Unique IDs in column B`` when ids were read from it, and `` · Unique ID column B (no id
    in it)`` when the header declares the column and no id was read (it said "Unique IDs in
    column B" of such a list, beside a notice that said the list had no such column)."""
    if not doc.uid_column:
        return ""
    if ids_read(doc):
        return f" · Unique IDs in column {doc.uid_column}"
    return f" · Unique ID column {doc.uid_column} (no id in it)"


class OnePagerSession(Protocol):
    """The session attributes the One-Pager pages and their actions read and write — the two
    lists' state, nothing else. A structural type: anything carrying these attributes is one."""

    onepager: OnePagerDoc | None
    onepager_title: str
    onepager_msg: str | None
    onepager_is_error: bool
    #: the operator's DATA DATE — the red line both slides draw (ADR-0541); ``None`` is nothing
    #: typed: each page starts at the status date of the schedule it draws (Compare: the later
    #: of the two, LODESTAR 2.6; DD, R-84 (3)), else at the computer's date (an Excel list, a
    #: schedule without one, and every POLARIS² page, whose lists never carry one)
    onepager_today: dt.date | None
    onepager_window: tuple[dt.date, dt.date] | None
    onepager_prior: OnePagerDoc | None
    onepager_current: OnePagerDoc | None
    onepager_compare_title: str
    onepager_compare_msg: str | None
    onepager_compare_is_error: bool
    onepager_compare_window: tuple[dt.date, dt.date] | None
    #: the operator's logic links on each page (ADR-0539), in the order they were made
    onepager_links: tuple[Link, ...]
    onepager_compare_links: tuple[Link, ...]
    #: each page's one-shot logic-link message, shown INSIDE the links block (where the browser
    #: lands after an add), apart from the page's banner above the slide
    onepager_links_msg: str | None
    onepager_links_is_error: bool
    onepager_compare_links_msg: str | None
    onepager_compare_links_is_error: bool
    #: the last laid-out slide of each page with EVERYTHING it was computed from as its key
    #: (ADR-0540): a page, its PowerPoint and its Excel export in one session read one layout,
    #: and the 144-item, 200-link stress case (15 s) is laid out once, not three times
    onepager_cache: dict[str, tuple[Any, Any]]
    #: the operator's risk register (ADR-0544) — ONE for both pages, drawn on whichever slide is
    #: shown; ``None`` is no register loaded (risks are an option, never a requirement)
    onepager_risks: RiskDoc | None
    #: the analyst's swimlane colours (LODESTAR 2.8, item 11) — ONE setting for both pages:
    #: ``(lane key, colour index)`` pairs sorted by key, each key the lane name's
    #: :func:`~.reports.onepager.colour_key`; ``()`` is no choice (every lane its first-seen
    #: position's colour).
    #: Polaris² never sets it; a restored record may (:mod:`~.reports.session_payload`).
    onepager_lane_colours: tuple[tuple[str, int], ...]
    #: the analyst's swimlane BACKGROUNDS (LODESTAR 2.8.1) — ONE setting for both pages:
    #: ``(lane key, "White" | "Grey")`` pairs sorted by key (:data:`~.reports.onepager.
    #: LANE_GROUND_NAMES`), keyed as the colours are; ``()`` is no choice (every lane the tint of
    #: its own colour). Polaris² never sets it.
    onepager_lane_grounds: tuple[tuple[str, str], ...]
    #: whether Compare's CHANGE SUMMARY says what pushed each slipped task ("Pushed by / Why",
    #: LODESTAR 2.8.1; ``False`` by default). Compare only; Polaris² never sets it.
    onepager_compare_push: bool
    #: the items ADDED BY HAND on the Timeline (LODESTAR 2.8, item 8): kept APART from the
    #: derived document ``onepager`` — which no derivation then loses them from — and drawn after
    #: its items (:func:`timeline_doc`); ``()`` is none. Polaris² never sets it.
    onepager_manual: tuple[OnePagerItem, ...]
    #: whether a hand item is drawn with its mark, a dashed outline and one legend entry
    #: (LODESTAR 2.8, item 8; ``True`` by default). The record marks hand items whatever it says.
    onepager_manual_mark: bool
    #: each slide's chosen timeline rows (LODESTAR 2.10), as its date window is each slide's own:
    #: ``None`` is no choice, the usual years over months. Polaris² never sets them.
    onepager_timescale: Timescale | None
    onepager_compare_timescale: Timescale | None
    #: whether each slide shows its schedule's % complete: the number after a name and the shading
    #: (LODESTAR 2.10; ``True`` by default). Polaris² never sets them.
    onepager_percent: bool
    onepager_compare_percent: bool
    #: the last refusal of the Timescale box and what its lists were set to: the box says the one
    #: and shows the other while it is its page's banner (with scripting off the open box stands
    #: over the banner). Never cleared: a banner is said once, and only the box's own refusal is
    #: equal to it. Polaris² never sets it.
    onepager_timescale_refused: RefusedChoice | None


@dataclass
class OnePagerSnapshot:
    """Every attribute of :class:`OnePagerSession`, read at ONE instant (ADR-0540, review F2).

    Polaris² serves the One-Pager routes with no session lock, so a POST can land while a GET
    is laying the slide out (15 s on the stress case). A layout is computed FROM a snapshot and
    keyed BY the same snapshot — so the cache can never hold the slide of one state under the
    key of another (it did: the key was taken first, the layout re-read the session after the
    POST, and the stale slide was served once the state went back). The actions replace each
    session attribute whole and never mutate one in place, so every attribute here is a value
    the session held. Structurally a session itself: the page code reads it as it reads the
    session. ``tests/reports/test_onepager_fill_and_fit.py`` holds its fields to the protocol's."""

    onepager: OnePagerDoc | None
    onepager_title: str
    onepager_msg: str | None
    onepager_is_error: bool
    onepager_today: dt.date | None
    onepager_window: tuple[dt.date, dt.date] | None
    onepager_prior: OnePagerDoc | None
    onepager_current: OnePagerDoc | None
    onepager_compare_title: str
    onepager_compare_msg: str | None
    onepager_compare_is_error: bool
    onepager_compare_window: tuple[dt.date, dt.date] | None
    onepager_links: tuple[Link, ...]
    onepager_compare_links: tuple[Link, ...]
    onepager_links_msg: str | None
    onepager_links_is_error: bool
    onepager_compare_links_msg: str | None
    onepager_compare_links_is_error: bool
    onepager_cache: dict[str, tuple[Any, Any]]
    onepager_risks: RiskDoc | None
    #: LODESTAR 2.8 (item 11) — the one field with a default: a session object written before it
    #: (a test's minimal session, F-7) reads as "no colour chosen"
    onepager_lane_colours: tuple[tuple[str, int], ...] = ()
    #: LODESTAR 2.8 (item 8) — defaulted for the same reason: no hand item, the mark on
    onepager_manual: tuple[OnePagerItem, ...] = ()
    onepager_manual_mark: bool = True
    #: LODESTAR 2.8.1 — defaulted for the same reason: no background chosen, "Pushed by / Why" off
    onepager_lane_grounds: tuple[tuple[str, str], ...] = ()
    onepager_compare_push: bool = False
    #: LODESTAR 2.10 — defaulted for the same reason: the usual timeline and the
    #: % complete on both slides
    onepager_timescale: Timescale | None = None
    onepager_compare_timescale: Timescale | None = None
    onepager_percent: bool = True
    onepager_compare_percent: bool = True
    onepager_timescale_refused: RefusedChoice | None = None


def snapshot(st: OnePagerSession) -> OnePagerSnapshot:
    """``st``'s One-Pager attributes at this instant (:class:`OnePagerSnapshot`) — a field with a
    default (``onepager_lane_colours``) taken as that default where ``st`` has none."""
    return OnePagerSnapshot(
        **{
            f.name: getattr(st, f.name) if f.default is MISSING else getattr(st, f.name, f.default)
            for f in fields(OnePagerSnapshot)
        }
    )


def lane_choices(st: Any) -> dict[str, int]:
    """The session's swimlane colour choices (:attr:`OnePagerSession.onepager_lane_colours`) as
    the layout reads them, ``{lane key: colour index}`` — ``{}`` when none is chosen."""
    return dict(getattr(st, "onepager_lane_colours", ()) or ())


def ground_choices(st: Any) -> dict[str, str]:
    """The session's swimlane backgrounds (:attr:`OnePagerSession.onepager_lane_grounds`) as the
    layout reads them, ``{lane key: "White" | "Grey"}`` — ``{}`` when none is chosen."""
    return dict(getattr(st, "onepager_lane_grounds", ()) or ())


def timeline_doc(st: Any) -> OnePagerDoc | None:
    """The Timeline as it is DRAWN (LODESTAR 2.8, item 8): the derived document ``st.onepager``
    with the items added by hand after its own (:func:`~.reports.onepager.with_hand`) — what the
    slide, the tables, the logic links and every export read. A derivation reads
    ``st.onepager`` itself: it never sees a hand item."""
    return _layout.with_hand(st.onepager, tuple(getattr(st, "onepager_manual", ()) or ()))


def hand_mark(st: Any) -> bool:
    """Whether the session draws its hand items with their mark (:attr:`OnePagerSession.
    onepager_manual_mark`) — ``True`` where it says nothing."""
    return bool(getattr(st, "onepager_manual_mark", True))


def percent_on(st: Any, page: str) -> bool:
    """Whether ``page``'s slide shows its schedule's % complete (:attr:`OnePagerSession.
    onepager_percent`, LODESTAR 2.10) — ``True`` where the session says nothing."""
    attr = "onepager_compare_percent" if page == "compare" else "onepager_percent"
    return bool(getattr(st, attr, True))


def link_key(links: Sequence[Link]) -> tuple[tuple[Any, ...], ...]:
    """The links as a cache key: EVERY field of each one. :class:`Link` itself compares on its
    identity alone (``pred``, ``succ``, ``kind``), and the layout's absent-end notes read the
    ends' labels and identities too (ADR-0540, review F6)."""
    return tuple(astuple(ln) for ln in links)


T = TypeVar("T")


def cached_layout(st: OnePagerSession, page: str, key: object, compute: Callable[[], T]) -> T:
    """``page``'s last laid-out slide when ``key`` — EVERYTHING the layout is computed from —
    is unchanged, else ``compute()``, kept under that key (ADR-0540). One entry per page; a
    session object without the cache attribute is simply computed for every time. On a hit the
    entry takes THIS key — an equal one, so the same slide — and lets go of the first, which
    would otherwise keep the first state's objects alive behind every later equal one: in
    LODESTAR a document and the schedule it holds (CONTRACT G36, M2's S11)."""
    cache = getattr(st, "onepager_cache", None)
    if cache is None:
        return compute()
    hit = cache.get(page)
    if hit is not None and hit[0] == key:
        cache[page] = (key, hit[1])
        return hit[1]  # type: ignore[no-any-return]
    lay = compute()
    cache[page] = (key, lay)
    return lay


def with_rows(st: OnePagerSession, page: str, usual: T, choice: Timescale | None) -> T:
    """``usual`` — the slide or the deck laid out with the usual timeline, or ``None`` — with
    ``choice``'s rows in its strip (:func:`~.reports.onepager_tiers.timescaled`), kept in a slot
    of its own under the very pages it was made from (R-A195-30). A choice is a pass over finished
    pages and in none of their keys: laying a long list out again takes half a minute, the pass
    less than a tenth of a second. No choice: ``usual`` itself, and the slot is let go."""
    if usual is None or choice is None:
        (getattr(st, "onepager_cache", None) or {}).pop(f"{page}-rows", None)
        return usual

    def rows() -> Any:
        if isinstance(usual, Deck):
            return replace(usual, pages=timescaled(usual.pages, choice))
        slide: Any = usual  # the Timeline's or the Compare's, which this module does not import
        return timescaled((slide,), choice)[0]

    laid: T = cached_layout(st, f"{page}-rows", (usual, choice), rows)
    return laid


# ── DD (R-84 (3), R-88): the data date starts at the schedule's status date — on Compare the
#    LATER of the two schedules' (LODESTAR 2.6, the operator's request of 2026-12-18, item 5) ──
#: How a page's data date was decided: typed by the analyst; the page's schedule's own status date;
#: the computer's date; or the computer's date because the RESTORED file the page draws does not
#: record its schedule's status date (R-88 L1's cost, said where it bites).
DATA_DATE_CHOSEN, DATA_DATE_STATUS, DATA_DATE_CLOCK, DATA_DATE_UNRECORDED = (
    "chosen",
    "status",
    "clock",
    "unrecorded",
)
#: ...and on a Timeline drawn from SEVERAL schedules (LODESTAR 2.7, item 9) the computer's date
#: because one of them — or more — records no status date: the latest of the others may be
#: earlier than the date that one lacks, so none of theirs is taken.
DATA_DATE_UNSTATED = "unstated"


def unstated_files(st: Any) -> tuple[str, ...]:
    """The shown names of the schedules a Timeline of SEVERAL draws from whose files record no
    status date (a restored one: whose export recorded none) — ``()`` for any other Timeline.
    Read off the session alone: the merged document's ``files`` beside its parts."""
    doc = getattr(st, "onepager", None)
    parts = getattr(st, "onepager_parts", ())
    files = getattr(doc, "files", ()) if doc is not None else ()
    if len(files) < 2 or not isinstance(parts, tuple) or len(parts) != len(files):
        return ()
    return tuple(
        name
        for name, part in zip(files, parts, strict=True)
        if getattr(part.doc, "status_date", None) is None
    )


def unstated_restored(st: Any) -> tuple[str, ...]:
    """The shown names, of those :func:`unstated_files` names, of the schedules RESTORED from an
    export whose record holds no status date (:func:`status_unrecorded`: no schedule, no digest)
    — the record lacks the date, not the file (verify F9: the one-file page says "the restored
    file does not record ..."). The rest are LIVE files that record none (re-verify N6: a
    restored record with a live file added names each group in its own words)."""
    doc = getattr(st, "onepager", None)
    parts = getattr(st, "onepager_parts", ())
    files = getattr(doc, "files", ()) if doc is not None else ()
    if not unstated_files(st) or not isinstance(parts, tuple) or len(parts) != len(files):
        return ()
    return tuple(
        name
        for name, part in zip(files, parts, strict=True)
        if getattr(part.doc, "status_date", None) is None and status_unrecorded(part.doc)
    )


def unstated_words(st: Any) -> str:
    """Why a Timeline of several schedules draws the computer's date (:func:`unstated_files`),
    naming the RESTORED parts (their record lacks the date) and the LIVE ones (their file records
    none) apart — ``""`` when every part has a status date."""
    unstated = unstated_files(st)
    if not unstated:
        return ""
    doc = getattr(st, "onepager", None)
    parts = getattr(st, "onepager_parts", ())
    restored = unstated_restored(st)
    live = tuple(
        name
        for name, part in zip(getattr(doc, "files", ()), parts, strict=True)
        if getattr(part.doc, "status_date", None) is None and not status_unrecorded(part.doc)
    )
    said = []
    if restored:
        said.append(
            "the restored file does not record the status "
            f"date{'' if len(restored) == 1 else 's'} of {_series(restored)}"
        )
    if live:
        said.append("no status date is recorded for " + _series(live))
    return "the computer's date: " + ", and ".join(said)


def _series(names: Sequence[str]) -> str:
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


def _is_compare(page: str) -> bool:
    """``page`` read as ``lodestar_actions.page_of`` reads it."""
    return (page or "").strip().lower() in ("compare", "onepager-compare", "/onepager-compare")


def page_doc(st: Any, page: str) -> Any:
    """The document ``page`` draws as ITS schedule: Compare's CURRENT, else the Timeline's list
    (``page`` read as ``lodestar_actions.page_of`` reads it)."""
    return getattr(st, "onepager_current" if _is_compare(page) else "onepager", None)


def page_status_doc(st: Any, page: str) -> Any:
    """The document whose status date is ``page``'s default data date: the Timeline's list; on
    Compare the PRIOR or the CURRENT, whichever carries the LATER status date
    (:func:`~schedule_forensics.reports.session_payload.status_slot`)."""
    if not _is_compare(page):
        return getattr(st, "onepager", None)
    prior, current = getattr(st, "onepager_prior", None), getattr(st, "onepager_current", None)
    return prior if status_slot(prior, current) == "prior" else current


def page_status_date(st: Any, page: str) -> dt.date | None:
    """The status date ``page`` starts at (:func:`page_status_doc`'s), or None."""
    doc = page_status_doc(st, page)
    return getattr(doc, "status_date", None) if doc is not None else None


def status_words(st: Any, page: str) -> str:
    """Whose status date ``page`` starts at, in the page's words: "the file's" (the Timeline),
    "the CURRENT schedule's", or — when the PRIOR's is the later one (LODESTAR 2.6) — "the PRIOR
    schedule's …, the later of the two" / "…, the only one of the two" (the CURRENT has none)."""
    if not _is_compare(page):
        doc = getattr(st, "onepager", None)
        files = getattr(doc, "files", ()) if doc is not None else ()
        if len(files) >= 2:  # a Timeline of several schedules (LODESTAR 2.7, item 9)
            unstated = unstated_words(st)  # verify F9, re-verify N6: restored and live apart
            if unstated:
                return unstated
            return f"the latest status date of its {len(files)} schedules"
        return "the file's status date"
    prior = getattr(st, "onepager_prior", None)
    if page_status_doc(st, page) is not prior or prior is None:
        return "the CURRENT schedule's status date"
    current = getattr(st, "onepager_current", None)
    other = getattr(current, "status_date", None) if current is not None else None
    return "the PRIOR schedule's status date, the " + (
        "later of the two" if other is not None else "only one of the two"
    )


def data_date(st: Any, page: str, clock: dt.date) -> dt.date:
    """The analyst's typed date, else the page's status date, else the clock."""
    typed: dt.date | None = st.onepager_today
    if typed is not None:
        return typed
    return page_status_date(st, page) or clock


def data_date_basis(st: Any, page: str, today: dt.date) -> str:
    """``chosen`` / ``status`` (only when ``today`` IS the page's status date) / ``unstated``
    (the computer's date on a Timeline of several schedules, one of which records no status
    date: :func:`unstated_files`) / ``unrecorded`` (the computer's date over a restored list
    with no recorded status date) / ``clock``."""
    if st.onepager_today is not None:
        return DATA_DATE_CHOSEN
    if page_status_date(st, page) == today:
        return DATA_DATE_STATUS
    if not _is_compare(page) and unstated_files(st):
        return DATA_DATE_UNSTATED
    return DATA_DATE_UNRECORDED if status_unrecorded(page_doc(st, page)) else DATA_DATE_CLOCK


def basis_words(basis: str, compare: bool, status: str = "") -> str:
    """The takeaway's bracket for a data date that was not typed ("" keeps today's words);
    ``status`` names whose status date it is (:func:`status_words`) — by default the CURRENT
    schedule's on Compare, the file's on the Timeline."""
    whose = "the CURRENT schedule's" if compare else "the file's"
    if basis == DATA_DATE_STATUS:
        return status or f"{whose} status date"
    if basis == DATA_DATE_UNSTATED:  # a Timeline of several schedules: whose has none
        return status or "the computer's date: a schedule records no status date"
    if basis == DATA_DATE_UNRECORDED:
        return (
            "the computer's date: the restored file does not record "
            + ("the CURRENT schedule's" if compare else "this schedule's")
            + " status date"
        )
    return ""
