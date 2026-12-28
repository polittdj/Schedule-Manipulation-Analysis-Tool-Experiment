"""Marco the robot on the launch page, in a real browser (ADR-0597; the operator, 2026-12-28:
"animate it first pointing at the clipboard and then at the viewer when they log in", then "Use
robot B", with the size and the movement of its preview, and "a small Pause button that stops all
of his movement").

What he points AT is measured, never read off a class name: the tip of the drawn finger, in the
page's own pixels, against the clipboard's drawn edge — and which of his three arms is on the page.
What he COVERS is measured in pixels too: the marking bars and the opened handling notice are
photographed with him and without him, and must be the same picture. The clock is the animation's
own (each is paused and set to a time), so no test depends on how fast the machine paints; the two
Pause tests alone let the real clock run, for half a second."""

from __future__ import annotations

import contextlib
import datetime as dt
import io
import itertools
import re
import socketserver
import threading
import zipfile
import zlib
from collections.abc import Iterator
from typing import Any

import pytest
from png_pixels import Png

from lodestar.lodestar_probe import PRIOR_ROWS, ROWS, request, upload
from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.web import lodestar_launch, lodestar_marco, lodestar_shell
from schedule_forensics.web.lodestar_shell import stopped_page
from web.browser_chrome import chrome_kwargs

TODAY = dt.date(2026, 9, 1)
VIEWS = ("dark", "bright", "contrast", "console")
#: His story, in milliseconds; the last flag on his plan is planted by a clock 0.68 s behind it.
STORY_MS, LAST_FLAG_MS = 9000, 680
#: His width on the preview the operator approved, in a window of 1,280 px.
APPROVED_PX = 495


def _serve() -> tuple[LodestarServer, threading.Thread]:
    srv = LodestarServer(0, LodestarState(), TODAY)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    return srv, thread


def _stop(srv: LodestarServer, thread: threading.Thread) -> None:
    socketserver.BaseServer.shutdown(srv)
    srv.server_close()
    thread.join(timeout=10)


@pytest.fixture(scope="module")
def base() -> Iterator[str]:
    srv, thread = _serve()
    yield f"http://127.0.0.1:{srv.server_port}"
    _stop(srv, thread)


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


#: At time ``t`` of the animation (``null``: as it is): the pointing finger's tip and its knuckle,
#: the clipboard's box, how much of each arm shows, and what runs. The finger lies along y -15.5 of
#: the hand's own frame, from x 22 to its tip at x 92.
_AT = """(t) => {
  const m = document.getElementById('lsMarco');
  const run = document.getAnimations().filter(a => m.contains(a.effect.target));
  if (t !== null) run.forEach(a => { a.pause(); a.currentTime = t; });
  const at = (sel, x, y) => { const g = m.querySelector(sel), p = g.ownerSVGElement.createSVGPoint();
    p.x = x; p.y = y; const q = p.matrixTransform(g.getScreenCTM()); return [q.x, q.y]; };
  const box = (el) => { const r = el.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
  // how much of a part shows: nothing at all where any rule hides its shapes
  const op = (sel) => { const g = m.querySelector(sel);
    const seen = [...g.querySelectorAll('path,circle,rect,ellipse')].every(
      e => e.checkVisibility({visibilityProperty: true}));
    return seen ? +getComputedStyle(g).opacity : 0; };
  const timing = run.map(a => a.effect.getComputedTiming());
  return { tip: at('.a-hand', 92, -15.5), knuckle: at('.a-hand', 22, -15.5),
    board: box(m.querySelector('.m-clip rect')),
    plan: op('.m-poseA'), you: op('.m-poseB'), aside: op('.m-poseC'), body: op('.m-hop'),
    animations: run.length, running: run.filter(a => a.playState === 'running').length,
    ends: Math.max(0, ...timing.filter(c => c.iterations === 1).map(c => c.endTime)),
    endless: run.filter(a => a.effect.getComputedTiming().iterations === Infinity)
      .map(a => a.animationName).sort() };
}"""
#: Every moving part's place, as one string: two of them differ where anything moved between.
_POSE = """() => [...document.querySelectorAll('#lsMarco svg g, #lsMarco svg path, #lsMarco svg ellipse')]
  .map(e => { const c = getComputedStyle(e), m = new DOMMatrix(c.transform), n = (v) => +(+v).toFixed(3) + 0;
    return +c.opacity === 0 ? 'gone' : [m.a, m.b, m.c, m.d, m.e, m.f, c.opacity, parseFloat(c.strokeDashoffset)].map(n).join();
  }).join('|')"""


