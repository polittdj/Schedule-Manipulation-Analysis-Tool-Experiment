"""Marco inside Polaris² in a real browser (ADR-0612): what only a browser can break.

A page the browser kept alive and brings back with its Back button; a tab left open while the
marking changes elsewhere; the heartbeat without which Polaris² stops; the script's own words; the
printed sheets.
"""

from __future__ import annotations

import contextlib
import json
import socket
import threading
import time
from collections.abc import Callable, Iterator
from dataclasses import replace
from typing import Any

import pytest

pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")

from schedule_forensics.ai import Classification
from schedule_forensics.web import app as app_mod
from schedule_forensics.web import lodestar_actions as acts
from schedule_forensics.web import marco
from schedule_forensics.web.app import create_app
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING
from schedule_forensics.web.state import SessionState

from .browser_chrome import full_chrome_kwargs
from .test_cui_marking_every_sheet_browser import _norm, _Paper

BAR = "document.querySelector('.cui-banner').textContent"
BARS = "[...document.querySelectorAll('.cui-banner,[data-ls-mark]')].map(e => e.textContent)"


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    """Chromium as people have it: Playwright switches the page cache off, and that cache is what
    brings an old page back."""
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    off = ["--disable-back-forward-cache"]
    b = pw.chromium.launch(**full_chrome_kwargs(), ignore_default_args=off)
    yield b
    b.close()
    pw.stop()


class Live:
    """A real Polaris², as the launcher starts it: it stops when its browser is gone."""

    def __init__(self, page: Any) -> None:
        self.st = SessionState()
        app = create_app(self.st, auto_shutdown=True)
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = int(s.getsockname()[1])
        self.thread = threading.Thread(
            target=lambda: app_mod.serve(app, host="127.0.0.1", port=port, log_level="error"),
            daemon=True,
        )
        self.thread.start()
        for _ in range(100):
            with socket.socket() as s:
                if s.connect_ex(("127.0.0.1", port)) == 0:
                    break
            time.sleep(0.05)
        self.at, self.page = f"http://127.0.0.1:{port}", page
        self.wrong: list[str] = []
        page.on("console", lambda m: m.type == "error" and self.wrong.append(m.text))
        page.on("pageerror", lambda e: self.wrong.append(str(e)))
        self.app = app

    def mark(self, cls: Classification) -> None:
        self.st.ai_config = replace(self.st.ai_config, classification=cls)

    def open(self, path: str) -> None:
        self.page.goto(self.at + path)
        self.page.wait_for_load_state("load")

    def until(self, ready: Callable[[], bool], seconds: float = 9) -> bool:
        end = time.time() + seconds
        while time.time() < end:
            if ready():
                return True
            self.page.wait_for_timeout(50)
        return ready()


@pytest.fixture
def live(browser: Any) -> Iterator[Live]:
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    context.add_init_script("try{sessionStorage.setItem('lodestar-tour-seen','1')}catch(e){}")
    page = context.new_page()
    page.set_default_timeout(8000)
    served = Live(page)
    yield served
    served.app.state.request_shutdown()
    context.close()


def _example(live: Live, path: str = "/onepager") -> None:
    live.open(path)
    live.page.locator("#lsMain [data-ls-example]").first.click()
    live.page.wait_for_selector("#lsMain svg[viewBox]")


def _back(live: Live) -> list[Any]:
    """Press Back as a person does; ``[address, the first bar, was the page kept alive, what the bar
    said in that first moment]`` once the page is there. Playwright's own ``go_back`` waits for a
    load that never comes."""
    with contextlib.suppress(Exception):
        live.page.evaluate("setTimeout(() => history.back(), 20)")
    ask = f"JSON.stringify([location.pathname, {BAR}, window.__left === 1, window.__first])"
    got: list[Any] = []

    def there() -> bool:
        nonlocal got
        try:
            session = live.page.context.new_cdp_session(live.page)
            answer = session.send("Runtime.evaluate", {"expression": ask, "returnByValue": True})
            got = json.loads(answer["result"]["value"])
        except Exception:
            return False
        return got[0] != "/settings" and got[1] == CUI_MARKING

    live.until(there, 6)
    return got


@pytest.mark.parametrize("where", ["/onepager", "/onepager-compare", "/help", "/mission"])
def test_back_never_shows_an_old_marking(live: Live, where: str) -> None:
    """Unclassified, then CUI in AI Settings, then Back: the browser brings the page back alive,
    as it was left, and ``no-store`` does not stop it. It must say CUI, on Marco's pages and on
    every other (the operator, 2027-01-01: the older pages had the same fault)."""
    live.mark(Classification.UNCLASSIFIED)
    live.open(where)
    assert live.page.evaluate(BAR) == UNCLASSIFIED_MARKING
    # the bar as the page comes back, after the page's own listeners and before a beat can help
    look = f"addEventListener('pageshow', () => {{ window.__first = {BAR} }})"
    live.page.evaluate(f"window.__left = 1; {look}")
    live.open("/settings")
    live.mark(Classification.CLASSIFIED)
    path, bar, kept_alive, first = _back(live)
    assert (path, kept_alive) == (where, True), "the browser no longer keeps the page alive"
    assert (first, bar) == (CUI_MARKING, CUI_MARKING)


