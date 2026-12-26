"""No letter and no digit of a text inside a bar is lost in the PowerPoint or in the PDF, read from
the PIXELS of the rendered slide (LODESTAR 2.10, R-A196-10): LibreOffice draws the PowerPoint,
poppler the PDF, and of every letter nine tenths of its solid pixels or more have 3:1 on the ground
under them (``reports/letter_ink.py``). Until R-A196-10 a white "1" on the white end mark was gone,
and 11/6/25 read as 1/6/25.

CI runs this module in its ``browser`` job with LibreOffice, Carlito and poppler installed, where a
skip is a failure."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any

import look_kit as lk
import pytest
import test_lodestar_look_exports as ex
import timescale_kit as kit

from reports import letter_ink as ink
from reports import page_space_painters as painters
from schedule_forensics.reports import pdf as pdf_mod
from schedule_forensics.reports import pptx as pp

PAINTERS = {"pptx": pp._Slide, "pdf": pdf_mod._Page}
#: ``label size -> (bars, swimlanes, slides a colour)`` that give it.
SIZES = {14.0: (16, 1, 2), 9.0: (28, 1, 1), 6.7: (36, 3, 1), 5.0: (48, 3, 1)}


def _read(
    page: str, kind: str, deck: Any, folder: Path, strip: tuple[float, float] = (90.0, 870.0)
) -> list[ink.Read]:
    if kind == "pptx":
        painters.tool("soffice")
        if not ink.CARLITO.exists():
            pytest.skip("Carlito is not installed: LibreOffice sets Calibri's letters elsewhere")
    painters.tool("pdftoppm")
    bars = [
        [
            (p.x0, p.y - lay.bar_h / 2, p.x1, p.y + lay.bar_h / 2)
            for p in lay.items
            if p.x0 is not None and pp.finished_runs(p)
        ]
        for lay in deck.pages
    ]
    dpi = round(3000 / min(lay.label_pt for lay in deck.pages))
    return ink.letters(
        kind, lambda: ex._file(page, deck, kind), PAINTERS[kind], bars, dpi, strip, folder
    )


def _on_every_digit(page: str, size: float) -> Any:
    """The slides of 11/6/25 at ``size``, in each of the ten colours, the last point of the finished
    part at four places of each digit and stroke: before it, on its stem, in it and after it."""
    bars, lanes, times = SIZES[size]
    deck = kit.deck_of(lk.dated(page, bars, lanes), page)
    (lay,) = deck.pages
    assert abs(lay.label_pt - size) < 0.1 and len(lay.items) == bars
    first = lay.items[0]
    assert first.start_label == "11/6/25" and first.start_inside
    seen = next(b for b in ex._bars(ex._file(page, deck, "pdf"), "pdf") if b.letters)
    ends = [
        x.x0 + (x.x1 - x.x0 + 1) * k / 4
        for x in seen.letters
        if x.of == "Start date"
        for k in (1, 2, 3, 4)
    ]
    assert len(ends) == 28 <= bars * times
    pages = [
        replace(q, lanes=[replace(lane, color=color) for lane in q.lanes])
        for color in range(10)
        for q in [lay] * times
    ]
    many = replace(deck, pages=type(deck.pages)(pages))
    return lk.swept(many, lambda n: ends[(n % (bars * times)) % len(ends)])


@pytest.mark.parametrize("kind", ex.KINDS)
@pytest.mark.parametrize("size", list(SIZES))
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_date_reads_as_itself_wherever_the_finished_part_ends(
    page: str, size: float, kind: str, tmp_path: Path
) -> None:
    deck = _on_every_digit(page, size)
    first = deck.pages[0].items[0]
    read = _read(page, kind, deck, tmp_path, (first.x0 - 1, first.start_w + 8))
    bars = sum(len(lay.items) for lay in deck.pages)
    assert len(read) >= 7 * bars  # every digit and every stroke was found
    assert ink.lost(read) == []


def _through_every_text(page: str, kinds: Any, steps: int) -> Any:
    """``steps`` slides of each slide of the ten colours, the finished part of each bar ending in
    another place of its texts on each."""
    state = lk.timeline(kinds) if page == "timeline" else lk.compare(kinds)
    deck = kit.deck_of(state, page)
    seen = [b for b in ex._bars(ex._file(page, deck, "pdf"), "pdf") if b.pieces]
    seen = [b for b in seen if b.name != ex.look.LEGEND]
    pages = [q for q in deck.pages for _ in range(steps)]
    first = [sum(len(q.items) for q in deck.pages[:n]) for n in range(len(deck.pages))]
    where = [
        (first[n] + i, k)
        for n, q in enumerate(deck.pages)
        for k in range(steps)
        for i in range(len(q.items))
    ]

    def end(n: int) -> float:
        bar, k = where[n]
        x = seen[bar].letters[(11 * k + 7 * bar) % len(seen[bar].letters)]
        return float(x.x0 + (x.x1 - x.x0 + 1) * ((3 * k + bar) % 7) / 6)

    return lk.swept(replace(deck, pages=type(deck.pages)(pages)), end)


@pytest.mark.parametrize("kind", ex.KINDS)
@pytest.mark.parametrize(
    ("page", "kinds"),
    [("timeline", lk.SWEPT), ("compare", lk.SWEPT), ("timeline", lk.SPLITS)],
    ids=["timeline", "compare", "split bars"],
)
def test_every_letter_reads_wherever_the_finished_part_ends(
    page: str, kinds: Any, kind: str, tmp_path: Path
) -> None:
    """Under a start date, a name and a finish date, in the ten colours."""
    deck = _through_every_text(page, kinds, 8)
    read = _read(page, kind, deck, tmp_path)
    assert len(read) > 15 * sum(len(lay.items) for lay in deck.pages)
    assert ink.lost(read) == []


@pytest.mark.parametrize("kind", ex.KINDS)
@pytest.mark.parametrize("name", [n for n in ex.TEN if "right" not in n] + ["his 18 tasks"])
def test_every_letter_of_the_decks_as_they_are_reads(name: str, kind: str, tmp_path: Path) -> None:
    page, deck, _want = ex._deck(name)
    read = _read(page, kind, deck, tmp_path)
    assert len(read) > (90 if "18" in name else 200)
    assert ink.lost(read) == []


#: ``what is broken -> (the painter's name, what it is instead, the colours a letter is lost in)``.
BROKEN: dict[str, tuple[str, Any, set[int]]] = {
    "the end mark under a digit": (
        "end_mark",
        lambda lay, p, places: pp.finished_mark(p),
        set(range(10)),
    ),
    "a third of a digit on the finished part": ("_ON_PART", 0.33, {1, 4, 5}),
}


@pytest.mark.parametrize("kind", ex.KINDS)
@pytest.mark.parametrize("what", list(BROKEN))
def test_mutation_a_lost_digit_is_named_in_every_colour_it_is_lost_in(
    what: str, kind: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The instrument's own teeth, at 9 pt; one slide a colour, so a slide's number is its colour's:
    the end mark takes white letters, the finished part black ones (Orange, Gold and Teal)."""
    name, value, colours = BROKEN[what]
    monkeypatch.setattr(pp, name, value)
    if hasattr(pdf_mod, name):
        monkeypatch.setattr(pdf_mod, name, value)
    deck = _on_every_digit("timeline", 9.0)
    first = deck.pages[0].items[0]
    read = _read("timeline", kind, deck, tmp_path, (first.x0 - 1, first.start_w + 8))
    assert {r.page for r in ink.lost(read)} == colours
