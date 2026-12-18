"""LODESTAR's studio on the DECK (LODESTAR 2.5, stage Pb — PLAN-R 1.2 / P-PLAN b.6; the operator,
2026-12-06: "One at a time, arrows"): what the studio's state says of a list that needs more than
one slide, and that a list which fits one slide is handed EXACTLY what it was handed before.

* **A list that fits one slide** is the old studio, byte for byte, plus three keys — ``pages``,
  ``continued``, ``more`` — each ``null`` (LEAD-RULINGS-A178 R-28). The ONLY other moves are named:
  the five lists drawn at 4.6 pt before (``AT_THE_FLOOR``: drawn at 5.0 now, R-25 (2)) and
  compare-030's 4.6-pt sentence with them, and the rail's export words (R-31). Each is pinned by
  name against H's digest (d20f393d, printed by ``scratch/Pb/probes/q2.py`` on an H copy).
  Stage D2e (R-43, R-50) adds ONE more key, ``source`` — the exports' source line, just before
  the three pages keys — and rewords the driving-slack section's last sentence (ruling 15: the
  slide draws driving slack now): both are undone BY NAME in ``_as_h``, and H's digests stay.
* **A list past one slide** is drawn on K slides and NOTHING is left off: the state's ``pages``
  hold every page (page 1 is ``layout``), each item once across them; no left-off notice; the
  deck's sentence opens "Read with an assumption".
* **The headline and the HUD count the deck** — its slides and every swimlane on any of them
  (ZF-09, R-27). NUMBERS — the lead's model checks this.
* **Logic links** are drawn and counted over the deck: the notice counts the links drawn on NO
  slide (R-29). NUMBERS.
* **The preview** answers the deck; the HTML boot block carries no ``pages`` (its weight bound,
  R-28); LAW 1: the pages carry layout data only — a selected field's text as JSON text, an
  unselected field's nowhere.

Expected values are typed from the DECK the seams build and from H's printed literals — never
from the studio code under test.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import pytest
import test_lodestar_studio_api as sa
import test_lodestar_surface_uid as su
from lodestar_probe import request

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reports"))
import deck_population as dp
import test_onepager_deck_exports as dx

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import onepager as eng
from schedule_forensics.reports.onepager_compare import compare_layout_json
from schedule_forensics.web import lodestar_studio as studio
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.lodestar_history import History

PAGES_KEYS = ("pages", "continued", "more")

#: H's digest (d20f393d) of ``studio_state`` (regions in) for every one-slide case of the sample —
#: every 20th list of ``deck_cases()`` and every case of the d2b / deck23 / schedule families —
#: printed by ``scratch/Pb/probes/q2.py`` on an H copy: sha256 (16 hex) of the state's JSON,
#: sorted keys. Typed, never computed here.
H_DIGESTS: dict[str, str] = {
    "timeline-000-template": "e05b733f1b336d68",
    "timeline-020-long-lanes+risks": "33cb8e05be8eb543",
    "timeline-040-caps": "526ce1b4fdca40f9",
    "timeline-080-full-span+long-lanes": "af07da390e820c00",
    "timeline-100-long-files": "1175f7d6345d549e",
    "timeline-120-long-lanes+dense+edge": "de86317fe31e3d25",
    "timeline-140-many-lanes+long-lanes": "53d0280c3ff3686f",
    "timeline-160-full-span+long-tasks": "9a6232e6c556b508",
    "timeline-180-template": "8c4d671005eb789d",
    "timeline-200-long-lanes": "6c28f811edb31059",
    "timeline-220-caps": "5ebe4540d2493dfe",
    "timeline-240-many-lanes": "ef9467cf6bbf074d",
    "timeline-260-full-span": "abf100a1d3cef401",
    "timeline-280-long-files+risks": "1a3e653e2bf5408e",
    "timeline-300-long-lanes+dense": "4d25fedb5f0b71d7",
    "timeline-320-many-lanes+long-lanes+links": "de77a406633f2c4c",
    "compare-016-full-span+long-tasks+long-lanes+renames": "9c8715bf7eb827b0",
    "compare-036-template": "bf8df5795e5227e2",
    "compare-056-long-lanes+long-files+renames+reordered": "8556086df7ddc7b6",
    "compare-076-caps+renames+reordered": "c78f697b689e659f",
    "compare-116-full-span+reordered": "95f004856104558e",
    "compare-136-long-files+long-tasks+full-span+renames+reordered": "deb007b20181eb9b",
    "compare-156-long-lanes+dense+caps+reordered": "19bc39fea08675bc",
    "compare-196-full-span+long-tasks+renames": "ce7e18617bff20eb",
    "compare-216-template": "f29eae32bb2213a7",
    "compare-236-long-lanes": "5c6392465f3ba3e4",
    "compare-256-caps+renames": "941ac4d1e1546988",
    "compare-296-full-span": "54658488e8ee6766",
    "compare-316-long-files": "d55dd21eb7ca01e8",
    "s1-data-date-3-1": "0793f86602373829",
    "s1-data-date-3-10": "1e2d89ff4432fb10",
    "s2-floor": "9693c734b88dc9e6",
    "s3-k-2-of-3-on-the-first-day-timeline": "3b2511bd5251949f",
    "s3-k-2-of-3-on-the-first-day-compare": "72aa96040c3ac931",
    "s3-k-1-of-3-on-the-first-day-timeline": "6da8ab6fcd5434e4",
    "s3-k-1-of-3-on-the-first-day-compare": "3c57e0818458ce2b",
    "s3-k-2-of-4-on-the-first-day-timeline": "61f6cbc5de6e04e1",
    "s3-k-2-of-4-on-the-first-day-compare": "4bdc7a809652ad64",
    "s3-k-2-of-3-a-day-past-the-first-day-timeline": "a53674caeb0f3077",
    "s3-k-2-of-3-a-day-past-the-first-day-compare": "15ef8f615bd71372",
    "s3-k-2-of-6-rounds-down-a-day-past-the-first-day-timeline": "6e2fe39896e33967",
    "s3-k-2-of-6-rounds-down-a-day-past-the-first-day-compare": "3477d975f8948b24",
    "s4-before-the-window-timeline": "cfb1724e1af953c1",
    "s4-before-the-window-compare": "8bf96cfda48e34e5",
    "s4-inside-the-window-timeline": "414cc6db45b06665",
    "s4-inside-the-window-compare": "cdd346dd24c3eeb4",
    "s4-past-the-window-timeline": "9d28717230fa69fc",
    "s4-past-the-window-compare": "a84e4725a3de3b03",
    "s5-complete-relocated": "989bfea0e7a4a86d",
    "s7-extras": "17e05f242637e07b",
    "s8-extras-no-date-runs-timeline": "6b454b4854755a13",
    "s8-extras-no-date-runs-compare": "6f377c54dc626d9e",
    "c1-shaded-pair": "a96bf048de08c1b7",
    "c2-change": "7ffcf17da571a081",
    "c2-negative": "64980378e7c02285",
    "c2-two-day-lengths": "c706b37f5e974346",
    "c2-show-off": "b27cdc53899f7d84",
    "c2-target-unflagged": "f9b79458b2953ca9",
    "c2-target-255": "0c0aeacac0a2e6dd",
    "c2-target-1000": "631688743383996a",
    "timeline-A00-tall-stack-39": "ed2e1b787a65f7fb",
    "timeline-A01-tall-stack-40": "9f5b99bf520d5fe6",
    "compare-A00-tall-stack-40": "d1e1eb9eb93fd1fb",
    "timeline-A17-far-row-base": "a87724d75ef52abc",
    "timeline-A19-far-row-plus-one-inside": "b8387c17e4ab0081",
    "timeline-A20-years-40": "d175232e6a18ddee",
    "timeline-A21-years-60": "54926b2a985489e4",
    "timeline-A22-years-90": "ca09891f77c3cd32",
    "compare-A05-years-40": "252cd75d3de057e6",
    "compare-A06-years-60": "e1ff892e255ec9d3",
    "timeline-A23-links-cross-45": "abdf277861e5fdbf",
    "compare-A07-links-cross-45": "52159d1de38d55e8",
    "compare-A08-log-one-lane-160": "86a9ced27a7f77db",
    "compare-A12-log-none": "28d0c27df16370c3",
    "compare-A13-log-fits": "7981f790ba046118",
    "compare-A14-log-new-and-removed": "ac45545850516202",
    "timeline-A26-limits-widest": "d38f7f17ffb3b736",
    "timeline-A27-limits-words": "810f2f7de68c6ff5",
    "compare-A17-limits-widest": "5fe9f68e590db73e",
    "compare-A18-limits-words": "f233a1b1a75e2ac9",
    "timeline-A28-years-44": "8f5028907ece50b3",
    "compare-A19-years-38": "7a199d8b1879f61d",
    "schedule-30-tasks-1-lanes-0-extras": "3fb77bc1a9c8fd5a",
    "schedule-30-tasks-1-lanes-2-extras": "9367965d6e9538e1",
    "schedule-30-tasks-1-lanes-6-extras": "470f70737e56d5c1",
    "schedule-30-tasks-3-lanes-0-extras": "205952a2f91cc32d",
    "schedule-30-tasks-3-lanes-2-extras": "f8114f0be58f9892",
    "schedule-30-tasks-3-lanes-6-extras": "939f6cd851e5139d",
    "schedule-30-tasks-8-lanes-0-extras": "4d114e0c1a27a9ac",
    "schedule-30-tasks-8-lanes-2-extras": "d7d91dfc0c86dade",
    "schedule-30-tasks-8-lanes-6-extras": "6e2575c8f2caa0ed",
    "schedule-120-tasks-1-lanes-0-extras": "fd517892d9967d9b",
    "schedule-120-tasks-3-lanes-0-extras": "92d9aef3d89e55d6",
    "schedule-compare-30-tasks": "a9557c9df071f7c6",
    "schedule-measured-54-in-6": "eda277cd192c3635",
}
#: ... and for the five lists H drew at 4.6 pt (``AT_THE_FLOOR``): H's digest WITHOUT ``layout``
#: (their page 1 is the deck's own at 5.0 pt — R-25 (2), d.12 — pinned apart).
H_DIGESTS_NO_LAYOUT: dict[str, str] = {
    "timeline-228-long-lanes+dense+long-tasks+risks": "cf460e186a60187b",
    "compare-030-long-lanes+dense+risks": "9e70b86b2c111b2e",
    "compare-066-long-lanes+dense+long-tasks": "a604b8204efbd1cc",
    "compare-084-long-lanes+dense+renames+reordered": "d40b633274762344",
    "compare-282-long-lanes+dense+full-span+renames": "a65e50e1ef0f5b87",
}
#: A Timeline whose DOCUMENT carries a note ("finish before start"): the sample's Timeline lists
#: carry none (``scratch/Pb/probes/q5.py``: 186 one-slide cases with document notes, all Compare),
#: so without it a studio that dropped a list's notes would pass (ATK-Pb-07's M5 survived) —
#: H's digest printed by ``q6.py`` on an H copy.
NOTED_ROWS = (
    su.HEAD6,
    ("", 1, "Kickoff", "01/04/2027", "01/20/2027", ""),
    ("Build", 2, "Frame", "03/10/2027", "02/01/2027", ""),
    ("Build", 3, "Fit out", "03/01/2027", "04/15/2027", ""),
)
NOTED_H_DIGEST = "09f7d9dfdf301b49"
#: compare-030's 4.6-pt sentence, which H's "Read with an assumption" opened with (its deck draws
#: it at 5.0 pt and says nothing of a size: P2).
COMPARE_030_DENSE = (
    "Dense comparison: 95 items across 9 swimlanes — labels reduced to 4.6 pt to fit one slide."
)
#: The rail's export words: H's, and the words true at every K (R-31; the operator may reword).
H_FINE = (
    "Every export carries the slide — its lists, dates, logic links and risks — so dropping it on "
    "“Restore a slide” brings the slide back. Print makes a page for paper; a PDF saved from the "
    "Print dialog cannot be restored."
)
NEW_FINE = (
    "Every export carries every slide — their lists, dates, logic links and risks — so dropping it "
    "on “Restore a slide” brings the slides back. Print makes a page for each slide in Microsoft "
    "Edge or Google Chrome (another browser prints one page that says it cannot mark every page); "
    "a PDF saved from the Print dialog cannot be restored."
)
# MOVED BY NAME (lane P, R-169; R-100 Q6 — a sentence the guard makes false is corrected in the
# change, R-97): "a page for each slide" is true only where the guard lifts. Was:
#     "… brings the slides back. Print makes a page for each slide; a PDF saved "
#     "from the Print dialog cannot be restored."
#: The driving-slack section's last sentence (a pair of schedules' rail): H's, which said the
#: slide draws no driving slack, and stage D2e's (ruling 15; the operator may reword).
H_SLACK = (
    "The two switches are kept with the slide and its exports; the slide itself does not draw "
    "driving slack yet."
)
NEW_SLACK = (
    "The two switches are kept with the slides and their exports; while driving slack is shown "
    "and both slots hold a schedule, a task that has a CURRENT value carries it after its label "
    "on its slide (DS, in working days) — the target task marked as the target, any other with "
    "PRIOR's value and the change when the change is shown and PRIOR has a value."
)


def _digest(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[
        :16
    ]


def _studio_state(st: Any, page: str, today: dt.date, regions: bool = True) -> dict[str, Any]:
    return studio.studio_state(st, History(), page, today, today, regions=regions)


def _page(dc: dp.DeckCase) -> str:
    return "compare" if dc.kind == "compare" else "timeline"


def _deck(st: Any, page: str, today: dt.date) -> eng.Deck:
    seam = page_compare.onepager_compare_deck if page == "compare" else page_timeline.onepager_deck
    deck = seam(st, today, today)
    assert deck is not None
    return deck


def _page_json(page: str, lay: Any) -> dict[str, Any]:
    return compare_layout_json(lay) if page == "compare" else eng.layout_json(lay)


def _sample() -> list[dp.DeckCase]:
    return [
        dc
        for i, dc in enumerate(dp.deck_cases())
        if dc.family in ("d2b", "schedule", "deck23")
        or i % 20 == 0
        or dc.ident.startswith(dp.AT_THE_FLOOR_PREFIXES)
    ]


def _as_h(state: dict[str, Any], ident: str) -> dict[str, Any]:
    """The state with the moves this stage NAMES undone — anything else that moved stays moved."""
    out = dict(state)
    for key in PAGES_KEYS:
        out.pop(key)
    # stage D2e's two moves (R-43): the ``source`` key — a string wherever there is a slide — and
    # the driving-slack section's last sentence, on the rail of a pair of schedules only
    assert isinstance(out.pop("source"), str), ident
    regions = dict(out["regions"])
    new_slack = html.escape(NEW_SLACK)
    assert H_SLACK not in regions["rail"] and html.escape(H_SLACK) not in regions["rail"], ident
    assert regions["rail"].count(new_slack) == regions["rail"].count("id=lsSlack"), ident
    regions["rail"] = regions["rail"].replace(new_slack, html.escape(H_SLACK))
    assert regions["rail"].count(NEW_FINE) == 1, ident
    regions["rail"] = regions["rail"].replace(NEW_FINE, H_FINE)
    out["regions"] = regions
    if ident.startswith(dp.AT_THE_FLOOR_PREFIXES):
        out.pop("layout")
    if ident.startswith("compare-030"):
        notices = [dict(n) for n in out["notices"]]
        (assumed,) = [n for n in notices if n["key"] == "assumed"]
        assumed["items"] = [COMPARE_030_DENSE, *assumed["items"]]
        out["notices"] = notices
        first = f"<li>{studio._e(assumed['items'][1])}</li>"
        assert regions["main"].count(first) == 1
        regions["main"] = regions["main"].replace(
            first, f"<li>{studio._e(COMPARE_030_DENSE)}</li>{first}"
        )
    return out


def test_a_fitting_list_is_the_old_studio_plus_three_keys() -> None:
    """Every one-slide case of the sample: the three pages keys are there, LAST before the
    regions, and ``null``; with the moves stages Pb and D2e name undone (``_as_h``: the three
    keys, D2e's fourth — ``source`` — and the two reworded sentences) the state is H's, digest
    for digest — so no other byte moved. The five ``AT_THE_FLOOR`` lists by name: their
    ``layout`` is the deck's page 1 (5.0 pt), which is NOT H's slide. Red at H: the three keys are
    missing; red on 7c0fed12 (before D2e): ``KeyError: 'source'``."""
    seen, wrong = set(), []
    for dc in _sample():
        st, today, page = dp.session(dc), dp.today(dc), _page(dc)
        deck = _deck(st, page, today)
        if len(deck.pages) != 1:
            continue
        seen.add(dc.ident)
        state = _studio_state(st, page, today)
        if list(state)[-4:] != [*PAGES_KEYS, "regions"] or any(
            state[k] is not None for k in PAGES_KEYS
        ):
            wrong.append((dc.ident, "pages keys", list(state)[-4:]))
            continue
        if dc.ident.startswith(dp.AT_THE_FLOOR_PREFIXES):
            old = dp.old_layout(dc)
            assert state["layout"] == _page_json(page, deck.pages[0]), dc.ident
            assert state["layout"] != _page_json(page, old), dc.ident
            want = H_DIGESTS_NO_LAYOUT[dc.ident]
        else:
            want = H_DIGESTS[dc.ident]
        got = _digest(_as_h(state, dc.ident))
        if got != want:
            wrong.append((dc.ident, got, want))
    noted = _studio_state(su._list(NOTED_ROWS, "noted.xlsx"), "timeline", dt.date(2027, 5, 1))
    if any(noted.get(k, 0) is not None for k in PAGES_KEYS):
        wrong.append(("noted", "pages keys", list(noted)[-4:]))
    elif _digest(_as_h(noted, "noted")) != NOTED_H_DIGEST:
        wrong.append(("noted", _digest(_as_h(noted, "noted")), NOTED_H_DIGEST))
    assert wrong == [], wrong
    assert seen == set(H_DIGESTS) | set(H_DIGESTS_NO_LAYOUT), sorted(
        seen ^ (set(H_DIGESTS) | set(H_DIGESTS_NO_LAYOUT))
    )


# ── a list past one slide ─────────────────────────────────────────────────────────────────────


def _case(ident: str) -> dp.DeckCase:
    family = dp.schedule_family() if ident.startswith("schedule-") else dp.deck_cases()
    return next(dc for dc in family if dc.ident == ident)


def _k_case(which: str) -> tuple[Any, str, dt.date, list[str], str]:
    """``(session, page, data date, the names the case draws, its K-slides sentence)`` — the names
    from the DOCUMENT (the list's items, the pair's compared rows), never from a layout."""
    if which == "timeline":
        st, page, today = dx._cap(), "timeline", dx.TODAY
    elif which == "compare":
        st, page, today = dx._cap_pair(), "compare", dx.TODAY
    else:
        dc = _case(
            "schedule-120-tasks-3-lanes-6-extras"
            if which == "schedule"
            else "c3-ssi-compare-window"
        )
        st, page, today = dp.session(dc), _page(dc), dp.today(dc)
    if page == "compare":
        cdoc = page_compare.onepager_compare_view(st)[0]
        assert cdoc is not None
        names = [r.name for r in cdoc.rows]
    else:
        view = page_timeline.onepager_view(st)[0]
        assert view is not None
        names = [i.name for i in view.items]
    return st, page, today, names, which


#: The deck's sentence, typed (``reports.onepager.slides_note``'s words) per case and K.
SENTENCE = {
    "timeline": "This list needs {k} slides so that its labels stay readable (at least 5.0 pt): "
    "every row of the list is drawn once.",
    "compare": "This comparison needs {k} slides so that its labels stay readable (at least "
    "5.0 pt): every compared row is drawn once.",
    "schedule": "This schedule needs {k} slides so that its labels stay readable (at least "
    "5.0 pt): every flagged task is drawn once.",
    # RE-PINNED BY NAME (SRC-FIX, lead ruling R-195: E-12-F4 — under a date window the sentence
    # says only the rows the window keeps are drawn; a LEAD NOTE). The old pin, kept:
    #   "ssi-window": "This comparison needs {k} slides so that its labels stay readable (at least "
    #   "5.0 pt): every compared task is drawn once.",
    "ssi-window": "This comparison needs {k} slides so that its labels stay readable (at least "
    "5.0 pt): every compared task not wholly outside the date window is drawn once.",
}
#: K per case, as the deck draws it (P1 / the q2 probe at H): typed.
K_OF = {"timeline": 3, "compare": 3, "schedule": 4, "ssi-window": 30}


def _drawn_names(state: dict[str, Any]) -> list[str]:
    return [p["name"] for lay in state["pages"] for p in lay["items"] if p["kind"] == "item"]


@pytest.mark.parametrize("which", ["timeline", "compare", "schedule", "ssi-window"])
def test_a_k_slide_list_shows_every_page_and_leaves_nothing_off(which: str) -> None:
    st, page, today, names, _ = _k_case(which)
    deck = _deck(st, page, today)
    k = K_OF[which]
    assert len(deck.pages) == k
    state = _studio_state(st, page, today)
    assert list(state)[-4:] == [*PAGES_KEYS, "regions"]
    assert len(state["pages"]) == k and state["layout"] == state["pages"][0]
    assert state["pages"] == [_page_json(page, p) for p in deck.pages]
    assert state["continued"] == [list(c) for c in deck.continued]
    assert state["more"] == [list(m) for m in deck.more]
    assert any(state["continued"]) or which == "ssi-window", state["continued"]
    # every item of the document once, over the pages — nothing left off any of them
    assert Counter(_drawn_names(state)) == Counter(names)
    assert all(lay["left_off"] == [] for lay in state["pages"])
    keys = [n["key"] for n in state["notices"]]
    assert "left-off" not in keys, keys
    text = json.dumps(state, ensure_ascii=False)
    assert "does not fit one slide" not in text and "left off the slide —" not in text
    (assumed,) = [n for n in state["notices"] if n["key"] == "assumed"]
    assert assumed["items"][0] == SENTENCE[which].format(k=k), assumed["items"][:1]
    assert all(
        lay["subtitle"].endswith(f" · slide {n} of {k}") for n, lay in enumerate(state["pages"], 1)
    ), [p["subtitle"][-20:] for p in state["pages"]]
    if which == "compare":
        # R-35 (LEAD-RULINGS-A178): each part of the swimlane split over the slides draws a
        # CHANGE SUMMARY counting its WHOLE swimlane — today's behaviour, pinned; stage E decides
        # the disclosure (no page or studio sentence says it after G4)
        parts = [
            sm["lines"]
            for n, lay in enumerate(state["pages"])
            for sm in lay["summaries"]
            if sm["lane"] in {*state["continued"][n], *state["more"][n]}
        ]
        assert len(parts) == k and all(p == parts[0] for p in parts), parts
        assert parts[0] == ["unchanged 130 · no slip"], parts[0]


def test_mutation_a_state_of_the_old_slide_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    """MUTATION: the studio handed the OLD one-page slide as a one-page deck (H's seam) — the
    same reads name it: no pages, and the slide leaves 15 rows off."""

    def old(st: Any, today: dt.date, made: dt.date | None = None) -> eng.Deck | None:
        lay = page_timeline.onepager_layout(st, today, made)
        return None if lay is None else eng.Deck((lay,), (lay.row_h, lay.label_pt), ((),), ((),))

    monkeypatch.setattr(studio, "onepager_deck", old)
    st, page, today, names, _ = _k_case("timeline")
    state = _studio_state(st, page, today, regions=False)
    assert state["pages"] is None and len(state["layout"]["left_off"]) == 15
    assert Counter(p["name"] for p in state["layout"]["items"]) != Counter(names)


# ── the headline and the HUD count the deck (ZF-09, R-27) — NUMBERS ────────────────────────────


def _hud(state: dict[str, Any]) -> dict[str, str]:
    return {h["label"]: h["value"] for h in state["hud"]}


def test_the_headline_and_the_hud_count_the_deck() -> None:
    """timeline-006: 38 swimlanes over its 2 slides (page 1 draws 20; H said 35 "on one slide");
    the 130-row list: "on 3 slides", its line "exports the 3 slides"; the SSI window (R-27's
    record): 816 swimlanes on 29 slides (H said 39)."""
    dc = _case("timeline-006-many-lanes")
    st, today = dp.session(dc), dp.today(dc)
    deck = _deck(st, "timeline", today)
    assert len(deck.pages) == 2 and len(deck.pages[0].lanes) == 20 and eng.deck_lanes(deck) == 38
    state = _studio_state(st, "timeline", today, regions=False)
    assert state["takeaway"].startswith(
        "38 swimlanes, 29 milestones and 40 activities on 2 slides — "
    ), state["takeaway"]
    assert _hud(state)["SWIMLANES"] == "38"
    cap = _studio_state(dx._cap(), "timeline", dx.TODAY, regions=False)
    assert (
        cap["takeaway"]
        == "1 swimlanes, 0 milestones and 130 activities on 3 slides — 2027 to 2027."
    )
    assert "⤓ POWERPOINT exports the 3 slides as native, editable shapes." in cap["sub"]
    t3 = _case("t3-ssi-timeline-window")
    st, today = dp.session(t3), dp.today(t3)
    ssi = _studio_state(st, "timeline", today, regions=False)
    assert ssi["takeaway"].startswith(
        "816 swimlanes, 86 milestones and 783 activities on 29 slides — "
    ), ssi["takeaway"]
    assert _hud(ssi)["SWIMLANES"] == "816"


@pytest.mark.parametrize(
    ("case", "milestones", "activities", "slides"),
    [
        ("timeline-006-many-lanes", "29", "40", 2),
        ("cap130", "0", "130", 3),
        ("t3-ssi-timeline-window", "86", "783", 29),
    ],
    ids=["two-slides", "three-slides", "a-date-window-over-29-slides"],
)
def test_the_hud_counts_milestones_and_activities_of_the_deck_it_draws(
    case: str, milestones: str, activities: str, slides: int
) -> None:
    """E-12-F2 (NUMBERS): the HUD's ACTIVITIES and MILESTONES are the counts of the rows the deck
    DRAWS — over K >= 2 slides, and under a date window (``t3``: 86 milestones and 783 activities
    on 29 slides, R-27's record; the window leaves other rows off). Before this the HUD's other
    two cells were read only at K = 1, so a count taken from the unwindowed list, or one that is
    off by a constant at K >= 2, passed every test. The expected counts are typed (the headline's
    own words in the test above), and each cell is also held against the headline's numbers read
    out of the same state."""
    if case == "cap130":
        st, today = dx._cap(), dx.TODAY
    else:
        dc = _case(case)
        st, today = dp.session(dc), dp.today(dc)
    state = _studio_state(st, "timeline", today, regions=False)
    assert len(state["pages"]) == slides
    hud = _hud(state)
    assert (hud["MILESTONES"], hud["ACTIVITIES"]) == (milestones, activities), hud
    said = re.match(r"(\d+) swimlanes, (\d+) milestones and (\d+) activities on", state["takeaway"])
    assert said is not None, state["takeaway"]
    assert (said.group(2), said.group(3)) == (hud["MILESTONES"], hud["ACTIVITIES"])


# ── logic links over the deck (R-29) — NUMBERS ────────────────────────────────────────────────


def _compare_links(links: tuple[tuple[int, int], ...]) -> LodestarState:
    st = dx._cap_pair()
    key_of = {row: key for key, _label, row in page_compare.linkable_rows(st)}
    for a, b in links:
        dx.act.edit_links(st, "compare", "add", key_of[a + 2], key_of[b + 2], "FS")
        assert not st.onepager_compare_links_is_error, (a, b)
    return st


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_links_are_drawn_and_counted_over_the_deck(page: str) -> None:
    """The 130-row list with three FS links (Row 000→128 across slides 1 and 3; 000→001 on slide
    1; 125→128 on slide 3): two are drawn, ONE on no slide — "1 of 3", never "2 of 3" (its two
    end-notes) — and the rail says "drawn" twice, "not drawn" once."""
    st = dx._cap(links=dx._LINKS) if page == "timeline" else _compare_links(dx._LINKS)
    deck = _deck(st, page, dx.TODAY)
    assert len(deck.pages) == 3
    state = _studio_state(st, page, dx.TODAY)
    assert [ln["drawn"] for ln in state["links"]] == [False, True, True]
    (notice,) = [n for n in state["notices"] if n["key"] == "links"]
    assert notice["title"] == "Logic links not drawn — 1 of 3", notice["title"]
    assert notice["items"] == eng.deck_link_notes(deck) and len(notice["items"]) == 2
    assert [re.search(r"is on slide (\d)\.$", n).group(1) for n in notice["items"]] == ["3", "1"]
    rail = state["regions"]["rail"]
    assert re.findall(r'class="ls-link-state( is-off)?">(drawn|not drawn)<', rail) == [
        (" is-off", "not drawn"),
        ("", "drawn"),
        ("", "drawn"),
    ]


# ── the preview, the boot page, LAW 1 ─────────────────────────────────────────────────────────


def _live(st: Any) -> sa.Live:
    holder = LodestarState(onepager_today=None)
    for name in (
        "onepager",
        "onepager_prior",
        "onepager_current",
        "onepager_links",
        "onepager_compare_links",
        "onepager_today",
        "onepager_title",
    ):
        setattr(holder, name, getattr(st, name))
    return sa._start(holder)


def test_the_preview_answers_the_deck() -> None:
    """``/api/preview`` on the 130-row list: ``pages`` (K = 3) with ``layout`` its page 1, each
    page at the proposed data date — and the session itself untouched; a list that fits one slide:
    the three keys ``null``."""
    live = _live(dx._cap())
    try:
        before = (live.state.onepager_today, len(live.state.history.past))
        got = sa._call(live, "preview", page="timeline", today="2027-02-15")
        assert len(got["pages"]) == 3 and got["layout"] == got["pages"][0]
        assert {p["today_iso"] for p in got["pages"]} == {"2027-02-15"}
        assert got["continued"] == [[], [0], [0]] and got["more"] == [[0], [0], []]
        assert (live.state.onepager_today, len(live.state.history.past)) == before
    finally:
        sa._stop(live)
    live = sa._start()
    try:
        sa._call(live, "example", page="timeline")
        got = sa._call(live, "preview", page="timeline", today="2027-02-15")
        assert got["layout"] is not None and [got[k] for k in PAGES_KEYS] == [None, None, None]
    finally:
        sa._stop(live)


def _boot(html: str) -> dict[str, Any]:
    m = re.search(r'<script type="application/json" id=lsState>(.*?)</script>', html, re.S)
    assert m is not None
    return dict(json.loads(m.group(1)))


def test_the_boot_page_carries_no_pages() -> None:
    """The 130-row list: the page's boot block keeps ``continued`` / ``more`` and carries no
    ``pages`` (R-28: the page's weight bound); ``/api/state`` carries all three."""
    live = _live(dx._cap())
    try:
        page = request(live.port, "GET", "/onepager")
        boot = _boot(page.body.decode())
        assert "pages" not in boot and boot["continued"] == [[], [0], [0]], list(boot)[-4:]
        got = sa._state(live, "timeline")
        assert len(got["pages"]) == 3 and got["continued"] == boot["continued"]
    finally:
        sa._stop(live)


def _forms(text: str) -> set[str]:
    """``text`` as any sink could write it: raw, JSON-escaped (either way), HTML-escaped, and with
    its ``<`` as the boot block's ``\\u003c``."""
    return {
        text,
        json.dumps(text)[1:-1],
        json.dumps(text, ensure_ascii=False)[1:-1],
        html.escape(text),
        json.dumps(text)[1:-1].replace("<", "\\u003c"),
    }


@pytest.mark.parametrize(
    "ident", ["schedule-120-tasks-3-lanes-2-extras", "schedule-compare-120-tasks"]
)
def test_law_1_the_pages_carry_data_only(ident: str) -> None:
    """LAW 1 on every sink the pages reach — ``/api/state``, the HTML, ``/api/preview`` and a
    studio call's answer: the swimlane and the SELECTED field that hold the five marks carry them
    as JSON string values only (no ``<b>`` outside a JSON string, no element made by the data);
    the UNSELECTED field's sentinel reaches no byte; a page holds no key beyond the layout's."""
    dc = _case(ident)
    page = _page(dc)
    st = dp.session(dc)
    live = _live(st)
    try:
        today = sa.TODAY
        deck = _deck(live.state, page, today)
        assert len(deck.pages) >= 2, ident
        keys = set(_page_json(page, deck.pages[0]))
        sinks = {
            "state": request(live.port, "GET", f"/api/state?page={page}").body,
            "html": request(
                live.port, "GET", "/onepager-compare" if page == "compare" else "/onepager"
            ).body,
            "preview": request(
                live.port,
                "POST",
                "/api/preview",
                body=json.dumps({"page": page, "today": "2026-06-01"}).encode(),
                headers=[sa.JSON_CT],
            ).body,
            "call": request(
                live.port,
                "POST",
                "/api/title",
                body=json.dumps({"page": page, "title": "LAW 1"}).encode(),
                headers=[sa.JSON_CT],
            ).body,
        }
        for where, raw in sinks.items():
            text = raw.decode("utf-8")
            # (each fact computed first: a failing ``in`` over a 300 KB answer is not diffed)
            leaked = [f for f in _forms(dp.SENTINEL) if f in text]
            assert leaked == [], where
            if where == "html":
                # the boot block holds data only: no element made by the marks
                made = "<b>'s" in text
                assert not made, where
                continue
            data = json.loads(text)
            pages = data["pages"]
            assert pages and all(set(p) == keys for p in pages), where
            marks = json.dumps(pages, ensure_ascii=False).count(json.dumps(dp.MARKS)[1:-1])
            assert marks > 0, where
    finally:
        sa._stop(live)