def _page(
    browser: Any,
    base: str,
    *,
    view: str = "bright",
    size: tuple[int, int] = (1366, 768),
    path: str = "/launch",
    **kw: Any,
) -> Any:
    ctx = browser.new_context(viewport={"width": size[0], "height": size[1]}, **kw)
    ctx.add_init_script(
        f"try {{ localStorage.setItem('lodestar-view', '{view}'); }} catch (e) {{}}"
    )
    page = ctx.new_page()
    page.goto(base + path)
    if path == "/launch":
        page.wait_for_selector("#lsMarco .m-poseC", state="attached")
    return page


def _points_at_the_board(got: dict[str, Any]) -> bool:
    """The finger's tip is on the clipboard, and the finger points into it from the right."""
    (x, y), (kx, _ky), (left, top, right, bottom) = got["tip"], got["knuckle"], got["board"]
    return bool(got["plan"] == 1 and kx > x and left < x < right and top < y < bottom)


# ── the story ─────────────────────────────────────────────────────────────────────────────────


def test_he_points_at_the_clipboard_first_then_at_the_reader_and_ends_in_the_pictures_pose(
    browser: Any, base: str
) -> None:
    page = _page(browser, base)
    for t in (1300, 1800, 2400, 3300):  # the taps
        got = page.evaluate(_AT, t)
        assert _points_at_the_board(got), (t, got)
        assert got["you"] == 0 and got["aside"] == 0, (t, got)
    for t in (4000, 5400, 6700):  # the hand that points out of the page, alone
        got = page.evaluate(_AT, t)
        assert got["you"] == 1 and got["plan"] == 0 and got["aside"] == 0, (t, got)
    for t in (7300, 9000, 20000):  # the operator's picture: the arm out to the side
        got = page.evaluate(_AT, t)
        assert got["aside"] == 1 and got["plan"] == 0 and got["you"] == 0, (t, got)
        assert got["body"] == 1
    page.context.close()


def test_he_hops_in_and_taps_while_the_route_draws_itself(browser: Any, base: str) -> None:
    """The preview's own movement: he comes up from below, leaves the ground and lands; his finger
    goes down on the plan twice; the route is not there at first and whole at the end of the taps."""
    page = _page(browser, base)
    feet = "() => document.querySelector('#lsMarco .m-legs').getBoundingClientRect().bottom"
    drawn = (
        "() => parseFloat(getComputedStyle(document.querySelector('.m-route')).strokeDashoffset)"
    )

    def at(t: int, what: str) -> float:
        page.evaluate(_AT, t)
        return float(page.evaluate(what))

    stands = at(12000, feet)
    assert at(0, feet) > stands + 20 and page.evaluate(_AT, 0)["body"] == 0
    assert at(450, feet) < stands - 15 and page.evaluate(_AT, 450)["body"] == 1
    assert abs(at(950, feet) - stands) < 2
    heights = [page.evaluate(_AT, t)["tip"][1] for t in (1350, 1575, 1800, 2025, 2250)]
    ups = [b - a for a, b in itertools.pairwise(heights)]
    assert all(abs(u) > 3 for u in ups) and all(a * b < 0 for a, b in itertools.pairwise(ups)), (
        heights
    )
    assert at(1200, drawn) == 100 and 0 < at(2200, drawn) < 100 and at(3100, drawn) == 0
    page.context.close()


def test_mutation_a_clipboard_left_where_it_hangs_is_not_pointed_at(
    browser: Any, base: str
) -> None:
    """MUTATION: he brings the clipboard over to his finger. Held still, further from him, it is
    out of the finger's reach — and the same measure says that he points at nothing."""
    page = _page(browser, base)
    page.add_style_tag(
        content=".js .is-on .m-clip{animation:none!important;transform:translateX(-60px)}"
    )
    assert not _points_at_the_board(page.evaluate(_AT, 1800))
    page.context.close()


