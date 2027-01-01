"""The operator picks the DATA DATE the One-Pager draws (ADR-0541, operator ask 2026-09-30):
the slide's red line, its caption, the legend and the page's chip follow it on BOTH One-Pager
pages, the PowerPoint carries it, and "Prepared" stays the computer's date. RED on the pristine
tree: the routes did not exist and the slide said "TODAY".

Since ADR-0612 both pages are Marco's: the same claims, read off his page. The control is the DATA
DATE row above the slide, and the slide's layout is in his ``lsState`` block."""

from __future__ import annotations

import datetime as dt
import html
import json
import re

import pytest
from fastapi.testclient import TestClient

from lodestar.lodestar_probe import deck_members, deck_shapes
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.lodestar_desk import LodestarState
from web.marco_kit import marco_of
from web.onepager_twin import TWIN_ROWS, twin_xlsx

D = dt.date


@pytest.fixture
def state() -> SessionState:
    return SessionState()  # NO frozen date: the page starts on the computer's date


@pytest.fixture
def client(state: SessionState) -> TestClient:
    return TestClient(create_app(state))


def _load_all(client: TestClient) -> None:
    data = twin_xlsx(TWIN_ROWS)
    r = client.post(
        "/onepager/upload",
        files={"file": ("list.xlsx", data, "application/octet-stream")},
        follow_redirects=False,
    )
    assert r.status_code == 303
    for slot in ("prior", "current"):
        r = client.post(
            "/onepager-compare/upload",
            data={"slot": slot},
            files={"file": (f"{slot}.xlsx", data, "application/octet-stream")},
            follow_redirects=False,
        )
        assert r.status_code == 303


def _post(client: TestClient, route: str, **form: str) -> str:
    r = client.post(route, data=form, follow_redirects=False)
    assert r.status_code == 303, r.text[:200]
    return client.get(r.headers["location"]).text


def _layout(page: str) -> dict:
    m = re.search(r'<script type="application/json" id=lsState>(.*?)</script>', page, re.S)
    assert m is not None, "no state block"
    lay = json.loads(m.group(1))["layout"]
    assert lay is not None, "the page has no slide"
    return lay


def _shown(page: str) -> str:
    """The page as it is read: its scripts and JSON out, its entities decoded."""
    return html.unescape(re.sub(r"<script\b.*?</script>", "", page, flags=re.S))


def _banner(page: str) -> tuple[str, str]:
    """``(role, sentence)`` of the page's one-shot banner."""
    m = re.search(
        r'id=lsBanner><div class="[^"]*" role=(\w+)>.*?__msg">(.*?)</div>', _shown(page), re.S
    )
    return (m.group(1), m.group(2)) if m else ("", "")


def _control(page: str, route: str) -> tuple[str, bool]:
    """The DATA DATE row: the date its box holds, and whether it offers the way back to the
    computer's date."""
    m = re.search(rf'<form [^>]*action="{route}" method=post.*?</form>', _shown(page), re.S)
    assert m, "no data date control"
    box = re.search(r'<input type=date name=today [^>]*?value="([^"]*)"', m.group(0))
    assert box and "name=action value=apply" in m.group(0)
    way_back = "name=action value=clear" in m.group(0)
    assert way_back == ("Computer's date" in m.group(0))
    return box.group(1), way_back


def test_both_pages_offer_the_data_date_control_on_the_computers_date(
    client: TestClient,
) -> None:
    _load_all(client)
    routes = (("/onepager", "/onepager/today"), ("/onepager-compare", "/onepager-compare/today"))
    for path, route in routes:
        page = client.get(path).text
        # nothing set: the box stands on the computer's date, and there is nothing to clear
        assert _control(page, route) == (D.today().isoformat(), False), path
        assert "the computer's date" in _shown(page), path


def test_setting_the_data_date_moves_the_red_line_caption_legend_and_chip_on_both_pages(
    client: TestClient, state: SessionState
) -> None:
    _load_all(client)
    page = _post(client, "/onepager/today", today="2027-03-01", action="apply")
    role, said = _banner(page)
    assert role == "status" and said.startswith("Data date set: 2027-03-01")
    assert marco_of(state).onepager_today == D(2027, 3, 1)
    lay = _layout(page)
    assert lay["today_iso"] == "2027-03-01" and lay["today_x"] is not None
    assert lay["today_label"] == "DATA DATE 3/1/27"
    assert [e["label"] for e in lay["legend"] if e["kind"] == "today"] == ["Data date (3/1/27)"]
    assert "DATA DATE 2027-03-01" in _shown(page) and "TODAY 2027" not in page
    # the box holds it, and the way back is there now that one is set
    assert _control(page, "/onepager/today") == ("2027-03-01", True)
    # the SAME data date on the Compare page — one setting, both slides
    cpage = client.get("/onepager-compare").text
    clay = _layout(cpage)
    assert clay["today_iso"] == "2027-03-01" and clay["today_label"] == "DATA DATE 3/1/27"
    assert "DATA DATE 2027-03-01" in _shown(cpage)
    assert _control(cpage, "/onepager-compare/today") == ("2027-03-01", True)


