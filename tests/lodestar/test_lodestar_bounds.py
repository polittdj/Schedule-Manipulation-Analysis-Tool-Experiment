"""LODESTAR 2.5's memory bound (stage B10; CONTRACT G36): schedules interned by digest, at most
FOUR distinct schedules held across the session, and the layout cache's key stored on a hit.

A schedule document HOLDS the schedule it was derived from (D3), and the session log keeps sixty
captures by reference — so, before this stage, sixty re-uploads of two files kept sixty distinct
schedules alive (the planner's sandbox, reproduced here on the unchanged tree: 60). Now:

* **Interned.** A schedule committed to a slot whose digest — the SHA-256 of the uploaded bytes —
  a held schedule already has takes the HELD object; the fresh one is let go. The DOCUMENT is
  never interned: the same file dropped twice is a new document and a logged step.
* **Four at most**, counted by identity over everything that can hold one: the three slots, the
  log's undo AND redo captures, and the documents in the layout cache's keys. A slot's schedule
  is never let go; the captures nearest the present keep theirs; a capture past the four keeps
  its documents — the items, the rows, the digest: it draws exactly as it did — and loses their
  schedule, so changing its fields or its target asks for the file again, as after a restore.
  A cache entry that alone holds a fifth is dropped (it is laid out again when asked for).
* **ONE place** does it: the session log's own walk, run after every step it logs, every undo and
  every redo (``lodestar_history.History``) — every committed action reaches the log, the only
  door to undo, so no writer can skip it.

Driven through ``lodestar_actions.perform`` with a FRESH ``read_mspdi`` per upload, exactly as the
server reads every body, and with the page laid out after each action where the server would.
Counts are taken by identity over the session itself, never from the module under test.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import replace
from pathlib import Path

import pytest

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports.onepager import OnePagerDoc, layout_json
from schedule_forensics.web import lodestar_actions, lodestar_history
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web.onepager import onepager_layout
from schedule_forensics.web.onepager_compare import onepager_compare_layout

TODAY = dt.date(2026, 9, 1)
FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
#: Seven small schedules, every one a different file (so a different digest).
FILES = (
    "mspdi/jacked_up_schedule_1.xml",
    "mspdi/jacked_up_schedule_2.xml",
    "mspdi/NEGFLOAT_SubDay_Probe.xml",
    "test_projects/TP1_Library_Progressed.xml",
    "test_projects/TP2_Bridge_4x10_Calendar.xml",
    "mspdi/commercial_construction.xml",
    "test_projects/TP3_Outage_DCMA_Seeded.xml",
)
#: A mapping every one of them draws rows under: the WBS as the swimlane, Active as the flag.
DRAWN = {"lane": "std:WBS", "include": "std:Active"}
#: The refusal a document that no longer holds its schedule gives a change of fields: it asks
#: for the file again (typed here; the whole sentence is B11's to word).
ASKS_FOR_THE_FILE = "Drop its file on the list slot again to change its fields."


#: The bound these tests pin the WALK at: LODESTAR 2.5's four. LODESTAR 2.7 (item 9, lead ruling
#: A188) raised ``MAX_HELD`` to EIGHT — six Timeline schedules and Compare's two — and the walk
#: reads the constant when it runs, so every count below is the walk's at four, unchanged; the
#: value eight and the walk into a Timeline's parts are pinned in
#: ``test_lodestar_several_schedules.py`` (its G36 tests).
BOUND = 4


@pytest.fixture(autouse=True)
def _the_bound_of_four(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ls, "MAX_HELD", BOUND)


def _bytes(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


def _drop(st: LodestarState, name: str, *, page: str = "timeline", slot: str = "") -> str | None:
    """``name`` dropped on a list slot: a FRESH schedule read from its bytes (as the server reads
    every upload), then ``perform``'s upload. The label logged, or ``None``."""
    data = _bytes(name)
    params = {"page": page, "kind": "list"} | ({"slot": slot} if slot else {})
    fresh = sr.read_mspdi(data, Path(name).name)
    outcome = lodestar_actions.perform(
        st,
        st.history,
        "upload",
        params,
        max_bytes=1 << 20,
        upload=(Path(name).name, b""),
        schedule=(fresh, ls.digest(data)),
    )
    return outcome.label


def _map(st: LodestarState, *, page: str = "timeline", slot: str = "") -> lodestar_actions.Outcome:
    params = {"page": page, **DRAWN} | ({"slot": slot} if slot else {})
    return lodestar_actions.perform(st, st.history, "mapping", params, max_bytes=1 << 20)


