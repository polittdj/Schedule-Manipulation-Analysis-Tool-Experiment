"""The % complete after a bar's name (LODESTAR 2.10; rulings R-A195-18, 20 and 22), READ BACK out
of the PowerPoint and the PDF, and judged against the schedule files' own XML.

Eleven decks through real sessions (``percent_kit``: the operator's 18 tasks and his pair among
them, both ways round, in date windows, several schedules on one Timeline, stopped tasks, a bar
added by hand). Every bar in progress, a summary's too, has the file's own number after its name;
no finished bar, none not begun, no milestone, no removed row and no hand item has one; no number
stands on a line without its name; and the legend says whose number it is, once, on the slides
that hold one."""

from __future__ import annotations

import re
import zipfile
from functools import cache
from io import BytesIO

import percent_kit as pk
import pytest
from test_lodestar_lane_colours import GEN

from reports import percent_oracle as po
from reports import split_paint
from schedule_forensics.web import onepager_actions as oa
from schedule_forensics.web.htmlkit import CUI_MARKING

NAMES = list(pk.DECKS)
EXPORT = {
    ("timeline", "pptx"): oa.onepager_pptx,
    ("timeline", "pdf"): oa.onepager_pdf,
    ("compare", "pptx"): oa.compare_pptx,
    ("compare", "pdf"): oa.compare_pdf,
}


@cache
def _file(name: str, kind: str) -> bytes:
    got = EXPORT[pk.DECKS[name].page, kind](pk.made(name), pk.TODAY, CUI_MARKING, GEN, pk.TODAY)
    assert not isinstance(got, str), got
    return bytes(got.content)


def _slides(data: bytes, kind: str) -> list[po.Slide]:
    if kind == "pptx":
        return [po.from_pptx(s) for s in split_paint.slides(data)]
    return [po.from_pdf(p) for p in split_paint.pages(data)]


@pytest.mark.parametrize("kind", ["pptx", "pdf"])
@pytest.mark.parametrize("name", NAMES)
def test_every_bar_in_progress_says_the_files_own_percent(name: str, kind: str) -> None:
    assert pk.problems(name, _slides(_file(name, kind), kind)) == []


def test_the_operators_numbers_are_these() -> None:
    """Typed from the research that read the raw file before anything was built (PERCENT-A195)."""
    said = {d.uid: d.number for d in pk.DECKS["his 18 tasks"].want() if d.number}
    assert said == {
        "6528": "58%", "5542": "90%", "5541": "95%", "5540": "88%", "5543": "90%",
        "5570": "33%", "6998": "79%", "6997": "51%", "6531": "45%",
    }  # fmt: skip


def test_the_two_exports_say_the_same_words() -> None:
    for name in NAMES:
        deck, pdf = (
            [[r.lines for r in s.readings] for s in _slides(_file(name, kind), kind)]
            for kind in ("pptx", "pdf")
        )
        assert deck == pdf, name


def test_the_legends_key_is_a_bare_percent_sign_in_both_exports() -> None:
    """R-A195-20: the letters where another entry has its symbol, once on each slide."""
    for name in ("his 18 tasks", "his pair"):
        (slide,) = split_paint.slides(_file(name, "pptx"))
        keys = [
            "".join(t.text or "" for t in sp.iter(f"{split_paint.A}t"))
            for sp in slide.iter(f"{split_paint.P}sp")
            if next(sp.iter(f"{split_paint.P}cNvPr")).get("name") == "Legend: % complete"
        ]
        (page,) = split_paint.pages(_file(name, "pdf"))
        drawn = [ops for block, ops in page if block == "Legend: % complete"]
        assert keys == ["%"] and len(drawn) == 1 and "(%) Tj" in drawn[0], name


#: A fault planted in the PowerPoint's own XML: what is replaced, by what, and the rule it breaks.
#: lead note: the number is a run of its own since R-A196-3 (WAS: the end of the name's).
PLANTED = {
    "a point off": (r">58%<", r">57%<", "wrong"),
    "a number gone": (r">58%<", r"><", "missing"),
    "no legend": (r">The file's own % complete<", r">Percent<", "legend"),
}


@pytest.mark.parametrize("what", list(PLANTED))
def test_a_fault_planted_in_the_file_is_named(what: str) -> None:
    old, new, rule = PLANTED[what]
    out = BytesIO()
    with (
        zipfile.ZipFile(BytesIO(_file("his 18 tasks", "pptx"))) as have,
        zipfile.ZipFile(out, "w") as made,
    ):
        for part in have.namelist():
            data = have.read(part)
            if part == "ppt/slides/slide1.xml":
                text, n = re.subn(old, new, data.decode())
                assert n == 1
                data = text.encode()
            made.writestr(part, data)
    assert po.rules(pk.problems("his 18 tasks", _slides(out.getvalue(), "pptx"))) == {rule}
