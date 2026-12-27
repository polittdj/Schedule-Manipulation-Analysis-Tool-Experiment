"""The INSTRUMENTS that judge a chosen timeline (LODESTAR 2.10), proved before anything draws one.

``timescale_oracle`` walks its own calendar, ``page_space_oracle`` and ``deck_oracle`` read a
layout's ``tiers``, and ``page_space_painters`` reads the rows back out of what a painter drew.
Here each is seen right on a strip built by hand from the lead's rulings, and red BY NAME on one
planted fault at a time. The product's own rows are judged in ``test_onepager_timescale.py``.
"""

from __future__ import annotations

import ast
import copy
import datetime as dt
import xml.etree.ElementTree as ET
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from reports import deck_oracle as do
from reports import page_space_oracle as oracle
from reports import page_space_painters as painters
from reports import timescale_oracle as cal
from reports.test_onepager_deck import _kinds, _twin
from reports.test_onepager_page_space import clean

D = dt.date
Rows = tuple[tuple[str, str], ...]


# ── the second calendar, against tables typed by hand ─────────────────────────────────────────

#: ``(first day shown, last day shown, unit, fiscal) -> (each period's first day shown, its long
#: name as a lower row writes it, whole)``. Typed from a wall calendar.
BY_HAND: list[tuple[D, D, str, bool, list[tuple[D, str, bool]]]] = [
    (
        D(2026, 8, 15),
        D(2027, 10, 1),
        "years",
        True,
        [
            (D(2026, 8, 15), "FY2026", False),
            (D(2026, 10, 1), "FY2027", True),
            (D(2027, 10, 1), "FY2028", False),
        ],
    ),
    (
        D(2026, 12, 31),
        D(2028, 1, 1),
        "years",
        False,
        [
            (D(2026, 12, 31), "2026", False),
            (D(2027, 1, 1), "2027", True),
            (D(2028, 1, 1), "2028", False),
        ],
    ),
    (
        D(2026, 10, 1),
        D(2027, 9, 30),
        "halves",
        True,
        [(D(2026, 10, 1), "1st Half", True), (D(2027, 4, 1), "2nd Half", True)],
    ),
    (
        D(2027, 3, 31),
        D(2027, 7, 1),
        "halves",
        False,
        [(D(2027, 3, 31), "1st Half", False), (D(2027, 7, 1), "2nd Half", False)],
    ),
    (
        D(2026, 10, 1),
        D(2027, 9, 30),
        "quarters",
        True,
        [
            (D(2026, 10, 1), "Qtr 1", True),
            (D(2027, 1, 1), "Qtr 2", True),
            (D(2027, 4, 1), "Qtr 3", True),
            (D(2027, 7, 1), "Qtr 4", True),
        ],
    ),
    (
        D(2027, 1, 1),
        D(2027, 12, 30),
        "quarters",
        False,
        [
            (D(2027, 1, 1), "Qtr 1", True),
            (D(2027, 4, 1), "Qtr 2", True),
            (D(2027, 7, 1), "Qtr 3", True),
            (D(2027, 10, 1), "Qtr 4", False),
        ],
    ),
    (
        D(2028, 1, 31),
        D(2028, 3, 31),
        "months",
        True,
        [
            (D(2028, 1, 31), "January", False),
            (D(2028, 2, 1), "February", True),
            (D(2028, 3, 1), "March", True),
        ],
    ),
    (
        D(2027, 1, 1),
        D(2027, 1, 17),
        "weeks",
        False,
        [
            (D(2027, 1, 1), "Jan 1", False),
            (D(2027, 1, 3), "Jan 3", True),
            (D(2027, 1, 10), "Jan 10", True),
            (D(2027, 1, 17), "Jan 17", False),
        ],
    ),
    (
        D(2028, 2, 28),
        D(2028, 3, 1),
        "days",
        False,
        [
            (D(2028, 2, 28), "Mon 2/28", True),
            (D(2028, 2, 29), "Tue 2/29", True),
            (D(2028, 3, 1), "Wed 3/1", True),
        ],
    ),
    (D(1, 1, 1), D(1, 1, 8), "years", True, [(D(1, 1, 1), "FY0001", False)]),
    (
        D(1, 1, 1),
        D(1, 1, 8),
        "weeks",
        False,
        [(D(1, 1, 1), "Jan 1", False), (D(1, 1, 7), "Jan 7", False)],
    ),
]


