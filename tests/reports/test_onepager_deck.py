"""Invariant D9 "every deck" (ADR-0546, LODESTAR 2.3 — stage S0b): the deck oracle's own proof.

The operator's ask of 2026-12-01: nothing is ever omitted because it does not fit. A list too
big for one slide becomes a DECK, and two instruments judge it — ``page_space_oracle`` every
slide (with the 2.3 slide rules its docstring lists, which are OFF unless asked for by name),
``deck_oracle`` the deck those slides make. Both are written before the layout, by someone who
does not write it.

A check that has never failed has proven nothing, and no layout draws a deck yet — so this
module builds one BY HAND, as the plain dicts the browser will receive: a list of three
swimlanes and 64 rows on two slides, its middle swimlane SPLIT across them, a logic link
that CROSSES the break (a numbered stub at each end, a key line under each chart), a link
drawn whole, a link that is not shown and says why, CHANGE SUMMARY boxes that point at a
"Change log (continued)" slide, and that slide. The oracle must pass it (and it is not clean
by being empty), and then every rule gets a twin that is red BY THAT RULE'S NAME:

* one twin per kind of :data:`deck_oracle.DECK_KINDS` and per kind of
  :data:`page_space_oracle.OPT_IN_KINDS` (the registries ``RED_DECK`` / ``RED_SLIDE`` — a rule
  without a twin fails ``test_every_..._rule_has_a_twin``);
* the contract's four named teeth: a row dropped, a row drawn twice, a planner that says "all
  fits" (the rows off the slide — and the rows squeezed onto it), a floor of 6.0;
* the count's minimum over the ladder, against a small next-fit planner written here from the
  contract's arithmetic: the deck at the largest label that reaches the fewest slides is
  green; the label pinned at the floor, a slide too many, a wider column than needed, a
  planner that ignores its pin and a planner that lies are each named.

THE POPULATION'S DECKS (stage S0c) are the second half of this module: the same two oracles
on the decks the PRODUCT draws of the seeded population (``page_space_population``), at both
pages. WHAT A LATER STAGE SWITCHES ON HERE is one skip line per layout stage, naming the stage
that deletes it — eight module fixtures, listed where that half begins.
"""

from __future__ import annotations

import ast
import copy
import dataclasses
import re
import sys
from collections import Counter
from collections.abc import Callable, Collection, Mapping, Sequence
from functools import cache, lru_cache
from itertools import pairwise
from pathlib import Path
from typing import Any

import pytest

from reports import deck_oracle as decks
from reports import page_space_oracle as oracle
from reports import page_space_population as pop
from reports.deck_oracle import DeckExpect, DeckFault
from reports.page_space_oracle import Box, Expect, om
from schedule_forensics.reports import onepager as product_layout

# ── the list, written by hand ─────────────────────────────────────────────────────────────────

#: The page (16:9) and its furniture, in points: the content from x 14 to 944, the legend's
#: rule 36 pt above the foot, and — every text of this deck being 7 pt or more — a caption
#: strip of 8.5 pt between the last swimlane band and that rule.
PAGE = "16x9"
W, H = 960.0, 540.0
RIGHT, RULE = W - 16.0, H - 36.0
LANES_Y0, LANES_Y1 = 75.0, RULE - 8.5
PAD, GAP = 2.5, 2.0
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
#: Three swimlanes in the list's own order: (name, letter, how many TASK rows).
SWIMLANES = (("Flight Manifests", "A", 12), ("Crew Life", "B", 40), ("Dallas", "C", 11))
INDEX = {letter: i for i, (_name, letter, _n) in enumerate(SWIMLANES)}
NAME = {letter: name for name, letter, _n in SWIMLANES}
#: One risk of the register, drawn as the last row of the last swimlane.
RISK = ("Dallas", "Vendor late")
TITLE = "Program review"
SUBTITLE = "Prior a.xlsx \u2192 current b.xlsx \u00b7 prepared 2026-11-30"


def _rows(letter: str) -> list[dict[str, Any]]:
    """The rows of one swimlane: its tasks, and (the last swimlane) the risk after them."""
    tasks = next(n for _name, a, n in SWIMLANES if a == letter)
    out = [
        {"name": f"Task {letter}{i}", "uid": f"{INDEX[letter] + 1}{i:02d}", "key": f"k-{letter}{i}"}
        for i in range(1, tasks + 1)
    ]
    if NAME[letter] == RISK[0]:
        out.append({"name": RISK[1], "uid": "", "key": "r-1", "risk": True})
    return out


ROWS = {letter: _rows(letter) for _name, letter, _n in SWIMLANES}
#: The deck's plan: per slide, its bands as (swimlane, first row, how many rows). At 8.5 pt a
#: row is at least 12.75 pt: 32 rows and two bands are 420 of the 420.5 pt a slide's lanes
#: zone holds — both slides are FULL.
LABEL = 8.5
PLAN = [[("A", 0, 12), ("B", 0, 20)], [("B", 20, 20), ("C", 0, 12)]]
#: The comparison's change log, by swimlane: (row, the change as the Change log table has it).
CHANGES = {
    "A": [(2, "finish +12 cal d (6/27/27 to 7/9/27)")],
    "B": [
        (1, "finish +30 cal d (6/27/27 to 7/27/27)"),
        (4, "finish +9 cal d (6/27/27 to 7/6/27)"),
        (6, "finish +3 cal d (6/27/27 to 6/30/27)"),
        (8, "finish +2 cal d (6/27/27 to 6/29/27)"),
        (21, "finish +5 cal d (6/27/27 to 7/2/27)"),
        (23, "finish +4 cal d (6/27/27 to 7/1/27)"),
    ],
    "C": [(1, "finish +7 cal d (6/27/27 to 7/4/27)")],
}
#: How many of a part's entries its box shows (the rest are on the change-log slide).
SHOWN = {("B", 0): 2, ("B", 20): 1}
COUNTS = {"A": "unchanged 11 \u00b7 slipped 1", "B": "unchanged 34 \u00b7 slipped 6"}
COUNTS["C"] = "unchanged 10 \u00b7 slipped 1"
#: The operator's links, in the order made: one that crosses the break, one inside slide 2,
#: one whose predecessor is no longer in the list.
LINKS = (("k-A2", "k-C3", "FS"), ("k-B22", "k-C1", "FS"), ("k-gone", "k-C4", "FS"))
NOTE = "logic link \u201cOld item\u201d \u2192 \u201cDallas \u00b7 Task C4\u201d (FS) is not drawn"
NOTE += " \u2014 \u201cOld item\u201d is no longer in the list."


def expect(*, compare: bool = True, links: bool = True) -> DeckExpect:
    """What the lists above ASK of their deck."""
    rows = [
        (name, row["name"]) for name, a, _n in SWIMLANES for row in ROWS[a] if "risk" not in row
    ]
    changes = None
    if compare:
        changes = tuple(
            (NAME[a], ROWS[a][i]["uid"], ROWS[a][i]["name"], text)
            for _name, a, _n in SWIMLANES
            for i, text in CHANGES[a]
        )
    counts = {NAME[a]: tuple(COUNTS[a].split(" \u00b7 ")) for a in COUNTS} if compare else {}
    return DeckExpect(PAGE, TITLE, tuple(rows), (RISK,), LINKS if links else (), changes, counts)


# ── a deck of it, laid out by hand from the contract's arithmetic ─────────────────────────────


def next_fit(label: float) -> list[list[tuple[str, int, int]]]:
    """The list as slides at ``label``, by the contract's D3: swimlanes in the list's order,
    next-fit; a swimlane that fits an empty slide but not the room left starts the next slide;
    one taller than a slide is split by rows, starting in the room left. A band is its rows at
    1.5 x the label, 5 pt of pads, 2 pt from the band above."""
    least, zone = 1.5 * label, LANES_Y1 - LANES_Y0
    slides: list[list[tuple[str, int, int]]] = []
    here: list[tuple[str, int, int]] = []
    room = zone
    for _name, letter, _n in SWIMLANES:
        total, done = len(ROWS[letter]), 0
        while done < total:
            lead = 2 * PAD + (GAP if here else 0.0)
            fit = int((room - lead + 1e-9) // least)
            left = total - done
            whole_on_empty = done == 0 and left * least + 2 * PAD <= zone + 1e-9
            take = left if fit >= left else 0 if whole_on_empty or fit < 1 else fit
            if take == 0:
                slides.append(here)
                here, room = [], zone
                continue
            here.append((letter, done, take))
            room -= lead + take * least
            done += take
    slides.append(here)
    return slides


def _legend(entries: list[tuple[str, str, int]]) -> list[dict[str, Any]]:
    """Legend entries on one row from x 108: a 10-pt symbol, the text 13 pt in, 9 pt spare."""
    out, x = [], 108.0
    for kind, label, color in entries:
        w = 13.0 + om.text_width(label, 7.0, om.SANS_400) + 9.0
        out.append({"kind": kind, "label": label, "x": x, "y": RULE + 9.0, "w": w, "color": color})
        x += w
    return out


def _marks(k: int, n: int, *, first: bool, last: bool, log: bool = False) -> list[dict[str, Any]]:
    """A slide's marks, end-anchored at the content's right edge in the header zone."""
    if n == 1:
        return []
    said = [("slide", f"slide {k} of {n}", 24.0)]
    if not log and not last:
        said.append(("continues", f"Continues on slide {k + 1}", 35.0))
    if not log and not first:
        said.append(("continued-from", f"Continued from slide {k - 1}", 35.0 if last else 43.4))
    return [
        {"kind": kind, "lines": [text], "x": RIGHT, "y": y, "size": 7.0, "anchor": "end"}
        for kind, text, y in said
    ]


def _box(a: str, start: int, count: int, split: bool, lists: int, log_at: int) -> dict[str, Any]:
    """What one band's CHANGE SUMMARY box shows of its swimlane's change log."""
    mine = [(i, text) for i, text in CHANGES[a] if start <= i < start + count]
    show = SHOWN.get((a, start), len(mine))
    worst = CHANGES[a][0]
    days = worst[1].split(" (")[0].removeprefix("finish ")
    head = [COUNTS[a], f"worst slip: {ROWS[a][worst[0]]['name']}", f"({days})"]
    if split and start == 0:
        head.insert(0, f"all {len(ROWS[a])} items, slides 1\u2013{lists}:")
    elif split:
        head = ["(counts on slide 1)"]
    entries, lines = [], list(head)
    for i, text in mine[:show]:
        row = ROWS[a][i]
        entries.append({"uid": row["uid"], "name": row["name"], "n": 1})
        lines.append(f"{row['name']}: {text.split(' (')[0]}")
    more = len(mine) - show
    if more:
        lines.append(f"+{more} more on slide {log_at}")
    return {
        "lines": lines,
        "pt": 7.0,
        "head": len(head),
        "counts": start == 0,
        "entries": entries,
        "more": more,
        "more_slide": log_at if more else 0,
        "more_slide_to": log_at if more else 0,
    }


def _item(
    row: dict[str, Any], pos: int, at: int, y: float, x0: float, span: float, ms: float
) -> dict[str, Any]:
    """One row's item as the browser receives it: a bar and its label to the right — or the
    risk's triangle. ``at`` is the row's place in its swimlane (it staggers the bars)."""
    item: dict[str, Any] = {
        "name": row["name"],
        "lane": pos,
        "row": 0,
        "milestone": False,
        "x0": None,
        "x1": None,
        "ghost_milestone": None,
        "ghost_x0": None,
        "ghost_x1": None,
        "arrow_x0": None,
        "arrow_x1": None,
        "arrow_y": 0.0,
        "y": y,
        "label": "",
        "delta": "",
        "badge": "",
        "label_x": 0.0,
        "label_anchor": "start",
        "label_w": 400.0,
        "badge_x": 0.0,
        "badge_w": 0.0,
        "inside": False,
        "done": False,
        "done_x": None,
        "done_r": 4.0,
        "ms": 0.0,
        "ghost_ms": 0.0,
        "kind": "item",
        "prob": "",
        "impact": "",
        "lines": [],
        "label_y": None,
        "key": row["key"],
        "uid": row["uid"],
    }
    if row.get("risk"):
        x = x0 + 0.5 * span
        item.update(kind="risk", prob="high", milestone=True, x0=x, x1=x, ms=ms)
        item.update(label=f"{row['name']} (8/1/27)", label_x=x + ms / 2 + 3.0)
    else:
        left = x0 + (0.05 + 0.05 * (at % 5)) * span
        item.update(x0=left, x1=left + 0.1 * span, label_x=left + 0.1 * span + 4.0)
        item.update(label=f"{row['name']} (6/1/27 \u2013 6/27/27)")
    return item


def _list_slide(
    k: int,
    n: int,
    bands: list[tuple[str, int, int]],
    *,
    label: float,
    column: float,
    compare: bool,
    lists: int,
    fill: bool = True,
) -> dict[str, Any]:
    """One list slide. The rows FILL the lanes zone (``fill``; off: they keep the least pitch,
    wherever that takes them)."""
    x0 = column + 4.0
    x1 = RIGHT - 123.0 if compare else RIGHT
    span = x1 - x0
    rows = sum(count for _a, _start, count in bands)
    zone = LANES_Y1 - LANES_Y0 - 2 * PAD * len(bands) - GAP * (len(bands) - 1)
    row_h = zone / rows if fill else 1.5 * label
    glyph = min(row_h, 40.0)
    bar_h, ms = 0.68 * glyph, 0.62 * glyph
    lanes, items, summaries = [], [], []
    y = LANES_Y0
    for pos, (a, start, count) in enumerate(bands):
        split = count < len(ROWS[a])
        part = sum(1 for s in PLAN_OF[id(bands)] if s[0] == a and s[1] < start) if split else 0
        name, tall = NAME[a], count * row_h + 2 * PAD
        lines = name.split() if len(name) > 12 else [name]
        lanes.append(
            {
                "name": name,
                "lines": [*lines, decks.PART_MARK] if part else lines,
                "name_pt": 9.0,
                "index": INDEX[a],
                "y0": y,
                "y1": y + tall,
                "rows": count,
                "color": INDEX[a],
                "merged_from": [],
                "mark": decks.PART_MARK if part else "",
                "part": part,
                "more": start + count < len(ROWS[a]),
            }
        )
        for r in range(count):
            cy = y + PAD + (r + 0.5) * row_h
            items.append(_item(ROWS[a][start + r], pos, start + r, cy, x0, span, ms))
        if compare:
            box = _box(a, start, count, split, lists, lists + 1)
            summaries.append(
                {"lane": pos, "x0": x1 + 5.0, "x1": RIGHT, "y0": y, "y1": y + tall} | box
            )
        y += tall + GAP
    today = x0 + 0.9 * span
    legend = [
        ("activity", "Activity (start \u2013 finish)", -1),
        ("today", "Data date (11/30/26)", -1),
    ]
    if any(item["kind"] == "risk" for item in items):
        legend.append(("risk-high", "Risk \u00b7 high probability", -1))
    legend += [("lane", NAME[a], INDEX[a]) for a, _start, _count in bands]
    slide: dict[str, Any] = {
        "kind": "list",
        "page_size": PAGE,
        "slide": k,
        "slides": n,
        "w": W,
        "h": H,
        "title": TITLE,
        "subtitle": SUBTITLE,
        "title_y": 24.0,
        "title_pt": 15.0,
        "sub_y": 35.0,
        "sub_pt": 7.0,
        "x0": x0,
        "x1": x1,
        "year_y0": 48.0,
        "year_y1": 60.0,
        "mon_y1": 72.0,
        "lanes_y0": LANES_Y0,
        "lanes_y1": LANES_Y1 if fill else y - GAP,
        "lane_col_x0": 14.0,
        "lane_col_x1": column,
        "t0": "2027-01-01",
        "t1": "2028-01-01",
        "row_h": row_h,
        "bar_h": bar_h,
        "ms": ms,
        "label_pt": label,
        "month_pt": 7.0,
        "year_pt": 7.0,
        "caption_pt": 7.0,
        "lanes": lanes,
        "items": items,
        "months": [
            {"x": x0 + i * span / 12, "label": m, "label_x": x0 + (i + 0.5) * span / 12}
            for i, m in enumerate(MONTHS)
        ],
        "years": [{"x0": x0, "x1": x1, "label": "2027", "shade": 0, "label_x": (x0 + x1) / 2}],
        "today_iso": "2027-11-25",
        "today_x": today,
        "today_label": "DATA DATE 11/25/27",
        "today_label_x": today - 3.0,
        "today_label_y": LANES_Y1 + 6.3,
        "today_label_anchor": "end",
        "today_note": "",
        "today_gaps": [],
        "legend": _legend(legend),
        "legend_y0": RULE,
        "legend_pt": 7.0,
        "notes": [],
        "links": [],
        "link_notes": [],
        "link_key": [],
        "deck_marks": [],
    }
    if compare:
        slide.update(summary_x0=x1 + 5.0, summary_x1=RIGHT, summaries=summaries)
        slide.update(arrow_head=1.8, sum_head_pt=7.0)
    return slide


#: The plan a band list belongs to (by identity) — so a band knows which part of its swimlane
#: it is without the builder being told.
PLAN_OF: dict[int, list[tuple[str, int, int]]] = {}


def _spot(deck: dict[str, Any], key: str) -> tuple[int, dict[str, Any], dict[str, Any]]:
    """Where the item ``key`` is drawn: ``(slide number, slide, item)``."""
    for slide in deck["slides"]:
        for item in slide.get("items", ()):
            if item["key"] == key:
                return slide["slide"], slide, item
    raise KeyError(key)


def _chip(slide: dict[str, Any], name: str) -> dict[str, Any]:
    """The legend chip of the swimlane ``name`` on ``slide``."""
    chip: dict[str, Any] = next(
        e for e in slide["legend"] if e["kind"] == "lane" and e["label"] == name
    )
    return chip


def _relegend(slide: dict[str, Any], *, drop: str = "", add: tuple[str, str] | None = None) -> None:
    """``slide``'s legend placed again without its entry of kind ``drop`` and / or with the
    entry ``add`` (kind, label) before its chips — what a slide's legend is when the slide
    stops, or starts, drawing a kind of thing (ruling 11)."""
    said = [(e["kind"], e["label"], e["color"]) for e in slide["legend"] if e["kind"] != drop]
    if add is not None:
        at = next((i for i, (kind, _l, _c) in enumerate(said) if kind == "lane"), len(said))
        said.insert(at, (*add, -1))
    slide["legend"] = _legend(said)


LINK_ENTRY = ("link", "Logic link (finish-to-start)")


def _draw_links(deck: dict[str, Any]) -> None:
    """Route the operator's links ONCE for the deck: whole where both ends share a slide,
    else a numbered OUT stub and IN stub, each with its key line in the legend zone."""
    for number, (pred, succ, kind) in enumerate(LINKS, start=1):
        try:
            (pk, pslide, p), (sk, sslide, s) = _spot(deck, pred), _spot(deck, succ)
        except KeyError:
            continue  # an end is not in the list: the deck's note says so
        base = {"pred": pred, "succ": succ, "pred_name": p["name"], "succ_name": s["name"]}
        base |= {"tag_anchor": "start", "tag_pt": 7.0}
        if pk == sk:
            mid = p["x1"] + 4.0
            shaft = [[p["x1"], p["y"]], [mid, p["y"]], [mid, s["y"]], [s["x0"] - 4.2, s["y"]]]
            head = [[s["x0"], s["y"]], [s["x0"] - 4.2, s["y"] - 2.1], [s["x0"] - 4.2, s["y"] + 2.1]]
            whole = {
                "kind": kind,
                "shaft": shaft,
                "head": head,
                "tag": "",
                "tag_x": 0.0,
                "tag_y": 0.0,
            }
            pslide["links"].append(base | whole)
            continue
        out_x = p["x1"]
        stub = {"kind": "stub-out", "shaft": [[out_x, p["y"]], [out_x + 8.0, p["y"]]]}
        stub["head"] = [
            [out_x + 12.2, p["y"]],
            [out_x + 8.0, p["y"] - 2.1],
            [out_x + 8.0, p["y"] + 2.1],
        ]
        stub |= {"tag": str(number), "tag_x": out_x + 14.0, "tag_y": p["y"] - 4.0}
        pslide["links"].append(base | stub)
        in_x = s["x0"]
        stub = {"kind": "stub-in", "shaft": [[in_x - 12.2, s["y"]], [in_x - 4.2, s["y"]]]}
        stub["head"] = [[in_x, s["y"]], [in_x - 4.2, s["y"] - 2.1], [in_x - 4.2, s["y"] + 2.1]]
        stub |= {"tag": str(number), "tag_x": in_x - 20.0, "tag_y": s["y"] - 4.0}
        sslide["links"].append(base | stub)
        own = [f"{pslide['lanes'][p['lane']]['name']} \u00b7 {p['name']}"]
        own.append(f"{sslide['lanes'][s['lane']]['name']} \u00b7 {s['name']}")
        for slide, mine, theirs, word, there in (
            (pslide, own[0], own[1], "to", sk),
            (sslide, own[1], own[0], "from", pk),
        ):
            text = f"{number}  {mine} {word} slide {there}: {theirs} ({kind})"
            x = 108.0 + 412.0 * len(slide["link_key"])  # a second key line stands beside the first
            key = {"number": number, "lines": [text], "x": x, "y": RULE + 17.0, "size": 7.0}
            slide["link_key"].append(key)


def _log_slide(k: int, n: int, deck: dict[str, Any]) -> dict[str, Any]:
    """The "Change log (continued)" slide: two blocks of UNIQUE ID / ITEM / CHANGE, a group row
    per swimlane, then every entry that fit no box — at 7 pt, lines 1.25 em apart."""
    size, pitch, block_w = 7.0, 1.25, (RIGHT - 14.0 - 16.0) / 2
    columns = []
    for block in (0, 1):
        bx = 14.0 + block * (block_w + 16.0)
        columns += [
            {"block": block, "key": "uid", "label": "UNIQUE ID", "x0": bx, "x1": bx + 44.0},
            {"block": block, "key": "item", "label": "ITEM", "x0": bx + 50.0, "x1": bx + 185.0},
            {
                "block": block,
                "key": "change",
                "label": "CHANGE",
                "x0": bx + 191.0,
                "x1": bx + block_w,
            },
        ]
    rows: list[dict[str, Any]] = []
    y = 71.0
    for _name, a, _count in SWIMLANES:
        on = [s["slide"] for s in deck["slides"] for b in s["lanes"] if b["name"] == NAME[a]]
        rest = [
            (i, text)
            for start in sorted({s for letter, s, _c in _all_bands(deck) if letter == a})
            for j, (i, text) in enumerate(_part_entries(a, start, deck))
            if j >= SHOWN.get((a, start), 10**6)
        ]
        if not rest:
            continue
        where = f"(slide {on[0]})" if len(on) == 1 else f"(slides {on[0]}\u2013{on[-1]})"
        head = {"kind": "group", "block": 0, "y": y, "swimlane": NAME[a], "color": INDEX[a]}
        head |= {"lines": [NAME[a], f"{len(rest)} more than its box holds {where}"]}
        rows.append(head | {"continued": False, "more": len(rest), "counts": False})
        y += 2 * pitch * size
        for i, text in rest:
            row = ROWS[a][i]
            entry = {"kind": "entry", "block": 0, "y": y, "swimlane": NAME[a], "color": INDEX[a]}
            rows.append(entry | {"cells": [[row["uid"]], [row["name"]], [text]]})
            y += pitch * size
    return {
        "kind": "log",
        "page_size": PAGE,
        "slide": k,
        "slides": n,
        "w": W,
        "h": H,
        "title": "Change log (continued)",
        "title_lines": ["Change log (continued)"],
        "title_y": 24.0,
        "title_pt": 15.0,
        "subtitle": f"Every change that fit no CHANGE SUMMARY box \u00b7 {TITLE}",
        "subtitle_lines": [],
        "sub_y": 35.0,
        "sub_pt": 7.0,
        "x0": 14.0,
        "x1": RIGHT,
        "size": size,
        "pitch": pitch,
        "head_y": 58.0,
        "columns": columns,
        "rows": rows,
        "deck_marks": _marks(k, n, first=False, last=True, log=True),
    }


def _all_bands(deck: dict[str, Any]) -> list[tuple[str, int, int]]:
    return [band for slide in deck["_plan"] for band in slide]


def _part_entries(a: str, start: int, deck: dict[str, Any]) -> list[tuple[int, str]]:
    count = next(c for letter, s, c in _all_bands(deck) if letter == a and s == start)
    return [(i, text) for i, text in CHANGES[a] if start <= i < start + count]


def build(
    plan: list[list[tuple[str, int, int]]] | None = None,
    *,
    label: float = LABEL,
    column: float = 108.0,
    compare: bool = True,
    links: bool = True,
    fill: bool = True,
) -> dict[str, Any]:
    """The list as a deck, as ``deck_json`` will hand it over: plain dicts, nothing shared."""
    plan = [list(bands) for bands in (PLAN if plan is None else plan)]
    flat = [band for bands in plan for band in bands]
    for bands in plan:
        PLAN_OF[id(bands)] = flat
    log = compare and any(
        len(_part(a, start, count)) > SHOWN.get((a, start), 10**6) for a, start, count in flat
    )
    n = len(plan) + (1 if log else 0)
    deck: dict[str, Any] = {
        "page_size": PAGE,
        "label_pt": label,
        "lane_col_x1": column,
        "links": [],
        "link_notes": [NOTE] if links else [],
        "notes": [],
        "other_page": ["11x17", 1] if n > 1 and PAGE == "16x9" else None,
        "_plan": plan,
        "slides": [],
    }
    for k, bands in enumerate(plan, start=1):
        slide = _list_slide(
            k, n, bands, label=label, column=column, compare=compare, lists=len(plan), fill=fill
        )
        slide["deck_marks"] = _marks(k, n, first=k == 1, last=k == len(plan))
        deck["slides"].append(slide)
    if links:
        _draw_links(deck)
        for slide in deck["slides"]:
            if slide["links"]:  # ruling 11: a slide that draws a link says so in its legend
                _relegend(slide, add=LINK_ENTRY)
    if log:
        deck["slides"].append(_log_slide(n, n, deck))
    del deck["_plan"]
    return copy.deepcopy(deck)


def _part(a: str, start: int, count: int) -> list[tuple[int, str]]:
    return [(i, text) for i, text in CHANGES[a] if start <= i < start + count]


def clean() -> dict[str, Any]:
    """THE clean deck: a Compare list on two slides and a change-log slide."""
    return build()


def timeline(label: float = LABEL, column: float = 108.0, **kw: Any) -> dict[str, Any]:
    """The same list as a TIMELINE deck (no CHANGE SUMMARY, no change log), with no links —
    what the small planner of this module draws at any label size and name column."""
    kw.setdefault("plan", next_fit(label))
    return build(label=label, column=column, compare=False, links=False, **kw)


def found(deck: dict[str, Any], ask: DeckExpect | None = None) -> list[DeckFault]:
    return decks.judge(deck, expect() if ask is None else ask)


def kinds(deck: dict[str, Any], ask: DeckExpect | None = None) -> set[str]:
    return decks.kinds(found(deck, ask))


TIMELINE_ASK = expect(compare=False, links=False)


# ── the clean deck is clean, and not by being empty ───────────────────────────────────────────


def test_the_hand_built_deck_is_clean_so_every_break_below_is_the_break() -> None:
    deck = clean()
    assert found(deck) == []
    assert [s["kind"] for s in deck["slides"]] == ["list", "list", "log"]
    first, second, log = deck["slides"]
    # a split swimlane: its first part ends slide 1, its second begins slide 2, marked
    assert [(b["name"], b["part"], b["more"], b["mark"]) for b in first["lanes"]] == [
        ("Flight Manifests", 0, False, ""),
        ("Crew Life", 0, True, ""),
    ]
    assert [(b["name"], b["part"], b["more"], b["mark"]) for b in second["lanes"]] == [
        ("Crew Life", 1, False, "(continued)"),
        ("Dallas", 0, False, ""),
    ]
    assert second["lanes"][0]["lines"] == ["Crew Life", "(continued)"]
    # 63 rows and a risk, each once; a link that crosses (two stubs, two key lines), a link
    # drawn whole, a link that is not shown and has its note
    assert (len(first["items"]), len(second["items"])) == (32, 32)
    assert sum(1 for item in second["items"] if item["kind"] == "risk") == 1
    assert [ln["kind"] for ln in first["links"]] == ["stub-out"]
    assert [ln["kind"] for ln in second["links"]] == ["stub-in", "FS"]
    assert first["link_key"][0]["lines"] == [
        "1  Flight Manifests \u00b7 Task A2 to slide 2: Dallas \u00b7 Task C3 (FS)"
    ]
    assert second["link_key"][0]["lines"] == [
        "1  Dallas \u00b7 Task C3 from slide 1: Flight Manifests \u00b7 Task A2 (FS)"
    ]
    assert deck["link_notes"] == [NOTE]
    # the change log: 8 entries — 5 on four boxes, 3 on the change-log slide under one group
    boxes = [box for slide in (first, second) for box in slide["summaries"]]
    assert [len(box["entries"]) for box in boxes] == [1, 2, 1, 1]
    assert [(box["more"], box["more_slide"]) for box in boxes] == [(0, 0), (2, 3), (1, 3), (0, 0)]
    assert [box["counts"] for box in boxes] == [True, True, False, True]
    assert [row["kind"] for row in log["rows"]] == ["group", "entry", "entry", "entry"]
    assert log["rows"][0]["lines"] == ["Crew Life", "3 more than its box holds (slides 1\u20132)"]
    assert first["summaries"][1]["lines"][-1] == "+2 more on slide 3"
    # every slide says which it is; the list slides say where they continue
    said = [[mark["lines"][0] for mark in slide["deck_marks"]] for slide in deck["slides"]]
    assert said == [
        ["slide 1 of 3", "Continues on slide 2"],
        ["slide 2 of 3", "Continued from slide 1"],
        ["slide 3 of 3"],
    ]
    # and the same list as a Timeline deck (no change log) is clean too
    line = timeline()
    assert found(line, TIMELINE_ASK) == [] and [s["kind"] for s in line["slides"]] == ["list"] * 2


def test_the_clean_deck_is_full_at_its_label_and_nothing_on_it_is_under_the_floor() -> None:
    """What makes it a deck a planner could have drawn: at 8.5 pt a row is 12.75 pt, and each
    slide's 32 rows and two bands take 420 of the 420.5 pt its lanes zone holds."""
    deck = clean()
    for slide in deck["slides"][:2]:
        tall = sum(b["y1"] - b["y0"] for b in slide["lanes"]) + GAP
        assert tall == pytest.approx(LANES_Y1 - LANES_Y0)
        assert slide["row_h"] == pytest.approx((420.5 - 12.0) / 32)
        assert 32 * 12.75 + 2 * 5.0 + GAP == 420.0
        sizes = {t.pt for t in oracle.text_boxes(slide)}
        assert min(sizes) == 7.0 and slide["label_pt"] == 8.5
    assert next_fit(8.5) == PLAN
    # the oracle asks every slide for the 2.3 rules by name — the page oracle alone does not
    assert decks.SLIDE_RULES == (
        "legend_chip_missing",
        "year_label_missing",
        "text_under_floor",
        "change_not_shown",
        "word_broken_needlessly",
        "legend_not_what_is_drawn",  # ruling 11 (2026-12-02, S0-fix)
    )
    assert set(decks.SLIDE_RULES) | {"marking_missing"} == set(oracle.OPT_IN_KINDS)
    assert not set(oracle.OPT_IN_KINDS) & set(oracle.FAULT_KINDS)


def test_the_oracle_reads_a_deck_of_objects_and_its_json_alike() -> None:
    """``deck_json`` is plain dicts; the layout's own ``Deck`` is dataclasses. Same verdict."""

    def as_objects(value: Any) -> Any:
        if isinstance(value, dict):
            cls = dataclasses.make_dataclass("Obj", list(value), frozen=True)
            return cls(**{name: as_objects(v) for name, v in value.items()})
        if isinstance(value, list):
            return [as_objects(v) for v in value]
        return value

    deck = clean()
    assert decks.judge(as_objects(deck), expect()) == []
    broken = clean()
    del broken["slides"][1]["items"][5]
    assert decks.judge(as_objects(broken), expect()) == found(broken) != []


# ── the contract's four named teeth ───────────────────────────────────────────────────────────


def test_mutation_a_row_dropped_is_named() -> None:
    deck = clean()
    gone = deck["slides"][1]["items"].pop(-2)
    assert gone["name"] == "Task C11"
    (fault,) = found(deck)
    assert (fault.kind, fault.slide) == ("row_missing", 0)
    assert "the row 'Task C11' of 'Dallas' is asked for 1 time(s) and drawn 0" in fault.detail
    # the RISK is a row of the deck too (the 2.2 oracle saw none of them go)
    deck = clean()
    assert deck["slides"][1]["items"].pop()["kind"] == "risk"
    _relegend(deck["slides"][1], drop="risk-high")  # its legend entry goes with it (ruling 11)
    (fault,) = found(deck)
    assert fault.kind == "row_missing" and "the risk 'Vendor late' of 'Dallas'" in fault.detail


def _again(deck: dict[str, Any], key: str, onto: int, row: int) -> dict[str, Any]:
    """A second drawing of the item ``key`` on slide ``onto``, in the free right half of a row
    — in that row's own band (a row's identity is its swimlane and its name)."""
    _k, _slide, item = _spot(deck, key)
    target = deck["slides"][onto - 1]
    twin = copy.deepcopy(item)
    host = target["items"][row]
    span = target["x1"] - target["x0"]
    left = target["x0"] + 0.62 * span
    twin.update(lane=host["lane"], y=host["y"], x0=left, x1=left + 0.1 * span)
    twin.update(label_x=left + 0.1 * span + 4.0)
    target["items"].append(twin)
    return twin


def test_mutation_a_row_drawn_twice_is_named() -> None:
    deck = clean()
    _again(deck, "k-B5", onto=2, row=3)  # "Task B5" of slide 1, drawn again on slide 2
    (fault,) = found(deck)
    assert (fault.kind, fault.slide) == ("row_twice", 2)
    assert "'Task B5' of 'Crew Life' is drawn 2 time(s), on slides [1, 2]" in fault.detail
    # twice on ONE slide is twice
    deck = clean()
    _again(deck, "k-B5", onto=1, row=14)
    assert kinds(deck) == {"row_twice"}
    # and a row the list does not have is not the list's
    deck = clean()
    twin = _again(deck, "k-B5", onto=2, row=3)
    twin.update(name="Task Z9", label="Task Z9 (6/1/27 \u2013 6/27/27)", key="k-Z9")
    assert kinds(deck) == {"row_unknown"}


def test_mutation_a_planner_that_says_all_fits_is_named() -> None:
    """The attack's M2: the planner told that everything fits ONE slide. Two ways to draw that
    lie, both named — the rows at their least pitch, running off the slide; and the rows
    squeezed onto it, closer than 1.5 x the label."""
    everything = [[("A", 0, 12), ("B", 0, 40), ("C", 0, 12)]]
    off = timeline(plan=everything, fill=False)
    assert off["slides"][0]["lanes"][-1]["y1"] > 890.0 and len(off["slides"]) == 1
    assert {"band_below_legend", "shape_off_slide", "off_slide"} <= kinds(off, TIMELINE_ASK)
    assert "rows_too_close" not in kinds(off, TIMELINE_ASK)
    squeezed = timeline(plan=everything)
    assert squeezed["slides"][0]["row_h"] == pytest.approx((420.5 - 19.0) / 64)
    seen = found(squeezed, TIMELINE_ASK)
    (close,) = [f for f in seen if f.kind == "rows_too_close" and f.where == "row_h"]
    assert "at 8.5 pt the rows are at least 12.75 apart" in close.detail
    assert "text_on_text" in decks.kinds(seen)  # 8.5-pt labels 6.3 pt apart lie on each other
    # every row is on that one slide, once: only the geometry can tell
    assert not {"row_missing", "row_twice"} & decks.kinds(seen)


def test_mutation_a_floor_of_six_is_named() -> None:
    """The list planned with the floor at 6.0 pt (a row is then 9 pt, and the 40-row swimlane
    fits a slide whole): nothing overlaps, nothing is missing, no slide has room for the next
    swimlane — and the floor names every label, by its role."""
    assert next_fit(6.0) == [[("A", 0, 12)], [("B", 0, 40)], [("C", 0, 12)]]
    deck = build(next_fit(6.0), label=6.0)
    seen = found(deck)
    assert decks.kinds(seen) == {"text_under_floor"}
    assert {f.where for f in seen} == {"label"} and len(seen) == 64
    assert "is set at 6 pt, under the 7-pt floor" in seen[0].detail
    assert kinds(build(next_fit(7.0), label=7.0)) == set()  # AT the floor is not under it


# ── every deck rule has a twin that is red by its name ────────────────────────────────────────

Twin = Callable[[], tuple[dict[str, Any], DeckExpect]]
RED_DECK: dict[str, list[tuple[str, Twin, set[str]]]] = {}


def red(*expected: str, also: tuple[str, ...] = ()) -> Callable[[Twin], Twin]:
    """Register a twin: a deck broken ONE way. ``expected`` are the kinds it must be named
    by — exactly those, plus any of ``also`` (a break two rules see)."""

    def register(twin: Twin) -> Twin:
        for kind in expected:
            RED_DECK.setdefault(kind, []).append((twin.__name__, twin, {*expected, *also}))
        return twin

    return register


def _both(deck: dict[str, Any]) -> tuple[dict[str, Any], DeckExpect]:
    return deck, expect()


@red("field_missing")
def a_deck_that_does_not_state_its_notes() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    del deck["notes"]
    return _both(deck)


@red("field_missing", also=("label_size_differs",))
def a_deck_that_does_not_state_its_label_size() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # ... and no slide's label is then the deck's ONE size
    del deck["label_pt"]
    return _both(deck)


@red("field_missing", also=("stub_key_wrong",))
def a_slide_that_does_not_state_its_key_lines() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # ... and its stub then has no key line
    del deck["slides"][0]["link_key"]
    return _both(deck)


@red("field_missing")
def a_deck_with_no_slide() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # never empty: a list always has a slide - and nothing else is judged
    deck["slides"] = []
    return _both(deck)


@red("field_missing", also=("change_missing", "pointer_wrong"))
def a_slide_of_a_kind_the_contract_does_not_name() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # ... and what the change-log slide listed is then on no slide the oracle reads
    deck["slides"][2]["kind"] = "appendix"
    return _both(deck)


@red("field_missing")
def a_band_that_does_not_say_which_part_it_is() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    del deck["slides"][1]["lanes"][0]["part"]
    return _both(deck)


@red(
    "slide_order",
    also=(
        "slide_tag_wrong",
        "continuation_note_wrong",
        "parts_broken",
        "pointer_wrong",
        "stub_key_wrong",
    ),
)
def a_list_slide_after_the_change_log() -> tuple[dict[str, Any], DeckExpect]:
    # (and everything that names a slide by its number is then wrong with it)
    deck = clean()
    deck["slides"][1], deck["slides"][2] = deck["slides"][2], deck["slides"][1]
    return _both(deck)


@red("slide_order")
def a_timeline_deck_with_a_change_log_slide() -> tuple[dict[str, Any], DeckExpect]:
    deck, log = timeline(), clean()["slides"][2]
    for slide in deck["slides"]:
        slide["slides"] = 3
        for mark in slide["deck_marks"]:
            mark["lines"] = [line.replace("of 2", "of 3") for line in mark["lines"]]
    log["rows"] = []
    deck["slides"].append(log)
    return deck, TIMELINE_ASK


@red("row_missing", "row_unknown")
def a_row_renamed_on_its_slide() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][0]["items"][0].update(name="Task Z9", label="Task Z9 (6/1/27 \u2013 6/27/27)")
    return _both(deck)


