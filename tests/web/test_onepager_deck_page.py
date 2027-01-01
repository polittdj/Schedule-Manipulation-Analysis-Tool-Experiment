"""Polaris²'s two One-Pager PAGES lay out the DECK (LODESTAR 2.5, stage Pq — PLAN-R G4).

RE-AIMED (ADR-0612): the pages are Marco's. What his script paints from is ``/onepager/api/state``
(``layout`` is slide 1, ``pages`` every slide of a deck of two or more) and, until it has asked for
that, the page's own boot block. What became of each test is in ``docs/STATE/job3/tests-a2.md``.

Since stage Px the exports write every slide a list needs; this module pins the PAGE to the same
deck, through the real routes (``create_app`` + ``TestClient``), every count taken from the CASE's
own rows (``page_space_population``), never from the code under test:

* a list that fits one slide draws the page it drew (the slide is the OLD seam's layout, no pages,
  H's headline and link listing) — except the five lists drawn at 4.6 pt before, which now draw the
  deck's one page at 5.0 pt (A178's R-25 (2));
* a list that needs K slides puts page 1 in ``layout`` and EVERY page in ``pages`` (A178's R-28),
  the union of the pages' items being the case's rows, each once;
* nothing is left off the page for space (no left-off notice: ruling 23), the deck's K-slides
  sentence filed once under "Read with an assumption";
* the Timeline's headline counts the DECK's swimlanes and its K slides (A178's R-27, NUMBERS);
* the link listing reads the deck: a link joining two slides is marked not drawn, ONCE, and the
  header counts LINKS not drawn, not their notes (A178's R-29, NUMBERS);
* LAW 1: the pages are text — marks in a page-K task and its swimlane make no element, and a
  sentinel in an unselected column reaches no byte of the page or of its state.

Red first (2026-12-07, builder Pq): each test below except the K = 1 control was seen failing on
H = d20f393d (a ``git archive`` copy with this file copied in); the control's teeth are the
mutation twins named in the builder's notes.
"""

from __future__ import annotations

import datetime as dt
import html
import io
import json
import random
import re
import zipfile
from collections import Counter
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Any

import pytest
from fastapi.testclient import TestClient

from reports import page_space_population as pop
from reports.page_space_oracle import _fold
from schedule_forensics.reports.onepager import CONTINUED, deck_json, layout_json, slide_of
from schedule_forensics.reports.onepager_compare import compare_deck_json, compare_layout_json
from schedule_forensics.web import lodestar_launch, marco
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.lodestar_desk import LodestarState
from web.marco_kit import marco_of
from web.onepager_twin import twin_xlsx
from web.test_onepager_surface_uid import _notice

