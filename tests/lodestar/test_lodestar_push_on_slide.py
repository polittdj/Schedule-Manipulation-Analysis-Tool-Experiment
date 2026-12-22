"""Compare's "Pushed by / Why" on the slide (LODESTAR 2.8.1): the switch, its three drawings, what a
pair that cannot be traced says, and the slide's cache.

The operator's request of 2026-12-21, chosen from the pictures on 2026-12-22, and lead A192's
rulings R-A192-4 to -7: OFF by default; ON, every slipped line of a CHANGE SUMMARY box says
what pushed its task, by Unique ID only, on the page, the PowerPoint and the PDF alike. The Excel
columns never depend on it. A comparison that does not hold two schedules keeps the boxes it has
with the switch off, and ONE note says why. The words and the fitting of a box are held by
``tests/reports/test_onepager_push_box.py``; the twin with the switch off is
``test_lodestar_pushed_by.py::test_nothing_of_it_reaches_the_slide_or_its_change_box``.

The schedules are TP4 v3 and v4 (seven slips; UID 24 pushed by 22 AND 23), dropped and mapped
through the real routes. Seen red on the tree before the option, and on the mutants named per test.
"""

from __future__ import annotations

import html
import io
import json
import re
import zipfile
import zlib
from collections.abc import Iterator
from typing import Any

import pytest
import test_lodestar_pushed_by as pushed
from lodestar_probe import request
from schedule_page import JSON_CT, LIST_XLSX, Server, without_record

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.schedule_push import NOT_HELD, NOT_SCHEDULES
from schedule_forensics.web import lodestar_actions as la
from schedule_forensics.web import lodestar_studio as studio
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web.lodestar_history import History
from schedule_forensics.web.lodestar_schedule import MAX_HELD
from schedule_forensics.web.onepager_compare import onepager_compare_deck, onepager_compare_layout

TODAY = pushed.TODAY
ROUTE = "/onepager-compare/push"
KINDS = ("pptx", "pdf", "xlsx", "stripped")
#: v3 -> v4: what each slipped task's line ends with, typed (``test_lodestar_pushed_by.V3_V4``).
SAID = (
    "pushed by UID 15",
    "pushed by UID 17",
    "pushed by UID 22, 23",
    "pushed by UID 24",
    "pushed by UID 25",
    "its own duration or progress: it had started by the earlier file, and no finish-to-finish or "
    "start-to-finish predecessor pushed it (its start is history)",
)


def tp4(version: int) -> tuple[str, bytes]:
    name = f"TP4_DataCenter_v{version}.xml"
    return name, (pushed.TP4 / name).read_bytes()


def load(s: Server) -> None:
    """TP4 v3 and v4 dropped on the two slots."""
    for slot, version in (("prior", 3), ("current", 4)):
        s.drop(*tp4(version), slot)


def choose(s: Server) -> None:
    for slot in ("prior", "current"):
        s.press(
            "/onepager-compare/mapping",
            {"slot": slot, "lane": pushed.MAPPING.lane, "include": pushed.MAPPING.include},
        )


def pair(s: Server) -> None:
    load(s)
    choose(s)


@pytest.fixture
def server() -> Iterator[Server]:
    s = Server.start()
    try:
        yield s
    finally:
        s.close()


def boxes(st: LodestarState) -> list[oc.SummaryBox]:
    """Every CHANGE SUMMARY box of the session's deck, through the page's own cached seam."""
    deck = onepager_compare_deck(st, TODAY)
    assert deck is not None
    return [box for page in deck.pages for box in page.summaries]


def texts(st: LodestarState) -> str:
    return " ".join(line for box in boxes(st) for line in box.lines)


def drawn(page: str) -> list[str]:
    """The boxes' lines as the SERVED page's own script paints them (its state blob)."""
    found = re.search(r"<script[^>]*id=\"?lsState\"?[^>]*>(.*?)</script>", page, re.S)
    assert found is not None
    layout = json.loads(found.group(1))["layout"]
    return [line for box in layout["summaries"] for line in box["lines"]]


