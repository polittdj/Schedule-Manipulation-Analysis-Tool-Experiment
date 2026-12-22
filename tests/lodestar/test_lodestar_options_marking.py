"""LAW 1 over LODESTAR 2.8.1's options: the marking on an export that uses one, and in a session
that restores one (verifier A192, F2 and F3).

A swimlane's background and Compare's "Pushed by / Why" each change what the two painters draw and
which format the record is written in. The marking must not follow either:

* **the two strips** of every slide of the PowerPoint and of every page of the PDF carry the
  session's marking, both markings, whichever option is in use. Mutants that blanked them only
  where a background was chosen (L02 the PowerPoint, L04 the PDF) or where a box said "pushed by
  UID" (L05) lived through every test there was;
* **a file may raise the session's marking, never lower it** (the operator, R-105), and that holds
  for the EXTENDED records too: format 6 (2.8.0's colours) and format 7, on every carrier. A mutant
  that let an extended Unclassified file lower a CUI session (L01; L03 for format 7 alone) lived
  through every test there was.

Both sentences are typed here, and the strips are read out of the files by the name the painter
gives each (the PowerPoint) and by the text shown on each page (the PDF).
"""

from __future__ import annotations

import html
import io
import re
import zipfile
from typing import Any

import pytest
import test_lodestar_hand_items as hand
import test_lodestar_pushed_by as pushed
from test_lodestar_join_restore_marking import _pdf_shown, _pdf_streams
from test_lodestar_lane_colours import _restore, _without_record

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import onepager_actions as oa
from schedule_forensics.web.lodestar_shell import marking
from schedule_forensics.web.onepager import onepager_deck
from schedule_forensics.web.onepager_compare import onepager_compare_deck

TODAY = pushed.TODAY
GEN = "LODESTAR"
#: The two sentences, typed.
CUI = "Controlled Unclassified Information • CUI"
UNC = "Unclassified • no CUI controls asserted"
KINDS = ("pptx", "pdf", "xlsx", "stripped")
#: ``option -> (page, the format its record is written in)``: each background alone, both, the
#: switch alone, and the switch over a background — and 2.8.0's colour, the older extension.
OPTIONS = {
    "colour": ("timeline", 6),
    "white": ("timeline", 7),
    "grey": ("timeline", 7),
    "both": ("timeline", 7),
    "compare-colour": ("compare", 6),
    "compare-white": ("compare", 7),
    "compare-grey": ("compare", 7),
    "push": ("compare", 7),
    "push-grey": ("compare", 7),
}


def _session(option: str, *, unclassified: bool) -> LodestarState:
    """A session whose exported page uses ``option``; the Compare is of two schedules (seven
    slips between them), the Timeline the example list."""
    page = OPTIONS[option][0]
    st = hand.example() if page == "timeline" else pushed._pair()
    deck = (onepager_deck if page == "timeline" else onepager_compare_deck)(st, TODAY)
    assert deck is not None
    lanes = list(dict.fromkeys(ln.name for p in deck.pages for ln in p.lanes))
    chosen = {
        "colour": {"lane1": lanes[0], "colour1": "Rose"},
        "white": {"lane1": lanes[0], "ground1": "White"},
        "grey": {"lane1": lanes[0], "ground1": "Grey"},
        "both": {"lane1": lanes[0], "ground1": "White", "lane2": lanes[-1], "ground2": "Grey"},
    }.get(option.removeprefix("compare-").removeprefix("push-"))
    if chosen:
        hand.act(st, "colours", page, **chosen)
    if option.startswith("push"):
        hand.act(st, "push", "compare", push="on")
    st.unclassified = unclassified
    return st


