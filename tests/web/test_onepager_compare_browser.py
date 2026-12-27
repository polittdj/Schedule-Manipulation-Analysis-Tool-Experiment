"""The One-Pager COMPARE in a real browser (ADR-0465): the two slots, the painted delta encoding,
the refused stray drop, the four themes, the download.

The oracles read the painted SVG — a ghost per prior position, an arrow per moved finish pointing
the way the finish moved, a tag per NEW / REMOVED row, the delta text on the label, the summary
column — so a painter that drew the layout wrong fails here even though the layout tests pass.
Red-first (2026-09-05): before the painter existed the page painted no ``svg.opc-svg``.
"""

from __future__ import annotations

import base64
import datetime as dt
import io
import re
import socket
import threading
import time
import zipfile
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.web.app import SessionState, create_app
from web.browser_chrome import chrome_kwargs
from web.onepager_twin import TWIN_ROWS, twin_xlsx
from web.test_onepager_compare_page import CURRENT_D, CURRENT_ROWS, PRIOR_D

TODAY = dt.date(2026, 9, 1)
THEMES = ("console", "daylight", "apollo", "jarvis")


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


@pytest.fixture(scope="module")
def served() -> Any:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    import uvicorn

    st = SessionState()
    st.onepager_today = TODAY
    app = create_app(st)
    with TestClient(app):
        pass
    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    threading.Thread(target=server.run, daemon=True).start()
    for _ in range(150):
        if server.started:
            break
        time.sleep(0.1)
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True


@pytest.fixture(scope="module")
def browser() -> Any:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


@pytest.fixture(scope="module")
def sheets(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path]:
    d = tmp_path_factory.mktemp("onepager_compare")
    prior, current = d / "March_baseline.xlsx", d / "April_update.xlsx"
    prior.write_bytes(twin_xlsx(TWIN_ROWS))
    current.write_bytes(twin_xlsx(CURRENT_ROWS))
    return prior, current


_PAINTED = """() => {
  const q = s => document.querySelectorAll(s);
  const arrows = [...q('.opc-item .opc-arrow')].map(a => ({
    item: a.closest('.opc-item').dataset.status,
    dx: Number(a.getAttribute('x2')) - Number(a.getAttribute('x1')),
  }));
  return {
    svg: !!document.querySelector('svg.opc-svg'),
    bars: q('.op-bar').length, diamonds: q('.op-diamond').length,
    ghosts: q('.opc-ghost').length, ghostDiamonds: q('.opc-ghost-ms').length,
    arrows, heads: q('.opc-arrow-head').length,
    headsAtEnd: [...q('.opc-item .opc-arrow-head')].filter(h => {
      const line = h.previousElementSibling;
      const pts = h.getAttribute('points').split(' ').map(p => Number(p.split(',')[0]));
      const x1 = Number(line.getAttribute('x1')), x2 = Number(line.getAttribute('x2'));
      // the tip sits at the line's END and the head's base lies back toward its start
      return pts[0] === x2 && Math.sign(pts[0] - pts[1]) === Math.sign(x2 - x1);
    }).length,
    deltas: [...q('.opc-delta')].map(t => t.textContent.trim()),
    sums: [...q('.opc-summary')].map(
      g => [...g.querySelectorAll('.opc-sum-text')].map(t => t.textContent).join(' ')),
    badges: [...q('.opc-badge-text')].map(t => t.textContent),
    statuses: [...q('.opc-item')].map(g => g.dataset.status),
    summaries: q('.opc-summary').length, sumLines: q('.opc-sum-text').length,
    dd: q('.ch-dd line').length, captions: q('.ch-at').length,
    legend: q('.op-legend-item').length, lanes: q('.op-lane-name-bg').length,
  };
}"""


def _load_both(page: Any, served: str, sheets: tuple[Path, Path]) -> None:
    """Load the pair into BOTH slots unconditionally — the served session is shared by the module,
    and another test may have left a different list in a slot."""
    page.goto(served + "/onepager-compare")
    with page.expect_navigation():
        page.set_input_files("#opcFilePrior", str(sheets[0]))
    with page.expect_navigation():
        page.set_input_files("#opcFileCurrent", str(sheets[1]))
    page.wait_for_selector("svg.opc-svg")