def pptx_text(blob: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        slides = sorted(n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n))
        xml = " ".join(z.read(n).decode("utf-8") for n in slides)
    return " ".join(html.unescape(t) for t in re.findall(r"<a:t>([^<]*)</a:t>", xml))


def pdf_text(blob: bytes) -> str:
    out = []
    for found in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", blob, re.S):
        try:
            stream = zlib.decompress(found.group(1))
        except zlib.error:
            continue
        for shown in re.findall(rb"\(((?:\\.|[^\\)])*)\) Tj", stream):
            out.append(re.sub(rb"\\([()\\])", rb"\1", shown).decode("cp1252", "replace"))
    return " ".join(out)


def notices(page: str) -> str:
    start = page.index("id=lsNotices")
    return html.unescape(re.sub(r"<[^>]+>", " ", page[start : page.index("<details", start)]))


# ── the three drawings ────────────────────────────────────────────────────────────────────────


def test_on_it_reaches_the_slide_the_powerpoint_and_the_pdf(server: Server) -> None:
    """The twin of ``test_nothing_of_it_reaches_the_slide_or_its_change_box`` with the switch ON:
    the page's layout, the PowerPoint's text and the PDF's say what pushed each of the seven, in
    the same words, "UID" before the numbers — and nothing else of any of the three changed. Off
    again, each is byte for byte what it was. Red with ``pushed`` left out of either argument list
    of ``web/onepager_compare.py``."""
    pair(server)
    off = {kind: server.export(kind, "compare") for kind in ("pptx", "pdf")}
    page_off = " ".join(drawn(server.page("compare").text))
    assert "ushed" not in page_off + pptx_text(off["pptx"]) + pdf_text(off["pdf"])
    server.press(ROUTE, {"push": "on"})
    page = " ".join(drawn(server.page("compare").text))
    assert page == texts(server.state)
    on = {kind: server.export(kind, "compare") for kind in ("pptx", "pdf")}
    for where, text in (
        ("the page", page),
        ("the PowerPoint", pptx_text(on["pptx"])),
        ("the PDF", pdf_text(on["pdf"])),
    ):
        for words in SAID:
            assert f"cal d; {words}" in text, (where, words, text[:3000])
        assert len(re.findall("pushed by UID", text)) == 6, where
        # ...and every line of the boxes is the page's own (a PDF spells other marks its own way)
        lines = [ln for box in boxes(server.state) for ln in box.lines if ln.isascii()]
        assert len(lines) > 15 and [ln for ln in lines if ln not in text] == [], where
    # the old layout seam — the one slide Polaris² would draw — says it too
    layout = onepager_compare_layout(server.state, TODAY)
    assert layout is not None
    assert "pushed by UID 22, 23" in " ".join(ln for b in layout.summaries for ln in b.lines)
    server.press(ROUTE, {"push": "off"})
    assert {kind: server.export(kind, "compare") for kind in off} == off