@red("row_twice")
def a_row_on_two_slides() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    _again(deck, "k-B7", onto=2, row=9)
    return _both(deck)


@red("time_scale_differs")
def a_second_slide_on_another_time_scale() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][1]["t0"] = "2027-02-01"
    return _both(deck)


@red("time_scale_differs")
def a_second_slide_whose_year_label_moved() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][1]["years"][0]["label_x"] -= 40.0
    return _both(deck)


@red("name_column_differs")
def a_second_slide_with_another_name_column() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][1]["lane_col_x1"] = 125.0
    return _both(deck)


@red("label_size_differs")
def a_second_slide_at_another_label_size() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][1]["label_pt"] = 8.0
    return _both(deck)


@red("label_size_differs")
def an_item_with_a_label_size_of_its_own() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][0]["items"][3]["label_pt"] = 8.0
    return _both(deck)


@red("title_size_differs")
def a_change_log_slide_with_a_smaller_title() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][2]["title_pt"] = 13.0
    return _both(deck)


@red("subtitle_size_differs")
def a_change_log_slide_with_a_larger_subtitle() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][2]["sub_pt"] = 7.5
    return _both(deck)


@red("page_size_differs")
def a_slide_that_names_another_page() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][1]["page_size"] = "11x17"
    return _both(deck)


@red("page_size_differs", also=("page_not_asked",))
def a_deck_on_a_page_that_was_not_asked_for() -> tuple[dict[str, Any], DeckExpect]:
    return clean(), dataclasses.replace(expect(), page="11x17")


@red("lane_identity")
def a_swimlane_that_changes_colour_on_its_second_slide() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][1]["lanes"][0]["color"] = 5
    _chip(deck["slides"][1], "Crew Life")["color"] = 5  # its chip follows it: not the fault
    return _both(deck)


@red("lane_identity", also=("parts_broken",))
def a_swimlane_numbered_per_slide() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # what re-entering the layout per slide does: slide 2 counts from 0 again
    for band in deck["slides"][1]["lanes"]:
        band["index"] -= 1
    return _both(deck)


@red("chip_colour")
def a_chip_in_another_colour_than_its_band() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    chip = _chip(deck["slides"][0], "Crew Life")
    assert chip["color"] == 1
    chip["color"] = 7
    return _both(deck)


@red("slide_tag_wrong")
def a_slide_tag_that_counts_only_the_list_slides() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][1]["deck_marks"][0]["lines"] = ["slide 2 of 2"]
    return _both(deck)


@red("slide_tag_wrong")
def a_slide_with_no_slide_tag() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    del deck["slides"][2]["deck_marks"][0]
    return _both(deck)


@red("continuation_note_wrong")
def a_first_slide_that_does_not_say_it_continues() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    del deck["slides"][0]["deck_marks"][1]
    return _both(deck)


@red("continuation_note_wrong")
def a_last_list_slide_that_says_it_continues() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # the change-log slide is not a continuation of the list
    note = {"kind": "continues", "lines": ["Continues on slide 3"], "x": RIGHT, "y": 43.4}
    deck["slides"][1]["deck_marks"].append(note | {"size": 7.0, "anchor": "end"})
    return _both(deck)


@red("continuation_note_wrong")
def a_note_that_names_the_wrong_slide() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][1]["deck_marks"][1]["lines"] = ["Continued from slide 2"]
    return _both(deck)


@red("part_mark_wrong")
def a_later_part_without_its_mark() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][1]["lanes"][0].update(mark="", lines=["Crew Life"])
    return _both(deck)


@red("part_mark_wrong")
def a_first_part_marked_continued() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][0]["lanes"][1].update(mark="(continued)", lines=["Crew Life", "(continued)"])
    return _both(deck)


@red("parts_broken")
def a_first_part_that_does_not_say_more_follows() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][0]["lanes"][1]["more"] = False
    return _both(deck)


@red("parts_broken")
def a_part_out_of_order() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][1]["lanes"][0]["part"] = 2
    return _both(deck)


@red("link_not_shown")
def a_link_that_is_neither_shown_nor_explained() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["link_notes"] = []
    return _both(deck)


@red("link_not_shown")
def a_crossing_link_that_is_dropped() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # what per-slide routing does to a link whose ends are on two slides
    for slide in deck["slides"][:2]:
        slide["links"] = [ln for ln in slide["links"] if not ln["kind"].startswith("stub")]
        slide["link_key"] = []
        if not slide["links"]:
            _relegend(slide, drop="link")  # no link left on it: no "Logic link" entry either
    return _both(deck)


@red("link_shown_twice")
def a_link_drawn_whole_on_two_slides() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][0]["links"].append(copy.deepcopy(deck["slides"][1]["links"][1]))
    return _both(deck)


@red("link_half_shown")
def a_link_with_an_out_stub_and_no_in_stub() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    del deck["slides"][1]["links"][0]
    deck["slides"][1]["link_key"] = []
    return _both(deck)


@red("stub_misplaced")
def a_stub_that_does_not_leave_its_item() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    stub = deck["slides"][0]["links"][0]
    stub["shaft"] = [[x, y + 30.0] for x, y in stub["shaft"]]
    return _both(deck)


@red("stub_misplaced", also=("stub_key_wrong",))
def an_in_stub_on_the_slide_its_item_is_not_on() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][0]["links"].append(deck["slides"][1]["links"].pop(0))
    deck["slides"][0]["link_key"].append(deck["slides"][1]["link_key"].pop(0))
    deck["slides"][0]["link_key"][1]["y"] = RULE + 17.0
    deck["slides"][0]["link_key"][1]["x"] = 500.0
    return _both(deck)


@red("stub_key_wrong")
def a_key_line_that_names_the_wrong_slide() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    key = deck["slides"][0]["link_key"][0]
    key["lines"] = [key["lines"][0].replace("to slide 2", "to slide 3")]
    return _both(deck)


@red("stub_key_wrong")
def a_stub_with_no_key_line() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][1]["link_key"] = []
    return _both(deck)


@red("stub_key_wrong")
def a_key_line_with_a_name_cut() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    key = deck["slides"][0]["link_key"][0]
    key["lines"] = [key["lines"][0].replace("Flight Manifests", "Flight Man.")]
    return _both(deck)


@red("stub_key_wrong", also=("link_half_shown",))
def a_stub_with_a_number_no_link_has() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # ... and link 1 is then left with its IN stub alone
    deck["slides"][0]["links"][0]["tag"] = "9"
    return _both(deck)


def _renumber(deck: dict[str, Any], on: int, number: int) -> None:
    """The first stub of slide ``on`` and its key line, both under ``number`` — they agree with
    each other, so only the operator's own list can tell that the number is wrong."""
    deck["slides"][on - 1]["links"][0]["tag"] = str(number)
    key = deck["slides"][on - 1]["link_key"][0]
    key.update(number=number, lines=[f"{number}{key['lines'][0][1:]}"])


@red("stub_key_wrong", also=("link_half_shown",))
def a_stub_and_its_key_line_under_a_number_no_link_has() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # three links were made: there is no link 9
    _renumber(deck, 1, 9)
    return _both(deck)


@red("stub_key_wrong", also=("link_half_shown",))
def a_stub_and_its_key_line_under_another_links_number() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # link 2 joins Task B22 and Task C1 (drawn whole on slide 2), not these two
    _renumber(deck, 1, 2)
    return _both(deck)


@red("stub_key_wrong", also=("link_half_shown",))
def a_stub_numbered_zero_when_the_last_link_is_its_own() -> tuple[dict[str, Any], DeckExpect]:
    """The crossing link made LAST (it is link 3 then) and its OUT stub numbered 0: a number is
    a place in the operator's list, from 1 — a list's "last" is not reached by counting down."""
    deck = clean()
    ask = dataclasses.replace(expect(), links=(LINKS[1], LINKS[2], LINKS[0]))
    _renumber(deck, 1, 3)
    _renumber(deck, 2, 3)
    assert decks.judge(deck, ask) == []  # renumbered whole, it is the reordered list's deck
    _renumber(deck, 1, 0)
    return deck, ask


@red("stub_key_wrong", also=("link_half_shown",))
def a_key_line_for_a_stub_that_is_not_on_its_slide() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    del deck["slides"][1]["links"][0]
    return _both(deck)


@red("link_not_asked")
def a_link_nobody_made() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    extra = copy.deepcopy(deck["slides"][1]["links"][1])
    extra.update(pred="k-B23", succ="k-C2")
    deck["slides"][1]["links"].append(extra)
    return _both(deck)


@red("link_note_wrong")
def a_note_that_says_is_on_slide() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["link_notes"] = [
        "logic link \u201cA\u201d \u2192 \u201cB\u201d (FS): \u201cB\u201d is on slide 2."
    ]
    return _both(deck)


@red("link_note_wrong")
def a_slide_that_reports_a_shown_link_not_drawn() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # 2.2 re-entered per slide: 163 such sentences for 68 links in the population
    deck["slides"][0]["link_notes"] = ["logic link 2 is not drawn \u2014 it has no end here."]
    return _both(deck)


@red("link_note_wrong")
def a_note_for_a_link_that_is_shown() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["link_notes"].append("logic link 2 is not drawn.")
    return _both(deck)


def _log_rows(deck: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = deck["slides"][2]["rows"]
    return rows


@red("change_missing", also=("pointer_wrong",))
def a_change_that_is_on_no_box_and_no_slide() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    assert _log_rows(deck).pop()["cells"][1] == ["Task B24"]
    return _both(deck)


@red("change_missing")
def a_box_with_no_pointer_for_what_it_does_not_show() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # 2.2's last fallback, "N items": 98 boxes of the population
    for slide in deck["slides"][:2]:
        for box in slide["summaries"]:
            if box["more"]:
                box.update(more=0, more_slide=0, more_slide_to=0, lines=box["lines"][:-1])
    del deck["slides"][2]
    for slide in deck["slides"]:
        slide["slides"] = 2
        slide["deck_marks"][0]["lines"] = [f"slide {slide['slide']} of 2"]
    return _both(deck)


@red("change_twice", also=("pointer_wrong",))
def a_change_on_a_box_and_on_the_change_log_slide() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    rows = _log_rows(deck)
    again = copy.deepcopy(rows[-1])
    again.update(y=rows[-1]["y"] + 8.75, cells=[["202"], ["Task B2"], [CHANGES["B"][0][1]]])
    rows.append(again)
    return _both(deck)


@red("change_unknown")
def a_change_the_change_log_does_not_have() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    box = deck["slides"][0]["summaries"][0]
    box["entries"].append({"uid": "105", "name": "Task A5", "n": 1})
    box["lines"].append("Task A5: finish +2 cal d")
    return _both(deck)


@red("change_misstated")
def a_box_line_with_another_figure_than_its_change() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    box = deck["slides"][0]["summaries"][1]
    assert box["lines"][4] == "Task B2: finish +30 cal d"
    box["lines"][4] = "Task B2: finish +3 cal d"
    return _both(deck)


@red("change_misstated")
def a_change_log_row_that_is_not_its_entry() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    _log_rows(deck)[1]["cells"][2] = ["finish +3 cal d"]  # the dates dropped
    return _both(deck)


@red("pointer_wrong")
def a_pointer_at_the_wrong_slide() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    box = deck["slides"][0]["summaries"][1]
    box.update(more_slide=2, more_slide_to=2, lines=[*box["lines"][:-1], "+2 more on slide 2"])
    return _both(deck)


@red("pointer_wrong")
def a_pointer_that_counts_one_too_few() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    box = deck["slides"][0]["summaries"][1]
    box.update(more=1, lines=[*box["lines"][:-1], "+1 more on slide 3"])
    return _both(deck)


@red("pointer_wrong")
def a_group_row_whose_words_miscount_its_entries() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    _log_rows(deck)[0]["lines"] = ["Crew Life", "4 more than its box holds (slides 1\u20132)"]
    return _both(deck)


@red("pointer_wrong")
def a_group_row_that_states_another_count_than_it_lists() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    _log_rows(deck)[0]["more"] = 4
    return _both(deck)


@red("pointer_wrong")
def a_group_row_that_names_the_wrong_slides_for_its_bands() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    _log_rows(deck)[0]["lines"] = ["Crew Life", "3 more than its box holds (slide 1)"]
    return _both(deck)


@red("counts_not_once")
def a_split_swimlane_whose_counts_are_stated_twice() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    box = deck["slides"][1]["summaries"][0]
    box.update(counts=True, lines=[COUNTS["B"], *box["lines"][1:]])
    return _both(deck)


@red("counts_not_once")
def a_split_swimlane_whose_counts_are_stated_nowhere() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # "counts once, on the FIRST part": 4 of 48 split swimlanes had them on none
    box = deck["slides"][0]["summaries"][1]
    box.update(counts=False, head=1, lines=["(counts on slide 2)", *box["lines"][4:]])
    return _both(deck)


@red("log_cell")
def a_change_log_line_wider_than_its_cell() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    column = deck["slides"][2]["columns"][2]
    assert column["key"] == "change" and column["x1"] - column["x0"] == pytest.approx(266.0)
    column["x1"] = column["x0"] + 120.0  # the 36 letters of a change are 151.2 pt at 7 pt
    return _both(deck)


@red("log_rows")
def a_change_log_row_below_the_tables_zone() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    _log_rows(deck)[-1]["y"] = H - 12.0
    return _both(deck)


@red("log_rows", also=("text_on_text",))
def two_change_log_rows_on_one_line() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    _log_rows(deck)[-1]["y"] = _log_rows(deck)[-2]["y"] + 3.0
    return _both(deck)


@red("log_group")
def entries_under_no_group_row() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    del _log_rows(deck)[0]
    return _both(deck)


@red("log_group")
def a_group_row_that_is_the_last_row_of_its_block() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    rows = _log_rows(deck)
    tail = copy.deepcopy(rows[0])
    tail.update(y=rows[-1]["y"] + 8.75, continued=True, lines=["Crew Life (continued)"])
    rows.append(tail)
    return _both(deck)


@red("log_group")
def a_first_group_row_that_does_not_name_its_swimlane() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # its count is right: whose entries these are is what it does not say
    assert _log_rows(deck)[0]["lines"][0] == "Crew Life"
    _log_rows(deck)[0]["lines"] = ["3 more than its box holds (slides 1\u20132)"]
    return _both(deck)


@red("log_group")
def a_first_group_row_that_says_continued() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # nothing of this swimlane's group stands before it
    _log_rows(deck)[0]["lines"][0] = "Crew Life (continued)"
    return _both(deck)


@red("log_group")
def a_first_group_row_flagged_as_a_continuation() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    _log_rows(deck)[0]["continued"] = True
    return _both(deck)


@red("log_group")
def a_group_that_goes_on_in_the_next_block_without_its_name() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # its last entry heads block 1, under no group row there
    _log_rows(deck)[-1].update(block=1, y=71.0)
    return _both(deck)


@red("log_cell")
def a_change_log_entry_whose_unique_id_cell_is_left_empty() -> tuple[dict[str, Any], DeckExpect]:
    deck, ask = without_ids()  # a list with no Unique ID column: the cell shows a dash
    assert _log_rows(deck)[1]["cells"][0] == ["\u2014"]
    _log_rows(deck)[1]["cells"][0] = []
    return deck, ask


def crossing_blocks() -> dict[str, Any]:
    """The clean deck with its group going on in block 1: its last entry stands there under a
    group row that says the swimlane's name again, "(continued)"."""
    deck = clean()
    rows = _log_rows(deck)
    again = copy.deepcopy(rows[0])
    again.update(block=1, y=71.0, continued=True, lines=["Crew Life (continued)"], more=0)
    rows[-1].update(block=1, y=71.0 + 8.75)
    rows.insert(len(rows) - 1, again)
    return deck


@red("log_group")
def a_group_that_goes_on_without_saying_continued() -> tuple[dict[str, Any], DeckExpect]:
    deck = crossing_blocks()
    _log_rows(deck)[-2]["lines"] = ["Crew Life"]
    return _both(deck)


@red("log_group")
def a_second_group_row_that_is_not_marked_continued() -> tuple[dict[str, Any], DeckExpect]:
    deck = crossing_blocks()
    _log_rows(deck)[-2]["continued"] = False
    return _both(deck)


@red("slide_tag_wrong")
def a_slide_tag_below_the_header_zone() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # in the year row: on the page, on nothing, and not where a mark stands
    deck["slides"][0]["deck_marks"][0]["y"] = 54.0
    return _both(deck)


@red("rows_too_close", also=("text_on_text", "label_on_glyph", "label_not_by_own_shape"))
def two_rows_drawn_closer_than_the_slide_states() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # row_h says 12.77; one row is drawn 5 pt up, 7.77 pt under the row above
    deck["slides"][0]["items"][5]["y"] -= 5.0
    return _both(deck)


@red("squeeze_needed")
def a_label_wider_than_the_width_reserved_for_it() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][0]["items"][4]["label_w"] = 30.0
    return _both(deck)


