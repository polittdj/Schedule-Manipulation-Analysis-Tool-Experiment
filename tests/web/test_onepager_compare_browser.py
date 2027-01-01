"""The One-Pager COMPARE in a real browser (ADR-0465, ADR-0612): the two slots, the painted delta
encoding, the refused stray drop, the four views, the download.

The oracles read the painted SVG — a ghost per prior position, an arrow per moved finish pointing
the way the finish moved, a tag per NEW / REMOVED row, the delta in the summary column — so a
painter that drew the layout wrong fails here even though the layout tests pass.
"""

from __future__ import annotations

import base64
import datetime as dt
import io
import re
import zipfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from schedule_forensics.web.app import SessionState
from web import test_onepager_deck_browser as pj
from web.browser_chrome import chrome_kwargs
from web.marco_kit import fix_clock
from web.onepager_twin import TWIN_ROWS, twin_xlsx

TODAY = dt.date(2026, 9, 1)
VIEWS = ("dark", "bright", "contrast", "console")


def _current() -> tuple[tuple[object, ...], ...]:
    """The twin a month later: two finishes slipped, one pulled in, one row gone, one new."""
    moved: dict[tuple[object, ...], tuple[object, ...]] = {
        ("Flight Manifests", "Boots 1"): ("Flight Manifests", "Boots 1", 46595),
        ("Dallas", "CDR"): ("Dallas", "CDR", 46655),
        ("GRC- (MCaRR-2)", "TRR"): ("GRC- (MCaRR-2)", "TRR", "9/20/2026 - 10/4/2026"),
    }
    kept = [r for r in TWIN_ROWS if r[:2] != ("Crew Life", "MET Testing")]
    return (*(moved.get(r[:2], r) for r in kept), ("Flight Manifests", "Boots 3", "12/1/2028"))


#: A pair with a status column: two rows complete in CURRENT, one reopened, one gone, one new.
PRIOR_D: tuple[tuple[object, ...], ...] = (
    ("Swimlane", "Task", "Date", "Status"),
    ("Alpha", "Design Review", "1/15/2027", "Complete"),
    ("Alpha", "Design Review", "5/15/2027", "Not Started"),
    ("Alpha", "Build", "2/1/2027 - 4/1/2027", "In Progress"),
    (),
    ("Beta", "Reopened", "2/10/2027", "Complete"),
    ("Beta", "Dropped", "1/20/2027", "Complete"),
)
CURRENT_D: tuple[tuple[object, ...], ...] = (
    ("Swimlane", "Task", "Date", "Status"),
    ("Alpha", "Design Review", "1/15/2027", "Complete"),
    ("Alpha", "Design Review", "5/15/2027", "In Progress"),
    ("Alpha", "Build", "2/1/2027 - 4/20/2027", "Complete"),
    (),
    ("Beta", "Reopened", "2/10/2027", "In Progress"),
    ("Beta", "Brand new", "5/1/2027", "Waiting on vendor"),
)


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


def _written(tmp: Path, *books: tuple[str, Any, bool]) -> tuple[Path, Path]:
    """The pair's two workbooks on disk: ``(name, rows, blank rows left out as Excel does)``."""
    out = []
    for name, rows, omit_blank in books:
        out.append(tmp / name)
        out[-1].write_bytes(twin_xlsx(rows, omit_blank=omit_blank))
    return out[0], out[1]


@pytest.fixture
def sheets(tmp_path: Path) -> tuple[Path, Path]:
    return _written(
        tmp_path,
        ("March_baseline.xlsx", TWIN_ROWS, False),
        ("April_update.xlsx", _current(), False),
    )


def _empty() -> SessionState:
    st = SessionState()
    fix_clock(st, TODAY)
    return st


def _put(page: Any, slot: str, path: Path) -> None:
    page.set_input_files(f"#lsFile{slot.capitalize()}", str(path))
    page.wait_for_function("(s) => LSStudio.state().loaded[s] === true", arg=slot)


def _load_both(page: Any, sheets: tuple[Path, Path]) -> None:
    _put(page, "prior", sheets[0])
    _put(page, "current", sheets[1])
    page.wait_for_selector("#lsSlide svg")
    pj.settled(page)