@pytest.mark.parametrize("row", BY_HAND, ids=lambda r: f"{r[2]}-{r[0]}-{r[3]}")
def test_the_second_calendar_agrees_with_a_wall_calendar(row: Any) -> None:
    first, last, unit, fiscal, want = row
    got = cal.periods(first, last + cal.DAY, unit, fiscal)
    said = [
        (
            p.first,
            cal.names(p, unit, fiscal, top=False, months=False, two=False)["long"],
            p.whole,
        )
        for p in got
    ]
    assert said == want
    assert [p.after for p in got] == [*(p.first for p in got[1:]), last + cal.DAY]


def test_every_name_a_period_may_have_is_these() -> None:
    """One period of each unit, in every form, as the top row and as a lower one: typed."""
    t0, t1 = D(2026, 10, 1), D(2027, 10, 1)

    def said(unit: str, n: int, **how: Any) -> dict[str, str]:
        how = {"top": False, "months": False, "two": True} | how
        return cal.names(cal.periods(t0, t1, unit, True)[n], unit, True, **how)

    assert said("years", 0) == {"long": "FY2027", "short": "FY27"}
    assert said("years", 0, two=False) == {"long": "FY2027"}
    assert said("halves", 1) == {"long": "2nd Half", "short": "H2"}
    assert said("halves", 1, top=True) == {"long": "2nd Half FY2027", "short": "H2 FY27"}
    assert said("quarters", 0, top=True) == {"long": "Qtr 1 FY2027", "short": "Q1 FY27"}
    assert said("months", 0) == {"long": "October", "short": "Oct", "letter": "O"}
    assert said("months", 0, top=True) == {"long": "October 2026", "short": "Oct '26"}
    assert said("months", 0, top=True, two=False) == {"long": "October 2026", "short": "Oct 2026"}
    assert said("weeks", 1) == {"long": "Oct 4", "short": "10/4"}
    assert said("weeks", 1, top=True) == {"long": "Oct 4, '26", "short": "10/4/26"}
    assert said("days", 4) == {"long": "Mon 10/5", "short": "10/5"}
    assert said("days", 4, months=True) == {"long": "Mon 5", "short": "5"}
    assert said("days", 4, top=True) == {"long": "Mon 10/5/26", "short": "10/5/26"}
    early = cal.periods(D(26, 1, 1), D(26, 3, 1), "months", False)[0]
    assert cal.names(early, "months", False, top=True, months=False, two=False) == {
        "long": "January 0026",
        "short": "Jan 0026",
    }


def test_the_second_calendar_shares_no_code_with_the_rows_it_judges() -> None:
    """The advance tables and nothing else of the product: no layout, no calendar of the rows."""
    source = Path(cal.__file__).read_text(encoding="utf-8")
    product = [
        f"{node.module}.{alias.name}"
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("schedule_forensics")
        for alias in node.names
    ]
    assert product == ["schedule_forensics.reports.onepager_metrics"]


# ── a strip by hand ───────────────────────────────────────────────────────────────────────────