@red("rows_too_close")
def a_slide_whose_stated_pitch_is_under_the_pair() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][0]["row_h"] = 10.5  # 7-pt rows under 8.5-pt labels
    return _both(deck)


@red("count_not_tight")
def a_split_that_leaves_room_for_its_next_row_group() -> tuple[dict[str, Any], DeckExpect]:
    plan = [[("A", 0, 12), ("B", 0, 18)], [("B", 18, 22)], [("C", 0, 12)]]
    return timeline(plan=plan), TIMELINE_ASK


@red("count_not_tight")
def a_swimlane_that_starts_a_slide_with_room_before_it() -> tuple[dict[str, Any], DeckExpect]:
    plan = [[("A", 0, 12)], [("B", 0, 30)], [("B", 30, 10)], [("C", 0, 12)]]
    return timeline(plan=plan), TIMELINE_ASK


@red("parts_broken")
def a_later_swimlane_ahead_of_a_continued_one() -> tuple[dict[str, Any], DeckExpect]:
    # first-fit: Dallas put back above the part of Crew Life that continues from slide 1
    plan = [[("A", 0, 12), ("B", 0, 20)], [("C", 0, 12), ("B", 20, 20)]]
    return timeline(plan=plan), TIMELINE_ASK


@red("link_half_shown")
def a_link_drawn_whole_on_a_slide_that_holds_neither_end() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][0]["links"].append(deck["slides"][1]["links"].pop(1))
    return _both(deck)


@red("counts_not_once")
def a_box_that_says_it_counts_and_carries_other_counts() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    box = deck["slides"][0]["summaries"][1]
    assert box["lines"][1] == COUNTS["B"]
    box["lines"][1] = "unchanged 30 \u00b7 slipped 6"
    return _both(deck)


def test_a_group_that_goes_on_in_the_next_block_begins_there_with_its_name_again() -> None:
    deck = crossing_blocks()
    assert [(r["kind"], r["block"]) for r in _log_rows(deck)] == [
        ("group", 0),
        ("entry", 0),
        ("entry", 0),
        ("group", 1),
        ("entry", 1),
    ]
    assert found(deck) == []


def test_a_deck_begins_with_a_list_slide() -> None:
    """``slides`` is the list slides, then the change-log slides: a deck that is only its
    change log has drawn none of its list."""
    deck = clean()
    deck["slides"] = deck["slides"][2:]
    seen = found(deck)
    (order,) = [f for f in seen if f.kind == "slide_order"]
    assert order.detail == "the first slide is 'log': a deck begins with a list slide"
    assert sum(1 for f in seen if f.kind == "row_missing") == 64


def test_mutation_a_change_log_slide_is_held_to_the_page_like_any_slide() -> None:
    """A ``LogSlide`` is not a layout the page oracle reads, so the deck oracle holds it to
    the same sentences itself, under the page oracle's names: nothing off the page, nothing on
    anything else, nothing under 7 pt, the content to the page's edge, its own title."""

    def log_kinds(change: Callable[[dict[str, Any]], Any], elsewhere: str = "") -> set[str]:
        deck = clean()
        change(deck["slides"][2])
        seen = found(deck)
        assert {f.kind for f in seen if f.slide != 3} == ({elsewhere} if elsewhere else set())
        return {f.kind for f in seen if f.slide == 3}

    assert log_kinds(lambda log: log.update(size=6.5)) == {"text_under_floor"}
    assert log_kinds(lambda log: log.update(title_pt=6.0)) >= {"text_under_floor"}
    # (RE-DERIVED 2026-12-02, S0-fix, V0-12: a mark drawn from x 100 is also where the DECK's
    # header zone ends - 12 pt left of the leftmost mark of any slide - so the header lines of
    # slides 1 and 2 no longer fit their zone, and R6 says so there)
    moved: Callable[[dict[str, Any]], Any] = lambda log: log["deck_marks"][0].update(  # noqa: E731
        x=100.0, anchor="start"
    )
    assert log_kinds(moved, elsewhere="header_short_of_edge") == {"text_on_text"}
    assert log_kinds(lambda log: log["deck_marks"][0].update(x=W + 20.0)) == {
        "off_slide",
        "slide_tag_wrong",
    }
    title = {"title": TITLE, "title_lines": [TITLE]}
    assert log_kinds(lambda log: log.update(title)) == {"title_cut"}
    assert log_kinds(lambda log: log.update(title_lines=["Change log"])) == {"title_cut"}
    assert log_kinds(lambda log: log.update(x1=RIGHT - 14.0)) == {"content_right"}
    assert log_kinds(lambda log: log.update(pitch=1.2)) == {"log_rows"}  # 1.25 em or more
    # a mark under the floor is named by the SAME role as on a list slide (tier A's)
    deck = clean()
    deck["slides"][2]["deck_marks"][0]["size"] = 6.5
    (fault,) = found(deck)
    assert (fault.slide, fault.kind, fault.where) == (3, "text_under_floor", "deck-mark")
    assert fault.where in oracle.FLOOR_TIER_A


def test_every_deck_rule_has_a_twin() -> None:
    """No rule without a deck that is red by it. The five that need the PLANNER, and the one
    that needs a PAINTER, have their own tests below."""
    apart = {
        "count_not_minimal",
        "label_not_largest",
        "column_not_narrowest",
        "pin_not_kept",
        "floor_plan_faulty",
        "marking_missing",
    }
    assert set(RED_DECK) == set(decks.DECK_KINDS) - apart
    assert len(decks.DECK_KINDS) == len(set(decks.DECK_KINDS)) == 42
    assert not set(decks.DECK_KINDS) & (set(oracle.FAULT_KINDS) - {"field_missing"})
    assert set(decks.DECK_KINDS) & set(oracle.OPT_IN_KINDS) == {"marking_missing"}


@pytest.mark.parametrize(
    ("kind", "name"),
    [(kind, name) for kind, twins in sorted(RED_DECK.items()) for name, _t, _e in twins],
)
def test_mutation_a_deck_broken_one_way_is_named_by_that_rule(kind: str, name: str) -> None:
    (twin, allowed) = next((t, e) for n, t, e in RED_DECK[kind] if n == name)
    deck, ask = twin()
    seen = decks.kinds(decks.judge(deck, ask))
    assert kind in seen, f"{name}: {kind} did not name it ({sorted(seen)})"
    assert seen <= allowed, f"{name}: also named by {sorted(seen - allowed)}"


# ── every PLACE a deck fault is raised, reached by its own words ──────────────────────────────

#: A rule is often raised in several places, and a twin that two of them name proves neither.
#: The census (every ``d.fault(`` of the deck oracle silenced, ONE AT A TIME) listed the places
#: no twin above reaches alone; each has its twin here, and the fault it must draw is asked for
#: BY ITS WORDS - kind, ``where`` and a phrase only that place writes.
SITES: dict[str, tuple[Twin, str, str, str]] = {}


def site(kind: str, where: str, words: str) -> Callable[[Twin], Twin]:
    def register(twin: Twin) -> Twin:
        SITES[twin.__name__] = (twin, kind, where, words)
        return twin

    return register


@site("slide_tag_wrong", "slide", "the slide states slide 3 of 3; it is slide 2 of 3")
def a_slide_whose_fields_say_another_number_than_its_place() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # its painted tag is right: the FIELDS a painter and the pager read are not
    deck["slides"][1]["slide"] = 3
    return _both(deck)


@site("field_missing", "deck_marks[0].size", "the layout does not emit it")
def a_mark_that_does_not_state_its_size() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # the page oracle cannot read the slide at all: said, never passed
    del deck["slides"][0]["deck_marks"][0]["size"]
    return _both(deck)


@site("page_size_differs", "h", "the slide is 960.0 x 530.0")
def a_slide_of_the_pages_width_and_another_height() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][2]["h"] = 530.0
    return _both(deck)


@site("lane_identity", "lanes[0]", "on slide 1 it has index 1 and colour 1")
def a_swimlane_of_another_colour_on_its_second_slide() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # its index is the list's on both slides: only the two slides can tell
    deck["slides"][1]["lanes"][0]["color"] = 5
    return _both(deck)


@site("parts_broken", "lanes[1]", "'Flight Manifests' is listed after 'Crew Life' and drawn above")
def two_bands_listed_in_one_order_and_drawn_in_the_other() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    first = deck["slides"][0]
    first["lanes"].reverse()
    for placed in (*first["items"], *first["summaries"]):
        placed["lane"] = 1 - placed["lane"]
    return _both(deck)


@site("parts_broken", "lanes[1]", "the list's own order is kept")
def a_swimlane_that_follows_a_later_one() -> tuple[dict[str, Any], DeckExpect]:
    return a_later_swimlane_ahead_of_a_continued_one()


@site("parts_broken", "lanes[1].more", "says a later part follows (more True) and 'Dallas' follows")
def a_part_that_says_more_follows_and_another_swimlane_does() -> tuple[dict[str, Any], DeckExpect]:
    return a_later_swimlane_ahead_of_a_continued_one()


@site("parts_broken", "lanes[1]", "'Dallas' begins the deck's swimlane 2 as part 1")
def a_whole_swimlane_numbered_as_a_later_part() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][1]["lanes"][1]["part"] = 1
    return _both(deck)


@site("parts_broken", "lanes[0]", "'Flight Manifests' begins the deck as part 1")
def a_deck_that_begins_with_a_later_part() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][0]["lanes"][0]["part"] = 1
    return _both(deck)


@site("parts_broken", "lanes[1].more", "'Dallas' ends the deck and says a later part follows")
def a_last_band_that_says_a_later_part_follows() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][1]["lanes"][1]["more"] = True
    return _both(deck)


@site(
    "slide_tag_wrong", "deck_marks", "a one-slide deck paints no mark; this one carries ['slide']"
)
def a_one_slide_deck_that_paints_a_mark() -> tuple[dict[str, Any], DeckExpect]:
    deck = timeline(plan=[[("A", 0, 12)]])
    ask = DeckExpect("16x9", TITLE, tuple((NAME["A"], row["name"]) for row in ROWS["A"]))
    assert decks.judge(deck, ask) == [] and len(deck["slides"]) == 1
    tag = {"kind": "slide", "lines": ["slide 1 of 1"], "x": RIGHT, "y": 24.0}
    deck["slides"][0]["deck_marks"] = [tag | {"size": 7.0, "anchor": "end"}]
    return deck, ask


@site("continuation_note_wrong", "deck_marks", "'note' is no kind of deck mark")
def a_mark_of_a_kind_the_contract_does_not_name() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    note = {"kind": "note", "lines": ["see slide 2"], "x": RIGHT, "y": 43.4}
    deck["slides"][0]["deck_marks"].append(note | {"size": 7.0, "anchor": "end"})
    return _both(deck)


@site("stub_key_wrong", "links[0]", "is no link of the operator's list by that number (3 link(s))")
def a_stub_whose_number_the_list_does_not_have() -> tuple[dict[str, Any], DeckExpect]:
    return a_stub_and_its_key_line_under_a_number_no_link_has()


@site("field_missing", "link_key[0].number", "a key line names its stub")
def a_key_line_that_does_not_state_its_number() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    del deck["slides"][0]["link_key"][0]["number"]
    return _both(deck)


@site("stub_misplaced", "link:2", "both ends of link 2 are on slide 2: it is drawn whole there")
def a_link_stubbed_although_both_its_ends_are_on_one_slide() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    second = deck["slides"][1]
    whole = second["links"].pop(1)
    assert (whole["pred"], whole["succ"], whole["kind"]) == LINKS[1]
    x, y = whole["shaft"][0]
    out = whole | {"kind": "stub-out", "tag": "2", "shaft": whole["shaft"][:2]}
    out |= {"tag_x": x + 14.0, "tag_y": y - 4.0}
    x, y = whole["shaft"][-1]
    back = whole | {"kind": "stub-in", "tag": "2", "shaft": whole["shaft"][-2:]}
    back |= {"tag_x": x - 20.0, "tag_y": y - 4.0}
    second["links"] += [out, back]
    return _both(deck)


@site("counts_not_once", "Crew Life", "2 boxes of 'Crew Life' carry its counts (slides [1, 2])")
def two_boxes_that_carry_the_counts_and_one_that_says_so() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    box = deck["slides"][1]["summaries"][0]
    assert box["lines"][0] == "(counts on slide 1)" and box["counts"] is False
    box["lines"][0] = COUNTS["B"]
    return _both(deck)


@site("pointer_wrong", "slides", "the deck ends with change-log slide(s) and no box points at one")
def a_change_log_slide_no_box_points_at() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    for lay in deck["slides"][:2]:
        for box in lay["summaries"]:
            if box["more"]:
                box.update(more=0, more_slide=0, more_slide_to=0, lines=box["lines"][:-1])
    return _both(deck)


@site("log_group", "Crew Life", "3 entries of 'Crew Life' stand under no group row of its own")
def a_swimlanes_entries_with_no_group_row_at_all() -> tuple[dict[str, Any], DeckExpect]:
    return entries_under_no_group_row()


@site("field_missing", "columns", "block 0 has the columns ['id', 'item', 'change']")
def a_block_whose_columns_are_not_the_three() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][2]["columns"][0]["key"] = "id"
    return _both(deck)


@site("log_cell", "columns[0:uid]", "the head 'UNIQUE IDENTIFIER' ends x")
def a_column_head_wider_than_its_cell() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()  # 17 letters at 7 pt are 71.4 pt; the cell is 44
    deck["slides"][2]["columns"][0]["label"] = "UNIQUE IDENTIFIER"
    return _both(deck)


@site("field_missing", "rows[1]", "a row states each")
def a_change_log_row_that_does_not_say_where_it_stands() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    del _log_rows(deck)[1]["y"]
    return _both(deck)


@site("lane_identity", "rows[1]", "the row of 'Crew Life' is colour 0; its band is 1")
def a_change_log_row_of_another_colour_than_its_band() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    _log_rows(deck)[1]["color"] = 0
    return _both(deck)


@site("field_missing", "rows[1].cells", "an entry has three cells")
def a_change_log_entry_with_two_cells() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    _log_rows(deck)[1]["cells"].pop()
    return _both(deck)


@site("field_missing", "rows[0]", "the row paints no line")
def a_group_row_that_paints_no_line() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    _log_rows(deck)[0]["lines"] = []
    return _both(deck)


@site("log_group", "rows", "the groups stand in the swimlane order [1, 1, 1, 1, 0, 0]")
def a_later_swimlanes_group_ahead_of_an_earlier_ones() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    rows = _log_rows(deck)
    head, entry = copy.deepcopy(rows[0]), copy.deepcopy(rows[-1])
    below = rows[-1]["y"] + 8.75
    head.update(swimlane="Flight Manifests", color=0, y=below, more=1)
    head["lines"] = ["Flight Manifests", "1 more than its box holds (slide 1)"]
    entry.update(swimlane="Flight Manifests", color=0, y=below + 17.5)
    entry["cells"] = [["103"], ["Task A3"], [CHANGES["A"][0][1]]]
    rows += [head, entry]
    return _both(deck)


@pytest.mark.parametrize("name", sorted(SITES))
def test_mutation_every_place_a_deck_fault_is_raised_is_reached_by_its_own_words(name: str) -> None:
    twin, kind, where, words = SITES[name]
    deck, ask = twin()
    seen = decks.judge(deck, ask)
    hit = [f for f in seen if f.kind == kind and f.where == where and words in f.detail]
    said = [str(f) for f in seen if f.kind == kind]
    assert hit, f"{name}: no {kind} [{where}] saying {words!r}; {kind} said {said}"


def test_the_twins_say_what_is_wrong_not_only_that_something_is() -> None:
    """A fault's words are what a builder reads: a sample of them, to the letter."""

    def said(twin: Twin, kind: str) -> DeckFault:
        deck, ask = twin()
        return next(f for f in decks.judge(deck, ask) if f.kind == kind)

    fault = said(a_second_slide_on_another_time_scale, "time_scale_differs")
    assert (fault.slide, fault.detail) == (2, "t0 differ from slide 1's (t0 '2027-02-01')")
    fault = said(a_swimlane_numbered_per_slide, "lane_identity")
    assert fault.detail == "'Crew Life' has index 0; it is swimlane 1 of the list"
    fault = said(a_key_line_that_names_the_wrong_slide, "stub_key_wrong")
    assert "lacks 'to slide 2:' (where its other end is drawn)" in fault.detail
    assert "no other slide than 2 (it names ['3'])" in fault.detail
    fault = said(a_pointer_at_the_wrong_slide, "pointer_wrong")
    assert (fault.slide, fault.where) == (1, "summary:1")
    assert fault.detail == "the box of 'Crew Life' points at slide 2..2; its group is on slides [3]"
    fault = said(a_change_that_is_on_no_box_and_no_slide, "change_missing")
    assert fault.detail == (
        "1 change-log entry of 'Crew Life' for the item 'Task B24' (id '224') is in no box and"
        " on no change-log slide"
    )
    fault = said(a_split_that_leaves_room_for_its_next_row_group, "count_not_tight")
    assert fault.slide == 1 and "the bands of slide 1 leave 26.0 pt" in fault.detail
    assert "the next row group of 'Crew Life' (1 row(s)), which begins slide 2" in fault.detail
    assert str(fault).startswith("slide 1: count_not_tight [slide 2] at 12.75 pt a row")


def test_the_count_is_judged_to_one_row_and_no_nearer() -> None:
    """``count_not_tight`` names a slide only when the next unit AND a further row fit: one
    row free before a split's next row group is not named, two are."""
    one_free = [[("A", 0, 12), ("B", 0, 19)], [("B", 19, 21)], [("C", 0, 12)]]
    assert found(timeline(plan=one_free), TIMELINE_ASK) == []
    deck, ask = a_split_that_leaves_room_for_its_next_row_group()  # 18 rows, not 19
    assert [(f.slide, f.kind) for f in decks.judge(deck, ask)] == [(1, "count_not_tight")]
    # a whole swimlane brings its chip (a legend row) with it: Dallas, 160 pt of rows and 23 of
    # legend, is not named behind 160.5 pt of room — and is behind 288
    held = [[("A", 0, 12), ("B", 0, 20)], [("B", 20, 20)], [("C", 0, 12)]]
    assert found(timeline(plan=held), TIMELINE_ASK) == []
    deck, ask = a_swimlane_that_starts_a_slide_with_room_before_it()
    seen = decks.judge(deck, ask)
    assert [(f.slide, f.kind) for f in seen] == [(k, "count_not_tight") for k in (1, 2, 3)]
    assert "the whole swimlane 'Dallas', which begins slide 4, needs 160.0 (+ 23.0" in (
        seen[2].detail
    )
    # a link that would newly cross the break has a key nobody drew: that break is not judged
    deck, ask = a_split_that_leaves_room_for_its_next_row_group()
    (_k, _s, pred), (_k2, second, succ) = _spot(deck, "k-B19"), _spot(deck, "k-B30")
    assert second["items"][0] is pred and second["slide"] == 2  # the row that would move
    mid = pred["x1"] + 30.0
    link = {"pred": "k-B19", "succ": "k-B30", "kind": "FS", "tag": ""}
    link["shaft"] = [[pred["x1"], pred["y"]], [mid, pred["y"]], [mid, succ["y"]]]
    link["head"] = [[succ["x1"], succ["y"]], [mid, succ["y"] - 2.1], [mid, succ["y"] + 2.1]]
    second["links"].append(link)
    _relegend(second, add=LINK_ENTRY)
    ask = dataclasses.replace(ask, links=(("k-B19", "k-B30", "FS"),))
    assert decks.judge(deck, ask) == []


def _parts_unsaid(deck: dict[str, Any]) -> dict[str, Any]:
    """The deck as a planner draws it BEFORE its bands say which part they are (S2b's deck:
    ``part`` and ``more`` come with the marks, in S2e)."""
    for lay in deck["slides"]:
        for band in lay.get("lanes", ()):
            del band["part"], band["more"]
    return deck


def test_the_count_is_judged_by_the_swimlanes_themselves_not_by_what_a_band_says_it_is() -> None:
    """Which unit begins a slide — a whole swimlane, a first part, a later part — is read from
    the swimlanes' IDENTITY (the same swimlane ends one slide and begins the next), never from
    ``lanes[].part`` / ``.more``: the count is the planner's (S2b), those two words are S2e's,
    and a rule that waited for them would pass every split as "a whole swimlane too big"."""
    for twin, named in (
        (a_split_that_leaves_room_for_its_next_row_group, [1]),
        (a_swimlane_that_starts_a_slide_with_room_before_it, [1, 2, 3]),
    ):
        deck, ask = twin()
        with_parts = [f for f in decks.judge(deck, ask) if f.kind == "count_not_tight"]
        seen = decks.judge(_parts_unsaid(deck), ask)
        assert [f for f in seen if f.kind == "count_not_tight"] == with_parts
        assert [f.slide for f in with_parts] == named
        assert decks.kinds(seen) == {"count_not_tight", "field_missing"}
        unsaid = {f.where.rsplit(".", 1)[-1] for f in seen if f.kind == "field_missing"}
        assert unsaid == {"part", "more"}
    # a tight deck is not named for it either way ...
    assert decks.kinds(found(_parts_unsaid(timeline()), TIMELINE_ASK)) == {"field_missing"}
    # ... and bands that all SAY "part 0, nothing follows" do not make a split look whole
    deck, ask = a_split_that_leaves_room_for_its_next_row_group()
    for lay in deck["slides"]:
        for band in lay["lanes"]:
            band.update(part=0, more=False)
    seen = decks.judge(deck, ask)
    assert [f.slide for f in seen if f.kind == "count_not_tight"] == [1]
    assert "the next row group of 'Crew Life' (1 row(s))" in seen[-1].detail
    assert decks.kinds(seen) == {"count_not_tight", "parts_broken", "part_mark_wrong"}


def test_a_group_row_joins_its_slides_with_a_hyphen_or_a_dash_as_a_box_pointer_does() -> None:
    """The typographic twin of a dash does not make a true line false (the page oracle reads a
    box's "on slides 3-4" either way): only the NUMBERS are held."""
    deck = clean()
    assert _log_rows(deck)[0]["lines"][1] == "3 more than its box holds (slides 1\u20132)"
    _log_rows(deck)[0]["lines"][1] = "3 more than its box holds (slides 1-2)"
    assert found(deck) == []
    _log_rows(deck)[0]["lines"][1] = "3 more than its box holds (slides 1-3)"
    assert kinds(deck) == {"pointer_wrong"}


# ── the count, over the ladder ────────────────────────────────────────────────────────────────


def planner(label: float, column: float) -> dict[str, Any]:
    """The small next-fit planner of this module, PINNED: the deck at that label and column."""
    return timeline(label, column)


def test_the_small_planner_needs_two_slides_up_to_8_5_pt_and_three_past_it() -> None:
    counts = [len(next_fit(size)) for size in decks.LADDER]
    assert counts == [2] * 4 + [3] * 8 + [4] * 3  # 7.0 to 8.5 | 9.0 to 12.5 | 13.0 to 14.0
    assert all(found(planner(size, 108.0), TIMELINE_ASK) == [] for size in decks.LADDER)
    assert all(found(planner(8.5, c), TIMELINE_ASK) == [] for c in decks.COLUMNS)