_PAINTED = """() => {
  const q = s => [...document.querySelectorAll('#lsSlide ' + s)], n = s => q(s).length;
  const num = (e, a) => Number(e.getAttribute(a));
  return {
    bars: n('rect.lss-shape:not(.lss-done-span)'), diamonds: n('polygon.lss-shape'),
    ghosts: n('.lss-item .lss-ghost'), ghostDiamonds: n('.lss-item polygon.lss-ghost'),
    arrows: q('.lss-item .lss-move').map(a => ({
      item: a.closest('.lss-item').dataset.status, dx: num(a, 'x2') - num(a, 'x1')})),
    heads: n('.lss-movehead'),
    headsAtEnd: q('.lss-item .lss-movehead').filter(h => {
      const line = h.previousElementSibling;
      const xs = h.getAttribute('points').split(' ').map(p => Number(p.split(',')[0]));
      const x1 = num(line, 'x1'), x2 = num(line, 'x2');
      // the tip sits at the line's END and the head's base lies back toward its start
      return xs[0] === x2 && Math.sign(xs[0] - xs[1]) === Math.sign(x2 - x1);
    }).length,
    deltas: q('.lss-delta').map(t => t.textContent.trim()),
    sums: q('.lss-summary').map(
      g => [...g.querySelectorAll('.lss-sum-text')].map(t => t.textContent).join(' ')),
    badges: q('.lss-badge').map(t => t.textContent),
    statuses: q('.lss-item').map(g => g.dataset.status),
    dd: n('.lss-dd line'), x: num(q('.lss-dd line')[0], 'x1'),
    legend: n('.lss-legend'), lanes: n('g.lss-lane'),
  };
}"""


def test_the_two_slots_upload_and_the_delta_encoding_is_painted(
    browser: Any, sheets: tuple[Path, Path]
) -> None:
    with pj.studio(browser, _empty(), "/onepager-compare") as page:
        assert page.is_visible("#lsSlotPrior") and page.is_visible("#lsSlotCurrent")
        assert not page.locator("#lsSlide svg").count()
        _put(page, "prior", sheets[0])  # the change handler sends the file
        assert "Loaded March_baseline.xlsx" in page.text_content("#lsSlotPrior")
        assert not page.locator("#lsSlide svg").count()  # one list is not a comparison
        _put(page, "current", sheets[1])
        page.wait_for_selector("#lsSlide svg")
        pj.settled(page)
        got = page.evaluate(_PAINTED)
        layout = page.evaluate("() => LSStudio.state().layout")
        # the DATA table holds the compared rows with their delta columns
        page.locator("[data-ls-data]").first.click()
        assert page.is_visible("#lsData")
        rows = page.locator("#lsData table").first.locator("tbody tr")
        assert rows.count() == 17
        assert "+30" in " ".join(rows.all_text_contents())
    assert got["lanes"] == 7 and len(got["sums"]) == 7 and all(got["sums"])
    # 17 rows: 16 current (one of them NEW) + 1 REMOVED. A ghost is drawn only where an item MOVED
    # or left — Boots 1 and CDR (diamond ghosts), TRR (a diamond ghost under its new bar) and the
    # REMOVED MET Testing — 4 ghosts, 3 of them diamonds.
    assert len(got["statuses"]) == 17 and got["ghosts"] == 4 and got["ghostDiamonds"] == 3
    assert got["bars"] + got["diamonds"] == 16
    # three moved finishes: two slips point right, the pull-in points left; every arrow has a head
    slips = [a for a in got["arrows"] if a["item"] == "slipped"]
    pulls = [a for a in got["arrows"] if a["item"] == "pulled in"]
    assert len(slips) == 2 and all(a["dx"] > 0 for a in slips)
    assert len(pulls) == 1 and pulls[0]["dx"] < 0 and got["heads"] == 3 + 2  # + the legend's two
    assert got["headsAtEnd"] == 3  # each item arrow's head sits at the end the finish moved TO
    # the variance is in the CHANGE SUMMARY boxes, one line per changed row, never on a label
    assert got["deltas"] == []
    figures = re.findall(
        r"(Boots 1|TRR|CDR): (?:start [+\u2212]\d+ cal d, )?(?:moved|finish) ([+\u2212]\d+ cal d)",
        " | ".join(got["sums"]),
    )
    assert sorted(figures) == [
        ("Boots 1", "+30 cal d"),
        ("CDR", "\u22127 cal d"),
        ("TRR", "+19 cal d"),
    ]
    assert sorted(got["badges"]) == ["NEW", "REMOVED"]
    # the red line: one piece per stretch the layout's gaps leave, at the layout's x
    assert layout["today_gaps"] and got["dd"] == len(layout["today_gaps"]) + 1
    assert got["x"] == pytest.approx(layout["today_x"]) and got["legend"] == 7 + 7


