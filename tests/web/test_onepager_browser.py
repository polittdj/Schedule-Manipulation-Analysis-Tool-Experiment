"""The One-Pager in a real browser: the drop zone, the painted slide, the four views, the
download (ADR-0446, ADR-0612). The same twin workbook the unit tests use is put through the page."""

from __future__ import annotations

import base64
import datetime as dt
import io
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


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


@pytest.fixture(scope="module")
def twin_path(tmp_path_factory: pytest.TempPathFactory) -> Path:
    p = tmp_path_factory.mktemp("onepager") / "Politte_PowerPoint_FINAL.xlsx"
    p.write_bytes(twin_xlsx(TWIN_ROWS))
    return p


def _empty() -> SessionState:
    st = SessionState()
    fix_clock(st, TODAY)
    return st


def _loaded(page: Any) -> None:
    page.wait_for_function("() => LSStudio.state().layout !== null")
    pj.settled(page)


_PAINTED = """() => {
  const n = (s) => document.querySelectorAll('#lsSlide ' + s).length;
  const shown = (s) => [...document.querySelectorAll(s)].filter(e => e.checkVisibility()).length;
  return {bars: n('rect.lss-shape:not(.lss-done-span)'), diamonds: n('polygon.lss-shape'),
    labels: n('text.lss-label'), dd: n('.lss-dd line'), months: n('.lss-month-line'),
    legend: n('.lss-legend'), lanes: n('g.lss-lane'), rows: shown('#lsData tbody tr')};
}"""


def test_the_picker_uploads_and_the_slide_is_painted(browser: Any, twin_path: Path) -> None:
    with pj.studio(browser, _empty()) as page:
        assert page.locator("#lsFile").count() == 1 and not page.locator("#lsSlide svg").count()
        page.set_input_files("#lsFile", str(twin_path))  # the change handler sends the file
        _loaded(page)
        got = page.evaluate(_PAINTED)
        layout = page.evaluate("() => LSStudio.state().layout")
        # the red line is broken where it would cross a label or a timescale label: one piece per
        # stretch the layout's ``today_gaps`` leave, so the count is read off the layout
        gaps = len(layout["today_gaps"])
        assert gaps >= 1
        assert got == {
            "bars": 10,
            "diamonds": 6,
            "labels": 16,
            "dd": gaps + 1,
            "months": 35,
            "legend": 3 + 7,
            "lanes": 7,
            "rows": 0,
        }, got
        # the data-date marker spans header + lanes at the layout's x
        x = page.evaluate(
            "() => +document.querySelector('#lsSlide .lss-dd line').getAttribute('x1')"
        )
        assert x == pytest.approx(layout["today_x"])
        # the DATA table shows the parsed rows, and its button says so
        button = page.locator("[data-ls-data]").first
        assert page.is_hidden("#lsData") and button.get_attribute("aria-pressed") == "false"
        button.click()
        assert page.is_visible("#lsData") and page.evaluate(_PAINTED)["rows"] == 16
        assert page.locator("[data-ls-data]").first.get_attribute("aria-pressed") == "true"


def test_drag_and_drop_anywhere_on_the_page_loads_the_list(browser: Any) -> None:
    b64 = base64.b64encode(twin_xlsx(TWIN_ROWS)).decode()
    with pj.studio(browser, _empty()) as page:
        page.evaluate(
            """(b64) => {
              const bytes = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
              const file = new File([bytes], 'dropped list.xlsx',
                                    {type: 'application/octet-stream'});
              const dt = new DataTransfer(); dt.items.add(file);
              document.body.dispatchEvent(new DragEvent('drop',
                {dataTransfer: dt, bubbles: true, cancelable: true}));
            }""",
            b64,
        )
        _loaded(page)
        assert "Loaded 16 item(s) from dropped list.xlsx" in page.inner_text("body")
        assert "dropped list" in page.evaluate("() => LSStudio.state().layout.title")


def test_every_view_resolves_the_lane_tokens_to_distinct_colours(
    browser: Any, twin_path: Path
) -> None:
    edges = """() => [...document.querySelectorAll('#lsSlide g.lss-lane')].map(g =>
      getComputedStyle([...g.querySelectorAll('rect')].find(r => r.getAttribute('width') === '3'))
        .fill)"""
    grounds: dict[str, str] = {}
    with pj.studio(browser, _empty()) as page:
        page.set_input_files("#lsFile", str(twin_path))
        _loaded(page)
        for view in VIEWS:
            page.evaluate("(v) => document.documentElement.setAttribute('data-theme', v)", view)
            fills = page.evaluate(edges)
            assert len(fills) == 7, (view, fills)
            assert all(f not in ("", "none", "rgba(0, 0, 0, 0)") for f in fills), (view, fills)
            assert len(set(fills)) == 7, (view, "every swimlane must get its own hue", fills)
            ground = page.evaluate(
                "() => getComputedStyle(document.querySelector('#lsSlide .lss-bg')).fill"
            )
            assert ground not in ("", "none"), view
            grounds[view] = ground
    assert len(set(grounds.values())) == len(VIEWS), ("the view did not change", grounds)


def test_the_powerpoint_button_downloads_the_slide(browser: Any, twin_path: Path) -> None:
    with pj.studio(browser, _empty()) as page:
        page.set_input_files("#lsFile", str(twin_path))
        _loaded(page)
        pj.reveal(page, "#lsPptx")
        with page.expect_download() as dl:
            page.click("#lsPptx")
        download = dl.value
        assert download.suggested_filename.endswith(".pptx")
        data = Path(download.path()).read_bytes()
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        assert "ppt/slides/slide1.xml" in zf.namelist()


#: Widths of the window the header is read at: its breakpoint (1000 px) and both sides of it.
WIDTHS = (360, 600, 768, 900, 1000, 1010, 1024, 1100, 1200, 1280, 1320, 1366, 1440, 1920)
_IN_SIGHT = """(s) => {
  const e = document.querySelector(s), r = e.getBoundingClientRect();
  const hit = document.elementFromPoint((r.left + r.right) / 2, (r.top + r.bottom) / 2);
  return r.width > 0 && r.left >= 0 && r.top >= 0 && r.right <= innerWidth
    && r.bottom <= innerHeight && !!hit && e.contains(hit);
}"""


@pytest.mark.parametrize("path", ["/onepager", "/onepager-compare"])
def test_the_way_back_and_the_way_to_the_marking_are_in_sight_at_every_width(
    browser: Any, path: str
) -> None:
    """The two links only POLARIS² puts in Marco's header — back to POLARIS², and AI Settings,
    where the marking is set — are whole inside the window at every width (Marco's own header
    holds its marking switch to the same: ``test_lodestar_header_browser.py``)."""
    cut = []
    with pj.studio(browser, _empty(), path) as page:
        for width in WIDTHS:
            page.set_viewport_size({"width": width, "height": 720})
            cut += [
                (w, width) for w in ("#lsBack", "#lsMarkingAt") if not page.evaluate(_IN_SIGHT, w)
            ]
    assert cut == []