def _exports(st: LodestarState, page: str) -> dict[str, bytes]:
    """The three files as the server writes them: the marking handed over is the session's."""
    said = marking(st.unclassified)[1]
    stem = "onepager" if page == "timeline" else "compare"
    pptx = getattr(oa, f"{stem}_pptx")(st, TODAY, said, GEN, TODAY)
    pdf = getattr(oa, f"{stem}_pdf")(st, TODAY, said, GEN, TODAY)
    book = getattr(oa, f"{stem}_workbook")(st, TODAY, TODAY, GEN)
    assert not isinstance(pptx, str) and not isinstance(pdf, str) and not isinstance(book, str)
    return {"pptx": pptx.content, "pdf": pdf.content, "xlsx": render_xlsx(book)}


def _strips(deck: bytes) -> list[dict[str, str]]:
    """Per slide, ``{the marking strip's name: the text it shows}``."""
    out = []
    with zipfile.ZipFile(io.BytesIO(deck)) as z:
        names = [n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
        for name in sorted(names):
            shapes = re.findall(r"<p:sp>.*?</p:sp>", z.read(name).decode("utf-8"), re.S)
            strips: dict[str, str] = {}
            for shape in shapes:
                named = re.search(r'name="(CUI marking \([^"]*\))"', shape)
                if named:
                    text = "".join(re.findall(r"<a:t>([^<]*)</a:t>", shape))
                    strips[named.group(1)] = html.unescape(text)
            out.append(strips)
    return out


@pytest.mark.parametrize("unclassified", [False, True], ids=["cui", "unclassified"])
@pytest.mark.parametrize("option", list(OPTIONS))
def test_every_export_that_uses_an_option_carries_the_marking_twice_on_every_slide(
    option: str, unclassified: bool
) -> None:
    """F2. Red on L02 and L04 (a background in use) and on L05 (a box that says "pushed by UID")."""
    page, number = OPTIONS[option]
    want, other = (UNC, CUI) if unclassified else (CUI, UNC)
    st = _session(option, unclassified=unclassified)
    rec: dict[str, Any] = sp.build_payload(st, page, program=GEN)["lodestar"]
    assert rec["format"] == number, "the control: the option IS in use"
    files = _exports(st, page)
    if option.startswith("push"):
        with zipfile.ZipFile(io.BytesIO(files["pptx"])) as z:
            assert b"pushed by UID" in z.read("ppt/slides/slide1.xml")
    strips = _strips(files["pptx"])
    each = {"CUI marking (top)": want, "CUI marking (bottom)": want}
    assert strips and strips == [each] * len(strips)
    pages = len(re.findall(rb"/Type\s*/Page\b(?!s)", files["pdf"]))
    shown = b"\n".join(_pdf_streams(files["pdf"]))
    assert pages and shown.count(_pdf_shown(want)) == 2 * pages, (pages, want)
    assert _pdf_shown(other) not in shown


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("option", list(OPTIONS))
def test_an_unclassified_file_that_uses_an_option_never_lowers_a_cui_session(
    option: str, kind: str
) -> None:
    """F3 / R-105. The file says Unclassified and its record is extended; restored into a CUI
    session, the session stays CUI, says so, and what it exports next is marked CUI. The controls:
    the same file leaves an Unclassified session Unclassified, and a CUI file of the same format
    raises one. Red on L01 (formats 6 and 7) and on L03 (format 7 alone)."""
    page, _number = OPTIONS[option]
    ctype = "pptx" if kind == "stripped" else kind

    def file(*, unclassified: bool) -> bytes:
        got = _exports(_session(option, unclassified=unclassified), page)[ctype]
        return _without_record(got) if kind == "stripped" else got

    low = file(unclassified=True)
    st, got = _restore(low, ctype, LodestarState())
    assert got.label == f"Restored from export.{ctype}", got.toast
    assert st.unclassified is False and sp.KEPT_CUI in got.toast
    assert "marking Unclassified" not in got.toast
    again = _strips(_exports(st, page)["pptx"])
    assert again and all(set(s.values()) == {CUI} for s in again)
    same, got = _restore(low, ctype, LodestarState(unclassified=True))
    assert got.label and same.unclassified is True and sp.KEPT_CUI not in got.toast
    raised, got = _restore(file(unclassified=False), ctype, LodestarState(unclassified=True))
    assert got.label and raised.unclassified is False