def test_no_name_of_a_task_that_is_not_drawn_is_on_any_drawing(server: Server) -> None:
    """LAW 1 / G49: a predecessor that is not drawn is a number and nothing else. UID 22 and 23
    renamed to a sentinel and made inactive-by-selection: the include flag leaves them out, so the
    slide draws neither — and UID 24 still says "pushed by UID 22, 23", with neither name on the
    page, the PowerPoint or the PDF. Red on a mutant that names the predecessor."""
    from test_lodestar_pushed_by import sr

    secret = "ZQX SECRET SUBSYSTEM"
    for slot, version in (("prior", 3), ("current", 4)):
        name, data = tp4(version)
        text = data.decode("utf-8")
        for uid in (22, 23):
            block = re.search(rf"<Task>\s*<UID>{uid}</UID>.*?</Task>", text, re.S)
            assert block is not None
            bent = re.sub(r"<Name>[^<]*</Name>", f"<Name>{secret} {uid}</Name>", block.group(0))
            # not on the slide: no swimlane value under the field the slide is mapped to
            bent = re.sub(r"<WBS>[^<]*</WBS>", "<WBS></WBS>", bent)
            text = text.replace(block.group(0), bent)
        assert text.count(secret) == 2
        read = sr.read_mspdi(text.encode(), name)
        assert {t.uid for t in read.tasks} >= {22, 23, 24}
        server.drop(name, text.encode(), slot)
    for slot in ("prior", "current"):
        server.press(
            "/onepager-compare/mapping", {"slot": slot, "lane": "std:WBS", "include": "std:Active"}
        )
    server.press(ROUTE, {"push": "on"})
    assert "pushed by UID 22, 23" in texts(server.state), texts(server.state)
    layout = json.dumps(
        [oc.compare_layout_json(p) for p in onepager_compare_deck(server.state, TODAY).pages]  # type: ignore[union-attr]
    )
    for text in (
        layout,
        pptx_text(server.export("pptx", "compare")),
        pdf_text(server.export("pdf", "compare")),
    ):
        assert "SECRET" not in text


def test_a_window_scopes_it_and_a_proposed_one_shows_it(server: Server) -> None:
    """A date window keeps five of the seven slips off the slide: the box says it of the ones it
    keeps, its pointer counts the rest; the page's own preview of a proposed window says it too."""
    pair(server)
    server.press(ROUTE, {"push": "on"})
    whole = texts(server.state)
    assert whole.count("; pushed by UID") == 6
    window = {"start": "2026-04-01", "end": "2026-04-20"}
    asked = {"page": "compare", "window": list(window.values())}
    got = request(server.port, "POST", "/api/preview", body=json.dumps(asked).encode(),
                  headers=[JSON_CT], timeout=60)  # fmt: skip
    proposed = [ln for b in json.loads(got.body)["layout"]["summaries"] for ln in b["lines"]]
    server.press("/onepager-compare/window", {**window, "action": "apply"})
    view = actions.onepager_compare_view(server.state)[0]
    full = actions.onepager_compare_doc(server.state)
    assert view is not None and full is not None
    kept = [r for r in view.rows if r.status == oc.SLIPPED]
    assert 0 < len(kept) < 7
    text = texts(server.state)
    named = sum(f"{r.name}: " in text for r in view.rows)
    left = len(oc.change_log(full)) - named
    assert " ".join(proposed) == text, "the preview is not the slide the window draws"
    assert left > 0 and text.endswith(f"+{left} more in the change log"), text
    assert text.count("; pushed by UID") + text.count("; its own duration or progress") == len(kept)


def test_white_and_grey_swimlanes_carry_it_too(server: Server) -> None:
    """The two options of 2.8.1 together: the boxes' words are the same on a chosen background,
    and one record (format 7) carries both back."""
    pair(server)
    server.press(ROUTE, {"push": "on"})
    said = texts(server.state)
    lane = onepager_compare_deck(server.state, TODAY).pages[0].lanes[0].name  # type: ignore[union-attr]
    for ground in ("White", "Grey"):
        server.press("/onepager-compare/colours", {"lane1": lane, "ground1": ground})
        deck = onepager_compare_deck(server.state, TODAY)
        assert deck is not None and deck.pages[0].lanes[0].ground == ground
        assert texts(server.state) == said
    rec = sp.build_payload(server.state, "compare", program="x")["lodestar"]
    assert (rec["format"], rec["push"], rec["backgrounds"]) == (7, True, [[lane, "Grey"]])


# ── Excel never depends on it ─────────────────────────────────────────────────────────────────


