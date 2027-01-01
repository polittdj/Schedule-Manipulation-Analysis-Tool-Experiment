"""What both programs SAY about how two lists were matched, and what a file card says about a
list's Unique-ID column — one statement, the same on every surface (ADR-0545; the review of
2026-12-01).

Two findings of the adversarial review, both about a sentence that was not true of the lists in
front of it:

* **Both lists carry Unique IDs and not one item is paired by them** — last month's column held
  one numbering, this month's another. Every task read NEW and REMOVED, and the notice said
  "By Unique ID: 0 of the 0 matched item(s) are paired by the Unique ID" at INFO. It now says
  what happened — no id identifies a row in both lists — as a WARNING, in LODESTAR's studio and
  on the page Polaris² serves of it (ADR-0612; it had a page of its own until then).
* **A Unique-ID column with no id in it** (the header declares it, every cell blank or a
  placeholder). The notice said "neither list has a Unique ID column … Add the column" beside a
  file card that said "Unique IDs in column B". A list is now in ONE of three states — ids were
  read, the column is there with no id in it, there is no column — and the card and the notice
  both speak from it (:func:`~schedule_forensics.web.onepager_common.ids_read`).

Red-first (2026-12-01): on the tree before the fix (66698d28) every test here but the controls
fails — by value where a sentence said something else, on a missing name for the two helpers;
the mutation twins restore the as-found behaviour in memory and name what turns red.
"""

from __future__ import annotations

import datetime as dt
import html
import re
from typing import Any

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.web import lodestar_studio as studio
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web import onepager_common as common
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.lodestar_history import History
from web.marco_kit import marco_of
from web.onepager_twin import twin_xlsx

TODAY = dt.date(2027, 5, 1)
_Rows = tuple[tuple[object, ...], ...]
HEAD6 = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
HEAD5 = ("Swimlane Name", "Task", "Start", "Finish", "Complete")
#: Three tasks, nothing changed between the two lists — only what column B holds differs.
TASKS: _Rows = (
    ("FM", "Boots 1", "6/27/2027", "6/27/2027", ""),
    ("FM", "Boots 2", "3/28/2028", "3/28/2028", ""),
    ("Dallas", "CDR", "9/25/2027", "9/25/2027", ""),
)


def with_ids(*ids: object) -> _Rows:
    """The three tasks as a list WITH the Unique-ID column, holding ``ids`` (``""``: blank)."""
    return (HEAD6, *((r[0], uid, *r[1:]) for r, uid in zip(TASKS, ids, strict=True)))


NO_COLUMN: _Rows = (HEAD5, *TASKS)
EMPTY_COLUMN = with_ids("", "", "")
PLACEHOLDERS = with_ids("TBD", "N/A", "#N/A")
IDS = with_ids(10, 11, 12)
OTHER_IDS = with_ids(500, 501, 502)

WARN = (
    "No item is paired by its Unique ID: both lists carry Unique IDs, but no id identifies a row "
    "in both, so no task could be followed by its id — two rows that each carry their own "
    "Unique ID are never matched by name, and read as one removed and one new."
)
HINT = (
    " If the two lists number the same tasks differently, correct the ids, or remove the column "
    "from both lists to match by swimlane and name."
)
NO_ID_IN_IT = "has the Unique ID column (column B) but no id in it"


def _book(rows: _Rows) -> bytes:
    return twin_xlsx(rows, omit_blank=True)


def _studio(prior: _Rows, current: _Rows) -> dict[str, Any]:
    st = LodestarState()
    actions.load_compare(st, "prior", "prior.xlsx", _book(prior), max_bytes=10**7)
    actions.load_compare(st, "current", "current.xlsx", _book(current), max_bytes=10**7)
    return studio.studio_state(st, History(), "compare", TODAY, TODAY)


def _studio_notice(state: dict[str, Any]) -> tuple[str, str]:
    (notice,) = [n for n in state["notices"] if n["key"] == "matching"]
    assert notice["title"] == "How the lists were matched"
    return notice["status"], notice["text"]