def test_the_two_slots_upload_and_the_delta_encoding_is_painted(
    browser: Any, served: str, sheets: tuple[Path, Path]
) -> None:
    page = browser.new_page(viewport={"width": 1400, "height": 900})
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(served + "/onepager-compare")
    assert (
        page.locator("#opcDropPrior").is_visible() and page.locator("#opcDropCurrent").is_visible()
    )
    assert not page.locator("svg.opc-svg").count()
    with page.expect_navigation():
        page.set_input_files("#opcFilePrior", str(sheets[0]))  # the change handler submits the form
    assert "Loaded March_baseline.xlsx" in page.inner_text("#opcSlotPrior")
    assert not page.locator("svg.opc-svg").count()  # one list is not a comparison
    with page.expect_navigation():
        page.set_input_files("#opcFileCurrent", str(sheets[1]))
    page.wait_for_selector("svg.opc-svg")
    got = page.evaluate(_PAINTED)
    assert got["svg"] and got["lanes"] == 7 and got["summaries"] == 7 and got["sumLines"] >= 7
    # 17 rows: 16 current (one of them NEW) + 1 REMOVED. DELIBERATE re-baseline (ADR-0524; the
    # operator: an unchanged task is shown "once with the single date"): a ghost is drawn only
    # where an item MOVED or left — Boots 1 and CDR (diamond ghosts), TRR (a diamond ghost under
    # its new bar) and the REMOVED MET Testing — 4 ghosts, 3 of them diamonds. ADR-0465 drew one
    # under each of the 12 unchanged items as well (16 and 6; its comment said 15).
    assert len(got["statuses"]) == 17 and got["ghosts"] == 4 and got["ghostDiamonds"] == 3
    assert got["bars"] + got["diamonds"] == 16
    # three moved finishes: two slips point right, the pull-in points left; every arrow has a head
    slips = [a for a in got["arrows"] if a["item"] == "slipped"]
    pulls = [a for a in got["arrows"] if a["item"] == "pulled in"]
    assert len(slips) == 2 and all(a["dx"] > 0 for a in slips)
    assert len(pulls) == 1 and pulls[0]["dx"] < 0 and got["heads"] == 3 + 2  # + the legend's two
    assert got["headsAtEnd"] == 3  # each item arrow's head sits at the end the finish moved TO
    # RE-AIMED on purpose (ADR-0545, D3, 2026-11-30): this pinned the three ``.opc-delta`` runs
    # on the labels. The variance is off the labels; the page paints it in the CHANGE SUMMARY
    # boxes, one line per changed row — read there, and COUNTED (three figures, no fewer).
    assert got["deltas"] == []
    # LODESTAR 2.6 (the operator's request of 2026-12-18): a row's START move is written before
    # its finish ("TRR: start +N cal d, finish +19 cal d"; was "TRR: finish +19 cal d, start …")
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
    # RE-AIMED on purpose (ADR-0545, 2026-11-30): ``dd`` pinned ONE line; the red line is now
    # broken at every label it would cross — one piece per stretch the layout's gaps leave.
    gaps = page.evaluate(
        "() => JSON.parse(document.getElementById('opcData').textContent).today_gaps.length"
    )
    assert gaps >= 1 and got["dd"] == gaps + 1
    assert got["captions"] == 2 and got["legend"] == 7 + 7
    # the DD marker is today's line at the layout's x
    x = page.evaluate("() => Number(document.querySelector('.ch-dd line').getAttribute('x1'))")
    lay_x = page.evaluate(
        "() => JSON.parse(document.getElementById('opcData').textContent).today_x"
    )
    assert x == pytest.approx(lay_x)
    # ▦ DATA reveals the compared rows with their delta columns
    page.click("[data-sf-data]")
    assert page.locator(".sf-drawer").is_visible()
    assert page.locator(".opc-table tbody tr").count() == 17
    assert "+30" in page.inner_text(".opc-table")
    assert errors == []
    page.close()


