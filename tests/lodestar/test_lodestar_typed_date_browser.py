"""A data date TYPED into the date box commits the date typed — once (the operator's request of
2026-12-18, item 6: "fix the program so that you can type a Data Date in manually and it shows
correctly"; ADR-0571's DISCLOSED LIMIT 8, DELIVERY-PROBE's item 1).

On 4dc85376 ``#lsToday`` submitted on every ``change``; Chromium fires ``change`` whenever the
box's segments hold a complete date, mid-typing too, and each answer rebuilt the box with the caret
back on the month — so typing 0 3 1 4 2 0 2 5 from 12/18/2026 posted SIX dates and committed
2026-05-18 (measured: probe2, 150 ms a key). The fix: while the analyst types (a key pressed since
the box took focus), ``change`` sends nothing; the date commits on Enter (the form's submit) or
when focus leaves the box with a date other than the one in force; a pick from the calendar (a
``change`` with no key pressed) still commits at once; and a page answer that lands WHILE the
analyst types does not rebuild the box under the caret.

THE ORACLE is the server's own state (``LodestarState.onepager_today``) and the requests the
browser sent, counted on the wire — never the script's word. The dates are typed here by hand.
``test_mutation_*`` serves the old ``change`` rule (in memory, never on disk) and asserts the same
check goes red by name.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import json
import socketserver
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import pytest
from lodestar_probe import ROWS, upload

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from web.browser_chrome import chrome_kwargs

TODAY = dt.date(2026, 12, 18)
TYPED, WANT = "03142025", dt.date(2025, 3, 14)
#: the studio's ``change`` rule as it was on 4dc85376 (new text -> old text)
NEW_CHANGE = (
    'if (t.id === "lsToday" && t.form && t.value) '
    "{ if (!todayKeyed) t.form.requestSubmit(); return; }"
)
OLD_CHANGE = 'if (t.id === "lsToday" && t.form && t.value) { t.form.requestSubmit(); return; }'
#: the swap's hold while the analyst types (removed by the mutation below)
HOLD = 'if (inside && active.id === "lsToday" && todayKeyed) { deferred[id] = html; return; }'


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


class _Studio:
    def __init__(self, state: LodestarState, page: Any, posts: list[dict[str, Any]]) -> None:
        self.state, self.page, self.posts = state, page, posts

    def today_posts(self) -> list[str]:
        return [p.get("today", "") for p in self.posts if p["_path"] == "/api/today"]

    def settle(self) -> None:
        self.page.wait_for_function(
            "() => !LSStudio.view.busy && LSStudio.view.pendingToday === null", timeout=10_000
        )
        self.page.wait_for_timeout(300)

    def leave(self) -> int:
        """Tab until the keyboard leaves the date box (this Chromium's Tab first steps from the
        year segment onto the box's own calendar button) — how many presses it took (<= 5)."""
        for n in range(1, 6):
            self.page.keyboard.press("Tab")
            self.page.wait_for_timeout(100)
            if self.page.evaluate("() => document.activeElement.id") != "lsToday":
                return n
        raise AssertionError("five Tabs did not leave the date box")

    def click_month(self) -> None:
        box = self.page.locator("#lsToday").bounding_box()
        assert box is not None
        self.page.mouse.click(box["x"] + 12, box["y"] + box["height"] / 2)  # the month segment

    def type_keys(self, keys: str) -> None:
        """One key at a time, each given time to send whatever the page sends (150 ms, then the
        network's idle) — the pace that showed the defect."""
        for k in keys:
            self.page.keyboard.press(k)
            self.page.wait_for_timeout(150)
            # a page still busy after 3 s is read as it stands
            with contextlib.suppress(Exception):
                self.page.wait_for_load_state("networkidle", timeout=3000)


@contextmanager
def _studio(
    browser: Any,
    *,
    old: bool = False,
    scripting: bool = True,
    patch: tuple[str, str] | None = None,
) -> Iterator[_Studio]:
    """A fresh server whose Timeline holds the four-row list, and a page on it (nothing typed:
    the data date in force is the clock, 2026-12-18). ``old`` serves the old ``change`` rule;
    ``patch`` (text -> text) any other change to the served studio script, in memory."""
    state = LodestarState()
    srv = LodestarServer(0, state, TODAY)
    if old:
        patch = (NEW_CHANGE, OLD_CHANGE)
    if patch is not None:
        data, ct = srv.assets["lodestar_studio.js"]
        assert patch[0].encode() in data, "the mutation's anchor moved in lodestar_studio.js"
        srv.assets["lodestar_studio.js"] = (data.replace(patch[0].encode(), patch[1].encode()), ct)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    port = int(srv.server_port)
    got = upload(port, "/onepager/upload", ROWS, "Program list.xlsx")
    assert got.status == 303, got.status
    assert state.onepager_today is None
    ctx = browser.new_context(
        viewport={"width": 1440, "height": 900},
        reduced_motion="reduce",
        java_script_enabled=scripting,
    )
    ctx.add_init_script("try { sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}")
    page = ctx.new_page()
    posts: list[dict[str, Any]] = []
    errors: list[str] = []

    def seen(req: Any) -> None:
        if req.method == "POST" and "/api/" in req.url:
            body = json.loads(req.post_data or "{}")
            posts.append({"_path": "/api/" + req.url.split("/api/", 1)[1], **body})

    page.on("request", seen)
    page.on("pageerror", lambda e: errors.append(str(e)))
    try:
        page.goto(f"http://127.0.0.1:{port}/onepager")
        if scripting:
            page.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
            assert page.input_value("#lsToday") == TODAY.isoformat()
        yield _Studio(state, page, posts)
        assert errors == [], errors
    finally:
        ctx.close()
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def _typed_then(s: _Studio, key: str) -> None:
    """THE check: 0 3 1 4 2 0 2 5 typed into the month segment, then ``key`` (Tab out of the box,
    or Enter) —
    the server holds 2025-03-14, the box shows it, and exactly ONE date was sent: that one."""
    s.click_month()
    s.type_keys(TYPED)
    if key == "Tab":
        s.leave()
    else:
        s.page.keyboard.press(key)
    s.settle()
    sent = s.today_posts()
    assert sent == [WANT.isoformat()], (
        f"sent {len(sent)} date(s) {sent}, committed {s.state.onepager_today}"
    )
    assert s.state.onepager_today == WANT
    assert s.page.input_value("#lsToday") == WANT.isoformat()
    assert s.page.evaluate("() => LSStudio.state().dataDate") == WANT.isoformat()


@pytest.mark.parametrize("key", ["Tab", "Enter"])
def test_a_date_typed_key_by_key_commits_once_on_leaving_or_enter(browser: Any, key: str) -> None:
    with _studio(browser) as s:
        _typed_then(s, key)


def test_a_calendar_pick_commits_at_once(browser: Any) -> None:
    """A value set at once with no key pressed (the calendar's pick: one ``change``) commits at
    once — one request — without leaving the box."""
    with _studio(browser) as s:
        s.page.evaluate(
            "() => { const b = document.getElementById('lsToday'); b.focus();"
            " b.value = '2025-06-01'; b.dispatchEvent(new Event('change', {bubbles: true})); }"
        )
        s.settle()
        assert s.today_posts() == ["2025-06-01"]
        assert s.state.onepager_today == dt.date(2025, 6, 1)


def test_leaving_the_box_with_the_date_in_force_sends_nothing(browser: Any) -> None:
    """Keys that leave the date as it was (an arrow up then down) and Tab: nothing is sent."""
    with _studio(browser) as s:
        s.click_month()
        s.type_keys("")
        s.page.keyboard.press("ArrowUp")
        s.page.keyboard.press("ArrowDown")
        s.leave()
        s.settle()
        assert s.today_posts() == [] and s.state.onepager_today is None


def _answer_mid_typing(s: _Studio) -> None:
    """Two digits typed; a page answer lands (the title set: the studio swaps the regions); the
    rest typed, then out of the box — THE check: the date typed is the date sent, once."""
    s.click_month()
    s.type_keys(TYPED[:2])
    s.page.evaluate("() => LSStudio.act('title', {title: 'Typed date', page: 'timeline'})")
    s.settle()
    assert s.state.onepager_title == "Typed date"  # the answer landed and swapped the regions
    assert s.page.evaluate("() => document.activeElement && document.activeElement.id") == "lsToday"
    s.type_keys(TYPED[2:])
    s.leave()
    s.settle()
    assert s.today_posts() == [WANT.isoformat()], f"sent {s.today_posts()}"
    assert s.state.onepager_today == WANT
    assert s.page.input_value("#lsToday") == WANT.isoformat()  # the held swap landed after
    assert s.page.input_value("#lsTitle") == "Typed date"


def test_an_answer_landing_mid_typing_does_not_rebuild_the_box_under_the_caret(
    browser: Any,
) -> None:
    """Two digits typed; then a page answer arrives (the title is set — the studio swaps the page's
    regions); then the rest typed and Tab: the date typed is the date committed, once, and the
    held answer's regions land once the keyboard has left the box."""
    with _studio(browser) as s:
        _answer_mid_typing(s)


def test_mutation_no_hold_while_typing_is_named(browser: Any) -> None:
    """MUTATION: the swap no longer held while the analyst types (served in memory) — the box is
    rebuilt under the caret and the same check names the wrong date sent."""
    with (
        _studio(browser, patch=(HOLD, "")) as s,
        pytest.raises(AssertionError, match=r"sent \['(?!2025-03-14')"),
    ):
        _answer_mid_typing(s)


def test_with_scripting_off_the_typed_date_posts_with_apply(browser: Any) -> None:
    """The no-script path: the box and its Apply button post the form as they are."""
    with _studio(browser, scripting=False) as s:
        s.page.fill("#lsToday", "2025-03-14")
        s.page.click("#lsScrub button[value=apply]")
        s.page.wait_for_load_state("load")
        assert s.state.onepager_today == WANT
        assert s.page.input_value("#lsToday") == WANT.isoformat()


@pytest.mark.parametrize("key", ["Tab", "Enter"])
def test_mutation_the_old_change_rule_is_named(browser: Any, key: str) -> None:
    """MUTATION: ``change`` submitting at once again (served in memory) — the same check names
    the six dates sent and the wrong one committed."""
    with _studio(browser, old=True) as s, pytest.raises(AssertionError, match=r"sent [2-9] date"):
        _typed_then(s, key)


# ── a partly typed year (verifier F1 on cb740af3; lead ruling: IN build 1) ────────────────────
#
# ``0 3 1 4 2`` then Tab leaves the year segment at 0002: Chromium's box holds 0002-03-14 and the
# studio commits it — measured on cb740af3: one request, 0002-03-14 COMMITTED, no word said (the
# slide's years stay 2027, so the red line is simply off the slide). ``0 3 1 4 2 0 2`` committed
# 0202-03-14. A TYPED data date whose year is before 1000 is now refused by name at the server
# (every door: the studio's JSON, the no-script form): the data date stays what it was, the box
# shows it again, and the words say why. The words are typed here by hand.


def _short_year(iso: str) -> str:
    return (
        f"Data date not applied — {iso} has a year before 1000: type the year with four digits "
        "(1000 or later)."
    )


@pytest.mark.parametrize(
    ("keys", "held"), [("03142", "0002-03-14"), ("0314202", "0202-03-14")], ids=["2", "202"]
)
def test_a_partly_typed_year_is_refused_by_name_and_the_box_shows_the_date_in_force(
    browser: Any, keys: str, held: str
) -> None:
    with _studio(browser) as s:
        s.click_month()
        s.type_keys(keys)
        s.leave()
        s.settle()
        assert s.today_posts() == [held], f"sent {s.today_posts()}"  # ONE request: that date
        assert s.state.onepager_today is None, f"committed {s.state.onepager_today}"
        assert s.page.input_value("#lsToday") == TODAY.isoformat()
        assert s.page.evaluate("() => LSStudio.state().dataDate") == TODAY.isoformat()
        assert _short_year(held) in s.page.inner_text("#lsToasts")


def test_with_scripting_off_a_year_before_1000_is_refused_on_the_page(browser: Any) -> None:
    """The no-script path: the box and its Apply button post 0002-03-14 — refused by name on the
    page that answers, the data date in force kept."""
    with _studio(browser, scripting=False) as s:
        s.page.fill("#lsToday", "0002-03-14")
        s.page.click("#lsScrub button[value=apply]")
        s.page.wait_for_load_state("load")
        assert s.state.onepager_today is None
        assert _short_year("0002-03-14") in s.page.inner_text("body")
        assert s.page.input_value("#lsToday") == TODAY.isoformat()
