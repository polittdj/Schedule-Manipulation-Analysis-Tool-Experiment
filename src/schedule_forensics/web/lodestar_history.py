"""LODESTAR's session log — undo and redo for every committed change (ADR-0543).

LODESTAR holds everything in memory, so its history is the same thing: a list of the changes the
operator made this session, newest last, each with the label the studio's log shows ("Data date
2027-03-01", "Add link CDR → Boots 1 (FS)") and the CONTENT it replaced. Undo puts the content
back and moves the step to the redo list; redo re-applies it; any new change clears the redo list.
At most :data:`MAX_STEPS` are kept — the oldest falls off.

The content is the operator's work on BOTH pages and the marking, and nothing else
(:data:`CONTENT`): never a one-shot message, never the layout cache (keyed by the content, so a
restored state finds — or recomputes — its own slide). The actions replace a session attribute
whole and never mutate one in place (ADR-0540's snapshot rule), so a captured tuple is a value
the session held, and holding it costs a reference, not a copy.

A reference to a document is a reference to the SCHEDULE it holds (LODESTAR 2.5) — about 24 MB
for the 23.8 MB reference file, measured — so after every step it logs, every undo and every
redo, the log walks everything that can hold one — the slots, its own captures both ways, the
layout cache's keys — and keeps at most
:data:`~schedule_forensics.web.lodestar_schedule.MAX_HELD` (CONTRACT G36;
:func:`~schedule_forensics.web.lodestar_schedule.bound`). ONE place, and no writer can skip it:
every committed change reaches the log — the only door to undo — and undo and redo are the log's
own.

Std-lib only, so ``LODESTAR.pyz`` carries it verbatim.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from schedule_forensics.web import lodestar_schedule

#: The session attributes an undo restores: both pages' lists, titles, windows and links, the ONE
#: data date, the risk register (ADR-0544) and the marking — and, since LODESTAR 2.7 (item 9),
#: the schedules a Timeline draws from (its parts; ``()`` while it draws from one or none) — and,
#: since LODESTAR 2.8, the swimlane colours the analyst chose (item 11), the items added by hand
#: and the switch of their mark (item 8) — and, since LODESTAR 2.8.1, the swimlane backgrounds and
#: Compare's "Pushed by / Why" switch — and, since LODESTAR 2.10, each slide's timeline rows
#: and whether it shows the % complete. Everything else a session holds is derived or one-shot.
CONTENT: tuple[str, ...] = (
    "onepager",
    "onepager_parts",
    "onepager_title",
    "onepager_window",
    "onepager_links",
    "onepager_today",
    "onepager_prior",
    "onepager_current",
    "onepager_compare_title",
    "onepager_compare_window",
    "onepager_compare_links",
    "onepager_risks",
    "onepager_lane_colours",
    "onepager_manual",
    "onepager_manual_mark",
    "onepager_lane_grounds",
    "onepager_compare_push",
    "onepager_timescale",
    "onepager_compare_timescale",
    "onepager_percent",
    "onepager_compare_percent",
    "unclassified",
)
#: The one-shot messages an undo or redo clears — a sentence about the state it replaced would
#: describe a state no longer on the page.
MESSAGES: tuple[str, ...] = (
    "onepager_msg",
    "onepager_links_msg",
    "onepager_compare_msg",
    "onepager_compare_links_msg",
)
#: The most steps the log keeps (the design handoff's figure).
MAX_STEPS = 60
#: The attributes of :data:`CONTENT` that hold a slot's document — what the memory bound never
#: takes a schedule from: the Timeline's list, the schedules it draws from (its parts, LODESTAR
#: 2.7 item 9: a tuple of them) and Compare's PRIOR and CURRENT.
SLOTS: tuple[str, ...] = ("onepager", "onepager_parts", "onepager_prior", "onepager_current")

Content = tuple[Any, ...]


def capture(st: object) -> Content:
    """``st``'s content (:data:`CONTENT`) at this instant."""
    return tuple(getattr(st, name) for name in CONTENT)


def restore(st: object, content: Content) -> None:
    """Put ``content`` back on ``st`` and clear its one-shot messages."""
    for name, value in zip(CONTENT, content, strict=True):
        setattr(st, name, value)
    for name in MESSAGES:
        setattr(st, name, None)
        setattr(st, name.replace("_msg", "_is_error"), False)