def test_the_deck_at_the_largest_label_that_reaches_the_fewest_slides_is_minimal() -> None:
    calls: list[tuple[float, float]] = []

    def counted(label: float, column: float) -> dict[str, Any]:
        calls.append((label, column))
        return planner(label, column)

    assert decks.minimal_faults(planner(8.5, 108.0), TIMELINE_ASK, counted) == []
    assert len(calls) == len(set(calls)) == 15 * 7  # every size of the ladder x every column
    # a ONE-slide deck has nothing to be fewer than: the planner is not asked
    one = timeline(plan=[[("A", 0, 12)]])
    assert decks.minimal_faults(one, TIMELINE_ASK, lambda *_a: pytest.fail("asked")) == []


def minimal(deck: dict[str, Any], plan: Callable[[float, float], Any] = planner) -> list[DeckFault]:
    return decks.minimal_faults(deck, TIMELINE_ASK, plan)


def test_mutation_the_label_pinned_at_the_floor_is_named() -> None:
    """S2b's mutant: a deck of the fewest slides whose labels are not the largest that reach
    that count (7.0 where 8.5 does)."""
    (fault,) = minimal(planner(7.0, 108.0))
    assert fault.kind == "label_not_largest"
    assert "the deck's label is 7 pt; pinned at 8.5 pt (column 210) the planner also draws 2" in (
        fault.detail
    )
    assert decks.kinds(minimal(planner(8.0, 108.0))) == {"label_not_largest"}


def test_mutation_a_slide_too_many_is_named() -> None:
    seen = minimal(planner(12.5, 108.0))  # the largest label that reaches THREE slides
    assert decks.kinds(seen) == {"count_not_minimal"}
    assert "the deck has 3 list slides; pinned at 7 pt and column 108 the planner draws 2" in (
        seen[0].detail
    )
    assert "(28 such pin(s))" in seen[0].detail  # 4 sizes x 7 columns
    # ... and at 9.0 pt it is a slide too many AND not the largest label of its own count
    assert decks.kinds(minimal(planner(9.0, 108.0))) == {"count_not_minimal", "label_not_largest"}


def test_mutation_a_wider_name_column_than_the_count_needs_is_named() -> None:
    (fault,) = minimal(planner(8.5, 142.0))
    assert fault.kind == "column_not_narrowest"
    assert "at 8.5 pt the column 108 also reaches its count" in fault.detail
    # a label that is no size of the ladder, a column that is no candidate: said in those words
    # (a larger label / a narrower column that reaches the count names the same kinds)
    said = [f.detail for f in minimal(planner(8.25, 108.0)) if f.kind == "label_not_largest"]
    assert any("the deck's label is 8.25 pt, which is no size of the ladder" in d for d in said)
    said = [f.detail for f in minimal(planner(8.5, 110.0)) if f.kind == "column_not_narrowest"]
    assert any("the deck's name column ends 110, which is no candidate" in d for d in said)


def test_mutation_a_planner_that_ignores_its_pin_is_named() -> None:
    """The hook has teeth: a seam that hands back the same deck whatever it was pinned to is
    ``pin_not_kept`` at 104 of the 105 pins — never a pass by finding nothing fewer."""
    seen = minimal(planner(8.5, 108.0), lambda _label, _column: planner(8.5, 108.0))
    assert decks.kinds(seen) == {"pin_not_kept"} and len(seen) == 104
    # and the deck's OWN pin must draw the deck again
    other = [[("A", 0, 12), ("B", 0, 19)], [("B", 19, 21), ("C", 0, 12)]]

    def wrong(label: float, column: float) -> dict[str, Any]:
        own = (label, column) == (8.5, 108.0)
        return timeline(label, column, plan=other) if own else planner(label, column)

    seen = minimal(planner(8.5, 108.0), wrong)
    assert "pin_not_kept" in decks.kinds(seen)
    assert "draws 2 list slide(s) of other rows than the deck's 2" in seen[0].detail


def test_mutation_a_planner_that_lies_about_what_fits_cannot_win_and_is_named() -> None:
    """A pinned plan is a plan only when its SLIDES are judged clean: a planner that claims
    one slide at every pin (the rows squeezed onto it) does not make the real deck look one
    slide too many — and is named, at the floor, by what it drew."""
    everything = [[("A", 0, 12), ("B", 0, 40), ("C", 0, 12)]]

    def liar(label: float, column: float) -> dict[str, Any]:
        return timeline(label, column, plan=everything)

    seen = minimal(planner(8.5, 108.0), liar)
    assert decks.kinds(seen) == {"floor_plan_faulty", "pin_not_kept"}
    (floor,) = [f for f in seen if f.kind == "floor_plan_faulty"]
    assert floor.where == "pin(7, 210)" and "rows_too_close" in floor.detail

    # ... and one that lies only ABOVE the deck's label cannot make that label look too small
    def half_liar(label: float, column: float) -> dict[str, Any]:
        return liar(label, column) if label > 8.5 else planner(label, column)

    assert minimal(planner(8.5, 108.0), half_liar) == []


