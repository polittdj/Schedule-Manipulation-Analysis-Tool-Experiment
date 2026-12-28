"""ADR-0562, the measured-box half: the naming of the settings the Java lookup passed over is
on the page, whole and inside its box, in every theme — and a long setting never widens the page.

``test_upload_passed_over.py`` pins the TEXT. This module measures what the operator SEES, in a
real chromium, after an upload through the page's own ``#fileInput`` (``home.js`` posts, then
navigates to the dashboard, where the flash renders). Its input is the hardest one the naming can
carry: a ``JAVA_HOME`` of 240 characters with no space in it, one word wider than the row.

Seen red first, measured in all four themes:

* on ``main`` + #746 before ADR-0562 — no naming row at all (the reason was cut at 160 characters);
* with ADR-0562's rows but without its one CSS line (``.notice`` gained ``overflow-wrap:
  break-word``) — the naming row was there and its text ran out of its box: the document grew to
  1,892-2,327 px wide on a 1,280 px viewport, so the whole page scrolled sideways.

The row's "Show the full reason" disclosure is measured too: closed, its text is not shown
(``checkVisibility()`` — this chromium keeps a closed text's laid-out box, 840 x 139 px, so a box
count cannot tell) and the disclosure is no taller than its summary line; opened from the KEYBOARD
(focus, Enter — no mouse), the whole reason is shown inside the row's box, and the page is no wider
than the viewport.

On ``main`` alone (no #746) the product names nothing, so this stays red until #746 merges.
"""

from __future__ import annotations

import os
import socket
import threading
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from schedule_forensics.importers import mpp_mpxj
from schedule_forensics.web.app import SessionState, create_app
from web.browser_chrome import chrome_kwargs

posix_only = pytest.mark.skipif(os.name != "posix", reason="the Java-less machine is POSIX-built")

THEMES = ("console", "daylight", "apollo", "jarvis")

#: One word wider than the row: the hardest thing the naming can carry.
LONG = "x" * 240

#: ADR-0556 decision 5's naming, written out, for ``JAVA_HOME`` = :data:`LONG`.
NAMING = (
    f"Passed over: JAVA_HOME ({LONG}); PATH (bin, an empty entry, .); LOCALAPPDATA (appdata) — "
    "each names a folder by a path that is not a full path on this system, which would be read "
    "from whatever folder the tool was started in. Give the full path."
)

_MEASURE = r"""
() => {
  const probe = document.createElement('span');
  probe.style.color = 'var(--bad)';
  document.body.appendChild(probe);
  const bad = getComputedStyle(probe).color;
  probe.remove();
  const rows = [...document.querySelectorAll('.notice.err')].map(el => {
    const box = el.getBoundingClientRect();
    const range = document.createRange();
    range.selectNodeContents(el);
    const ink = range.getBoundingClientRect();
    return {text: el.textContent, left: box.left, right: box.right, top: box.top,
            bottom: box.bottom, inkLeft: ink.left, inkRight: ink.right, inkTop: ink.top,
            inkBottom: ink.bottom, color: getComputedStyle(el).color};
  });
  return {theme: document.documentElement.dataset.theme || '', viewport: window.innerWidth,
          documentWidth: document.documentElement.scrollWidth, bad, rows};
}
"""


_DISCLOSURE = r"""
() => {
  const details = document.querySelector('.notice.err details.explainer');
  const text = details.querySelector('p');
  const row = details.closest('.notice');
  const box = row.getBoundingClientRect();
  const range = document.createRange();
  range.selectNodeContents(text);
  const ink = range.getBoundingClientRect();
  // checkVisibility(), not a box count: this chromium keeps the closed text's laid-out box
  // (840 x 139 px, measured) while painting none of it; the disclosure's own height is the space
  return {open: details.open, shown: text.checkVisibility(), text: text.innerText,
          height: details.getBoundingClientRect().height,
          focused: document.activeElement === details.querySelector('summary'),
          left: box.left, right: box.right, bottom: box.bottom, inkLeft: ink.left,
          inkRight: ink.right, inkBottom: ink.bottom, viewport: window.innerWidth,
          documentWidth: document.documentElement.scrollWidth};
}
"""


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    launched = pw.chromium.launch(**chrome_kwargs())
    yield launched
    launched.close()
    pw.stop()


