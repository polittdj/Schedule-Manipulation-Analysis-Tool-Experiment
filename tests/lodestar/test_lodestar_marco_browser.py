"""Marco the robot on the launch page, in a real browser (ADR-0597; the operator, 2026-12-28:
"animate it first pointing at the clipboard and then at the viewer when they log in").

What he points AT is measured, never read off a class name: the tip of the drawn finger, in the
page's own pixels, against the clipboard's drawn edge — and, for the last pose, which of his two
hands is on the page. The clock is the animation's own (each is paused and set to a time), so no
test waits, and none depends on how fast the machine paints."""

from __future__ import annotations

import datetime as dt
import socketserver
import threading
from collections.abc import Iterator
from typing import Any

import pytest

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.web.lodestar_shell import stopped_page
from web.browser_chrome import chrome_kwargs

#: WCAG 2.2.2: motion that starts by itself and lasts longer than this needs a way to pause it.
LIMIT_MS = 5000


@pytest.fixture(scope="module")
def base() -> Iterator[str]:
    srv = LodestarServer(0, LodestarState(), dt.date(2026, 9, 1))
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{srv.server_port}"
    socketserver.BaseServer.shutdown(srv)
    srv.server_close()
    thread.join(timeout=10)


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


#: At time ``t`` of the animation: the finger's tip and its knuckle, the clipboard's box, whether
#: each hand shows, the wink. The finger is the hand's first shape; its tip is at x 70 of its frame.
_AT = """(t) => {
  const m = document.getElementById('lsMarco');
  const run = document.getAnimations().filter(a => m.contains(a.effect.target));
  if (t !== null) run.forEach(a => { a.pause(); a.currentTime = t; });
  const at = (sel, x, y) => { const g = m.querySelector(sel), p = g.ownerSVGElement.createSVGPoint();
    p.x = x; p.y = y; const q = p.matrixTransform(g.getScreenCTM()); return [q.x, q.y]; };
  const box = (el) => { const r = el.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
  // how much of a part shows: nothing at all where any rule hides its shapes
  const op = (sel) => { const g = m.querySelector(sel);
    const seen = [...g.querySelectorAll('path,circle,rect')].every(
      e => e.checkVisibility({visibilityProperty: true}));
    return (g.children.length === 0 || seen) ? +getComputedStyle(g).opacity : 0; };
  return { tip: at('.mk-hand', 70, -18), knuckle: at('.mk-hand', 0, -18),
    board: box(m.querySelector('.mk-board rect')), side: op('.mk-upper'), front: op('.mk-front'),
    lid: op('.mk-lid'), running: run.length,
    ends: Math.max(0, ...run.map(a => a.effect.getComputedTiming().endTime)),
    loops: run.filter(a => a.effect.getComputedTiming().iterations !== 1).length };
}"""


def _page(browser: Any, base: str, **kw: Any) -> Any:
    ctx = browser.new_context(viewport={"width": 1366, "height": 768}, **kw)
    page = ctx.new_page()
    page.goto(base + "/launch")
    page.wait_for_selector("#lsMarco .mk-front", state="attached")
    return page


def _points_at_the_board(got: dict[str, Any]) -> bool:
    """The finger reaches the clipboard's right edge, at the board's height, and points into it."""
    (x, y), (kx, _ky), (left, top, right, bottom) = got["tip"], got["knuckle"], got["board"]
    reach = 0.06 * (right - left)  # "at" the board: on it, or within a hair of its edge
    return bool(kx > x and left < x <= right + reach and top < y < bottom)


def test_he_points_at_the_clipboard_first_and_then_at_the_reader(browser: Any, base: str) -> None:
    page = _page(browser, base)
    seen = {t: page.evaluate(_AT, t) for t in (0, 1300, 1600, 2300, 3300, 4700)}
    # he starts as the operator's picture has him: the arm out to the side, not at the board
    assert not _points_at_the_board(seen[0]) and seen[0]["side"] == 1
    for t in (1300, 1600, 2300):
        assert _points_at_the_board(seen[t]), (t, seen[t])
        assert seen[t]["side"] == 1 and seen[t]["front"] == 0, (t, seen[t])
    for t in (3300, 4700):  # and then the hand that points out of the page, alone
        assert seen[t]["front"] == 1 and seen[t]["side"] == 0, (t, seen[t])
    page.context.close()


def test_he_winks_while_he_points_at_the_reader(browser: Any, base: str) -> None:
    page = _page(browser, base)
    winks = [t for t in range(0, 4800, 100) if page.evaluate(_AT, t)["lid"] == 1]
    assert winks and all(page.evaluate(_AT, t)["front"] == 1 for t in winks), winks
    page.context.close()


def test_he_plays_once_in_under_five_seconds(browser: Any, base: str) -> None:
    page = _page(browser, base)
    got = page.evaluate(_AT, None)
    assert got["running"] >= 10 and got["loops"] == 0, got
    assert 0 < got["ends"] < LIMIT_MS, got
    page.context.close()


def test_mutation_a_shorter_arm_does_not_reach_the_board(browser: Any, base: str) -> None:
    """MUTATION: the clipboard left where it hangs (his arm is too short for it: he brings it
    over) — the same measure says that he points at nothing."""
    page = _page(browser, base)
    page.add_style_tag(content=".ls-marco.is-on .mk .mk-board{animation-name:none}")
    assert not _points_at_the_board(page.evaluate(_AT, 1600))
    page.context.close()


