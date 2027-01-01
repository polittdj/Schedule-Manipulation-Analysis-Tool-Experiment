"""A file name longer than the page carries is cut — and the upload SAYS so (ADR-0545; review
V2-page-space's P1, 2026-12-01).

A workbook's name is carried at most 120 characters long (the ADR-0263 rule: the path stripped,
control characters removed, length-capped). The cap stays. What changed: the cut was silent — a
127-character name read "…Quarterly Review CURRE" in the title, the subtitle and every export,
with no mark anywhere and no word on the page. Every upload whose name is cut now adds one
sentence to its one-shot message, with the name's length and the count shown, in both programs
(Polaris²'s banner and LODESTAR's toast read the same session message). Since ADR-0612 the
session that message is on is Marco's in both.

Red-first (2026-12-01, tree 19064915): 12 failed, 2 passed — every test here but the two
controls. By value where a sentence was missing (``['list', 'compare prior', …] == []``, the
Polaris² banner, LODESTAR's toast); on the missing name ``name_cut_notice`` for the helper's
own cases and for the twin, which stubs the helper back to the as-found silence.
"""

from __future__ import annotations

import datetime as dt
import html

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.web import lodestar_actions
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.lodestar_desk import LodestarState
from schedule_forensics.web.lodestar_history import History
from web.marco_kit import marco_of
from web.onepager_twin import TWIN_ROWS, twin_xlsx

MB = 25 * 1024 * 1024
TODAY = dt.date(2027, 5, 1)
#: The reviewer's case: 127 characters.
LONG = (
    "FY2028 Integrated Master Schedule Status Update Rev D for the Human Landing System Program "
    "Office Quarterly Review CURRENT.xlsx"
)
SHOWN = LONG[:120]
SAID = (
    "The file name is 127 characters long: the page and the exports show its first 120, so its "
    "last 7 are not shown."
)
RISK_ROWS: tuple[tuple[object, ...], ...] = (
    ("Swimlane", "Risk", "Potential impact", "Probability", "Date of occurrence"),
    ("Alpha", "Vendor part late", "30 d", "High", "3/10/2027"),
)
#: A sheet with a header and no row a slide could draw.
EMPTY_ROWS: tuple[tuple[object, ...], ...] = (("Swimlane Name", "Task", "Start", "Finish"),)


def _session() -> LodestarState:
    """What Polaris²'s two One-Pager pages hold."""
    return marco_of(SessionState())


def _messages(name: str) -> dict[str, str]:
    """The one-shot message of every upload path for a workbook named ``name``: the Timeline's
    list, both Compare slots, the risk register on either page, and a list or a register that
    draws nothing (those sentences name the file too)."""
    book, risks = twin_xlsx(TWIN_ROWS), twin_xlsx(RISK_ROWS)
    out: dict[str, str] = {}
    st = _session()
    actions.load_list(st, name, book, max_bytes=MB)
    assert st.onepager is not None and st.onepager.items
    out["list"] = st.onepager_msg
    for slot in ("prior", "current"):
        st = _session()
        actions.load_compare(st, slot, name, book, max_bytes=MB)
        out[f"compare {slot}"] = st.onepager_compare_msg
    for page in ("onepager", "compare"):
        st = _session()
        actions.load_risks(st, page, name, risks, max_bytes=MB)
        assert st.onepager_risks is not None
        out[f"risks on {page}"] = st.onepager_compare_msg if page == "compare" else st.onepager_msg
    st = _session()
    actions.load_list(st, name, twin_xlsx(EMPTY_ROWS), max_bytes=MB)
    assert st.onepager is not None and not st.onepager.items
    out["empty list"] = st.onepager_msg
    st = _session()
    actions.load_compare(st, "prior", name, twin_xlsx(EMPTY_ROWS), max_bytes=MB)
    out["empty compare prior"] = st.onepager_compare_msg
    st = _session()
    actions.load_risks(st, "onepager", name, twin_xlsx(RISK_ROWS[:1]), max_bytes=MB)
    assert st.onepager_risks is None and st.onepager_msg.startswith("No usable risks in ")
    out["empty risks"] = st.onepager_msg
    return out