@pytest.mark.parametrize("where", ["/onepager", "/help"])
def test_an_open_tab_follows_the_marking_both_ways(live: Live, where: str) -> None:
    live.open(where)
    for cls, want in (
        (Classification.UNCLASSIFIED, UNCLASSIFIED_MARKING),
        (Classification.CLASSIFIED, CUI_MARKING),
    ):
        live.mark(cls)
        assert live.until(lambda w=want: set(live.page.evaluate(BARS)) == {w}), want
        if where == "/onepager":  # what his next printed sheet says
            assert live.page.evaluate("LSStudio.state().marking.text") == want


def test_polaris_stays_on_while_marco_is_open_and_goes_with_him(live: Live) -> None:
    """The page before his arms the five-second fuse as it closes; his heartbeat puts it out."""
    live.open("/help")
    live.page.click('nav a[href="/onepager"]')
    live.page.wait_for_selector("#lsMain")
    live.page.wait_for_timeout(int((app_mod.CLOSE_GRACE + 3.5) * 1000))
    assert live.thread.is_alive()


def test_his_page_runs_clean_and_offers_nothing_that_is_not_his_to_do(live: Live) -> None:
    """No script or style is blocked, and the command box knows neither Quit nor the marking."""
    _example(live)
    assert live.page.title() == "Timeline — Marco in POLARIS²"
    live.page.keyboard.press("Control+k")
    offered = "LSStudio && document.getElementById('lsPaletteList').innerText"
    for asked, want in (("quit", ""), ("mark", ""), ("back to polaris", "Back to POLARIS²")):
        live.page.fill("#lsPaletteQ", asked)
        lines = str(live.page.evaluate(offered)).split("\n")
        found = [line for line in lines if asked.split()[0] in line.lower()]
        assert ("".join(found[:1]) == want) if want else not found, (asked, lines)
    live.page.fill("#lsPaletteQ", "back to polaris")
    live.page.keyboard.press("Enter")
    assert live.until(lambda: live.page.url == live.at + "/")
    assert live.wrong == []


@pytest.mark.parametrize("cls", list(Classification))
def test_every_printed_sheet_carries_the_marking_of_now(live: Live, cls: Classification) -> None:
    """LAW 1 on paper: a list of several slides, its marking changed after the page was opened."""
    other = next(c for c in Classification if c is not cls)
    live.mark(other)
    rows = [
        (f"Lane {n // 6}", n, f"Task number {n} of many", "1/5/2027", "9/25/2027", "")
        for n in range(1, 200)
    ]
    state = marco.desk_of(live.st)
    upload = state.begin_upload("/onepager/upload", "multipart/form-data", 1)
    upload.land({}, "long.xlsx", acts._workbook(tuple(rows)), wants_json=False)
    live.open("/onepager")
    assert live.until(lambda: bool(live.page.evaluate("!!LSStudio.state().pages")))
    slides = live.page.evaluate("LSStudio.state().pages.length")
    live.mark(cls)
    want = UNCLASSIFIED_MARKING if cls is Classification.UNCLASSIFIED else CUI_MARKING
    unwanted = CUI_MARKING if cls is Classification.UNCLASSIFIED else UNCLASSIFIED_MARKING
    assert live.until(lambda: live.page.evaluate("LSStudio.state().marking.text") == want)
    sheets = _Paper(live.page.pdf(prefer_css_page_size=True)).sheets
    assert len(sheets) == slides >= 2
    for number, sheet in enumerate(sheets, 1):
        lines = sorted(sheet.lines.items())
        said = _norm("".join(text for _y, (text, _ink) in lines))
        assert said.count(_norm(want)) == 2, (number, said[:200])
        assert _norm(unwanted) not in said, number


#: The first item picked as FROM in the links pane, and the height of its tag in screen pixels.
_TAG_PX = """() => {
  const from = document.getElementById('lsFrom');
  from.value = Array.from(from.options).find(o => o.value).value;
  from.dispatchEvent(new Event('change', { bubbles: true }));
  const tag = document.querySelector('#lsMain .lss-ring-tag.is-from');
  return tag && parseFloat(getComputedStyle(tag).fontSize) * tag.ownerSVGElement.getScreenCTM().a;
}"""


@pytest.mark.parametrize("path", ["/onepager", "/onepager-compare"])
def test_the_tag_of_a_picked_item_is_at_least_8_px(live: Live, path: str) -> None:
    """Review UILD-6: the FROM / TO tag is on the page alone, never on the slide or in an export,
    so DESIGN-SYSTEM §1's floor binds it ("8px mono labels, never smaller") at 1440 px."""
    _example(live, path)
    live.page.wait_for_selector("#lsFrom", state="attached")
    assert live.page.evaluate(_TAG_PX) >= 8.0
    live.page.add_style_tag(content=".lss-ring-tag{font-size:5.5px!important}")
    assert live.page.evaluate(_TAG_PX) < 8.0  # its size until Marco 3.1.3: the check can fail
