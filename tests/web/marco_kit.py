"""What the tests of Marco inside Polaris² share (ADR-0612): his session, found on Polaris²'s."""

from __future__ import annotations

import datetime as dt
from dataclasses import fields, replace

from schedule_forensics.ai import Classification
from schedule_forensics.web import marco
from schedule_forensics.web.lodestar_desk import LodestarState
from schedule_forensics.web.state import SessionState


def marco_of(st: SessionState) -> LodestarState:
    """Everything the two One-Pager pages hold: the attributes ``SessionState`` carried itself
    before the swap (``onepager``, ``onepager_links``, …), plus the undo log."""
    return marco.desk_of(st).state


#: What is the hosted session's own: the marking is Polaris²'s, the rest is made with the object.
_HIS_OWN = {"unclassified", "program", "history", "lock"}


def hosting(loaded: LodestarState, *, unclassified: bool = False) -> SessionState:
    """A Polaris² session whose One-Pager pages hold what ``loaded`` holds."""
    st = SessionState()
    if unclassified:
        st.ai_config = replace(st.ai_config, classification=Classification.UNCLASSIFIED)
    his = marco_of(st)
    for one in fields(LodestarState):
        if one.name not in _HIS_OWN:
            setattr(his, one.name, getattr(loaded, one.name))
    return st


def fix_clock(st: SessionState, today: dt.date) -> None:
    """The computer's date, for the pages and their exports. (``marco_of(st).onepager_today`` is
    the data date the analyst chose: another thing.)"""
    marco.desk_of(st).today = today