PATHS = (
    "list",
    "compare prior",
    "compare current",
    "risks on onepager",
    "risks on compare",
    "empty list",
    "empty compare prior",
    "empty risks",
)


def _silent(name: str) -> list[str]:
    """The upload paths that show the cut name and do NOT say it was cut."""
    got = _messages(name)
    assert tuple(got) == PATHS
    assert all(SHOWN in msg and LONG not in msg for msg in got.values()), got  # the cap stays
    return [path for path, msg in got.items() if not msg.endswith(" " + SAID)]


def test_the_cap_stays_and_the_name_is_cut_at_it() -> None:
    """CONTROL (green before and after): the cap is 120 and it is the stored name's length."""
    assert len(LONG) == 127 and len(actions.source_name(LONG)) == 120
    assert actions.source_name(LONG) == SHOWN and SHOWN.endswith("Quarterly Review CURRE")
    st = _session()
    actions.load_list(st, LONG, twin_xlsx(TWIN_ROWS), max_bytes=MB)
    assert st.onepager is not None and st.onepager.source == SHOWN


def test_every_upload_whose_file_name_is_cut_says_so() -> None:
    assert _silent(LONG) == []


def test_mutation_a_silent_cut_is_named_on_every_upload_path(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the notice stubbed to the as-found behaviour (nothing said) — the same check
    names every upload path."""
    monkeypatch.setattr(actions, "name_cut_notice", lambda name: "")
    assert _silent(LONG) == list(PATHS)


def test_a_name_the_page_carries_whole_adds_nothing() -> None:
    """CONTROL: a short name's messages are exactly what they were."""
    got = _messages("April update.xlsx")
    assert got["list"] == "Loaded 16 item(s) from April update.xlsx; 1 row(s) skipped."
    assert all("characters long" not in msg for msg in got.values()), got


@pytest.mark.parametrize(
    ("name", "said"),
    [
        ("n" * 115 + ".xlsx", ""),  # exactly the cap: whole
        (
            "n" * 116 + ".xlsx",
            " The file name is 121 characters long: the page and the exports show its first "
            "120, so its last 1 are not shown.",
        ),
        (None, ""),
        ("", ""),
        # the path and the control characters the name never carried are not counted
        ("C:\\Users\\someone\\Schedules\\2027\\" + "n" * 115 + ".xlsx", ""),
        ("/srv/a very long directory name/" * 6 + "short.xlsx", ""),
        ("n" * 60 + "\x00\x07\x1f" * 20 + "n" * 55 + ".xlsx", ""),
        ("   " + "n" * 115 + ".xlsx   ", ""),
    ],
)
def test_the_notice_counts_the_name_the_page_would_carry(name: str | None, said: str) -> None:
    assert actions.name_cut_notice(name) == said
    assert actions.SOURCE_NAME_MAX == 120 and len(actions.source_name(name)) <= 120


def test_polaris_says_it_on_the_page_banner() -> None:
    st = SessionState()
    marco_of(st).onepager_today = TODAY
    client = TestClient(create_app(st))
    r = client.post(
        "/onepager/upload",
        files={"file": (LONG, twin_xlsx(TWIN_ROWS), "application/octet-stream")},
        follow_redirects=False,
    )
    assert r.status_code == 303
    page = html.unescape(client.get("/onepager").text)
    assert f"from {SHOWN}; 1 row(s) skipped. {SAID}" in page


def test_lodestar_says_it_in_the_upload_toast() -> None:
    st = LodestarState()
    got = lodestar_actions.perform(
        st,
        History(),
        "upload",
        {"page": "timeline"},
        max_bytes=MB,
        upload=(LONG, twin_xlsx(TWIN_ROWS)),
    )
    assert got.label == f"List loaded: {SHOWN}"
    assert got.toast.endswith(f"from {SHOWN}; 1 row(s) skipped. {SAID}"), got.toast