def _render(st: LodestarState, page: str = "timeline") -> object:
    """The page laid out, as the server lays it out after every action (it fills the cache)."""
    if page == "compare":
        return onepager_compare_layout(st, TODAY)
    return onepager_layout(st, TODAY)


def _docs(values: object) -> list[OnePagerDoc]:
    return [v for v in values if isinstance(v, OnePagerDoc)]  # type: ignore[attr-defined]


def _holders(st: LodestarState) -> list[tuple[object, ...]]:
    """Everything that can hold a schedule: the three slots, every capture of the log (undo's and
    redo's) and every layout-cache key."""
    found: list[tuple[object, ...]] = [(st.onepager, st.onepager_prior, st.onepager_current)]
    found += [step.content for step in (*st.history.past, *st.history.future)]
    found += [entry[0] for entry in st.onepager_cache.values()]
    return found


def _alive(st: LodestarState) -> int:
    """How many DISTINCT schedule objects the session holds, by identity."""
    seen = {
        id(doc.schedule): doc.schedule
        for values in _holders(st)
        for doc in _docs(values)
        if doc.schedule is not None
    }
    return len(seen)


# --- interning ----------------------------------------------------------------------------------


def test_sixty_alternating_re_uploads_keep_two_schedules_alive() -> None:
    """Sixty re-uploads of two files, alternating, each read afresh: the log keeps its sixty steps
    and the session holds TWO schedules — on the Timeline's slot and across Compare's two.

    Seen red on the unchanged tree: 60 alive (every capture held its own fresh read)."""
    for page, slots in (("timeline", ("", "")), ("compare", ("prior", "current"))):
        st = LodestarState()
        for k in range(60):
            assert _drop(st, FILES[k % 2], page=page, slot=slots[k % 2]) is not None
            _render(st, page)
        assert len(st.history.past) == lodestar_history.MAX_STEPS == 60
        assert _alive(st) == 2, page
        held = [doc for doc in (st.onepager, st.onepager_prior, st.onepager_current) if doc]
        assert held and all(doc.schedule is not None for doc in held)


def test_the_same_file_dropped_twice_is_a_new_document_holding_the_held_schedule() -> None:
    """Interning is of the SCHEDULE, never of the document: the same file dropped twice is a NEW
    document (``perform`` and the server's slot generations go by identity) and a logged step —
    whose document takes the schedule object the first drop holds.

    Seen red on the unchanged tree: the second document held a second schedule object. A mutant
    that interns the document (the held equal document put back in the slot) is red here by
    identity: the slot holds the first object again."""
    st = LodestarState()
    assert _drop(st, FILES[0]) == "Schedule loaded: jacked_up_schedule_1.xml"
    first = st.onepager
    assert _drop(st, FILES[0]) == "Schedule loaded: jacked_up_schedule_1.xml"
    second = st.onepager
    assert first is not None and second is not None
    assert second is not first, "a re-upload must be a new document"
    assert second == first
    assert len(st.history.past) == 2
    assert second.schedule is first.schedule, "the held schedule object is taken"
    assert st.history.past[-1].content[0] is first
    assert lodestar_history.CONTENT[0] == "onepager"


def test_the_same_file_on_both_compare_slots_holds_one_schedule() -> None:
    """One file dropped on PRIOR and on CURRENT: two documents, one schedule object."""
    st = LodestarState()
    _drop(st, FILES[2], page="compare", slot="prior")
    _drop(st, FILES[2], page="compare", slot="current")
    prior, current = st.onepager_prior, st.onepager_current
    assert prior is not None and current is not None and prior is not current
    assert prior.schedule is not None and prior.schedule is current.schedule
    assert _alive(st) == 1


# --- the bound ----------------------------------------------------------------------------------