@pytest.mark.parametrize(
    ("hidden", "at", "part"), [("A", 1800, "plan"), ("B", 5400, "you"), ("C", 9000, "aside")]
)
def test_mutation_an_invisible_hand_points_at_nobody(
    browser: Any, base: str, hidden: str, at: int, part: str
) -> None:
    """MUTATION (a reviewer's): a hand hidden by a rule of its own is not seen as shown."""
    page = _page(browser, base)
    assert page.evaluate(_AT, at)[part] == 1
    page.add_style_tag(content=f".m-pose{hidden}{{visibility:hidden}}")
    assert page.evaluate(_AT, at)[part] == 0
    page.context.close()


def test_his_story_is_nine_seconds_once_and_then_he_breathes_and_blinks(
    browser: Any, base: str
) -> None:
    page = _page(browser, base)
    got = page.evaluate(_AT, None)
    assert got["ends"] == STORY_MS + LAST_FLAG_MS, got
    # what goes on after it, and nothing else: he breathes, blinks (two eyes), and his antennae
    # and his needle move
    assert got["endless"] == ["mAnt", "mAnt", "mBlink", "mBlink", "mBob", "mNeedle"], got
    after = STORY_MS + LAST_FLAG_MS + 100
    poses = set()
    shut = 0
    for t in range(after, after + 4800, 150):  # a breath is 3.2 s, a blink comes every 4.7 s
        page.evaluate(_AT, t)
        poses.add(page.evaluate(_POSE))
        shut += page.evaluate(
            "() => new DOMMatrix(getComputedStyle(document.querySelector('.m-eye')).transform).d < .5"
        )
    assert len(poses) == 32 and shut >= 1, (len(poses), shut)
    page.context.close()


def test_a_press_plays_him_again(browser: Any, base: str) -> None:
    page = _page(browser, base)
    page.evaluate(_AT, 12000)
    assert page.evaluate(_AT, None)["aside"] == 1
    page.evaluate(
        "() => document.getAnimations().forEach(a => { if (a.effect.getComputedTiming()"
        ".iterations === 1) a.finish(); else a.play(); })"
    )
    # read with no seeking: a finished animation still fills, so seeking would rewind it by itself
    playing = """() => document.getAnimations().filter(a => a.playState === 'running' && a.currentTime < 4000
      && a.effect.getComputedTiming().iterations === 1
      && document.getElementById('lsMarco').contains(a.effect.target)).length"""
    assert page.evaluate(playing) == 0
    page.click("#lsMarco")
    assert page.evaluate(playing) >= 14
    assert _points_at_the_board(page.evaluate(_AT, 1800))
    page.context.close()


# ── Pause ─────────────────────────────────────────────────────────────────────────────────────


def _moves(page: Any) -> bool:
    """Whether anything of him moves while the real clock runs for half a second. The browser takes
    up a pause at its next frame (measured: the one move after the press, 12 of 12): waited for."""
    page.evaluate("() => Promise.all(document.getAnimations().map(a => a.ready)).then(() => 1)")
    before = page.evaluate(_POSE)
    page.wait_for_timeout(500)
    return bool(page.evaluate(_POSE) != before)


@pytest.mark.parametrize("t", [1500, 5000, 12000])
def test_pause_stops_all_of_him_and_play_goes_on(browser: Any, base: str, t: int) -> None:
    """In the middle of his story, and after it: Pause stops every part where it is, and Play goes
    on from there. The button is small, is under him, and says what it will do."""
    page = _page(browser, base)
    page.evaluate(
        "(t) => document.getAnimations().forEach(a => { a.currentTime = t; })", t
    )  # running, never paused by the test: Pause is what stops it
    button = page.locator("#lsMarcoPause")
    assert button.inner_text().strip() == "Pause" and _moves(page)
    box = button.bounding_box()
    assert box and box["height"] <= 26 and box["width"] <= 80, box
    button.click()
    assert button.inner_text().strip() == "Play"
    got = page.evaluate(_AT, None)
    assert got["running"] == 0 and got["animations"] >= 6, got
    assert not _moves(page)
    assert got["body"] == 1 and got["plan"] + got["you"] + got["aside"] == 1, got  # a whole Marco
    button.click()
    assert button.inner_text().strip() == "Pause"
    assert page.evaluate(_AT, None)["running"] >= 6 and _moves(page)
    page.context.close()