def test_a_typed_date_is_read_and_an_unreadable_one_is_refused_by_name(
    client: TestClient, state: SessionState
) -> None:
    _load_all(client)
    page = _post(client, "/onepager-compare/today", today="3/1/27", action="apply")
    assert _banner(page)[1].startswith("Data date set: 2027-03-01")
    assert marco_of(state).onepager_today == D(2027, 3, 1)
    page = _post(client, "/onepager-compare/today", today="yesterday", action="apply")
    role, said = _banner(page)
    assert role == "alert" and "Data date not applied" in said and "“yesterday” not read" in said
    assert marco_of(state).onepager_today == D(2027, 3, 1)  # the refusal changed nothing


def test_clearing_the_data_date_returns_to_the_computers_date(
    client: TestClient, state: SessionState
) -> None:
    _load_all(client)
    _post(client, "/onepager/today", today="2027-03-01", action="apply")
    page = _post(client, "/onepager/today", action="clear")
    assert "Data date cleared" in _banner(page)[1] and marco_of(state).onepager_today is None
    assert _control(page, "/onepager/today") == (D.today().isoformat(), False)
    assert _layout(page)["today_iso"] == D.today().isoformat()


def test_prepared_stays_the_computers_date_and_the_subtitle_names_the_data_date(
    client: TestClient,
) -> None:
    """A slide prepared today with a data date of last month says both — never "Prepared" on
    the data date, which would be false."""
    _load_all(client)
    page = _post(client, "/onepager/today", today="2027-03-01", action="apply")
    sub = _layout(page)["subtitle"]
    assert sub.startswith("Prepared 20") and not sub.startswith("Prepared 2027-03-01")
    assert "· data date 2027-03-01 ·" in sub
    csub = _layout(client.get("/onepager-compare").text)["subtitle"]
    assert "· prepared 20" in csub and "prepared 2027-03-01" not in csub
    assert "· data date 2027-03-01 ·" in csub
    # with NO data date set, the subtitle is what it always was — one date, "Prepared"
    page = _post(client, "/onepager/today", action="clear")
    sub = _layout(page)["subtitle"]
    assert "data date" not in sub and sub.startswith(f"Prepared {D.today().isoformat()} ·")


def test_the_powerpoint_carries_the_data_date_and_says_when_it_was_generated(
    client: TestClient,
) -> None:
    _load_all(client)
    _post(client, "/onepager/today", today="2027-03-01", action="apply")
    for route in ("/export/pptx/onepager", "/export/pptx/onepager-compare"):
        r = client.get(route)
        assert r.status_code == 200, r.text[:200]
        shapes = deck_shapes(r.content)
        assert shapes["Data date label"] == "DATA DATE 3/1/27"
        assert "red line = data date" in shapes["Read-me"]
        assert "generated 2027-03-01" not in shapes["Source"] and "generated 20" in shapes["Source"]
        # the red line and its legend mark are connectors (not in ``deck_shapes``): their names
        slide = deck_members(r.content)["ppt/slides/slide1.xml"]
        assert b'name="Data date"' in slide and b'name="Legend: data date"' in slide
        assert b'name="Today' not in slide and b"Legend: today" not in slide