def test_a_fifth_schedule_drops_the_oldest_captures_schedule_and_keeps_its_documents() -> None:
    """Five files, one after another, on the Timeline's slot — the first drawn under a mapping.
    The session holds four: the slot's and the three captures nearest the present. The captures
    of the first file keep their documents, equal and with their very items and digest, and hold
    no schedule. Undone back to the drawn one, it draws exactly the slide it drew, and a change
    of its fields asks for the file again, changing nothing.

    Seen red on the unchanged tree: five alive."""
    st = LodestarState()
    _drop(st, FILES[0])
    assert _map(st).label == "Schedule fields changed"
    drawn = st.onepager
    assert drawn is not None and drawn.items and drawn.schedule is not None
    slide = layout_json(_render(st))  # type: ignore[arg-type]
    for name in FILES[1:5]:
        _drop(st, name)
    assert _alive(st) == 4
    assert st.onepager is not None and st.onepager.schedule is not None
    # the captures of the FIRST file: past[1] (before its mapping) and past[2] (the drawn one)
    unmapped, kept = st.history.past[1].content[0], st.history.past[2].content[0]
    assert isinstance(unmapped, OnePagerDoc) and isinstance(kept, OnePagerDoc)
    assert unmapped.schedule is None and kept.schedule is None
    assert kept == drawn and kept.items is drawn.items and kept.rows is drawn.rows
    assert kept.schedule_digest == drawn.schedule_digest != ""
    # the three captures nearest the present keep theirs
    for step in st.history.past[3:]:
        doc = step.content[0]
        assert isinstance(doc, OnePagerDoc) and doc.schedule is not None
    for _ in range(4):
        assert st.history.undo(st) is not None
    back = st.onepager
    assert back == drawn and back is not None and back.schedule is None
    assert layout_json(_render(st)) == slide  # type: ignore[arg-type]
    steps = len(st.history.past)
    refused = _map(st)
    assert refused.label is None and refused.status == "warn"
    assert ASKS_FOR_THE_FILE in refused.toast
    assert st.onepager is back and len(st.history.past) == steps
    assert _alive(st) <= 4


def test_undone_to_a_pair_that_lost_its_schedules_a_target_asks_for_both_files() -> None:
    """Six files on Compare's two slots in turn: undone four steps, to the first pair — whose
    schedules the bound let go — the slide still holds both documents, and a driving-slack target
    is refused, asking for both files again; nothing is logged. The switches, painting only,
    still work (G38).

    Seen red on the unchanged tree: the first pair still held its schedules (the target was set)."""
    st = LodestarState()
    for k, slot in enumerate(("prior", "current") * 3):
        _drop(st, FILES[k], page="compare", slot=slot)
    assert _alive(st) == 4
    for _ in range(4):
        assert st.history.undo(st) is not None
    prior, current = st.onepager_prior, st.onepager_current
    assert prior is not None and current is not None
    assert (
        prior.source == "jacked_up_schedule_1.xml" and current.source == "jacked_up_schedule_2.xml"
    )
    assert prior.schedule is None and current.schedule is None
    steps = len(st.history.past)
    refused = lodestar_actions.perform(
        st, st.history, "target", {"page": "compare", "target": "5"}, max_bytes=1 << 20
    )
    assert refused.label is None and refused.status == "warn"
    assert "Drop each one's file on its slot again to set a driving-slack target." in refused.toast
    assert len(st.history.past) == steps
    shown = lodestar_actions.perform(
        st, st.history, "slack", {"page": "compare", "show": "on"}, max_bytes=1 << 20
    )
    assert shown.label == "Driving slack shown"


def test_a_slots_schedule_is_never_let_go() -> None:
    """Three different files in the three slots and three more already let through the log: every
    slot keeps its schedule, and the fourth place goes to the nearest capture's.

    Seen red on the unchanged tree (six alive) and under a mutant that ranks the slots after the
    captures (a slot's document lost its schedule)."""
    st = LodestarState()
    _drop(st, FILES[0])
    _drop(st, FILES[1], page="compare", slot="prior")
    _drop(st, FILES[2], page="compare", slot="current")
    _drop(st, FILES[3])
    _drop(st, FILES[4], page="compare", slot="prior")
    _drop(st, FILES[5], page="compare", slot="current")
    slots = (st.onepager, st.onepager_prior, st.onepager_current)
    assert all(doc is not None and doc.schedule is not None for doc in slots)
    assert len({id(doc.schedule) for doc in slots if doc is not None}) == 3
    assert _alive(st) == 4
    # the fourth: the capture before the last drop holds FILES[2] on CURRENT
    nearest = st.history.past[-1].content[lodestar_history.CONTENT.index("onepager_current")]
    assert isinstance(nearest, OnePagerDoc) and nearest.schedule is not None


def test_a_cache_entry_that_alone_holds_a_fifth_schedule_is_dropped() -> None:
    """The Timeline laid out with the first file, then four more dropped without laying it out
    again: the cache's key is all that would still hold the first schedule once the log lets it
    go — so the entry is dropped (it is recomputed when the page is next asked for).

    Seen red on the unchanged tree (five alive) and under a mutant whose walk does not look into
    the cache (five alive: the key held the first)."""
    st = LodestarState()
    _drop(st, FILES[0])
    _render(st)
    assert "onepager" in st.onepager_cache
    for name in FILES[1:5]:
        _drop(st, name)
    assert _alive(st) == 4
    assert "onepager" not in st.onepager_cache
    _render(st)  # laid out again, from the slot's own document
    assert st.onepager_cache["onepager"][0][0] is st.onepager