def test_a_drop_on_a_slot_loads_that_slot_and_a_stray_drop_is_refused(browser: Any) -> None:
    b64 = base64.b64encode(twin_xlsx(TWIN_ROWS)).decode()
    drop = """([b64, target]) => {
      const bytes = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
      const file = new File([bytes], 'dropped list.xlsx', {type: 'application/octet-stream'});
      const dt = new DataTransfer(); dt.items.add(file);
      document.querySelector(target).dispatchEvent(
        new DragEvent('drop', {dataTransfer: dt, bubbles: true, cancelable: true}));
    }"""
    with pj.studio(browser, _empty(), "/onepager-compare") as page:
        # a drop OUTSIDE both slots is refused with the hint — nothing uploads, the page stays put
        page.evaluate(drop, [b64, "body"])
        page.wait_for_timeout(300)
        assert page.is_visible("#lsDropHint")
        assert "never guesses" in page.text_content("#lsDropHint")
        assert "Nothing loaded yet." in page.text_content("#lsSlotPrior")
        assert "Nothing loaded yet." in page.text_content("#lsSlotCurrent")
        # a drop ON the current slot loads the CURRENT list, and only it
        page.evaluate(drop, [b64, "#lsSlotCurrent"])
        page.wait_for_function("() => LSStudio.state().loaded.current === true")
        assert "Loaded dropped list.xlsx" in page.text_content("#lsSlotCurrent")
        assert "Nothing loaded yet." in page.text_content("#lsSlotPrior")
        assert "as the CURRENT list" in page.inner_text("body")


def test_every_view_paints_the_encoding_with_tokens_and_no_errors(
    browser: Any, sheets: tuple[Path, Path]
) -> None:
    seen: dict[str, tuple[str, str, str]] = {}
    with pj.studio(browser, _empty(), "/onepager-compare", size=(1440, 1000)) as page:
        _load_both(page, sheets)
        page.locator("[data-ls-data]").first.click()
        for view in VIEWS:
            page.evaluate("(v) => document.documentElement.setAttribute('data-theme', v)", view)
            got = page.evaluate(
                """() => {
                  const cs = s => getComputedStyle(document.querySelector('#lsSlide ' + s));
                  const edge = g => [...g.querySelectorAll('rect')]
                    .find(r => r.getAttribute('width') === '3');
                  return {
                    lanes: [...document.querySelectorAll('#lsSlide g.lss-lane')]
                      .map(g => getComputedStyle(edge(g)).fill),
                    slip: cs('.lss-item .lss-move.is-slip').stroke,
                    pull: cs('.lss-item .lss-move.is-pull').stroke,
                    ghostFill: cs('.lss-item .lss-ghost').fill,
                    ghostDash: cs('.lss-item .lss-ghost').strokeDasharray,
                    badge: cs('.lss-badge-bg.is-st-new').fill,
                    tableScrolls: getComputedStyle(document.getElementById('lsData')).overflowX,
                    wider: [document.documentElement, document.body,
                            document.getElementById('lsMain')]
                      .filter(e => e.scrollWidth > e.clientWidth + 1).length,
                  };
                }"""
            )
            assert len(set(got["lanes"])) == 7, (view, got["lanes"])
            assert got["slip"] != got["pull"], (view, "a slip and a pull-in must not share a hue")
            assert got["ghostFill"] == "none" and got["ghostDash"] not in ("", "none"), view
            assert got["badge"] not in ("", "none", "rgba(0, 0, 0, 0)"), view
            assert not got["wider"], view
            assert got["tableScrolls"] == "auto", (view, "the DATA tables scroll in their own box")
            seen[view] = (got["slip"], got["pull"], got["badge"])
    assert seen["bright"] != seen["dark"], "a light view resolves different tokens"