def test_mutation_a_pause_that_forgets_his_breath_is_named(browser: Any, base: str) -> None:
    """MUTATION: the style sheet's rule left off his body — the same probe sees him move."""
    page = _page(browser, base)
    page.evaluate("() => document.getAnimations().forEach(a => { a.currentTime = 12000; })")
    page.add_style_tag(
        content=".is-paused .marco .m-bob.m-bob{animation-play-state:running!important}"
    )
    page.click("#lsMarcoPause")
    assert page.evaluate(_AT, None)["running"] == 1 and _moves(page)
    page.context.close()


def test_a_press_on_a_paused_marco_plays_him_and_the_button_says_pause(
    browser: Any, base: str
) -> None:
    page = _page(browser, base)
    page.click("#lsMarcoPause")
    page.click("#lsMarco")
    assert page.locator("#lsMarcoPause").inner_text().strip() == "Pause"
    assert page.evaluate(_AT, None)["running"] >= 14
    page.context.close()


def test_pause_works_from_the_keyboard(browser: Any, base: str) -> None:
    page = _page(browser, base)
    page.focus("#lsMarco")
    page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement.id") == "lsMarcoPause"  # right after him
    page.keyboard.press("Space")
    assert page.evaluate(_AT, None)["running"] == 0
    page.context.close()


# ── where nothing may move ────────────────────────────────────────────────────────────────────


def _apart(one: bytes, other: bytes) -> float:
    """How far apart two photographs of one size are: the mean of their pixels' distances (0-255
    a colour), over every third pixel across and down."""
    a, b = Png(one), Png(other)
    assert (a.width, a.height) == (b.width, b.height)
    spots = [(x, y) for y in range(0, a.height, 3) for x in range(0, a.width, 3)]
    total = sum(
        abs(p - q)
        for spot in spots
        for p, q in zip(a.getpixel(spot), b.getpixel(spot), strict=True)
    )
    return total / (3 * len(spots))


@pytest.mark.parametrize("how", ["reduced motion", "scripting off"])
@pytest.mark.parametrize("size", [(1366, 768), (390, 780)])
def test_he_is_a_whole_still_picture_where_nothing_may_move(
    browser: Any, base: str, how: str, size: tuple[int, int]
) -> None:
    """Reduced motion, and scripting off (where no Pause could work): his last pose, whole, still,
    with no button that would do nothing and no promise of a press."""
    kw: dict[str, Any] = (
        {"reduced_motion": "reduce"} if how == "reduced motion" else {"java_script_enabled": False}
    )
    page = _page(browser, base, size=size, **kw)
    marco = page.locator("#lsMarco")
    assert marco.is_disabled() and marco.get_attribute("title") is None
    assert "Press" not in (marco.get_attribute("aria-label") or "")
    assert not page.locator(".ls-marco-bar").is_visible()
    if how == "reduced motion":
        got = page.evaluate(_AT, None)
        assert got["animations"] == 0 and got["body"] == 1, got
        assert (got["plan"], got["you"], got["aside"]) == (0, 0, 1), got
    # the same picture as the story's last moment, by its pixels, half a second apart
    clip = marco.bounding_box()
    assert clip and clip["width"] > 160
    first = page.screenshot(clip=clip)
    page.wait_for_timeout(500)
    assert page.screenshot(clip=clip) == first
    told = _page(browser, base, size=size)
    # the story's end, with the endless parts at their rest (their first moment is not: the
    # antennae and the needle start aside), so those are taken off
    told.add_style_tag(
        content=".js .is-on :is(.m-bob,.m-eye,.m-antL,.m-antR,.m-needle){animation:none!important}"
        ".ls-marco-bar{display:none}"  # as in the still page, so that both lie at one place
    )
    far = {}
    for t in (5400, STORY_MS + LAST_FLAG_MS):
        told.evaluate(_AT, t)
        far[t] = _apart(told.screenshot(clip=clip), first)
    # his edges are smoothed at another part of a pixel where he is on a layer of his own; another
    # pose is another matter (the hand at the reader: the ruler's own proof)
    # and joint by joint, to a thousandth
    assert told.evaluate(_POSE) == page.evaluate(_POSE)
    assert far[STORY_MS + LAST_FLAG_MS] < 4 < 8 < far[5400], far
    told.context.close()
    page.context.close()