def strip(slide: dict[str, Any], rows: Rows, fiscal: bool = False, size: int = 0) -> dict[str, Any]:
    """``slide`` with ``rows`` in its strip: every place, size and stroke from the rulings, every
    period from the second calendar, no word of the product. ``size``: which of a lower row's two
    sizes."""
    lay = copy.deepcopy(slide)
    t0, t1 = D.fromisoformat(lay["t0"]), D.fromisoformat(lay["t1"])
    x0, x1, foot = lay["x0"], lay["x1"], lay["lanes_y1"]
    two = cal._two_digits(cal.walk(t0, t1, fiscal))

    def x(d: D) -> float:
        return float(x0 + (d - t0).days / (t1 - t0).days * (x1 - x0))

    tiers: list[dict[str, Any]] = []
    for i, (unit, form) in enumerate(rows):
        y0, y1 = cal.PLACES[len(rows)][i]
        sizes = cal.SIZES[len(rows)][i]
        type_ = sizes[min(size, len(sizes) - 1)]
        months = any(u == "months" for u, _f in rows[:i])
        bands = []
        for n, p in enumerate(cal.periods(t0, t1, unit, fiscal)):
            a, b = x(p.first), x(p.after)
            text = cal.names(p, unit, fiscal, top=i == 0, months=months, two=two)[form]
            width = cal.widest(text, type_)
            at: float | None = {"weeks": a + 1.0, "days": a}.get(unit, (a + b) / 2)
            if (
                b - a < width + 2.0
                or (unit == "weeks" and not p.opens)
                or (unit == "days" and a - width / 2 < x0 - 4.0)
            ):
                at = None
            bands.append(
                {"x0": a, "x1": b, "label": "" if at is None else text, "label_x": at}
                | {"label_w": width, "shade": n % 2}
            )
        tiers.append(
            {"unit": unit, "form": form, "y0": y0, "y1": y1}
            | {"base": (y0 + y1) / 2 + 0.35 * type_[0], "pt": type_[0], "track": type_[1]}
            | {"export_pt": type_[2], "bold": type_[3], "bands": bands, "lines": []}
            | {"anchor": "start" if unit == "weeks" else "middle"}
            | {"style": "solid" if i == 0 else "dotted" if i == len(rows) - 1 else "header"}
            | {"rule": None if i == 0 else [x0, x1, y0]}
        )
    lay |= {"tiers": tiers, "year_y0": tiers[0]["y0"], "year_y1": tiers[-1]["y0"]}
    crossing = [
        (lb.x - w * lb.width, lb.x + (1 - w) * lb.width, int(lb.owner.split(":")[1]))
        for lb in cal.labels(lay)
        for w in [0.5 if lb.anchor == "middle" else 0.0]
    ]
    for i, t in enumerate(tiers):
        edges = [b["x0"] for b in t["bands"]] + ([x1] if i == 0 else [])
        for at in edges:
            y, end = t["y0"], t["y1"] if t["style"] == "header" else foot
            for k in range(i, len(tiers)):
                if any(a - 0.5 < at < b + 0.5 for a, b, row in crossing if row == k):
                    if tiers[k]["y0"] > y:
                        t["lines"].append([at, y, tiers[k]["y0"]])
                    y = tiers[k]["y1"]
            if end > y:
                t["lines"].append([at, y, end])
    lay["today_gaps"] = [[lay["year_y0"], 72.0]] if lay["today_x"] is not None else []
    return lay


def slide(t0: str, t1: str, *, today: float | None = None) -> dict[str, Any]:
    return clean() | {"t0": t0, "t1": t1, "today_x": today, "items": []}


YQM: Rows = (("years", "long"), ("quarters", "long"), ("months", "short"))
MWD: Rows = (("months", "long"), ("weeks", "long"), ("days", "short"))


def _cut_halves() -> dict[str, Any]:
    """R-A195-34: 21 days of H2 FY26 and 20 of H1 FY30 at the slide's edges, too short for a name
    with its year, named without it."""
    lay = slide("2026-09-10", "2029-10-21")
    lay = strip(lay, (("halves", "short"),), True)
    for n, text in ((0, "H2"), (-1, "H1")):
        b = _band(lay, 0, n)
        assert b["label_x"] is None and b["x1"] - b["x0"] > 12.0
        wide = cal.widest(text, cal.SIZES[1][0][0])
        b.update(label=text, label_x=(b["x0"] + b["x1"]) / 2, label_w=wide)
    return lay


#: Strips a painter could be handed: fiscal and calendar, three rows, two and one, weeks and days.
GOOD: dict[str, Callable[[], dict[str, Any]]] = {
    "fiscal-year": lambda: strip(slide("2026-10-01", "2027-10-01"), YQM, True),
    "calendar-cut": lambda: strip(slide("2026-08-15", "2028-02-10"), YQM[:2] + YQM[2:]),
    "halves": lambda: strip(slide("2026-10-01", "2029-10-01"), (("halves", "short"),), True),
    "halves-cut": _cut_halves,
    "halves-cut-wide": lambda: strip(
        slide("2026-06-01", "2029-10-01"), (("halves", "short"),), True
    ),
    "two-rows": lambda: strip(
        slide("2026-10-01", "2029-10-01"), (("years", "short"), ("halves", "long")), True
    ),
    "days": lambda: strip(slide("2027-01-15", "2027-03-01"), MWD),
    "leap": lambda: strip(slide("2028-02-20", "2028-03-10"), MWD, size=1),
}


@pytest.mark.parametrize("name", GOOD)
def test_a_strip_built_from_the_rulings_has_no_fault(name: str) -> None:
    lay = GOOD[name]()
    assert [str(f) for f in oracle.faults(lay)] == []
    roles = [t.role for t in oracle.scene(lay).texts]
    assert roles.count(oracle.TIER_ROLE) == len(cal.labels(lay)) > 0
    assert "year" not in roles and "month" not in roles  # drawn INSTEAD of the usual two


# ── one planted fault at a time ───────────────────────────────────────────────────────────────