def test_mutation_a_route_that_writes_prepared_from_the_data_date_is_caught(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The check above has teeth: a page that passes the data date as the prepared date fails
    it by name."""
    from schedule_forensics.web.lodestar_desk import Desk

    real = Desk.dates

    def data_date_twice(self: Desk, page: str = "timeline") -> tuple[dt.date, dt.date]:
        return (real(self, page)[0],) * 2

    monkeypatch.setattr(Desk, "dates", data_date_twice)
    _load_all(client)
    page = _post(client, "/onepager/today", today="2027-03-01", action="apply")
    assert _layout(page)["subtitle"].startswith("Prepared 2027-03-01")


# ── a TYPED data date whose year is before 1000 (LODESTAR 2.6 build 1, item 6; lead ruling) ──
#
# The date box commits what Chromium holds when the analyst leaves it: typing ``03142`` then Tab
# left the year segment at 0002 and the server took 0002-03-14 with an empty message (verifier F1,
# measured on cb740af3; ``0314202`` committed 0202-03-14). A typed data date with a year before
# 1000 is refused BY NAME and the data date stays what it was. The words are typed here by hand.
# Years 1000 … 9999 are unchanged (1899-01-01 is still taken); a RESTORED record keeps ADR-0570's
# bounds (0002-01-01 … 9998-12-31) — this rule is only for a date typed into the box.


def _short_year(iso: str) -> str:
    return (
        f"Data date not applied — {iso} has a year before 1000: type the year with four digits "
        "(1000 or later)."
    )


@pytest.mark.parametrize("page", ["onepager", "compare"])
@pytest.mark.parametrize("typed", ["0002-03-14", "0202-03-14", "0999-12-31"])
def test_a_typed_data_date_with_a_year_before_1000_is_refused_by_name(
    page: str, typed: str
) -> None:
    from schedule_forensics.web import onepager_actions as actions

    st = marco_of(SessionState())
    actions.set_today(st, page, "2027-03-01", "apply")
    assert st.onepager_today == D(2027, 3, 1)
    actions.set_today(st, page, typed, "apply")
    assert st.onepager_today == D(2027, 3, 1), "the refusal changed the data date"
    msg, err = (
        (st.onepager_compare_msg, st.onepager_compare_is_error)
        if page == "compare"
        else (st.onepager_msg, st.onepager_is_error)
    )
    assert (msg, err) == (_short_year(typed), True)
    # with NO data date in force, the refusal leaves none
    fresh = marco_of(SessionState())
    actions.set_today(fresh, page, typed, "apply")
    assert fresh.onepager_today is None


@pytest.mark.parametrize("typed", ["1000-01-01", "1899-01-01", "9998-12-31"])
def test_a_typed_data_date_from_the_year_1000_on_is_taken_as_before(typed: str) -> None:
    from schedule_forensics.web import onepager_actions as actions

    st = marco_of(SessionState())
    actions.set_today(st, "onepager", typed, "apply")
    assert st.onepager_today == D.fromisoformat(typed)
    assert st.onepager_is_error is False
    assert st.onepager_msg.startswith(f"Data date set: {typed}.")


def test_the_no_script_form_refuses_a_year_before_1000_on_the_page(
    client: TestClient, state: SessionState
) -> None:
    """The form posts (``/onepager/today``, ``/onepager-compare/today``): the refusal is the page's
    alert, and the data date in force stays."""
    _load_all(client)
    _post(client, "/onepager/today", today="2027-03-01", action="apply")
    for route in ("/onepager/today", "/onepager-compare/today"):
        page = _post(client, route, today="0002-03-14", action="apply")
        assert _banner(page) == ("alert", _short_year("0002-03-14"))
        assert marco_of(state).onepager_today == D(2027, 3, 1)


# ── … unless a loaded document holds a date before 1000 (ADR-0577, F1's CI regression) ────────
#
# The data-date SLIDER commits through ``set_today`` too, so the blanket rule above left a slide
# of 0050-01 … 0050-02 unable to commit 0050-02-27 (``test_lodestar_scrub_years_browser.py`` red
# on 5f07a7a7). Lead ruling: a data date before 1000 is refused only when NO document the session
# holds (the Timeline's list, Compare's PRIOR and CURRENT — any start, finish or status date) is
# in a year before 1000. The lists are built here with the repo's own workbook twin and reader.

_EARLY = (
    ("Swimlane Name", "Task", "Start", "Finish", "Complete"),
    ("A", "one", "0050-01-04", "0050-02-26", ""),
)
_LATE = (
    ("Swimlane Name", "Task", "Start", "Finish", "Complete"),
    ("A", "one", "2025-01-04", "2025-02-26", ""),
)


def _with(rows: tuple[tuple[object, ...], ...], slot: str) -> LodestarState:
    from schedule_forensics.web import onepager_actions as actions

    st = marco_of(SessionState())
    data = twin_xlsx(rows)
    if slot == "timeline":
        actions.load_list(st, "l.xlsx", data, max_bytes=1 << 22)
        assert st.onepager is not None and len(st.onepager.items) == 1, st.onepager_msg
    else:
        actions.load_compare(st, slot, "l.xlsx", data, max_bytes=1 << 22)
        doc = st.onepager_prior if slot == "prior" else st.onepager_current
        assert doc is not None and len(doc.items) == 1, st.onepager_compare_msg
    return st


@pytest.mark.parametrize("page", ["onepager", "compare"])
@pytest.mark.parametrize("slot", ["timeline", "prior", "current"])
def test_a_data_date_before_1000_is_taken_while_a_loaded_list_holds_such_a_year(
    page: str, slot: str
) -> None:
    from schedule_forensics.web import onepager_actions as actions

    st = _with(_EARLY, slot)
    actions.set_today(st, page, "0050-02-27", "apply")
    assert st.onepager_today == D(50, 2, 27), "the early-year list's data date was refused"
    msg = st.onepager_compare_msg if page == "compare" else st.onepager_msg
    assert msg.startswith("Data date set: 0050-02-27.")


@pytest.mark.parametrize("slot", ["timeline", "prior", "current"])
def test_the_same_data_date_is_refused_when_the_loaded_list_is_of_2025(slot: str) -> None:
    from schedule_forensics.web import onepager_actions as actions

    st = _with(_LATE, slot)
    actions.set_today(st, "onepager", "0050-02-27", "apply")
    assert st.onepager_today is None
    assert (st.onepager_msg, st.onepager_is_error) == (_short_year("0050-02-27"), True)


def test_a_status_date_before_1000_counts_as_an_early_year() -> None:
    """A schedule's status date is one of the document's dates (lead ruling): a 2025 list whose
    status date is 0050-02-20 lets 0050-02-27 be taken."""
    import dataclasses

    from schedule_forensics.web import onepager_actions as actions

    st = _with(_LATE, "timeline")
    assert st.onepager is not None
    st.onepager = dataclasses.replace(st.onepager, status_date=D(50, 2, 20))
    actions.set_today(st, "onepager", "0050-02-27", "apply")
    assert st.onepager_today == D(50, 2, 27)