def test_a_drop_on_a_slot_loads_that_slot_and_a_stray_drop_is_refused(
    browser: Any, served: str
) -> None:
    page = browser.new_page(viewport={"width": 1400, "height": 900})
    page.goto(served + "/onepager-compare")
    if page.locator("form.op-clear-form").count():
        with page.expect_navigation():
            page.click("form.op-clear-form button")
    page.wait_for_selector("#opcDropPrior")
    b64 = base64.b64encode(twin_xlsx(TWIN_ROWS)).decode()
    drop = """([b64, target]) => {
      const bytes = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
      const file = new File([bytes], 'dropped list.xlsx', {type: 'application/octet-stream'});
      const dt = new DataTransfer(); dt.items.add(file);
      (target ? document.querySelector(target) : window).dispatchEvent(
        new DragEvent('drop', {dataTransfer: dt, bubbles: true, cancelable: true}));
    }"""
    # a drop OUTSIDE both slots is refused with the hint — nothing uploads, the page stays put
    page.evaluate(drop, [b64, None])
    page.wait_for_timeout(300)
    assert page.locator("#opcHint").is_visible()
    assert "never guesses" in page.inner_text("#opcHint")
    assert "Nothing loaded yet." in page.inner_text("#opcSlotPrior")
    assert "Nothing loaded yet." in page.inner_text("#opcSlotCurrent")
    # a drop ON the current slot loads the CURRENT list, and only it
    with page.expect_navigation():
        page.evaluate(drop, [b64, "#opcDropCurrent"])
    page.wait_for_selector("#opcSlotCurrent")
    assert "Loaded dropped list.xlsx" in page.inner_text("#opcSlotCurrent")
    assert "Nothing loaded yet." in page.inner_text("#opcSlotPrior")
    assert "as the CURRENT list" in page.inner_text("body")
    page.close()


