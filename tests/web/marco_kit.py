"""What the tests of Marco inside Polaris² share (ADR-0612): his session, found on Polaris²'s."""

from __future__ import annotations

import datetime as dt

from schedule_forensics.web import marco
from schedule_forensics.web.lodestar_desk import LodestarState
from schedule_forensics.web.state import SessionState


def marco_of(st: SessionState) -> LodestarState:
    """Everything the two One-Pager pages hold: the attributes ``SessionState`` carried itself
    before the swap (``onepager``, ``onepager_links``, …), plus the undo log."""
    return marco.desk_of(st).state


def fix_clock(st: SessionState, today: dt.date) -> None:
    """The computer's date, for the pages and their exports. (``marco_of(st).onepager_today`` is
    the data date the analyst chose: another thing.)"""
    marco.desk_of(st).today = today