def test_reduced_motion_shows_the_last_pose_and_nothing_to_play(browser: Any, base: str) -> None:
    page = _page(browser, base, reduced_motion="reduce")
    got = page.evaluate(_AT, None)
    assert got["running"] == 0 and got["front"] == 1 and got["side"] == 0 and got["lid"] == 0, got
    button = page.locator("#lsMarco")
    assert button.is_disabled() and button.get_attribute("title") is None
    assert "Press" not in (button.get_attribute("aria-label") or "")  # no promise it cannot keep
    page.context.close()


def test_a_press_plays_him_again(browser: Any, base: str) -> None:
    page = _page(browser, base)
    page.evaluate(
        "() => document.getAnimations().forEach(a => {"
        " if (document.getElementById('lsMarco').contains(a.effect.target)) a.finish(); })"
    )
    assert page.evaluate(_AT, None)["front"] == 1
    # read with no seeking: a finished animation still fills, so seeking would rewind it by itself
    playing = """() => document.getAnimations().filter(a => a.playState === 'running' && a.currentTime < 4000
      && document.getElementById('lsMarco').contains(a.effect.target)).length"""
    assert page.evaluate(playing) == 0
    page.click("#lsMarco")
    assert page.evaluate(playing) >= 10
    assert page.evaluate(_AT, 1600)["side"] == 1  # the arm is back, and at the board
    page.context.close()


@pytest.mark.parametrize("size", [(1366, 768), (1440, 900), (1280, 640), (390, 780)])
def test_he_is_whole_and_covers_nothing(browser: Any, base: str, size: tuple[int, int]) -> None:
    """At a laptop's sizes and a phone's: all of him inside the page's scrolling part, wide and tall
    enough to see, over no marking bar, no text and no control."""
    page = _page(browser, base)
    page.set_viewport_size({"width": size[0], "height": size[1]})
    got = page.evaluate(
        """() => { const r = (e) => e.getBoundingClientRect(), m = r(document.querySelector('#lsMarco svg'));
          const main = document.querySelector('.ls-launch-main');
          const hit = (b) => b.width && b.left < m.right - 1 && b.right > m.left + 1
            && b.top < m.bottom - 1 && b.bottom > m.top + 1;
          const others = [...document.querySelectorAll('.cui-banner, .ls-launch-top *, .ls-launch-left *, .ls-launch-card .ls-tel-k')];
          return { h: m.height, left: m.left, right: m.right, top: m.top - r(main).top + main.scrollTop,
            over: others.filter(e => e.checkVisibility() && hit(r(e))).map(e => e.className && e.className.toString()),
            wide: document.documentElement.scrollWidth, vw: innerWidth }; }"""
    )
    page.context.close()
    assert got["h"] >= 165 and got["left"] >= 0 and got["right"] <= got["vw"] and got["top"] >= 0, (
        got
    )
    assert got["over"] == [] and got["wide"] <= got["vw"] + 1, got


@pytest.mark.parametrize("size", [(1366, 768), (390, 780)])
def test_the_open_handling_notice_is_never_under_him(
    browser: Any, base: str, size: tuple[int, int]
) -> None:
    """The CUI / export-control notice opens over the page: every point of it that is on the
    screen is the notice's own (on a phone it opens right where he stands)."""
    page = _page(browser, base)
    page.set_viewport_size({"width": size[0], "height": size[1]})
    page.click(".ls-launch-drawer summary")
    under = page.evaluate(
        """() => { const d = document.querySelector('.ls-launch-drawer .compliance-body').getBoundingClientRect();
          let n = 0, bad = 0;
          for (let x = d.left + 4; x < Math.min(d.right, innerWidth); x += 10)
            for (let y = d.top + 4; y < Math.min(d.bottom, innerHeight - 30); y += 10) {
              n += 1; const e = document.elementFromPoint(x, y);
              if (e && e.closest('#lsMarco')) bad += 1; }
          return [n, bad]; }"""
    )
    page.context.close()
    assert under[0] > 100 and under[1] == 0, under


@pytest.mark.parametrize("hidden", [".mk-side", ".mk-front"])
def test_mutation_an_invisible_hand_points_at_nobody(browser: Any, base: str, hidden: str) -> None:
    """MUTATION (the reviewer's): a hand hidden by a rule of its own is not seen as shown."""
    page = _page(browser, base)
    page.add_style_tag(content=hidden + "{visibility:hidden}")
    at, part = (1600, "side") if hidden == ".mk-side" else (4700, "front")
    assert page.evaluate(_AT, at)[part] == 0
    page.context.close()


def test_he_is_on_no_paper_not_even_the_last_pages(browser: Any) -> None:
    """The page after Quit shows his head in one colour on the screen, and not in print."""
    ctx = browser.new_context()
    page = ctx.new_page()
    page.set_content(stopped_page())
    head = page.locator(".ls-stop-brand svg")
    assert head.is_visible()
    page.emulate_media(media="print")
    assert not head.is_visible() and page.locator(".cui-banner").first.is_visible()
    ctx.close()