def test_the_powerpoint_button_downloads_the_compare_slide(
    browser: Any, sheets: tuple[Path, Path]
) -> None:
    with pj.studio(browser, _empty(), "/onepager-compare") as page:
        _load_both(page, sheets)
        pj.reveal(page, "#lsPptx")
        with page.expect_download() as dl:
            page.click("#lsPptx")
        download = dl.value
        assert download.suggested_filename.endswith(".pptx")
        data = Path(download.path()).read_bytes()
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        slide = zf.read("ppt/slides/slide1.xml").decode()
    assert 'name="Slip: Boots 1"' in slide and 'name="Prior activity: ' in slide


_CHECKS = """() => {
  const q = s => [...document.querySelectorAll('#lsSlide ' + s)];
  const L = LSStudio.state().layout;
  const items = q('.lss-item').map((g, i) => {
    const lane = L.items[i].lane, band = L.lanes[lane];
    const shapes = [...g.querySelectorAll('.lss-shape, .lss-ghost, .lss-done')];
    const solid = g.querySelector('.lss-shape'), disc = g.querySelector('.lss-done');
    const sb = solid && solid.getBBox(), db = disc && disc.getBBox();
    return {
      name: g.querySelector('title').textContent.split(' · ')[0], lane: band.name,
      inLane: shapes.every(e => { const b = e.getBBox();
        return b.y >= band.y0 - 0.01 && b.y + b.height <= band.y1 + 0.01; }),
      done: !!disc, check: !!g.querySelector('.lss-done-check'),
      clear: !disc || db.x + db.width <= sb.x + 0.01 || db.x >= sb.x + sb.width - 0.01,
      discFill: disc ? getComputedStyle(disc).fill : null,
      barFill: solid ? getComputedStyle(solid).fill : null,
      tip: g.querySelector('title').textContent,
    };
  });
  const legend = document.querySelector('#lsSlide .lss-legend[data-kind=done]');
  return {items, count: L.items.length,
    legendDisc: legend ? getComputedStyle(legend.querySelector('.lss-done')).fill : null,
    legendCheck: !!legend && !!legend.querySelector('.lss-done-check')};
}"""


def test_column_d_checks_sit_beside_their_shapes_and_every_task_stays_in_its_lane(
    browser: Any, tmp_path: Path
) -> None:
    pair = _written(tmp_path, ("prior_d.xlsx", PRIOR_D, True), ("current_d.xlsx", CURRENT_D, True))
    expected_lane = {
        "Design Review": "Alpha",
        "Build": "Alpha",
        "Reopened": "Beta",
        "Dropped": "Beta",
        "Brand new": "Beta",
    }
    with pj.studio(browser, _empty(), "/onepager-compare") as page:
        _load_both(page, pair)
        for view in VIEWS:
            page.evaluate("(v) => document.documentElement.setAttribute('data-theme', v)", view)
            got = page.evaluate(_CHECKS)
            assert len(got["items"]) == got["count"] == 6, view
            for item in got["items"]:
                # painted in the swimlane its row names, and wholly inside that band
                assert item["lane"] == expected_lane[item["name"]], item
                assert item["inLane"], (view, item)
                assert item["clear"], (view, "a check drawn on its own bar", item)
                if item["done"]:
                    assert item["check"] and item["discFill"] not in (None, "none", "")
                    assert item["discFill"] != item["barFill"], (view, item)
                    assert "complete (column D)" in item["tip"]
            done = [i for i in got["items"] if i["done"]]
            assert sorted(i["name"] for i in done) == ["Build", "Design Review"]
            # the legend explains the check with the SAME mark, not a lane chip
            assert got["legendCheck"] and got["legendDisc"] == done[0]["discFill"], view
    # an unchanged item's hover says its dates ONCE
    tips = [i["tip"] for i in got["items"] if i["name"] == "Design Review"]
    assert tips and all("prior " not in t and "current " not in t for t in tips), tips