@pytest.fixture
def no_java(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The machine of ``test_upload_passed_over.py`` — no Java anywhere, none of this host's JDKs —
    with the three relative settings of ADR-0556 decision 5, ``JAVA_HOME`` being :data:`LONG`. The
    server below runs in this process, so it sees exactly this machine."""
    for name in ("SF_JAVA", "JAVA_HOME", "LOCALAPPDATA", "SF_MPXJ_HOME", "_JAVA_OPTIONS"):
        monkeypatch.delenv(name, raising=False)
    converter = tmp_path / "repo" / "tools" / "mpxj"
    (converter / "classes").mkdir(parents=True)
    (converter / "classes" / "MpxjToMspdi.class").write_bytes(b"\xca\xfe\xba\xbe")
    (converter / "lib").mkdir()
    (converter / "lib" / "mpxj.jar").write_bytes(b"PK\x05\x06" + b"\x00" * 18)
    (tmp_path / "repo" / "pyproject.toml").write_text("[project]\nname = 'x'\n", encoding="utf-8")
    importers = tmp_path / "repo" / "src" / "schedule_forensics" / "importers"
    importers.mkdir(parents=True)
    monkeypatch.setattr(mpp_mpxj, "__file__", str(importers / "mpp_mpxj.py"))
    nothing = tmp_path / "nothing-on-the-path"
    nothing.mkdir()
    monkeypatch.setattr(mpp_mpxj, "_POSIX_JAVA_GLOBS", ())
    started_in = tmp_path / "started-in"
    started_in.mkdir()
    for path in tmp_path.rglob("*"):
        if not path.is_symlink():
            path.chmod(0o755 if path.is_dir() else path.stat().st_mode & 0o7755)
    monkeypatch.chdir(started_in)
    monkeypatch.setenv("JAVA_HOME", LONG)
    monkeypatch.setenv("LOCALAPPDATA", "appdata")
    monkeypatch.setenv("PATH", os.pathsep.join(["bin", str(nothing), "", ".", "bin"]))


@pytest.fixture
def served(no_java: None) -> Iterator[str]:
    import uvicorn

    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = int(sock.getsockname()[1])
    sock.close()
    server = uvicorn.Server(
        uvicorn.Config(create_app(SessionState()), host="127.0.0.1", port=port, log_level="error")
    )
    threading.Thread(target=server.run, daemon=True).start()
    for _ in range(150):
        if server.started:
            break
        time.sleep(0.1)
    assert server.started
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True


@posix_only
@pytest.mark.parametrize("theme", THEMES)
def test_the_naming_is_whole_and_inside_its_box(browser: Any, served: str, theme: str) -> None:
    context = browser.new_context(viewport={"width": 1280, "height": 900})
    context.add_init_script(f"localStorage.setItem('sf-theme', '{theme}');")
    page = context.new_page()
    page_errors: list[str] = []
    page.on("pageerror", lambda exc: page_errors.append(str(exc)))
    page.goto(f"{served}/", wait_until="load")
    with page.expect_navigation(wait_until="load", timeout=60000):
        page.set_input_files(
            "#fileInput",
            [{"name": "Plan.mpp", "mimeType": "application/octet-stream", "buffer": b"\x00"}],
        )
    seen = page.evaluate(_MEASURE)
    disclosures = page.locator(".notice.err details.explainer > summary")
    count = disclosures.count()
    closed = page.evaluate(_DISCLOSURE) if count else None
    if count:
        disclosures.first.focus()
        page.keyboard.press("Enter")
    opened = page.evaluate(_DISCLOSURE) if count else None
    context.close()
    assert seen["theme"] == theme and not page_errors
    named = [row for row in seen["rows"] if row["text"].startswith("Passed over: ")]
    assert [row["text"] for row in named] == [NAMING], (
        "no whole 'Passed over:' row on the page: the reason carries one only from ADR-0556 (#746) "
        "on, and the page shows it only from ADR-0562 on — on a tree without #746, merge it first"
    )
    row = named[0]
    assert row["color"] == seen["bad"]  # the error role's token, as every error row
    assert row["inkLeft"] >= row["left"] - 0.5 and row["inkRight"] <= row["right"] + 0.5, (
        f"the naming's text runs out of its box: ink {row['inkLeft']:.0f}-"
        f"{row['inkRight']:.0f} px, box {row['left']:.0f}-{row['right']:.0f} px"
    )
    assert row["inkBottom"] <= row["bottom"] + 0.5
    assert row["left"] >= 0 and row["right"] <= seen["viewport"]
    assert seen["documentWidth"] <= seen["viewport"], (
        f"the page is {seen['documentWidth']} px wide on a {seen['viewport']} px viewport"
    )
    assert count == 1 and closed is not None and opened is not None, "no 'Show the full reason'"
    assert not closed["open"] and not closed["shown"], "the whole reason is shown before asked"
    assert closed["height"] < opened["height"], "the closed disclosure holds the reason's space"
    assert opened["open"] and opened["focused"] and opened["shown"], "Enter did not open it"
    assert opened["text"] == f"{mpp_mpxj._NO_JAVA_REASON} {NAMING}"
    assert opened["inkLeft"] >= opened["left"] - 0.5
    assert opened["inkRight"] <= opened["right"] + 0.5, (
        f"the whole reason runs out of its row: ink to {opened['inkRight']:.0f} px, "
        f"row to {opened['right']:.0f} px"
    )
    assert opened["inkBottom"] <= opened["bottom"] + 0.5
    assert opened["documentWidth"] <= opened["viewport"]
