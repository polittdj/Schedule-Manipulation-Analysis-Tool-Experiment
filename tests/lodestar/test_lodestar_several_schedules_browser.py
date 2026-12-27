"""A Timeline drawn from several schedules in a REAL browser (LODESTAR 2.7, build 2, item 9).

The studio's own controls do it, scripting ON, in the default BRIGHT view: one schedule dropped on
the list slot and its fields chosen (through the server's routes), then two more ADDED through the
"Add another schedule" drop zone's file input — the studio's script posts each and repaints. The
page then shows one card per schedule; the DATA drawer's Schedule column names each task's own
file; a print of the slide carries the source line naming every file. The other three views
(dark, contrast, console) are NOT rendered here: the rail's new markup is the existing card and
drop-zone idiom, whose contrast the studio's view sweeps already judge.
"""

from __future__ import annotations

import html
import socketserver
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from test_lodestar_several_schedules import FLAG, LANE, V1, V2, V3, fielded

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from web.browser_chrome import chrome_kwargs


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


def test_two_schedules_added_in_the_browser_render_their_files(
    browser: Any, tmp_path: Path
) -> None:
    import datetime as dt

    from lodestar_probe import form, multipart, request

    st = LodestarState(onepager_today=None)
    srv = LodestarServer(0, st, dt.date(2026, 6, 1))
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    port = int(srv.server_port)
    ctx = None
    try:
        body, ctype = multipart({}, V1, fielded(V1))
        got = request(
            port, "POST", "/onepager/upload", body=body, headers=[("Content-Type", ctype)]
        )
        assert got.status == 303
        assert form(port, "/onepager/mapping", {"lane": LANE, "include": FLAG}).status == 303
        files = {}
        for name in (V2, V3):
            files[name] = tmp_path / name
            files[name].write_bytes(fielded(name))
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        ctx.add_init_script(
            "try { sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
        )
        page = ctx.new_page()
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(f"http://127.0.0.1:{port}/onepager")
        page.wait_for_selector("#lsDropAdd", state="attached")
        # the default view is the BRIGHT one (build 1, item 4): nothing was saved
        assert page.evaluate("() => document.documentElement.dataset.theme") == "bright"
        for n, name in enumerate((V2, V3), start=2):
            page.set_input_files("#lsFileAdd", str(files[name]))
            page.wait_for_function(
                f"() => document.querySelectorAll('[data-ls-part]').length === {n}", timeout=30000
            )
        assert st.onepager is not None and st.onepager.files == (V1, V2, V3)
        cards = page.eval_on_selector_all(
            "[data-ls-part] .ls-file-name", "els => els.map(e => e.textContent)"
        )
        assert cards == [V1, V2, V3]
        # ▦ DATA: the drawer's last column is each task's own file
        page.click("[data-ls-data]")
        page.wait_for_selector("#lsData:not([hidden])")
        heads = page.eval_on_selector_all(
            "#lsData table:first-of-type th", "e => e.map(x => x.textContent)"
        )
        assert heads[-1] == "Schedule" and "Unique ID" in heads
        cells = page.eval_on_selector_all(
            "#lsData table:first-of-type tbody tr td:last-child", "e => e.map(x => x.textContent)"
        )
        assert cells == [it.file for it in st.onepager.items]
        assert {V1, V2, V3} <= set(cells)
        # the print carries the source line naming every file
        page.evaluate("() => dispatchEvent(new Event('beforeprint'))")
        lines = page.eval_on_selector_all(".ls-print-source", "e => e.map(x => x.textContent)")
        assert lines and all(
            line.startswith(f"Sources: {V1} + {V2} + {V3} · 45 items") for line in lines
        ), lines
        page.evaluate("() => dispatchEvent(new Event('afterprint'))")
        # the bars carry no file name: nothing per task on a label
        labels = page.eval_on_selector_all("#lsSlide text", "e => e.map(x => x.textContent)")
        assert labels and not any(name in html.unescape(t) for t in labels for name in (V1, V2, V3))
        assert errors == [], errors
    finally:
        if ctx is not None:
            ctx.close()
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)
