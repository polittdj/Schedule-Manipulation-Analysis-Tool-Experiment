"""Every deck of ``deck_population`` with a timeline CHOSEN (LODESTAR 2.10) — tests only.

``test_onepager_deck`` builds the 761 decks once; :func:`problems` is handed each as its ``Deck``
object there, lays every one of :data:`CHOICES` over it, and says what is wrong: a field changed
that may not, a row that is not what the rulings and the second calendar give, or a fault of the
strip (``timescale_oracle``, and the page oracle's own rules of the data-date line and marker)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import fields, replace
from typing import Any

from reports import page_space_oracle as oracle
from reports import timescale_oracle as cal
from schedule_forensics.reports import onepager_tiers as ot

#: The only fields a choice may set (lead ruling, Design rule 1).
MAY_CHANGE = {"tiers", "year_y0", "year_y1", "today_gaps", "notes"}


def choice(rows: str, fiscal: bool = False) -> ot.Timescale:
    """``"years:long quarters:short"`` as the value a session holds."""
    return ot.Timescale(tuple((r.split(":")[0], r.split(":")[1]) for r in rows.split()), fiscal)


CHOICES: dict[str, ot.Timescale] = {
    "fiscal years, quarters, months": choice("years:long quarters:long months:short", True),
    "months, weeks, days": choice("months:long weeks:long days:short"),
    "years, half years": choice("years:short halves:long"),
    "fiscal quarters alone": choice("quarters:long", True),
    "half years, months": choice("halves:short months:letter", True),
    "half years, quarters": choice("halves:short quarters:short", True),
    "quarters, weeks, days by name": choice("quarters:short weeks:short days:long"),
    "days alone": choice("days:long"),
    "years, months": choice("years:long months:long", True),
}


def bare(page: Any) -> Any:
    """``page`` with its strip and data date only: what the page oracle needs to judge those."""
    more = {"summaries": []} if hasattr(page, "summaries") else {}
    return replace(page, items=[], lanes=[], legend=[], links=[], **more)


def broken_at(page: Any) -> list[tuple[float, float]]:
    """Where the data-date line must be broken in the strip: the height of each row with a label
    within a point of it, rows that touch as one."""
    out: list[tuple[float, float]] = []
    if page.today_x is None:
        return out
    for i, t in enumerate(page.tiers):
        for lb in cal.labels(page):
            left = lb.x - (lb.width / 2 if lb.anchor == "middle" else 0.0)
            if not lb.owner.startswith(f"tier:{i}:"):
                continue
            if left - 1.0 < page.today_x < left + lb.width + 1.0:
                joined = bool(out) and out[-1][1] == t.y0
                out[-1:] = [(out[-1][0], t.y1)] if joined else [*out[-1:], (t.y0, t.y1)]
                break
    return out


def unnamed_said(rows: Sequence[cal.Expected], notes: Sequence[str]) -> list[str]:
    """R-A195-27, -29 and -34: a band without a name because of the data-date marker, because the
    first day's would stand over the swimlane names, or because the slide's edge cuts a period of
    the top row too short, is said; and nothing is said to have none where every band has its
    own."""
    out = []
    for row in rows:
        name = ot.UNITS[row.unit][0].lower()
        said = " ".join(n for n in notes if n.startswith(f"Timeline: {name} are "))
        for words, true in (
            ("one has no name: the red data-date line", row.taken == 1),
            ("two have no name: the red data-date line", row.taken == 2),
            ("first has no name: it would stand over the swimlane names", row.edge),
            ("one has no name: the slide's edge cuts it too short.", row.cut == 1),
            ("two have no name: the slide's edges cut them too short.", row.cut == 2),
            ("A shorter name needs a year beside it, and the red data-date line", row.alone),
        ):
            plain = said.replace("Another has", "one has").replace("Two more have", "two have")
            if (
                words in plain.replace("One has", "one has").replace("Two have", "two have")
            ) != true:
                out.append(f"{row.unit}: {words!r} is {'not ' if true else ''}said in {said!r}")
        if row.taken > 2:
            out.append(f"{row.unit}: {row.taken} bands lost their names to the marker")
    return out


def page_problems(old: Any, new: Any, chosen: ot.Timescale) -> list[str]:
    """What ``chosen`` did to one page that it may not."""
    out = [
        f"{f.name} changed"
        for f in fields(old)
        if f.name not in MAY_CHANGE and getattr(old, f.name) != getattr(new, f.name)
    ]
    if new.notes[: len(old.notes)] != old.notes:
        out.append("the page's own notes changed")
    body = [g for g in old.today_gaps if g[1] > 72.0]
    if [g for g in new.today_gaps if g[1] > 72.0] != body:
        out.append("the data-date line's gaps in the swimlanes changed")
    out += cal.unlike(new, chosen.rows, chosen.fiscal)
    rows, _left = cal.expected(new, chosen.rows, chosen.fiscal)
    out += unnamed_said(rows, new.notes[len(old.notes) :])
    if not new.tiers:
        kept = all(getattr(old, n) == getattr(new, n) for n in MAY_CHANGE - {"notes"})
        if not kept or len(new.notes) == len(old.notes):
            out.append("no row is drawn, and the usual timeline is not left as it was and said")
        return out
    head = [g for g in new.today_gaps if g[1] <= 72.0]
    if head != broken_at(new):
        out.append(f"the data-date line is broken at {head}, its labels stand at {broken_at(new)}")
    return out + [str(f) for f in oracle.faults(bare(new))]


def problems(deck: Any) -> list[str]:
    """Everything wrong with any of :data:`CHOICES` on any page of ``deck``."""
    out = []
    for name, chosen in CHOICES.items():
        pages = ot.timescaled(deck.pages, chosen)
        assert len(pages) == len(deck.pages)
        for k, (old, new) in enumerate(zip(deck.pages, pages, strict=True), start=1):
            out += [f"{name}, page {k}: {p}" for p in page_problems(old, new, chosen)]
    return out