# ── ADR-0545: the CHANGE LOG, with names as long as the operator's ────────────────────────────

_HEAD6 = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
_LONG_LANE = "INTEGRATED PROPULSION AND CRYOGENIC FLUID MANAGEMENT QUALIFICATION CAMPAIGN (STAGE 2)"
_LONG_ITEM = "Integrated vehicle stack qualification test campaign, acoustic and thermal"
_UID_PRIOR: tuple[tuple[object, ...], ...] = (
    _HEAD6,
    (_LONG_LANE, 1, "Stack qualification campaign (acoustic)", "2/1/2027", "4/15/2027", ""),
    (_LONG_LANE, 2, "Ship", "7/15/2027", "7/15/2027", ""),
    ("Dallas", 3, "Lander Campaign", "4/20/2027", "7/15/2027", ""),
)
_UID_CURRENT: tuple[tuple[object, ...], ...] = (
    _HEAD6,
    ("Dallas", 2, "Ship", "8/30/2027", "8/30/2027", ""),
    (_LONG_LANE, 1, _LONG_ITEM, "2/1/2027", "5/20/2027", ""),
    ("Dallas", 3, "Lander Campaign", "4/20/2027", "6/20/2027", ""),
)
_LOG = """() => {
  const box = document.getElementById('lsData'), log = document.getElementById('lsChangeLog');
  const b = box.getBoundingClientRect(), t = log.getBoundingClientRect();
  return {
    rows: [...log.querySelectorAll('tbody tr')].map(tr => [...tr.cells].map(c => c.textContent)),
    inBox: t.left >= b.left - 0.5 && t.right <= b.right + 0.5,
    wider: [...log.querySelectorAll('*')].filter(
      e => e.getBoundingClientRect().right > window.innerWidth + 1).length,
    pageWide: [document.documentElement, document.body, document.getElementById('lsMain')]
      .some(e => e.scrollWidth > e.clientWidth + 1),
    said: box.textContent,
  };
}"""


@pytest.fixture
def uid_sheets(tmp_path: Path) -> tuple[Path, Path]:
    return _written(
        tmp_path, ("prior_uid.xlsx", _UID_PRIOR, True), ("current_uid.xlsx", _UID_CURRENT, True)
    )


def test_the_change_log_lists_every_change_and_fits_the_page_in_every_view(
    browser: Any, uid_sheets: tuple[Path, Path]
) -> None:
    """The Compare page's CHANGE LOG with an 85-character swimlane name and a renamed 74-character
    task: the three changed items, by Unique ID, each with what changed (the rename, the swimlane
    move, both dates) — and in every view the table stays inside its box, nothing in it is wider
    than the viewport and the page does not scroll sideways."""
    with pj.studio(browser, _empty(), "/onepager-compare", size=(1440, 1000)) as page:
        _load_both(page, uid_sheets)
        page.locator("[data-ls-data]").first.click()
        for view in VIEWS:
            page.evaluate("(v) => document.documentElement.setAttribute('data-theme', v)", view)
            got = page.evaluate(_LOG)
            assert {row[2]: row[4] for row in got["rows"]} == {
                "Ship": "swimlane was \u201c"
                + _LONG_LANE
                + "\u201d; moved +46 cal d (7/15/27 to 8/30/27)",
                _LONG_ITEM: "renamed (was \u201cStack qualification campaign (acoustic)\u201d); "
                "finish +35 cal d (4/15/27 to 5/20/27)",
                "Lander Campaign": "finish \u221225 cal d (7/15/27 to 6/20/27)",
            }, view
            assert [row[0] for row in got["rows"]] == ["2", "1", "3"], view  # the list's order
            assert got["inBox"] and got["wider"] == 0 and not got["pageWide"], (view, got)
            assert "change log" in got["said"].lower(), view