def test_a_wish_for_less_motion_made_while_he_moves_stops_him(browser: Any, base: str) -> None:
    page = _page(browser, base)
    assert page.evaluate(_AT, None)["animations"] >= 14
    page.emulate_media(reduced_motion="reduce")
    assert page.evaluate(_AT, None)["animations"] == 0
    page.wait_for_function("() => document.getElementById('lsMarco').disabled")
    assert not page.locator("#lsMarcoPause").is_visible()
    page.emulate_media(reduced_motion="no-preference")
    page.wait_for_function("() => !document.getElementById('lsMarco').disabled")
    assert page.locator("#lsMarcoPause").is_visible()
    page.context.close()


# ── his size, and what he may never cover ─────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("size", "wide"),
    [
        ((1280, 800), APPROVED_PX),
        ((1366, 768), APPROVED_PX),
        ((1280, 768), APPROVED_PX),
        ((1100, 820), 440),
        ((1100, 830), 440),
        ((1440, 900), APPROVED_PX),
        ((1920, 1080), APPROVED_PX),
        ((1280, 640), 370),
        ((1000, 700), 380),
        ((820, 700), 225),
        ((768, 1024), 375),
        ((390, 780), 300),
        ((320, 560), 165),
    ],
)
def test_he_is_whole_at_the_approved_size_and_covers_nothing(
    browser: Any, base: str, size: tuple[int, int], wide: int
) -> None:
    """At a laptop's sizes he is as wide as on the preview the operator approved, and the page does
    not scroll; in a short or a narrow window he gives way. Always all of him, over no marking bar,
    no text and no control, and the page never scrolls sideways."""
    page = _page(browser, base, size=size)
    # his hop in lifts him over the ground he has: at its top (450 ms) his cap keeps clear of the
    # line that opens the handling notice, right above him in a narrow window
    page.evaluate(_AT, 450)
    gap = page.evaluate(
        "() => document.querySelector('#lsMarco .m-cap').getBoundingClientRect().top - Math.max("
        "...[...document.querySelectorAll('.ls-launch-top > *, .ls-launch-top summary')]"
        ".map(e => e.getBoundingClientRect().bottom))"
    )
    assert gap >= 2, gap
    page.evaluate(_AT, 12000)
    got = page.evaluate(
        """() => { const r = (e) => e.getBoundingClientRect(), m = r(document.querySelector('#lsMarco svg'));
          const main = document.querySelector('.ls-launch-main');
          const hit = (b) => b.width && b.left < m.right - 1 && b.right > m.left + 1
            && b.top < m.bottom - 1 && b.bottom > m.top + 1;
          const others = [...document.querySelectorAll('.cui-banner, .ls-launch-top *, .ls-launch-left *, .ls-marco-bar *, .ls-launch-under *, .ls-launch-credit')];
          const parts = [...document.querySelectorAll('#lsMarco svg .m-hop *')].filter(e => e.checkVisibility({opacityProperty: true})).map(r);
          return { w: m.width, left: Math.min(...parts.map(b => b.left)), right: Math.max(...parts.map(b => b.right)),
            top: Math.min(...parts.map(b => b.top)) - r(main).top + main.scrollTop,
            over: others.filter(e => e.checkVisibility() && hit(r(e))).map(e => e.className && e.className.toString()),
            sideways: main.scrollWidth - main.clientWidth, down: main.scrollHeight - main.clientHeight, vw: innerWidth }; }"""
    )
    page.context.close()
    if wide == APPROVED_PX:
        assert abs(got["w"] - wide) < 1 and got["down"] == 0, got
    else:
        assert wide <= got["w"] <= APPROVED_PX, got
    assert got["left"] >= 0 and got["right"] <= got["vw"] and got["top"] >= 0, got
    assert got["over"] == [] and got["sideways"] == 0, got


#: The moments he reaches furthest: his hop in, its top, the taps, the hand out of the page at its
#: largest, the hop into his last pose, that pose.
REACHES = (60, 450, 1800, 4320, 7380, 12000)


def _covered(page: Any, clips: dict[str, dict[str, float]]) -> list[tuple[int, str]]:
    """``(moment, what)`` wherever a photograph of ``what`` is not the same without him."""
    without = {}
    page.evaluate("() => { document.getElementById('lsMarcoBox').style.visibility = 'hidden'; }")
    for what, clip in clips.items():
        without[what] = page.screenshot(clip=clip)
    page.evaluate("() => { document.getElementById('lsMarcoBox').style.visibility = ''; }")
    found = []
    for t in REACHES:
        page.evaluate(_AT, t)
        for what, clip in clips.items():
            if page.screenshot(clip=clip) != without[what]:
                found.append((t, what))
    return found


