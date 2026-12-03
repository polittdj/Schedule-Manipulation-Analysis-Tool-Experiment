"""ADR-0554: the /path grid serves the engine's two-decimal driving slack, never a truncation,
its "Driving Slack <= x d" range compares the exact working minutes, and a value that rounds to
zero is served as 0, never -0.

The authority here is hand arithmetic on a five-task network whose STORED dates put one task one
working minute ahead of the target and one a working minute behind it (the engine measures driving
slack on stored dates). The SSI oracles live in ``tests/parity/test_ssi_path_page_slack.py``.
"""

from __future__ import annotations

import math
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.engine.cpm import compute_cpm
from schedule_forensics.engine.driving_slack import compute_driving_slack
from schedule_forensics.importers.mspdi import parse_mspdi_text
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.help import METRIC_DICTIONARY

REPO = Path(__file__).resolve().parents[2]


def _mspdi() -> str:
    """S (milestone, Mon 08:00) -> A / B / C -> T (milestone, stored Tue 08:00), all FS lag 0, on
    MS Project's Standard day (Mon-Fri 08-12 / 13-17). Stored finishes: A Mon 17:00 (480 min),
    B Mon 16:59 (479 min: one working minute BEFORE T's start), C Tue 08:01 (481 min: one
    working minute AFTER T's start). Hand driving slack to T: A 0, B +1 min, C -1 min, and S -1
    (its least successor path runs through C)."""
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
    tasks = (
        (1, "S", 0, "2026-01-05T08:00:00", "2026-01-05T08:00:00", ()),
        (2, "A", 480, "2026-01-05T08:00:00", "2026-01-05T17:00:00", (1,)),
        (3, "B", 479, "2026-01-05T08:00:00", "2026-01-05T16:59:00", (1,)),
        (4, "C", 481, "2026-01-05T08:00:00", "2026-01-06T08:01:00", (1,)),
        (9, "T", 0, "2026-01-06T08:00:00", "2026-01-06T08:00:00", (2, 3, 4)),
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
        for uid, name, minutes, start, finish, preds in tasks
    )
    return (
        '<Project xmlns="http://schemas.microsoft.com/project"><Name>slack-edges</Name>'
        "<StartDate>2026-01-05T08:00:00</StartDate><CalendarUID>1</CalendarUID>"
        "<Calendars><Calendar><UID>1</UID><Name>Standard</Name><IsBaseCalendar>1</IsBaseCalendar>"
        f"<BaseCalendarUID>-1</BaseCalendarUID><WeekDays>{days}</WeekDays></Calendar></Calendars>"
        f"<Tasks>{body}</Tasks></Project>"
    )


@pytest.fixture
def served() -> tuple[TestClient, str]:
    text = _mspdi()
    sch = parse_mspdi_text(text)
    minutes = {
        u: r.driving_slack_minutes
        for u, r in compute_driving_slack(sch, 9, cpm_result=compute_cpm(sch)).items()
    }
    if minutes != {1: -1, 2: 0, 3: 1, 4: -1, 9: 0}:
        pytest.fail(f"precondition: the network no longer carries the hand slack: {minutes}")
    state = SessionState()
    client = TestClient(create_app(state))
    up = client.post("/upload", files={"files": ("slack_edges.xml", text.encode(), "text/xml")})
    if up.status_code != 200 or len(state.schedules) != 1:
        pytest.fail(f"precondition: upload answered {up.status_code}")
    return client, next(iter(state.schedules))


def _slack(client: TestClient, url: str) -> dict[int, float]:
    got = client.get(url)
    if got.status_code != 200:
        pytest.fail(f"precondition: {url} answered {got.status_code}")
    return {int(r["unique_id"]): r["driving_slack_days"] for r in got.json()["rows"]}


def test_a_value_that_rounds_to_zero_is_served_as_zero_never_minus_zero(
    served: tuple[TestClient, str],
) -> None:
    client, key = served
    full = _slack(client, f"/api/driving/{key}?target=9")
    assert full == dict.fromkeys((1, 2, 3, 4, 9), 0.0)
    signed = {u: v for u, v in full.items() if math.copysign(1.0, v) < 0}
    assert not signed, f"-1 working minute (-0.002 d) was served as -0.0: {signed}"


def test_driving_slack_range_compares_exact_working_minutes(served: tuple[TestClient, str]) -> None:
    """B carries +1 working minute: it shows 0.00 d, but "<= 0 d" leaves it out because its slack
    is not <= 0 -- SSI's own <= 0 d filter reads the exact value (docs/PARITY-REPORT.md, TP3 run).
    C and S carry -1 working minute and stay in."""
    client, key = served
    rng = f"/api/driving/{key}?target=9&range_mode=slack&range_days="
    assert set(_slack(client, rng + "0")) == {1, 2, 4, 9}
    assert set(_slack(client, rng + "1")) == {1, 2, 3, 4, 9}


def test_help_and_path_page_state_how_driving_slack_is_shown(
    served: tuple[TestClient, str],
) -> None:
    doc = METRIC_DICTIONARY["driving_slack"]
    for phrase in ("two decimals", "never truncated", "exact working minutes", "-6.13"):
        assert phrase in doc.definition, phrase
    dictionary = (REPO / "docs" / "METRIC-DICTIONARY.md").read_text(encoding="utf-8")
    assert doc.definition in dictionary
    client, _ = served  # /path renders its controls and explainers once a schedule is loaded
    page = client.get("/path").text
    assert "How the Slack (d) column is rounded" in page
    assert "never truncated to whole days" in page
