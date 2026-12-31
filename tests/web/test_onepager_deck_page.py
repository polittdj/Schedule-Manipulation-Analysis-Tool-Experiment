"""Polaris²'s two One-Pager PAGES lay out the DECK (LODESTAR 2.5, stage Pq — PLAN-R G4).

Since stage Px the exports write every slide a list needs; this module pins the PAGE to the same
deck, through the real routes (``create_app`` + ``TestClient``), every count taken from the CASE's
own rows (``page_space_population``), never from the code under test:

* a list that fits one slide draws the page it drew (the slide blob is the OLD seam's layout, no
  pages blob, no deck notice, H's headline, read-me and link listing) — except the five lists
  drawn at 4.6 pt before, which now draw the deck's one page at 5.0 pt (A178's R-25 (2));
* a list that needs K slides puts page 1 where the script reads it (``#opData`` / ``#opcData``)
  and EVERY page in ``#opPages`` / ``#opcPages`` (the whole deck JSON — A178's R-28), the union of
  the pages' items being the case's rows, each once;
* nothing is left off the page for space (no left-off notice: ruling 23), the deck's K-slides
  sentence filed once under "Read with an assumption";
* the Timeline's headline counts the DECK's swimlanes and its K slides (A178's R-27, NUMBERS);
* the link listing reads the deck: a link joining two slides is marked not drawn, ONCE, and the
  header counts LINKS not drawn, not their notes (A178's R-29, NUMBERS);
* a page that paints slide 1 of K says so (A178's R-33), and its read-me says "one slide of the K";
* LAW 1: the pages blob is text — marks in a page-K task and its swimlane make no element, and a
  sentinel in an unselected column reaches no byte of the page.

Red first (2026-12-07, builder Pq): each test below except the K = 1 control was seen failing on
H = d20f393d (a ``git archive`` copy with this file copied in); the control's teeth are the
mutation twins named in the builder's notes.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
from collections import Counter
from html.parser import HTMLParser
from typing import Any

import pytest
from fastapi.testclient import TestClient

from reports import page_space_population as pop
from reports.page_space_oracle import _fold
from schedule_forensics.reports.onepager import CONTINUED, deck_json, layout_json, slide_of
from schedule_forensics.reports.onepager_compare import compare_deck_json, compare_layout_json
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.routes_onepager import _onepager_dates
from web.onepager_twin import twin_xlsx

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
#: The words of the page's own notice at K >= 2 (A178's R-33 — the operator's to change).
DECK_NOTE = (
    "This page draws slide 1 of {k}. ⤓ POWERPOINT holds all {k} slides, and ▦ DATA lists every "
    "item."
)
#: The K-slides sentence the deck files first among its notes (Pa's, read under the assumptions).
LIST_NEEDS = (
    "This list needs {k} slides so that its labels stay readable (at least 5.0 pt): every row of "
    "the list is drawn once."
)
COMPARISON_NEEDS = (
    "This comparison needs {k} slides so that its labels stay readable (at least 5.0 pt): every "
    "compared row is drawn once."
)
#: The links help's sentence R-31 made true at every K (H's said "every link you add is drawn on
#: the slide and exported to PowerPoint as an arrow" — false for a link joining two slides).
LINKS_HELP = (
    "a link whose two items are on the same slide is drawn on it as an arrow and exported to "
    "PowerPoint as one; any other link is named under the slide, with the reason."
)
H_LINKS_HELP = "every link you add is drawn on the slide"
TODAY = dt.date(2027, 5, 1)
HEAD6 = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
MARKS = 'Area & "Team" </script><b>\'s'


def _case(ident: str) -> pop.Case:
    return next(c for c in (*pop.timeline_cases(), *pop.compare_cases()) if c.ident == ident)


def _served(case: pop.Case) -> tuple[SessionState, str]:
    """The case's session, its data date the case's own, and the page the route serves."""
    st = pop.session(case)
    st.onepager_today = case.today
    path = "/onepager" if case.kind == "timeline" else "/onepager-compare"
    r = TestClient(create_app(st)).get(path)
    assert r.status_code == 200, case.ident
    return st, r.text


def _prefix(page: str) -> str:
    return "op" if "<script id=opData " in page else "opc"


def _blob(page: str, name: str) -> Any:
    """The JSON of ``<script id={name}>`` (``None`` when the page has none)."""
    m = re.search(rf'<script id={name} type="application/json">(.*?)</script>', page, re.S)
    return None if m is None else json.loads(m.group(1))


def _text(fragment: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def _visible(page: str) -> str:
    """The page's text a reader sees: no tag, and no script's content (the JSON blobs carry the
    layout's notes for the painter)."""
    return _text(re.sub(r"<script\b[^>]*>.*?</script>", " ", page, flags=re.S))


def _notice(page: str, heading: str) -> list[str] | None:
    """The items of the page notice headed ``heading`` (``None`` when there is none)."""
    m = re.search(
        rf'<div class="notice [^"]*"[^>]*><b>{re.escape(html.escape(heading, quote=False))}'
        r"(?: — \d+)?(?: of \d+)?</b>(.*?)</div>",
        page,
        re.S,
    )
    if m is None:
        return None
    return [_text(x) for x in re.findall(r"<(?:li|p)>(.*?)</(?:li|p)>", m.group(1), re.S)]


def _old_json(st: SessionState, kind: str) -> Any:
    """The OLD seam's one slide of the same session, as the page's script receives it."""
    dates = _onepager_dates(st)
    if kind == "timeline":
        lay = page_timeline.onepager_layout(st, *dates)
        return lay, json.loads(json.dumps(layout_json(lay)))
    clay = page_compare.onepager_compare_layout(st, *dates)
    return clay, json.loads(json.dumps(compare_layout_json(clay)))


def _deck_json(st: SessionState, kind: str) -> tuple[Any, Any]:
    dates = _onepager_dates(st)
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
        st = pop.session(case)
        st.onepager_today = case.today
        deck, _j = _deck_json(st, kind)
        if len(deck.pages) == 1:
            out.append(case.ident)
    return out


def _union(pages: dict[str, Any]) -> Counter[tuple[str, str]]:
    """Every drawn row of every page as ``(swimlane identity, name)`` — a continued part's lane
    read bare by the deck's own ``continued`` positions, never by stripping the suffix blindly;
    a risk is not a row (Polaris² has no register)."""
    got: Counter[tuple[str, str]] = Counter()
    for k, page in enumerate(pages["pages"]):
        cont = set(pages["continued"][k])
        for item in page["items"]:
            if item.get("kind") == "risk":
                continue
            name = page["lanes"][item["lane"]]["name"]
            if item["lane"] in cont and name.endswith(CONTINUED):
                name = name[: -len(CONTINUED)]
            got[(_fold(name), item["name"])] += 1
    return got


def _wanted(case: pop.Case, st: SessionState) -> Counter[tuple[str, str]]:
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


def _upload(rows: tuple[tuple[object, ...], ...], kind: str) -> tuple[SessionState, str]:
    st = SessionState()
    st.onepager_today = TODAY
    client = TestClient(create_app(st))
    if kind == "timeline":
        r = client.post(
            "/onepager/upload",
            files={"file": ("long.xlsx", twin_xlsx(rows, omit_blank=True), "application/x")},
            follow_redirects=False,
        )
        assert r.status_code == 303
        return st, client.get("/onepager").text
    for slot, name in (("prior", "prior.xlsx"), ("current", "current.xlsx")):
        r = client.post(
            "/onepager-compare/upload",
            files={"file": (name, twin_xlsx(rows, omit_blank=True), "application/x")},
            data={"slot": slot},
            follow_redirects=False,
        )
        assert r.status_code == 303
    return st, client.get("/onepager-compare").text


# ── K = 1: the page it drew ─────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_a_list_that_fits_one_slide_draws_the_page_it_drew(kind: str) -> None:
    """CONTROL (green on H by design — the twin M2 writes the pages blob at K = 1 and turns it
    red): the slide blob is the OLD seam's layout, and nothing a deck adds is on the page."""
    named = TIMELINE_K1 if kind == "timeline" else COMPARE_K1
    sample = [named, *_sample(kind)]
    print(kind, "K = 1 cases judged:", len(sample))
    for ident in sample:
        case = _case(ident)
        st, page = _served(case)
        p = _prefix(page)
        old, old_json = _old_json(st, kind)
        assert _blob(page, f"{p}Data") == old_json, ident
        assert f"id={p}Pages" not in page and f"id={p}DeckNote" not in page, ident
        assert "What you see is the slide:" in page and "What you see is one slide" not in page
        if kind == "timeline":
            head = _text(page)
            assert f"{len(old.lanes)} swimlanes, " in head and " on one slide — " in head, ident
            assert "exports the same slide as native" in head, ident
        links = st.onepager_links if kind == "timeline" else st.onepager_compare_links
        if links:
            assert 'aria-label="Logic links on this slide"' in page, ident
            drawn = {(d.pred, d.succ, d.kind) for d in old.links}
            gone = sum(1 for ln in links if (ln.pred, ln.succ, ln.kind) not in drawn)
            assert page.count("not drawn (see below)") == gone, ident
            if old.link_notes:
                assert f"Logic links not drawn — {len(old.link_notes)} of {len(links)}" in page
    # the two named cases, word for word as H served them
    case = _case(named)
    _st, page = _served(case)
    text = _text(page)
    if kind == "timeline":
        assert "6 swimlanes, 8 milestones and 12 activities on one slide — 2026 to 2028." in text
    else:
        assert (
            "3 slipped, 2 pulled in, 8 unchanged, 1 new, 1 removed — prior-039.xlsx → "
            "current-039.xlsx. Worst slip: Vacuum +147 cal d." in text
        )
    assert "not drawn (see below)" not in page and "Logic links not drawn" not in page


def test_the_lists_at_the_floor_draw_the_decks_one_page() -> None:
    """The lists the old slide drew at 4.6 pt fit ONE page at the deck's 5.0 pt (A178's R-25 (2)):
    the page draws the deck's page — not the old slide — with no pages blob, and compare-066's old
    4.6-pt sentence (compare-030's until LODESTAR 2.9) is gone with the old slide."""
    for prefix in AT_THE_FLOOR:
        case = next(
            c for c in (*pop.timeline_cases(), *pop.compare_cases()) if c.ident.startswith(prefix)
        )
        st, page = _served(case)
        p = _prefix(page)
        old, old_json = _old_json(st, case.kind)
        deck, dj = _deck_json(st, case.kind)
        assert len(deck.pages) == 1, case.ident
        assert old.label_pt < 5.0 <= deck.pages[0].label_pt, (case.ident, old.label_pt)
        assert _blob(page, f"{p}Data") == dj["pages"][0] != old_json, case.ident
        assert f"id={p}Pages" not in page and f"id={p}DeckNote" not in page, case.ident
        if prefix == "compare-066":
            assert any("4.6 pt" in n for n in old.notes), old.notes
            assert "4.6 pt" not in _text(page)


# ── K >= 2: every page, nothing left off ─────────────────────────────────────────────────────


@pytest.mark.parametrize(("ident", "k"), [(TIMELINE_K2, 2), (COMPARE_K3, 3)])
def test_a_k_slide_list_carries_every_page(ident: str, k: int) -> None:
    case = _case(ident)
    st, page = _served(case)
    p = _prefix(page)
    pages = _blob(page, f"{p}Pages")
    assert pages is not None, f"no #{p}Pages on the page"
    _deck, dj = _deck_json(st, case.kind)
    assert pages == dj  # the whole deck: pages, size, continued, more (critic 3)
    assert len(pages["pages"]) == k and len(pages["continued"]) == len(pages["more"]) == k
    assert _blob(page, f"{p}Data") == pages["pages"][0]
    got, want = _union(pages), _wanted(case, st)
    print(ident, "pages", [len(x["items"]) for x in pages["pages"]], "rows", sum(want.values()))
    assert got == want and max(got.values()) == 1
    for n, one in enumerate(pages["pages"], start=1):
        assert one["subtitle"].endswith(slide_of(n, k)), (n, one["subtitle"][-40:])


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_nothing_is_left_off_the_page(kind: str) -> None:
    named = (TIMELINE_LANES, 2) if kind == "timeline" else (COMPARE_K3, 3)
    case = _case(named[0])
    served = [(named[0], *_served(case), named[1], _wanted(case, pop.session(case)))]
    st, page = _upload(_capacity_rows(130), kind)
    want = Counter((_fold("Flight"), f"Row {i:03d}") for i in range(130))
    served.append(("capacity-130", st, page, None, want))
    for ident, _st, page, k, want in served:
        p = _prefix(page)
        assert "opLeftOff" not in page and "Rows left off the slide" not in page, ident
        assert "left off the slide" not in _text(page), ident
        pages = _blob(page, f"{p}Pages")
        assert pages is not None, ident
        k = k or len(pages["pages"])
        assert k >= 2 and _union(pages) == want, ident
        said = (LIST_NEEDS if kind == "timeline" else COMPARISON_NEEDS).format(k=k)
        assumed = _notice(page, "Read with an assumption") or []
        assert assumed.count(said) == 1 and _visible(page).count(said) == 1, (ident, assumed)


# ── the words: headline, links, the page's own notice ────────────────────────────────────────


def test_the_headline_counts_the_deck() -> None:
    """NUMBERS (A178's R-27): the deck's swimlanes — every swimlane of the list, not the ones
    page 1 draws — and its K slides; the counts from the CASE's rows."""
    case = _case(TIMELINE_LANES)
    _st, page = _served(case)
    lanes = len({_fold(lane) for _uid, lane, *_rest in case.rows})
    ms = sum(1 for _uid, _lane, _name, start, finish, _done in case.rows if start == finish)
    acts = len(case.rows) - ms
    print("lanes", lanes, "milestones", ms, "activities", acts)
    assert (lanes, ms + acts) == (38, 69)
    text = _text(page)
    assert f"{lanes} swimlanes, {ms} milestones and {acts} activities on 2 slides — " in text
    assert "⤓ POWERPOINT exports the 2 slides as native, editable shapes." in text


def _listed(page: str, p: str) -> list[str]:
    m = re.search(
        rf"<section class=op-link-listing id={p}LinkList[^>]*>(.*?)</section>", page, re.S
    )
    assert m, "no link listing"
    return re.findall(r"<li>(.*?)</li>", m.group(1).split("<ul class=op-link-list>", 1)[1], re.S)


def test_the_link_listing_reads_the_deck() -> None:
    """NUMBERS (A178's R-29): one link drawn on page 1, one joining slides 1 and 2 — drawn on
    neither, marked ONCE, its two notes ("is on slide 2" / "is on slide 1") listed each once, and
    the header counting LINKS not drawn ("1 of 2", never the notes' "2 of 2"). The listing's label
    names the slides at K = 2 and keeps H's at K = 1 (R-31)."""
    case = _case(TIMELINE_LINKS)
    st, page = _served(case)
    assert len(st.onepager_links) == 2
    items = [x for x in _listed(page, "op") if "op-link-remove" in x]
    marked = [x for x in items if "not drawn (see below)" in x]
    assert len(items) == 2 and len(marked) == 1 and page.count("not drawn (see below)") == 1
    assert "Interface Mechanism · Simulation Operations" in _text(marked[0])
    assert "Logic links not drawn — 1 of 2" in page
    notes = _notice(page, "Logic links not drawn") or []
    assert len(notes) == 2 and len(set(notes)) == 2, notes
    assert sorted(n[-len("is on slide 2.") :] for n in notes) == [
        "is on slide 1.",
        "is on slide 2.",
    ]
    assert 'aria-label="Logic links on these slides"' in page
    _st1, one = _served(_case(TIMELINE_K1))
    assert 'aria-label="Logic links on this slide"' in one and "these slides" not in one


@pytest.mark.parametrize(
    ("ident", "counts"),
    [(TIMELINE_LATER, (3, 4)), (COMPARE_LINKS, (2, 5))],
    ids=["timeline", "compare"],
)
def test_the_link_listing_reads_every_page_of_the_deck(ident: str, counts: tuple[int, int]) -> None:
    """NUMBERS (A178's R-29 / R-31), both programs: a link counts as DRAWN only when its two
    items' keys are on ONE page of ``#opPages`` / ``#opcPages`` — the test's own rule, never the
    code's — so the header reads "N of M" with N the links drawn on no page, each such link is
    marked "not drawn (see below)" once, every page's note is listed once (a link joining two
    slides carries one note per end), and the label names the slides. Each case holds a link
    drawn on a page AFTER the first only (timeline-014: its one drawn link, on page 2; compare-053:
    two of its three), so a listing that reads its drawn links from page 1 alone says "4 of 4" /
    "4 of 5", and one that forgets it lists a deck says "this slide". (Pq-fix-v1-r1: the Timeline
    case added — the Compare twin alone let a Timeline listing read from page 1 pass.)"""
    case = _case(ident)
    st, page = _served(case)
    p = _prefix(page)
    pages = _blob(page, f"{p}Pages")
    assert pages is not None, f"no #{p}Pages on the page"
    keys = [{item.get("key") for item in one["items"]} for one in pages["pages"]]
    links = st.onepager_links if case.kind == "timeline" else st.onepager_compare_links
    gone = [ln for ln in links if not any(ln.pred in ks and ln.succ in ks for ks in keys)]
    later = [  # drawn, but on a page after the first only
        ln for ln in links if ln not in gone and not (ln.pred in keys[0] and ln.succ in keys[0])
    ]
    print(f"{ident} pages {len(keys)} links {len(links)} not drawn {len(gone)} later {len(later)}")
    assert len(keys) >= 2 and gone and later and len(gone) < len(links)
    assert (len(gone), len(links)) == counts
    assert f"Logic links not drawn — {len(gone)} of {len(links)}" in page
    assert page.count("not drawn (see below)") == len(gone)
    wanted = list(dict.fromkeys(n for one in pages["pages"] for n in one["link_notes"]))
    notes = _notice(page, "Logic links not drawn") or []
    assert notes == [_text(html.escape(n, quote=False)) for n in wanted], notes
    assert len(notes) == len(set(notes)) == 2 * len(gone)  # one note per end, each once
    assert 'aria-label="Logic links on these slides"' in page
    assert 'aria-label="Logic links on this slide"' not in page


@pytest.mark.parametrize("ident", [TIMELINE_K1, COMPARE_K1, TIMELINE_LINKS, COMPARE_LINKS])
def test_the_links_help_says_which_links_are_drawn(ident: str) -> None:
    """R-31 (words true at EVERY K): the links form's help says a link is drawn only when its two
    items share a slide, and names where any other link goes — at K = 1 and at K = 2, on both
    programs. H's sentence ("every link you add is drawn on the slide …") is on no page: at K >= 2
    a link joining two slides is drawn on neither. (Pq-fix-v1-r1: no test pinned these words.)"""
    case = _case(ident)
    _st, page = _served(case)
    p = _prefix(page)
    pages = _blob(page, f"{p}Pages")
    k = 1 if pages is None else len(pages["pages"])
    assert k == (1 if ident in (TIMELINE_K1, COMPARE_K1) else 2), (ident, k)
    m = re.search(
        rf"<h3 id={p}LinksHead[^>]*>Logic links</h3>\s*<p class=muted>(.*?)</p>", page, re.S
    )
    assert m, f"no #{p}LinksHead help"
    para = _text(m.group(1))
    assert para.endswith(f"): {LINKS_HELP}") and para.count(LINKS_HELP) == 1, para[-240:]
    assert f"id={p}LinkForm" in page[m.end() :]
    assert H_LINKS_HELP not in page and H_LINKS_HELP not in _text(page)


@pytest.mark.parametrize(("ident", "k"), [(TIMELINE_K2, 2), (COMPARE_K3, 3)])
def test_a_k_slide_page_says_it_draws_slide_one(ident: str, k: int) -> None:
    _st, page = _served(_case(ident))
    p = _prefix(page)
    note = re.search(rf'<div class="notice ok" role=status id={p}DeckNote>(.*?)</div>', page)
    assert note, f"no #{p}DeckNote"
    assert html.unescape(note.group(1)) == DECK_NOTE.format(k=k)
    assert page_timeline.DECK_PAGE_NOTE.format(k=k) == DECK_NOTE.format(k=k)
    assert f"What you see is one slide of the {k}: 16:9," in page
    assert "What you see is the slide:" not in page
    _st1, one = _served(_case(TIMELINE_K1 if p == "op" else COMPARE_K1))
    assert f"id={p}DeckNote" not in one and "What you see is the slide: 16:9," in one


# ── LAW 1 ─────────────────────────────────────────────────────────────────────────────────────


class _Elements(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.b = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.b += tag == "b"


def _b_count(page: str) -> int:
    parser = _Elements()
    parser.feed(page)
    return parser.b


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_law_1_the_pages_blob_is_text(kind: str) -> None:
    """LAW 1: the five marks in a page-K task AND its swimlane make no element and no attribute
    of the page (the ``b`` elements counted against the same page without them: an unescaped
    ``</script>`` would end the blob and open a real ``b``), the pages blob gives both names back
    whole, and a sentinel in an UNSELECTED column (G, "Owner") on every row reaches no byte.
    Both programs: Compare's sink is ``#opcPages`` (the list uploaded as prior AND current)."""
    base = list(_capacity_rows(130))
    sentinel = pop.SENTINEL
    plain = [(*base[0], "Owner")] + [(*r, sentinel) for r in base[1:]]
    marked = list(plain)
    last = marked[-1]
    marked[-1] = (MARKS, last[1], f"{MARKS} task", *last[3:])
    _st0, control = _upload(tuple(plain), kind)
    _st, page = _upload(tuple(marked), kind)
    p = _prefix(page)
    assert p == ("op" if kind == "timeline" else "opc") == _prefix(control)
    # first the elements: an unescaped blob would end at the marks' ``</script>`` (Timeline
    # 22 -> 27, Compare 47 -> 52 — the twins) before any JSON is read
    assert _b_count(page) == _b_count(control), (_b_count(page), _b_count(control))
    assert "<b>'s" not in page and "</script><b>" not in page
    pages = _blob(page, f"{p}Pages")
    assert pages is not None and len(pages["pages"]) >= 2
    where = [
        k
        for k, one in enumerate(pages["pages"])
        if any(it["name"] == f"{MARKS} task" for it in one["items"])
    ]
    assert where and where[0] >= 1, where  # on a page AFTER the first: only the pages blob has it
    assert MARKS in {ln["name"] for one in pages["pages"] for ln in one["lanes"]}
    for form in (
        sentinel,
        html.escape(sentinel),
        pop.ESCAPED_SENTINEL,
        json.dumps(sentinel)[1:-1],
        json.dumps(sentinel)[1:-1].replace("<", "\\u003c"),
    ):
        assert form not in page and form not in control, form