@pytest.mark.parametrize(("third", "place"), [("prior", 0), ("current", 1)])
def test_a_fifth_schedule_behind_either_document_of_compares_cache_key_drops_the_entry(
    third: str, place: int
) -> None:
    """Compare's cache key holds TWO documents — PRIOR's, then CURRENT's — and the walk looks at
    BOTH: a schedule past the four that only one of them still holds drops the entry, whichever
    of the two it is (``third``: the slot the stray file went to; ``place``: where that slot's
    document stands in the key).

    As an operator reaches it (the same steps were run through the real server — its uploads,
    its pages, the studio's undo — with the same counts): a pair drawn; a third file dropped on
    one Compare slot and the page laid out, so the key holds that file's document; the drop
    undone from the TIMELINE page, which lays out the Timeline and leaves Compare's entry as it
    was; then two more files dropped on the Timeline. The first clears the redo list, so the
    third file's schedule is held by Compare's cache key ALONE — the fourth of four: the entry
    stays. The second makes it the fifth: the entry goes, and the page is laid out again from the
    slots' own documents.

    Seen red (stage B10's verifier): a walk that looks at a key's FIRST value only (V3: five
    alive when the stray is CURRENT's — every other test stayed green, each putting its stray
    document first in its key) and an entry dropped only when ALL its documents are past the
    bound (V11: five alive whichever it is). And: an entry judged by its first document alone
    (CURRENT's stray), and one kept whenever a document of its key holds a schedule a slot
    holds (either)."""
    st = LodestarState()
    _drop(st, FILES[0], page="compare", slot="prior")
    _drop(st, FILES[1], page="compare", slot="current")
    for slot in ("prior", "current"):
        assert _map(st, page="compare", slot=slot).label is not None
    _drop(st, FILES[2], page="compare", slot=third)
    assert _render(st, "compare") is not None, "a slide is laid out"
    # onepager_compare_layout's key: PRIOR's document, CURRENT's, then the rest of the state
    stray = st.onepager_cache["compare"][0][place]
    assert stray is (st.onepager_prior, st.onepager_current)[place]
    assert isinstance(stray, OnePagerDoc) and stray.source == Path(FILES[2]).name
    assert stray.schedule is not None
    # undone from the Timeline: the server lays out the page it was asked from, not Compare
    assert st.history.undo(st) is not None
    _render(st)
    assert st.onepager_prior is not None and st.onepager_current is not None
    assert (st.onepager_prior.source, st.onepager_current.source) == (
        Path(FILES[0]).name,
        Path(FILES[1]).name,
    )
    assert st.onepager_cache["compare"][0][place] is stray
    _drop(st, FILES[3])
    _render(st)
    # the redo list is cleared: Compare's cache key ALONE holds the stray's schedule now — no
    # slot, no capture and no other key does — the fourth of four, so the entry stays
    assert not st.history.future
    key = st.onepager_cache["compare"][0]
    assert key[place] is stray
    elsewhere = [doc for values in _holders(st) if values is not key for doc in _docs(values)]
    assert elsewhere and all(doc.schedule is not stray.schedule for doc in elsewhere)
    assert _alive(st) == 4
    _drop(st, FILES[4])
    _render(st)
    # the fifth: the three slots' and the nearest capture's are kept, the entry is dropped
    assert _alive(st) == 4
    assert "compare" not in st.onepager_cache
    slots = _docs((st.onepager, st.onepager_prior, st.onepager_current))
    assert len(slots) == 3 and all(doc.schedule is not None for doc in slots)
    nearest = st.history.past[-1].content[lodestar_history.CONTENT.index("onepager")]
    assert isinstance(nearest, OnePagerDoc) and nearest.source == Path(FILES[3]).name
    assert nearest.schedule is not None
    assert _render(st, "compare") is not None  # laid out again, from the slots' documents
    key = st.onepager_cache["compare"][0]
    assert key[0] is st.onepager_prior and key[1] is st.onepager_current
    assert _alive(st) == 4