def _band(lay: dict[str, Any], row: int, n: int) -> dict[str, Any]:
    got: dict[str, Any] = lay["tiers"][row]["bands"][n]
    return got


def _wide(lay: dict[str, Any]) -> None:
    b = _band(lay, 1, 0)
    b["label_x"] += (b["x1"] - b["x0"]) / 2


def _touching(lay: dict[str, Any]) -> None:
    """Days: the 20th's label pushed right against the 21st's."""
    days = [b for b in lay["tiers"][2]["bands"] if b["label"] in ("20", "21")]
    days[0]["label_x"] = days[1]["label_x"] - days[1]["label_w"] - 0.2


def _edge(lay: dict[str, Any]) -> None:
    """The first two quarters meet a day late."""
    day = (lay["x1"] - lay["x0"]) / 365
    _band(lay, 1, 0)["x1"] += day
    _band(lay, 1, 1)["x0"] += day


def _hairline(lay: dict[str, Any]) -> None:
    lay["tiers"][1]["rule"][2] += 4.0


def _stroke(lay: dict[str, Any]) -> None:
    """The top row's stroke at the second quarter's start, not broken, moved under a letter."""
    lay["tiers"][2]["lines"].append([_band(lay, 2, 3)["label_x"], 64.0, 72.0])


def _set(row: int, **over: Any) -> Callable[[dict[str, Any]], None]:
    return lambda lay: lay["tiers"][row].update(over)


def _say(row: int, n: int, text: str) -> Callable[[dict[str, Any]], None]:
    return lambda lay: _band(lay, row, n).update(label=text)


def _nameless(lay: dict[str, Any]) -> None:
    """The year over the first quarter loses its name: that quarter's is bare."""
    _band(lay, 0, 0).update(label="", label_x=None)


def _alone(lay: dict[str, Any]) -> None:
    """The half year beside the cut one loses its name, and with it the year."""
    _band(lay, 0, 1).update(label="", label_x=None)


def _wordless(lay: dict[str, Any]) -> None:
    for b in lay["tiers"][1]["bands"]:
        b.update(label="", label_x=None)


def _swap_rows(lay: dict[str, Any]) -> None:
    lay["tiers"].reverse()


def _drop_line(lay: dict[str, Any]) -> None:
    lay["tiers"][2]["lines"].pop(4)


def _drop_band(lay: dict[str, Any]) -> None:
    lay["tiers"][2]["bands"].pop(4)


def _narrow_claim(lay: dict[str, Any]) -> None:
    _band(lay, 0, 0)["label_w"] = 10.0


#: ``what: (the strip, the break, the kinds it must raise)`` — every kind has one at least.
PLANTED: dict[str, tuple[str, Callable[[dict[str, Any]], None], set[str]]] = {
    "a label past its band": ("fiscal-year", _wide, {"tier_label"}),
    "two labels touching": ("days", _touching, {"tier_label", "tier_touch"}),
    "a band edge off by a day": ("fiscal-year", _edge, {"tier_edge"}),
    "a hairline through a letter": ("fiscal-year", _hairline, {"tier_line"}),
    "a stroke through a letter": ("fiscal-year", _stroke, {"tier_line"}),
    "a stroke missing": ("fiscal-year", _drop_line, {"tier_line"}),
    "a band missing": ("fiscal-year", _drop_band, {"tier_edge"}),
    "a fiscal year named for its start": ("fiscal-year", _say(0, 0, "FY2026"), {"tier_name"}),
    "a fiscal year without FY": ("fiscal-year", _say(0, 0, "2027"), {"tier_name"}),
    "a week named for its Monday": ("days", _say(1, 1, "Jan 18"), {"tier_name"}),
    "one quarter in another form": ("fiscal-year", _say(1, 2, "Q3"), {"tier_name"}),
    "a bare quarter under no year": ("fiscal-year", _nameless, {"tier_name"}),
    "a whole half year without its year": ("halves", _say(0, 1, "H2"), {"tier_name"}),
    "a cut half year with room for its year": ("halves-cut-wide", _say(0, 0, "H2"), {"tier_name"}),
    "a cut half year by the wrong name": ("halves-cut", _say(0, 0, "H1"), {"tier_name"}),
    "a cut half year beside none with its year": ("halves-cut", _alone, {"tier_name"}),
    "a row with no word": ("fiscal-year", _wordless, {"tier_name"}),
    "the longest unit not on top": ("fiscal-year", _swap_rows, {"tier_row"}),
    "a row a point low": ("fiscal-year", _set(1, y0=57.0), {"tier_row"}),
    "a row in another size": ("fiscal-year", _set(2, pt=6.5), {"tier_row"}),
    "a lower row in bold": ("fiscal-year", _set(1, bold=True), {"tier_row"}),
    "a baseline a point low": ("fiscal-year", _set(1, base=63.0), {"tier_row"}),
    "a middle row stroked down the slide": ("fiscal-year", _set(1, style="dotted"), {"tier_line"}),
    "less room than the widest face": ("fiscal-year", _narrow_claim, {"tier_label"}),
}