def test_the_sweep_runs_on_a_sample_by_default_and_on_every_deck_when_asked(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The minimal-count sweep is 105 pinned plans a deck: a population runs it on
    ``SWEEP_SAMPLE`` decks, evenly spaced, and on all of them under ``LODESTAR_DECK_SWEEP=full``."""
    monkeypatch.delenv(decks.SWEEP_ENV, raising=False)
    cases = [f"deck-{i:03d}" for i in range(179)]
    assert decks.SWEEP_SAMPLE == 4 and decks.SWEEP_ENV == "LODESTAR_DECK_SWEEP"
    assert decks.sweep_sample(cases) == ["deck-000", "deck-059", "deck-119", "deck-178"]
    assert decks.sweep_sample(cases[:3]) == cases[:3] and decks.sweep_sample([]) == []
    monkeypatch.setenv(decks.SWEEP_ENV, "full")
    assert decks.sweep_sample(cases) == cases
    monkeypatch.setenv(decks.SWEEP_ENV, "FULL ")
    assert decks.sweep_sample(cases) == cases
    monkeypatch.setenv(decks.SWEEP_ENV, "1")
    assert len(decks.sweep_sample(cases)) == 4


# ── the marking, on a painter's pages ─────────────────────────────────────────────────────────

MARKING = "CUI//SP-PROPIN"
SOURCE = "Source: prior a.xlsx, current b.xlsx"


def _furniture(*, top: bool = True, foot: bool = True, source: bool = True) -> list[Box]:
    """What an exporter adds to a 960 x 540 page, as its proof reads it back: the two strips
    (1 pt in, 8 tall) and the source line."""
    out = []
    if top:
        out.append(Box("furniture", 0, MARKING, 440.0, 2.0, 520.0, 8.0, "f:0", 7.0, ""))
    if foot:
        out.append(Box("furniture", 1, MARKING, 440.0, H - 8.0, 520.0, H - 2.0, "f:1", 7.0, ""))
    if source:
        out.append(Box("furniture", 2, SOURCE, 14.0, H - 16.0, 180.0, H - 9.0, "f:2", 7.0, ""))
    return out


def test_mutation_a_page_without_the_marking_is_named() -> None:
    ask = {"slides": 3, "page": "16x9", "marking": MARKING, "source": SOURCE}
    assert decks.marking_faults([_furniture()] * 3, **ask) == []
    seen = decks.marking_faults([_furniture(), _furniture(foot=False), _furniture()], **ask)
    assert [(f.slide, f.kind, f.where) for f in seen] == [(2, "marking_missing", "foot")]
    seen = decks.marking_faults([_furniture(top=False)] * 3, **ask)
    assert [(f.slide, f.where) for f in seen] == [(1, "top"), (2, "top"), (3, "top")]
    # the change-log slide is a page like any other (risk 5: nothing obliged it to carry them)
    seen = decks.marking_faults([_furniture(), _furniture(), []], **ask)
    assert [(f.slide, f.where) for f in seen] == [(3, "top"), (3, "foot"), (3, "source")]
    # a page short: the slide that has no page has no marking
    seen = decks.marking_faults([_furniture()] * 2, **ask)
    assert [(f.slide, f.where) for f in seen] == [(0, "pages")]
    # another marking than the one asked for is not the marking; the strip in mid-page is not
    # at the top
    other = [dataclasses.replace(b, text="UNCLASSIFIED") if b.n < 2 else b for b in _furniture()]
    assert len(decks.marking_faults([other], **(ask | {"slides": 1}))) == 2
    mid = [dataclasses.replace(b, y0=200.0, y1=206.0) if b.n == 0 else b for b in _furniture()]
    seen = decks.marking_faults([mid], **(ask | {"slides": 1}))
    assert [(f.slide, f.where) for f in seen] == [(1, "top")]
    with pytest.raises(ValueError, match="marking"):
        decks.marking_faults([_furniture()], slides=1, page="16x9", marking="")


# ── the 2.3 slide rules of the page oracle: each off until asked, each red by its name ────────


def slide() -> dict[str, Any]:
    """Slide 1 of the clean deck, alone."""
    lay: dict[str, Any] = clean()["slides"][0]
    return lay


#: What the deck's oracle hands the page oracle for that slide: the swimlanes as the list
#: spells them, the title, the page — and the edge the header was fitted to (12 pt left of
#: the widest mark of the deck, "Continued from slide 1": 92.4 pt in the mono face).
ASK = Expect(
    tuple(name for name, _a, _n in SWIMLANES), (), TITLE, page=(W, H), header_x1=RIGHT - 92.4 - 12.0
)
RED_SLIDE: dict[str, list[str]] = {}


def slide_kinds(lay: dict[str, Any], rule: str, **kw: Any) -> set[str]:
    """The kinds ``lay`` is named by with ``rule`` asked for — and NOT named by without it."""
    plain = oracle.faults(lay, expect=kw.get("expect", ASK), furniture=kw.get("furniture", ()))
    assert not {f.kind for f in plain} & set(oracle.OPT_IN_KINDS), "off until asked for by name"
    asked = oracle.faults(
        lay, expect=kw.get("expect", ASK), furniture=kw.get("furniture", ()), also=(rule,)
    )
    seen = {f.kind for f in asked} - {f.kind for f in plain}
    if rule in seen:
        RED_SLIDE.setdefault(rule, []).append(rule)
    return seen


def test_the_hand_built_slide_passes_every_2_3_rule_and_the_rules_are_off_unless_asked() -> None:
    assert oracle.faults(slide(), expect=ASK) == []
    assert oracle.faults(slide(), expect=ASK, also=decks.SLIDE_RULES) == []
    roles = {t.role for t in oracle.text_boxes(slide())}
    assert {"deck-mark", "link-key", "summary", "badge"} - roles == {"badge"}
    with pytest.raises(ValueError, match="not a rule asked for by name"):
        oracle.faults(slide(), also=("off_slide",))
    with pytest.raises(ValueError, match="marking_missing needs the marking"):
        oracle.faults(slide(), expect=ASK, also=("marking_missing",))


def test_mutation_a_band_with_no_chip_in_the_legend_is_named() -> None:
    lay = slide()
    assert lay["legend"].pop()["label"] == "Crew Life"
    assert slide_kinds(lay, "legend_chip_missing") == {"legend_chip_missing"}
    (fault,) = oracle.faults(lay, expect=ASK, also=("legend_chip_missing",))
    assert fault.where == "lane:1" and "'Crew Life' has no chip in the legend" in fault.detail
    lay["legend"] = [e for e in lay["legend"] if e["kind"] != "lane"]  # 2.2's yielding chips
    seen = oracle.faults(lay, expect=ASK, also=("legend_chip_missing",))
    assert [f.where for f in seen] == ["lane:0", "lane:1"] and "no chip at all" in seen[0].detail
    # a chip for a swimlane that is NOT on the slide was a fault already (ruling 5 keeps it)
    lay = slide()
    lay["legend"][-1]["label"] = "Dallas"
    assert {f.kind for f in oracle.faults(lay, expect=ASK)} == {"legend_lane_cut"}


def _years(lay: dict[str, Any], labelled: Callable[[int], bool], n: int = 60) -> dict[str, Any]:
    """``lay`` on a time scale of ``n`` years (each band narrower than its 20-pt label when
    there are 60), the years ``labelled`` picks carrying their label; no data date."""
    x0, x1 = lay["x0"], lay["x1"]
    step = (x1 - x0) / n
    lay["years"] = [
        {"x0": x0 + i * step, "x1": x0 + (i + 1) * step, "label": str(2027 + i), "shade": i % 2}
        | {"label_x": x0 + (i + 0.5) * step if labelled(i) else None}
        for i in range(n)
    ]
    # the scale those bands are the years OF: a label is its band's own year (S0-fix, V0-02)
    lay.update(t0="2027-01-01", t1=f"{2027 + n}-01-01", today_x=None)
    _relegend(lay, drop="today")  # no data date is drawn: no "Data date" entry (ruling 11)
    return lay


def test_mutation_a_year_with_no_label_is_named_and_ruling_six_names_its_tiers() -> None:
    lay = slide()
    lay["years"][0]["label_x"] = None
    assert slide_kinds(lay, "year_label_missing") == {"year_label_missing"}
    (fault,) = oracle.faults(lay, expect=ASK, also=("year_label_missing",))
    assert fault.where == "year:0" and "draws no label" in fault.detail
    # three years, the edge ones 30 pt wide: an EDGE band is labelled too (its label runs outward)
    lay = _years(slide(), lambda i: i == 1, n=3)
    seen = oracle.faults(lay, expect=ASK, also=("year_label_missing",))
    assert [f.where for f in seen] == ["year:0", "year:2"] and "an edge band" in seen[0].detail
    # ruling 6 — 60 years, 11.8 pt a band, a 20-pt label: every SECOND year is the design ...
    assert (
        oracle.faults(_years(slide(), lambda i: i % 2 == 0), expect=ASK, also=decks.SLIDE_RULES)
        == []
    )
    assert (
        oracle.faults(_years(slide(), lambda i: i % 2 == 1), expect=ASK, also=decks.SLIDE_RULES)
        == []
    )
    # ... every FIFTH is not the smallest k that fits, an irregular step is no k, none is none
    lay = _years(slide(), lambda i: i % 5 == 0)
    (fault,) = oracle.faults(lay, expect=ASK, also=("year_label_missing",))
    assert "one year in 5 is labelled" in fault.detail and "k is not the smallest" in fault.detail
    lay = _years(slide(), lambda i: i in (0, 2, 4, 10, 12))
    assert slide_kinds(lay, "year_label_missing") == {"year_label_missing"}
    lay = _years(slide(), lambda _i: False)
    (fault,) = oracle.faults(lay, expect=ASK, also=("year_label_missing",))
    assert fault.detail == "none of the 60 years is labelled: every k-th is, never none"
    # 100 years, 7.1 pt a band: three bands hold a label (21.3 pt) with less than 6 pt to spare,
    # so "one year in four" is not named as too sparse — and a step that is now 3, now 4, is
    assert (
        oracle.faults(
            _years(slide(), lambda i: i % 3 == 0, n=100), expect=ASK, also=decks.SLIDE_RULES
        )
        == []
    )
    lay = _years(slide(), lambda i: i % 7 in (0, 3), n=100)
    (fault,) = oracle.faults(lay, expect=ASK, also=("year_label_missing",))
    assert (
        fault.detail == "the labelled years stand [3, 4] bands apart: every k-th year is ONE step"
    )
    # 40 years on this chart are 17.7 pt a band — still narrower than the label: k = 2
    lay = _years(slide(), lambda i: i % 2 == 0, n=40)
    assert oracle.faults(lay, expect=ASK, also=("year_label_missing",)) == []
    assert oracle.YEAR_GAP_MOST == 6.0


FLOOR_BREAKS: dict[str, Callable[[dict[str, Any]], Any]] = {
    "label": lambda lay: lay.update(label_pt=6.5),
    "lane-name": lambda lay: lay["lanes"][0].update(name_pt=6.5),
    "summary": lambda lay: lay["summaries"][0].update(pt=6.0),
    "deck-mark": lambda lay: lay["deck_marks"][0].update(size=6.5),
    "link-key": lambda lay: lay["link_key"][0].update(size=6.0),
    "subtitle": lambda lay: lay.update(sub_pt=6.2),
    "month": lambda lay: lay.update(month_pt=6.5),
    "legend": lambda lay: lay.update(legend_pt=6.5),
    "year": lambda lay: lay.update(year_pt=6.0),
    "caption": lambda lay: lay.update(caption_pt=6.5),
    "summary-head": lambda lay: lay.update(sum_head_pt=6.5),
    "tag": lambda lay: lay["links"][0].update(tag_pt=5.0),
}


@pytest.mark.parametrize("role", sorted(FLOOR_BREAKS))
def test_mutation_a_text_under_seven_points_is_named_by_its_role(role: str) -> None:
    """Ruling 1, both tiers: ``where`` is the text's role."""
    lay = slide()
    FLOOR_BREAKS[role](lay)
    assert slide_kinds(lay, "text_under_floor") == {"text_under_floor"}
    seen = oracle.faults(lay, expect=ASK, also=("text_under_floor",))
    assert {f.where for f in seen} == {role}
    assert "under the 7-pt floor" in seen[0].detail


def test_the_floors_two_tiers_are_a_split_of_the_roles() -> None:
    assert oracle.FLOOR_PT == 7.0
    assert oracle.FLOOR_TIER_A == (
        "label",
        "badge",
        "lane-name",
        "summary",
        "deck-mark",
        "link-key",
    )
    tier_b = set(FLOOR_BREAKS) - set(oracle.FLOOR_TIER_A)
    assert tier_b == {"subtitle", "month", "legend", "year", "caption", "summary-head", "tag"}
    # the NEW / REMOVED tags are set at the label's size: under it they are named as tags
    lay = slide()
    lay["items"][0].update(badge="NEW", badge_x=700.0, badge_w=30.0)
    lay["label_pt"] = 6.5
    seen = oracle.faults(lay, expect=ASK, also=("text_under_floor",))
    assert {f.where for f in seen} == {"label", "badge"}
    # a painter's furniture is text on the slide too (the marking strips are 6 pt today)
    strip = Box("furniture", 0, MARKING, 440.0, 2.0, 520.0, 8.0, "f:0", 6.0, "")
    seen = oracle.faults(slide(), expect=ASK, furniture=[strip], also=("text_under_floor",))
    assert [(f.kind, f.where) for f in seen] == [("text_under_floor", "furniture")]
    # RULING 9 (RE-DERIVED 2026-12-02, S0-fix, V0-09): the three sizes no 2.2 layout states
    # (the year labels', the CHANGE SUMMARY head's, the caption's) are OPTIONAL until every
    # text is held to the floor and REQUIRED then - a size that is not stated is
    # ``field_missing`` by its field, never judged in silence by this module's copy of a 2.2
    # painter's. (Unstated, the caption is still drawn as 2.2's 6-pt caption: this slide's
    # 8.5-pt strip is then more than a 6-pt caption's, which R5 names.)
    for name, role, also in (
        ("caption_pt", "caption", [("lanes_short_of_caption", "lanes")]),
        ("sum_head_pt", "summary-head", []),
    ):
        lay = slide()
        del lay[name]
        assert [(f.kind, f.where) for f in oracle.faults(lay, expect=ASK)] == also
        seen = oracle.faults(lay, expect=ASK, also=("text_under_floor",))
        assert [(f.kind, f.where) for f in seen] == [
            *also,
            ("text_under_floor", role),
            ("field_missing", name),
        ]
    lay = slide()
    del lay["year_pt"]  # 2.2's year label is 7 pt: at the floor, and still not a statement
    seen = oracle.faults(lay, expect=ASK, also=("text_under_floor",))
    assert [(f.kind, f.where) for f in seen] == [("field_missing", "year_pt")]
    assert "does not state the size of a text it draws" in seen[0].detail
    assert oracle.faults(lay, expect=ASK) == []  # optional until the floor is asked for
    # a slide that draws no data date owes no caption size, a Timeline no CHANGE SUMMARY head
    lay = timeline()["slides"][0]
    del lay["caption_pt"]
    lay["today_x"] = None
    _relegend(lay, drop="today")
    seen = oracle.faults(lay, expect=ASK, also=("text_under_floor",))
    assert [(f.kind, f.where) for f in seen] == [("lanes_short_of_caption", "lanes")]
    # the title never under 7 (D1)
    lay = slide()
    lay["title_pt"] = 6.5
    assert "title" in {f.where for f in oracle.faults(lay, also=("text_under_floor",))}


def _box_of(lay: dict[str, Any], i: int = 1) -> dict[str, Any]:
    box: dict[str, Any] = lay["summaries"][i]
    return box


CHANGE_BREAKS: dict[str, tuple[Callable[[dict[str, Any]], Any], str]] = {
    "a 2.2 pointer": (
        lambda box: box["lines"].__setitem__(-1, "+2 more in the change log"),
        "'+2 more in the change log' points at the change log, not at a slide of the deck",
    ),
    "nothing stated": (
        lambda box: [box.pop(name) for name in oracle.BOX_FIELDS],
        "the box does not state head, counts, entries, more, more_slide, more_slide_to",
    ),
    "a count that is a flag": (lambda box: box.update(head=True), "is not the Field contract's"),
    "an entry of no lines": (
        lambda box: box["entries"][0].update(n=0),
        "is not the Field contract's",
    ),
    "a line unaccounted for": (
        lambda box: box["lines"].insert(4, "and one line more"),
        "its 8 line(s) are not its head (4), its entries (2) and its pointer (1)",
    ),
    "an entry's line without its name": (
        lambda box: box["lines"].__setitem__(5, "finish +9 cal d"),
        "said to show 'Task B5' do not carry its name",
    ),
    "an entry of a row drawn elsewhere": (
        lambda box: (
            box["entries"][1].update(uid="222", name="Task B22"),
            box["lines"].__setitem__(5, "Task B22: finish +5 cal d"),
        ),
        "it shows 'Task B22' (id '222'), which is no row drawn in its own band on this slide",
    ),
    "a pointer that is not the last line": (
        lambda box: box["lines"].__setitem__(-1, "and more besides"),
        "its last line 'and more besides' is not the pointer it states: +2 more on slide 3",
    ),
    "a pointer that says another count": (
        lambda box: box["lines"].__setitem__(-1, "+5 more on slide 3"),
        "is not the pointer it states: +2 more on slide 3",
    ),
    "a pointer the box does not state": (
        lambda box: box.update(more=0, more_slide=0, more_slide_to=0, head=5),
        "it states no further entry (more 0) and still names a slide",
    ),
}


@pytest.mark.parametrize("how", sorted(CHANGE_BREAKS))
def test_mutation_a_box_that_does_not_say_what_it_shows_is_named(how: str) -> None:
    """What a CHANGE SUMMARY box STATES is held to its own lines: nothing is taken on trust."""
    lay = slide()
    break_it, words = CHANGE_BREAKS[how]
    break_it(_box_of(lay))
    assert slide_kinds(lay, "change_not_shown") == {"change_not_shown"}
    seen = oracle.faults(lay, expect=ASK, also=("change_not_shown",))
    assert all(f.where == "summary:1" for f in seen)
    assert any(words in f.detail for f in seen), [f.detail for f in seen]


def test_a_box_may_point_at_several_slides_and_a_one_line_box_points_too() -> None:
    lay = slide()
    box = _box_of(lay)
    last = "+2 more on slides 3\u20134"
    box.update(more_slide=3, more_slide_to=4, lines=[*box["lines"][:-1], last])
    assert oracle.faults(lay, expect=ASK, also=("change_not_shown",)) == []
    one = "40 items \u00b7 +6 on slide 3"
    box.update(head=0, entries=[], more=6, more_slide_to=3, lines=[one], counts=False)
    assert oracle.faults(lay, expect=ASK, also=("change_not_shown",)) == []
    box.update(lines=["40 items"])  # 2.2's pointerless form
    assert slide_kinds(lay, "change_not_shown") == {"change_not_shown"}


#: 40 letters in one word: 186.2 pt at 9 pt (no 86-pt cell holds it) and 144.8 at 7 pt, in the
#: wider of a name's two faces — the widest name column's line is 186 pt.
WORD_40 = "Electrohydrodynamicmagnetoplasmatronicsy"


def test_mutation_a_word_broken_although_the_widest_column_holds_it_is_named() -> None:
    wide = max(om.text_width(WORD_40, 7.0, face) for face in oracle.NAME_FACES)
    assert 140.0 < wide < 186.0 and om.text_width(WORD_40, 9.0, om.SANS_600) > 86.0
    lay = slide()
    lay["lanes"][0].update(name=WORD_40, lines=[WORD_40[:14], WORD_40[14:28], WORD_40[28:]])
    first, second = _chip(lay, "Flight Manifests"), _chip(lay, "Crew Life")
    first["label"] = WORD_40
    first["w"] += 120.0
    second["x"] += 120.0
    ask = dataclasses.replace(ASK, lanes=(WORD_40, "Crew Life", "Dallas"))
    assert oracle.faults(lay, expect=ask) == []  # 2.2's rule: it does not fit ITS cell at 9 pt
    assert slide_kinds(lay, "word_broken_needlessly", expect=ask) == {"word_broken_needlessly"}
    (fault,) = oracle.faults(lay, expect=ask, also=("word_broken_needlessly",))
    assert fault.where == "lane:0" and "the widest name column holds 186.0" in fault.detail
    # a word NO column holds at the floor must break, wherever
    long = WORD_40 + "andsomemoreletters"
    assert max(om.text_width(long, 7.0, face) for face in oracle.NAME_FACES) > 186.0
    lay["lanes"][0].update(name=long, lines=[long[:14], long[14:28], long[28:42], long[42:]])
    first["label"] = long
    first["w"] += 70.0
    second["x"] += 70.0
    ask = dataclasses.replace(ASK, lanes=(long, "Crew Life", "Dallas"))
    assert oracle.faults(lay, expect=ask, also=decks.SLIDE_RULES) == []
    # the mark of a later part is a word of the painted name: broken, it is named too
    lay = clean()["slides"][1]
    lay["lanes"][0]["lines"] = ["Crew Life", "(conti", "nued)"]
    seen = {f.kind for f in oracle.faults(lay, expect=ASK, also=("word_broken_needlessly",))}
    assert seen == {"lane_name_broken_word", "word_broken_needlessly"}


def test_mutation_a_slide_without_its_marking_or_its_source_line_is_named() -> None:
    ask = dataclasses.replace(ASK, marking=MARKING, source=SOURCE)
    both = ("marking_missing",)
    assert oracle.faults(slide(), expect=ask, furniture=_furniture(), also=both) == []
    seen = oracle.faults(slide(), expect=ask, furniture=_furniture(foot=False), also=both)
    assert [(f.kind, f.where) for f in seen] == [("marking_missing", "foot")]
    assert "does not stand at the foot of the slide (1 of 2 furniture line(s) carry it)" in (
        seen[0].detail
    )
    seen = oracle.faults(slide(), expect=ask, furniture=_furniture(source=False), also=both)
    assert [(f.kind, f.where) for f in seen] == [("marking_missing", "source")]
    seen = oracle.faults(slide(), expect=ask, furniture=[], also=both)
    assert [f.where for f in seen] == ["top", "foot", "source"]
    RED_SLIDE.setdefault("marking_missing", []).append("marking_missing")
    # a source line the exporter wrapped onto two lines is still the source line
    first, second = SOURCE[:20], SOURCE[20:]
    wrapped = _furniture(source=False)
    wrapped.append(Box("furniture", 2, first, 600.0, H - 24.0, 706.0, H - 17.0, "f:2", 7.0, ""))
    wrapped.append(Box("furniture", 3, second, 600.0, H - 16.0, 696.0, H - 9.0, "f:3", 7.0, ""))
    assert oracle.faults(slide(), expect=ask, furniture=wrapped, also=both) == []
    # only the marking asked for: the source is then not judged
    ask = dataclasses.replace(ASK, marking=MARKING)
    assert oracle.faults(slide(), expect=ask, furniture=_furniture(source=False), also=both) == []


def test_mutation_a_legend_row_that_wraps_although_its_next_entry_fits_is_named() -> None:
    """Ruling 13 (R7): a legend row wraps only when the next entry does not fit before the
    content's right edge, ``w - 16``. Judged by the oracle's own measure of an entry - its
    symbol cell, its text in the widest face, 9 pt of air - never by the ``w`` it states."""
    lay = slide()
    assert oracle.faults(lay, expect=ASK, also=decks.SLIDE_RULES) == []
    chip = _chip(lay, "Crew Life")
    before = lay["legend"][lay["legend"].index(chip) - 1]
    assert before["x"] + before["w"] == pytest.approx(chip["x"]) and chip["y"] == before["y"]
    advance = 13.0 + max(om.text_width("Crew Life", 7.0, f) for f in oracle.LABEL_FACES) + 9.0
    assert chip["x"] + advance < RIGHT - 300.0  # it fits its row with 300 pt to spare
    # the legend grown by a row (its rule risen, its last line's ink at the floor, the bands
    # ending under it): where R4 is satisfied, only the WRAP is wrong
    rise = 11.5
    lay.update(legend_y0=RULE - rise, lanes_y1=LANES_Y1 - rise, today_label_y=LANES_Y1 - rise + 6.3)
    scale = (LANES_Y1 - rise - LANES_Y0) / (LANES_Y1 - LANES_Y0)
    for band, box in zip(lay["lanes"], lay["summaries"], strict=True):
        for obj in (band, box):
            obj.update(y0=75.0 + (obj["y0"] - 75.0) * scale, y1=75.0 + (obj["y1"] - 75.0) * scale)
    for item in lay["items"]:
        item["y"] = 75.0 + (item["y"] - 75.0) * scale
    lay["row_h"] *= scale
    lay["bar_h"] *= scale
    low = 522.5 - 1.4  # the baseline whose ink ends at the floor
    for e in lay["legend"]:
        e["y"] = low - 11.5
    for key in lay["link_key"]:
        key["y"] = low - 11.5 + 8.0
    chip.update(x=108.0, y=low)
    lay["link_key"][0]["x"] = 420.0
    (fault,) = oracle.faults(lay, expect=ASK, also=decks.SLIDE_RULES)
    assert (fault.kind, fault.where) == ("legend_wrapped_short", f"legend:{len(lay['legend']) - 1}")
    assert "begins a new row although it fits the row of" in fault.detail
    assert "the content ends 944.0 (w - 16)" in fault.detail
    # an entry that states a huge ``w`` does not excuse the wrap (the layout's word is not read)
    before["w"] = 700.0
    assert [f.kind for f in oracle.faults(lay, expect=ASK)] == ["legend_wrapped_short"]
    # ... and a row that IS full wraps: the entry before it ends where the next does not fit
    before["w"] = advance
    filler = "Risk \u00b7 high probability " * 7
    lay["legend"].insert(-1, dict(before, kind="link", label=filler.strip(), x=before["x"]))
    lay["legend"].remove(before)
    wide = max(om.text_width(filler.strip(), 7.0, f) for f in oracle.LABEL_FACES)
    assert before["x"] + 13.0 + wide + 9.0 + advance > RIGHT > before["x"] + 13.0 + wide
    assert "legend_wrapped_short" not in {f.kind for f in oracle.faults(lay, expect=ASK)}


def test_mutation_a_legend_that_is_not_what_its_slide_draws_is_named() -> None:
    """Ruling 11: a slide's legend is exactly what that slide draws, BOTH ways - an entry for
    a kind of thing that is not on the slide is a fault, and so is a kind of thing drawn with
    no entry: shapes, the data-date line, risk entries, links, the NEW / REMOVED / prior
    marks. (2.2's Compare legend is a fixed set, and its Timeline legend keeps "Activity" and
    "Milestone" on a slide that draws neither: the rule is asked for by name.)"""
    rule = "legend_not_what_is_drawn"

    def said(lay: dict[str, Any]) -> list[str]:
        seen = oracle.faults(lay, expect=ASK, also=(rule,))
        return sorted(f.where for f in seen if f.kind == rule)

    second = clean()["slides"][1]  # slide 2: bars, a risk, the data date, a stub and a link
    kinds_of = [e["kind"] for e in second["legend"] if e["kind"] != "lane"]
    assert kinds_of == ["activity", "today", "risk-high", "link"] and said(second) == []
    # an entry for a kind of thing that is not on the slide (D4: 7 of 35 prototype slides
    # carried a risk entry with no risk on them)
    first = slide()
    _relegend(first, add=("risk-high", "Risk \u00b7 high probability"))
    assert slide_kinds(first, rule) == {rule}
    (fault,) = oracle.faults(first, expect=ASK, also=(rule,))
    assert fault.where == "legend:3" and "stands for nothing drawn on this slide" in fault.detail
    # a kind of thing drawn with no entry
    for kind in kinds_of:
        lay = clean()["slides"][1]
        _relegend(lay, drop=kind)
        assert said(lay) == [f"drawn:{kind}"], kind
    lay = clean()["slides"][1]
    lay["items"][-1]["prob"] = "low"  # a risk of another probability than the entry's
    assert said(lay) == ["drawn:risk-low", "legend:2"]
    # one entry per thing; an entry of a kind that stands for nothing a slide draws
    lay = clean()["slides"][1]
    _relegend(lay, add=("today", "Data date (11/30/26)"))
    (fault,) = [f for f in oracle.faults(lay, expect=ASK, also=(rule,)) if f.kind == rule]
    assert "is the legend's entry number 2 of the kind 'today'" in fault.detail
    lay = clean()["slides"][1]
    _relegend(lay, add=("baseline", "Baseline"))
    (fault,) = [f for f in oracle.faults(lay, expect=ASK, also=(rule,)) if f.kind == rule]
    assert "which stands for no kind of thing a slide draws" in fault.detail
    # what a COMPARE draws beside its bars: each owes its entry, and its entry owes it
    marks: dict[str, tuple[dict[str, Any], str]] = {
        "ghost": ({"ghost_milestone": False, "ghost_x0": 150.0, "ghost_x1": 152.0}, "Prior"),
        "slip": ({"arrow_x0": 150.0, "arrow_x1": 152.0, "arrow_y": 80.0}, "Slipped"),
        "pull": ({"arrow_x0": 152.0, "arrow_x1": 150.0, "arrow_y": 80.0}, "Pulled in"),
        "new": ({"badge": "NEW", "badge_x": 700.0, "badge_w": 30.0}, "NEW"),
        "removed": ({"badge": "REMOVED", "badge_x": 700.0, "badge_w": 50.0}, "REMOVED"),
        "done": ({"done": True, "done_x": 700.0}, "Complete"),
    }
    for kind, (drawn, label) in marks.items():
        lay = slide()
        lay["items"][0].update(drawn)
        assert said(lay) == [f"drawn:{kind}"], kind
        _relegend(lay, add=(kind, label))
        assert said(lay) == [], kind
        lay = slide()
        _relegend(lay, add=(kind, label))
        assert said(lay) == ["legend:3"], kind
    # a Timeline's milestone owes "Milestone"; a Compare's is one of its current shapes
    line = timeline()["slides"][0]
    line["items"][0].update(milestone=True, x1=line["items"][0]["x0"], ms=line["ms"])
    assert said(line) == ["drawn:milestone"]
    _relegend(line, add=("milestone", "Milestone"))
    assert said(line) == []
    lay = slide()
    lay["items"][0].update(milestone=True, x1=lay["items"][0]["x0"], ms=lay["ms"])
    assert said(lay) == []
    # the chips are the two chip rules', not this one's
    lay = slide()
    assert _chip(lay, "Crew Life") and said(lay) == []
    lay["legend"] = [e for e in lay["legend"] if e["kind"] != "lane"]
    assert said(lay) == []


def test_every_2_3_slide_rule_has_been_seen_red_by_its_name() -> None:
    """Runs after the twins above (file order): each opt-in kind named at least one of them."""
    assert set(RED_SLIDE) == set(oracle.OPT_IN_KINDS), set(oracle.OPT_IN_KINDS) - set(RED_SLIDE)


# ── what the page oracle reads of a deck's slide (on by default; no 2.2 layout carries it) ────


def test_a_deck_slides_header_is_judged_against_the_edge_its_deck_states() -> None:
    """S0a refused a slide that carries deck marks (only the deck can state the room they
    take). With the deck's edge it is judged — and still refused without it."""
    lay = slide()
    (refused,) = oracle.faults(lay, expect=dataclasses.replace(ASK, header_x1=None))
    assert (refused.kind, refused.where) == ("header_short_of_edge", "deck_marks")
    assert oracle.faults(lay, expect=ASK) == []
    # the widest mark of the deck is on slide 2: 92.4 pt in the mono face, ending x 944
    marks = [box for s in clean()["slides"] for _k, _t, box, _pt in decks._mark_boxes(s)]
    assert min(box[0] for box in marks) == pytest.approx(RIGHT - 92.4)
    assert ASK.header_x1 == pytest.approx(RIGHT - 92.4 - decks.MARK_GAP) and decks.MARK_GAP == 12.0
    # a subtitle broken although its next word ends left of that edge
    lay["subtitle_lines"] = ["Prior a.xlsx \u2192 current b.xlsx \u00b7", "prepared 2026-11-30"]
    (fault,) = oracle.faults(lay, expect=ASK)
    assert (fault.kind, fault.where) == ("header_short_of_edge", "subtitle")
    assert "which still fits the 825.6-pt zone (to x 839.6)" in fault.detail
    # a title that needs more than the deck's zone IS forced to break there: 118 letters are
    # 896 pt at 15 pt in the wider face — inside the page's 930-pt zone, past the deck's 825.6
    title = "Program review of the " + "integrated " * 8 + "schedule"
    head = title.rsplit(" ", 1)[0]
    assert oracle._fits(title, 15.0, oracle.TITLE_SET, 930.0)
    assert not oracle._fits(title, 15.0, oracle.TITLE_SET, 825.6)
    assert oracle._fits(head, 15.0, oracle.TITLE_SET, 825.6)
    long = dataclasses.replace(ASK, title=title)
    lay = slide()
    lay.update(title=title, title_lines=[head, "schedule"], title_y=14.0, sub_y=46.0)
    assert oracle.faults(lay, expect=long) == []
    # ... and the same break on a slide with NO marks (a one-slide deck) is nobody's: the page's
    # own zone holds the whole title on a line
    alone = copy.deepcopy(lay)
    alone["deck_marks"] = []
    (fault,) = oracle.faults(alone, expect=dataclasses.replace(long, header_x1=None))
    assert (fault.kind, fault.where) == ("header_short_of_edge", "title")
    assert "breaks before 'schedule', which still fits the 930.0-pt zone" in fault.detail
    # a header line that REACHES a mark is text on text - and (RE-DERIVED 2026-12-02, S0-fix,
    # V0-12) a line its zone does not hold: 896 pt of title in the deck's 825.6
    lay.update(title_lines=[title], title_y=24.0, sub_y=35.0)
    seen = oracle.faults(lay, expect=long)
    assert sorted(f.kind for f in seen) == ["header_short_of_edge", "text_on_text"]
    assert "a painter must squeeze it" in next(f.detail for f in seen if f.where == "title")


def test_the_header_of_every_slide_is_held_to_the_widest_mark_of_the_whole_deck() -> None:
    """D4: the header is fitted ONCE per deck. Slide 1's own widest mark is "Continues on slide
    2" (84 pt); the deck's is slide 2's "Continued from slide 1" (92.4 pt). A title line that
    breaks before a word which would pass the DECK's edge (839.6) and not slide 1's own (848)
    is forced on every slide — judged per slide it would be named on slide 1."""
    words = ["Program", "review"]
    while oracle._fits(" ".join([*words, "schedule"]), 15.0, oracle.TITLE_SET, 825.6):
        words.append("of" if len(words) % 2 else "integrated")
    head, title = " ".join(words), " ".join([*words, "schedule"])
    filler = ""
    while not oracle._fits(f"{head}{filler} schedule", 15.0, oracle.TITLE_SET, 834.0 - 0.2):
        words.pop()
        head = " ".join(words)
    while oracle._fits(f"{head}{filler}i schedule", 15.0, oracle.TITLE_SET, 834.0 - 0.2):
        filler += "i"
    head, title = f"{head}{filler}", f"{head}{filler} schedule"
    assert not oracle._fits(title, 15.0, oracle.TITLE_SET, 825.6)  # past the deck's edge
    assert oracle._fits(title, 15.0, oracle.TITLE_SET, 834.0)  # inside slide 1's own
    deck = clean()
    for lay in deck["slides"][:2]:
        lay.update(title=title, title_lines=[head, "schedule"], title_y=14.0, sub_y=46.0)
    ask = dataclasses.replace(expect(), title=title)
    assert decks.judge(deck, ask) == []
    # and a break nothing forces is named on the slide it is on, through the deck
    deck = clean()
    lines = ["Prior a.xlsx \u2192 current b.xlsx \u00b7", "prepared 2026-11-30"]
    deck["slides"][1]["subtitle_lines"] = lines
    deck["slides"][1]["deck_marks"][1]["y"] = 46.0
    (fault,) = decks.judge(deck, expect())
    assert (fault.slide, fault.kind, fault.where) == (2, "header_short_of_edge", "subtitle")
    assert "(to x 839.6)" in fault.detail


def without_ids() -> tuple[dict[str, Any], DeckExpect]:
    """The clean deck of a list that has NO Unique ID column: no item, no box entry and no
    change-log entry carries an id, and the UNIQUE ID cell of every entry shows a dash."""
    deck = clean()
    for lay in deck["slides"][:2]:
        for item in lay["items"]:
            item["uid"] = ""
        for box in lay["summaries"]:
            for entry in box["entries"]:
                entry["uid"] = ""
    for row in _log_rows(deck):
        if row["kind"] == "entry":
            row["cells"][0] = ["\u2014"]
    ask = expect()
    changes = tuple((lane, "", name, text) for lane, _uid, name, text in ask.changes or ())
    return deck, dataclasses.replace(ask, changes=changes)


def test_a_list_with_no_unique_id_column_has_a_change_log_all_the_same() -> None:
    """D5's second UNVERIFIED (every subject of the attack carried ids), settled as a rule: the
    entries are then told apart by swimlane and item name, the UNIQUE ID cell shows the dash
    the design system writes for a text that is missing — never nothing, never an id nobody
    typed."""
    deck, ask = without_ids()
    assert decks.judge(deck, ask) == []
    assert [row["cells"][0] for row in _log_rows(deck)[1:]] == [["\u2014"]] * 3
    # an id nobody typed (the row's number, say) is an entry the change log does not have
    _log_rows(deck)[1]["cells"][0] = ["7"]
    seen = decks.kinds(decks.judge(deck, ask))
    assert seen == {"change_unknown", "change_missing"}
    # and with ids in the list, a dash is not the entry's id
    deck = clean()
    _log_rows(deck)[1]["cells"][0] = ["\u2014"]
    assert decks.kinds(found(deck)) == {"change_unknown", "change_missing"}


def test_under_a_date_window_the_pointer_counts_the_swimlanes_whole_change_log() -> None:
    """D5's first UNVERIFIED, settled as a rule: a date window narrows the SLIDE, not the log
    (2.2's pin: "+N more" counts the swimlane's whole change log). An entry for a row the
    window keeps off every slide is in no box — a box shows rows drawn beside it — so it is one
    of the N its swimlane's boxes point at, and it stands on the change-log slide."""
    outside = ("Crew Life", "299", "Task B99", "finish +60 cal d (1/5/28 to 3/5/28)")
    ask = expect()
    ask = dataclasses.replace(ask, changes=(*(ask.changes or ()), outside))
    assert ("Crew Life", "Task B99") not in ask.rows  # the window left the row off the list
    # the deck that forgets it: the change log's entry is nowhere
    (fault,) = decks.judge(clean(), ask)
    assert fault.kind == "change_missing" and "'Task B99' (id '299')" in fault.detail
    # the deck that keeps it: on the change-log slide, counted by a pointer and by its group
    deck = clean()
    rows = _log_rows(deck)
    extra = copy.deepcopy(rows[-1])
    extra.update(y=rows[-1]["y"] + 8.75, cells=[["299"], ["Task B99"], [outside[3]]])
    rows.append(extra)
    rows[0].update(more=4, lines=["Crew Life", "4 more than its box holds (slides 1\u20132)"])
    box = deck["slides"][0]["summaries"][1]
    box.update(more=3, lines=[*box["lines"][:-1], "+3 more on slide 3"])
    assert decks.judge(deck, ask) == []
    # ... and a box cannot claim to SHOW it: the row is not drawn beside it
    box["entries"].append({"uid": "299", "name": "Task B99", "n": 1})
    box.update(
        more=2, lines=[*box["lines"][:-1], "Task B99: finish +60 cal d", "+2 more on slide 3"]
    )
    del rows[-1]
    rows[0].update(more=3, lines=["Crew Life", "3 more than its box holds (slides 1\u20132)"])
    seen = decks.judge(deck, ask)
    assert decks.kinds(seen) == {"change_not_shown"}
    assert "which is no row drawn in its own band on this slide" in seen[0].detail


def test_every_slide_of_a_deck_is_held_to_the_page_that_was_asked_for() -> None:
    """R1 through the deck: the page each LIST slide says it is on is the page that was asked
    for — and the deck's own ``page_size``, by name."""
    seen = decks.judge(clean(), dataclasses.replace(expect(), page="11x17"))
    assert [(f.slide, f.kind) for f in seen] == [
        (1, "page_not_asked"),
        (2, "page_not_asked"),
        (0, "page_size_differs"),
    ]
    assert seen[0].detail == "the layout says 960 x 540; 1224 x 792 was asked for"
    with pytest.raises(ValueError, match="no page an ask can name"):
        decks.judge(clean(), dataclasses.replace(expect(), page="A4"))


def test_the_deck_rules_judge_an_11_x_17_deck_as_they_judge_a_16_9_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Ruling 3: the 16:9 furniture and margins on a 1224 x 792 pt sheet, sizes in slide points.
    The same list built by the same hand on that page, at 13 pt (a row is 19.5 pt, so the
    40-row swimlane still splits): the deck is clean, the same breaks are the same faults, and
    it is not the 16:9 deck. The deck oracle has no page constant of its own to be wrong."""
    w, h = oracle.PAGES["11x17"]
    page = {"PAGE": "11x17", "W": w, "H": h, "RIGHT": w - 16.0, "RULE": h - 36.0}
    for name, value in (page | {"LANES_Y1": h - 36.0 - 8.5}).items():
        monkeypatch.setattr(sys.modules[__name__], name, value)
    plan = next_fit(13.0)
    assert plan == [[("A", 0, 12), ("B", 0, 21)], [("B", 21, 19), ("C", 0, 12)]]
    deck = build(plan, label=13.0)
    assert [(lay["w"], lay["h"], lay["page_size"]) for lay in deck["slides"]] == [
        (1224.0, 792.0, "11x17")
    ] * 3
    assert found(deck) == [] and deck["page_size"] == "11x17" and deck["other_page"] is None
    assert [ln["kind"] for lay in deck["slides"][:2] for ln in lay["links"]] == [
        "stub-out",
        "stub-in",
        "FS",
    ]
    # a row dropped, a split that leaves room, a floor of 6: named as on the smaller page
    gone = build(plan, label=13.0)
    assert gone["slides"][1]["items"].pop(5)["name"] == "Task B27"
    assert kinds(gone) == {"row_missing"}
    loose = [[("A", 0, 12), ("B", 0, 18)], [("B", 18, 22)], [("C", 0, 12)]]
    line = expect(compare=False, links=False)
    seen = found(build(loose, label=13.0, compare=False, links=False), line)
    assert [(f.slide, f.kind) for f in seen] == [(1, "count_not_tight")]
    assert "the bands of slide 1 leave 75.5 pt" in seen[0].detail
    assert next_fit(6.0) == [[("A", 0, 12), ("B", 0, 40), ("C", 0, 12)]]  # one slide here
    small = found(build(next_fit(6.0), label=6.0, compare=False, links=False), line)
    assert decks.kinds(small) == {"text_under_floor"} and {f.where for f in small} == {"label"}
    # ... and it is not the deck a 16:9 ask is owed
    seen = decks.judge(deck, dataclasses.replace(expect(), page="16x9"))
    assert decks.by_kind(seen) == {"page_not_asked": 2, "page_size_differs": 1}


def test_a_band_is_never_counted_shorter_than_its_name() -> None:
    """The count's arithmetic: a band is its rows at the least pitch and its pads — and never
    less than its NAME needs. Dallas (12 rows: 158 pt) is named behind 288 pt of room; the same
    swimlane under a name of twenty lines at 12 pt (289 pt) is not: it would not fit there."""
    deck, ask = a_swimlane_that_starts_a_slide_with_room_before_it()
    assert [f.slide for f in decks.judge(deck, ask)] == [1, 2, 3]
    long = " ".join(["Dallas"] * 20)
    band = deck["slides"][3]["lanes"][0]
    band.update(name=long, lines=["Dallas"] * 20, name_pt=12.0)
    chip = deck["slides"][3]["legend"][-1]
    assert chip["label"] == "Dallas"
    chip.update(label=long, w=13.0 + om.text_width(long, 7.0, om.SANS_400) + 9.0)
    rows = tuple((long if lane == "Dallas" else lane, name) for lane, name in ask.rows)
    ask = dataclasses.replace(ask, rows=rows, risks=((long, RISK[1]),))
    seen = decks.judge(deck, ask)
    assert [(f.slide, f.kind) for f in seen] == [(1, "count_not_tight"), (2, "count_not_tight")]
    probe = decks._Band(4, 0, long, band, band["y0"], band["y1"])
    assert decks._name_block(probe) == pytest.approx(20 * 1.2 * 12.0 + 1.0)
    assert decks._least(deck["slides"][3], probe, 12.75) == pytest.approx(289.0)


def test_a_deck_mark_and_a_key_line_are_as_wide_as_the_widest_face_a_painter_sets_them_in() -> None:
    """A text 2.3 adds is sized for every painter: a mark in LODESTAR's mono face and the
    exporters' Helvetica, a key line in IBM Plex Sans and Helvetica — whichever is wider."""
    lay = slide()
    caps = "WWWW MMMM WWWW"  # wide in Helvetica (W 944, M 833 units), 600 a glyph in the mono face
    lay["deck_marks"][0]["lines"] = [caps]
    lay["link_key"][0]["lines"] = ["1  FLIGHT MANIFESTS \u00b7 TASK A2 TO SLIDE 2 (FS)"]
    boxes = {(t.role, t.n): t for t in oracle.text_boxes(lay)}
    mark, key = boxes[("deck-mark", 0)], boxes[("link-key", 0)]
    mono, helv = (om.text_width(caps, 7.0, face) for face in oracle.MARK_FACES)
    assert helv > mono + 10.0 and mark.x1 - mark.x0 == pytest.approx(helv)
    plex, helv = (om.text_width(key.text, 7.0, face) for face in oracle.LABEL_FACES)
    assert helv > plex + 5.0 and key.x1 - key.x0 == pytest.approx(helv)


def test_a_deck_mark_and_a_key_line_are_texts_of_the_slide() -> None:
    lay = slide()
    boxes = {(t.role, t.n): t for t in oracle.text_boxes(lay)}
    tag, note, key = boxes[("deck-mark", 0)], boxes[("deck-mark", 1)], boxes[("link-key", 0)]
    assert (tag.text, tag.x1, tag.y1) == ("slide 1 of 3", RIGHT, pytest.approx(24.0 + 1.4))
    assert note.x1 - note.x0 == pytest.approx(20 * 4.2)  # 20 letters, the mono face, 7 pt
    assert key.y0 == pytest.approx(RULE + 17.0 - 5.6) and key.x0 == 108.0
    # a mark over the title is text on text; a mark off the page is off the slide
    lay["deck_marks"][0].update(x=120.0, anchor="start")
    assert {f.kind for f in oracle.faults(lay, expect=ASK)} == {"text_on_text"}
    lay = slide()
    lay["deck_marks"][0]["x"] = W + 20.0
    assert "off_slide" in {f.kind for f in oracle.faults(lay, expect=ASK)}
    # a mark that does not state its size is refused, like any size
    lay = slide()
    del lay["deck_marks"][1]["size"]
    assert [(f.kind, f.where) for f in oracle.faults(lay, expect=ASK)] == [
        ("field_missing", "deck_marks[1].size")
    ]
    # a key line stands in the legend's zone: above its rule it is named like an entry, and it
    # counts toward the legend's lowest ink (R4)
    lay = slide()
    lay["link_key"][0]["y"] = RULE + 3.0
    assert "legend_above_rule" in {f.kind for f in oracle.faults(lay, expect=ASK)}
    lay = slide()
    assert oracle.scene(lay).legend_low == pytest.approx(RULE + 17.0 + 1.4)
    lay["link_key"][0]["y"] = RULE + 21.0
    assert {f.kind for f in oracle.faults(lay, expect=ASK)} == {"legend_not_at_foot"}
    lay = slide()
    del lay["link_key"][0]["size"]
    assert [f.where for f in oracle.faults(lay, expect=ASK)] == ["link_key[0].size"]


def test_a_legend_entry_may_wrap_and_its_lines_must_spell_it() -> None:
    """D7: an entry wider than a row WRAPS (it used to shrink the whole legend to 2 pt) - and
    (ruling 13) only then: an entry its row holds whole is not broken into lines."""
    lay = slide()
    lay["link_key"] = []
    lay["links"] = []
    _relegend(lay, drop="link")  # no link is drawn on this twin: no "Logic link" entry
    # the swimlane "Crew Life" under a name no legend row holds whole (199 characters)
    long, half = " ".join(["Crew Life"] * 20), " ".join(["Crew Life"] * 10)
    entry = _chip(lay, "Crew Life")
    at = lay["legend"].index(entry)
    wide = max(om.text_width(long, 7.0, face) for face in oracle.LABEL_FACES)
    assert entry["x"] + oracle.LEGEND_TEXT_DX + wide > RIGHT > entry["x"] + 13.0 + wide / 2
    lay["lanes"][1].update(name=long, lines=["Crew Life"] * 20)
    entry.update(label=long, lines=[half, half])
    ask = dataclasses.replace(ASK, lanes=("Flight Manifests", long, "Dallas"))
    # two rows of 7 pt, 11.5 pt apart: the legend grows UPWARD by a row — its rule rises, its
    # last line's ink still ends at the floor (522.5)
    rise = 11.5 - (522.5 - (RULE + 9.0 + 1.4))
    lay.update(legend_y0=RULE - rise, lanes_y1=LANES_Y1 - rise, today_label_y=LANES_Y1 - rise + 6.3)
    for e in lay["legend"]:
        e["y"] -= rise
    for band, box in zip(lay["lanes"], lay["summaries"], strict=True):
        scale = (LANES_Y1 - rise - LANES_Y0) / (LANES_Y1 - LANES_Y0)
        for obj in (band, box):
            obj.update(y0=75.0 + (obj["y0"] - 75.0) * scale, y1=75.0 + (obj["y1"] - 75.0) * scale)
    for item in lay["items"]:
        item["y"] = 75.0 + (item["y"] - 75.0) * scale
    lay["row_h"] *= scale
    lay["bar_h"] *= scale
    assert oracle.faults(lay, expect=ask, also=decks.SLIDE_RULES) == []
    texts = [t for t in oracle.text_boxes(lay) if t.owner == f"legend:{at}"]
    assert [t.text for t in texts] == [half, half]
    assert texts[1].y0 - texts[0].y0 == pytest.approx(7.0 + oracle.LEGEND_ROW_GAP)
    entry["lines"] = [half, half[:-3] + "L."]
    assert {f.kind for f in oracle.faults(lay, expect=ask)} == {"legend_lane_cut"}
    # RULING 13: an entry that its row holds whole is not broken into lines ("Flight
    # Manifests" on two lines would end x 360 of 944) ...
    entry["lines"] = [half, half]
    short = _chip(lay, "Flight Manifests")
    short["lines"] = ["Flight", "Manifests"]
    (fault,) = oracle.faults(lay, expect=ask, also=decks.SLIDE_RULES)
    assert (fault.kind, fault.where) == ("legend_wrapped_short", f"legend:{at - 1}")
    assert "is broken into 2 lines although its row holds it whole" in fault.detail


def test_a_later_parts_lines_spell_its_name_and_then_its_mark() -> None:
    lay = clean()["slides"][1]
    assert lay["lanes"][0]["name"] == "Crew Life" and oracle.faults(lay, expect=ASK) == []
    lay["lanes"][0]["lines"] = ["Crew Life"]  # the mark stated and not painted
    (fault,) = oracle.faults(lay, expect=ASK)
    assert fault.kind == "lane_name_cut" and "is not 'Crew Life (continued)'" in fault.detail
    lay["lanes"][0].update(lines=["Crew Life (continued)"], name_pt=7.0)  # one line, at the floor
    assert oracle.faults(lay, expect=ASK) == []
    # the mark INSIDE the name is the prototype's mistake: the swimlane is then another one
    lay = clean()["slides"][1]
    lay["lanes"][0].update(name="Crew Life (continued)", mark="")
    assert "legend_chip_missing" in {
        f.kind for f in oracle.faults(lay, expect=ASK, also=("legend_chip_missing",))
    }


def test_mutation_a_risk_or_a_link_that_is_asked_for_and_not_drawn_is_named() -> None:
    """D9: the 2.2 oracle was blind to both — every risk, or every link, removed from a slide
    was 0 faults. ``Expect`` now carries them (the population fills them: stage S0c)."""
    lay = clean()["slides"][1]
    link = ("k-B22", "k-C1", "FS")
    ask = dataclasses.replace(ASK, risks=(RISK,), links=(link,))
    assert oracle.faults(lay, expect=ask) == []
    gone = copy.deepcopy(lay)
    gone["items"] = [item for item in gone["items"] if item["kind"] != "risk"]
    gone["legend"] = [e for e in gone["legend"] if e["kind"] != "risk-high"]
    (fault,) = oracle.faults(gone, expect=ask)
    assert fault.kind == "risk_missing" and "the risk 'Vendor late' of 'Dallas'" in fault.detail
    assert oracle.faults(gone, expect=ASK) == []  # ... which only the register can tell
    # drawn as a TASK it is not drawn as a risk; named in 2.2's left-off list it is accounted for
    task = copy.deepcopy(lay)
    task["items"][-1].update(kind="item")
    assert [f.kind for f in oracle.faults(task, expect=ask)] == ["risk_missing"]
    gone["left_off"] = ["risk: Dallas \u00b7 Vendor late (8/1/27, row 2)"]
    assert oracle.faults(gone, expect=ask) == []
    # a link: drawn, or one note per link not drawn
    unlinked = copy.deepcopy(lay)
    unlinked["links"] = [ln for ln in unlinked["links"] if ln["kind"] != "FS"]
    _relegend(unlinked, drop="link")
    (fault,) = oracle.faults(unlinked, expect=ask)
    assert fault.kind == "link_missing" and "both its ends are drawn on the slide" in fault.detail
    # RE-DERIVED 2026-12-02 (S0-fix, V0-01): a NOTE does not stand for a link whose two ends
    # are drawn on the slide (this test passed exactly that until V0 dropped a link with one)
    note = "logic link \u2026 is not drawn \u2014 its finish is outside the date window."
    unlinked["link_notes"] = [note]
    (fault,) = oracle.faults(unlinked, expect=ask)
    assert fault.kind == "link_missing" and "a note does not stand for it" in fault.detail
    # ... a link with an END that is not on the slide is not drawn, and has its one note
    off = dataclasses.replace(ASK, risks=(RISK,), links=(("k-A2", "k-C1", "FS"),))
    assert oracle.faults(unlinked, expect=off) == []
    unlinked["link_notes"] = []
    (fault,) = oracle.faults(unlinked, expect=off)
    assert fault.kind == "link_missing" and "1 link(s) are not drawn and 0 note(s)" in fault.detail
    # ... and so is one whose end's own date lies outside the operator's DATE WINDOW: the
    # successor starts 2027-03-01, the window opens a month later
    unlinked["link_notes"] = [note]
    for item in unlinked["items"]:
        item.update(start="2027-03-01", finish="2027-03-20")
    windowed = dataclasses.replace(ask, window=("2027-04-01", "2027-12-31"))
    assert oracle.faults(unlinked, expect=windowed) == []
    inside = dataclasses.replace(ask, window=("2027-02-01", "2027-12-31"))
    assert [f.kind for f in oracle.faults(unlinked, expect=inside)] == ["link_missing"]


# ── the instruments' own pins ─────────────────────────────────────────────────────────────────


def test_the_deck_oracle_shares_no_code_with_the_layout_it_judges() -> None:
    """Independence, structurally: the deck oracle imports the page oracle and nothing of the
    product; the page oracle imports the advance tables and nothing else of it."""
    tree = ast.parse(Path(decks.__file__).read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            imported.add(node.module or "")
        elif isinstance(node, ast.Import):
            imported |= {alias.name for alias in node.names}
    assert {m for m in imported if not m.startswith("reports")} <= {
        "__future__",
        "math",
        "os",
        "re",
        "collections",
        "collections.abc",
        "dataclasses",
        "itertools",
        "typing",
    }
    assert {m for m in imported if m.startswith("reports")} == {
        "reports",
        "reports.page_space_oracle",
    }


def test_the_oracles_copies_of_the_contracts_numbers() -> None:
    """The ladder, the pitch, a band's furniture and the deck's words are this module's own
    copies, written from the contract. Where the layout already states one, it is pinned."""
    assert tuple(7.0 + 0.5 * i for i in range(15)) == decks.LADDER
    assert decks.LADDER[-1] == 14.0
    assert decks.PITCH_F == 1.5 and (decks.LANE_PAD, decks.LANE_GAP) == (2.5, 2.0)
    assert decks.COLUMNS is oracle.NAME_COLUMNS
    assert oracle.NAME_COLUMNS == product_layout.GUTTERS
    assert (product_layout.LANE_PAD, product_layout.LANE_GAP) == (decks.LANE_PAD, decks.LANE_GAP)
    assert oracle.LEGEND_ROW_GAP == product_layout.LEGEND_ROW_GAP
    assert oracle.NAME_FACES == product_layout.NAME_FACES
    assert oracle.NAME_WRAP_INSET == product_layout.NAME_INSET - product_layout.NAME_CELL_INSET
    assert decks.MARK_TEXT == {
        "slide": "slide {k} of {n}",
        "continues": "Continues on slide {k}",
        "continued-from": "Continued from slide {k}",
    }
    assert (decks.PART_MARK, decks.LOG_TITLE, decks.NO_ID) == (
        "(continued)",
        "Change log (continued)",
        "\u2014",
    )
    assert decks.LOG_PITCH == 1.25 and oracle.BOX_FIELDS == (
        "head",
        "counts",
        "entries",
        "more",
        "more_slide",
        "more_slide_to",
    )


# ══ THE POPULATION'S DECKS (ADR-0546, D9 "the population" — stage S0c) ═════════════════════════
#
# Everything above judges decks built BY HAND. From here down the same two oracles judge the
# decks the PRODUCT draws of the population (``page_space_population``): the 648 lists LODESTAR
# 2.2 was proven on and those appended for what a deck must get right — at BOTH pages, through
# the one adapter that asks for a deck the way the operator does (``pop.build_deck``).
#
# No layout draws a deck when this is written, so every test that needs one is switched off by
# ONE line per layout stage — a module fixture's ``pytest.skip`` — and the stage that makes its
# part exist deletes that line and nothing else (``check_instruments.py`` reads the commits).
#
#   s2b  the Timeline decks: rows and risks once, one time scale, the count      (S2b)
#   s2c  the same of the Compare decks                                           (S2c)
#   s2d  the name floor, whole words, legend chips and wraps                     (S2d)
#   s2e  the slide tag, the notes, the continued marks                           (S2e)
#   s2f  links whole or stubbed                                                  (S2f)
#   s2g  every year labelled                                                     (S2g)
#   s2h  the change log complete                                                 (S2h)
#   s2i  every text at the floor (tier B) — and, last, NO fault of any kind      (S2i)
#
# WHAT IS BUILT. By default the decks of a SAMPLE — every appended case and every 11th of the
# first 324 of each kind (every profile) — and the minimal-count sweep (105 pinned plans a deck)
# on ONE paginating deck of each kind. ``LODESTAR_DECK_POPULATION=full`` builds every case's
# deck; ``LODESTAR_DECK_SWEEP=full`` sweeps every paginating deck. A layout stage's own proof
# is the full run of both; the default keeps this module and the page-space module together
# under about five minutes.

CASE_KINDS = ("timeline", "compare")
DECK_PAGES = ("16x9", "11x17")
#: The stage that first draws each kind of deck — and so owes what a PLANNER owes of it.
PLANNER = {"timeline": "S2b", "compare": "S2c"}

#: WHO OWES WHAT. Every fault either oracle can name on a deck is owed by exactly ONE layout
#: stage — the one whose proof turns it green (the contract's stage plan; S0b's table). The
#: planner's are owed by S2b on a Timeline deck and by S2c on a Compare deck: the rules every
#: slide of LODESTAR 2.2 keeps (a deck's slides keep them from the first deck on), and the
#: deck's own rows, time scale and count. Three kinds are split by WHERE the fault stands
#: (:func:`owed_as`); any fault on a change-log slide is S2h's, whatever its kind.
OWES: dict[str, tuple[str, ...]] = {
    "planner": (
        "off_slide",
        "shape_off_slide",
        "shape_outside_band",
        "text_on_text",
        "label_on_glyph",
        "lane_line_outside_gutter",
        "lane_block_outside_band",
        "lane_name_cut",
        "lane_name_broken_word",
        "band_below_legend",
        "bands_overlap",
        "legend_above_rule",
        "legend_lane_cut",
        "label_cut",
        "ellipsis",
        "summary_outside_box",
        "today_line_on_label",
        "today_line_on_text",
        "item_missing",
        "lane_not_operators",
        "title_cut",
        "label_row_shared",
        "label_far_under_shape",
        "marker_on_text",
        "caption_on_legend",
        "page_not_asked",
        "content_right",
        "chart_meets_summary",
        "legend_not_at_foot",
        "lanes_short_of_caption",
        "risk_missing",
        "row_missing",
        "row_twice",
        "row_unknown",
        "time_scale_differs",
        "name_column_differs",
        "label_size_differs",
        "page_size_differs",
        "lane_identity",
        "chip_colour",
        "squeeze_needed",
        "rows_too_close",
        "count_not_tight",
    ),
    # the name floor and the no-broken-word column, the legend, the packer's narrow gap repair
    # - and (rulings 11, 13 and 17) a legend that is exactly what its slide draws, wrapped
    # only where its next entry does not fit
    "S2d": (
        "word_broken_needlessly",
        "legend_chip_missing",
        "label_not_by_own_shape",
        "legend_not_what_is_drawn",
        "legend_wrapped_short",
    ),
    "S2e": (
        "continuation_note_wrong",
        "part_mark_wrong",
        "parts_broken",
        "title_size_differs",
        "subtitle_size_differs",
        "header_short_of_edge",
    ),
    "S2f": (
        "link_not_shown",
        "link_shown_twice",
        "link_half_shown",
        "stub_misplaced",
        "stub_key_wrong",
        "link_not_asked",
        "link_note_wrong",
        "link_missing",
    ),
    "S2g": ("year_label_missing",),
    "S2h": (
        "change_missing",
        "change_twice",
        "change_unknown",
        "change_misstated",
        "pointer_wrong",
        "counts_not_once",
        "log_cell",
        "log_rows",
        "log_group",
        "slide_order",
        "change_not_shown",
    ),
}
#: The kinds split by where the fault stands, the count's five over the ladder (judged by
#: ``minimal_faults`` on the sweep sample — the planner's), and the one no layout stage owes
#: (a painter's proof feeds it: S3d / S3e).
SPLIT = ("text_under_floor", "field_missing", "slide_tag_wrong")
SWEPT = (
    "count_not_minimal",
    "label_not_largest",
    "column_not_narrowest",
    "pin_not_kept",
    "floor_plan_faulty",
)
PAINTERS = ("marking_missing",)
#: Which stage owes a text under the floor, by the text's ROLE (tier A; every other role is
#: tier B, the raise: S2i).
FLOOR_OWED = {
    "label": "planner",
    "badge": "planner",
    "lane-name": "S2d",
    "deck-mark": "S2e",
    "link-key": "S2f",
    "summary": "S2h",
}
LOG_SLIDE = "on a change-log slide"
#: The slide rules whose subject is a TEXT, named in the fault's own words (``role:n 'text'``).
#: When every text of such a fault is a YEAR label it is S2g's — which year is written, and
#: where, is that stage's rule — and when every one is a LEGEND entry it is S2d's (a long
#: entry wraps there). LODESTAR 2.2 draws a 500-character chip off the slide at 2 pt, and the
#: labels of year bands between 18 and 20 pt wide on each other (a label is 20 pt of ink): the
#: appended cases reach both, and neither is a planner's to mend.
TEXT_KINDS = ("off_slide", "text_on_text", "today_line_on_text", "marker_on_text")
ROLE_OWED = {"year": "S2g", "legend": "S2d"}
_ROLE = re.compile(r"(?:^|\| |through )([a-z][a-z-]*):\d+ ")
#: A case whose deck could not be built at all (the seam raised, or gave none): its planner's.
NOT_BUILT = "deck not built"
#: The names each stage's family asserts — a fault's kind, or one of a split kind's parts.
NAMES: dict[str, tuple[str, ...]] = {
    "planner": (
        *OWES["planner"],
        "text_under_floor[label]",
        "text_under_floor[badge]",
        "field_missing",
        "slide_tag_wrong[slide]",
        NOT_BUILT,
    ),
    "S2d": (
        *OWES["S2d"],
        "text_under_floor[lane-name]",
        *(f"{kind}[legend]" for kind in TEXT_KINDS),
    ),
    "S2e": (*OWES["S2e"], "slide_tag_wrong", "text_under_floor[deck-mark]", "field_missing[marks]"),
    "S2f": (*OWES["S2f"], "text_under_floor[link-key]", "field_missing[link_key]"),
    "S2g": (*OWES["S2g"], *(f"{kind}[year]" for kind in TEXT_KINDS)),
    "S2h": (*OWES["S2h"], "text_under_floor[summary]", LOG_SLIDE),
    "S2i": ("text_under_floor[tier B]", "field_missing[sizes]"),
}
UNOWED = "owed by no stage"


def owed_as(fault: DeckFault, log: Collection[int], kind: str) -> tuple[str, str]:
    """``(stage, name)``: the layout stage whose proof turns ``fault`` green, and the name
    that stage's family asserts it under. ``log`` are the numbers of the deck's change-log
    slides; ``kind`` says whose deck it is (``timeline`` | ``compare``). A fault of a text
    (:data:`TEXT_KINDS`) between year labels alone, or of legend entries alone, is the stage's
    that sets them. A kind nobody was given comes back as :data:`UNOWED` — the census below
    fails on it by name, and the last family ("no fault of any kind") is red wherever it
    stands."""
    planner = PLANNER[kind]
    if fault.slide in log:
        return "S2h", LOG_SLIDE
    where = fault.where
    if fault.kind == "text_under_floor":
        if where not in FLOOR_OWED:
            return "S2i", "text_under_floor[tier B]"
        stage = FLOOR_OWED[where]
        return (planner if stage == "planner" else stage), f"text_under_floor[{where}]"
    if fault.kind == "field_missing":
        if where.startswith("deck_marks") or re.fullmatch(r"lanes\[\d+\]\.(mark|part|more)", where):
            return "S2e", "field_missing[marks]"
        if where.startswith("link_key"):
            return "S2f", "field_missing[link_key]"
        if where in ("year_pt", "sum_head_pt", "caption_pt"):
            return "S2i", "field_missing[sizes]"
        return planner, "field_missing"
    if fault.kind == "slide_tag_wrong":
        return (planner, "slide_tag_wrong[slide]") if where == "slide" else ("S2e", fault.kind)
    if fault.kind in TEXT_KINDS:
        roles = set(_ROLE.findall(fault.detail))
        for role, stage in ROLE_OWED.items():
            if roles == {role}:
                return stage, f"{fault.kind}[{role}]"
    for stage, owed in OWES.items():
        if fault.kind in owed:
            return (planner if stage == "planner" else stage), fault.kind
    return UNOWED, fault.kind


def other_page_faults(n16: int, said16: Any, n11: int, said11: Any) -> list[DeckFault]:
    """Ruling 10 (``other_page_wrong``): what the OTHER page would take. A 16:9 deck of more
    than one slide says ``["11x17", n]`` with ``n`` the slide count of the SAME list's 11 x 17
    deck (``n16`` / ``n11``: how many slides each deck has; ``said16`` / ``said11``: each
    deck's ``other_page``); a one-slide 16:9 deck and every 11 x 17 deck say ``None``. A deck
    that does not state the field says nothing true: a fault, never a pass."""
    out: list[DeckFault] = []
    want = ("11x17", n11) if n16 > 1 else None
    got = tuple(said16) if isinstance(said16, (list, tuple)) else said16
    if got != want or (isinstance(got, tuple) and type(got[1]) is not int):
        detail = f"the 16:9 deck has {n16} slide(s) and says other_page {said16!r}; the same"
        detail += (
            f" list's 11 x 17 deck has {n11}: it owes {None if want is None else list(want)!r}"
        )
        out.append(DeckFault(0, "other_page_wrong", "16x9", detail))
    if said11 is not None:
        detail = f"the 11 x 17 deck says other_page {said11!r}: only a 16:9 deck that spills"
        out.append(DeckFault(0, "other_page_wrong", "11x17", f"{detail} says what 11 x 17 takes"))
    return out


_UNSAID = "(not stated)"


def _stands_in(marker: Any, band: Mapping[str, Any]) -> bool:
    """Whether the data-date marker (a slide's ``today_x``; ``None``: not drawn) stands in a
    year band. A band that does not state its two edges holds nothing."""
    x0, x1 = band.get("x0"), band.get("x1")
    if marker is None or x0 is None or x1 is None:
        return False
    return bool(x0 <= marker <= x1)


def deck_facts(deck: Mapping[str, Any]) -> dict[str, Any]:
    """What a population test asks of a deck beyond its faults, read off its JSON and kept in
    place of it (a deck is hundreds of kilobytes; a population is hundreds of decks)."""
    slides = list(deck.get("slides", ()))
    lists = [s for s in slides if s.get("kind") == "list"]
    bands = [[b.get("name") for b in s.get("lanes", ())] for s in lists]
    links = Counter(str(ln.get("kind")) for s in lists for ln in s.get("links", ()))
    stubs = links["stub-out"] + links["stub-in"]
    years = [list(s.get("years", ())) for s in lists]
    bare = [y for y in (years[0] if years else ()) if y.get("label_x") is None]
    marker = lists[0].get("today_x") if lists else None
    lines = [len(b.get("lines", ())) for s in lists for b in s.get("lanes", ())]
    return {
        "slides": len(slides),
        "lists": len(lists),
        "logs": len(slides) - len(lists),
        "label_pt": deck.get("label_pt"),
        "other_page": deck.get("other_page", _UNSAID),
        "splits": sum(1 for a, b in pairwise(bands) if a and b and a[-1] == b[0]),
        "bands": len(lines),
        "two-line names": sum(1 for n in lines if n >= 2),
        "stub-out": links["stub-out"],
        "stub-in": links["stub-in"],
        "whole links": sum(links.values()) - stubs,
        "key lines": sum(len(s.get("link_key", ())) for s in lists),
        "marks": sum(len(s.get("deck_marks", ())) for s in slides),
        "years": len(years[0]) if years else 0,
        "bare years": len(bare),
        "bare years off the marker": sum(1 for y in bare if not _stands_in(marker, y)),
        "wrapped chips": sum(
            1
            for s in lists
            for e in s.get("legend", ())
            if e.get("kind") == "lane" and len(e.get("lines") or ()) >= 2
        ),
        "boxes that point": sum(
            1 for s in lists for box in s.get("summaries", ()) if (box.get("more") or 0) > 0
        ),
    }


@dataclasses.dataclass(frozen=True)
class Judged:
    """One population deck, judged: its case and page, :func:`deck_facts`, and every fault
    under the ``(stage, name)`` that owes it (:func:`owed_as`)."""

    case: pop.Case
    page: str
    facts: Mapping[str, Any]
    owed: Mapping[tuple[str, str], tuple[DeckFault, ...]]

    @property
    def faults(self) -> list[DeckFault]:
        return [f for found in self.owed.values() for f in found]


def judge_deck(case: pop.Case, page: str, deck: Mapping[str, Any], ask: DeckExpect) -> Judged:
    numbered = enumerate(deck.get("slides", ()), start=1)
    log = {k for k, s in numbered if s.get("kind") == "log"}
    owed: dict[tuple[str, str], list[DeckFault]] = {}
    for fault in decks.judge(deck, ask):
        owed.setdefault(owed_as(fault, log, case.kind), []).append(fault)
    return Judged(case, page, deck_facts(deck), {k: tuple(v) for k, v in owed.items()})


def judge_case(case: pop.Case, page: str) -> Judged:
    """``case``'s deck on ``page``, built by the adapter and judged. A case that cannot be
    built is ONE fault its planner owes (:data:`NOT_BUILT`, with what was raised) and a deck
    of no slides — so that one list the product will not lay out is named, and does not cost
    every other deck of the population its verdict."""
    try:
        deck, ask = pop.deck(case, page)
    except Exception as failed:
        detail = f"{type(failed).__name__}: {failed}"[:400]
        fault = DeckFault(0, "deck_not_built", case.ident, detail)
        return Judged(case, page, deck_facts({}), {(PLANNER[case.kind], NOT_BUILT): (fault,)})
    return judge_deck(case, page, deck, ask)


@cache
def judged(kind: str, page: str) -> tuple[Judged, ...]:
    """Every deck of ``kind`` the run builds (``pop.deck_cases``), on ``page``, judged ONCE."""
    return tuple(judge_case(case, page) for case in pop.deck_cases(kind))


def _hits(kind: str, page: str, stage: str, name: str) -> list[tuple[str, DeckFault]]:
    return [(j.case.ident, f) for j in judged(kind, page) for f in j.owed.get((stage, name), ())]


def _deck_report(hits: Sequence[tuple[str, DeckFault]], total: int) -> str:
    by_deck = sorted({ident for ident, _f in hits})
    said = decks.by_kind(f for _i, f in hits)
    lines = [f"{len(hits)} fault(s) on {len(by_deck)} of {total} decks: {said}"]
    seen: Counter[str] = Counter()
    for ident, fault in hits:
        seen[fault.kind] += 1
        if seen[fault.kind] <= 3:
            lines.append(f"  {ident}: {fault}")
    return "\n".join(lines)


def _none(kind: str, page: str, stage: str, name: str) -> None:
    hits = _hits(kind, page, stage, name)
    assert not hits, _deck_report(hits, len(judged(kind, page)))


def _family(stage: str) -> list[Any]:
    return [
        pytest.param(kind, page, name, id=f"{kind}-{page}-{name}")
        for kind in CASE_KINDS
        for page in DECK_PAGES
        for name in NAMES[stage]
    ]


# ── the eight lines: what each layout stage switches on ───────────────────────────────────────


@pytest.fixture(scope="module")
def s2b() -> str:
    """S2b's ONE line: the Timeline decks — rows and risks once, one time scale, the count."""
    pytest.skip("LODESTAR 2.3: deleted by S2b when onepager_deck draws the Timeline decks")
    return "S2b"


@pytest.fixture(scope="module")
def s2c() -> str:
    """S2c's ONE line: the same of the Compare decks."""
    pytest.skip("LODESTAR 2.3: deleted by S2c when onepager_compare_deck draws the Compare decks")
    return "S2c"


@pytest.fixture(scope="module")
def s2d() -> str:
    """S2d's ONE line: the name floor, whole words, legend chips and wraps."""
    pytest.skip("LODESTAR 2.3: deleted by S2d when names, legend and gap are at the floor")
    return "S2d"


@pytest.fixture(scope="module")
def s2e() -> str:
    """S2e's ONE line: the slide tag, the notes and the continued marks."""
    pytest.skip("LODESTAR 2.3: deleted by S2e when every slide carries its tag, notes and marks")
    return "S2e"


@pytest.fixture(scope="module")
def s2f() -> str:
    """S2f's ONE line: links whole or stubbed."""
    pytest.skip("LODESTAR 2.3: deleted by S2f when a link is whole on one slide or two stubs")
    return "S2f"


@pytest.fixture(scope="module")
def s2g() -> str:
    """S2g's ONE line: every year labelled."""
    pytest.skip("LODESTAR 2.3: deleted by S2g when every year of the time scale is labelled")
    return "S2g"


@pytest.fixture(scope="module")
def s2h() -> str:
    """S2h's ONE line: the change log complete."""
    pytest.skip("LODESTAR 2.3: deleted by S2h when the change log is complete on the deck")
    return "S2h"


@pytest.fixture(scope="module")
def s2i() -> str:
    """S2i's ONE line: every text at the floor (tier B) — and no fault of any kind."""
    pytest.skip("LODESTAR 2.3: deleted by S2i when every text of every slide is 7 pt or more")
    return "S2i"


GATE = {"S2b": "s2b", "S2c": "s2c"}


def _planner(request: pytest.FixtureRequest, kind: str) -> str:
    """The gate of the stage that draws ``kind``'s decks (S2b / S2c): skipped until it does."""
    return str(request.getfixturevalue(GATE[PLANNER[kind]]))


# ── the adapter and the bookkeeping, on today's tree (no deck is needed for these) ────────────


def test_the_deck_adapter_sets_the_page_size_and_calls_the_pages_own_seam_and_nothing_else(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """``pop.build_deck`` is what the operator does: the session's page-size setting, then
    the page's own deck seam — once, with the case's data date — and ``deck_json`` of what
    comes back. Not the one-slide seam, not the other page's. Proven on stand-ins for the
    three names the lead fixed (they need not exist yet for this test)."""
    calls: list[tuple[str, Any, Any, Any]] = []

    def seam(kind: str) -> Callable[..., Any]:
        def stand_in(st: Any, today: Any, prepared: Any = None) -> Any:
            own = getattr(st, pop.PAGE_SIZE_ATTR[kind], "(not set)")
            other = getattr(st, pop.PAGE_SIZE_ATTR[CASE_KINDS[kind == "timeline"]], "16x9")
            calls.append((kind, own, other, today))
            return {"the deck of": kind, "session": st}

        return stand_in

    def one_slide(*_args: Any, **_kw: Any) -> Any:
        pytest.fail("the deck adapter called the ONE-SLIDE seam")

    monkeypatch.setattr(pop.page_timeline, "onepager_deck", seam("timeline"), raising=False)
    monkeypatch.setattr(pop.page_compare, "onepager_compare_deck", seam("compare"), raising=False)
    monkeypatch.setattr(pop.page_timeline, "onepager_layout", one_slide, raising=False)
    monkeypatch.setattr(pop.page_compare, "onepager_compare_layout", one_slide, raising=False)
    json_of: list[Any] = []
    monkeypatch.setattr(
        pop.layout_engine, "deck_json", lambda d: json_of.append(d) or {"json": 1}, raising=False
    )
    timeline_case = next(c for c in pop.timeline_cases() if c.risks and c.links)
    compare_case = next(c for c in pop.compare_cases() if c.links)
    for case in (timeline_case, compare_case):
        for page in DECK_PAGES:
            deck, ask = pop.build_deck(case, page)
            assert deck == {"json": 1} and json_of[-1]["the deck of"] == case.kind
            st = json_of[-1]["session"]
            assert calls[-1] == (case.kind, page, "16x9", case.today), "one page's setting"
            assert ask == pop.deck_expect(case, st, page)
            assert ask.page == page and ask.title and ask.rows == pop.asked_rows(case)
            assert ask.risks == tuple(r[:2] for r in case.risks)
            assert ask.links == pop.asked_links(case, st) != ()
            assert (ask.changes is None) == (case.kind == "timeline")
    assert len(calls) == len(json_of) == 4, "ONE seam call a build"
    # built once per (case, page size): the second ask is the first's object
    pop._deck.cache_clear()
    first = pop.deck(timeline_case, "11x17")
    assert pop.deck(timeline_case, "11x17") is first and len(calls) == 5
    assert pop.deck(timeline_case) is pop.deck(timeline_case, "16x9") and len(calls) == 6
    assert pop.deck(timeline_case) is not first, "per page size: 16:9 is another build"
    assert pop.deck(compare_case, "11x17") is not first and len(calls) == 7
    pop._deck.cache_clear()


def test_a_decks_expectation_is_its_cases_own_rows_risks_links_and_change_log() -> None:
    """What a Compare deck is asked: every current row, then the prior rows the list no
    longer has; the session's links; and the WHOLE comparison's change log and counts — the
    comparison engine's records, read before any layout exists."""

    def removed(c: pop.Case) -> list[tuple[str, str]]:
        have = {uid for uid, *_rest in c.rows}
        return [(lane, name) for uid, lane, name, *_rest in c.prior if uid not in have]

    case = next(c for c in pop.compare_cases() if c.links and len(removed(c)) >= 2)
    st = pop.session(case)
    ask = pop.deck_expect(case, st, "11x17")
    assert ask.page == "11x17" and ask.title == pop.page_compare.onepager_compare_title(st)
    gone = removed(case)
    assert ask.rows == (*((lane, name) for _uid, lane, name, *_rest in case.rows), *gone)
    assert ask.links == tuple((ln.pred, ln.succ, ln.kind) for ln in st.onepager_compare_links)
    assert ask.changes is not None and len(ask.changes) >= 10
    # the log is the engine's: one entry per row that is not plainly unchanged, removed rows too
    moved = {uid for uid, lane, name, start, finish, _done in case.rows}
    assert {uid for _lane, uid, _name, _text in ask.changes} <= moved | {r[0] for r in case.prior}
    assert sum(1 for _l, _u, _n, text in ask.changes if text == "removed") == len(gone)
    assert sum(1 for _l, _u, _n, text in ask.changes if text == "new") == sum(
        1 for uid, *_rest in case.rows if uid not in {r[0] for r in case.prior}
    )
    # the counts are each swimlane's WHOLE counts, in the words its CHANGE SUMMARY states them
    assert set(ask.counts) == {lane for lane, _name in ask.rows}
    removed = Counter(lane for lane, _uid, _name, text in ask.changes if text == "removed")
    for lane, said in ask.counts.items():
        assert all(re.fullmatch(r"[a-z ]+ [1-9]\d*", part) for part in said), said
        assert (f"removed {removed[lane]}" in said) == bool(removed[lane])
    # a Timeline has no change log, and its deck no change-log slide
    line = pop.deck_expect(pop.timeline_cases()[1], pop.session(pop.timeline_cases()[1]))
    assert line.changes is None and line.counts == {} and line.page == "16x9"


def test_every_fault_a_deck_can_be_named_for_is_owed_by_exactly_one_stage() -> None:
    """The census: each kind either oracle can raise on a deck has ONE owner — a layout stage's
    family below, the sweep, or a painter's proof. A kind added to an oracle and given to
    nobody fails here, by its name."""
    kinds_owed = [k for owed in OWES.values() for k in owed]
    assert len(kinds_owed) == len(set(kinds_owed)), "a kind owed twice"
    every = {*decks.DECK_KINDS, *oracle.FAULT_KINDS, *oracle.OPT_IN_KINDS}
    given = {*kinds_owed, *SPLIT, *SWEPT, *PAINTERS}
    assert every - given == set(), f"owed by no stage: {sorted(every - given)}"
    assert given - every == set(), f"no oracle raises: {sorted(given - every)}"
    assert set(FLOOR_OWED) == set(oracle.FLOOR_TIER_A), "tier A, role by role"
    # every route of ``owed_as`` ends in a family that asserts it
    wheres = ("rows", "label", "badge", "lane-name", "deck-mark", "link-key", "summary", "legend")
    wheres += ("slide", "deck_marks", "deck_marks[0].size", "lanes[2].part", "lanes[2].index")
    wheres += ("link_key", "link_key[0].number", "label_pt", "year_pt", "deck_marks[slide]")
    for kind in sorted(every - set(SWEPT) - set(PAINTERS)):
        for where in wheres:
            for case_kind in CASE_KINDS:
                for slide, log in ((1, {3}), (3, {3})):
                    stage, name = owed_as(DeckFault(slide, kind, where, ""), log, case_kind)
                    family = "planner" if stage in PLANNER.values() else stage
                    assert name in NAMES[family], (kind, where, stage, name)
    assert owed_as(DeckFault(1, "a_new_kind", "x", ""), set(), "timeline")[0] == UNOWED
    # a text fault is the stage's that SETS its texts — when all of them are that stage's
    years = "year:0 '2026' x 111.1..131.1 y 50.9..57.9 | year:1 '2027' x 129.4..149.4 y 50.9..57.9"
    chip = "legend:4 'WWWW[+455]' x 121.0..1017.0 y 514.0..516.0"
    mixed = "year:0 '2026' x 111.1..131.1 y 50.9..57.9 | month:0 'Jan' x 120.0..132.0 y 60.0..66.0"
    line = "line x 500.0 through year:3 '2029' x 490.0..510.0 y 50.9..57.9"
    for said, kind, want in (
        (years, "text_on_text", ("S2g", "text_on_text[year]")),
        (chip, "off_slide", ("S2d", "off_slide[legend]")),
        (line, "today_line_on_text", ("S2g", "today_line_on_text[year]")),
        (mixed, "text_on_text", ("S2b", "text_on_text")),
        (years, "label_cut", ("S2b", "label_cut")),  # not a rule about where a text stands
        ("item:3 'Task' x 950.0..990.0 y 1.0..2.0", "off_slide", ("S2b", "off_slide")),
    ):
        assert owed_as(DeckFault(1, kind, "frame", said), {3}, "timeline") == want
        assert want[1] in NAMES["planner" if want[0] == "S2b" else want[0]]
    assert owed_as(DeckFault(3, "text_on_text", "frame", years), {3}, "compare") == (
        "S2h",
        LOG_SLIDE,
    )
    names = [n for owed in NAMES.values() for n in owed]
    assert len(names) == len(set(names)), "a name asserted by two families"


#: A hand-built deck broken ONE way, and the stage whose family must name it — written here by
#: hand, twin by twin, not read off the table above. (The hand-built deck is a Compare's: its
#: planner is S2c; ``timeline()`` is a Timeline's: S2b.)
def _shrunk(path: tuple[Any, ...], field: str, size: float) -> Twin:
    def twin() -> tuple[dict[str, Any], DeckExpect]:
        deck = clean()
        at: Any = deck
        for step in path:
            at = at[step]
        at[field] = size
        return _both(deck)

    return twin


def a_timeline_row_dropped() -> tuple[dict[str, Any], DeckExpect]:
    deck = timeline()
    del deck["slides"][0]["items"][3]
    return deck, TIMELINE_ASK


def a_chip_left_out() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    legend = deck["slides"][1]["legend"]
    del legend[next(i for i, e in enumerate(legend) if e["kind"] == "lane")]
    return _both(deck)


def two_year_labels_on_each_other() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    for one in deck["slides"][:2]:
        band = one["years"][0]
        mid = (band["x0"] + band["x1"]) / 2
        one["years"] = [
            dict(band, x1=mid, label_x=mid - 5.0),
            dict(band, x0=mid, label="2028", label_x=mid + 5.0),
        ]
        one["t1"] = "2029-01-01"  # the scale those two bands are the years of
    return _both(deck)


def a_legend_entry_off_the_slide() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    deck["slides"][0]["legend"][0]["x"] = 940.0
    return _both(deck)


def a_year_left_bare_on_every_slide() -> tuple[dict[str, Any], DeckExpect]:
    deck = clean()
    for one in deck["slides"][:2]:
        one["years"][0]["label_x"] = None
    return _both(deck)


OWED_BY: dict[str, tuple[Twin, set[tuple[str, str]]]] = {
    "a row drawn twice": (a_row_on_two_slides, {("S2c", "row_twice")}),
    "a Timeline row dropped": (a_timeline_row_dropped, {("S2b", "row_missing")}),
    "another time scale": (a_second_slide_on_another_time_scale, {("S2c", "time_scale_differs")}),
    "room before a swimlane": (  # a Timeline twin: its planner is S2b
        a_swimlane_that_starts_a_slide_with_room_before_it,
        {("S2b", "count_not_tight")},
    ),
    "rows closer than the pair": (
        a_slide_whose_stated_pitch_is_under_the_pair,
        {("S2c", "rows_too_close")},
    ),
    "a slide's own numbers": (
        a_slide_whose_fields_say_another_number_than_its_place,
        {("S2c", "slide_tag_wrong[slide]")},
    ),
    "a deck field": (
        a_deck_that_does_not_state_its_label_size,
        {("S2c", "field_missing"), ("S2c", "label_size_differs")},
    ),
    "a label at 6 pt": (
        _shrunk(("slides", 0), "label_pt", 6.0),
        {("S2c", "text_under_floor[label]"), ("S2c", "label_size_differs")},
    ),
    "a name at 6.5 pt": (
        _shrunk(("slides", 0, "lanes", 0), "name_pt", 6.5),
        {("S2d", "text_under_floor[lane-name]")},
    ),
    "a chip left out": (a_chip_left_out, {("S2d", "legend_chip_missing")}),
    "no continuation note": (
        a_first_slide_that_does_not_say_it_continues,
        {("S2e", "continuation_note_wrong")},
    ),
    "a later part unmarked": (a_later_part_without_its_mark, {("S2e", "part_mark_wrong")}),
    "a band that says no part": (
        a_band_that_does_not_say_which_part_it_is,
        {("S2e", "field_missing[marks]")},
    ),
    "a mark at 6 pt": (
        _shrunk(("slides", 0, "deck_marks", 0), "size", 6.0),
        {("S2e", "text_under_floor[deck-mark]")},
    ),
    "a crossing link dropped": (a_crossing_link_that_is_dropped, {("S2f", "link_not_shown")}),
    "a stub with no key": (a_stub_with_no_key_line, {("S2f", "stub_key_wrong")}),
    "no key lines stated": (
        a_slide_that_does_not_state_its_key_lines,
        {("S2f", "field_missing[link_key]"), ("S2f", "stub_key_wrong")},
    ),
    "a key line at 6 pt": (
        _shrunk(("slides", 0, "link_key", 0), "size", 6.0),
        {("S2f", "text_under_floor[link-key]")},
    ),
    "a year left bare": (a_year_left_bare_on_every_slide, {("S2g", "year_label_missing")}),
    "year labels on each other": (two_year_labels_on_each_other, {("S2g", "text_on_text[year]")}),
    "a legend entry off the slide": (a_legend_entry_off_the_slide, {("S2d", "off_slide[legend]")}),
    "a change shown nowhere": (
        a_change_that_is_on_no_box_and_no_slide,
        {("S2h", "change_missing"), ("S2h", "pointer_wrong"), ("S2h", LOG_SLIDE)},
    ),
    "a box line at 6 pt": (
        _shrunk(("slides", 0, "summaries", 0), "pt", 6.0),
        {("S2h", "text_under_floor[summary]")},
    ),
    "a table line too wide": (a_change_log_line_wider_than_its_cell, {("S2h", LOG_SLIDE)}),
    "the last slide's tag": (a_slide_with_no_slide_tag, {("S2h", LOG_SLIDE)}),
    "a legend at 6.5 pt": (
        _shrunk(("slides", 1), "legend_pt", 6.5),
        {("S2i", "text_under_floor[tier B]")},
    ),
    "month labels at 6.5 pt": (
        _shrunk(("slides", 0), "month_pt", 6.5),
        {("S2i", "text_under_floor[tier B]")},
    ),
}


@pytest.mark.parametrize("what", sorted(OWED_BY))
def test_mutation_a_hand_built_deck_broken_one_way_is_owed_by_one_stages_family(what: str) -> None:
    """Each family below, on a deck built by hand: red by the NAME it asserts a fault under,
    and by no other family's — and the clean deck is owed by nobody."""
    twin, expected = OWED_BY[what]
    deck, ask = twin()
    kind = "timeline" if ask.changes is None else "compare"
    case = (pop.timeline_cases() if kind == "timeline" else pop.compare_cases())[0]
    seen = judge_deck(case, PAGE, deck, ask)
    assert set(seen.owed) == expected, (what, {k: len(v) for k, v in seen.owed.items()})
    log = {k for k, one in enumerate(deck["slides"], start=1) if one["kind"] == "log"}
    assert all(owed_as(f, log, kind) == key for key, found in seen.owed.items() for f in found)
    assert seen.faults and seen.facts["slides"] == len(deck["slides"])


def test_the_hand_built_decks_are_owed_by_no_stage_and_their_facts_are_read_off_them() -> None:
    whole = judge_deck(pop.compare_cases()[0], PAGE, clean(), expect())
    assert whole.owed == {} and whole.faults == []
    assert whole.facts == {
        "slides": 3,
        "lists": 2,
        "logs": 1,
        "label_pt": 8.5,
        "other_page": ["11x17", 1],
        "splits": 1,
        "bands": 4,
        "two-line names": 2,  # "Flight" / "Manifests", and "Crew Life" / "(continued)"
        "stub-out": 1,
        "stub-in": 1,
        "whole links": 1,
        "key lines": 2,
        "marks": 5,
        "years": 1,
        "bare years": 0,
        "bare years off the marker": 0,
        "wrapped chips": 0,
        "boxes that point": 2,
    }
    line = judge_deck(pop.timeline_cases()[0], PAGE, timeline(), TIMELINE_ASK)
    assert line.owed == {} and (line.facts["lists"], line.facts["logs"]) == (2, 0)
    # a break BETWEEN swimlanes is no split; a chip that wraps and a year left bare are counted
    apart = deck_facts(build(next_fit(6.0), label=6.0))
    # ... four slides (three of the list, one of the change log): a tag each, two notes a break
    assert (apart["lists"], apart["logs"], apart["splits"]) == (3, 1, 0)
    assert apart["marks"] == apart["slides"] + 2 * (apart["lists"] - 1) == 8
    other = clean()
    chip = next(e for e in other["slides"][0]["legend"] if e["kind"] == "lane")
    chip["lines"] = chip["label"].split()
    other["slides"][0]["years"][0]["label_x"] = None
    del other["other_page"]
    seen = deck_facts(other)
    assert (seen["wrapped chips"], seen["bare years"], seen["other_page"]) == (1, 1, _UNSAID)
    # that bare year is the band the data-date marker stands in — until the marker is elsewhere
    first = other["slides"][0]
    band = first["years"][0]
    assert band["x0"] < first["today_x"] < band["x1"] and seen["bare years off the marker"] == 0
    for elsewhere in (None, band["x0"] - 0.5, band["x1"] + 0.5):
        first["today_x"] = elsewhere
        assert deck_facts(other)["bare years off the marker"] == 1, elsewhere
    first["today_x"] = band["x0"]
    del band["x1"]
    assert deck_facts(other)["bare years off the marker"] == 1, "an edge not stated holds nothing"
    assert {s for owed in OWED_BY.values() for s, _name in owed[1]} == {
        "S2b",
        "S2c",
        "S2d",
        "S2e",
        "S2f",
        "S2g",
        "S2h",
        "S2i",
    }, "every stage's family has been seen red on a twin"


def test_a_case_whose_deck_cannot_be_built_is_one_named_fault_of_its_planner(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A list the product will not lay out (the seam raises, the intake refuses it) is named
    — one fault, its planner's, with what was raised — and the rest of the population is
    still judged."""

    def refuse(case: pop.Case, page: str = "16x9") -> Any:
        raise AssertionError(f"{case.ident}: refused on {page}")

    monkeypatch.setattr(pop, "deck", refuse)
    for kind, stage in PLANNER.items():
        case = (pop.timeline_cases() if kind == "timeline" else pop.compare_cases())[0]
        seen = judge_case(case, "11x17")
        assert list(seen.owed) == [(stage, NOT_BUILT)] and NOT_BUILT in NAMES["planner"]
        (fault,) = seen.faults
        assert (fault.kind, fault.where) == ("deck_not_built", case.ident)
        assert fault.detail == f"AssertionError: {case.ident}: refused on 11x17"
        assert (seen.facts["slides"], seen.facts["other_page"]) == (0, _UNSAID)
    monkeypatch.setattr(pop, "deck", lambda case, page="16x9": (clean(), expect()))
    assert judge_case(pop.compare_cases()[0], PAGE).owed == {}


@pytest.mark.parametrize(
    ("n16", "said16", "n11", "said11", "named"),
    [
        (3, ["11x17", 2], 2, None, []),  # a deck that spills says what 11 x 17 takes
        (2, ("11x17", 1), 1, None, []),  # ... one page — as the dataclass says it, too
        (1, None, 1, None, []),  # a one-slide deck says nothing
        (3, None, 2, None, ["16x9"]),  # a deck that spills and does not say
        (3, ["11x17", 3], 2, None, ["16x9"]),  # its OWN count, not the other page's
        (3, ["11x17", 1], 2, None, ["16x9"]),
        (1, ["11x17", 1], 1, None, ["16x9"]),  # nothing spilled
        (3, ["16x9", 2], 2, None, ["16x9"]),  # the other page is 11 x 17
        (3, "11x17", 2, None, ["16x9"]),
        (3, ["11x17", "2"], 2, None, ["16x9"]),  # a count is a number
        (3, ["11x17", 2.0], 2, None, ["16x9"]),
        (3, _UNSAID, 2, None, ["16x9"]),  # the field is not stated at all
        (3, ["11x17", 2], 2, ["16x9", 3], ["11x17"]),  # an 11 x 17 deck says nothing
        (3, ["11x17", 2], 2, _UNSAID, ["11x17"]),
        (1, ["11x17", 2], 2, ["16x9", 1], ["16x9", "11x17"]),
    ],
)
def test_mutation_what_the_other_page_would_take_is_named_when_it_is_wrong(
    n16: int, said16: Any, n11: int, said11: Any, named: list[str]
) -> None:
    """Ruling 10's rule on numbers written by hand: clean twins, and one break at a time."""
    found_now = other_page_faults(n16, said16, n11, said11)
    assert [f.where for f in found_now] == named
    assert {f.kind for f in found_now} <= {"other_page_wrong"}


SKIP_LINE = re.compile(r'^ +pytest\.skip\("LODESTAR 2\.3: deleted by (S\d\w?) when [^"]+"\)$')


def test_each_layout_stage_has_one_skip_line_and_deleting_it_leaves_a_module_that_compiles() -> (
    None
):
    """What a builder may do to an instrument is delete a line that says ``skip``: so each
    stage's switch is ONE physical line, names its stage, and can go without leaving a
    function with no body. (A deleted line is not missed here: a stage that has switched its
    part on has one line fewer.)"""
    here = Path(__file__)
    want = {
        here: ["S2b", "S2c", "S2d", "S2e", "S2f", "S2g", "S2h", "S2i"],
        here.with_name("test_onepager_page_space.py"): ["S1b"],
    }
    for path, stages in want.items():
        source = path.read_text(encoding="utf-8").splitlines()
        skips = [i for i, line in enumerate(source) if "pytest." + "skip(" in line]
        named = [SKIP_LINE.match(source[i]) for i in skips]
        assert all(named), [source[i] for i, m in zip(skips, named, strict=True) if not m]
        said = [m[1] for m in named if m]
        assert len(said) == len(set(said)) and set(said) <= set(stages), (path.name, said)
        assert all(len(source[i]) <= 100 for i in skips), "one line each: ruff must not wrap it"
        marks = ("pytest.mark." + "skip", "pytest.mark." + "xfail", "pytest." + "xfail(")
        assert not any(mark in line for mark in marks for line in source)
        for i in skips:
            without = "\n".join(source[:i] + source[i + 1 :]) + "\n"
            compile(without, str(path), "exec")
    # and the eight gates of this module are what its families ask for
    assert GATE == {"S2b": "s2b", "S2c": "s2c"} and set(PLANNER.values()) == set(GATE)


# ── S2b / S2c: rows and risks once, one time scale, the count ─────────────────────────────────


@pytest.mark.parametrize("name", NAMES["planner"])
@pytest.mark.parametrize("page", DECK_PAGES)
@pytest.mark.parametrize("kind", CASE_KINDS)
def test_no_deck_of_the_population_has_a_fault_its_planner_owes(
    request: pytest.FixtureRequest, kind: str, page: str, name: str
) -> None:
    """[S2b: the Timeline decks — S2c: the Compare decks] Every row and every risk on exactly
    one slide, ONE time scale, name column, label size and page, a swimlane's own index and
    colour, rows at least 1.5 x the label apart, no slide with room for what begins the next —
    and every rule a slide of LODESTAR 2.2 keeps, on every slide of every deck."""
    _none(kind, page, _planner(request, kind), name)


@pytest.mark.parametrize("page", DECK_PAGES)
@pytest.mark.parametrize("kind", CASE_KINDS)
def test_the_population_has_decks_of_several_slides_and_swimlanes_split_across_them(
    request: pytest.FixtureRequest, kind: str, page: str
) -> None:
    """[S2b / S2c] The families above are not green by judging nothing: on each page the run
    holds one-slide decks, decks of several slides, decks of four and more, and swimlanes
    split across a break — the appended cases see to it."""
    _planner(request, kind)
    seen = [j.facts for j in judged(kind, page)]
    assert sum(1 for f in seen if f["lists"] == 1) >= 3
    assert sum(1 for f in seen if f["lists"] > 1) >= 4
    assert sum(1 for f in seen if f["lists"] >= 4) >= 1
    assert sum(1 for f in seen if f["splits"]) >= 3


def _next_fit(stacks: Sequence[int], zone: float, label: float) -> list[list[int]]:
    """A list of whole-stack swimlanes as slides at ``label`` — the rows of each band — by
    the contract's D3 and its plan's arithmetic: next-fit in the list's order; a band is its
    rows at 1.5 x the label and 5 pt of pads, 2 pt under the band above; a swimlane that fits
    an empty slide but not the room left starts the next; one taller than a slide is split by
    rows, starting in the room left."""
    least = decks.PITCH_F * label
    pads, gap = 2 * decks.LANE_PAD, decks.LANE_GAP
    slides: list[list[int]] = []
    here: list[int] = []
    room = zone
    for total in stacks:
        done = 0
        while done < total:
            lead = pads + (gap if here else 0.0)
            fit = int((room - lead + 1e-9) // least)
            left = total - done
            whole_on_empty = done == 0 and left * least + pads <= zone + 1e-9
            take = left if fit >= left else 0 if whole_on_empty or fit < 1 else fit
            if take == 0:
                slides.append(here)
                here, room = [], zone
                continue
            here.append(take)
            room -= lead + take * least
            done += take
    slides.append(here)
    return slides


def _known(stacks: Sequence[int], zone: float) -> tuple[int, float, list[list[int]]]:
    """``(slides, label, rows per band per slide)`` D2 asks of a list of whole stacks in a
    lanes zone ``zone`` tall: the fewest slides over the ladder, then the largest label that
    reaches them."""
    plans = {label: _next_fit(stacks, zone, label) for label in decks.LADDER}
    fewest = min(len(plan) for plan in plans.values())
    label = max(size for size, plan in plans.items() if len(plan) == fewest)
    return fewest, label, plans[label]


def test_the_known_answers_are_the_contracts_own_examples() -> None:
    """The arithmetic the known-answer tests below rest on, against the numbers the contract
    itself states (D2, D3, A6) and against the small planner the hand-built deck was drawn by:
    39 stacked rows are one 16:9 slide and 40 are two at 13.5 pt (20 + 20); 150 draw as 39, 39,
    39, 33 at the floor; an 11 x 17 page holds 63."""
    zone = {"16x9": 421.5, "11x17": 421.5 + 252.0}
    assert _next_fit([39], zone["16x9"], 7.0) == [[39]]
    assert _known([40], zone["16x9"]) == (2, 13.5, [[20], [20]])
    assert _known([150], zone["16x9"]) == (4, 7.0, [[39], [39], [39], [33]])
    assert _next_fit([63], zone["11x17"], 7.0) == [[63]]
    assert _known([64], zone["11x17"])[:2] == (2, 13.5)
    assert _known([20, 20, 20], zone["16x9"]) == (3, 13.5, [[20], [20], [20]])
    assert _next_fit([20, 20, 20], zone["11x17"], 7.0) == [[20, 20, 20]]
    assert _known([21, 21, 21, 21], zone["11x17"]) == (2, 10.5, [[21, 21], [21, 21]])
    # the hand-built deck's list (12, 40 and 12 rows in a 420.5-pt zone), size by size
    for label in decks.LADDER:
        mine = _next_fit([12, 40, 12], LANES_Y1 - LANES_Y0, label)
        assert mine == [[count for _a, _start, count in bands] for bands in next_fit(label)]


#: The whole-stack lists of the appended cases whose deck is known from arithmetic alone, per
#: PAGE — the 11 x 17 page has subjects of its own (63 rows whole, 64 split, 33-row halves).
KNOWN: dict[str, tuple[str, ...]] = {
    "16x9": (
        "timeline-A00-tall-stack-39",
        "timeline-A01-tall-stack-40",
        "timeline-A04-tall-stack-150",
        "timeline-A10-half-3x20",
        "timeline-A11-half-4x21",
    ),
    "11x17": (
        "timeline-A01-tall-stack-40",
        "timeline-A02-tall-stack-63",
        "timeline-A03-tall-stack-64",
        "timeline-A05-tall-stack-200",
        "timeline-A10-half-3x20",
        "timeline-A11-half-4x21",
        "timeline-A12-half-3x33",
    ),
}
#: ... and the contract's own numbers for five of them, written out: list slides and label.
STATED: dict[tuple[str, str], tuple[int, float | None]] = {
    ("16x9", "timeline-A00-tall-stack-39"): (1, 7.0),
    ("16x9", "timeline-A01-tall-stack-40"): (2, 13.5),
    ("16x9", "timeline-A04-tall-stack-150"): (4, 7.0),
    ("11x17", "timeline-A02-tall-stack-63"): (1, 7.0),
    ("11x17", "timeline-A03-tall-stack-64"): (2, 13.5),
    ("11x17", "timeline-A01-tall-stack-40"): (1, None),
    ("11x17", "timeline-A10-half-3x20"): (1, None),
}


def test_the_11x17_page_has_subjects_of_its_own() -> None:
    """A12: the 11 x 17 page is not the 16:9 tests run again on a larger sheet. Its known
    answers are of lists built for ITS numbers — 63 rows (the last swimlane that fits a page
    whole), 64 (the first that is split there), 33-row swimlanes (no two share a page) — and
    of the lists that are a deck on 16:9 and ONE page on 11 x 17."""
    own = set(KNOWN["11x17"]) - set(KNOWN["16x9"])
    assert {pop.named(i).traits[1] for i in own} == {"stack-63", "stack-64", "stack-200", "3x33"}
    small, large = 421.5, 421.5 + 252.0
    assert _next_fit([63], large, 7.0) == [[63]] and len(_next_fit([64], large, 7.0)) == 2
    assert _known([33, 33, 33], large)[0] == 3 and _next_fit([33, 33], large, 7.0) == [[33], [33]]
    for stacks in ([40], [20, 20, 20]):
        assert _known(stacks, small)[0] > 1 and _next_fit(stacks, large, 7.0) == [stacks]
    # links: 70 stacked rows between two ends are more than a page holds, 45 are not
    assert {c.traits[1] for c in pop.appended("links")} >= {"cross-45", "cross-70"}
    assert 45 < pop.ROWS_A_SLIDE["11x17"] == 63 < 70
    # years: 38 to 44 fit an 11 x 17 page and not a 16:9 slide (measured: the page-space module)
    only_large = {k for k, pages in pop.YEARS_THAT_FIT.items() if pages == ("11x17",)}
    assert only_large == {("timeline", 44), ("compare", 38), ("compare", 40)}


@pytest.mark.parametrize(
    ("page", "ident"), [(page, ident) for page, idents in KNOWN.items() for ident in idents]
)
def test_a_list_of_whole_stacks_is_the_deck_the_contracts_arithmetic_gives(
    s2b: str, page: str, ident: str
) -> None:
    """[S2b] KNOWN ANSWERS, per page: a list whose every swimlane is N rows that share one day
    has one plan — D2's count (the fewest slides over the ladder), D2's label (the largest
    that reaches it) and D3's rows on each slide — computed here from the zone the deck's own
    slides state, never from the planner. A one-slide deck is filled as 2.2 fills it: its
    label is 0.6 of its row pitch, never under 7 pt and never over 14."""
    case = pop.named(ident)
    deck, _ask = pop.deck(case, page)
    lists = [s for s in deck["slides"] if s["kind"] == "list"]
    zone = lists[0]["lanes_y1"] - lists[0]["lanes_y0"]
    stacks = [pop.stack_of(case, lane) for lane in pop.lanes_of(case)]
    count, label, rows = _known(stacks, zone)
    drawn = [[band["rows"] for band in s["lanes"]] for s in lists]
    assert (len(lists), drawn) == (count, rows), (ident, page, zone)
    if count == 1:
        pitch = lists[0]["row_h"]
        assert deck["label_pt"] == pytest.approx(min(14.0, max(7.0, 0.6 * pitch)))
        assert pitch >= 1.5 * 7.0
    else:
        assert deck["label_pt"] == label
    stated = STATED.get((page, ident))
    if stated is not None:
        assert len(lists) == stated[0]
        assert stated[1] is None or deck["label_pt"] == pytest.approx(stated[1])


@pytest.mark.parametrize("kind", CASE_KINDS)
def test_a_deck_says_what_the_other_page_would_take(
    request: pytest.FixtureRequest, kind: str
) -> None:
    """[S2b / S2c] Ruling 10, on every case of the run: the adapter builds both pages, so a
    16:9 deck that spills is held to the slide count of the SAME list's 11 x 17 deck."""
    _planner(request, kind)
    small, large = judged(kind, "16x9"), judged(kind, "11x17")
    hits = []
    for a, b in zip(small, large, strict=True):
        assert a.case is b.case
        f16, f11 = a.facts, b.facts
        found_now = other_page_faults(
            f16["slides"], f16["other_page"], f11["slides"], f11["other_page"]
        )
        hits += [(a.case.ident, f) for f in found_now]
    assert not hits, _deck_report(hits, len(small))
    spills = [a for a in small if a.facts["slides"] > 1]
    assert spills and any(a.facts["other_page"][1] == 1 for a in spills), (
        "one fits ONE 11 x 17 page"
    )
    assert any(a.facts["other_page"][1] > 1 for a in spills), "and one does not"


@lru_cache(maxsize=256)
def _pinned(case: pop.Case, page: str, label: float, column: float) -> Any:
    """The deck the planner draws PINNED to one label size and one name column — the Field
    contract's hook: both read as attributes of ``reports/onepager.py`` at call time."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(product_layout, "LABEL_LADDER", (label,))
        patch.setattr(product_layout, "GUTTERS", (column,))
        return pop.build_deck(case, page)[0]


def _swept(kind: str) -> list[tuple[pop.Case, str]]:
    """The paginating decks of ``kind`` the minimal-count sweep runs on: of the oracle's own
    sample (four, evenly spaced in population order; every one under
    ``LODESTAR_DECK_SWEEP=full``) the second, by default — 105 pinned plans a deck."""
    pairs = [
        (j.case, page) for page in DECK_PAGES for j in judged(kind, page) if j.facts["lists"] > 1
    ]
    picked = decks.sweep_sample(pairs)
    return picked if len(picked) == len(pairs) else picked[1:2]


def _minimal(kind: str, *, plans_only: bool) -> list[tuple[str, DeckFault]]:
    """``minimal_faults`` of each swept deck. ``plans_only``: a pinned deck is a PLAN when it
    has no fault its planner owes and breaks no word (D2) — what a later stage still owes it
    (a chip, a mark, a legend at 6.5 pt) does not make a count illegal, and until S2i every
    deck owes something."""
    hits: list[tuple[str, DeckFault]] = []
    real = decks.judge

    def plan_faults(deck: Any, ask: DeckExpect) -> list[DeckFault]:
        log = {k for k, s in enumerate(deck["slides"], start=1) if s.get("kind") == "log"}
        return [
            f
            for f in real(deck, ask)
            if owed_as(f, log, kind)[0] == PLANNER[kind] or f.kind == "word_broken_needlessly"
        ]

    with pytest.MonkeyPatch.context() as patch:
        if plans_only:
            patch.setattr(decks, "judge", plan_faults)
        for case, page in _swept(kind):
            deck, ask = pop.deck(case, page)
            found_now = decks.minimal_faults(
                deck, ask, lambda label, column, c=case, p=page: _pinned(c, p, label, column)
            )
            hits += [(f"{case.ident} @ {page}", f) for f in found_now]
    return hits


@pytest.mark.parametrize("kind", CASE_KINDS)
def test_the_count_of_a_population_deck_is_minimal_over_the_ladder(
    request: pytest.FixtureRequest, kind: str
) -> None:
    """[S2b / S2c] D2 on real decks: the planner pinned at every label size and name column —
    each pinned deck judged — never needs fewer slides; no larger label reaches the count; no
    narrower column reaches it at that label; the pin is kept; the floor plan is a plan."""
    _planner(request, kind)
    assert _swept(kind), "no deck of the run paginates: nothing to sweep"
    hits = _minimal(kind, plans_only=True)
    assert not hits, _deck_report(hits, len(_swept(kind)))


def test_the_planners_ladder_is_the_contracts(s2b: str) -> None:
    """[S2b] The test hook of the minimal-count rule (the contract's Field contract): the
    planners read the ladder as ``onepager.LABEL_LADDER`` and the columns as
    ``onepager.GUTTERS``, at call time, so that a test pins a plan by patching each to ONE
    value."""
    assert decks.LADDER == product_layout.LABEL_LADDER
    assert decks.COLUMNS == product_layout.GUTTERS


@pytest.mark.parametrize("page", DECK_PAGES)
def test_a_row_added_inside_the_span_moves_the_labels_one_step_at_most(s2b: str, page: str) -> None:
    """[S2b] A7 as amended, on the pair built for it: one row added INSIDE the plotted span
    never lowers the slide count and lowers the labels by one 0.5-pt step at most. (The same
    row a year PAST the span re-places every label — the third list of the family; that deck
    is only held to the rules, like every other.)"""
    base, far, inside = pop.appended("far-row")
    before, _ask = pop.deck(base, page)
    after, _ask = pop.deck(inside, page)
    wider, _ask = pop.deck(far, page)
    lists = [sum(1 for s in d["slides"] if s["kind"] == "list") for d in (before, after)]
    assert lists[1] >= lists[0], lists
    if lists[1] == lists[0]:
        assert after["label_pt"] >= before["label_pt"] - 0.5 - 1e-6
    scale = [(d["slides"][0]["t0"], d["slides"][0]["t1"]) for d in (before, after, wider)]
    assert scale[0] == scale[1] != scale[2]


@pytest.mark.parametrize("ref", pop.refused_cases(), ids=lambda r: r.ident)
def test_a_list_one_character_past_a_limit_is_refused_by_name(s2b: str, ref: pop.Refusal) -> None:
    """[S2b] Ruling 4: the intake REFUSES a list with a swimlane name over 500 characters or
    an item name (a task's, a milestone's, a risk's) over 1,000 — the message names the sheet,
    the cell, the length and the limit, and nothing is cut: no list is loaded in its place."""
    st, refused, said = pop.upload(ref)
    assert refused, f"{ref.ident}: taken ({said!r})"
    digits = said.replace(",", "")
    assert ref.cell in said, (ref.cell, said)
    assert str(ref.length) in digits and str(ref.limit) in digits, said
    file = {"list": 0, "prior": 0, "current": 1}.get(ref.slot)
    name = "risks.xlsx" if file is None else ref.case.files[file]
    assert name in said or "Sheet1" in said, f"the sheet is not named: {said!r}"
    held = {"list": "onepager", "current": "onepager_current", "risks": "onepager_risks"}
    assert getattr(st, held[ref.slot]) is None, "nothing is loaded in the refused list's place"


@pytest.mark.parametrize("case", pop.appended("limits"), ids=lambda c: c.ident)
def test_a_list_at_the_limits_is_taken_and_its_long_names_are_drawn_whole(
    request: pytest.FixtureRequest, case: pop.Case
) -> None:
    """[S2b / S2c] Ruling 4's other half: AT the limits the list is taken, and its deck is a
    deck like any other (the families hold it to every rule) — the 500-character swimlane
    name and the 1,000-character item name each drawn whole, on a slide of the deck."""
    _planner(request, case.kind)
    for page in DECK_PAGES:
        deck, _ask = pop.deck(case, page)
        lists = [s for s in deck["slides"] if s["kind"] == "list"]
        names = {band["name"] for s in lists for band in s["lanes"]}
        assert max(len(n) for n in names) == pop.LANE_NAME_LIMIT
        items = [item for s in lists for item in s["items"]]
        long = [item for item in items if len(item["name"]) == pop.ITEM_NAME_LIMIT]
        assert long, "the 1,000-character item is on the deck"
        for item in long:
            painted = "".join("".join(line.split()) for line in item["lines"] or [item["label"]])
            assert "".join(item["name"].split()) in painted


# ── S2d: the name floor, whole words, legend chips and wraps ──────────────────────────────────


@pytest.mark.parametrize(("kind", "page", "name"), _family("S2d"))
def test_no_deck_of_the_population_has_a_fault_its_names_or_its_legend_owe(
    s2d: str, kind: str, page: str, name: str
) -> None:
    """[S2d] No swimlane name under 7 pt; no word broken that the widest column holds at 7 pt;
    a chip for every band of every slide; no label nearer another shape than its own."""
    _none(kind, page, s2d, name)


@pytest.mark.parametrize("page", DECK_PAGES)
def test_the_population_has_two_line_names_and_a_legend_entry_that_must_wrap(
    s2d: str, page: str
) -> None:
    """[S2d] ... and judged something: the one-row cases' names stand on two lines and more
    (every band of every slide of theirs), and a legend chip that carries a 500-character
    swimlane name can only WRAP — no size fits it on a row."""
    for kind in CASE_KINDS:
        seen = {j.case.ident: j.facts for j in judged(kind, page)}
        for case in pop.appended("one-row", kind):
            facts = seen[case.ident]
            assert facts["two-line names"] == facts["bands"] >= len(case.rows), case.ident
        for case in pop.appended("limits", kind):
            assert seen[case.ident]["wrapped chips"] >= 1, case.ident


# ── S2e: the slide tag, the notes, the continued marks ────────────────────────────────────────


@pytest.mark.parametrize(("kind", "page", "name"), _family("S2e"))
def test_no_deck_of_the_population_has_a_fault_its_marks_owe(
    s2e: str, kind: str, page: str, name: str
) -> None:
    """[S2e] "slide k of n" on every slide, "Continues on" / "Continued from" where owed,
    "(continued)" on every later part and no first part, parts contiguous and in order, ONE
    title size and ONE subtitle size, the header clear of the marks."""
    _none(kind, page, s2e, name)


@pytest.mark.parametrize("page", DECK_PAGES)
@pytest.mark.parametrize("kind", CASE_KINDS)
def test_the_population_has_decks_that_owe_every_mark(s2e: str, kind: str, page: str) -> None:
    """[S2e] ... and judged something: decks of three list slides and more (a middle slide
    owes both notes), split swimlanes (a later part owes its mark) — and one-slide decks,
    which paint no mark at all."""
    seen = [j.facts for j in judged(kind, page)]
    assert sum(1 for f in seen if f["lists"] >= 3) >= 1
    assert sum(1 for f in seen if f["splits"]) >= 3
    several = [f for f in seen if f["slides"] > 1]
    # a tag on every slide; a note at each end of every break between two list slides
    assert several and all(f["marks"] == f["slides"] + 2 * (f["lists"] - 1) for f in several)
    assert all(f["marks"] == 0 for f in seen if f["slides"] == 1)


# ── S2f: links whole or stubbed ───────────────────────────────────────────────────────────────


@pytest.mark.parametrize(("kind", "page", "name"), _family("S2f"))
def test_no_deck_of_the_population_has_a_fault_its_links_owe(
    s2f: str, kind: str, page: str, name: str
) -> None:
    """[S2f] Every link drawn whole on the ONE slide that holds both its ends, or as one OUT
    and one IN stub of its number with a key line each — or not shown, and noted. No note
    says "is on slide"."""
    _none(kind, page, s2f, name)


@pytest.mark.parametrize("case", pop.appended("links"), ids=lambda c: c.ident)
def test_a_link_no_slide_can_hold_is_two_stubs_and_one_a_slide_holds_is_whole(
    s2f: str, case: pop.Case
) -> None:
    """[S2f] KNOWN ANSWERS, per page: with 45 stacked rows between its ends a link crosses a
    16:9 break — and with 70, an 11 x 17 one — so it is an OUT stub on one slide and an IN
    stub on another, of its number; the links whose ends stand in ONE small swimlane are
    drawn whole. On an 11 x 17 page the 45-row list is ONE slide: no stub at all."""
    if case.traits[1].startswith("in-split"):
        return  # its links are the planner's to place: the family above judges them
    between = int(case.traits[1].split("-")[1])
    for page in DECK_PAGES:
        deck, ask = pop.deck(case, page)
        lists = [s for s in deck["slides"] if s["kind"] == "list"]
        shown: dict[str, list[tuple[int, str]]] = {}
        for k, one in enumerate(lists, start=1):
            for link in one["links"]:
                shown.setdefault(f"{link['pred']} {link['succ']}", []).append((k, link["kind"]))
        crosses = between > pop.ROWS_A_SLIDE[page]
        for number, (pred, succ, kind) in enumerate(ask.links[:3], start=1):
            at = shown.get(f"{pred} {succ}", [])
            how = sorted(how_ for _k, how_ in at)
            if crosses:
                assert how == ["stub-in", "stub-out"], (case.ident, page, number, how)
                assert len({k for k, _how in at}) == 2, "the two stubs stand on two slides"
            elif len(lists) == 1:
                assert how == [kind], (case.ident, page, number, how)
        pred, succ, kind = ask.links[3]  # both ends in the first small swimlane
        assert [how_ for _k, how_ in shown.get(f"{pred} {succ}", [])] == [kind]
        facts = deck_facts(deck)
        if crosses:
            assert facts["stub-out"] >= 3 and facts["stub-in"] >= 3 and facts["key lines"] >= 6
        elif case.kind == "timeline":
            # 45 + 6 rows of three swimlanes are fewer than an 11 x 17 page's 62: ONE slide
            assert between + 6 < pop.ROWS_A_SLIDE[page] and len(lists) == 1
            assert facts["stub-out"] == facts["stub-in"] == facts["key lines"] == 0


# ── S2g: every year labelled ──────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(("kind", "page", "name"), _family("S2g"))
def test_no_deck_of_the_population_has_a_year_without_its_label(
    s2g: str, kind: str, page: str, name: str
) -> None:
    """[S2g] Every year of the time scale labelled — and where a middle band is narrower than
    its label (ruling 6), every k-th, regularly, k the smallest that fits, never none."""
    _none(kind, page, s2g, name)


@pytest.mark.parametrize("case", pop.appended("years"), ids=lambda c: c.ident)
def test_a_long_time_scale_labels_every_year_where_they_fit_and_every_kth_where_not(
    s2g: str, case: pop.Case
) -> None:
    """[S2g] KNOWN ANSWERS, per page (``pop.YEARS_THAT_FIT``, measured on the bands): where
    every band holds its label — 40 years on a Timeline, 38 to 44 on an 11 x 17 page — no
    year is bare for want of room; everywhere else (a 16:9 Compare of 38 or 40 years, a 16:9
    Timeline of 44, every scale of 60 and more) it is ruling 6's tier: there every middle band
    is narrower than its label, so no two neighbouring years are both labelled — a third of
    the years are bare at the very least — and never all of them.

    ONE band is not this test's to judge: the one the DATA-DATE MARKER stands in. Each of these
    lists has its data date in the middle of the scale, and where the labels fit that band is
    20 to 28 pt wide — its 20-pt label has no place there clear of the marker (LODESTAR 2.2
    leaves it bare). Whether that year may go bare is the oracle's ``year_label_missing`` to
    say, in the family above."""
    years = int(case.traits[1])
    for page in DECK_PAGES:
        facts = deck_facts(pop.deck(case, page)[0])
        assert facts["years"] >= years
        fits = page in pop.YEARS_THAT_FIT.get((case.kind, years), ())
        if fits:
            assert facts["bare years off the marker"] == 0, (case.ident, page)
        else:
            assert 3 * facts["bare years off the marker"] >= facts["years"], (case.ident, page)
            assert facts["bare years"] < facts["years"], (case.ident, page)


# ── S2h: the change log complete ──────────────────────────────────────────────────────────────


@pytest.mark.parametrize(("kind", "page", "name"), _family("S2h"))
def test_no_deck_of_the_population_has_a_fault_its_change_log_owes(
    s2h: str, kind: str, page: str, name: str
) -> None:
    """[S2h] Per swimlane, what its boxes show and what the change-log slides list are,
    together and each once, its entries of the whole change log; every pointer true; the
    counts once; box lines at 7 pt; every line of a change-log slide inside its cell."""
    _none(kind, page, s2h, name)


@pytest.mark.parametrize("page", DECK_PAGES)
def test_a_change_log_that_overflows_ends_the_deck_and_one_that_does_not_adds_no_slide(
    s2h: str, page: str
) -> None:
    """[S2h] KNOWN ANSWERS, per page: 160 changes of one swimlane, and three swimlanes of 60,
    cannot stand in their boxes — the deck ends with change-log slides, and a box points at
    them; a comparison with no change has none; and no Timeline deck ever has one."""
    seen = {j.case.ident: j.facts for j in judged("compare", page)}
    for ident in ("compare-A08-log-one-lane-160", "compare-A09-log-3x60"):
        facts = seen[pop.named(ident).ident]
        assert facts["logs"] >= 1 and facts["boxes that point"] >= 1, (ident, page)
    none = seen[pop.named("compare-A12-log-none").ident]
    assert (none["logs"], none["boxes that point"]) == (0, 0)
    assert sum(1 for f in seen.values() if f["logs"]) >= 5
    # a Compare deck has a change-log slide exactly when one of its boxes points at one
    assert all((f["logs"] > 0) == (f["boxes that point"] > 0) for f in seen.values())
    assert all(j.facts["logs"] == 0 for j in judged("timeline", page))


# ── S2i: every text at the floor — and, last, no fault of any kind ────────────────────────────


@pytest.mark.parametrize(("kind", "page", "name"), _family("S2i"))
def test_no_text_of_any_deck_of_the_population_is_under_seven_points(
    s2i: str, kind: str, page: str, name: str
) -> None:
    """[S2i] Ruling 1, tier B: the legend, the subtitle, the month and year labels, the
    data-date caption, the CHANGE SUMMARY head, a link's tag — every text of every slide."""
    _none(kind, page, s2i, name)


@pytest.mark.parametrize("page", DECK_PAGES)
@pytest.mark.parametrize("kind", CASE_KINDS)
def test_no_slide_of_any_deck_of_the_population_has_a_fault_of_any_kind(
    s2i: str, kind: str, page: str
) -> None:
    """[S2i — the last] THE INVARIANT: zero faults, of any kind, on any slide of any deck, at
    both pages — whoever owes them, and whether or not anyone was given them."""
    hits = [(j.case.ident, f) for j in judged(kind, page) for f in j.faults]
    assert not hits, _deck_report(hits, len(judged(kind, page)))


@pytest.mark.parametrize("kind", CASE_KINDS)
def test_the_count_is_minimal_with_every_rule_switched_on(s2i: str, kind: str) -> None:
    """[S2i — the last] D2 with nothing filtered: a pinned deck is a plan only when NO rule of
    either oracle names it."""
    assert _swept(kind), "no deck of the run paginates: nothing to sweep"
    hits = _minimal(kind, plans_only=False)
    assert not hits, _deck_report(hits, len(_swept(kind)))