def _studio_caveat(state: dict[str, Any]) -> str:
    """The tone of the caveat banner the studio's page region serves for the matching notice. A
    warning is announced (``role=alert``, ADR-0612); what is only said is a note."""
    ((tone, role),) = re.findall(
        r'<div class="aismat-caveat aismat-caveat--(\w+)" role=(\w+) data-notice="matching">',
        state["regions"]["main"],
    )
    assert role == ("alert" if tone == "warn" else "note"), (tone, role)
    return str(tone)


def _studio_cards(state: dict[str, Any]) -> list[str]:
    # PAGE RE-HOMED (LODESTAR 2.8, item 12): once both slots hold a file their forms and file
    # cards are in File ▸ Open (the menu bar's region ``bar``), not the side panel — the cards are
    # read from both regions (each card is in exactly one). Was: ``state["regions"]["rail"]``
    rail = state["regions"]["rail"] + state["regions"]["bar"]
    return [
        html.unescape(re.sub(r"<[^>]+>", "", x))
        for x in re.findall(r"<div class=ls-slot-info[^>]*>(.*?)</div>", rail)
    ]


def _page(prior: _Rows, current: _Rows) -> str:
    st = SessionState()
    marco_of(st).onepager_today = TODAY
    client = TestClient(create_app(st))
    for slot, rows in (("prior", prior), ("current", current)):
        r = client.post(
            "/onepager-compare/upload",
            files={"file": (f"{slot}.xlsx", _book(rows), "application/octet-stream")},
            data={"slot": slot},
            follow_redirects=False,
        )
        assert r.status_code == 303
    return client.get("/onepager-compare").text


def _page_notice(page: str) -> tuple[str, str, str]:
    """``(class, role, sentence)`` of the page's "How the lists were matched" notice."""
    m = re.search(
        r'<div class="aismat-caveat aismat-caveat--(\w+)" role=(\w+) data-notice="matching">'
        r".*?<div class=\"aismat-caveat__title\">HOW THE LISTS WERE MATCHED</div>"
        r'<div class="aismat-caveat__text"><div>(.*?)</div></div></div></div>',
        page,
        re.S,
    )
    assert m, "no matching notice on the page"
    return m.group(1), m.group(2), html.unescape(m.group(3))


def _page_cards(page: str) -> list[str]:
    return [
        html.unescape(re.sub(r"<[^>]+>", "", x))
        for x in re.findall(r"<div class=ls-slot-info[^>]*>(.*?)</div>", page, re.S)
    ]


# ── both lists carry ids, and none pairs ──────────────────────────────────────────────────────


def test_two_lists_that_share_no_unique_id_are_told_so_in_a_warning() -> None:
    """The review's p14 e: ids 10-12 in PRIOR, 500-502 in CURRENT, the tasks unchanged."""
    state = _studio(IDS, OTHER_IDS)
    assert state["takeaway"].startswith("0 slipped, 0 pulled in, 0 unchanged, 3 new, 3 removed")
    status, text = _studio_notice(state)
    assert status == "warn"
    assert text == f"{WARN} No item is matched.{HINT}"
    assert "0 of the 0" not in text
    # ... and the studio SERVES it as a warning caveat, beside the slide
    assert _studio_caveat(state) == "warn"
    cls, role, said = _page_notice(_page(IDS, OTHER_IDS))
    assert (cls, role, said) == ("warn", "alert", text)


def test_the_warning_counts_the_items_matched_by_name_beside_the_ids_that_pair_nothing() -> None:
    """Two rows have lost their id in CURRENT: they match by swimlane and name, and the
    sentence says so — still a warning, since no item is paired by an id."""
    status, text = _studio_notice(_studio(IDS, with_ids("", "", 502)))
    assert status == "warn"
    assert text == f"{WARN} The 2 matched item(s) are matched by swimlane and name.{HINT}"


