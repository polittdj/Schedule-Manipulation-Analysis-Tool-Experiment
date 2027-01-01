"""What the two Polaris² One-Pager pages SAY and LIST since the Unique-ID column (ADR-0545).

RE-AIMED (ADR-0612): the two pages are Marco's now, so this reads HIS page as Polaris² serves it.
What became of each test is in ``docs/STATE/job3/tests-a2.md``.

The operator's request of 2026-11-30 changed what a list is (six columns — "Unique ID" after
column A), how two lists are matched (by that id, whatever the row order), what a label carries
(both dates, no variance run) and what happens at capacity (rows left off BY NAME). The engine
side is pinned in ``tests/reports``; this module pins the SURFACE — the sentences and tables an
operator reads — against the behaviour they describe, so no sentence can drift back to the
five-column, match-by-name program:

* the column help and the upload's layout choice name the columns the READER reads (a workbook
  built from the help's own letters is read back, not a string compared with a string);
* the matching rules no longer say the sheet has no id to follow — and each rule the page states
  about Unique IDs is executed here (a rename is one item; a logic link survives it);
* the link picker never cuts a swimlane's name (it cut a long one at 56 characters);
* the CHANGE LOG is on the page, cell for cell the engine's ``change_log``, and in the Excel
  export; the DATA tables show the ids; a list without the column shows the tables it always did;
* the page says HOW the lists were matched, heads repeated Unique IDs apart from duplicate
  names, and names the rows a full slide leaves off in a warning of their own.

Red-first (2026-11-30): run against the tree before this stage (2298d423) every test here fails
— by value where the old page said something else, on a missing name where the page said nothing
at all; the mutation twins carry the teeth for the second kind, each red BY NAME.
"""

from __future__ import annotations

import datetime as dt
import html
import io
import re
import zipfile
from typing import Any

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.reports.xlsx_read import read_xlsx
from schedule_forensics.web import lodestar_studio as studio
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.lodestar_desk import LodestarState
from schedule_forensics.web.onepager_common import COMPARE_EXPLAINER
from web.marco_kit import marco_of
from web.onepager_twin import twin_xlsx

TODAY = dt.date(2027, 5, 1)
HEAD6 = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
HEAD5 = ("Swimlane Name", "Task", "Start", "Finish", "Complete")
#: A PRIOR / CURRENT pair that exercises every Unique-ID rule at once: 2 is RENAMED and slips, 1
#: MOVES swimlane and slips, 3 pulls in, 4 is new, 7 is gone, 5 repeats in the prior list (so it
#: identifies neither row) and one current row has no id at all. The current list is in ANOTHER
#: ROW ORDER than the prior one.
PRIOR6: tuple[tuple[object, ...], ...] = (
    HEAD6,
    ("Flight", 1, "Boots 1", "6/1/2027", "6/1/2027", ""),
    ("Flight", 2, "Boots 2", "3/28/2028", "3/28/2028", ""),
    ("Dallas", 3, "Lander Campaign", "4/20/2027", "7/15/2027", ""),
    ("Crew", 5, "MET Testing", "12/1/2026", "3/31/2027", ""),
    ("Crew", 5, "MET Again", "12/1/2026", "3/31/2027", ""),
    ("Crew", 7, "Readiness", "2/1/2027", "2/1/2027", ""),
)
CURRENT6: tuple[tuple[object, ...], ...] = (
    HEAD6,
    ("Crew", 5, "MET Testing", "12/1/2026", "4/30/2027", "Complete"),
    ("Flight", 2, "Boots Two", "5/15/2028", "5/15/2028", ""),
    ("Dallas", 1, "Boots 1", "6/27/2027", "6/27/2027", ""),
    ("Dallas", 3, "Lander Campaign", "4/20/2027", "6/20/2027", ""),
    ("Dallas", "", "No id here", "4/20/2027", "6/20/2027", ""),
    ("Dallas", 4, "CDR", "9/25/2027", "9/25/2027", ""),
)


def _five(rows: tuple[tuple[object, ...], ...]) -> tuple[tuple[object, ...], ...]:
    """The same rows as a list WITHOUT the Unique-ID column — what LODESTAR 2.1 read."""
    return tuple((r[0], *r[2:]) for r in rows)


@pytest.fixture
def session() -> SessionState:
    return SessionState()


@pytest.fixture
def state(session: SessionState) -> LodestarState:
    """What the two pages hold: Marco's session, found on Polaris²'s."""
    st = marco_of(session)
    st.onepager_today = TODAY
    return st


@pytest.fixture
def client(session: SessionState, state: LodestarState) -> TestClient:
    return TestClient(create_app(session))


def _compare(client: TestClient, prior: tuple, current: tuple) -> str:
    for slot, rows, name in (("prior", prior, "prior.xlsx"), ("current", current, "current.xlsx")):
        r = client.post(
            "/onepager-compare/upload",
            files={"file": (name, twin_xlsx(rows, omit_blank=True), "application/octet-stream")},
            data={"slot": slot},
            follow_redirects=False,
        )
        assert r.status_code == 303
    return client.get("/onepager-compare").text


def _timeline(client: TestClient, rows: tuple, name: str = "list.xlsx") -> str:
    r = client.post(
        "/onepager/upload",
        files={"file": (name, twin_xlsx(rows, omit_blank=True), "application/octet-stream")},
        follow_redirects=False,
    )
    assert r.status_code == 303
    return client.get("/onepager").text