def test_every_theme_paints_the_encoding_with_tokens_and_no_errors(
    browser: Any, served: str, sheets: tuple[Path, Path]
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    _load_both(page, served, sheets)
    seen: dict[str, tuple[str, str, str]] = {}
    for theme in THEMES:
        page.evaluate("(t) => document.documentElement.setAttribute('data-theme', t)", theme)
        got = page.evaluate(
            """() => {
              const cs = e => getComputedStyle(e);
              const lanes = [...document.querySelectorAll('.op-lane-edge')].map(r => cs(r).fill);
              return {
                lanes,
                slip: cs(document.querySelector('.opc-arrow-slip')).stroke,
                pull: cs(document.querySelector('.opc-arrow-pull')).stroke,
                ghostFill: cs(document.querySelector('.opc-ghost')).fill,
                ghostDash: cs(document.querySelector('.opc-ghost')).strokeDasharray,
                badge: cs(document.querySelector('.opc-badge-new')).fill,
                tableScrolls: cs(document.querySelector('.opc-scroll')).overflowX === 'auto',
                wider: [...document.querySelectorAll('body *')].some(
                  e => e.getBoundingClientRect().right > window.innerWidth + 1),
              };
            }"""
        )
        assert len(set(got["lanes"])) == 7, (theme, got["lanes"])
        assert got["slip"] != got["pull"], (theme, "a slip and a pull-in must not share a colour")
        assert got["ghostFill"] == "none" and got["ghostDash"] not in ("", "none"), theme
        assert got["badge"] not in ("", "none", "rgba(0, 0, 0, 0)"), theme
        assert not got["wider"], theme
        assert got["tableScrolls"], (theme, "the summary table must scroll in its own wrapper")
        seen[theme] = (got["slip"], got["pull"], got["badge"])
    assert seen["daylight"] != seen["console"], "a light theme resolves different tokens"
    assert errors == []
    page.close()


def test_the_powerpoint_button_downloads_the_compare_slide(
    browser: Any, served: str, sheets: tuple[Path, Path]
) -> None:
    page = browser.new_page(viewport={"width": 1400, "height": 900})
    _load_both(page, served, sheets)
    page.wait_for_selector("#opcPptx")
    with page.expect_download() as dl:
        page.click("#opcPptx")
    download = dl.value
    assert download.suggested_filename.endswith(".pptx")
    data = Path(download.path()).read_bytes()
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        slide = zf.read("ppt/slides/slide1.xml").decode()
    assert 'name="Slip: Boots 1"' in slide and 'name="Prior activity: ' in slide
    page.close()


@pytest.fixture(scope="module")
def dsheets(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path]:
    d = tmp_path_factory.mktemp("onepager_compare_d")
    prior, current = d / "prior_d.xlsx", d / "current_d.xlsx"
    prior.write_bytes(twin_xlsx(PRIOR_D, omit_blank=True))
    current.write_bytes(twin_xlsx(CURRENT_D, omit_blank=True))
    return prior, current


_CHECKS = """() => {
  const q = s => [...document.querySelectorAll(s)];
  const bands = {};
  q('.op-lane-band').forEach(b => { bands[b.dataset.lane] = b.getBBox(); });
  const items = q('.opc-item').map(g => {
    const band = bands[g.dataset.lane];
    const shapes = [...g.querySelectorAll('.op-bar, .op-diamond, .opc-ghost, .opc-done')];
    const inLane = shapes.every(e => {
      const b = e.getBBox();
      return b.y >= band.y - 0.01 && b.y + b.height <= band.y + band.height + 0.01;
    });
    const solid = g.querySelector('.op-bar, .op-diamond');
    const disc = g.querySelector('.opc-done');
    const sb = solid && solid.getBBox(), db = disc && disc.getBBox();
    return {
      name: g.querySelector('title').textContent.split(' · ')[0],
      lane: Number(g.dataset.lane), inLane,
      done: !!disc, check: !!g.querySelector('.opc-done-check'),
      clear: !disc || db.x + db.width <= sb.x + 0.01 || db.x >= sb.x + sb.width - 0.01,
      discFill: disc ? getComputedStyle(disc).fill : null,
      barFill: solid ? getComputedStyle(solid).fill : null,
      tip: g.querySelector('title').textContent,
    };
  });
  const legend = document.querySelector('.opc-legend-done .opc-done');
  return {items, legendDisc: legend ? getComputedStyle(legend).fill : null,
          legendCheck: !!document.querySelector('.opc-legend-done .opc-done-check')};
}"""


def test_column_d_checks_sit_beside_their_shapes_and_every_task_stays_in_its_lane(
    browser: Any, served: str, dsheets: tuple[Path, Path]
) -> None:
    page = browser.new_page(viewport={"width": 1400, "height": 900})
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    _load_both(page, served, dsheets)
    lay = page.evaluate("() => JSON.parse(document.getElementById('opcData').textContent)")
    expected_lane = {
        "Design Review": "Alpha",
        "Build": "Alpha",
        "Reopened": "Beta",
        "Dropped": "Beta",
        "Brand new": "Beta",
    }
    for theme in THEMES:
        page.evaluate("(t) => document.documentElement.setAttribute('data-theme', t)", theme)
        got = page.evaluate(_CHECKS)
        assert len(got["items"]) == len(lay["items"]) == 6, theme
        for item in got["items"]:
            # painted in the swimlane its row names, and wholly inside that band
            assert lay["lanes"][item["lane"]]["name"] == expected_lane[item["name"]], item
            assert item["inLane"], (theme, item)
            assert item["clear"], (theme, "a check drawn on its own bar", item)
            if item["done"]:
                assert item["check"] and item["discFill"] not in (None, "none", "")
                assert item["discFill"] != item["barFill"], (theme, item)
                assert "complete (column D)" in item["tip"]
        assert sorted(i["name"] for i in got["items"] if i["done"]) == ["Build", "Design Review"]
        # the legend explains the check with the SAME mark, not a lane chip
        assert got["legendCheck"] and got["legendDisc"] == next(
            i["discFill"] for i in got["items"] if i["done"]
        ), theme
    # an unchanged item's hover says its dates ONCE
    tips = [i["tip"] for i in page.evaluate(_CHECKS)["items"] if i["name"] == "Design Review"]
    assert all("prior " not in t and "current " not in t for t in tips), tips
    assert errors == []
    page.close()


# ── ADR-0545: the CHANGE LOG panel, with names as long as the operator's ──────────────────────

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
  const panel = document.getElementById('opcLog'), table = panel.querySelector('table');
  const p = panel.getBoundingClientRect(), t = table.getBoundingClientRect();
  return {
    rows: [...table.querySelectorAll('tbody tr')].map(tr => [...tr.cells].map(c => c.textContent)),
    inPanel: t.left >= p.left - 0.5 && t.right <= p.right + 0.5,
    wider: [...panel.querySelectorAll('*')].filter(
      e => e.getBoundingClientRect().right > window.innerWidth + 1).length,
    pageWide: Math.max(document.documentElement.scrollWidth, document.body.scrollWidth)
      > window.innerWidth + 1,
    heading: panel.querySelector('h2, h3').textContent.trim(),
    excel: !!panel.querySelector('[data-sf-export], .sf-tools a, .sf-tools button'),
  };
}"""


@pytest.fixture(scope="module")
def uid_sheets(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path]:
    d = tmp_path_factory.mktemp("onepager_compare_uid")
    prior, current = d / "prior_uid.xlsx", d / "current_uid.xlsx"
    prior.write_bytes(twin_xlsx(_UID_PRIOR, omit_blank=True))
    current.write_bytes(twin_xlsx(_UID_CURRENT, omit_blank=True))
    return prior, current


def test_the_change_log_panel_lists_every_change_and_fits_the_page_in_every_theme(
    browser: Any, served: str, uid_sheets: tuple[Path, Path]
) -> None:
    """The Compare page's CHANGE LOG with an 85-character swimlane name and a renamed 74-character
    task: the three changed items, each with what changed (the rename by Unique ID, the swimlane
    move, both dates) — and in every theme the table stays inside its panel, nothing in the
    panel is wider than the viewport and the page does not scroll sideways (in the mono view a
    sentence held on one line pushed the table to 1496 px in a 1440-px viewport: found by this
    page's own theme sweep, 2026-11-30). The per-swimlane summary below it is ADR-0465's table:
    it keeps every cell on one line and scrolls in its own wrapper, so it is not judged here."""
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    _load_both(page, served, uid_sheets)
    for theme in THEMES:
        page.evaluate("(t) => document.documentElement.setAttribute('data-theme', t)", theme)
        got = page.evaluate(_LOG)
        changes = {row[2]: row[4] for row in got["rows"]}
        assert changes == {
            "Ship": "swimlane was \u201c"
            + _LONG_LANE
            + "\u201d; moved +46 cal d (7/15/27 to 8/30/27)",
            _LONG_ITEM: "renamed (was \u201cStack qualification campaign (acoustic)\u201d); "
            "finish +35 cal d (4/15/27 to 5/20/27)",
            "Lander Campaign": "finish \u221225 cal d (7/15/27 to 6/20/27)",
        }, theme
        assert [row[0] for row in got["rows"]] == ["2", "1", "3"], theme  # by Unique ID
        assert got["inPanel"] and got["wider"] == 0 and not got["pageWide"], (theme, got)
        assert got["heading"].lower() == "change log" and got["excel"], (theme, got)
    assert errors == []
    page.close()


def test_mutation_a_change_log_held_on_one_line_is_wider_than_the_page(
    browser: Any, served: str, uid_sheets: tuple[Path, Path]
) -> None:
    """MUTATION: the change log under the other tables' one-line rule again (the sheet's own
    rule for it removed in the page) — the same measurement names the overflow."""
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    _load_both(page, served, uid_sheets)
    page.add_style_tag(content=".opc-log-table td{white-space:nowrap !important}")
    page.evaluate("() => document.documentElement.setAttribute('data-theme', 'apollo')")
    got = page.evaluate(_LOG)
    page.close()
    assert not got["inPanel"] and got["wider"] > 0, got


# ── ADR-0545 (review V2, P2): a legend entry's TEXT carries no stroke ─────────────────────────

_LEGEND_INK = """() => {
  const cs = e => getComputedStyle(e);
  const L = JSON.parse(document.getElementById('opcData').textContent);
  return {
    kinds: L.legend.map(e => e.kind),
    texts: [...document.querySelectorAll('.op-legend-item')].map(g => {
      const t = g.querySelector('text'), s = cs(t);
      return {label: t.textContent, group: g.getAttribute('class'), fill: s.fill,
              stroke: s.stroke, dash: s.strokeDasharray};
    }),
    swatches: [...document.querySelectorAll('rect.opc-legend-ghost')].map(r => {
      const s = cs(r);
      return {fill: s.fill, stroke: s.stroke, dash: s.strokeDasharray};
    }),
  };
}"""
#: Take the sheet's rule for a legend entry's text OUT of the loaded stylesheets (the mutation
#: twin) — and say how many rules went, so a renamed selector cannot leave the twin inert.
_DROP_LEGEND_TEXT_RULE = """() => {
  let gone = 0;
  for (const sheet of document.styleSheets) {
    let rules;
    try { rules = sheet.cssRules; } catch (e) { continue; }
    for (let i = rules.length - 1; i >= 0; i--) {
      if (rules[i].selectorText === '.op-legend-item text') { sheet.deleteRule(i); gone++; }
    }
  }
  return gone;
}"""


def _stroked(got: dict[str, Any]) -> list[tuple[str, str, str]]:
    """The legend entries whose text is painted with a stroke: (label, stroke, dash)."""
    return [(t["label"], t["stroke"], t["dash"]) for t in got["texts"] if t["stroke"] != "none"]


def test_no_legend_entry_writes_its_text_with_a_stroke_in_any_theme(
    browser: Any, served: str, sheets: tuple[Path, Path]
) -> None:
    """A legend entry's text is plain ink in every theme — never outlined, never dashed. Review
    V2's P2 (2026-12-01, ADR-0545): the entry's group is classed ``opc-legend-<kind>``, and for
    the kind ``ghost`` that is the dashed SWATCH's own rule — so "Prior (ghost)" was written
    with the swatch's dashed outline (the muted token, width .7, dash 1.6 1.1).
    The swatch keeps its dashed outline: that is the encoding the entry explains.
    RED FIRST on eeb852f8, the first theme: ``('console', 'legend text drawn with a stroke')``
    — ``[('Prior (ghost)', 'rgb(130, 149, 171)', '1.6px, 1.1px')]``."""
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    _load_both(page, served, sheets)
    for theme in THEMES:
        page.evaluate("(t) => document.documentElement.setAttribute('data-theme', t)", theme)
        got = page.evaluate(_LEGEND_INK)
        # the witness is on the page: the ghost entry, its group carrying the swatch's class
        assert "ghost" in got["kinds"] and len(got["texts"]) == len(got["kinds"]), (theme, got)
        assert any("opc-legend-ghost" in t["group"].split() for t in got["texts"]), (theme, got)
        assert _stroked(got) == [], (theme, "legend text drawn with a stroke")
        assert all(t["fill"] not in ("", "none") for t in got["texts"]), (theme, got["texts"])
        # ...and the swatch is still the dashed, unfilled outline of a PRIOR position
        assert got["swatches"], theme
        for swatch in got["swatches"]:
            assert swatch["fill"] == "none" and swatch["stroke"] != "none", (theme, swatch)
            assert swatch["dash"] not in ("", "none"), (theme, swatch)
    assert errors == []
    page.close()


def test_mutation_the_legend_text_rule_removed_names_the_dashed_ghost_entry(
    browser: Any, served: str, sheets: tuple[Path, Path]
) -> None:
    """MUTATION: the sheet's rule for a legend entry's text taken out of the loaded page — the
    same measurement names the one entry whose group shares the swatch's class, and only it."""
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    _load_both(page, served, sheets)
    assert page.evaluate(_DROP_LEGEND_TEXT_RULE) == 1, "the rule under test is not in the sheet"
    got = page.evaluate(_LEGEND_INK)
    page.close()
    stroked = _stroked(got)
    assert [label for label, _stroke, _dash in stroked] == ["Prior (ghost)"], stroked
    assert stroked[0][2] not in ("", "none"), stroked