def _notice_and_bars(page: Any, size: tuple[int, int]) -> dict[str, dict[str, float]]:
    """The parts of the screen the two bars and the opened notice have, inside the window."""
    page.click(".ls-launch-drawer summary")
    out = {}
    for what, sel in (
        ("the bar at the top", ".cui-banner.top"),
        ("the bar at the foot", ".cui-banner.bottom"),
        ("the notice", ".ls-launch-drawer .compliance-body"),
    ):
        b = page.locator(sel).bounding_box()
        assert b and b["x"] >= 0 and b["x"] + b["width"] <= size[0], (what, b)  # none is cut off
        # under the bar at the foot nothing of the page is on the screen
        low = min(b["y"] + b["height"], size[1] if "bar" in what else size[1] - 22)
        # the notice's corners are round: a pixel or two of the page shows there
        inset = 0 if "bar" in what else 11
        out[what] = {
            "x": b["x"] + inset,
            "y": b["y"] + inset,
            "width": b["width"] - 2 * inset,
            "height": low - b["y"] - (inset if low < b["y"] + b["height"] else 2 * inset),
        }
    return out


@pytest.mark.parametrize("view", VIEWS)
@pytest.mark.parametrize("size", [(1366, 768), (1000, 700), (820, 700), (390, 780)])
def test_he_covers_neither_the_marking_nor_the_opened_notice(
    browser: Any, base: str, view: str, size: tuple[int, int]
) -> None:
    """In every view and four windows, at the moments he reaches furthest: the bars and the open
    CUI / export-control notice are the same pixels with him as without him. On a phone's width the
    notice opens right where he stands."""
    page = _page(browser, base, view=view, size=size)
    clips = _notice_and_bars(page, size)
    assert _covered(page, clips) == []
    # and with the page scrolled, so that he passes the bar at the top
    page.click(".ls-launch-drawer summary")
    page.evaluate("() => { document.querySelector('.ls-launch-main').scrollTop = 200; }")
    clips.pop("the notice")
    assert _covered(page, clips) == []
    page.context.close()


@pytest.mark.parametrize("half", [0, 1])
def test_he_covers_neither_from_a_phone_to_a_wide_screen(
    browser: Any, base: str, half: int
) -> None:
    """The same photographs in one view at sixteen more widths: a rule for windows of one width is
    seen at that width alone."""
    for width in [*range(320, 1000, 65), 1040, 1180, 1280, 1536, 1920][half::2]:
        size = (width, 720)
        page = _page(browser, base, size=size)
        assert _covered(page, _notice_and_bars(page, size)) == [], width
        page.context.close()


def test_mutation_a_marco_in_front_of_the_notice_is_named(browser: Any, base: str) -> None:
    """MUTATION: him lifted over the notice's layer — the same photographs differ, at every moment
    at which he is there at all."""
    page = _page(browser, base, size=(390, 780))
    clips = _notice_and_bars(page, (390, 780))
    page.add_style_tag(content=".ls-marco-box{position:relative;z-index:99}")
    assert {what for _t, what in _covered(page, clips)} == {"the notice"}
    page.context.close()


# ── never on paper, a slide or a file ─────────────────────────────────────────────────────────


def test_he_is_on_no_paper(browser: Any) -> None:
    """The launch page, and a studio page with a slide on it: in print no part of him, of his head
    or of his name shows. On the screen his head is in the header (the check can see it)."""
    srv, thread = _serve()
    try:
        assert upload(srv.server_port, "/onepager/upload", ROWS, "Program list.xlsx").status == 303
        for path, sel in (
            ("/launch", ".marco, .marco-word"),
            ("/onepager", ".marco-mark"),
        ):
            page = _page(browser, f"http://127.0.0.1:{srv.server_port}", path=path)
            shown = f"""() => [...document.querySelectorAll('{sel}')].filter(
              e => e.checkVisibility({{visibilityProperty: true}})).length"""
            assert page.evaluate(shown) >= 1, path
            page.emulate_media(media="print")
            assert page.evaluate(shown) == 0, path
            page.context.close()
    finally:
        _stop(srv, thread)