def test_the_workbooks_tables_are_the_same_on_and_off() -> None:
    """Every table of the workbook but the record's own sheets, cell for cell: the two columns
    answer whatever the switch says."""
    st = pushed._pair()
    off = actions.compare_workbook(st, TODAY)
    st.onepager_compare_push = True
    on = actions.compare_workbook(st, TODAY)
    assert not isinstance(off, str) and not isinstance(on, str)
    differ = [a.title for a, b in zip(off.tables, on.tables, strict=True) if a != b]
    assert differ == ["LODESTAR"], differ  # the record's own settings sheet
    rows = next(t for t in on.tables if t.title.startswith("Compared items"))
    assert rows.headers[-2:] == pushed.PUSH
    assert not any("Pushed by" in str(c) for t in on.tables if t.title == "Notes" for r in t.rows
                   for c in r)  # fmt: skip


# ── the menu entry ────────────────────────────────────────────────────────────────────────────


def entry(page: str) -> tuple[str, str]:
    """The Format menu's entry: ``(its words, what pressing it posts)`` — its one form."""
    forms = re.findall(rf'<form action="{ROUTE}" method=post[^>]*>(.*?)</form>', page, re.S)
    assert len(forms) == 1, len(forms)
    value = re.search(r'<input type=hidden name=push value="(\w+)">', forms[0])
    button = re.search(r"<button type=submit class=ls-menu-item>(.*?)</button>", forms[0])
    assert value is not None and button is not None
    return html.unescape(button.group(1)), value.group(1)


def test_the_entry_shows_and_hides_it_with_scripting_off_one_step_each(server: Server) -> None:
    """A plain form in the Format menu of Compare alone: press Show, the slide says it and the
    entry reads Hide; press Hide, it is gone; each one step, Undo and Redo cover it."""
    pair(server)
    assert ROUTE not in server.page("timeline").text
    assert entry(server.page("compare").text) == ('Show "Pushed by / Why"', "on")
    steps = len(server.log())
    assert server.press(ROUTE, {"push": "on"}) == "/onepager-compare"
    assert entry(server.page("compare").text) == ('Hide "Pushed by / Why"', "off")
    assert "pushed by UID 24" in texts(server.state)
    server.press(ROUTE, {"push": "on"})  # what it already is: no step
    assert server.log()[steps:] == ["Pushed by / Why shown"]
    server.undo("compare")
    assert "ushed" not in texts(server.state) and not server.state.onepager_compare_push
    server.press("/redo", {"next": "/onepager-compare"})
    assert "pushed by UID 24" in texts(server.state)
    server.press(ROUTE, {"push": "off"})
    assert server.log()[steps:] == ["Pushed by / Why shown", "Pushed by / Why hidden"]
    assert "ushed" not in texts(server.state)


def _press(st: LodestarState, page: str = "compare", **fields: str) -> la.Outcome:
    return la.perform(st, st.history, "push", {"page": page, **fields}, max_bytes=1 << 20)


def test_the_toast_says_what_happened_or_what_it_needs() -> None:
    st = pushed._pair()
    got = _press(st, push="on")
    assert got.label == "Pushed by / Why shown" and got.toast == (
        "“Pushed by / Why” is shown in the CHANGE SUMMARY on the slide, the PowerPoint and the "
        "PDF. The DATA table and Excel give it either way."
    )
    assert _press(st, push="off").toast.startswith("“Pushed by / Why” is hidden in the")
    # nothing loaded; a schedule beside an Excel list; two schedules let go
    assert _press(LodestarState(), push="on").toast == f"“Pushed by / Why” is on. {NOT_SCHEDULES}"
    mixed = _listed("current")
    assert _press(mixed, push="on").toast == f"“Pushed by / Why” is on. {NOT_SCHEDULES}"
    assert _press(_let_go("prior"), push="on").toast == f"“Pushed by / Why” is on. {NOT_HELD}"


@pytest.mark.parametrize("fields", [{}, {"push": ""}, {"push": "yes"}, {"push": "true"}])
def test_a_request_that_names_neither_word_changes_nothing(fields: dict[str, str]) -> None:
    for held in (False, True):
        st = pushed._pair()
        st.onepager_compare_push = held
        got = _press(st, **fields)
        assert (got.label, got.status) == (None, "warn") and "on or off" in got.toast
        assert st.onepager_compare_push is held and not st.history.past


