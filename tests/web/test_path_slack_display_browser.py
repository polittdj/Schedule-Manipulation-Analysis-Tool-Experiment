"""ADR-0554 in a REAL browser: the /path grid's "Slack (d)" column renders each activity's driving
slack to two decimals -- never the whole days ``int()`` left of it -- and a slack under one day
below zero is not rendered as 0.

``tests/web/test_path_slack_display.py`` pins the payload and ``tests/parity/
test_ssi_path_page_slack.py`` pins it to SSI; this module pins what the grid SHOWS, because a
payload is not a render (the repo's standing lesson). The oracle is hand arithmetic on STORED dates
(driving slack is measured on them): on MS Project's Standard day (Mon-Fri 08-12 / 13-17) the
target T starts Fri 2026-01-16 08:00, and each predecessor finishes a counted number of working
minutes before (+) or after (-) it. Skips only when the playwright PACKAGE is absent; the browser
resolution is ``tests/web/browser_chrome.py``'s decision (ADR-0406/0418).
"""

from __future__ import annotations

import socket
import threading
import time
from typing import Any

import pytest

from schedule_forensics.engine.cpm import compute_cpm
from schedule_forensics.engine.driving_slack import compute_driving_slack
from schedule_forensics.importers.mspdi import parse_mspdi_text
from web.browser_chrome import chrome_kwargs

pytest.importorskip("playwright", reason="playwright not installed (deliberate: see module docs)")

#: (uid, name, duration minutes, stored start, stored finish, predecessors, hand slack minutes)
#: P ends Tue 06 09:00: 7 working days + 420 min before T's start = 3,780 (7.875 d);
#: Q ends Thu 15 10:55: 305 min before it (0.635 d); R ends Fri 16 10:10: 130 min AFTER it;
#: U ends Fri 16 12:00: 240 min after it (-0.5 d); S feeds all four, least through P.
_TASKS = (
    (1, "S", 0, "2026-01-05T08:00:00", "2026-01-05T08:00:00", (), 3780),
    (2, "P", 540, "2026-01-05T08:00:00", "2026-01-06T09:00:00", (1,), 3780),
    (3, "Q", 175, "2026-01-15T08:00:00", "2026-01-15T10:55:00", (1,), 305),
    (4, "R", 130, "2026-01-16T08:00:00", "2026-01-16T10:10:00", (1,), -130),
    (5, "U", 240, "2026-01-16T08:00:00", "2026-01-16T12:00:00", (1,), -240),
    (9, "T", 0, "2026-01-16T08:00:00", "2026-01-16T08:00:00", (2, 3, 4, 5), 0),
)

#: What the grid must show: minutes / 480 to two decimals, as JavaScript writes the number.
#: ``int()`` showed 7, 7, 0, 0, 0 -- the -0.27 and -0.5 rows indistinguishable from 0.
_SHOWN = {1: "7.88", 2: "7.88", 3: "0.64", 4: "-0.27", 5: "-0.5", 9: "0"}


def _mspdi() -> str:
    blocks = (
        "<WorkingTimes><WorkingTime><FromTime>08:00:00</FromTime><ToTime>12:00:00</ToTime>"
        "</WorkingTime><WorkingTime><FromTime>13:00:00</FromTime><ToTime>17:00:00</ToTime>"
        "</WorkingTime></WorkingTimes>"
    )
    days = "".join(
        f"<WeekDay><DayType>{d}</DayType><DayWorking>{int(2 <= d <= 6)}</DayWorking>"
        + (blocks if 2 <= d <= 6 else "")
        + "</WeekDay>"
        for d in range(1, 8)
    )
    body = "".join(
        f"<Task><UID>{uid}</UID><ID>{uid}</ID><Name>{name}</Name><Start>{start}</Start>"
        f"<Finish>{finish}</Finish><Duration>PT{minutes // 60}H{minutes % 60}M0S</Duration>"
        f"<DurationFormat>7</DurationFormat><Milestone>{int(minutes == 0)}</Milestone>"
        + "".join(
            f"<PredecessorLink><PredecessorUID>{p}</PredecessorUID><Type>1</Type>"
            "<LinkLag>0</LinkLag><LagFormat>7</LagFormat></PredecessorLink>"
            for p in preds
        )
        + "</Task>"
        for uid, name, minutes, start, finish, preds, _ in _TASKS
    )
    return (
        '<Project xmlns="http://schemas.microsoft.com/project"><Name>slack-render</Name>'
        "<StartDate>2026-01-05T08:00:00</StartDate><CalendarUID>1</CalendarUID>"
        "<Calendars><Calendar><UID>1</UID><Name>Standard</Name><IsBaseCalendar>1</IsBaseCalendar>"
        f"<BaseCalendarUID>-1</BaseCalendarUID><WeekDays>{days}</WeekDays></Calendar></Calendars>"
        f"<Tasks>{body}</Tasks></Project>"
    )


def _free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = int(s.getsockname()[1])
    s.close()
    return port


@pytest.fixture(scope="module")
def served() -> Any:
    import uvicorn
    from fastapi.testclient import TestClient

    from schedule_forensics.web.app import SessionState, create_app

    text = _mspdi()
    sch = parse_mspdi_text(text)
    got = {
        u: r.driving_slack_minutes
        for u, r in compute_driving_slack(sch, 9, cpm_result=compute_cpm(sch)).items()
    }
    want = {uid: slack for uid, *_, slack in _TASKS}
    if got != want:
        pytest.fail(f"precondition: the engine no longer reads the hand slack: {got} != {want}")
    app = create_app(SessionState())
    with TestClient(app) as c:
        r = c.post("/upload", files={"files": ("slack_render.xml", text.encode(), "text/xml")})
        assert r.status_code == 200
    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    threading.Thread(target=server.run, daemon=True).start()
    for _ in range(100):
        if server.started:
            break
        time.sleep(0.1)
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True


#: Each data row's "Slack (d)" cell text, by UID, read through the header's own column index
#: (a header cell also carries the column-move handle, so its text only STARTS with the label).
_SLACK_CELLS = """() => {
  const heads = [...document.querySelectorAll('.path-grid thead tr:first-child th')]
    .map(th => th.textContent.trim());
  const col = heads.findIndex(h => h.startsWith('Slack (d)'));
  const out = {};
  for (const tr of document.querySelectorAll('#pathBody tr[data-uid]')) {
    out[tr.getAttribute('data-uid')] = col < 0 ? null : tr.children[col].textContent.trim();
  }
  return {heads, col, cells: out};
}"""


def test_the_slack_column_renders_two_decimals_never_a_truncation(served: str) -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(**chrome_kwargs())
        page = browser.new_page(viewport={"width": 1360, "height": 900})
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(served + "/path", wait_until="domcontentloaded")
        page.wait_for_selector('#pathBody tr[data-uid="9"] .pv-uid', timeout=15000)
        # the user's own path: click T's UID to trace the driving paths to it
        page.click('#pathBody tr[data-uid="9"] .pv-uid')
        page.wait_for_function(
            "() => /path activities to UID 9/.test(document.getElementById('pathStatus')"
            ".textContent)",
            timeout=15000,
        )
        got = page.evaluate(_SLACK_CELLS)
        browser.close()
    assert got["col"] >= 0, f"the grid lost its 'Slack (d)' column: {got['heads']}"
    shown = {int(u): text for u, text in got["cells"].items()}
    assert shown == _SHOWN, f"Slack (d) renders {shown}; the hand arithmetic says {_SHOWN}"
    assert errors == []