@pytest.mark.parametrize("what", PLANTED)
def test_a_planted_fault_is_named(what: str) -> None:
    name, plant, want = PLANTED[what]
    lay = GOOD[name]()
    assert oracle.faults(lay) == []
    plant(lay)
    raised = {f.kind for f in oracle.faults(lay)}
    assert want <= raised, (what, raised)


def test_every_kind_of_the_rows_has_a_planted_fault() -> None:
    assert {k for _n, _p, kinds in PLANTED.values() for k in kinds} == set(cal.TIER_FAULT_KINDS)
    assert set(cal.TIER_FAULT_KINDS) <= set(oracle.FAULT_KINDS)


def test_a_year_name_under_the_data_dates_marker_or_line_is_named() -> None:
    """The rules every text is held to hold for these: the marker's tip in the year, and the line
    through a lower row's label with no gap declared for it."""
    lay = GOOD["fiscal-year"]()
    lay["today_x"] = _band(lay, 0, 0)["label_x"]
    assert "marker_on_text" in {f.kind for f in oracle.faults(lay)}
    lay = GOOD["fiscal-year"]()
    lay["today_x"] = _band(lay, 2, 5)["label_x"]
    lay["today_gaps"] = [[64.0, 72.0]]
    assert oracle.faults(lay) == []
    lay["today_gaps"] = []
    assert {f.kind for f in oracle.faults(lay)} == {"today_line_on_text"}


# ── the deck ──────────────────────────────────────────────────────────────────────────────────


def _chosen_deck() -> tuple[dict[str, Any], Any]:
    deck, expect = _twin()
    deck["pages"] = [
        strip(p, (("years", "long"), ("quarters", "short")), True) | {"today_gaps": p["today_gaps"]}
        for p in deck["pages"]
    ]
    for page in deck["pages"]:
        body = [g for g in page["today_gaps"] if g[1] > 72.0]
        page["today_gaps"] = [[48.0, 72.0], *body]
    return deck, expect


def test_a_deck_whose_pages_have_different_rows_is_timescale_differs() -> None:
    """The rows are one answer a deck: page 2 with one form, one edge or no row of its own is
    named, and how far each page's strokes run is that page's own."""
    deck, expect = _chosen_deck()
    p1, p2 = deck["pages"]
    assert _kinds(deck, expect) == []
    longer = copy.deepcopy(p2)
    for t in longer["tiers"]:
        t["lines"] = [[x, a, b + 9.0 if b > 72.0 else b] for x, a, b in t["lines"]]
    assert longer["tiers"] != p2["tiers"] and do._strip(longer) == do._strip(p1)
    for change in (
        lambda p: p["tiers"][1].update(form="long"),
        lambda p: p["tiers"][1]["bands"][0].update(x1=p["tiers"][1]["bands"][0]["x1"] + 1),
        lambda p: p.pop("tiers"),
    ):
        deck, expect = _chosen_deck()
        change(deck["pages"][1])
        assert "timescale_differs" in _kinds(deck, expect)


# ── the readers of what a painter drew ────────────────────────────────────────────────────────


def _ink(lay: dict[str, Any], *, export: bool) -> list[painters.RowInk]:
    """What a painter that draws ``lay`` exactly leaves on the slide."""
    out = []
    for i, t in enumerate(lay["tiers"]):
        pt = t["export_pt"] if export else t["pt"]
        base = t["base"] + 0.35 * (pt - t["pt"])
        out.append(
            painters.RowInk(
                t["unit"],
                tuple(
                    (b["label"], b["label_x"], base, pt, t["bold"])
                    for b in t["bands"]
                    if b["label_x"] is not None
                ),
                tuple((b["x0"], b["x1"], bool(b["shade"])) for b in t["bands"]) if not i else (),
                tuple((a, b, c) for a, b, c in t["lines"]),
                None if t["rule"] is None else tuple(t["rule"]),
            )
        )
    return out