def test_a_timeline_refuses_it() -> None:
    st = pushed._pair()
    got = _press(st, "timeline", push="on")
    assert got.label is None and got.toast == (
        "“Pushed by / Why” is on the Compare page only — a Timeline has no slipped task. "
        "Nothing changed."
    )
    assert st.onepager_compare_push is False


# ── a pair that cannot be traced: the boxes it had, and ONE note ──────────────────────────────


def _listed(slot: str) -> LodestarState:
    """TP4 v3 → v4 with ``slot`` an Excel list's document (``test_lodestar_pushed_by``'s way)."""
    from dataclasses import replace

    st = pushed._pair()
    name = f"onepager_{slot}"
    setattr(st, name, replace(getattr(st, name), derived=""))
    return st


def _let_go(*slots: str) -> LodestarState:
    from dataclasses import replace

    st = pushed._pair()
    for slot in slots:
        name = f"onepager_{slot}"
        setattr(st, name, replace(getattr(st, name), schedule=None))
    return st


UNTRACED = {
    "a list in PRIOR": (lambda: _listed("prior"), NOT_SCHEDULES, "needs two schedules"),
    "a list in CURRENT": (lambda: _listed("current"), NOT_SCHEDULES, "needs two schedules"),
    "PRIOR let go": (lambda: _let_go("prior"), NOT_HELD, "load both schedules again"),
    "CURRENT let go": (lambda: _let_go("current"), NOT_HELD, "load both schedules again"),
    "both let go": (lambda: _let_go("prior", "current"), NOT_HELD, "load both schedules again"),
}


@pytest.mark.parametrize("case", UNTRACED)
def test_a_pair_that_cannot_be_traced_keeps_its_boxes_and_says_why_once(case: str) -> None:
    """R-A192-6: the boxes with the switch ON are the boxes with it off; the page's notes and the
    workbook's hold the one sentence ONCE, however many tasks slipped; off, neither does; and the
    menu entry says what is needed before it is pressed. Red on a mutant that hands
    ``push_cells``' answers to the layout, and on one that drops the note."""
    build, why, needs = UNTRACED[case]
    st = build()
    slipped = [r for r in actions.onepager_compare_doc(st).rows if r.status == oc.SLIPPED]  # type: ignore[union-attr]
    assert len(slipped) == 7
    off = boxes(st)
    page_off = studio.studio_page(st, History(), "compare", TODAY, TODAY)
    assert entry(page_off) == (f'Show "Pushed by / Why" ({needs})', "on")
    st.onepager_compare_push = True
    assert boxes(st) == off
    page = studio.studio_page(st, History(), "compare", TODAY, TODAY)
    assert entry(page) == (f'Hide "Pushed by / Why" ({needs})', "off")
    assert (notices(page_off).count(why), notices(page).count(why)) == (0, 1)
    assert page.count('data-notice="push"') == 1 and 'data-notice="push"' not in page_off
    ts = actions.compare_workbook(st, TODAY)
    assert not isinstance(ts, str)
    notes = [str(r[0]) for t in ts.tables if t.title == "Notes" for r in t.rows]
    assert [n for n in notes if why in n] == [f"“Pushed by / Why”: {why}"]
    st.onepager_compare_push = False
    ts = actions.compare_workbook(st, TODAY)
    assert not isinstance(ts, str)
    assert not any("Pushed by" in str(r[0]) for t in ts.tables if t.title == "Notes"
                   for r in t.rows)  # fmt: skip