def test_he_is_not_on_the_printed_last_page_either(browser: Any) -> None:
    """The page after Quit shows his head in one colour on the screen, and not in print."""
    ctx = browser.new_context()
    page = ctx.new_page()
    page.set_content(stopped_page())
    head = page.locator(".ls-stop-brand svg")
    assert head.is_visible()
    page.emulate_media(media="print")
    assert not head.is_visible() and page.locator(".cui-banner").first.is_visible()
    ctx.close()


def _traces(data: bytes) -> list[str]:
    """What of him an exported file holds: any of his longer outlines, in the file as it is, in a
    part of its zip or in a stream of its PDF; and any picture at all (the exports have none)."""
    parts = [data]
    if data[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            parts += [zf.read(n) for n in zf.namelist()]
            parts += [b"a picture" for n in zf.namelist() if "/media/" in n]
    for stream in re.findall(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        with contextlib.suppress(zlib.error):
            parts.append(zlib.decompress(stream))
    drawn = lodestar_marco.figure() + lodestar_marco.head() + lodestar_marco.silhouette()
    outlines = {d for d in re.findall(r' d="([^"]{24,})"', drawn)}
    assert len(outlines) > 60
    found = [d for d in outlines if any(d.encode() in part for part in parts)]
    return found + [
        w for w in ("a picture", "/Subtype /Image") if any(w.encode() in p for p in parts)
    ]


def test_no_export_knows_him(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every file the program writes, from both pages: no outline of him and no picture is in it,
    and it is the same bytes with every drawing of him taken out of the program. By the same two
    measures the pages have him. The first measure's proof: him put into a file is found."""

    def everything() -> tuple[dict[str, bytes], dict[str, str]]:
        srv, thread = _serve()
        try:
            port = srv.server_port
            assert upload(port, "/onepager/upload", ROWS, "Program list.xlsx").status == 303
            for slot, rows in (("prior", PRIOR_ROWS), ("current", ROWS)):
                got = upload(port, "/onepager-compare/upload", rows, f"{slot}.xlsx", slot=slot)
                assert got.status == 303
            files = {
                f"{page}.{kind}": request(port, "GET", f"/export/{kind}/{page}").body
                for page in ("onepager", "onepager-compare")
                for kind in ("pptx", "pdf", "xlsx")
            }
            pages = {p: request(port, "GET", p).text for p in ("/launch", "/onepager")}
        finally:
            _stop(srv, thread)
        return files, pages

    files, pages = everything()
    assert all(len(b) > 3000 for b in files.values()), {k: len(b) for k, b in files.items()}
    assert {name: _traces(b) for name, b in files.items() if _traces(b)} == {}
    assert all(_traces(text.encode()) for text in pages.values())
    # the proof: his head in a part of the PowerPoint, and on the PDF's own page
    inside = io.BytesIO(files["onepager-compare.pptx"])
    with zipfile.ZipFile(inside, "a") as zf:
        zf.writestr("ppt/slides/extra.xml", lodestar_marco.head())
    packed = zlib.compress(lodestar_marco.figure().encode())
    assert _traces(inside.getvalue())
    assert _traces(files["onepager.pdf"] + b"\nstream\n" + packed + b"\nendstream")
    for module, name in (
        (lodestar_launch, "figure"),
        (lodestar_shell, "head"),
        (lodestar_marco, "figure"),
        (lodestar_marco, "head"),
        (lodestar_marco, "silhouette"),
    ):
        monkeypatch.setattr(module, name, lambda: "")
    files2, pages2 = everything()
    assert files2 == files
    assert all(pages2[p] != pages[p] for p in pages)


def test_the_drawing_is_one_for_the_page_and_asks_for_nothing() -> None:
    """His ids stand once (two drawings of him on one page would share their paints), the small head
    has none, and no drawing carries a script, a request or an inline style."""
    figure, head = lodestar_marco.figure(), lodestar_marco.head()
    assert 'id="' not in head and 'id="' not in lodestar_marco.wordmark()
    ids = [part.split('"')[0] for part in figure.split(' id="')[1:]]
    assert len(ids) == len(set(ids)) >= 18
    used = {part.split(")")[0] for part in figure.split("url(#")[1:]}
    assert used <= set(ids), used - set(ids)
    for part in (figure, head, lodestar_marco.wordmark(), lodestar_marco.silhouette()):
        assert "<script" not in part and "style=" not in part and "http" not in part
        assert 'aria-hidden="true"' in part  # the button beside it, or the name, says it in words