def test_mutation_a_change_log_held_on_one_line_is_wider_than_its_box(
    browser: Any, uid_sheets: tuple[Path, Path]
) -> None:
    """MUTATION: the change log under the wide tables' one-line rule — the same measurement names
    the overflow."""
    with pj.studio(browser, _empty(), "/onepager-compare", size=(1440, 1000)) as page:
        _load_both(page, uid_sheets)
        page.locator("[data-ls-data]").first.click()
        page.add_style_tag(content="#lsChangeLog td{white-space:nowrap !important}")
        got = page.evaluate(_LOG)
    assert not got["inBox"] and got["wider"] > 0, got


# ── ADR-0545 (review V2, P2): a legend entry's TEXT carries no stroke ─────────────────────────

_LEGEND_INK = """() => {
  const cs = e => getComputedStyle(e);
  return {
    kinds: LSStudio.state().layout.legend.map(e => e.kind),
    texts: [...document.querySelectorAll('#lsSlide .lss-legend')].map(g => {
      const t = g.querySelector('.lss-legend-text'), s = cs(t);
      return {label: t.textContent, kind: g.dataset.kind, fill: s.fill, stroke: s.stroke,
              dash: s.strokeDasharray};
    }),
    swatches: [...document.querySelectorAll('#lsSlide rect.lss-legend-ghost')].map(r => {
      const s = cs(r);
      return {fill: s.fill, stroke: s.stroke, dash: s.strokeDasharray};
    }),
  };
}"""


def _stroked(got: dict[str, Any]) -> list[tuple[str, str, str]]:
    """The legend entries whose text is painted with a stroke: (label, stroke, dash)."""
    return [(t["label"], t["stroke"], t["dash"]) for t in got["texts"] if t["stroke"] != "none"]


def test_no_legend_entry_writes_its_text_with_a_stroke_in_any_view(
    browser: Any, sheets: tuple[Path, Path]
) -> None:
    """A legend entry's text is plain ink in every view — never outlined, never dashed — while the
    "Prior (ghost)" entry's swatch is the dashed, unfilled outline it explains. (The old page wrote
    that entry's text with its swatch's dashes: they shared a class.)"""
    with pj.studio(browser, _empty(), "/onepager-compare", size=(1440, 1000)) as page:
        _load_both(page, sheets)
        for view in VIEWS:
            page.evaluate("(v) => document.documentElement.setAttribute('data-theme', v)", view)
            got = page.evaluate(_LEGEND_INK)
            # the witness is on the page: the ghost entry
            assert "ghost" in got["kinds"], (view, got)
            assert [t["kind"] for t in got["texts"]] == got["kinds"], (view, got)
            assert _stroked(got) == [], (view, "legend text drawn with a stroke")
            assert all(t["fill"] not in ("", "none") for t in got["texts"]), (view, got["texts"])
            assert got["swatches"], view
            for swatch in got["swatches"]:
                assert swatch["fill"] == "none" and swatch["stroke"] != "none", (view, swatch)
                assert swatch["dash"] not in ("", "none"), (view, swatch)


def test_mutation_the_swatchs_outline_on_its_text_names_the_ghost_entry(
    browser: Any, sheets: tuple[Path, Path]
) -> None:
    """MUTATION: the swatch's own class on the text beside it, in the script as served (what the
    old page did) — the same measurement names the entry, and only it."""
    old = 'class: "lss-legend-text", "font-size": L.legend_pt'
    new = (
        'class: "lss-legend-text" + (e.kind === "ghost" ? " lss-legend-ghost" : ""),'
        ' "font-size": L.legend_pt'
    )
    patch = (("lodestar_slide.js", old, new),)
    with pj.studio(browser, _empty(), "/onepager-compare", patch=patch) as page:
        _load_both(page, sheets)
        stroked = _stroked(page.evaluate(_LEGEND_INK))
    assert [label for label, _stroke, _dash in stroked] == ["Prior (ghost)"], stroked
    assert stroked[0][2] not in ("", "none"), stroked