def test_a_pair_that_is_traced_or_not_compared_says_no_note() -> None:
    st = pushed._pair()
    st.onepager_compare_push = True
    assert "Pushed by / Why" not in notices(
        studio.studio_page(st, History(), "compare", TODAY, TODAY)
    )
    empty = LodestarState(onepager_compare_push=True)
    page = studio.studio_page(empty, History(), "compare", TODAY, TODAY)
    assert NOT_SCHEDULES not in page
    assert entry(page) == ('Hide "Pushed by / Why" (needs two schedules)', "off")


def test_an_excel_list_dropped_beside_a_schedule_and_the_switch_on(server: Server) -> None:
    """Through the real routes: the pair is on, then CURRENT is replaced by an Excel list — the
    next page draws no reason and says once what it needs; the record says nothing of it."""
    pair(server)
    server.press(ROUTE, {"push": "on"})
    assert "pushed by UID" in texts(server.state)
    server.drop("April.xlsx", LIST_XLSX, "current")
    text = server.page("compare").text
    assert "ushed by UID" not in " ".join(drawn(text))
    assert notices(text).count(NOT_SCHEDULES) == 1
    assert "push" not in sp.build_payload(server.state, "compare", program="x")["lodestar"]


# ── export, restore, load the files again ─────────────────────────────────────────────────────


@pytest.mark.parametrize("kind", KINDS)
def test_a_restored_slide_says_once_what_it_needs_and_shows_it_again_with_the_files(
    server: Server, kind: str
) -> None:
    """Exported with the switch on, cleared, restored — from each carrier, and from a PowerPoint
    that lost its hidden record: the switch is on, the boxes are the ones with it off (the record
    carries no traced answer), the restore's sentence and the page each say ONCE what is needed.
    Both files dropped again (and, for the deck with no record, their fields chosen again — it
    lost them): the slide that was exported, word for word."""
    pair(server)
    plain = texts(server.state)
    server.press(ROUTE, {"push": "on"})
    said = texts(server.state)
    data = server.export("pptx" if kind == "stripped" else kind, "compare")
    data, ext = (without_record(data), "pptx") if kind == "stripped" else (data, kind)
    server.press("/onepager-compare/clear", {})
    server.press(ROUTE, {"push": "off"})
    server.drop(f"slide.{ext}", data, "prior", kind="restore")
    st = server.state
    assert st.onepager_compare_push and st.onepager_prior.schedule is None  # type: ignore[union-attr]
    page = server.page("compare")
    banner = html.unescape(page.banner())
    assert banner.count("Pushed by / Why") == 1 and banner.count(sp.PUSH_ON.strip()) == 1, banner
    assert texts(st) == plain and "ushed" not in " ".join(drawn(page.text))
    assert notices(page.text).count(NOT_HELD) == 1
    assert entry(page.text)[0] == 'Hide "Pushed by / Why" (load both schedules again)'
    load(server)
    if kind == "stripped":
        choose(server)
    page = server.page("compare")
    assert texts(st) == said and NOT_HELD not in page.text
    assert entry(page.text)[0] == 'Hide "Pushed by / Why"'


# ── the slide's cache (the plan attack's own sequence) ────────────────────────────────────────


def test_a_schedule_let_go_and_loaded_again_is_traced_again(server: Server) -> None:
    """The attacker's sequence, exactly: two schedules loaded and mapped, the switch on; ten more
    CURRENT files; undo back — CURRENT is let go (the bound keeps eight), so nothing is traced and
    the slide says what it needs; both files dropped again — both are held, the documents are
    EQUAL to the ones let go, and the slide must be laid out again. Red with either cache key
    knowing the switch alone."""
    pair(server)
    server.press(ROUTE, {"push": "on"})
    st = server.state

    def both() -> tuple[str, str]:
        layout = onepager_compare_layout(st, TODAY)
        assert layout is not None
        return texts(st), " ".join(line for b in layout.summaries for line in b.lines)

    first = both()
    assert all("pushed by UID 22, 23" in text for text in first)
    name, data = tp4(4)
    for n in range(10):
        extra = data.replace(b"</Project>", f"<!-- {n} --></Project>".encode())
        server.drop(f"more{n}.xml", extra, "current")
    assert MAX_HELD < 11
    for _ in range(30):
        if st.onepager_current is not None and st.onepager_current.source == name:
            break
        server.undo("compare")
    gone = st.onepager_current
    assert gone is not None and gone.source == name and st.onepager_compare_push
    assert gone.schedule is None and gone.schedule_digest, "the bound let no schedule go"
    assert all("ushed" not in text for text in both())
    assert notices(server.page("compare").text).count(NOT_HELD) == 1
    load(server)
    # the SERVED slide first: it is what the stale cache would answer (its own data date, so its
    # own entry — a call of the seam with another date would lay the slide out afresh)
    served = server.page("compare").text
    assert "pushed by UID 22, 23" in " ".join(drawn(served)) and NOT_HELD not in served
    again = st.onepager_current
    assert again is not None and again.schedule is not None and again == gone
    assert st.onepager_prior is not None and st.onepager_prior.schedule is not None
    assert both() == first


