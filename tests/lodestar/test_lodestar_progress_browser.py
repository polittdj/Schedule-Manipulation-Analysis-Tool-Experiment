"""LODESTAR 2.5's FINISHED PART, driving-slack run and their two legend keys, as Chromium PAINTS
them (stage D2p, PLAN-R group G3; the lead's rulings A177 R-22 to R-24).

The exporters (``reports/pptx.py`` / ``reports/pdf.py`` ``_finished_part``, stage D2c) paint a
bar's finished part from the layout's ``progress_x``; ``lodestar_slide.js`` must paint the same
thing, number for number, and nothing the layout does not carry (LAW 2: no ``progress_x``,
nothing drawn — never a part of the browser's own from a percent, a done part or a date):

* **the SPAN** — a copy of the bar, clipped to ``x0 .. progress_x``, in ``--done-part``; **the
  MARK** — only where the part stops short of the bar's end, a copy clipped to
  the part's last point, never more than half of it, in ``--done-opposite`` (one look in every
  swimlane since LODESTAR 2.10, R-A196-1; a tone of each hue and the bar's inside ink before); both
  RIGHT AFTER the bar, so the bar stays the item's first shape, and both with the bar's own class
  and transform origin, so they grow with it;
* **the slack run** — a ``<tspan>`` of the label's own last ``<text>`` after the delta, set as
  text, in the neutral muted ink (inside its bar: the bar's ink), never a date-status class;
* **the legend** — ``progress`` the activity box in the first swimlane hue with its left 6 pt in
  the finished colour (no mark); ``slack`` a bold "DS" centred in the symbol's 10 x 7 cell at the
  legend's size, muted;
* **F-2** — a swimlane's band takes its legend chip's hue (the lane's ``color``, never its index,
  which runs past the palette past ten swimlanes and across a deck's pages);
* every text over a finished part reaches WCAG AA in every view and in print; two paints never
  share a clip id; the marks reach the slide as text only.

Expected values are the LAYOUT's own fields (A177: every witness literal is superseded), read
from the JSON the painter receives — never computed by the code under test. The fixture is a
hand-built schedule pair (2026-03-02 is a Monday) through the real reader, plus the schedule
cases of ``tests/reports/page_space_population.py`` for the window edges (L-16). Every
load-bearing check has a ``test_mutation_*`` twin that breaks the product the browser runs (the
served script or sheet rewritten in the server's asset table, in memory — never on disk) and
watches the SAME check go red by name.

The only skip is the suite's own module gate (no Python ``playwright``: the non-browser test
matrix); CI's browser job installs it and fails on any skip.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import socketserver
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from functools import cache
from typing import Any
from xml.sax.saxutils import escape

import pytest
from png_pixels import Png

from reports import page_space_population as pop
from reports.test_onepager_schedule_tables import (
    APART,
    PHASE,
    STAGE,
    UNSELECTED,
    _at,
    _mspdi,
    _pair,
    _task,
)
from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports.onepager import layout_json
from schedule_forensics.reports.onepager_compare import compare_layout_json
from web.browser_chrome import chrome_kwargs

VIEWS = ("dark", "bright", "contrast", "console")
KINDS = ("timeline", "compare")
TODAY = dt.date(2026, 3, 12)
_SLIDE_JS = "lodestar_slide.js"
#: The five marks (LAW 1): a SELECTED field's value and the slack target's name carry them, and
#: they must reach the slide as TEXT; the sentinel sits in an UNSELECTED field and reaches nothing.
MARKS = 'Area & "Team" <b>\'s'
SENTINEL = "S1<b>&\"'"
_XML = {'"': "&quot;", "'": "&apos;"}


def _with(task: str, *, stop: str | None = None, summary: bool = False, ms: bool = False) -> str:
    extra = (
        (f"<Stop>{stop}</Stop>" if stop else "")
        + ("<Summary>1</Summary>" if summary else "")
        + ("<Milestone>1</Milestone>" if ms else "")
    )
    return task.replace("</Finish>", f"</Finish>{extra}", 1)


def _after(xml: str, uid: int, pred: int) -> str:
    """``xml`` with a Finish-to-Start link from ``pred`` to the task ``uid`` (string insertion)."""
    at = xml.index("</Task>", xml.index(f"<UID>{uid}</UID>"))
    link = (
        f"<PredecessorLink><PredecessorUID>{pred}</PredecessorUID><Type>1</Type>"
        "<LinkLag>0</LinkLag><LagFormat>7</LagFormat></PredecessorLink>"
    )
    return xml[:at] + link + xml[at:]


def _tasks() -> str:
    """Eight tasks in two swimlanes, every finished-part case the painter meets: 1 a wide bar in
    progress with a Stop (its label on rows of its own), 2 complete (the whole bar, no mark), 3
    in progress with NO Stop (nothing), 4 the slack target (a milestone named with the five
    marks), 5 a complete SUMMARY (whole since 3.1.0, ADR-0598; WAS nothing, L-1), 6 a short bar in
    progress, 7 a milestone at 50 % (nothing), 8 a long bar in progress whose label sits INSIDE it
    (a slack run inside a bar). 1, 3 and 8 drive 4. Every task stores the sentinel in its UNSELECTED
    Owner."""
    xml = (
        _with(_task(1, 2, last=20, percent=60, name="Wide in progress"), stop=_at(9, "17:00:00"))
        + _task(2, 2, last=6, percent=100, name="Done early")
        + _task(3, 9, last=13, percent=50, name="No stop")
        + _with(_task(4, 27, finish="08:00:00", name=escape(MARKS, _XML)), ms=True)
        + _with(_task(5, 2, last=27, percent=100, name="Complete summary"), summary=True)
        + _with(
            _task(6, 23, last=25, percent=40, name="Short", lane="Lane B"),
            stop=_at(24, "12:00:00"),
        )
        + _with(_task(7, 16, percent=50, name="Milestone", lane="Lane B"), ms=True)
        + _with(
            _task(8, 9, last=26, percent=30, name="Long two", lane="Lane B"),
            stop=_at(16, "17:00:00"),
        )
    )
    xml = xml.replace(UNSELECTED, escape(SENTINEL, _XML))
    xml = xml.replace("<Value>P1</Value>", f"<Value>{escape(MARKS, _XML)}</Value>")
    for pred in (1, 3, 8):
        xml = _after(xml, 4, pred)
    return xml


@cache
def _layouts(extras: bool = False) -> dict[str, dict[str, Any]]:
    """The pair's two slides as the JSON the painter receives: the Timeline of CURRENT and the
    Compare of the pair, target 4, "show driving slack" on; with ``extras`` CURRENT selects Stage
    then Phase (task 1's Phase holds the five marks)."""
    data = _mspdi(_tasks(), defs=APART)
    prior, current = _pair(
        data, data, 4, show=True, current_extras=(STAGE, PHASE) if extras else ()
    )
    timeline = op.build_layout(
        list(current.items), TODAY, "progress pair", extra_fields=current.extra_fields
    )
    compare = oc.build_compare_layout(
        oc.compare_onepager_docs(prior, current), TODAY, "progress pair"
    )
    return {
        "timeline": json.loads(json.dumps(layout_json(timeline))),
        "compare": json.loads(json.dumps(compare_layout_json(compare))),
    }


def _case(ident: str) -> dict[str, Any]:
    case = next(c for c in pop.schedule_cases() if c.ident == ident)
    lay, _expect = pop.build_schedule(case)
    to_json = compare_layout_json if case.kind == "compare" else layout_json
    return dict(json.loads(json.dumps(to_json(lay))))


def _item(L: dict[str, Any], name: str) -> tuple[int, dict[str, Any]]:
    found = [(i, p) for i, p in enumerate(L["items"]) if p["name"] == name]
    assert len(found) == 1, name
    return found[0]


# ── the browser ───────────────────────────────────────────────────────────────────────────────


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


@contextmanager
def _served(
    browser: Any, *, view: str = "bright", patch: dict[str, tuple[str, str]] | None = None
) -> Iterator[Any]:
    """A fresh LODESTAR server and a page on its Compare studio with the example pair loaded (so
    the slide host is laid out and visible) in ``view``. ``patch`` rewrites a served asset IN
    MEMORY (``name -> (old, new)``) — a mutation of the product the browser runs."""
    srv = LodestarServer(0, LodestarState(), TODAY)
    for name, (old, new) in (patch or {}).items():
        data, ct = srv.assets[name]
        assert old.encode() in data, f"the mutation's anchor moved in {name}: {old!r}"
        srv.assets[name] = (data.replace(old.encode(), new.encode()), ct)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    ctx = browser.new_context(viewport={"width": 1500, "height": 950}, reduced_motion="reduce")
    ctx.add_init_script(
        f"try {{ localStorage.setItem('lodestar-view', '{view}');"
        " sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
    )
    page = ctx.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    try:
        page.goto(f"http://127.0.0.1:{srv.server_port}/onepager-compare")
        page.click("main [data-ls-example]")
        page.wait_for_function("() => window.LSStudio && LSStudio.state().layout !== null")
        yield page
        assert errors == [], errors
    finally:
        ctx.close()
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


#: Paint a layout with the product's own painter into the studio's slide host.
_PAINT = """(L) => { LSSlide.paint(document.getElementById('lsSlide'), L);
  return document.fonts.ready.then(
    () => new Promise(r => requestAnimationFrame(() => r(true)))); }"""

#: Every item group of the painted slide, in the layout's order: its FIRST ``.lss-glyph`` (the
#: bar), its spans and marks — each with its attributes, its computed fill, its place among the
#: group's glyphs and the clip it names (the clip's own rect, and whether it lives in THIS svg) —
#: and the slack runs of its labels.
_ITEMS = r"""() => {
  const svg = document.querySelector('#lsSlide svg');
  const box = r => r && {x: +r.getAttribute('x'), y: +r.getAttribute('y'),
    w: +r.getAttribute('width'), h: +r.getAttribute('height'), rx: r.getAttribute('rx'),
    style: r.getAttribute('style'), fill: r.getAttribute('fill'), cls: r.getAttribute('class'),
    hidden: r.getAttribute('aria-hidden'), ink: getComputedStyle(r).fill};
  const clip = r => { const m = /^url\(#(.+)\)$/.exec(r.getAttribute('clip-path') || '');
    const c = m ? document.getElementById(m[1]) : null;
    return {id: m ? m[1] : null, here: !!c && c.tagName === 'clipPath' && c.closest('svg') === svg,
      rect: c ? box(c.querySelector('rect')) : null}; };
  return [...svg.querySelectorAll('g.lss-item')].map(g => {
    const glyphs = [...g.querySelectorAll('.lss-glyph')];
    const part = r => Object.assign(box(r), {clip: clip(r), at: glyphs.indexOf(r)});
    const labels = [...g.querySelectorAll('text.lss-label')];
    const last = labels[labels.length - 1];
    return {first: box(glyphs[0]), spans: [...g.querySelectorAll('.lss-done-span')].map(part),
      marks: [...g.querySelectorAll('.lss-done-mark')].map(part),
      runs: [...g.querySelectorAll('tspan.lss-slack')].map(t => ({text: t.textContent,
        cls: t.getAttribute('class'), ink: getComputedStyle(t).fill,
        last: !!last && t.parentNode === last && last.lastChild === t})),
      label: last ? last.textContent : null};
  });
}"""

#: A token's value as the page resolves it: a probe rect painted in ``var(...)`` in the slide.
_INK = r"""(v) => { const svg = document.querySelector('#lsSlide svg');
  const r = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
  r.setAttribute('fill', v); svg.appendChild(r); const c = getComputedStyle(r).fill; r.remove();
  return c; }"""


def _painted(page: Any, L: dict[str, Any]) -> list[dict[str, Any]]:
    page.evaluate(_PAINT, L)
    got = page.evaluate(_ITEMS)
    assert len(got) == len(L["items"]), "one group per item, in the layout's order"
    return list(got)


def _hue(bar: dict[str, Any]) -> str:
    """N of the bar's ``var(--lane-N)`` fill — the item's hue as the bar itself is painted.
    MOVED BY NAME (LODESTAR 2.8, item 11 — the page paints the exporters' ten colours): WAS
    ``var(--viz-N)``, N one digit of six."""
    m = re.fullmatch(r"var\(--lane-(\d{1,2})\)", str(bar["fill"]))
    assert m, bar
    return m.group(1)


def _near(a: float, b: float) -> bool:
    return abs(float(a) - float(b)) <= 0.01


def _bar_box(L: dict[str, Any], p: dict[str, Any]) -> tuple[float, float, float, float]:
    """The bar as the LAYOUT places it: ``(x, y, width, height)``."""
    return (p["x0"], p["y"] - L["bar_h"] / 2, max(0.0, p["x1"] - p["x0"]), L["bar_h"])


def _clip_problems(
    name: str, part: dict[str, Any], a: float, b: float, L: dict[str, Any], p: dict[str, Any]
) -> list[str]:
    """What is wrong with one finished-part copy clipped to ``a .. b``: a clip of THIS svg, its
    rect exactly the band across the bar's height, the copy the bar itself (place, size,
    corners, transform origin), aria-hidden."""
    out = []
    x, y, _w, h = _bar_box(L, p)
    clip = part["clip"]
    if not clip["here"] or clip["rect"] is None:
        return [f"{name}: its clip {clip['id']!r} is not a clipPath of this slide"]
    r = clip["rect"]
    if not (_near(r["x"], a) and _near(r["w"], b - a) and _near(r["y"], y) and _near(r["h"], h)):
        out.append(f"{name}: clipped to x {r['x']}+{r['w']} y {r['y']}+{r['h']}, want {a}..{b}")
    return out + [
        f"{name}: the copy's {k} {part[k]!r} is not the bar's {bar!r}"
        for k, bar in (("x", x), ("y", y), ("w", _w), ("h", h))
        if not _near(part[k], bar)
    ]


# ── T1 the span ───────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("kind", KINDS)
def test_the_slide_paints_one_done_span_per_shaded_item_inside_its_bar(
    browser: Any, kind: str
) -> None:
    """One span per item the layout shades (``progress_x`` set), none elsewhere; its clip a
    clipPath of the SAME svg whose rect is exactly ``x0 .. progress_x`` across the bar; the copy
    IS the bar (place, size, corners, transform origin) in ``--done-part``, the same in every
    swimlane (lead note: WAS its hue's own ``-done`` tone; R-A196-1)."""
    L = _layouts()[kind]
    with _served(browser) as page:
        got = _painted(page, L)
    shaded = [p["name"] for p in L["items"] if p["progress_x"] is not None]
    # the pair as built: 1, 2, 5, 6 and 8 are shaded (2 and 5 complete); 3, 7 and the target are
    # not (lead note, 2026-12-28, ADR-0598: 5, the summary, WAS not)
    want = ["Complete summary", "Done early", "Long two", "Short", "Wide in progress"]
    assert sorted(shaded) == want, shaded
    problems: list[str] = []
    for p, g in zip(L["items"], got, strict=True):
        if p["progress_x"] is None:
            problems += [f"{p['name']}: a span where the layout shades nothing"] * len(g["spans"])
            continue
        if len(g["spans"]) != 1:
            problems.append(f"{p['name']}: {len(g['spans'])} spans")
            continue
        span, bar = g["spans"][0], g["first"]
        problems += _clip_problems(p["name"], span, p["x0"], p["progress_x"], L, p)
        if (span["rx"], span["style"]) != (bar["rx"], bar["style"]):
            problems.append(f"{p['name']}: corners/origin {span['rx']!r} {span['style']!r}")
        if span["fill"] != "var(--done-part)" or not _hue(bar):
            problems.append(f"{p['name']}: span fill {span['fill']!r} for bar {bar['fill']!r}")
    assert problems == []


#: Everything on the slide that is not a shape of an item hidden, so a pixel read inside a bar
#: is the bar's own paint (no label, date, link, data-date line or tag over it).
_ONLY_SHAPES = (
    "#lsSlide svg text, #lsSlide .lss-number-bg, #lsSlide .lss-heads, #lsSlide .lss-shafts,"
    " #lsSlide .lss-dd-layer"
    "{visibility:hidden!important}"
)
#: The screen point of a slide point (its CTM: the slide's 960 x 540 viewBox, scaled and placed).
_SCREEN = r"""([x, y]) => { const svg = document.querySelector('#lsSlide svg');
  svg.scrollIntoView({block: 'center'}); const m = svg.getScreenCTM();
  return [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f]; }"""


def _pixel(page: Any, x: float, y: float) -> tuple[int, int, int]:
    sx, sy = page.evaluate(_SCREEN, [x, y])
    shot = page.screenshot(clip={"x": int(sx), "y": int(sy), "width": 1, "height": 1})
    return Png(shot).getpixel((0, 0))  # std-lib only (png_pixels): CI has no Pillow


def _rgb(css: str) -> tuple[int, int, int]:
    nums = [int(float(v)) for v in re.findall(r"[\d.]+", css)[:3]]
    return nums[0], nums[1], nums[2]


#: The worst channel difference a pixel read in the middle of a filled area may show (measured
#: 0 in all four views: no anti-aliasing reaches two points from an edge at this scale).
TOL = 2


@pytest.mark.parametrize("kind", KINDS)
def test_the_finished_part_is_painted_in_the_one_colour_and_the_rest_in_the_bars_hue(
    browser: Any, kind: str
) -> None:
    """T1 (v), in each view: a pixel in the middle of the finished part is the resolved
    ``--done-part``, a pixel in the middle of the rest of the bar its ``--lane-N`` hue —
    read off the screen (texts and links hidden), each within :data:`TOL` per channel."""
    L = _layouts()[kind]
    # the bars wide enough to read both halves well clear of every edge (4 pt each side)
    wide = [
        (i, p)
        for i, p in enumerate(L["items"])
        if p["progress_x"] is not None
        and p["progress_x"] - p["x0"] >= 8
        and p["x1"] - p["progress_x"] >= 8
    ]
    names = sorted(p["name"] for _i, p in wide)
    assert names == ["Long two", "Short", "Wide in progress"], names
    problems: list[str] = []
    for view in VIEWS:
        with _served(browser, view=view) as page:
            got = _painted(page, L)
            page.add_style_tag(content=_ONLY_SHAPES)
            for i, p in wide:
                hue = _hue(got[i]["first"])
                done = page.evaluate(_INK, "var(--done-part)")
                rest = page.evaluate(_INK, f"var(--lane-{hue})")
                assert done != rest, (view, hue)
                for x, want in (
                    ((p["x0"] + p["progress_x"]) / 2, done),
                    ((p["progress_x"] + p["x1"]) / 2, rest),
                ):
                    seen = _pixel(page, x, p["y"])
                    worst = max(abs(a - b) for a, b in zip(seen, _rgb(want), strict=True))
                    if worst > TOL:
                        problems.append(f"{view} {p['name']} x {x:.2f}: {seen} for {want}")
    assert problems == []


# ── T2 the mark ───────────────────────────────────────────────────────────────────────────────


#: A LONG bar done to the day before its finish: 2018-01-01 .. 2030-12-31 is 4747 days
#: (13 x 365 = 4745, plus 2020, 2024, 2028's leap days, less the end's one: 4748 - 1), so the done
#: point is day k = 4747 - 1 = 4746 and the done part 4746 / 4747 = 0.99978934... -> 0.999789 at
#: six places (L-15: whole drawn days). On a slide whose scale spans those thirteen years a day
#: is under a fifth of a point: the part stops 0.1755 pt short of the bar's end — still short of
#: it, so ONE mark (D2p-v2-r2's mutant X17 drew it only past half a point short, and kept 0).
NEARLY = "one day short"
#: A LONGER bar, the same way: 2000-01-01 .. 2030-12-31 is 11322 days (31 x 365 = 11315, plus
#: the eight leap days 2000, 2004, ..., 2028, less the end's one: 11323 - 1), so k = 11322 - 1 =
#: 11321 and the done part 11321 / 11322 = 0.99991168... -> 0.999912 at six places; the part
#: stops (1 - 0.999912) = 0.000088 of the bar short of its end — about 0.073 pt on this slide,
#: UNDER a tenth of a point (D2p-v2-r3's mutant MG drew the mark only past 0.1 pt short, and the
#: 0.1755-pt bar above could not tell it). Still short of the end, so still ONE mark.
NEARLY31 = "one day short of 31 years"
#: Each nearly-done bar: its name, its dates, its done part (by hand, above) and the share of the
#: bar it stops short by (1 - the done part, written out — never the rule under test).
_NEAR = {
    "nearly": (NEARLY, dt.date(2018, 1, 1), dt.date(2030, 12, 31), 0.999789, 1 - 0.999789),
    "nearly31": (NEARLY31, dt.date(2000, 1, 1), dt.date(2030, 12, 31), 0.999912, 0.000088),
}


@cache
def _nearly(kind: str = "nearly") -> dict[str, Any]:
    name, start, finish, part, _short = _NEAR[kind]
    item = op.OnePagerItem(
        "Near", name, start, finish, 1, percent=99.0, shape="task", done_part=part
    )
    lay = op.build_layout([item], dt.date(2026, 6, 1), "nearly done")
    return dict(json.loads(json.dumps(layout_json(lay))))


#: The bars each slide marks, by hand: the pair's three in progress (never "Done early", whose
#: part is the whole bar) and the nearly-done bar.
_MARKED = {
    "timeline": ["Long two", "Short", "Wide in progress"],
    "compare": ["Long two", "Short", "Wide in progress"],
    "nearly": [NEARLY],
    "nearly31": [NEARLY31],
}


@pytest.mark.parametrize("view", VIEWS)
@pytest.mark.parametrize("kind", list(_MARKED))
def test_the_slide_paints_one_done_mark_per_bar_done_short_of_its_end(
    browser: Any, kind: str, view: str
) -> None:
    """A mark exactly where ``progress_x < x1`` (none on the complete bar, whose part reaches
    its end; ONE on a bar whose part stops a fraction of a point short of it), clipped to
    the last point of the part, never more than half of it (lead note: R-A196-7, WAS all of a part
    under 1 pt; no bar here has one), a copy of the bar in the finished part's opposite —
    the resolved ``--done-opposite``, whatever the swimlane (lead note: WAS the bar's inside ink) —
    in EVERY view: High contrast's is black, SVG's default fill, so a mark that lost its ink rule is
    told in the other three (D2p-v2's mutant MV9)."""
    L = _nearly(kind) if kind in _NEAR else _layouts()[kind]
    assert L["date_runs"] is True, "the product's switch: the inside ink is the contrast token"
    with _served(browser, view=view) as page:
        got = _painted(page, L)
        opposite = page.evaluate(_INK, "var(--done-opposite)")
    want = [
        p["name"] for p in L["items"] if p["progress_x"] is not None and p["progress_x"] < p["x1"]
    ]
    assert sorted(want) == _MARKED[kind], want
    if kind in _NEAR:  # the case is what it says: the done part as written, short as reckoned
        name, _s, _f, part, short = _NEAR[kind]
        _i, near = _item(L, name)
        gap, width = near["x1"] - near["progress_x"], near["x1"] - near["x0"]
        assert near["done_part"] == part, near
        assert abs(gap - short * width) < 1e-6, (gap, short * width)  # the hand share, in points
        assert 0 < gap < (0.5 if kind == "nearly" else 0.1), near  # nearly31: under a tenth
    else:
        _i, done = _item(L, "Done early")
        assert done["progress_x"] == done["x1"], "the complete bar is shaded to its very end"
    problems: list[str] = []
    for p, g in zip(L["items"], got, strict=True):
        n = len(g["marks"])
        if p["name"] not in want:
            problems += [f"{p['name']}: a mark where the part reaches no point short"] * n
            continue
        if n != 1:
            problems.append(f"{p['name']}: {n} marks")
            continue
        mark, px = g["marks"][0], p["progress_x"]
        problems += _clip_problems(p["name"], mark, max((p["x0"] + px) / 2, px - 1), px, L, p)
        if mark["ink"] != opposite:
            problems.append(f"{p['name']}: mark in {mark['ink']}, not {opposite}")
    assert problems == []


# ── T3 both are copies of the bar, after it ───────────────────────────────────────────────────


def _order_problems(L: dict[str, Any], got: list[dict[str, Any]]) -> list[str]:
    out = []
    for p, g in zip(L["items"], got, strict=True):
        if p["progress_x"] is None:
            continue
        first = g["first"]
        if first["cls"] != "lss-glyph lss-shape" or not re.fullmatch(
            r"var\(--lane-\d{1,2}\)", str(first["fill"])
        ):
            out.append(f"{p['name']}: the first shape is {first['cls']!r} {first['fill']!r}")
        for k, part in [("span", s) for s in g["spans"]] + [("mark", m) for m in g["marks"]]:
            if "lss-glyph" not in str(part["cls"]).split() or part["style"] != first["style"]:
                out.append(f"{p['name']}: the {k} does not grow with its bar")
            if part["at"] < 1 or part["hidden"] != "true":
                out.append(f"{p['name']}: the {k} at {part['at']} hidden {part['hidden']!r}")
    return out


@pytest.mark.parametrize("kind", KINDS)
def test_span_and_mark_grow_with_their_bar_and_the_bar_stays_first(browser: Any, kind: str) -> None:
    """(``lss-shape`` joined the bar's and the span's class in LODESTAR 2.8: the outline that sets
    them off the stronger band.) Span and mark carry the bar's ``lss-glyph`` class and its
    ``style`` (transform origin and
    delay: they grow WITH it on the reveal), come AFTER it (each item's FIRST ``.lss-glyph`` is
    the bar, in ``var(--lane-N)`` — the shape every other test and the sweeps read), and are
    aria-hidden."""
    L = _layouts()[kind]
    with _served(browser) as page:
        got = _painted(page, L)
    # lead note (2026-12-28, ADR-0598): WAS 4; the complete summary has one
    assert sum(len(g["spans"]) for g in got) == 5
    assert _order_problems(L, got) == []


def test_mutation_a_span_painted_before_its_bar_is_named(browser: Any) -> None:
    """MUTATION: the finished part painted BEFORE its bar — the item's first shape is the span."""
    # the bar appended, then the copies painted after it moved IN FRONT of it
    patch = {
        _SLIDE_JS: (
            'finishedPart(g, clip, sid + "-" + i, p, box, origin);',
            'var bar0 = g.lastChild; finishedPart(g, clip, sid + "-" + i, p, box, '
            "origin); while (bar0.nextSibling) "
            "g.insertBefore(bar0.nextSibling, bar0);",
        )
    }
    L = _layouts()["compare"]
    with _served(browser, patch=patch) as page:
        got = _painted(page, L)
    problems = _order_problems(L, got)
    assert any(
        p.startswith("Long two: the first shape is 'lss-glyph lss-shape lss-done-span'")
        for p in problems
    ), problems


# ── T4 nothing where the layout gives nothing ─────────────────────────────────────────────────

#: ``name -> (layout source, item name or None for the case's one item)``: a SUMMARY in
#: progress of which its file says nothing but its own Stop (lead note, 2026-12-28, ADR-0598: WAS
#: the pair's complete one), a task in progress with NO Stop, a milestone at 50 % and two
#: bars whose done point the window hides: before the window's first day, and EXACTLY on it
#: (L-16) — each case's one item carries a ``done_part`` and no ``progress_x``.
NOTHING = {
    "summary-not-told": ("s1-data-date-3-1", "Activity 7"),
    "no-stop": ("pair", "No stop"),
    "milestone": ("pair", "Milestone"),
    "before-window": ("s4-before-the-window-compare", None),
    "first-day": ("s3-k-2-of-3-on-the-first-day-compare", None),
}


@pytest.mark.parametrize("where", list(NOTHING))
def test_nothing_is_painted_where_the_layout_gives_nothing(browser: Any, where: str) -> None:
    source, name = NOTHING[where]
    L = _layouts()["compare"] if source == "pair" else _case(source)
    i, p = _item(L, name) if name else (0, L["items"][0])
    assert p["progress_x"] is None, "the layout shades it: not this test's subject"
    if name is None:  # the window hides a part the file DOES carry
        assert p["done_part"] is not None and p["x0"] is not None, p
    with _served(browser) as page:
        got = _painted(page, L)
        clips = page.evaluate("() => document.querySelectorAll('#lsSlide clipPath').length")
    assert (got[i]["spans"], got[i]["marks"]) == ([], []), where
    if name is None:  # the slide's one bar: no clip, no key either
        assert clips == 0
        assert all(e["kind"] != "progress" for e in L["legend"])


# ── T5 the slack run ──────────────────────────────────────────────────────────────────────────


def test_the_slack_run_follows_the_label_in_the_neutral_ink(browser: Any) -> None:
    """Each Compare row's driving-slack run is the LAST ``<tspan>`` of its label's last line —
    ``" " + slack``, the layout's text — classed ``lss-slack`` alone (never a date-status
    ``is-st-*``), in the resolved ``--text-muted`` beside its bar and in the bar's ink
    (``--lane-N-contrast``, the group's ``--bar-ink``) inside it. No run where the layout has
    none; the Timeline carries none."""
    L = _layouts()["compare"]
    slack = [p for p in L["items"] if p["slack"]]
    assert {p["inside"] for p in slack} == {True, False}, "a run inside a bar and one beside"
    with _served(browser) as page:
        got = _painted(page, L)
        muted = page.evaluate(_INK, "var(--text-muted)")
        inks = {str(n): page.evaluate(_INK, f"var(--lane-{n}-contrast)") for n in range(1, 11)}
        timeline = _painted(page, _layouts()["timeline"])
    problems: list[str] = []
    for p, g in zip(L["items"], got, strict=True):
        if not p["slack"]:
            problems += [f"{p['name']}: a run the layout does not carry"] * len(g["runs"])
            continue
        if len(g["runs"]) != 1:
            problems.append(f"{p['name']}: {len(g['runs'])} runs")
            continue
        run = g["runs"][0]
        want = inks[_hue(g["first"])] if p["inside"] else muted
        if (run["text"], run["cls"], run["last"]) != (" " + p["slack"], "lss-slack", True):
            problems.append(f"{p['name']}: {run}")
        if run["ink"] != want:
            problems.append(f"{p['name']}: run in {run['ink']}, want {want}")
        if not str(g["label"]).endswith(" " + p["slack"]):
            problems.append(f"{p['name']}: the label's last line reads {g['label']!r}")
    assert problems == []
    assert [g["runs"] for g in timeline] == [[] for _ in timeline]


# ── T6 the legend ─────────────────────────────────────────────────────────────────────────────

_LEGEND = r"""() => {
  const svg = document.querySelector('#lsSlide svg');
  const box = r => ({x: +r.getAttribute('x'), y: +r.getAttribute('y'), w: +r.getAttribute('width'),
    h: +r.getAttribute('height'), rx: r.getAttribute('rx'), fill: r.getAttribute('fill')});
  return [...svg.querySelectorAll('g.lss-legend')].map(g => {
    const ds = g.querySelector('text.lss-legend-ds'), k = ds ? ds.getNumberOfChars() : 0;
    return {kind: g.getAttribute('data-kind'),
      text: g.querySelector('text.lss-legend-text').textContent,
      rects: [...g.querySelectorAll('rect')].map(r => Object.assign(box(r), {
        clip: r.getAttribute('clip-path') ? box(document.getElementById(
          r.getAttribute('clip-path').slice(5, -1)).querySelector('rect')) : null})),
      shapes: g.querySelectorAll('polygon, polyline, circle, line').length,
      marks: g.querySelectorAll('.lss-done-mark').length,
      ds: ds && {text: ds.textContent, x: +ds.getAttribute('x'), y: +ds.getAttribute('y'),
        anchor: ds.getAttribute('text-anchor'), size: +ds.getAttribute('font-size'),
        ink: getComputedStyle(ds).fill, weight: getComputedStyle(ds).fontWeight,
        a: ds.getStartPositionOfChar(0).x, b: ds.getEndPositionOfChar(k - 1).x}};
  });
}"""


def _assert_the_progress_key(e: dict[str, Any], g: dict[str, Any]) -> None:
    """The ``progress`` key as D2c draws it: a 10 x 5 box (corner 1) at ``(x, cy - 2.5)`` in
    swimlane COLOUR 0's hue — ``--lane-1``, the exporters' ``LANE_PALETTE[0]`` (``--viz-3``, the
    six-hue palette's first entry, until LODESTAR 2.8) — whatever swimlane the slide happens to
    start with, and a copy clipped to its left 6 pt in the finished colour; no mark, no other shape;
    its words the layout's."""
    cy = e["y"] - 2.5
    key = {"x": e["x"], "y": cy - 2.5, "w": 10.0, "h": 5.0, "rx": "1"}
    assert g["text"] == e["label"]
    assert [{k: r[k] for k in key} for r in g["rects"]] == [key, key]
    # lead note (LODESTAR 2.10, R-A196-1): WAS ["var(--lane-1)", "var(--lane-1-done)"]
    assert [r["fill"] for r in g["rects"]] == ["var(--lane-1)", "var(--done-part)"]
    assert g["rects"][0]["clip"] is None
    tone = g["rects"][1]["clip"]
    assert (tone["x"], tone["y"], tone["w"], tone["h"]) == (e["x"], cy - 2.5, 6.0, 5.0)
    assert (g["marks"], g["shapes"]) == (0, 0)


def test_the_legend_paints_progress_and_slack_with_their_own_glyphs(browser: Any) -> None:
    """D2c's legend glyphs, number for number (``pptx._progress_legend``, the slack key): the
    ``progress`` key a 10 x 5 box (corner 1) at ``(x, cy - 2.5)`` in the FIRST swimlane hue
    (``--lane-1``; ``--viz-3`` until 2.8) and a copy of it clipped to its left 6 pt in the
    finished colour, NO mark; the
    ``slack`` key no box at all — a bold "DS" centred at ``x + 5`` in the 10-pt cell, at the
    legend's size, baseline ``cy + 0.35 x size``, in the muted ink. Their words are the layout's
    (the progress key's: ``op.PROGRESS_LEGEND``). ``cy`` is the entry's ``y - 2.5``."""
    L = _layouts()["compare"]
    entries = {e["kind"]: e for e in L["legend"]}
    assert entries["progress"]["label"] == op.PROGRESS_LEGEND
    with _served(browser) as page:
        page.evaluate(_PAINT, L)
        got = {g["kind"]: g for g in page.evaluate(_LEGEND)}
        muted = page.evaluate(_INK, "var(--text-muted)")
    _assert_the_progress_key(entries["progress"], got["progress"])
    e, g = entries["slack"], got["slack"]
    cy = e["y"] - 2.5
    assert g["text"] == e["label"] and (g["rects"], g["shapes"]) == ([], 0)
    ds = g["ds"]
    assert (ds["text"], ds["anchor"], ds["ink"], ds["weight"]) == ("DS", "middle", muted, "700")
    assert _near(ds["x"], e["x"] + 5) and _near(ds["size"], L["legend_pt"])
    assert _near(ds["y"], cy + 0.35 * L["legend_pt"])
    # set where it was put: centred on x + 5 (to a 1/64-px step), inside its 10-pt cell
    assert abs((ds["a"] + ds["b"]) / 2 - (e["x"] + 5)) <= 0.05, ds
    assert e["x"] < ds["a"] < ds["b"] < e["x"] + 10, ds


# ── T7 F-2: a swimlane's band in its legend chip's hue ────────────────────────────────────────


def _lanes_items(lanes: int, per: int) -> list[op.OnePagerItem]:
    day = dt.date(2026, 3, 2)
    return [
        op.OnePagerItem(
            f"Lane {li:02d}",
            f"task {li}-{k} with a reasonably long name",
            day + dt.timedelta(days=k),
            day + dt.timedelta(days=7 + k),
            li * 100 + k,
        )
        for li in range(lanes)
        for k in range(per)
    ]


@cache
def _f2_slides() -> dict[str, dict[str, Any]]:
    """An Excel list of eleven swimlanes on one slide (lane 10's colour wraps to 0), and page 4
    of a fourteen-swimlane deck (its lanes 10-13 carry colours 0-3)."""
    eleven = op.build_layout(_lanes_items(11, 2), dt.date(2026, 3, 1), "eleven")
    deck = op.deck_json(op.build_deck(_lanes_items(14, 14), dt.date(2026, 3, 1), "fourteen"))
    return {
        "11-lanes": json.loads(json.dumps(layout_json(eleven))),
        "deck-page-4": deck["pages"][3],
    }


_BANDS = r"""() => {
  const svg = document.querySelector('#lsSlide svg');
  return {bands: [...svg.querySelectorAll('g.lss-lane rect.lss-band')]
      .map(r => r.getAttribute('fill')),
    chips: [...svg.querySelectorAll('g.lss-legend[data-kind="lane"]')].map(g =>
      [g.querySelector('text').textContent, g.querySelector('rect').getAttribute('fill')])};
}"""


@pytest.mark.parametrize("slide", ["11-lanes", "deck-page-4"])
def test_a_swimlane_band_takes_its_legend_chips_hue(browser: Any, slide: str) -> None:
    """F-2 (L-12): every swimlane's band is painted in the hue of its own legend chip — the
    lane's ``color`` — on the eleventh swimlane of one slide and on every swimlane of a deck's
    fourth page, where the lanes' INDEX runs past the palette and their colour does not."""
    L = _f2_slides()[slide]
    lanes = L["lanes"]
    assert any(ln["index"] % 6 != ln["color"] % 6 for ln in lanes), "index and colour agree"
    with _served(browser) as page:
        page.evaluate(_PAINT, L)
        got = page.evaluate(_BANDS)
    chips = dict(got["chips"])
    assert set(chips) == {ln["name"] for ln in lanes}
    wrong = [
        f"{ln['name']} (index {ln['index']}, colour {ln['color']}): band {band} chip "
        f"{chips[ln['name']]}"
        for ln, band in zip(lanes, got["bands"], strict=True)
        if band != chips[ln["name"]]
    ]
    assert wrong == []


@cache
def _f2_shaded() -> dict[str, dict[str, Any]]:
    """The F-2 slides with every bar half done (a schedule's task: ``shape`` "task", 50 %, done
    part 0.5): the eleven-swimlane slide and pages 2 and 3 of the fourteen-swimlane deck — page
    2's swimlanes sit at places 0-4 and carry colours 3-7, page 3's colours 7, 8, 9, 0."""

    def half(items: list[op.OnePagerItem]) -> list[op.OnePagerItem]:
        return [replace(i, shape="task", percent=50.0, done_part=0.5) for i in items]

    eleven = op.build_layout(half(_lanes_items(11, 2)), dt.date(2026, 3, 1), "eleven")
    deck = op.deck_json(op.build_deck(half(_lanes_items(14, 14)), dt.date(2026, 3, 1), "fourteen"))
    return {
        "11-lanes": json.loads(json.dumps(layout_json(eleven))),
        "deck-page-2": deck["pages"][1],
        "deck-page-3": deck["pages"][2],
    }


#: By hand, per swimlane (its ``index`` in the list): the hue N of its shaded bars' ``--lane-N``.
#: lead note (LODESTAR 2.10): WAS of its spans' ``--lane-N-done``; a span is one colour in every
#: swimlane now, so what can still come from the wrong place is the bar under it.
#: Colour c takes ``--lane-{c % 10 + 1}`` (LODESTAR 2.8, item 11: the exporters' LANE_PALETTE
#: index), and a swimlane's colour is its index % 10 (``LANE_COLORS``). The mutant R2 takes the
#: PLACE instead. MOVED BY NAME (2.8): WAS the six-hue palette (3, 1, 2, 5, 4, 6), entry c % 6 —
#: "11-lanes" was {0: 3, 1: 1, 2: 2, 3: 5, 4: 4, 5: 6, 6: 3, 7: 1, 8: 2, 9: 5, 10: 3} and
#: "deck-page-2" {3: 5, 4: 4, 5: 6, 6: 3, 7: 1}.
_SPAN_HUES = {
    # place = index 0..10; colour 0..9, 0 → hue colour + 1; index 10: colour 0 → 1. By place the
    # eleventh is 10 % 10 + 1 = 1 too: with ten hues this slide no longer tells place from colour
    # (it did with six) — deck-page-2 below does
    "11-lanes": {0: 1, 1: 2, 2: 3, 3: 4, 4: 5, 5: 6, 6: 7, 7: 8, 8: 9, 9: 10, 10: 1},
    # place 0..4, index = colour 3..7: hue 4..8; by place it would be 1..5 — every swimlane of the
    # page tells them apart
    "deck-page-2": {3: 4, 4: 5, 5: 6, 6: 7, 7: 8},
}


@pytest.mark.parametrize("slide", list(_SPAN_HUES))
def test_a_shaded_bar_takes_its_swimlanes_colour_never_its_place_and_its_span_the_one_look(
    browser: Any, slide: str
) -> None:
    """F-2 for a shaded bar: it is painted in its swimlane's COLOUR — the hue its band and legend
    chip take — and its span in ``--done-part``, on the eleventh swimlane of one slide (colour
    0, place 10) and on page 2 of a deck (colours 3-7 at places 0-4); the hues are written by hand
    (``_SPAN_HUES``), and the page resolves each to its token's colour."""
    L = _f2_shaded()[slide]
    assert {ln["index"]: ln["color"] for ln in L["lanes"]} == {
        "11-lanes": {**{i: i for i in range(10)}, 10: 0},
        "deck-page-2": {i: i for i in range(3, 8)},
    }[slide]
    with _served(browser) as page:
        got = _painted(page, L)
        hues = _SPAN_HUES[slide]
        wrong: list[str] = []
        for p, g in zip(L["items"], got, strict=True):
            n = hues[L["lanes"][p["lane"]]["index"]]
            if p["progress_x"] is None or len(g["spans"]) != 1:
                wrong.append(f"{p['name']}: {len(g['spans'])} spans, progress_x {p['progress_x']}")
                continue
            span = g["spans"][0]
            for part, token in ((g["first"], f"var(--lane-{n})"), (span, "var(--done-part)")):
                if part["fill"] != token or part["ink"] != page.evaluate(_INK, token):
                    said = f"{part['fill']} = {part['ink']}, want {token}"
                    wrong.append(f"{p['name']} (place {p['lane']}): {said}")
    assert wrong == []


#: By hand: the colour of each deck page's FIRST swimlane, and the hue N a key painted from that
#: swimlane would take (``--lane-{c % 10 + 1}``) — never the key's ``--lane-1``. MOVED BY NAME
#: (LODESTAR 2.8, item 11): WAS ``PAL[c % 6]`` (PAL = 3, 1, 2, 5, 4, 6) against ``--viz-3`` —
#: ``{"deck-page-2": (3, 5), "deck-page-3": (7, 1)}``.
_FIRST_LANE = {"deck-page-2": (3, 4), "deck-page-3": (7, 8)}


@pytest.mark.parametrize("slide", list(_FIRST_LANE))
def test_the_progress_key_takes_colour_0_on_a_deck_page_that_starts_with_another(
    browser: Any, slide: str
) -> None:
    """The ``progress`` key on a later page of a deck is the SAME key as on page 1: swimlane
    colour 0's hue (``--lane-1``; ``--viz-3`` until 2.8) and the finished colour — not the hue of
    the page's own first swimlane (page 2 starts with colour 3, page 3 with colour 7; D2p-v2-r2's
    mutant X16 painted the key from that swimlane and kept every slide whose first swimlane is
    colour 0 right)."""
    L = _f2_shaded()[slide]
    colour, other = _FIRST_LANE[slide]
    assert L["lanes"][0]["color"] == colour and other != 1, L["lanes"][0]
    entries = {e["kind"]: e for e in L["legend"]}
    with _served(browser) as page:
        page.evaluate(_PAINT, L)
        got = {g["kind"]: g for g in page.evaluate(_LEGEND)}
    _assert_the_progress_key(entries["progress"], got["progress"])


# ── T8 every text over a finished part reaches WCAG AA ────────────────────────────────────────


def _sweep_pair(browser: Any, view: str, patch: dict[str, tuple[str, str]] | None = None) -> Any:
    from test_lodestar_studio_browser import _SVG_SWEEP, _SVG_SWEEP_BEFORE_2_5

    L = _layouts()["compare"]
    with _served(browser, view="bright" if view == "print" else view, patch=patch) as page:
        page.evaluate(_PAINT, L)
        if view == "print":
            page.emulate_media(media="print")
        over = page.evaluate(
            "() => document.querySelectorAll('#lsSlide text.is-in + text.lss-over').length"
        )
        return over, page.evaluate(_SVG_SWEEP), page.evaluate(_SVG_SWEEP_BEFORE_2_5)


@pytest.mark.parametrize("view", [*VIEWS, "print"])
def test_every_text_over_a_done_span_reaches_wcag_aa(browser: Any, view: str) -> None:
    """The studio's slide sweep (every ``<text>`` and ``<tspan>`` by its own fill; a text inside
    a bar against the bar, its copy over the finished part against that) on the pair's
    Compare slide, in every view and in print: nothing under 4.5:1."""
    over, found, _old = _sweep_pair(browser, view)
    assert over >= 1, "no text inside a shaded bar: the sweep would judge no finished part"
    assert found == []


def test_mutation_a_finished_part_in_the_ink_of_its_letters_is_named(browser: Any) -> None:
    """MUTATION: the finished part painted in its opposite, the ink of every letter over it — the
    label inside the shaded "Long two" bar is named by the sweep; the sweep before
    LODESTAR 2.5 passes the same slide. lead note: RENAMED; it WAS one hue's tone in that hue's own
    inside ink."""
    patch = {
        _SLIDE_JS: (
            'p.x0, px, { fill: "var(--done-part)"',
            'p.x0, px, { fill: "var(--done-opposite)"',
        )
    }
    _over, found, old = _sweep_pair(browser, "console", patch)
    assert any("lss-over 1.00" in f and '"Long two' in f for f in found), found
    assert old == [], old


# ── T9 clip ids ───────────────────────────────────────────────────────────────────────────────

_TWO_HOSTS = r"""(L) => {
  const hosts = ['lsProbeA', 'lsProbeB'].map(id => { const d = document.createElement('div');
    d.id = id; d.style.width = '960px'; document.body.appendChild(d); return d; });
  LSSlide.paint(hosts[0], L); LSSlide.paint(hosts[1], L); LSSlide.paint(hosts[0], L);
  const ids = [...document.querySelectorAll('[id^=lsProbe] clipPath')].map(c => c.id);
  const users = [...document.querySelectorAll('[clip-path]')].map(e => {
    const id = e.getAttribute('clip-path').slice(5, -1), c = document.getElementById(id);
    return !!c && c.closest('svg') === e.closest('svg'); });
  return {ids: ids, users: users, svgs: document.querySelectorAll('svg.lss').length};
}"""


def test_two_paints_never_share_a_clip_id(browser: Any) -> None:
    """Two slides painted on one page and the first painted again (a repaint, as an arrow press
    or a print of every page does): every clip id in the document is unique, and every clipped
    copy names a clip of its OWN slide. lead note: a text over a finished part has clips of its own
    since LODESTAR 2.10, counted on the slide painted once."""
    L = _layouts()["compare"]
    with _served(browser) as page:
        page.evaluate(_PAINT, L)
        texts = page.evaluate(
            "() => document.querySelectorAll('#lsSlide svg text[clip-path]').length"
        )
        got = page.evaluate(_TWO_HOSTS, L)
    per_slide = (
        sum(p["progress_x"] is not None for p in L["items"])
        + sum(p["progress_x"] is not None and p["progress_x"] < p["x1"] for p in L["items"])
        + 1
        + texts
    )  # + the legend's part
    assert got["svgs"] == 3  # the studio's own slide and the two probes
    assert len(got["ids"]) == 2 * per_slide, got["ids"]
    assert len(set(got["ids"])) == len(got["ids"]), got["ids"]
    assert got["users"] and all(got["users"]), got["users"]


# ── T10 LAW 1 ─────────────────────────────────────────────────────────────────────────────────

_LAW1 = r"""() => {
  const svg = document.querySelector('#lsSlide svg');
  return {b: svg.querySelectorAll('b').length, html: svg.outerHTML, text: svg.textContent,
    titles: [...svg.querySelectorAll('title')].map(t => t.textContent),
    labels: [...svg.querySelectorAll('[aria-label]')].map(e => e.getAttribute('aria-label')),
    hidden: [...svg.querySelectorAll('.lss-done-span, .lss-done-mark')]
      .map(e => e.getAttribute('aria-hidden'))};
}"""


@pytest.mark.parametrize("kind", KINDS)
def test_the_marks_reach_the_slide_as_text_only(browser: Any, kind: str) -> None:
    """LAW 1: the five marks ``Area & "Team" <b>'s`` reach the slide as TEXT — no ``<b>`` element
    is made — and the sentinel in an UNSELECTED field reaches no part of it; no ``<title>`` and no
    ``aria-label`` holds a slack run or a done part; every span and mark is aria-hidden.

    LEAD NOTE (anti-weakening, ADR-0564): the marks rode a SELECTED field's value, on the label
    (2.5 / 2.6). LODESTAR 2.7's item 10 takes every extra off the slide, so the layout carries
    that value nowhere (asserted, the inverse guard) and the marks reach the Timeline slide by
    the item's own label (set here in the JSON the painter is handed: the painter's escaping is
    what this test judges); on Compare they still come from the slack target's name."""
    L = _layouts(extras=True)[kind]
    assert MARKS not in json.dumps([[p["label"], p.get("lines")] for p in L["items"]])
    if kind == "timeline":
        L = json.loads(json.dumps(L))
        L["items"][0]["label"] += f" {MARKS}"
    with _served(browser) as page:
        page.evaluate(_PAINT, L)
        got = page.evaluate(_LAW1)
    assert got["b"] == 0
    assert MARKS in got["text"], "the marks are on the slide"
    for form in (SENTINEL, escape(SENTINEL), escape(SENTINEL, _XML), "S1<b>", "S1&lt;b&gt;"):
        assert form not in got["html"] and form not in got["text"], form
    said = got["titles"] + got["labels"]
    runs = [p["slack"] for p in L["items"] if p.get("slack")]
    parts = [repr(p["done_part"]) for p in L["items"] if p.get("done_part") not in (None, 1.0)]
    assert parts or kind == "compare", "the Timeline carries done parts off the grid of 1.0"
    leaks = [s for s in said for w in [*runs, *parts, "DS ", "Shaded"] if w in s]
    assert leaks == []
    assert got["hidden"] and set(got["hidden"]) == {"true"}
    if kind == "compare":
        assert runs and any(MARKS in e["label"] for e in L["legend"] if e["kind"] == "slack")
