"""LAW 1 on paper, for Marco's two pages inside Polaris² (ADR-0612): every printed sheet is marked.

``test_lodestar_print_sheets_browser.py`` and ``test_lodestar_print_guard_browser.py`` hold what
Marco prints as a program of his own. Inside Polaris² the same page comes from another server, with
another program's words, two more scripts and a marking that is set elsewhere. So the same three
checks are made here, by the same readers, on what Polaris² serves: a deck's sheets, the one sheet
of a browser that cannot mark every sheet, and a marking that changed after the page was opened.
"""

from __future__ import annotations

import contextlib
import threading
import time
from collections.abc import Iterator
from dataclasses import replace
from typing import Any

import pytest
import test_lodestar_print_guard_browser as pg
import test_lodestar_print_sheets_browser as ps

from schedule_forensics.ai import Classification
from schedule_forensics.web.app import create_app
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING
from schedule_forensics.web.lodestar_desk import LodestarState
from schedule_forensics.web.state import SessionState
from web.browser_chrome import chrome_kwargs
from web.marco_kit import fix_clock, hosting
from web.test_cui_marking_every_sheet_browser import _free_port

CASES = (("Letter", 1.0), ("A4", 1.0), ("Letter", 0.5))
MARKINGS = pytest.mark.parametrize("unclassified", [False, True], ids=["cui", "unclassified"])


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


@contextlib.contextmanager
def polaris(loaded: LodestarState, unclassified: bool) -> Iterator[tuple[str, SessionState]]:
    """A real Polaris² whose One-Pager pages hold what ``loaded`` holds."""
    import uvicorn

    st = hosting(loaded, unclassified=unclassified)
    fix_clock(st, ps.TODAY)
    port = _free_port()
    config = uvicorn.Config(create_app(st), host="127.0.0.1", port=port, log_level="error")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    while not server.started:
        time.sleep(0.05)
    try:
        yield f"http://127.0.0.1:{port}", st
    finally:
        server.should_exit = True
        thread.join(timeout=10)


def _marking(unclassified: bool) -> str:
    return UNCLASSIFIED_MARKING if unclassified else CUI_MARKING


@MARKINGS
@pytest.mark.parametrize("which", ["k3", "pair"])
def test_every_sheet_of_a_deck_is_marked_and_names_its_source(
    browser: Any,
    which: str,
    unclassified: bool,
) -> None:
    loaded, path, k = ps._deck_state(which)
    with polaris(loaded, unclassified) as (base, _st):
        page = ps.open_page(browser, base + path)
        assert str(ps._state(page)["source"]).endswith(" by POLARIS²")
        assert ps._deck_faults(page, _marking(unclassified), k, CASES) == []
        page.context.close()


@MARKINGS
@pytest.mark.parametrize("which", ["k3", "empty"])
def test_a_browser_that_cannot_mark_every_sheet_prints_one_marked_sheet(
    browser: Any,
    which: str,
    unclassified: bool,
) -> None:
    loaded = ps._deck_state(which)[0] if which != "empty" else LodestarState()
    with polaris(loaded, unclassified) as (base, _st):
        page = ps.open_page(browser, base + "/onepager", init=pg.NOT_CHROMIUM)
        pdf = ps.printed(page, "Letter")
        assert pg.guard_faults(pdf, _marking(unclassified), pg.NOTICE) == []
        page.context.close()


@MARKINGS
def test_a_marking_changed_after_the_page_was_opened_is_on_every_sheet(
    browser: Any,
    unclassified: bool,
) -> None:
    """Set in AI Settings while the tab stands open: the next print carries it (``marking.js``)."""
    loaded, path, k = ps._deck_state("k3")
    with polaris(loaded, not unclassified) as (base, st):
        page = ps.open_page(browser, base + path)
        now = Classification.UNCLASSIFIED if unclassified else Classification.CLASSIFIED
        st.ai_config = replace(st.ai_config, classification=now)
        want, other = _marking(unclassified), _marking(not unclassified)
        page.wait_for_function("t => LSStudio.state().marking.text === t", arg=want, timeout=15_000)
        pdf = ps.printed(page, "Letter")
        assert ps.sheet_faults(pdf, want, str(ps._state(page)["source"]), k) == []
        assert not any(ps._norm(other) in ps.sheet_text(s) for s in ps._Paper(pdf).sheets)
        page.context.close()