def changed(before: Content, after: Content) -> bool:
    """Whether anything the operator owns differs. Identity first — a document is a large value,
    and the actions replace what they change — then equality, so a title set to what it already
    was, or a refused action that touched nothing, is not a step."""
    return any(a is not b and a != b for a, b in zip(before, after, strict=True))


@dataclass(frozen=True)
class Step:
    """One change: the label the log shows and the content on the OTHER side of it — the state
    before it on the undo list, the state after it on the redo list."""

    label: str
    content: Content


@dataclass
class History:
    """The session's undo and redo lists (newest last / next first)."""

    past: list[Step] = field(default_factory=list)
    future: list[Step] = field(default_factory=list)

    def record(self, label: str, before: Content, st: object, *, always: bool = False) -> bool:
        """Log the change that turned ``before`` into ``st``'s content now, as ``label`` — when
        something changed (or ``always``: a list loaded again is a step even when its rows read
        the same). A new step clears the redo list. Returns whether a step was logged."""
        _settle(st)
        logged = always or changed(before, capture(st))
        if logged:
            self.past.append(Step(label, before))
            del self.past[:-MAX_STEPS]
            self.future.clear()
        self._bound(st)
        return logged

    def undo(self, st: object) -> str | None:
        """Step back once; the label undone, or ``None`` with nothing to undo."""
        if not self.past:
            return None
        step = self.past.pop()
        self.future.insert(0, Step(step.label, capture(st)))
        restore(st, step.content)
        self._bound(st)
        return step.label

    def redo(self, st: object) -> str | None:
        """Re-apply the step last undone; its label, or ``None`` with nothing to redo."""
        if not self.future:
            return None
        step = self.future.pop(0)
        self.past.append(Step(step.label, capture(st)))
        restore(st, step.content)
        self._bound(st)
        return step.label

    def _bound(self, st: object) -> None:
        """THE memory bound's one place (G36): ``st``'s slots, this log's captures — undo's and
        redo's, nearest the present first — and its layout cache's keys walked by
        :func:`~schedule_forensics.web.lodestar_schedule.bound`. A slot whose document took a held
        schedule is set again; a capture that changed is a new :class:`Step` (they are frozen) in
        its own place; a cache entry that would keep a schedule past the bound is dropped."""
        nearest: list[tuple[list[Step], int]] = []
        for k in range(max(len(self.past), len(self.future))):
            if k < len(self.past):
                nearest.append((self.past, len(self.past) - 1 - k))
            if k < len(self.future):
                nearest.append((self.future, k))
        cache = getattr(st, "onepager_cache", None)
        entries = list(cache.items()) if isinstance(cache, dict) else []
        slots = tuple(getattr(st, name, ()) for name in SLOTS)
        held_slots, held_captures, stays = lodestar_schedule.bound(
            slots,
            tuple(steps[i].content for steps, i in nearest),
            tuple(_key(entry) for _page, entry in entries),
        )
        for name, was, now in zip(SLOTS, slots, held_slots, strict=True):
            if now is not was:
                setattr(st, name, now)
        for (steps, i), content in zip(nearest, held_captures, strict=True):
            if content is not steps[i].content:
                steps[i] = Step(steps[i].label, content)
        for (page, _entry), keep in zip(entries, stays, strict=True):
            if not keep and isinstance(cache, dict):
                del cache[page]

    @property
    def undo_label(self) -> str:
        return self.past[-1].label if self.past else ""

    @property
    def redo_label(self) -> str:
        return self.future[0].label if self.future else ""

    def labels(self) -> list[str]:
        """The log, newest first — what the studio's Session log lists."""
        return [s.label for s in reversed(self.past)]


def _settle(st: object) -> None:
    """A Timeline's parts no document is made of any more — its list replaced by a writer that
    knows nothing of parts (an Excel list, a restore of one schedule, a clear) — are dropped
    before the step is logged, so no capture keeps them and the memory bound counts no schedule
    the page no longer draws (LODESTAR 2.7, item 9). The parts of the list in the slot stay."""
    if getattr(st, "onepager_parts", ()) and not lodestar_schedule.holds_parts(st):
        st.onepager_parts = ()  # type: ignore[attr-defined]


def _key(entry: object) -> tuple[object, ...]:
    """A layout-cache entry's key — ``(key, slide)`` as ``onepager_common.cached_layout`` stores
    it — as the tuple of values the bound looks through (``()`` for anything else)."""
    if isinstance(entry, tuple) and entry and isinstance(entry[0], tuple):
        return entry[0]
    return ()