def test_the_switch_itself_misses_both_caches() -> None:
    st = pushed._pair()
    for on in (True, False, True):
        st.onepager_compare_push = on
        layout = onepager_compare_layout(st, TODAY)
        assert layout is not None
        for text in (texts(st), " ".join(ln for b in layout.summaries for ln in b.lines)):
            assert ("pushed by UID" in text) is on
    deck = onepager_compare_deck(st, TODAY)
    assert onepager_compare_deck(st, TODAY) is deck, "an unchanged session is laid out twice"


# ── in a real browser, scripting on and off ───────────────────────────────────────────────────


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    from web.browser_chrome import chrome_kwargs

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


@pytest.mark.parametrize("scripting", [True, False])
def test_the_entry_works_in_a_browser_with_scripting_on_and_off(
    browser: Any, server: Server, scripting: bool
) -> None:
    """Format ▸ Show "Pushed by / Why", pressed: with scripting on the slide in view says it with
    no page load and a toast says so; with it off the page comes back with the entry turned round.
    Every line of the painted boxes stays inside its box."""
    pair(server)
    ctx = browser.new_context(
        viewport={"width": 1440, "height": 900}, java_script_enabled=scripting
    )
    if scripting:
        ctx.add_init_script(
            "try { sessionStorage.setItem('lodestar-tour-seen', '1'); } catch (e) {}"
        )
    tab = ctx.new_page()
    errors: list[str] = []
    tab.on("pageerror", lambda e: errors.append(str(e)))
    show, hide = 'Show "Pushed by / Why"', 'Hide "Pushed by / Why"'
    try:
        tab.goto(f"http://127.0.0.1:{server.port}/onepager-compare")
        if scripting:
            tab.evaluate("window.__same = true")
        tab.click("summary:has-text('Format')")
        tab.get_by_role("button", name=show, exact=True).click()
        if scripting:
            tab.wait_for_function(
                "() => [...document.querySelectorAll('#lsSlide .lss-sum-text')]"
                ".some(t => t.textContent.includes('pushed by UID'))"
            )
            assert tab.evaluate("window.__same") is True, "the page was loaded again"
            toast = tab.locator("text=“Pushed by / Why” is shown in the CHANGE SUMMARY")
            assert toast.count() >= 1
            out = tab.evaluate(
                """() => [...document.querySelectorAll('#lsSlide g.lss-summary')].flatMap(g => {
                  const box = g.querySelector('rect').getBBox();
                  return [...g.querySelectorAll('text')].map(t => t.getBBox()).filter(b =>
                    b.x + b.width > box.x + box.width + 0.5 || b.y < box.y - 1
                    || b.y + b.height > box.y + box.height + 1);
                })"""
            )
            assert out == []
        assert server.state.onepager_compare_push is True
        tab.click("summary:has-text('Format')")
        assert tab.get_by_role("button", name=hide, exact=True).is_visible()
        assert errors == []
    finally:
        ctx.close()