#: The cases this module reads, by the population's own names (the K each needs, measured at H).
TIMELINE_K1 = "timeline-008-full-span+links"  # K 1, 3 links, all drawn
COMPARE_K1 = "compare-039-one-word+links+renames"  # K 1, 4 links, all drawn
TIMELINE_K2 = "timeline-005-dense+long-tasks"  # K 2 (64 + 46 of 110), nothing left off at H
TIMELINE_LANES = "timeline-006-many-lanes"  # K 2 (36 + 33 of 69), H left 5 rows off
#: K 2, one link on page 1, one across the slides (timeline-017 until LODESTAR 2.9, whose two links
#: now each stay on a slide)
TIMELINE_LINKS = "timeline-149-dense+long-tasks+links"
COMPARE_K3 = "compare-068-many-lanes+long-lanes"  # K 3 (36 + 32 + 29 of 97), H left 26 off
COMPARE_LINKS = "compare-053-capacity+links+renames"  # K 2 (78 + 77), 5 links: 2 join the slides
#: K 2, 4 links: 3 join the slides, the 4th is drawn on page 2 ONLY (its ends both on page 2)
TIMELINE_LATER = "timeline-014-many-lanes+long-lanes+links"
#: The lists the old slide drew at 4.6 pt that fit ONE page at the deck's 5.0 pt (A178's R-25 (2),
#: ATK-Pq-03): their K = 1 page is the deck's, not the old slide's. (Lead note: five until LODESTAR
#: 2.9 — ``deck_population.AT_THE_FLOOR``.)
AT_THE_FLOOR = ("timeline-264", "compare-066", "compare-138")
#: The K-slides sentence the deck files first among its notes (Pa's, read under the assumptions).
LIST_NEEDS = (
    "This list needs {k} slides so that its labels stay readable (at least 5.0 pt): every row of "
    "the list is drawn once."
)
COMPARISON_NEEDS = (
    "This comparison needs {k} slides so that its labels stay readable (at least 5.0 pt): every "
    "compared row is drawn once."
)
#: What R-31 took off the pages, in any words: that EVERY link is drawn, or goes to PowerPoint. It
#: is false for a link that joins two slides.
EVERY_LINK = re.compile(
    r"\bevery link\b[^.]{0,40}\b(?:drawn|carried|exported)\b[^.]*"
    r"|\blinks\b[^.]{0,60}\b(?:every|each)(?: one)? (?:is )?(?:drawn|carried|exported)\b[^.]*"
)
#: The sentence of the page before the swap (584fba9b): what the pattern must find.
H_LINKS_HELP = "every link you add is drawn on the slide and exported to PowerPoint as an arrow"
TODAY = dt.date(2027, 5, 1)
HEAD6 = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
MARKS = 'Area & "Team" </script><b>\'s'


def _case(ident: str) -> pop.Case:
    return next(c for c in (*pop.timeline_cases(), *pop.compare_cases()) if c.ident == ident)


@dataclass
class Served:
    """One session as Polaris² answers for it: the page, and the state its script paints from."""

    st: LodestarState
    desk: Any
    kind: str
    page: str
    state: dict[str, Any]

    @property
    def pages(self) -> list[dict[str, Any]] | None:
        found: list[dict[str, Any]] | None = self.state["pages"]
        return found

    @property
    def dates(self) -> tuple[dt.date, dt.date]:
        made: tuple[dt.date, dt.date] = self.desk.dates(self.kind)
        return made


def _ask(session: SessionState, kind: str) -> Served:
    client = TestClient(create_app(session))
    page = client.get("/onepager" if kind == "timeline" else "/onepager-compare")
    state = client.get("/onepager/api/state", params={"page": kind})
    assert (page.status_code, state.status_code) == (200, 200), kind
    return Served(marco_of(session), marco.desk_of(session), kind, page.text, state.json())


def _session(case: pop.Case) -> SessionState:
    """``case`` loaded as a browser would load it, on the session the two pages read: the
    population's own files, register and links, through the product's own actions."""
    session = SessionState()
    st = marco_of(session)
    if case.kind == "timeline":
        actions.load_list(st, case.files[0], pop.workbook(case.rows), max_bytes=pop.MB)
        assert st.onepager is not None and not st.onepager_is_error, (case.ident, st.onepager_msg)
        page, keys = "onepager", [k for k, _label, _row in page_timeline.linkable_items(st)]
    else:
        for slot, name, rows in zip(
            ("prior", "current"), case.files, (case.prior, case.rows), strict=True
        ):
            actions.load_compare(st, slot, name, pop.workbook(rows), max_bytes=pop.MB)
            assert not st.onepager_compare_is_error, (case.ident, st.onepager_compare_msg)
        page, keys = "compare", [k for k, _label, _row in page_compare.linkable_rows(st)]
    if case.risks:
        risks = pop._risk_workbook(case.risks)
        actions.load_risks(st, page, "risks.xlsx", risks, max_bytes=pop.MB)
        assert st.onepager_risks is not None, case.ident
    pop._add_links(st, page, keys, random.Random(f"ADR-0545 links {case.ident}"), case.links)
    st.onepager_today = case.today
    return session


