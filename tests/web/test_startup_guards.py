"""Startup wiring of the Law-1 defenses (audit M6 + L3) — the defenses must be LIVE.

The redacting log layer and the net-egress guard both existed but were dead code at
runtime (nothing called them). These tests pin the wiring so it can never silently
die again: building the app must (1) install the CUI-redacting JSON handler on the
``schedule_forensics`` logger namespace and (2) fail closed — refuse to construct —
when the egress guard trips.
"""

from __future__ import annotations

import logging

import pytest
from fastapi import FastAPI

import schedule_forensics.web.app as app_mod
from schedule_forensics import net_guard
from schedule_forensics.logging_redaction import CUIJsonFormatter, CUIRedactingFilter
from schedule_forensics.web.app import create_app
from schedule_forensics.web.state import SessionState

#: The desktop launch gives no session, ``run()`` and an embedder may: both checks hold for both
#: (ADR-0610; a check made only for the one kind of call passed until then).
EITHER_WAY = pytest.mark.parametrize("given", [False, True], ids=["no state", "a state given"])


@EITHER_WAY
def test_create_app_installs_the_redacting_log_handler(
    reset_redacting_logging: None, given: bool
) -> None:
    """M6: after create_app() the runtime logger carries the redacting JSON handler.

    Every ``schedule_forensics.*`` record now flows through the CUI-redacting
    formatter+filter instead of ``logging.lastResort`` (which would print the raw,
    unredacted message to stderr). ``reset_redacting_logging`` clears any leftover handler
    first, so this proves create_app FRESHLY installs it (not a vacuous pass off a prior test).
    """
    create_app(SessionState() if given else None)
    root = logging.getLogger("schedule_forensics")
    assert root.propagate is False  # nothing escapes to the (unredacted) root logger
    assert len(root.handlers) == 1
    handler = root.handlers[0]
    assert isinstance(handler.formatter, CUIJsonFormatter)
    assert any(isinstance(f, CUIRedactingFilter) for f in handler.filters)


def test_the_installed_handler_actually_redacts_a_cui_file_name(
    reset_redacting_logging: None,
) -> None:
    """Behavioral proof, not just structure: a schedule file name logged through the
    installed handler chain comes out as an inert token, never the real name."""
    create_app()
    handler = logging.getLogger("schedule_forensics").handlers[0]
    record = logging.LogRecord(
        name="schedule_forensics.web",
        level=logging.WARNING,
        pathname=__file__,
        lineno=1,
        msg="import failed for 'Site Alpha rebaseline.mpp'",
        args=(),
        exc_info=None,
    )
    assert handler.filter(record)
    rendered = handler.format(record)
    assert "Site Alpha rebaseline.mpp" not in rendered
    assert "<file:mpp#" in rendered  # stable token keeps the line correlatable


@EITHER_WAY
def test_create_app_fails_closed_when_the_egress_guard_trips(
    monkeypatch: pytest.MonkeyPatch, given: bool
) -> None:
    """L3: a forbidden runtime dependency must abort app construction — the tool
    refuses to serve rather than run with an egress-capable client on board. Before anything of
    the app exists, not only before it is returned (ADR-0610)."""
    state = SessionState() if given else None
    monkeypatch.setattr(net_guard, "runtime_requirement_names", lambda: {"requests", "pydantic"})
    built: list[str] = []
    for made in (FastAPI, SessionState):  # on the class itself: whoever makes one is seen
        monkeypatch.setattr(made, "__init__", lambda self, *a, **k: built.append(type(self)))
    with pytest.raises(net_guard.CUIEgressError, match="requests"):
        create_app(state)
    assert built == []


@EITHER_WAY
def test_the_redacting_handler_is_on_before_the_egress_guard_speaks(
    reset_redacting_logging: None, monkeypatch: pytest.MonkeyPatch, given: bool
) -> None:
    """The order of the two (ADR-0610): whatever the guard, or a library it wakes, has to log goes
    through the redacting handler."""
    root = logging.getLogger("schedule_forensics")
    assert root.handlers == []
    seen: list[int] = []
    monkeypatch.setattr(app_mod, "assert_local_only", lambda: seen.append(len(root.handlers)))
    create_app(SessionState() if given else None)
    assert seen == [1]
