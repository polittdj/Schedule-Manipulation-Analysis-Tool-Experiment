"""Marco's icon is his drawing (ADR-0597): ``web/static/lodestar.ico`` — the favicon, and the picture
of the Desktop shortcut — is what ``tools/lodestar/build_icon.py`` draws now, size by size.

The two are compared as pictures, not as bytes: another build of Chromium smooths an edge, or packs
a PNG, in its own way. How far that ruler lets a picture drift is shown every run, on the same icon
with one part of him taken off."""

from __future__ import annotations

import base64
import importlib.util
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from schedule_forensics import desktop_icon as di
from web.browser_chrome import chrome_kwargs

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def tool() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "build_icon", ROOT / "tools" / "lodestar" / "build_icon.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


#: Two PNGs drawn on two canvases: the mean distance of their pixels (0-255 a channel, alpha too),
#: the share of pixels far apart, the mean distance in the worst of 16 x 16 fields (a part of him
#: that is not there is a whole field), and the first one's alpha in its corner and its middle.
_APART = """async (urls) => {
  const [a, b] = await Promise.all(urls.map(async (u) => {
    const i = new Image(); i.src = u; await i.decode();
    const c = document.createElement('canvas'); c.width = i.width; c.height = i.height;
    const x = c.getContext('2d'); x.drawImage(i, 0, 0); return x.getImageData(0, 0, i.width, i.height); }));
  let sum = 0, far = 0;
  const cell = a.width / 16, field = new Float64Array(256);
  for (let p = 0; p < a.data.length; p += 4) {
    let most = 0;
    for (let k = 0; k < 4; k++) { const d = Math.abs(a.data[p + k] - b.data[p + k]); sum += d; most = Math.max(most, d); }
    const q = p / 4, at = Math.floor((q % a.width) / cell) + 16 * Math.floor(Math.floor(q / a.width) / cell);
    for (let k = 0; k < 4; k++) field[at] += Math.abs(a.data[p + k] - b.data[p + k]);
    far += most > 60;
  }
  const mid = 4 * (a.width * (a.height >> 1) + (a.width >> 1));
  return { mean: sum / a.data.length, far: far / (a.data.length / 4), size: a.width,
    worst: Math.max(...field) / (4 * cell * cell), corner: a.data[3], middle: a.data[mid + 3] };
}"""


#: How far one field of the icon may drift where another Chromium smooths its edges.
WORST_FIELD = 16


def _apart(browser: Any, one: bytes, other: bytes) -> dict[str, float]:
    page = browser.new_page()
    urls = ["data:image/png;base64," + base64.b64encode(b).decode() for b in (one, other)]
    got: dict[str, float] = page.evaluate(_APART, urls)
    page.close()
    return got


def _same(got: dict[str, float]) -> bool:
    # below 64 pixels a field is a pixel or two of edge: only the whole picture is asked there
    return (
        got["mean"] < 2.5 and got["far"] < 0.02 and (got["size"] < 64 or got["worst"] < WORST_FIELD)
    )


def test_the_shipped_icon_is_the_drawing(tool: ModuleType, browser: Any) -> None:
    shipped = di.ico_frames(di.lodestar_icon_bytes())
    drawn = tool.frames(browser)
    assert sorted(shipped) == sorted(drawn) == [16, 32, 64, 128, 256]
    for size, png in shipped.items():
        got = _apart(browser, png, drawn[size])
        assert _same(got), f"the shipped {size}-pixel icon is stale — run {tool.__file__}: {got}"
        assert got["corner"] == 0 and got["middle"] == 255  # round corners: nothing is there
    assert tool.ico(drawn)[:6] == di.lodestar_icon_bytes()[:6]


def test_mutation_a_marco_with_a_part_missing_is_not_the_icon(
    tool: ModuleType, browser: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: his cap off the whole head, his eyes out of the small one — at every size the same
    ruler says that the shipped icon is another picture."""
    marco = tool.lodestar_marco
    whole = marco.HEAD.split('<g class="m-cap">')
    small = marco.head().split("<ellipse")
    assert len(whole) == 2 and len(small) == 3
    monkeypatch.setattr(marco, "HEAD", whole[0] + "</g>")
    monkeypatch.setattr(marco, "head", lambda: small[0] + "</svg>")
    shipped, drawn = di.ico_frames(di.lodestar_icon_bytes()), tool.frames(browser)
    close = [size for size, png in shipped.items() if _same(_apart(browser, png, drawn[size]))]
    assert close == []


def test_mutation_a_marco_with_no_smile_is_not_the_icon(
    tool: ModuleType, browser: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION (the last reviewer's): his smile alone taken off, less than a hundredth of the
    picture — at each size that shows it, the ruler's worst field says so."""
    marco = tool.lodestar_marco
    start = marco.HEAD.index('<path class="m-smile"')
    end = marco.HEAD.index("/>", start) + 2
    monkeypatch.setattr(marco, "HEAD", marco.HEAD[:start] + marco.HEAD[end:])
    shipped, drawn = di.ico_frames(di.lodestar_icon_bytes()), tool.frames(browser)
    for size in (256, 128, 64):
        got = _apart(browser, shipped[size], drawn[size])
        assert got["mean"] < 2.5 and not _same(got), (size, got)