def test_an_id_in_both_lists_that_identifies_no_row_in_one_of_them_pairs_nothing_either() -> None:
    """10 is in both lists — on TWO rows of the current one, so there it identifies neither.
    "No Unique ID is in both lists" would be false; "no id identifies a row in both" is not."""
    status, text = _studio_notice(_studio(IDS, with_ids(10, 10, 99)))
    assert status == "warn" and text.startswith(WARN)
    assert "no id identifies a row in both" in text


def test_lists_that_are_paired_by_their_ids_keep_the_plain_notice() -> None:
    """CONTROL: the warning is for the lists that pair nothing, not for every pair with ids."""
    state = _studio(IDS, with_ids(10, 11, 99))
    status, text = _studio_notice(state)
    assert status == "info" and _studio_caveat(state) == "info"
    assert text.startswith("By Unique ID: 2 of the 2 matched item(s) are paired by the Unique ID")
    cls, role, said = _page_notice(_page(IDS, with_ids(10, 11, 99)))
    assert (cls, role, said) == ("info", "note", text)


# ── a list is in one of three states, and every surface says the same one ─────────────────────

HAS_IDS = " · Unique IDs in column B"
NO_ID_CARD = " · Unique ID column B (no id in it)"
#: ``(prior, current) -> (the PRIOR card's words, the CURRENT card's, how the notice begins)``.
STATES: dict[str, tuple[_Rows, _Rows, str, str, str]] = {
    "the column in both, no id in either": (
        EMPTY_COLUMN,
        EMPTY_COLUMN,
        NO_ID_CARD,
        NO_ID_CARD,
        "By swimlane and name: both lists have the Unique ID column (column B) but no id in it, "
        "so no task could be followed by its id — a rename or a swimlane move reads as one "
        "removed and one new. Fill the column in both lists and a renamed or re-homed task is "
        "followed as one item.",
    ),
    "placeholders are no ids": (
        PLACEHOLDERS,
        EMPTY_COLUMN,
        NO_ID_CARD,
        NO_ID_CARD,
        "By swimlane and name: both lists have the Unique ID column (column B) but no id in it,",
    ),
    "ids in PRIOR, the column without an id in CURRENT": (
        IDS,
        EMPTY_COLUMN,
        HAS_IDS,
        NO_ID_CARD,
        "By swimlane and name: only the PRIOR list carries Unique IDs (the current list has "
        "the Unique ID column, column B, but no id in it), so no task could be followed by its "
        "id — a rename or a swimlane move reads as one removed and one new.",
    ),
    "the column without an id in PRIOR, ids in CURRENT": (
        EMPTY_COLUMN,
        IDS,
        NO_ID_CARD,
        HAS_IDS,
        "By swimlane and name: only the CURRENT list carries Unique IDs (the prior list has "
        "the Unique ID column, column B, but no id in it), so no task could be followed by its id",
    ),
    "the column without an id in PRIOR, no column in CURRENT": (
        EMPTY_COLUMN,
        NO_COLUMN,
        NO_ID_CARD,
        "",
        f"By swimlane and name: the PRIOR list {NO_ID_IN_IT} and the CURRENT list has no Unique "
        "ID column, so no task could be followed by its id — a rename or a swimlane move reads "
        "as one removed and one new. Give both lists the column (column B, headed Unique ID — "
        "the template has it) with each task's id in it and a renamed or re-homed task is "
        "followed as one item.",
    ),
    "no column in PRIOR, the column without an id in CURRENT": (
        NO_COLUMN,
        EMPTY_COLUMN,
        "",
        NO_ID_CARD,
        f"By swimlane and name: the CURRENT list {NO_ID_IN_IT} and the PRIOR list has no Unique "
        "ID column, so no task could be followed by its id",
    ),
    "ids in PRIOR, no column in CURRENT (as it read)": (
        IDS,
        NO_COLUMN,
        HAS_IDS,
        "",
        "By swimlane and name: only the PRIOR list carries Unique IDs (the current list has "
        "none), so no task could be followed by its id — a rename or a swimlane move reads as "
        "one removed and one new.",
    ),
    "no column in either (as it read)": (
        NO_COLUMN,
        NO_COLUMN,
        "",
        "",
        "By swimlane and name: neither list has a Unique ID column, so a rename or a swimlane "
        "move reads as one removed and one new. Add the column to both lists (column B, headed "
        "Unique ID — the template has it) and a renamed or re-homed task is followed as one item.",
    ),
}