@pytest.mark.parametrize("export", [False, True], ids=["page", "export"])
def test_a_row_missing_from_one_painter_is_named(export: bool) -> None:
    lay = GOOD["two-rows"]()
    ink = _ink(lay, export=export)
    assert painters.rows_problems(ink, lay, export=export) == []
    assert painters.rows_problems(ink[:1], lay, export=export) == [
        "the rows drawn are ['years'], the layout has ['years', 'halves']",
        "the halves row is missing",
    ]
    # the page's size read off an export, a label, a band's shade, a stroke, the hairline
    assert painters.rows_problems(ink, lay, export=not export) != []
    for part, said in (
        ({"labels": ink[1].labels[1:]}, "halves label"),
        ({"strokes": ink[1].strokes[:-1]}, "halves line"),
        ({"rule": None}, "halves rule"),
    ):
        broken = [ink[0], painters.replace(ink[1], **part)]
        assert any(p.startswith(said) for p in painters.rows_problems(broken, lay, export=export))
    flat = painters.replace(ink[0], bands=tuple((a, b, False) for a, b, _s in ink[0].bands))
    assert any(
        p.startswith("years band")
        for p in painters.rows_problems([flat, ink[1]], lay, export=export)
    )


#: One row as each exporter would write it: a shaded band, a label, a stroke and a hairline.
_PPTX = """<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
 xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
<p:sp><p:nvSpPr><p:cNvPr id="1" name="Timescale years band"/></p:nvSpPr><p:spPr><a:xfrm>
<a:off x="1270000" y="609600"/><a:ext cx="127000" cy="152400"/></a:xfrm><a:solidFill>
<a:srgbClr val="EEEEEE"/></a:solidFill></p:spPr></p:sp>
<p:sp><p:nvSpPr><p:cNvPr id="2" name="Timescale years label: FY27"/></p:nvSpPr><p:spPr><a:xfrm>
<a:off x="1270000" y="609600"/><a:ext cx="127000" cy="152400"/></a:xfrm></p:spPr><p:txBody><a:p>
<a:pPr algn="ctr"/><a:r><a:rPr sz="800" b="1"/><a:t>FY27</a:t></a:r></a:p></p:txBody></p:sp>
<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="3" name="Timescale years line"/></p:nvCxnSpPr><p:spPr><a:xfrm>
<a:off x="1270000" y="609600"/><a:ext cx="0" cy="1270000"/></a:xfrm></p:spPr></p:cxnSp>
<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="4" name="Timescale months rule"/></p:nvCxnSpPr><p:spPr><a:xfrm>
<a:off x="1270000" y="762000"/><a:ext cx="1270000" cy="0"/></a:xfrm></p:spPr></p:cxnSp>
</p:sld>"""
_PDF = """% Timescale years band
q 0.9 0.9 0.9 rg 100 480 10 12 re f Q
% Timescale years label: FY27
q BT 100 Tz 1 0 0 1 96 483.2 Tm 0 0 0 rg /F2 8 Tf (FY27) Tj ET Q
% Timescale years line
q 0 0 0 RG 0.6 w 100 492 m 100 392 l S Q
% Timescale months rule
q 0 0 0 RG 0.6 w 100 480 m 200 480 l S Q
"""


def test_the_readers_of_the_two_exports_read_what_is_there() -> None:
    """A slide and a page typed by hand: a band, a label, a stroke and a hairline, each back with
    its own numbers."""
    years, months = painters.pptx_rows(ET.fromstring(_PPTX), "EEEEEE")
    assert years == painters.RowInk(
        "years", (("FY27", 105.0, 54 + 2.8, 8.0, True),), ((100.0, 110.0, True),), ((100, 48, 148),)
    )
    assert months.rule == (100.0, 200.0, 60.0)
    years, months = painters.pdf_rows(_PDF, "0.9 0.9 0.9")
    ((text, at, base, pt, bold),) = years.labels
    assert (text, round(base, 6), pt, bold) == ("FY27", 56.8, 8.0, True)
    assert at == pytest.approx(96 + 8 * (0.611 + 0.667 + 0.556 * 2) / 2, abs=0.02)
    assert (years.bands, years.strokes) == (((100.0, 110.0, True),), ((100.0, 48.0, 148.0),))
    assert months.rule == (100.0, 200.0, 60.0)
    squeezed = painters.pdf_rows(_PDF.replace("100 Tz", "62.91 Tz"), "0.9 0.9 0.9")
    assert squeezed[0].labels == ()  # a squeezed label is not read: it is missing, by name