def test_a_cache_hit_lets_go_of_the_first_keys_document() -> None:
    """A slide laid out, the same file dropped again (an EQUAL document, a new object) and the page
    asked for again: the SAME slide comes back (a hit), and the entry's key now holds the NEW
    document — the first one is no longer kept alive behind it (M2's S11).

    Seen red on the unchanged tree: after the hit the key still held the first document."""
    st = LodestarState()
    _drop(st, FILES[0])
    _map(st)
    first = st.onepager
    slide = _render(st)
    _drop(st, FILES[0])
    _map(st)
    second = st.onepager
    assert first is not None and second is not None
    assert second == first and second is not first
    assert _render(st) is slide, "a hit: the same slide for the same state"
    assert st.onepager_cache["onepager"][0][0] is second
    # and on Compare
    st = LodestarState()
    for slot in ("prior", "current"):
        _drop(st, FILES[1], page="compare", slot=slot)
    clay = _render(st, "compare")
    _drop(st, FILES[1], page="compare", slot="current")
    assert _render(st, "compare") is clay
    assert st.onepager_cache["compare"][0][1] is st.onepager_current


# --- the walk, after an undo and a redo -----------------------------------------------------------


def _document(name: str) -> OnePagerDoc:
    data = _bytes(name)
    return ls.document(
        sr.read_mspdi(data, name), sr.FieldMapping(), source=name, digest=ls.digest(data)
    )


def _built(
    st: LodestarState, slot_doc: OnePagerDoc, past: list[OnePagerDoc], future: list[OnePagerDoc]
) -> None:
    """A log built by hand: ``past`` oldest first and ``future`` next first, each capture holding
    one document on the Timeline's slot. Through ``perform`` the redo list can never hold a fifth
    schedule — every committed action clears it — so the walk's count of it is pinned here."""
    for doc in past:
        st.onepager = doc
        st.history.past.append(lodestar_history.Step("built", lodestar_history.capture(st)))
    for doc in future:
        st.onepager = doc
        st.history.future.append(lodestar_history.Step("built", lodestar_history.capture(st)))
    st.onepager = slot_doc


def test_the_walk_runs_after_an_undo_and_a_redo_and_counts_the_redo_list() -> None:
    """Six schedules spread over a hand-built log — two undo captures, three redo captures, the
    slot — and a seventh in a cache entry: an undo, and separately a redo, leave four, the slot's
    and the nearest captures' in undo / redo order; the rest keep their documents, schedule-less.

    Seen red on the unchanged tree (seven alive), under a mutant walk blind to the redo list
    (six alive) and under one that runs after a logged step only."""
    docs = [_document(name) for name in FILES[:6]]
    # after an undo the log is past [1] · slot 2 · future [0, 3, 4, 5]: by distance 1, 0, 3 keep
    # theirs (undo's before redo's at the same distance); after a redo it is past [1, 2, 0] ·
    # slot 3 · future [4, 5]: 0, 4, 2 keep theirs and 5 and 1 — the farthest — lose them
    keeps = {"undo": (2, {1, 0, 3}), "redo": (3, {0, 4, 2})}
    for move, (slot, near) in keeps.items():
        st = LodestarState()
        _built(st, docs[0], past=[docs[1], docs[2]], future=[docs[3], docs[4], docs[5]])
        st.onepager_cache["compare"] = ((_document(FILES[6]), None), None)
        assert _alive(st) == 7
        assert getattr(st.history, move)(st) == "built"
        assert _alive(st) == 4, move
        assert st.onepager == docs[slot] and st.onepager is not None
        assert st.onepager.schedule is docs[slot].schedule
        assert "compare" not in st.onepager_cache
        # every capture kept its documents, equal to what it held; the nearest kept a schedule
        for step in (*st.history.past, *st.history.future):
            doc = step.content[0]
            assert isinstance(doc, OnePagerDoc) and doc in docs
            k = docs.index(doc)
            assert (doc.schedule is docs[k].schedule) == (k in near), (move, k)


def test_a_document_that_differs_only_in_its_digest_is_a_change_and_a_let_go_one_is_not() -> None:
    """The log's ``changed()`` compares with ``!=``: two documents that differ only in their
    digest are a change (H5 f — the schedule itself is not compared); a document that lost only
    its schedule to the bound is NOT one, so the bound never makes a step of its own.

    Seen red under a ``changed()`` that compares the items alone."""
    doc = _document(FILES[0])
    other = replace(doc, schedule_digest="0" * 64)
    assert doc != other
    assert lodestar_history.changed((doc,), (other,))
    assert not lodestar_history.changed((doc,), (replace(doc, schedule=None),))
