"""Draw Marco's icon: his head on a rounded square, at every size a desktop asks for.

Usage (from the repo root)::

    python tools/lodestar/build_icon.py            # (re)write web/static/lodestar.ico

The picture is the program's own drawing of him (``web/lodestar_marco.py``): his whole head at 256,
128 and 64 pixels, and the header's small one at 32 and 16, where the whole head would smear. It is
committed as ``web/static/lodestar.ico`` (a Windows icon of PNG frames, the shape of the shipped
favicon), which the program serves as its favicon and copies for its Desktop shortcut
(``desktop_icon.py``); ``tests/desktop/test_marco_icon_browser.py`` holds it to a fresh drawing.

A developer's tool. It is in no archive, and nothing the program runs imports it: Chromium, through
Playwright, turns the drawing into pixels.
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from schedule_forensics.web import lodestar_marco  # noqa: E402

OUT = ROOT / "src" / "schedule_forensics" / "web" / "static" / "lodestar.ico"
SIZES = (256, 128, 64, 32, 16)
#: From this size up the icon is his whole head; below it, the header's small one.
WHOLE = 48
#: Chromium where this project's containers keep it; elsewhere Playwright's own.
CHROMIUM = Path("/opt/pw-browsers/chromium")


def drawing(size: int) -> str:
    """The icon at ``size``, as SVG."""
    if size < WHOLE:
        return lodestar_marco.head()
    return (
        f'<svg viewBox="0 0 256 256">{lodestar_marco.DEFS}<defs><linearGradient id="bg" x1="0" '
        'y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffd47a"/><stop offset="1" '
        'stop-color="#f0a02c"/></linearGradient></defs><rect x="6" y="6" width="244" height="244" '
        'rx="54" fill="url(#bg)" stroke="#132a4c" stroke-width="7"/>'
        f'<g transform="translate(-181 -11) scale(.586)">{lodestar_marco.HEAD}</g></svg>'
    )


def frames(browser: Any) -> dict[int, bytes]:
    """``size -> PNG``, drawn now."""
    out = {}
    for size in SIZES:
        page = browser.new_page(viewport={"width": size, "height": size})
        style = f"body{{margin:0}}svg{{display:block;width:{size}px;height:{size}px}}"
        page.set_content(f"<!doctype html><style>{style}</style>{drawing(size)}")
        out[size] = page.screenshot(omit_background=True)
        page.close()
    return out


def ico(pngs: dict[int, bytes]) -> bytes:
    """A Windows icon holding ``pngs``, largest first."""
    head = b"\x00\x00\x01\x00" + struct.pack("<H", len(pngs))
    offset, entries = 6 + 16 * len(pngs), b""
    for size, png in pngs.items():
        entries += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(png), offset)
        offset += len(png)
    return head + entries + b"".join(pngs.values())


def main() -> int:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(CHROMIUM) if CHROMIUM.exists() else None)
        data = ico(frames(browser))
        browser.close()
    OUT.write_bytes(data)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(data):,} bytes, {len(SIZES)} sizes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