@pytest.mark.parametrize("case", STATES)
def test_the_notice_and_both_file_cards_state_the_same_fact_about_each_lists_column(
    case: str,
) -> None:
    prior, current, prior_card, current_card, begins = STATES[case]
    state = _studio(prior, current)
    status, text = _studio_notice(state)
    assert status == "info" and text.startswith(begins), text
    assert _studio_cards(state) == [
        f"Loaded prior.xlsx · 3 item(s){prior_card} · no status column.",
        f"Loaded current.xlsx · 3 item(s){current_card} · no status column.",
    ]
    page = _page(prior, current)
    assert _page_notice(page) == ("info", "note", text)
    assert _page_cards(page) == [
        f"Loaded prior.xlsx · 3 item(s){prior_card} · no status column.",
        f"Loaded current.xlsx · 3 item(s){current_card} · no status column.",
    ]
    # the sentence never denies a column a card shows, and never claims ids a card does not
    if NO_ID_CARD in (prior_card, current_card):
        assert "neither list has a Unique ID column" not in text
    assert ("By Unique ID" in text) == (prior_card == current_card == HAS_IDS)


@pytest.mark.parametrize(
    ("rows", "card"),
    [(IDS, HAS_IDS), (EMPTY_COLUMN, NO_ID_CARD), (PLACEHOLDERS, NO_ID_CARD), (NO_COLUMN, "")],
)
def test_the_timeline_file_card_says_the_same_three_things(rows: _Rows, card: str) -> None:
    st = LodestarState()
    actions.load_list(st, "list.xlsx", _book(rows), max_bytes=10**7)
    # PAGE RE-HOMED (LODESTAR 2.8, item 12): a drawn list's file card is in File ▸ Open (the bar),
    # not the side panel — read from both regions, still exactly ONE card. Was: ``["rail"]``
    regions = studio.studio_state(st, History(), "timeline", TODAY, TODAY)["regions"]
    rail = regions["rail"] + regions["bar"]
    (sub,) = re.findall(r"<div class=ls-file-sub>(.*?)</div>", rail)
    assert html.unescape(sub) == f"3 items · 2 swimlanes{card}"
    assert st.onepager is not None
    assert common.uid_card(st.onepager) == card
    assert common.ids_read(st.onepager) is (card == HAS_IDS)


# ── mutation twins ────────────────────────────────────────────────────────────────────────────


def test_mutation_a_notice_that_is_always_information_hides_the_lists_that_pair_nothing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the as-found level — the matching notice is INFO whatever it says."""
    real = studio.matching_notice
    monkeypatch.setattr(studio, "matching_notice", lambda *a: ("info", real(*a)[1]))
    with pytest.raises(AssertionError):
        test_two_lists_that_share_no_unique_id_are_told_so_in_a_warning()
    with pytest.raises(AssertionError):
        test_the_warning_counts_the_items_matched_by_name_beside_the_ids_that_pair_nothing()
    test_lists_that_are_paired_by_their_ids_keep_the_plain_notice()  # the control still holds


def test_mutation_a_card_keyed_on_the_header_alone_claims_ids_no_row_carries(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the as-found card — "Unique IDs in column B" whenever the header declares the
    column. The cases with an id-less column are red BY NAME, the others are not."""
    monkeypatch.setattr(common, "ids_read", lambda doc: bool(doc is not None and doc.uid_column))
    red = set()
    for case in STATES:
        try:
            test_the_notice_and_both_file_cards_state_the_same_fact_about_each_lists_column(case)
        except AssertionError:
            red.add(case)
    assert red == {case for case, spec in STATES.items() if NO_ID_CARD in spec[2:4]}
    with pytest.raises(AssertionError):
        test_the_timeline_file_card_says_the_same_three_things(EMPTY_COLUMN, NO_ID_CARD)