def _text(fragment: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", fragment))


def _table(page: str, name: str) -> tuple[list[str], list[list[str]]]:
    """``(header cells, body rows)`` of the page's table whose caption (or, for a table with none,
    whose card's heading) starts with ``name``, as text."""
    m = re.search(
        rf'<(?:caption|div class="ls-card-head ls-kicker")>{re.escape(name)}\b[^<]*'
        r"</(?:caption|div)>(?:<table[^>]*>)?(.*?)</table>",
        page,
        re.S,
    )
    assert m, f"no table named {name} on the page"
    head = [_text(c) for c in re.findall(r"<th>(.*?)</th>", m.group(1).split("<tbody>")[0])]
    body = m.group(1).split("<tbody>")[1]
    rows = [
        [_text(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)]
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", body, re.S)
    ]
    return head, rows


def _notice(page: str, heading: str) -> list[str] | None:
    """The text or the items of the page notice headed ``heading``, a count after it or none
    (``None`` when there is no such notice)."""
    m = re.search(
        rf'<div class="aismat-caveat__title">{re.escape(html.escape(heading.upper()))}'
        r'(?: — \d+(?: OF \d+)?)?</div><div class="aismat-caveat__text">(.*?)</div></div></div>',
        page,
        re.S,
    )
    if m is None:
        return None
    return [_text(x) for x in re.findall(r"<(?:li|div)>(.*?)</(?:li|div)>", m.group(1) + "</div>")]


# ── the column help and the layout choice agree with the READER ───────────────────────────────

#: The help's own description of each column of the template, as ``letter -> the word it uses``.
_HELP_COLUMNS = {
    "A": "swimlane",
    "B": "Unique ID",
    "C": "task or milestone",
    "D": "start",
    "E": "finish",
    "F": "complete",
}


def _help_letters(text: str) -> dict[str, str]:
    """``letter -> the next 40 characters`` for the help's FIRST mention of each column letter —
    its statement of the template's layout."""
    plain = " ".join(_text(text).split())
    return {
        m.group(1): plain[m.end() : m.end() + 40]
        for m in reversed(list(re.finditer(r"\b([A-F]) (?=the |complete)", plain)))
    }


def test_the_column_help_names_the_columns_the_reader_reads(client: TestClient) -> None:
    """A workbook laid out as the help says — its letters, in its order — is READ with the
    Unique ID in B, the dates in D and E and the status in F; and the help says so."""
    assert page_timeline.COLUMNS_HELP in client.get("/onepager").text
    said = _help_letters(page_timeline.COLUMNS_HELP)
    for letter, word in _HELP_COLUMNS.items():
        assert said[letter].startswith(("the " + word, word, "the task's " + word)), (letter, said)
    # the reader, on the template the help describes: what it read is what the help says
    rows = [list(HEAD6), ["Flight", "17", "Boots 1", "6/1/2027", "6/27/2027", "Complete"]]
    read = op.read_sheet(rows)
    (item,) = read.items
    assert read.uid_column == "B" and item.uid == "17"  # B: the Unique ID
    assert item.name == "Boots 1" and item.lane == "Flight"  # C, A
    assert (item.start, item.finish) == (dt.date(2027, 6, 1), dt.date(2027, 6, 27))  # D, E
    assert read.status_column == "F" and item.complete is True  # F
    assert op.layout_name(op.START_FINISH, "B") == "D start · E finish · F complete"
    # ... and the five-column list the help says is still read, is — one letter to the left
    plain = " ".join(_text(page_timeline.COLUMNS_HELP).split())
    assert "A swimlane, B name, C start, D finish, E complete" in plain
    legacy = op.read_sheet([list(HEAD5), ["Flight", "Boots 1", "6/1/2027", "6/27/2027", "Done"]])
    assert legacy.uid_column == "" and legacy.status_column == "E" and legacy.items[0].complete


def test_mutation_the_five_column_help_is_named_by_its_column(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the help as LODESTAR 2.1 worded it (B the name, C start, D finish, E complete)
    — the same reading names the first column it gets wrong."""
    old = (
        "<b>A</b> the swimlane name, <b>B</b> the task or milestone name, <b>C</b> the "
        "<b>start</b> date, <b>D</b> the <b>finish</b> date, <b>E</b> complete."
    )
    monkeypatch.setattr(page_timeline, "COLUMNS_HELP", old)
    said = _help_letters(page_timeline.COLUMNS_HELP)
    wrong = [
        letter
        for letter, word in _HELP_COLUMNS.items()
        if not said.get(letter, "").startswith(("the " + word, word, "the task's " + word))
    ]
    assert wrong == ["B", "C", "D", "E", "F"], (wrong, said)


def test_the_layout_choice_names_no_column_letter(client: TestClient) -> None:
    """The upload's layout choice is made BEFORE the workbook is read: a letter in it is wrong
    for one of the two kinds of list (it said "C start · D finish · E complete"; a list with
    the Unique-ID column has them in D, E and F)."""
    labels = [label for _value, label in page_timeline.LAYOUT_OPTIONS]
    assert [v for v, _l in page_timeline.LAYOUT_OPTIONS] == [
        "auto",
        op.START_FINISH,
        op.DATE_STATUS,
    ]
    for label in labels:
        assert not re.search(r"\b[A-F]\b", label), label
    # ... and it is the choice at each slot of the pages
    for path, slots in (("/onepager", 1), ("/onepager-compare", 2)):
        picks = re.findall(r'<select name="layout"[^>]*>(.*?)</select>', client.get(path).text)
        assert len(picks) == slots, path
        for pick in picks:
            assert re.findall(r"<option[^>]*>([^<]*)<", pick) == [html.escape(x) for x in labels]


# ── the matching rules ────────────────────────────────────────────────────────────────────────


def test_the_rules_no_longer_say_the_sheet_has_no_id_to_follow(client: TestClient) -> None:
    empty = client.get("/onepager-compare").text
    rules = page_compare._RULES
    for gone in ("no id to follow", "the only key the list carries"):
        assert gone not in rules and gone not in empty, gone
    assert "matched by its Unique ID" in rules and "the order of the rows never matters" in rules
    assert "<b>The change log.</b>" in rules and "CHANGE SUMMARY" in rules
    # seven paragraphs, each on the page
    paras = re.findall(r"<p>.*?</p>", rules, re.S)
    assert len(paras) == 7 and all(p in empty for p in paras)
    # the explainer, on the page beside the slide, describes the slide as it is drawn now
    what, how, why = COMPARE_EXPLAINER
    page = html.unescape(_compare(client, PRIOR6, CURRENT6))
    for part in (what, how, why):
        assert page.count(f"</b> {part}</p>") == 1, part[:60]
    assert "arrow with +N" not in how and "never beside the item" in how
    assert "Unique ID" in how and "Unique ID" in why


def test_each_rule_the_page_states_about_unique_ids_is_what_the_program_does(
    client: TestClient, state: LodestarState
) -> None:
    """The rules are claims; this executes them on the pair above. "Whatever row it sits on,
    whatever it is called and whatever swimlane it is under now … one item, drawn once, under
    its CURRENT name and in its CURRENT swimlane, and the change is written in the change log"."""
    page = _compare(client, PRIOR6, CURRENT6)
    doc = page_compare.onepager_compare_doc(state)
    assert doc is not None
    by_uid = {r.uid: r for r in doc.rows if r.matched}
    renamed, moved = by_uid["2"], by_uid["1"]
    assert (renamed.name, renamed.prior_name, renamed.status) == ("Boots Two", "Boots 2", "slipped")
    assert (moved.lane, moved.prior_lane, moved.status) == ("Dallas", "Flight", "slipped")
    # ONE item each: neither is counted as a removal and an addition
    assert sorted(r.name for r in doc.rows if r.status == oc.ADDED) == ["CDR", "No id here"]
    assert "Boots 2" not in {r.name for r in doc.rows}
    lay = page_compare.onepager_compare_layout(state, TODAY)
    assert lay is not None
    drawn = {p.name: lay.lanes[p.lane].name for p in lay.items}
    assert drawn["Boots Two"] == "Flight" and drawn["Boots 1"] == "Dallas"
    # ... "and the change is written in the change log"
    log = {e.name: e.text for e in oc.change_log(doc)}
    assert log["Boots Two"] == "renamed (was “Boots 2”); moved +48 cal d (3/28/28 to 5/15/28)"
    assert log["Boots 1"] == "swimlane was “Flight”; moved +26 cal d (6/1/27 to 6/27/27)"
    assert "renamed (was “Boots 2”)" in _text(page)
    # "the slide writes no variance beside an item — it writes each item's own dates, a bar's
    # at its two ends and a diamond's after its name" (the rule's words since LODESTAR 2.4; with
    # the switch off they are 2.2's "its label carries the item's own dates")
    labels = {p.name: (p.label, p.delta) for p in lay.items}
    assert labels["Boots Two"] == ("Boots Two (5/15/28)", "")
    # MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02 — dates at the bar): this pinned the bar's
    # ONE label, "Lander Campaign (4/20/27 to 6/20/27)" with an en dash. The item's own dates
    # are still what the slide writes beside it — as two runs at the ends of its bar, the name
    # a run of its own (the one-string label is pinned with the switch off in
    # tests/reports/test_onepager.py).
    assert labels["Lander Campaign"] == ("Lander Campaign", "")
    campaign = next(p for p in lay.items if p.name == "Lander Campaign")
    assert (campaign.start_label, campaign.finish_label) == ("4/20/27", "6/20/27")


def test_without_the_column_the_same_pair_reads_as_the_rules_say_it_does(
    client: TestClient, state: LodestarState
) -> None:
    """The control (what makes the test above able to fail): the same rows WITHOUT the column
    are matched by name — the rename and the swimlane move each read as one REMOVED and one
    NEW, exactly as the rules say a list without the column is read."""
    _compare(client, _five(PRIOR6), _five(CURRENT6))
    doc = page_compare.onepager_compare_doc(state)
    assert doc is not None and doc.uid_pairs == 0
    added = {r.name for r in doc.rows if r.status == oc.ADDED}
    removed = {(r.lane, r.name) for r in doc.rows if r.status == oc.REMOVED}
    assert "Boots Two" in added and ("Flight", "Boots 2") in removed  # the rename
    assert ("Flight", "Boots 1") in removed  # the swimlane move: removed there ...
    assert any(
        r.name == "Boots 1" and r.lane == "Dallas" and r.status == oc.ADDED for r in doc.rows
    )
    assert not any(r.prior_name or r.prior_lane for r in doc.rows)


def _link_then_next_months_list(ids: bool) -> tuple[LodestarState, object]:
    """Link the first list's two tasks, then load next month's list — both tasks renamed or
    moved to another swimlane, both slipped — and lay the slide out."""
    first = (HEAD6, *PRIOR6[1:3])
    later = (HEAD6, ("Dallas", 2, "Boots Two", "5/15/2028", "5/15/2028", ""), CURRENT6[3])
    st = marco_of(SessionState())
    for step, rows in enumerate((first, later)):
        book = twin_xlsx(rows if ids else _five(rows), omit_blank=True)
        actions.load_list(st, "list.xlsx", book, max_bytes=10**7)
        if step == 0:
            (a, _la, _ra), (b, _lb, _rb) = page_timeline.linkable_items(st)
            actions.edit_links(st, "timeline", "add", a, b, "FS")
            lay = page_timeline.onepager_layout(st, TODAY)
            assert lay is not None and len(lay.links) == 1
    return st, page_timeline.onepager_layout(st, TODAY)


@pytest.mark.parametrize("ids", [True, False])
def test_a_logic_link_survives_a_rename_only_where_the_list_has_unique_ids(ids: bool) -> None:
    """The rules: "A link keeps its items by their Unique ID where the list has one — so it
    survives a rename, a swimlane move, a slip and next month's list — and otherwise by swimlane
    and name". Both halves, executed (the engine has done this since the data stage of
    ADR-0545; the sentence that says so is this stage's — its teeth are the twin below)."""
    assert "A link keeps its items by their Unique ID where the list has one" in page_compare._RULES
    st, lay = _link_then_next_months_list(ids)
    assert lay is not None
    if ids:
        assert len(lay.links) == 1 and lay.link_notes == []  # type: ignore[attr-defined]
        (link,) = st.onepager_links
        assert (link.pred_label, link.succ_label) == (
            "Dallas · Boots 1 (6/27/27)",
            "Dallas · Boots Two (5/15/28)",
        )
    else:
        assert lay.links == [] and len(lay.link_notes) == 1  # type: ignore[attr-defined]
        assert "is no longer in the list" in lay.link_notes[0]  # type: ignore[attr-defined]


def test_mutation_keyed_as_lodestar_2_1_keyed_them_the_link_is_lost_on_the_rename(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: every item keyed by swimlane and name whatever its Unique ID (2.1's keys) —
    the same list WITH ids loses the link, which is what the sentence in the rules denies."""
    monkeypatch.setattr(op, "item_keys", op.name_keys)
    monkeypatch.setattr(op, "key_aliases", lambda items: {})
    _st, lay = _link_then_next_months_list(True)
    assert lay is not None
    assert lay.links == [] and len(lay.link_notes) == 1  # type: ignore[attr-defined]


# ── the link picker never cuts a swimlane's name ──────────────────────────────────────────────

LONG_LANE = "INTEGRATED PROPULSION AND CRYOGENIC FLUID MANAGEMENT QUALIFICATION CAMPAIGN (STAGE 2)"
LONG_ITEM = "Integrated vehicle stack qualification test campaign, acoustic and thermal"


def test_an_option_never_cuts_the_swimlanes_name() -> None:
    """Every swimlane length from 1 to 120 characters, with an item name long enough to be cut:
    the option starts with the WHOLE swimlane name; only the item part is ever cut, and it
    always keeps its row."""
    for n in range(1, 121):
        lane = (LONG_LANE * 2)[:n].rstrip() or "X"
        label = f"{lane} · {LONG_ITEM} (2/1/27 to 4/15/27)"
        text = page_timeline.option_label(label, 3, lane)
        assert text.startswith(f"{lane} · "), (n, text)
        assert text.endswith(" — row 3") and "…" in text, (n, text)
        item = text[len(lane) + 3 : -len(" — row 3")]
        assert item.endswith("…") and LONG_ITEM.startswith(item[:-1]) and len(item) >= 24, (n, item)
    # a short label is whole; a label that names no swimlane is cut as it always was
    assert page_timeline.option_label("Alpha · Build (4/15/27)", 2, "Alpha") == (
        "Alpha · Build (4/15/27) — row 2"
    )
    assert page_timeline.option_label("x" * 57, 7) == "x" * 55 + "… — row 7"


def test_a_short_swimlanes_option_is_what_lodestar_2_1_showed() -> None:
    """DERIVED 2026-11-30 on the tree before this stage (2298d423) by calling its
    ``option_label(label, 3)``: with a swimlane short enough the new rule changes nothing."""
    label = f"Alpha · {LONG_ITEM} (2/1/27 to 4/15/27)"
    was = "Alpha · Integrated vehicle stack qualification test cam… — row 3"
    assert page_timeline.option_label(label, 3, "Alpha") == was
    assert page_timeline.option_label(label, 3) == was  # ... and so does not knowing the lane


@pytest.mark.parametrize("compare", [False, True])
def test_the_pages_link_picker_shows_a_long_swimlane_name_whole(
    client: TestClient, compare: bool
) -> None:
    rows = (
        HEAD6,
        (LONG_LANE, 1, LONG_ITEM, "2/1/2027", "4/15/2027", ""),
        (LONG_LANE, 2, "Ship", "7/15/2027", "7/15/2027", ""),
    )
    page = _compare(client, rows, rows) if compare else _timeline(client, rows)
    options = [
        (html.unescape(title), html.unescape(text))
        for title, text in re.findall(r'<option value="[0-9a-f]+" title="([^"]*)">([^<]*)<', page)
    ]
    assert len(options) == 4  # two items, in the From and the To select
    for title, text in options:
        assert title.startswith(f"{LONG_LANE} · ") and text.startswith(f"{LONG_LANE} · "), text
    cut = [text for _title, text in options if "…" in text]
    assert len(cut) == 2 and all(LONG_LANE in t and t.endswith(" — row 2") for t in cut)


def test_mutation_the_56_character_cut_takes_the_swimlane_name_with_it(
    monkeypatch: pytest.MonkeyPatch, client: TestClient
) -> None:
    """MUTATION: ``option_label`` as it was — the whole label cut at 56 characters — and the
    page's own picker shows the swimlane's name cut short, by name."""

    def old(label: str, row: int | None, lane: str = "", place: str = "") -> str:
        text = label if len(label) <= 56 else label[:55] + "…"
        return f"{text} — row {row}" if row else text

    monkeypatch.setattr(studio, "option_label", old)
    rows = (HEAD6, (LONG_LANE, 1, LONG_ITEM, "2/1/2027", "4/15/2027", ""))
    page = _timeline(client, rows)
    texts = [
        html.unescape(t)
        for t in re.findall(r'<option value="[0-9a-f]+" title="[^"]*">([^<]*)<', page)
    ]
    assert len(texts) == 2 and all(not t.startswith(f"{LONG_LANE} · ") for t in texts), texts
    assert texts[0] == LONG_LANE[:55] + "… — row 2"


# ── the change log, on the page and in the workbook ───────────────────────────────────────────


def test_the_change_log_on_the_page_is_the_engines_change_log_cell_for_cell(
    client: TestClient, state: LodestarState
) -> None:
    page = _compare(client, PRIOR6, CURRENT6)
    doc = page_compare.onepager_compare_doc(state)
    assert doc is not None
    log = oc.change_log(doc)
    head, rows = _table(page, "Change log")
    assert head == [
        "Unique ID",
        "Swimlane",
        "Item",
        "Status",
        "Change",
        "Prior row",
        "Current row",
        "Prior schedule",
        "Current schedule",
    ]
    assert rows == [
        [
            e.uid or "—",
            e.lane,
            e.name,
            e.status,
            e.text,
            str(e.prior_row or "—"),
            str(e.current_row or "—"),
            "prior.xlsx" if e.status != oc.ADDED else "—",
            "current.xlsx" if e.status != oc.REMOVED else "—",
        ]
        for e in log
    ]
    # every kind of entry the operator asked for is in this pair's log
    said = " | ".join(r[4] for r in rows)
    for kind in (
        "renamed (was “Boots 2”)",
        "swimlane was “Flight”",
        "finish +30 cal d",
        "new",
        "removed",
    ):
        assert kind in said, kind
    assert len(rows) == 8 and not any("unchanged" in r[3] for r in rows)
    # the table says what it is the record of, and the page's Excel button exports it
    caption = re.search(r"<caption>(Change log — .*?)</caption>", page)
    assert caption and "every compared item that is not plainly unchanged" in caption[1]
    assert re.search(r'<a [^>]*href="/export/xlsx/onepager-compare"[^>]*download', page)


def test_the_workbooks_change_log_sheet_holds_the_same_entries(
    client: TestClient, state: LodestarState
) -> None:
    page = _compare(client, PRIOR6, CURRENT6)
    head, rows = _table(page, "Change log")
    got = client.get("/export/xlsx/onepager-compare")
    assert got.status_code == 200
    sheets = read_xlsx(got.content)
    name = next(n for n in sheets if n.startswith("Change log"))
    sheet = [r for r in sheets[name] if any(c.strip() for c in r)]
    at = next(i for i, r in enumerate(sheet) if r[:2] == ["Unique ID", "Swimlane"])
    wide = len(head)
    body = [
        [c or "—" for c in (r + [""] * wide)[:wide]] for r in sheet[at + 1 : at + 1 + len(rows)]
    ]
    assert sheet[at] == head and body == rows


def test_an_unchanged_pair_says_so_instead_of_showing_an_empty_table(client: TestClient) -> None:
    page = _compare(client, PRIOR6, PRIOR6)
    _head, rows = _table(page, "Change log")
    assert rows == [[page_compare.NO_CHANGES]]


def test_a_pair_without_the_column_shows_the_tables_it_always_did(client: TestClient) -> None:
    """No Unique ID, Prior name or Prior swimlane column anywhere for two five-column lists —
    and the change log still lists what moved."""
    page = _compare(client, _five(PRIOR6), _five(CURRENT6))
    for name in ("Compared rows", "Per-swimlane summary", "Change log"):
        head, _rows = _table(page, name)
        never = {"Unique ID", "Prior name", "Prior swimlane", "Renamed", "Swimlane changed"}
        assert not never & set(head), (name, head)
    head, rows = _table(page, "Change log")
    assert head == [
        "Swimlane",
        "Item",
        "Status",
        "Change",
        "Prior row",
        "Current row",
        "Prior schedule",
        "Current schedule",
    ]
    assert ["Dallas", "Lander Campaign", "pulled in"] in [r[:3] for r in rows]


def test_the_data_tables_show_each_rows_unique_id_and_what_it_was_called(
    client: TestClient, state: LodestarState
) -> None:
    page = _compare(client, PRIOR6, CURRENT6)
    head, rows = _table(page, "Compared rows")
    assert head[-5:-2] == ["Unique ID", "Prior name", "Prior swimlane"]
    by_name = {r[1]: r[-5:-2] for r in rows}
    assert by_name["Boots Two"] == ["2", "Boots 2", "—"]
    assert by_name["Boots 1"] == ["1", "—", "Flight"]
    assert by_name["No id here"] == ["—", "—", "—"]
    head, rows = _table(page, "Per-swimlane summary")
    assert head[-2:] == ["Renamed", "Swimlane changed"]
    total = next(r for r in rows if r[0] == "Total")
    assert total[-2:] == ["1", "1"]
    # the Timeline's drawer: the id where the sheet has it, after the swimlane
    head, rows = _table(_timeline(client, CURRENT6), "Parsed rows")
    assert head == [
        "Swimlane",
        "Unique ID",
        "Item",
        "Type",
        "Start",
        "Finish",
        "Complete",
        "Row",
        "Schedule",
    ]
    cells = [r[:3] for r in rows]
    assert ["Flight", "2", "Boots Two"] in cells and ["Dallas", "—", "No id here"] in cells


def test_the_timeline_workbook_has_a_unique_id_and_schedule_column_ids_only_from_a_list_with_them(
    state: LodestarState,
) -> None:
    # RENAMED for LODESTAR 2.6 (lead ruling): was
    # ``test_the_timeline_workbook_carries_the_unique_id_only_for_a_list_that_has_it`` — since
    # 2.6 every list's sheet has the Unique ID column; only the ids themselves are a list's own.
    for rows, ids in ((CURRENT6, True), (_five(CURRENT6), False)):
        actions.load_list(state, "l.xlsx", twin_xlsx(rows, omit_blank=True), max_bytes=10**7)
        ts = actions.onepager_workbook(state, TODAY)
        assert not isinstance(ts, str)
        table = ts.tables[0]
        legacy = ("Swimlane", "Item", "Type", "Start", "Finish", "Source row")
        # LODESTAR 2.6 (the operator's request of 2026-12-18; lead ruling: "Unique ID" on every
        # task table): a list WITH the column keeps its id where it always was, and every list
        # ends with "Schedule" (the file); a list WITHOUT one gains an EMPTY "Unique ID" column
        # before it (was: the legacy header alone — "only for a list that has it" no longer holds
        # for the header; the ids are still only a list's own)
        if ids:
            assert table.headers == (*legacy, "Unique ID", "Schedule")
            assert [r[-2] for r in table.rows] == ["5", "2", "1", "3", None, "4"]
        else:
            assert table.headers == (*legacy, "Unique ID", "Schedule")
            assert [r[-2] for r in table.rows] == [None] * 6
        assert {r[-1] for r in table.rows} == {"l.xlsx"}
        assert render_xlsx(ts)  # and it still renders


# ── how the lists were matched, repeated ids, rows left off ───────────────────────────────────


def test_the_page_says_how_the_two_lists_were_matched(client: TestClient) -> None:
    """Three modes, three sentences — each one checked against the comparison it describes."""
    both = _notice(_compare(client, PRIOR6, CURRENT6), page_compare.MATCHING_HEAD)
    assert both is not None and len(both) == 1
    assert both[0].startswith(
        "By Unique ID: 3 of the 4 matched item(s) are paired by the Unique ID"
    )
    assert "the other 1 matched by swimlane and name" in both[0]
    one = _notice(_compare(client, PRIOR6, _five(CURRENT6)), page_compare.MATCHING_HEAD)
    assert one is not None and one[0].startswith(
        "By swimlane and name: only the PRIOR list carries Unique IDs (the current list has none)"
    )
    neither = _notice(_compare(client, _five(PRIOR6), _five(CURRENT6)), page_compare.MATCHING_HEAD)
    assert neither is not None and neither[0].startswith(
        "By swimlane and name: neither list has a Unique ID column"
    )
    assert "column B, headed Unique ID" in neither[0]


def test_the_matching_sentences_counts_are_the_comparisons_own(
    client: TestClient, state: LodestarState
) -> None:
    """The figures in the sentence are recomputed here from the rows: pairs made by id, and
    matched rows in all."""
    for slot, rows in (("prior", PRIOR6), ("current", CURRENT6)):
        actions.load_compare(
            state, slot, f"{slot}.xlsx", twin_xlsx(rows, omit_blank=True), max_bytes=10**7
        )
    doc = page_compare.onepager_compare_doc(state)
    assert doc is not None
    matched = [r for r in doc.rows if r.matched]
    # by id: 2 (renamed), 1 (moved), 3 — and MET Testing by NAME, its id being on two prior rows
    assert doc.uid_pairs == 3 and len(matched) == 4
    assert {r.name for r in matched} == {"Boots Two", "Boots 1", "Lander Campaign", "MET Testing"}
    said = _notice(client.get("/onepager-compare").text, page_compare.MATCHING_HEAD)
    assert said and f"{doc.uid_pairs} of the {len(matched)} matched item(s)" in said[0]


def test_repeated_unique_ids_are_headed_apart_from_duplicate_names(client: TestClient) -> None:
    """Rows whose Unique ID repeats ARE compared (by swimlane and name): they were listed under
    "Duplicate names — compared with nothing", which is false of them."""
    page = _compare(client, PRIOR6, CURRENT6)
    repeated = _notice(page, page_compare.REPEATED_IDS_HEAD)
    assert repeated is not None and len(repeated) == 1
    assert repeated[0].startswith("prior.xlsx rows 5, 6: the Unique ID “5” is on 2 rows")
    assert _notice(page, page_compare.DUPLICATES_HEAD) is None
    # a real DUPLICATE NAME pair still gets its own heading — and only that one
    dup_prior = (
        HEAD5,
        ("F", "Review", "3/1/2027", "3/1/2027", ""),
        ("F", "Review", "6/1/2027", "6/1/2027", ""),
    )
    dup_current = (
        HEAD5,
        ("F", "Review", "3/9/2027", "3/9/2027", ""),
        ("F", "Review", "6/20/2027", "6/20/2027", ""),
    )
    page = _compare(client, dup_prior, dup_current)
    dups = _notice(page, page_compare.DUPLICATES_HEAD)
    assert dups is not None and "compared with nothing (ambiguous)" in dups[0]
    assert _notice(page, page_compare.REPEATED_IDS_HEAD) is None


def test_the_split_is_by_the_sentences_end_whatever_the_names_say() -> None:
    """A duplicate-name problem that QUOTES the repeated-id wording in a swimlane's name is still
    a duplicate-name problem: the split reads the sentence's constant END."""
    lane = f"the Unique ID “5” is on 2 {oc.UID_PROBLEM_END}"
    name_problem = (
        f"a.xlsx rows 2, 3 and b.xlsx rows 2, 3 ({lane} · Review): the name repeats under this "
        "swimlane and these copies carry dates that match no copy in the other list — compared "
        "with nothing (ambiguous)"
    )
    id_problem = f"a.xlsx rows 5, 6: the Unique ID “5” is on 2 {oc.UID_PROBLEM_END}"
    assert oc.split_problems((name_problem, id_problem)) == ((name_problem,), (id_problem,))
    assert oc.split_problems(()) == ((), ())


def _capacity_rows(n: int) -> tuple[tuple[object, ...], ...]:
    """``n`` activities in ONE swimlane that all overlap — each needs a row of its own, and 130
    of them are more rows than one slide holds at the smallest size."""
    start = dt.date(2027, 1, 4)
    out: list[tuple[object, ...]] = [HEAD6]
    for i in range(n):
        first = start + dt.timedelta(days=i % 3)
        last = first + dt.timedelta(days=60)
        out.append(
            ("Flight", 1000 + i, f"Row {i:03d}", f"{first:%m/%d/%Y}", f"{last:%m/%d/%Y}", "")
        )
    return tuple(out)


def _slides(download: object) -> int:
    """The slide parts of an exported deck (LODESTAR 2.5: an export draws every row once)."""
    data = getattr(download, "content", None)
    assert isinstance(data, bytes), download
    names = zipfile.ZipFile(io.BytesIO(data)).namelist()
    return sum(1 for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n))


def _state(client: TestClient, page: str) -> dict[str, Any]:
    """What the page's script paints from; of a deck of two or more, every slide (``pages``)."""
    got = client.get("/onepager/api/state", params={"page": page})
    assert got.status_code == 200
    return dict(got.json())


def _pages(client: TestClient, page: str) -> dict[str, Any]:
    state = _state(client, page)
    assert state["pages"], "one slide, no pages"
    return state


def _drawn_names(pages: dict[str, Any]) -> list[str]:
    return [str(it["name"]) for pg in pages["pages"] for it in pg["items"]]


def test_a_list_a_full_slide_cannot_hold_is_drawn_whole_over_the_pages_with_no_left_off_notice(
    client: TestClient, state: LodestarState
) -> None:
    """RE-PINNED BY NAME (LODESTAR 2.5, stage Pq; was ``test_rows_a_full_slide_leaves_off_are_
    named_in_a_warning_of_their_own``): the page lays out the deck — nothing is left off for
    space (ruling 23) — so no row is named in a left-off warning: every row is drawn once over
    the pages, and the page, ▦ DATA, the workbook and the deck agree."""
    page = _timeline(client, _capacity_rows(130), "long.xlsx")
    assert "left off the slide" not in page.lower()
    pages = _pages(client, "timeline")
    assert not any(pg["left_off"] for pg in pages["pages"])
    k = len(pages["pages"])
    names = _drawn_names(pages)
    assert sorted(names) == [f"Row {i:03d}" for i in range(130)], len(names)
    # nothing left off is filed anywhere — the deck's notes are read as assumptions
    assumed = _notice(page, "Read with an assumption") or []
    assert not any("left off the slide" in a for a in assumed), assumed
    said = (
        f"This list needs {k} slides so that its labels stay readable (at least 5.0 pt): every "
        "row of the list is drawn once."
    )
    assert k >= 2 and assumed.count(said) == 1, (k, assumed)
    # every row is still in ▦ DATA ...
    _head, drawer = _table(page, "Parsed rows")
    assert len(drawer) == 130 and "Row 129" in {r[2] for r in drawer}
    # ... and in the workbook — whose export leaves no row off (LODESTAR 2.5, stage Px): its Notes
    # name none, and say how many slides the export's deck takes to draw every row once — the
    # same K the page lays out
    ts = actions.onepager_workbook(state, TODAY)
    assert not isinstance(ts, str)
    assert len(ts.tables[0].rows) == 130
    notes = [str(r[0]) for r in next(t for t in ts.tables if t.title == "Notes").rows]
    assert not any("left off" in x for x in notes), notes
    assert _slides(actions.onepager_pptx(state, TODAY, "CUI", "POLARIS²")) == k
    assert notes.count(said) == 1, (k, notes)


def test_a_slide_that_holds_its_list_says_nothing_about_rows_left_off(
    client: TestClient, state: LodestarState
) -> None:
    page = _timeline(client, CURRENT6)
    assert "left off the slide" not in page.lower()
    lay = page_timeline.onepager_layout(state, TODAY)
    assert lay is not None and lay.left_off == []
    served = _state(client, "timeline")
    assert served["pages"] is None and served["layout"]["left_off"] == []
    ts = actions.onepager_workbook(state, TODAY)
    assert not isinstance(ts, str)
    notes = [str(r[0]) for r in next(t for t in ts.tables if t.title == "Notes").rows]
    assert not any("left off" in x for x in notes)


def test_the_compare_page_draws_every_compared_row_over_its_pages_too(
    client: TestClient, state: LodestarState
) -> None:
    """RE-PINNED BY NAME (LODESTAR 2.5, stage Pq; was ``test_the_compare_page_names_its_left_off_
    rows_too``): the page lays out the deck — nothing is left off for space (ruling 23)."""
    rows = _capacity_rows(130)
    page = _compare(client, rows, rows)
    assert "left off the slide" not in page.lower()
    pages = _pages(client, "compare")
    assert not any(pg["left_off"] for pg in pages["pages"])
    k = len(pages["pages"])
    names = _drawn_names(pages)
    assert names.count("Row 129") == 1
    assert sorted(names) == [f"Row {i:03d}" for i in range(130)], len(names)
    # the change log and the compared rows are of the LISTS, not of what one slide could draw
    _head, compared = _table(page, "Compared rows")
    assert len(compared) == 130
    # ... and the workbook leaves no row off (LODESTAR 2.5, stage Px): its Notes name none, and
    # say how many slides the export's deck takes to draw every compared row once — the same K
    # the page lays out
    ts = actions.compare_workbook(state, TODAY)
    assert not isinstance(ts, str)
    notes = [str(r[0]) for r in next(t for t in ts.tables if t.title == "Notes").rows]
    assert not any("left off" in x for x in notes), notes
    assert _slides(actions.compare_pptx(state, TODAY, "CUI", "POLARIS²")) == k
    said = (
        f"This comparison needs {k} slides so that its labels stay readable (at least 5.0 pt): "
        "every compared row is drawn once."
    )
    assert k >= 2 and notes.count(said) == 1, (k, notes)
    assert (_notice(page, "Read with an assumption") or []).count(said) == 1
    compared_table = next(t for t in ts.tables if t.title.startswith("Compared items"))
    assert len(compared_table.rows) == 130


def test_mutation_a_page_laid_out_from_the_old_slide_leaves_rows_off_and_files_them_as_assumed(
    monkeypatch: pytest.MonkeyPatch, client: TestClient, state: LodestarState
) -> None:
    """MUTATION (RE-AIMED BY NAME, stage Pq; was ``test_mutation_without_the_notice_the_left_off_
    rows_are_filed_as_an_assumption`` — its patch of ``left_off_block`` went inert when the page
    stopped calling it): the page laid out from the OLD one-slide seam, as a one-page deck — and
    the same reads name it: no pages blob, the slide short of 130 rows with its own left-off
    names, and the old slide's left-off sentence filed under "Read with an assumption"."""
    real = page_timeline.onepager_layout

    def old_slide(st: SessionState, today: dt.date, prepared: dt.date | None = None) -> object:
        lay = real(st, today, prepared)
        if lay is None:
            return None
        return op.Deck((lay,), (lay.row_h, lay.label_pt), ((),), ((),))

    monkeypatch.setattr(studio, "onepager_deck", old_slide, raising=True)
    page = _timeline(client, _capacity_rows(130), "long.xlsx")
    with pytest.raises(AssertionError, match="one slide, no pages"):
        _pages(client, "timeline")
    slide = _state(client, "timeline")["layout"]
    assert len(slide["items"]) < 130 and slide["left_off"], len(slide["items"])
    assumed = _notice(page, "Read with an assumption") or []
    assert any(a.startswith("left off the slide (") for a in assumed)


# ── the words around the slide ────────────────────────────────────────────────────────────────


def test_the_takeaway_lines_describe_the_labels_and_the_matching_as_drawn(
    client: TestClient, state: LodestarState, monkeypatch: pytest.MonkeyPatch
) -> None:
    timeline = _text(_timeline(client, CURRENT6))
    assert "labelled with its name and finish date" not in timeline
    # MOVED BY NAME (LODESTAR 2.4, dates at the bar, 2026-12-02): the line said "Every bar is
    # labelled with its name and its start and finish dates" — true of 2.2's one label, not of a
    # bar whose dates stand at its two ends. It says what the slide draws now; with the switch
    # off it says 2.2's words again (the page reads the switch when it renders)
    assert "its start date at its left end and its finish date at its right end" in timeline
    assert "its name and its start and finish dates" not in timeline
    lay = page_timeline.onepager_layout(state, TODAY)
    assert lay is not None
    # MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02 — dates at the bar): the bar's pin was ONE
    # label, "Lander Campaign (4/20/27 to 6/20/27)" with an en dash; its name and its start and
    # finish dates are three runs now. A milestone keeps its one label (flag G1).
    shown = {p.name: (p.label, p.start_label, p.finish_label) for p in lay.items}
    assert shown["Lander Campaign"] == ("Lander Campaign", "4/20/27", "6/20/27")  # both dates
    assert shown["CDR"] == ("CDR (9/25/27)", "", "")  # a milestone: its one date
    with_ids = _text(_compare(client, PRIOR6, CURRENT6))
    assert "Items are matched by Unique ID" in with_ids and "no id to follow" not in with_ids
    assert "how far is in the CHANGE SUMMARY beside its swimlane and in the change log" in with_ids
    without = _text(_compare(client, _five(PRIOR6), _five(CURRENT6)))
    assert "No item was matched by a Unique ID" in without
    # each slot says whether its list carries the column
    page = _compare(client, PRIOR6, _five(CURRENT6))
    slots = [_text(x) for x in re.findall(r"<div class=ls-slot-info[^>]*>(.*?)</div>", page)]
    assert slots == [
        "Loaded prior.xlsx · 6 item(s) · Unique IDs in column B · no status column.",
        "Loaded current.xlsx · 6 item(s) · column E: 1 complete.",
    ]
    # ... and the switch off: the line is 2.2's again (last — a layout laid out with the switch off
    # must not be the one the lines above read)
    monkeypatch.setattr(op, "DATE_RUNS", False)
    was = _text(_timeline(client, CURRENT6, "off.xlsx"))
    assert "its name and its start and finish dates" in was and "at its left end" not in was