def _arrows(session: SessionState, kind: str) -> int:
    """The logic links the PowerPoint draws, over every slide of it."""
    stem = "onepager" if kind == "timeline" else "onepager-compare"
    got = TestClient(create_app(session)).get(f"/export/pptx/{stem}")
    assert got.status_code == 200
    with zipfile.ZipFile(io.BytesIO(got.content)) as z:
        slides = [n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
        return sum(z.read(n).count(b'name="Logic link line: ') for n in slides)


def _served(case: pop.Case) -> Served:
    """What the routes serve for the case, its data date the case's own."""
    return _ask(_session(case), case.kind)


def _boot(page: str) -> dict[str, Any]:
    """The state the page's own HTML starts its script from."""
    m = re.search(r'<script type="application/json" id=lsState>(.*?)</script>', page, re.S)
    assert m is not None
    return dict(json.loads(m.group(1)))


def _text(fragment: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def _visible(page: str) -> str:
    """The page's text a reader sees: no tag, and no script's content (the JSON blocks carry the
    layout's notes for the painter)."""
    return _text(re.sub(r"<script\b[^>]*>.*?</script>", " ", page, flags=re.S))


def _old_json(served: Served) -> Any:
    """The OLD seam's one slide of the same session, as the page's script receives it."""
    if served.kind == "timeline":
        lay = page_timeline.onepager_layout(served.st, *served.dates)
        return lay, json.loads(json.dumps(layout_json(lay)))
    clay = page_compare.onepager_compare_layout(served.st, *served.dates)
    return clay, json.loads(json.dumps(compare_layout_json(clay)))


def _deck(st: LodestarState, kind: str, dates: tuple[dt.date, dt.date]) -> tuple[Any, Any]:
    if kind == "timeline":
        deck = page_timeline.onepager_deck(st, *dates)
        return deck, json.loads(json.dumps(deck_json(deck)))
    deck = page_compare.onepager_compare_deck(st, *dates)
    return deck, json.loads(json.dumps(compare_deck_json(deck)))


def _sample(kind: str) -> list[str]:
    """Every 20th case of the population (by index) that fits one slide and is not one of
    those at the floor — the K = 1 control's sample (the count is printed)."""
    cases = pop.timeline_cases() if kind == "timeline" else pop.compare_cases()
    out = []
    for case in cases[::20]:
        if case.ident.startswith(AT_THE_FLOOR):
            continue
        desk = marco.desk_of(_session(case))
        deck, _j = _deck(desk.state, kind, desk.dates(kind))
        if len(deck.pages) == 1:
            out.append(case.ident)
    return out


def _union(state: dict[str, Any]) -> Counter[tuple[str, str]]:
    """Every drawn row of every page as ``(swimlane identity, name)`` — a continued part's lane
    read bare by the deck's own ``continued`` positions, never by stripping the suffix blindly;
    a risk is not a row."""
    got: Counter[tuple[str, str]] = Counter()
    for k, page in enumerate(state["pages"]):
        cont = set(state["continued"][k])
        for item in page["items"]:
            if item.get("kind") == "risk":
                continue
            name = page["lanes"][item["lane"]]["name"]
            if item["lane"] in cont and name.endswith(CONTINUED):
                name = name[: -len(CONTINUED)]
            got[(_fold(name), item["name"])] += 1
    return got


def _wanted(case: pop.Case, st: Any) -> Counter[tuple[str, str]]:
    return Counter((_fold(lane), name) for lane, name in pop.expect(case, st).items)


def _capacity_rows(n: int) -> tuple[tuple[object, ...], ...]:
    """``n`` overlapping activities in ONE swimlane: each needs a row of its own, and 130 of them
    are more rows than one slide holds at 5.0 pt (``test_onepager_surface_uid``'s list)."""
    start = dt.date(2027, 1, 4)
    out: list[tuple[object, ...]] = [HEAD6]
    for i in range(n):
        first = start + dt.timedelta(days=i % 3)
        last = first + dt.timedelta(days=60)
        out.append(
            ("Flight", 1000 + i, f"Row {i:03d}", f"{first:%m/%d/%Y}", f"{last:%m/%d/%Y}", "")
        )
    return tuple(out)


def _upload(rows: tuple[tuple[object, ...], ...], kind: str) -> Served:
    session = SessionState()
    marco_of(session).onepager_today = TODAY
    client = TestClient(create_app(session))
    book = twin_xlsx(rows, omit_blank=True)
    if kind == "timeline":
        posts = [("/onepager/upload", "long.xlsx", {})]
    else:
        posts = [
            ("/onepager-compare/upload", f"{slot}.xlsx", {"slot": slot})
            for slot in ("prior", "current")
        ]
    for path, name, data in posts:
        r = client.post(
            path, files={"file": (name, book, "application/x")}, data=data, follow_redirects=False
        )
        assert r.status_code == 303
    return _ask(session, kind)


# ── K = 1: the page it drew ─────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_a_list_that_fits_one_slide_draws_the_page_it_drew(kind: str) -> None:
    """CONTROL (green on H by design — a state that names its pages at K = 1 turns it red): the
    slide is the OLD seam's layout, and nothing a deck adds is on the page."""
    named = TIMELINE_K1 if kind == "timeline" else COMPARE_K1
    sample = [named, *_sample(kind)]
    print(kind, "K = 1 cases judged:", len(sample))
    for ident in sample:
        served = _served(_case(ident))
        state, page = served.state, served.page
        old, old_json = _old_json(served)
        assert state["layout"] == _boot(page)["layout"] == old_json, ident
        assert [state[key] for key in ("pages", "continued", "more")] == [None] * 3, ident
        assert "pages" not in _boot(page), ident
        if kind == "timeline":
            head = _text(page)
            assert f"{len(old.lanes)} swimlanes, " in head and " on one slide — " in head, ident
            assert "exports the same slide as native" in head, ident
        links = served.st.onepager_links if kind == "timeline" else served.st.onepager_compare_links
        assert len(state["links"]) == len(links), ident
        if links:
            drawn = {(d.pred, d.succ, d.kind) for d in old.links}
            gone = sum(1 for ln in links if (ln.pred, ln.succ, ln.kind) not in drawn)
            assert [ln["drawn"] for ln in state["links"]] == [
                (ln.pred, ln.succ, ln.kind) in drawn for ln in links
            ], ident
            assert len(_marked(page)) == gone, ident
            notes = _notice(page, "Logic links not drawn")
            assert (notes or []) == [_text(html.escape(n)) for n in old.link_notes], ident
    # the two named cases, word for word as H served them
    page = _served(_case(named)).page
    text = _text(page)
    if kind == "timeline":
        assert "6 swimlanes, 8 milestones and 12 activities on one slide — 2026 to 2028." in text
    else:
        assert (
            "3 slipped, 2 pulled in, 8 unchanged, 1 new, 1 removed — prior-039.xlsx → "
            "current-039.xlsx. Worst slip: Vacuum +147 cal d." in text
        )
    assert _marked(page) == [] and _notice(page, "Logic links not drawn") is None


def test_the_lists_at_the_floor_draw_the_decks_one_page() -> None:
    """The lists the old slide drew at 4.6 pt fit ONE page at the deck's 5.0 pt (A178's R-25 (2)):
    the page draws the deck's page — not the old slide — with no pages, and compare-066's old
    4.6-pt sentence (compare-030's until LODESTAR 2.9) is gone with the old slide."""
    for prefix in AT_THE_FLOOR:
        case = next(
            c for c in (*pop.timeline_cases(), *pop.compare_cases()) if c.ident.startswith(prefix)
        )
        served = _served(case)
        old, old_json = _old_json(served)
        deck, dj = _deck(served.st, case.kind, served.dates)
        assert len(deck.pages) == 1, case.ident
        assert old.label_pt < 5.0 <= deck.pages[0].label_pt, (case.ident, old.label_pt)
        assert served.state["layout"] == dj["pages"][0] != old_json, case.ident
        assert served.pages is None, case.ident
        if prefix == "compare-066":
            assert any("4.6 pt" in n for n in old.notes), old.notes
            assert "4.6 pt" not in _text(served.page)


# ── K >= 2: every page, nothing left off ─────────────────────────────────────────────────────


@pytest.mark.parametrize(("ident", "k"), [(TIMELINE_K2, 2), (COMPARE_K3, 3)])
def test_a_k_slide_list_carries_every_page(ident: str, k: int) -> None:
    case = _case(ident)
    served = _served(case)
    state, pages = served.state, served.pages
    assert pages is not None, "one slide, no pages"
    _whole, dj = _deck(served.st, case.kind, served.dates)
    assert {key: state[key] for key in ("pages", "continued", "more")} == {
        key: dj[key] for key in ("pages", "continued", "more")
    }
    assert len(pages) == k and len(state["continued"]) == len(state["more"]) == k
    assert state["layout"] == _boot(served.page)["layout"] == pages[0]
    got, want = _union(state), _wanted(case, served.st)
    print(ident, "pages", [len(x["items"]) for x in pages], "rows", sum(want.values()))
    assert got == want and max(got.values()) == 1
    for n, one in enumerate(pages, start=1):
        assert one["subtitle"].endswith(slide_of(n, k)), (n, one["subtitle"][-40:])


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_nothing_is_left_off_the_page(kind: str) -> None:
    ident, known = (TIMELINE_LANES, 2) if kind == "timeline" else (COMPARE_K3, 3)
    case = _case(ident)
    first = _served(case)
    want = Counter((_fold("Flight"), f"Row {i:03d}") for i in range(130))
    asked: list[tuple[str, Served, int | None, Counter[tuple[str, str]]]] = [
        (ident, first, known, _wanted(case, first.st)),
        ("capacity-130", _upload(_capacity_rows(130), kind), None, want),
    ]
    for name, served, k, rows in asked:
        assert "left off the slide" not in _text(served.page).lower(), name
        assert served.pages is not None, name
        assert not any(one["left_off"] for one in served.pages), name
        k = k or len(served.pages)
        assert len(served.pages) == k >= 2 and _union(served.state) == rows, name
        said = (LIST_NEEDS if kind == "timeline" else COMPARISON_NEEDS).format(k=k)
        assumed = _notice(served.page, "Read with an assumption") or []
        assert assumed.count(said) == 1 and _visible(served.page).count(said) == 1, (name, assumed)


# ── the words: headline, links ───────────────────────────────────────────────────────────────


def test_the_headline_counts_the_deck() -> None:
    """NUMBERS (A178's R-27): the deck's swimlanes — every swimlane of the list, not the ones
    page 1 draws — and its K slides; the counts from the CASE's rows."""
    case = _case(TIMELINE_LANES)
    page = _served(case).page
    lanes = len({_fold(lane) for _uid, lane, *_rest in case.rows})
    ms = sum(1 for _uid, _lane, _name, start, finish, _done in case.rows if start == finish)
    acts = len(case.rows) - ms
    print("lanes", lanes, "milestones", ms, "activities", acts)
    assert (lanes, ms + acts) == (38, 69)
    text = _text(page)
    assert f"{lanes} swimlanes, {ms} milestones and {acts} activities on 2 slides — " in text
    assert "⤓ POWERPOINT exports the 2 slides as native, editable shapes." in text


def _listed(page: str) -> list[str]:
    """Every link of the page's listing (Edit ▸ Logic links), as text."""
    m = re.search(r"<ul class=ls-links id=lsLinks>(.*?)</ul>", page, re.S)
    return [] if m is None else [_text(x) for x in re.findall(r"<li .*?</li>", m.group(1), re.S)]


def _marked(page: str) -> list[str]:
    """Those the listing marks "not drawn"; every other one it must mark "drawn"."""
    rows = _listed(page)
    assert all(re.search(r" (?:not )?drawn$", x) for x in rows), rows
    return [x for x in rows if x.endswith(" not drawn")]


def test_the_link_listing_reads_the_deck() -> None:
    """NUMBERS (A178's R-29): one link drawn on page 1, one joining slides 1 and 2 — drawn on
    neither, marked ONCE, its two notes ("is on slide 2" / "is on slide 1") listed each once, and
    the header counting LINKS not drawn ("1 of 2", never the notes' "2 of 2")."""
    served = _served(_case(TIMELINE_LINKS))
    page = served.page
    assert len(served.st.onepager_links) == 2
    marked = _marked(page)
    assert len(_listed(page)) == 2 and len(marked) == 1
    off = [ln for ln in served.state["links"] if not ln["drawn"]]
    assert len(off) == 1 and off[0]["pred_label"].startswith(
        "Interface Mechanism · Simulation Operations"
    )
    assert "Simulation Operations" in marked[0]
    assert "LOGIC LINKS NOT DRAWN — 1 OF 2<" in page
    notes = _notice(page, "Logic links not drawn") or []
    assert len(notes) == 2 and len(set(notes)) == 2, notes
    assert sorted(n[-len("is on slide 2.") :] for n in notes) == [
        "is on slide 1.",
        "is on slide 2.",
    ]


@pytest.mark.parametrize(
    ("ident", "counts"),
    [(TIMELINE_LATER, (3, 4)), (COMPARE_LINKS, (2, 5))],
    ids=["timeline", "compare"],
)
def test_the_link_listing_reads_every_page_of_the_deck(ident: str, counts: tuple[int, int]) -> None:
    """NUMBERS (A178's R-29 / R-31), both pages: a link counts as DRAWN only when its two items'
    keys are on ONE of ``pages`` — the test's own rule, never the code's — so the header reads
    "N of M" with N the links drawn on no page, each such link is marked "not drawn" once, and
    every page's note is listed once (a link joining two slides carries one note per end). Each case
    holds a link drawn on a page AFTER the first only (timeline-014: its one drawn link, on page 2;
    compare-053: two of its three), so a listing that reads its drawn links from page 1 alone says
    "4 of 4" / "4 of 5"."""
    case = _case(ident)
    served = _served(case)
    page, pages = served.page, served.pages
    assert pages is not None, "one slide, no pages"
    keys = [{item.get("key") for item in one["items"]} for one in pages]
    st = served.st
    links = st.onepager_links if case.kind == "timeline" else st.onepager_compare_links
    gone = [ln for ln in links if not any(ln.pred in ks and ln.succ in ks for ks in keys)]
    later = [  # drawn, but on a page after the first only
        ln for ln in links if ln not in gone and not (ln.pred in keys[0] and ln.succ in keys[0])
    ]
    print(f"{ident} pages {len(keys)} links {len(links)} not drawn {len(gone)} later {len(later)}")
    assert len(keys) >= 2 and gone and later and len(gone) < len(links)
    assert (len(gone), len(links)) == counts
    assert f"LOGIC LINKS NOT DRAWN — {len(gone)} OF {len(links)}<" in page
    assert len(_listed(page)) == len(links) and len(_marked(page)) == len(gone)
    assert [ln["drawn"] for ln in served.state["links"]] == [ln not in gone for ln in links]
    wanted = list(dict.fromkeys(n for one in pages for n in one["link_notes"]))
    notes = _notice(page, "Logic links not drawn") or []
    assert notes == [_text(html.escape(n, quote=False)) for n in wanted], notes
    assert len(notes) == len(set(notes)) == 2 * len(gone)  # one note per end, each once


@pytest.mark.parametrize("ident", [TIMELINE_K1, COMPARE_K1, TIMELINE_LINKS, COMPARE_LINKS])
def test_no_sentence_of_the_page_says_every_link_is_drawn(ident: str) -> None:
    """R-31 (words true at EVERY K; was ``test_the_links_help_says_which_links_are_drawn``, whose
    help paragraph went with the old page): a link whose two items are on two slides is drawn on
    neither, and is no arrow in the PowerPoint, so nothing the page says, its guided tour included,
    may say that every link is. Where one is not drawn the page names it, with the reason."""
    case = _case(ident)
    session = _session(case)
    served = _ask(session, case.kind)
    k = len(served.pages or [served.state["layout"]])
    assert k == (1 if ident in (TIMELINE_K1, COMPARE_K1) else 2), (ident, k)
    off = [ln for ln in served.state["links"] if not ln["drawn"]]
    assert bool(off) == (k > 1) == bool(_notice(served.page, "Logic links not drawn"))
    assert _arrows(session, case.kind) == len(served.state["links"]) - len(off)
    assert EVERY_LINK.fullmatch(H_LINKS_HELP)
    page = html.unescape(served.page)
    assert [m.group(0) for m in EVERY_LINK.finditer(page)] == []


def test_marcos_launch_screen_does_not_say_it_either() -> None:
    """The same sentence stood on his own program's first screen, which Polaris² does not serve."""
    said = [line for hero in lodestar_launch.HEROES for line in hero if "the links you add" in line]
    assert len(said) == 1 and not EVERY_LINK.search(said[0])
    assert EVERY_LINK.search(
        "Only the links you add are drawn, every one fitted on the slide, and "
        "each carried into PowerPoint as an arrow."
    )  # as it stood


# ── LAW 1 ─────────────────────────────────────────────────────────────────────────────────────


class _Elements(HTMLParser):
    """Every element of a page, by its tag and the names of its attributes."""

    def __init__(self) -> None:
        super().__init__()
        self.census: Counter[tuple[str, tuple[str, ...]]] = Counter()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.census[(tag, tuple(name for name, _value in attrs))] += 1


def _census(page: str) -> Counter[tuple[str, tuple[str, ...]]]:
    parser = _Elements()
    parser.feed(page)
    return parser.census


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_law_1_the_pages_are_text(kind: str) -> None:
    """LAW 1: the five marks in a page-K task AND its swimlane make no element and no attribute
    of the page (every element counted against the same page without them: an unescaped
    ``</script>`` would end the boot block and open a real ``b``), the state gives both names back
    whole, and a sentinel in an UNSELECTED column (G, "Owner") on every row reaches no byte of the
    page or of its state. Both pages (Compare: the list uploaded as prior AND current). The
    swimlane of the marked row is ``Ground`` on the page it is counted against: two swimlanes on
    both."""
    base = list(_capacity_rows(130))
    sentinel = pop.SENTINEL
    plain = [(*base[0], "Owner")] + [(*r, sentinel) for r in base[1:]]
    last = plain[-1]
    plain[-1] = ("Ground", *last[1:])
    marked = [*plain[:-1], (MARKS, last[1], f"{MARKS} task", *last[3:])]
    control, served = _upload(tuple(plain), kind), _upload(tuple(marked), kind)
    page, pages = served.page, served.pages
    # first the elements: an unescaped block would end at the marks' ``</script>`` before any JSON
    # is read
    assert _census(page) == _census(control.page)
    assert "<b>'s" not in page and "</script><b>" not in page
    assert page.count(html.escape(f"{MARKS} task")) >= 1  # the page does say it
    assert pages is not None and len(pages) >= 2
    where = [
        k for k, one in enumerate(pages) for it in one["items"] if it["name"] == f"{MARKS} task"
    ]
    assert where and where[0] >= 1, where  # on a page AFTER the first
    assert MARKS in {ln["name"] for one in pages for ln in one["lanes"]}
    assert _boot(page)["layout"] == pages[0]
    texts = [html.unescape(json.dumps(x.state, ensure_ascii=False)) for x in (served, control)]
    for form in (
        sentinel,
        html.escape(sentinel),
        pop.ESCAPED_SENTINEL,
        json.dumps(sentinel)[1:-1],
        json.dumps(sentinel)[1:-1].replace("<", "\\u003c"),
    ):
        for text in (page, control.page, *texts):
            assert form not in text, form
